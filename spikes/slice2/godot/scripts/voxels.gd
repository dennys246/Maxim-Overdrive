class_name SliceVoxels
extends MultiMeshInstance3D
## The alley's solid cells as one MultiMesh of cubes. A MultiMesh draws every instance in a single draw call, from
## one mesh plus a per-instance buffer (transform, colour, custom data), which is why it suits grey-box voxels where
## thousands of separate MeshInstance3D nodes would each cost a call. Cells buried on all six sides are skipped.
##
## See-through cells (the window's glass, from the welcome's see_through) go in a second MultiMesh, a child with a
## transparent material: the renderer draws transparent surfaces after the opaque ones, so they need their own pass.
## An opaque cell beside glass counts as exposed, since the glass shows it. Glass that fills its bounding box (the
## window) is drawn as one box: cubes side by side share face planes, and with depth writes on, the shared faces
## z-fight into a sawtooth. Once any glass cell cracks it goes back to a cube per cell, so the crack shows as shape.
##
## The server's axes are x east, y north, z up; Godot's are x right, y up, -z forward. A cell centre at server
## (x, y, z) is drawn at Godot (x, z, -y), which keeps both right-handed.

const FLOATS_PER_INSTANCE: int = 20  # 12 transform, 4 colour, 4 custom

var _shape: Vector3i = Vector3i.ZERO
var _dx: float = 0.2
var _palette: Dictionary = {}  # material id (int) -> Color
var _see_through: Dictionary = {}  # material id (int) -> true, for the materials drawn transparent
var _material: PackedByteArray = PackedByteArray()
var _cells: PackedInt32Array = PackedInt32Array()  # the cell index drawn by each opaque instance
var _glass_cells: PackedInt32Array = PackedInt32Array()
var _buffer: PackedFloat32Array = PackedFloat32Array()
var _glass_buffer: PackedFloat32Array = PackedFloat32Array()
var _shader: ShaderMaterial = ShaderMaterial.new()
var _glass_shader: ShaderMaterial = ShaderMaterial.new()
var _glass: MultiMeshInstance3D = MultiMeshInstance3D.new()


static func to_godot(x: float, y: float, z: float) -> Vector3:
	return Vector3(x, z, -y)


static func _cube_multimesh() -> MultiMesh:
	var box: BoxMesh = BoxMesh.new()
	box.size = Vector3.ONE
	var mm: MultiMesh = MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true
	mm.use_custom_data = true
	mm.mesh = box
	return mm


func configure(shape: Vector3i, dx: float, palette: Dictionary, see_through: Array) -> void:
	_shape = shape
	_dx = dx
	_palette = palette
	_see_through.clear()
	for id: Variant in see_through:
		_see_through[SliceNet.num_int(id)] = true
	multimesh = _cube_multimesh()
	_shader.shader = preload("res://shaders/voxel.gdshader")
	material_override = _shader
	_glass.multimesh = _cube_multimesh()
	_glass_shader.shader = preload("res://shaders/glass.gdshader")
	_glass.material_override = _glass_shader
	if _glass.get_parent() == null:
		add_child(_glass)


func set_show_heat(on: bool) -> void:
	_shader.set_shader_parameter("show_heat", on)


## The cut-away: cells above ``height`` (Godot y) more than half a metre from ``focus`` towards the camera are not
## drawn. ``toward`` is the horizontal direction from the focus to the camera, Godot x and z.
func set_cut(on: bool, focus: Vector3, toward: Vector2, height: float) -> void:
	for shader: ShaderMaterial in [_shader, _glass_shader]:
		shader.set_shader_parameter("cut_on", on)
		shader.set_shader_parameter("cut_focus", focus)
		shader.set_shader_parameter("cut_toward", toward.normalized())
		shader.set_shader_parameter("cut_height", height)


func _index(i: int, j: int, k: int) -> int:
	return (i * _shape.y + j) * _shape.z + k  # C order, as the server packs it


func _id(i: int, j: int, k: int) -> int:
	if i < 0 or j < 0 or k < 0 or i >= _shape.x or j >= _shape.y or k >= _shape.z:
		return 0
	return _material[_index(i, j, k)]


func _opaque(i: int, j: int, k: int) -> bool:
	var id: int = _id(i, j, k)
	return id != 0 and not _see_through.has(id)


func _exposed(i: int, j: int, k: int) -> bool:
	return not (_opaque(i - 1, j, k) and _opaque(i + 1, j, k) and _opaque(i, j - 1, k) and _opaque(i, j + 1, k)
		and _opaque(i, j, k - 1) and _opaque(i, j, k + 1))


func _rebuild() -> void:
	_cells.clear()
	_glass_cells.clear()
	for i: int in _shape.x:
		for j: int in _shape.y:
			for k: int in _shape.z:
				var id: int = _id(i, j, k)
				if id == 0:
					continue
				if _see_through.has(id):
					var _glass_added: bool = _glass_cells.append(_index(i, j, k))
				elif _exposed(i, j, k):
					var _added: bool = _cells.append(_index(i, j, k))
	multimesh.instance_count = _cells.size()
	var _resized: int = _buffer.resize(_cells.size() * FLOATS_PER_INSTANCE)


