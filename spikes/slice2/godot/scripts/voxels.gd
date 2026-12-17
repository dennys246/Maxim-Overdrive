class_name SliceVoxels
extends MultiMeshInstance3D
## The alley's solid cells as one MultiMesh of cubes. A MultiMesh draws every instance in a single draw call, from
## one mesh plus a per-instance buffer (transform, colour, custom data), which is why it suits grey-box voxels where
## thousands of separate MeshInstance3D nodes would each cost a call. Cells buried on all six sides are skipped.
##
## See-through cells (the window's glass, from the welcome's see_through) go in a second MultiMesh, a child with a
## transparent material: the renderer draws transparent surfaces after the opaque ones, so they need their own pass.
## An opaque cell beside glass counts as exposed, since the glass shows it. Intact glass is drawn as a few boxes, not
## a cube per cell: cubes side by side share face planes, and with depth writes on the shared faces z-fight into a
## sawtooth. The boxes come from greedy meshing, the voxel engines' usual merge: take the first cell not yet drawn,
## grow it along x as far as intact glass goes, then that row along y, then that slab along z, and repeat. A cracked
## glass cell is its own cube, shrunk and frosted, so a crack shows as shape and shading; the rest stays whole.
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
	_fill_glass(material, crack, glow, heat)
	_glass.multimesh.buffer = _glass_buffer


func _cell_ijk(c: int) -> Vector3i:
	var nyz: int = _shape.y * _shape.z
	@warning_ignore("integer_division")
	var i: int = c / nyz
	@warning_ignore("integer_division")
	var j: int = (c % nyz) / _shape.z
	return Vector3i(i, j, c % _shape.z)


## The glass: intact cells merged into boxes (greedy meshing), cracked cells one cube each.
func _fill_glass(material: PackedByteArray, crack: PackedByteArray, glow: PackedByteArray,
		heat: PackedByteArray) -> void:
	var intact: Dictionary = {}  # cell index -> true, for intact glass not yet in a box
	var cracked: PackedInt32Array = PackedInt32Array()
	for c: int in _glass_cells:
		if crack[c] == 0:
			intact[c] = true
		else:
			var _added: bool = cracked.append(c)
	var boxes: Array[AABB] = []
	for c: int in _glass_cells:
		if intact.has(c):
			boxes.append(_grow_box(_cell_ijk(c), intact))
	_glass.multimesh.instance_count = boxes.size() + cracked.size()
	var _sized: int = _glass_buffer.resize((boxes.size() + cracked.size()) * FLOATS_PER_INSTANCE)
	var colour: Color = _palette.get(int(material[_glass_cells[0]]), Color.MAGENTA) if _glass_cells.size() > 0 \
		else Color.MAGENTA
	for n: int in boxes.size():
		_put_box(n, boxes[n], colour)
	var tail: PackedFloat32Array = PackedFloat32Array()
	var _tail_sized: int = tail.resize(cracked.size() * FLOATS_PER_INSTANCE)
	_fill(tail, cracked, material, crack, glow, heat)
	for n: int in tail.size():
		_glass_buffer[boxes.size() * FLOATS_PER_INSTANCE + n] = tail[n]


## The largest box from ``start`` that holds only cells still in ``left``, grown along x, then y, then z; its cells
## leave ``left``. Returned in cells: position the low corner, size the extent.
func _grow_box(start: Vector3i, left: Dictionary) -> AABB:
	var size: Vector3i = Vector3i.ONE
	while _all_left(start, size + Vector3i(1, 0, 0), left):
		size.x += 1
	while _all_left(start, size + Vector3i(0, 1, 0), left):
		size.y += 1
	while _all_left(start, size + Vector3i(0, 0, 1), left):
		size.z += 1
	for i: int in size.x:
		for j: int in size.y:
			for k: int in size.z:
				var _gone: bool = left.erase(_index(start.x + i, start.y + j, start.z + k))
	return AABB(Vector3(start), Vector3(size))


func _all_left(start: Vector3i, size: Vector3i, left: Dictionary) -> bool:
	var end: Vector3i = start + size
	if end.x > _shape.x or end.y > _shape.y or end.z > _shape.z:
		return false
	for i: int in range(start.x, end.x):
		for j: int in range(start.y, end.y):
			for k: int in range(start.z, end.z):
				if not left.has(_index(i, j, k)):
					return false
	return true


## One box of glass as instance ``n``: scaled from the unit cube to the box, in Godot's axes.
func _put_box(n: int, box: AABB, colour: Color) -> void:
	var a: Vector3 = to_godot(box.position.x * _dx, box.position.y * _dx, box.position.z * _dx)
	var b: Vector3 = to_godot(box.end.x * _dx, box.end.y * _dx, box.end.z * _dx)
	var at: Vector3 = (a + b) / 2.0
	var size: Vector3 = (b - a).abs()
	var row: Array[float] = [size.x, 0.0, 0.0, at.x, 0.0, size.y, 0.0, at.y, 0.0, 0.0, size.z, at.z,
		colour.r, colour.g, colour.b, 1.0, 0.0, 0.0, 0.0, 0.0]
	for m: int in FLOATS_PER_INSTANCE:
		_glass_buffer[n * FLOATS_PER_INSTANCE + m] = row[m]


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
