class_name SliceRoomPanel
extends Node3D
## The data center behind the window (plan S2-8), drawn from the room's state in each snapshot. On the server the room
## is one air node, not cells, so the grid holds nothing behind the glass to draw: this is an impostor, a stand-in
## picture driven by the node's few numbers (its air, the fan, the rack), the way a game draws a distant city as a card.
## Display only: nothing here feeds back to the server.
##
## Never colour alone (CLAUDE.md, client standards): the rack's lights blink while it runs, faster as it heats, and go
## dark when it trips; the fan's blades turn or stand still; the room's air shows as a light whose brightness grows
## with its temperature.

const LED_COUNT: int = 6
# The drawn fan's turns a second at full speed. Not 4: four blades at 4 turns a second pass 16 times a second, and at
# 16 frames a second the blades stand still (the wagon-wheel effect, a sampling alias). At 1.3 a blade moves 29 degrees
# a frame at 16 fps and 8 at 60, never near the 90 degrees between blades.
const FAN_REV_S: float = 1.3
# The panel's own render layer (layer 2). Its two lights light only this layer, through light_cull_mask: an omni light
# without shadows passes through walls, so without the mask a hot room tinted the alley's floor and crates orange, which
# reads as fire (week 2's review, Client SF1). A mask costs nothing a frame; a shadow on each omni light costs six
# extra depth renders.
const PANEL_LAYER: int = 1 << 1
const FAN_SPIN_UP_S: float = 1.5  # how long the drawn blades take to reach speed or stop
const AIR_GLOW_PER_C: float = 0.03  # the room light's energy per degree over 20 C

var _leds: Array[MeshInstance3D] = []
var _walls: Array[MeshInstance3D] = []  # the back wall and the sides: what the cut-away may hide
var _lamp: OmniLight3D = OmniLight3D.new()  # a server room's own dim light, so the rack shows at rest
var _led_lit: StandardMaterial3D = StandardMaterial3D.new()
var _led_dark: StandardMaterial3D = StandardMaterial3D.new()
var _fan: Node3D = Node3D.new()
var _air: OmniLight3D = OmniLight3D.new()
var _fan_on: bool = false
var _fan_speed: float = 0.0  # 0..1, eased towards the fan's state
var _tripped: bool = false
var _rack_heat: float = 0.0  # 0 at the room's start, 1 at the trip temperature
var _blink_t: float = 0.0


## Build the room inside ``lo`` to ``hi`` (server metres: x east, y north, z up), behind the window.
func build(lo: Vector3, hi: Vector3) -> void:
	var a: Vector3 = SliceVoxels.to_godot(lo.x, lo.y, lo.z)
	var b: Vector3 = SliceVoxels.to_godot(hi.x, hi.y, hi.z)
	var centre: Vector3 = (a + b) / 2.0
	var size: Vector3 = (b - a).abs()
	# A dollhouse: the back wall, the floor and the two sides, with no front and no ceiling, so an orbiting camera
	# that swings over or behind the wall is never shut inside a box.
	var grey: StandardMaterial3D = _flat(Color(0.18, 0.19, 0.22))
	_walls.append(_slab(Vector3(centre.x, centre.y, b.z), Vector3(size.x, size.y, 0.04), grey))  # the back (north)
	var _floor: MeshInstance3D = _slab(Vector3(centre.x, a.y, centre.z), Vector3(size.x, 0.04, size.z), grey)
	_walls.append(_slab(Vector3(a.x, centre.y, centre.z), Vector3(0.04, size.y, size.z), grey))  # the west side
	_walls.append(_slab(Vector3(b.x, centre.y, centre.z), Vector3(0.04, size.y, size.z), grey))  # the east side
	# The camera looks down through the window from about 35 degrees, so its sight lines reach the rack's face only
	# below about 1.2 m and the back wall only below about 0.9 m (Client SF2): the rack's lights sit low on its face,
	# and the fan low on the back wall, east of the rack so the rack never hides it.
	_build_rack(Vector3(lo.x + 0.42 * (hi.x - lo.x), lo.y + 0.75 * (hi.y - lo.y), lo.z))
	_build_fan(SliceVoxels.to_godot(lo.x + 0.72 * (hi.x - lo.x), hi.y - 0.05, lo.z + 0.5))
	_air.position = centre
	_air.omni_range = size.length()
	_air.light_color = Color(1.0, 0.55, 0.25)
	_air.light_energy = 0.0
	_air.light_cull_mask = PANEL_LAYER
	add_child(_air)
	_lamp.position = centre + Vector3(0.0, size.y * 0.3, 0.0)
	_lamp.omni_range = size.length()
	_lamp.light_color = Color(0.75, 0.85, 1.0)
	_lamp.light_energy = 0.8
	_lamp.light_cull_mask = PANEL_LAYER
	add_child(_lamp)