## Draw one state: the four uint8 channels, each one byte per cell in C order.
func show_cells(material: PackedByteArray, crack: PackedByteArray, glow: PackedByteArray, heat: PackedByteArray) -> void:
	if material != _material:
		_material = material
		_rebuild()
	_fill(_buffer, _cells, material, crack, glow, heat)
	multimesh.buffer = _buffer
	if _glass_is_one_box(crack):
		_fill_one_box(material)
	else:
		_glass.multimesh.instance_count = _glass_cells.size()
		var _sized: int = _glass_buffer.resize(_glass_cells.size() * FLOATS_PER_INSTANCE)
		_fill(_glass_buffer, _glass_cells, material, crack, glow, heat)
	_glass.multimesh.buffer = _glass_buffer


func _cell_ijk(c: int) -> Vector3i:
	var nyz: int = _shape.y * _shape.z
	@warning_ignore("integer_division")
	var i: int = c / nyz
	@warning_ignore("integer_division")
	var j: int = (c % nyz) / _shape.z
	return Vector3i(i, j, c % _shape.z)


## The glass cells' bounds, inclusive, in cells; and whether they fill it, none cracked.
func _glass_is_one_box(crack: PackedByteArray) -> bool:
	if _glass_cells.is_empty():
		return false
	var lo: Vector3i = _cell_ijk(_glass_cells[0])
	var hi: Vector3i = lo
	for c: int in _glass_cells:
		if crack[c] != 0:
			return false
		var at: Vector3i = _cell_ijk(c)
		lo = lo.min(at)
		hi = hi.max(at)
	var span: Vector3i = hi - lo + Vector3i.ONE
	return span.x * span.y * span.z == _glass_cells.size()


func _fill_one_box(material: PackedByteArray) -> void:
	var lo: Vector3i = _cell_ijk(_glass_cells[0])
	var hi: Vector3i = lo
	for c: int in _glass_cells:
		lo = lo.min(_cell_ijk(c))
		hi = hi.max(_cell_ijk(c))
	var a: Vector3 = to_godot(lo.x * _dx, lo.y * _dx, lo.z * _dx)
	var b: Vector3 = to_godot((hi.x + 1) * _dx, (hi.y + 1) * _dx, (hi.z + 1) * _dx)
	var at: Vector3 = (a + b) / 2.0
	var size: Vector3 = (b - a).abs()
	var colour: Color = _palette.get(int(material[_glass_cells[0]]), Color.MAGENTA)
	_glass.multimesh.instance_count = 1
	var _sized: int = _glass_buffer.resize(FLOATS_PER_INSTANCE)
	var row: Array[float] = [size.x, 0.0, 0.0, at.x, 0.0, size.y, 0.0, at.y, 0.0, 0.0, size.z, at.z,
		colour.r, colour.g, colour.b, 1.0, 0.0, 0.0, 0.0, 0.0]
	for n: int in FLOATS_PER_INSTANCE:
		_glass_buffer[n] = row[n]


func _fill(buffer: PackedFloat32Array, cells: PackedInt32Array, material: PackedByteArray, crack: PackedByteArray,
		glow: PackedByteArray, heat: PackedByteArray) -> void:
	var nyz: int = _shape.y * _shape.z
	for n: int in cells.size():
		var c: int = cells[n]
		@warning_ignore("integer_division")
		var i: int = c / nyz
		@warning_ignore("integer_division")
		var j: int = (c % nyz) / _shape.z
		var k: int = c % _shape.z
		var at: Vector3 = to_godot((i + 0.5) * _dx, (j + 0.5) * _dx, (k + 0.5) * _dx)
		var cracked: float = crack[c] / 255.0
		var s: float = _dx * (1.0 - 0.35 * cracked)  # a cracked cell shrinks: shape, not only shade
		var colour: Color = _palette.get(int(material[c]), Color.MAGENTA)
		var o: int = n * FLOATS_PER_INSTANCE
		buffer[o] = s
		buffer[o + 1] = 0.0
		buffer[o + 2] = 0.0
		buffer[o + 3] = at.x
		buffer[o + 4] = 0.0
		buffer[o + 5] = s
		buffer[o + 6] = 0.0
		buffer[o + 7] = at.y
		buffer[o + 8] = 0.0
		buffer[o + 9] = 0.0
		buffer[o + 10] = s
		buffer[o + 11] = at.z
		buffer[o + 12] = colour.r
		buffer[o + 13] = colour.g
		buffer[o + 14] = colour.b
		buffer[o + 15] = 1.0
		buffer[o + 16] = glow[c] / 255.0
		buffer[o + 17] = cracked
		buffer[o + 18] = heat[c] / 255.0
		buffer[o + 19] = 0.0
