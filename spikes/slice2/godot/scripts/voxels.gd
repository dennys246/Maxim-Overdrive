class_name SliceVoxels
extends MultiMeshInstance3D
## The alley's solid cells as one MultiMesh of cubes. A MultiMesh draws every instance in a single draw call, from
## one mesh plus a per-instance buffer (transform, colour, custom data), which is why it suits grey-box voxels where
## thousands of separate MeshInstance3D nodes would each cost a call. Cells buried on all six sides are skipped.
##
## See-through cells (the window's glass, from the welcome's see_through) go in a second MultiMesh, a child with a
## transparent material: the renderer draws transparent surfaces after the opaque ones, so they need their own pass.
## An opaque cell beside glass counts as exposed, since the glass shows it. Intact glass is one mesh of its exposed
## faces, the voxel engines' usual surface: a cell face is emitted only where the neighbour isn't intact glass, so no
## face is ever drawn inside the pane. Cubes side by side, or boxes merged by volume, draw the faces they share, and a
## transparent material shows those as seams (week 2's review, D2). A cracked glass cell is its own cube, shrunk and
## frosted, in the MultiMesh, so a crack shows as shape and shading; the intact cells around it face it, and the rest
## of the pane is unchanged. The mesh is rebuilt only when the glass's cracks change, not every snapshot.
##
## The server's axes are x east, y north, z up; Godot's are x right, y up, -z forward. A cell centre at server
## (x, y, z) is drawn at Godot (x, z, -y), which keeps both right-handed.

const FLOATS_PER_INSTANCE: int = 20  # 12 transform, 4 colour, 4 custom


## The pane's triangles as they're built: a typed holder, so each array keeps its type (an untyped Array wouldn't).
class _Faces:
	var vertices: PackedVector3Array = PackedVector3Array()
	var normals: PackedVector3Array = PackedVector3Array()
	var colours: PackedColorArray = PackedColorArray()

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
var _glass: MultiMeshInstance3D = MultiMeshInstance3D.new()  # the cracked glass cells, one cube each
var _pane: MeshInstance3D = MeshInstance3D.new()  # the intact glass, its exposed faces
var _pane_shader: ShaderMaterial = ShaderMaterial.new()
var _pane_cracks: PackedByteArray = PackedByteArray()  # the glass cells' crack bytes the pane was built from
var _pane_built: bool = false  # false after the cells change, so the next fill builds the pane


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
	_pane_shader.shader = _glass_shader.shader
	_pane_shader.set_shader_parameter("intact_pane", true)
	_pane.material_override = _pane_shader
	for shader: ShaderMaterial in [_glass_shader, _pane_shader]:
		shader.set_shader_parameter("cell_m", dx)
	if _glass.get_parent() == null:
		add_child(_glass)
		add_child(_pane)


func set_show_heat(on: bool) -> void:
	_shader.set_shader_parameter("show_heat", on)


## The cut-away: cells above ``height`` (Godot y) more than half a metre from ``focus`` towards the camera are not
## drawn. ``toward`` is the horizontal direction from the focus to the camera, Godot x and z.
func set_cut(on: bool, focus: Vector3, toward: Vector2, height: float) -> void:
	for shader: ShaderMaterial in [_shader, _glass_shader, _pane_shader]:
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
	_pane_built = false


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


## The glass: the intact pane as one mesh of exposed faces, rebuilt when a crack changes; cracked cells one cube each.
func _fill_glass(material: PackedByteArray, crack: PackedByteArray, glow: PackedByteArray,
		heat: PackedByteArray) -> void:
	var cracks: PackedByteArray = PackedByteArray()
	var cracked: PackedInt32Array = PackedInt32Array()
	for c: int in _glass_cells:
		var _kept: bool = cracks.append(crack[c])
		if crack[c] != 0:
			var _added: bool = cracked.append(c)
	if not _pane_built or cracks != _pane_cracks:
		_pane_built = true
		_pane_cracks = cracks
		_pane.mesh = _pane_mesh(material, crack)
	_glass.multimesh.instance_count = cracked.size()
	var _sized: int = _glass_buffer.resize(cracked.size() * FLOATS_PER_INSTANCE)
	_fill(_glass_buffer, cracked, material, crack, glow, heat)


func _intact(at: Vector3i, crack: PackedByteArray) -> bool:
	return _see_through.has(_id(at.x, at.y, at.z)) and crack[_index(at.x, at.y, at.z)] == 0


## Every face of an intact glass cell whose neighbour isn't intact glass: air, a solid, a cracked cell or the edge.
func _pane_mesh(material: PackedByteArray, crack: PackedByteArray) -> ArrayMesh:
	var faces: _Faces = _Faces.new()
	for c: int in _glass_cells:
		var at: Vector3i = _cell_ijk(c)
		if not _intact(at, crack):
			continue
		var colour: Color = _palette.get(int(material[c]), Color.MAGENTA)
		for axis: int in 3:
			for side: int in [-1, 1]:
				var step: Vector3i = Vector3i.ZERO
				step[axis] = side
				if not _intact(at + step, crack):
					_put_face(faces, at, axis, side, colour)
	var mesh: ArrayMesh = ArrayMesh.new()
	if faces.vertices.is_empty():
		return mesh
	var arrays: Array = []
	var _slots: int = arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = faces.vertices
	arrays[Mesh.ARRAY_NORMAL] = faces.normals
	arrays[Mesh.ARRAY_COLOR] = faces.colours
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	return mesh


## One cell face as two triangles. The corners go counter-clockwise around the outward normal in the server's axes;
## to_godot is a rotation, so it keeps that order, and Godot's front faces wind clockwise, so they're emitted reversed.
func _put_face(faces: _Faces, at: Vector3i, axis: int, side: int, colour: Color) -> void:
	var u: Vector3 = Vector3.ZERO
	u[(axis + 1) % 3] = 1.0
	var v: Vector3 = Vector3.ZERO
	v[(axis + 2) % 3] = 1.0  # u x v is the axis's unit vector: x, y, z taken in cyclic order
	var base: Vector3 = Vector3(at)
	if side > 0:
		base[axis] += 1.0
	var ring: Array[Vector3] = [base, base + u, base + u + v, base + v]  # counter-clockwise around +axis
	if side < 0:
		ring.reverse()  # counter-clockwise around -axis
	var outward: Vector3 = Vector3.ZERO
	outward[axis] = float(side)
	var normal: Vector3 = to_godot(outward.x, outward.y, outward.z)
	for corner: int in [0, 2, 1, 0, 3, 2]:
		var p: Vector3 = ring[corner] * _dx
		var _vertex: bool = faces.vertices.append(to_godot(p.x, p.y, p.z))
		var _normal: bool = faces.normals.append(normal)
		var _colour: bool = faces.colours.append(colour)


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