## The cut-away's rule for the panel: a half-space. A wall whose centre lies more than half a metre from ``focus`` towards
## the camera is hidden whole, at any height; the voxel shader hides cells by the same half-space, but only above the
## cut height. A slab is one mesh, so it can't be cut at a height without splitting it.
func set_cut(on: bool, focus: Vector3, toward: Vector2) -> void:
	var dir: Vector2 = toward.normalized()
	for wall: MeshInstance3D in _walls:
		var off: Vector2 = Vector2(wall.position.x - focus.x, wall.position.z - focus.z)
		wall.visible = not (on and off.dot(dir) > 0.5)


func _slab(at: Vector3, size: Vector3, material: StandardMaterial3D) -> MeshInstance3D:
	var slab: MeshInstance3D = MeshInstance3D.new()
	var box: BoxMesh = BoxMesh.new()
	box.size = size
	box.material = material
	slab.mesh = box
	slab.position = at
	slab.layers = PANEL_LAYER
	add_child(slab)
	return slab


static func _flat(colour: Color) -> StandardMaterial3D:
	var m: StandardMaterial3D = StandardMaterial3D.new()
	m.albedo_color = colour
	m.roughness = 0.9
	return m


func _build_rack(base: Vector3) -> void:
	var rack: MeshInstance3D = MeshInstance3D.new()
	var box: BoxMesh = BoxMesh.new()
	box.size = Vector3(0.6, 2.0, 1.0)  # Godot x, y, z: 0.6 m wide, 2 m tall, 1 m deep
	box.material = _flat(Color(0.08, 0.08, 0.09))
	rack.mesh = box
	rack.position = SliceVoxels.to_godot(base.x, base.y, base.z) + Vector3(0.0, 1.0, 0.0)
	rack.layers = PANEL_LAYER
	add_child(rack)
	_led_lit.emission_enabled = true
	_led_lit.emission = Color(0.4, 1.0, 0.5)
	_led_lit.emission_energy_multiplier = 3.0
	_led_dark.albedo_color = Color(0.05, 0.05, 0.05)
	for n: int in LED_COUNT:
		var led: MeshInstance3D = MeshInstance3D.new()
		var dot: BoxMesh = BoxMesh.new()
		dot.size = Vector3(0.06, 0.06, 0.02)
		led.mesh = dot
		# On the face towards the window, 0.25 to 0.55 m off the floor (the rack's centre is 1 m up).
		led.position = Vector3(-0.2 + 0.08 * n, -0.45 - 0.15 * (n % 3), 0.51)
		led.layers = PANEL_LAYER
		rack.add_child(led)
		_leds.append(led)


func _build_fan(at: Vector3) -> void:
	_fan.position = at
	add_child(_fan)
	var housing: MeshInstance3D = MeshInstance3D.new()
	var disc: CylinderMesh = CylinderMesh.new()
	disc.top_radius = 0.32
	disc.bottom_radius = 0.32
	disc.height = 0.02
	disc.material = _flat(Color(0.04, 0.04, 0.05))  # dark, so the pale blades show against it
	housing.mesh = disc
	housing.rotation.x = PI / 2.0  # a cylinder's axis is y; turned to face the window
	housing.position = at + Vector3(0.0, 0.0, -0.02)
	housing.layers = PANEL_LAYER
	add_child(housing)  # a sibling, so it stays still while the blades turn
	for n: int in 4:
		var blade: MeshInstance3D = MeshInstance3D.new()
		var plank: BoxMesh = BoxMesh.new()
		plank.size = Vector3(0.12, 0.45, 0.02)
		plank.material = _flat(Color(0.85, 0.87, 0.9))
		blade.mesh = plank
		blade.rotation.z = n * PI / 2.0
		blade.position = Vector3(0.0, 0.22, 0.0).rotated(Vector3.BACK, n * PI / 2.0)
		blade.layers = PANEL_LAYER
		_fan.add_child(blade)


## The room's state from a snapshot: its air, whether the fan runs, the rack's core and trip temperatures and state.
func show_room(air_c: float, fan_on: bool, rack_c: float, rack_trip_c: float, tripped: bool) -> void:
	_fan_on = fan_on
	_tripped = tripped
	# From the room's air, where a rack at rest settles, to its trip (Client N5: from 20 C it blinked fast at rest).
	_rack_heat = clampf((rack_c - air_c) / maxf(rack_trip_c - air_c, 1.0), 0.0, 1.0)
	_air.light_energy = maxf(0.0, air_c - 20.0) * AIR_GLOW_PER_C


func _process(delta: float) -> void:
	var target: float = 1.0 if _fan_on else 0.0
	_fan_speed = move_toward(_fan_speed, target, delta / FAN_SPIN_UP_S)
	_fan.rotation.z -= TAU * FAN_REV_S * _fan_speed * delta
	_blink_t += delta * lerpf(1.0, 6.0, _rack_heat)  # a hot rack blinks frantically
	for n: int in _leds.size():
		var on: bool = not _tripped and fmod(_blink_t + 0.37 * n, 1.0) < 0.5
		_leds[n].material_override = _led_lit if on else _led_dark
