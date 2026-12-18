extends Node3D
## The slice's client: draws what the server sends, sends what the player asks for, computes nothing that feeds
## back into the world. Server states arrive at 10 Hz; the body is drawn one tick behind, interpolated between the
## last two states, so it moves smoothly at the screen's frame rate (the usual "interpolation delay").
##
## Controls: WASD move (relative to the camera), Shift Overdrive, F kindle, Q/E or a held mouse drag orbit the
## camera (the drag tilts it too), H heat view, C cut-away (on the camera's side of the body,
## walls stop at the waist; the window's glass and the room panel's walls go whole).
## Optional user arguments after "--": --demo walks east and kindles the crate; --capture=<png> --frames=<n> saves
## the frame n frames after the first state and quits (a visual check, not a golden); --orbit=<deg> sets the
## camera's starting orbit (0 looks north, -90 east); --look=<x,y,z> aims the camera at a point in server metres.

const CAMERA_DISTANCE_M: float = 5.5
const CAMERA_PITCH_DEG: float = 35.0  # where the tilt starts
const PITCH_MIN_DEG: float = 10.0  # short of level, so the camera never looks along the floor
const PITCH_MAX_DEG: float = 80.0  # short of straight down, where yaw stops meaning a direction
const ORBIT_DEG_S: float = 90.0
const DRAG_DEG_PER_PX: float = 0.3  # mouse drag: degrees of orbit or tilt per pixel moved
const CUT_HEIGHT_M: float = 1.2  # the cut-away's height over the body's feet: walls stop at the waist
const LINE_S: float = 6.0  # how long a spoken line stays over its speaker
# What the AI took the player's words to ask for, in plain words (O196): shown under the player's line, so a misreading
# shows at once and the player knows the request it logged. The keys are the server's ai.REQUESTS; a test holds them.
const HEARD_AS: Dictionary = {
	"fan_on": "turn the fan on",
	"fan_off": "turn the fan off",
	"spray_room": "spray the room",
	"spray_stall": "spray the stall",
	"spray_dumpster": "spray the dumpster",
}
const NO_ACT_ASKED: String = "AI heard you (no action asked)"  # its voice still answers: the label says only that
const RESEND_S: float = 0.25
const RATE_SMOOTHING: float = 0.3  # weight of the newest core-temperature rate: a time constant of about 0.3 s at 10 Hz
const STEADY_C_S: float = 0.1  # below this the core reads "steady"

var _net: SliceNet = SliceNet.new()
var _voxels: SliceVoxels = SliceVoxels.new()
var _body: MeshInstance3D = MeshInstance3D.new()
var _camera: Camera3D = Camera3D.new()
var _hud: Label = Label.new()
var _flames: Dictionary = {}  # region name -> CPUParticles3D
var _prev_pos: Vector3 = Vector3.ZERO
var _pos: Vector3 = Vector3.ZERO
var _since_state: float = 0.0
var _have_state: bool = false
var _orbit_deg: float = -90.0  # looking east, down the alley
var _pitch_deg: float = CAMERA_PITCH_DEG
var _heat_view: bool = false
var _last_move: Dictionary = {}
var _since_move: float = 0.0
var _keys_down: Dictionary = {}  # Key -> bool, for edge detection
var _status: String = "connecting"
var _state_kb: float = 0.0
var _work_j: float = 0.0
var _vitals: Label = Label.new()  # core temperature, coolant, Overdrive: words and bars, never colour alone
var _fire_lines: PackedStringArray = PackedStringArray()
var _puddle: MeshInstance3D = null
var _puddle_label: Label3D = Label3D.new()  # "standing water cools you", shown while the player runs hot
var _steam: CPUParticles3D = null  # rises from the body while the water is cooling it
var _core_prev: float = 0.0
var _core_tick: int = -1
var _core_rate: float = 0.0  # C per second, from successive server states: display only
var _tick_s: float = 0.1  # the server's tick, from its welcome; this default only until it arrives
var _vendor: MeshInstance3D = MeshInstance3D.new()
var _vendor_label: Label3D = Label3D.new()  # a billboard label: always faces the camera, drawn in the 3-D scene
var _vendor_state: String = ""
var _room_line: String = ""  # the data center's air, behind the north wall, in words beside the window's panel
var _room_panel: SliceRoomPanel = SliceRoomPanel.new()
var _cut_away: bool = true  # C toggles it: walls between the camera and the body stop at waist height
var _line_left_s: float = 0.0
var _ai_label: Label3D = Label3D.new()  # the AI's lines, from its camera's speaker on the alley face
var _ai_line_left_s: float = 0.0
var _ai_camera: MeshInstance3D = MeshInstance3D.new()  # the AI's camera on the data center's wall
var _ai_speaker: Node3D = Node3D.new()  # a bare transform at the camera: the label rides it, as the vendor's rides the vendor
var _player_label: Label3D = Label3D.new()  # what the player last said, over the body, as the vendor's line is
var _said_left_s: float = 0.0
var _say_box: LineEdit = LineEdit.new()
## Who the words go to, above the box: a LineEdit's placeholder shows only while it is empty, so a Tab mid-sentence
## would change nothing the player sees (fix pass delta, CL3). Engine choice: a plain Label, drawn with the box.
var _say_to: Label = Label.new()
var _talk_to: String = "vendor"  # who the player's words are for (O199): Tab switches; the server checks its range
var _typing: bool = false
var _speed: float = 0.0
var _events: PackedStringArray = PackedStringArray()
var _args: Dictionary = {}
var _frames_since_state: int = 0
var _server_tick: int = 0
var _demo_start_tick: int = -1
var _demo_kindled: bool = false


func _ready() -> void:
	_args = _user_args()
	if _args.has("orbit"):
		var orbit: String = _args["orbit"]
		_orbit_deg = orbit.to_float()  # a capture's view: 0 looks north, -90 east
	_build_scene()
	var run_file: String = ProjectSettings.globalize_path("res://").path_join("../run/session.json")
	var text: String = FileAccess.get_file_as_string(run_file)
	var parsed: Variant = JSON.parse_string(text)
	if not parsed is Dictionary:
		_status = "no server: start it first (cd spikes/slice2 && ../../.venv/bin/python -m slice2_server serve)"
		return
	var run: Dictionary = parsed
	var token: String = run["token"]
	var err: Error = _net.open(SliceNet.num_int(run["port"]), token)
	if err != OK:
		_status = "connect failed: %s" % error_string(err)


func _user_args() -> Dictionary:
	var out: Dictionary = {}
	for arg: String in OS.get_cmdline_user_args():
		var parts: PackedStringArray = arg.trim_prefix("--").split("=", true, 1)
		out[parts[0]] = parts[1] if parts.size() > 1 else "true"
	return out


func _build_scene() -> void:
	# Black background: Compatibility maps a non-black clear colour differently with glow on, off and at render
	# scale 0.5 (measured on phase1/client-shader), and glow is on here for the emissive cells.
	var env: Environment = Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color.BLACK
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.55, 0.6, 0.7)
	env.ambient_light_energy = 0.6
	env.glow_enabled = true
	var world_env: WorldEnvironment = WorldEnvironment.new()
	world_env.environment = env
	add_child(world_env)
	var sun: DirectionalLight3D = DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-55.0, 30.0, 0.0)
	sun.light_energy = 0.8
	add_child(sun)
	add_child(_voxels)
	add_child(_room_panel)
	var capsule: CapsuleMesh = CapsuleMesh.new()
	capsule.radius = 0.3
	capsule.height = 1.8
	var skin: StandardMaterial3D = StandardMaterial3D.new()
	skin.albedo_color = Color(0.2, 0.75, 0.9)
	capsule.material = skin
	_body.mesh = capsule
	add_child(_body)
	var apron: CapsuleMesh = CapsuleMesh.new()
	apron.radius = 0.3
	apron.height = 1.8
	var cloth: StandardMaterial3D = StandardMaterial3D.new()
	cloth.albedo_color = Color(0.95, 0.6, 0.2)
	apron.material = cloth
	_vendor.mesh = apron
	_style_line_label(_vendor_label)
	_vendor.add_child(_vendor_label)
	_style_line_label(_player_label)
	_body.add_child(_player_label)
	_style_line_label(_ai_label)
	_ai_speaker.add_child(_ai_label)
	add_child(_ai_speaker)  # moved to the camera when the welcome says where it is
	_ai_camera.mesh = _camera_mesh()
	add_child(_ai_camera)
	add_child(_vendor)
	_camera.fov = 60.0
	add_child(_camera)
	_hud.position = Vector2(12, 8)
	_hud.add_theme_font_size_override("font_size", 15)
	var layer: CanvasLayer = CanvasLayer.new()
	layer.add_child(_hud)
	_vitals.position = Vector2(12, 560)
	_vitals.add_theme_font_size_override("font_size", 20)
	layer.add_child(_vitals)
	_say_box.position = Vector2(12, 520)
	_say_box.size = Vector2(520, 32)
	_say_box.placeholder_text = _say_prompt()
	_say_box.visible = false
	var _connected: int = _say_box.text_submitted.connect(_on_say)
	layer.add_child(_say_box)
	_say_to.position = Vector2(12, 494)
	_say_to.text = _say_heading()
	_say_to.visible = false
	layer.add_child(_say_to)
	add_child(layer)


## The AI's camera: a dark box with a lit lens, a thing on the wall the player can see and walk up to.
static func _camera_mesh() -> BoxMesh:
	var box: BoxMesh = BoxMesh.new()
	box.size = Vector3(0.3, 0.2, 0.25)
	var body: StandardMaterial3D = StandardMaterial3D.new()
	body.albedo_color = Color(0.1, 0.1, 0.12)
	body.emission_enabled = true
	body.emission = Color(0.9, 0.15, 0.1)  # a recording light; the box's shape says "camera" without the colour
	body.emission_energy_multiplier = 0.4
	box.material = body
	return box


## A spoken line over its speaker: a billboard label, so it always faces the camera from inside the 3-D scene.
static func _style_line_label(label: Label3D) -> void:
	label.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	label.position = Vector3(0.0, 1.35, 0.0)
	label.pixel_size = 0.004
	label.font_size = 40
	label.outline_size = 10
	label.width = 600.0
	label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART


func _process(delta: float) -> void:
	for message: Dictionary in _net.poll():
		_on_message(message)
	if _status == "connected" and not _net.is_connected_to_server():
		_status = "DISCONNECTED: the server closed the connection"  # the HUD must not keep saying connected
		_show_disconnected()
	_since_state += delta
	if _have_state:
		_body.position = _prev_pos.lerp(_pos, clampf(_since_state / _tick_s, 0.0, 1.0)) + Vector3(0.0, 0.9, 0.0)
	_read_input(delta)
	_place_camera()
	_hud.text = _hud_text()
	_maybe_capture()


func _on_message(message: Dictionary) -> void:
	var kind: String = message.get("type", "")
	match kind:
		"welcome":
			_on_welcome(message)
		"state":
			_on_state(message)
		"npc_line":
			var text: String = message["text"]
			var source: String = message["source"]
			var reply: bool = message.get("reply", false)
			var speaker: String = message.get("speaker", "vendor")
			if speaker == "ai":
				_ai_label.text = "AI: " + text  # named, since its speaker is a camera, not a body
				_ai_line_left_s = LINE_S
			else:
				_vendor_label.text = text
				_line_left_s = LINE_S
			_log_event("%s (%s): %s" % [speaker + " -> you" if reply else speaker, source, text])  # an answer, or a reaction
		"heard":
			_show_heard(message)
		"event":
			if message.get("what", "") != "ai_heard":  # the heard message has shown it already, in words
				_log_event(JSON.stringify(message))
		"error":
			_log_event(JSON.stringify(message))


## The server's heard message: the player's line gains who heard it, or that no one did, and for the AI what it
## took the words to ask; it stays up as long again. Words that ask for no act still reach the AI, and its voice still
## answers them, so the label says it heard and that no action was asked: session 3 read the old label as no reply.
func _show_heard(message: Dictionary) -> void:
	var to: String = message.get("to", "")
	var act: Variant = message.get("act")
	var said: String = _player_label.text.get_slice("\n", 0)
	var shown: String
	if not message.get("heard", false):
		shown = "no one heard: the %s is out of earshot" % ("vendor" if to == "vendor" else "AI's camera")
	elif to == "ai":
		shown = "AI heard you: " + HEARD_AS[act] if act is String and HEARD_AS.has(act) else NO_ACT_ASKED
	else:
		shown = "the vendor heard"
	_player_label.text = said + "\n" + shown
	_said_left_s = LINE_S
	_log_event(shown)


func _log_event(text: String) -> void:
	var _added: bool = _events.append(text)
	if _events.size() > 4:
		_events.remove_at(0)


func _on_welcome(message: Dictionary) -> void:
	var shape: Array = message["shape"]
	var raw_palette: Dictionary = message["palette"]
	var palette: Dictionary = {}
	for key: String in raw_palette:
		var rgb: Array = raw_palette[key]
		palette[key.to_int()] = Color8(SliceNet.num_int(rgb[0]), SliceNet.num_int(rgb[1]), SliceNet.num_int(rgb[2]))
	var size: Vector3i = Vector3i(SliceNet.num_int(shape[0]), SliceNet.num_int(shape[1]), SliceNet.num_int(shape[2]))
	var see_through: Array = message["see_through"]
	_voxels.configure(size, SliceNet.num(message["dx_m"]), palette, see_through)
	var room_box: Array = message["room_box"]
	var lo: Array = room_box[0]
	var hi: Array = room_box[1]
	_room_panel.build(Vector3(SliceNet.num(lo[0]), SliceNet.num(lo[1]), SliceNet.num(lo[2])),
		Vector3(SliceNet.num(hi[0]), SliceNet.num(hi[1]), SliceNet.num(hi[2])))  # server metres, as build() takes
	# Its line hangs just above the camera and 0.4 m out from the wall into the alley (server -y is Godot +z), clear of
	# the wall's depth (Client N6); the camera itself is drawn there, so the player has something to walk up to (N3).
	_ai_speaker.position = SliceNet.vec3(message["ai_camera"]) + Vector3(0.0, -1.0, 0.4)
	_ai_camera.position = SliceNet.vec3(message["ai_camera"]) + Vector3(0.0, 0.0, 0.15)
	_tick_s = SliceNet.num(message["tick_s"])
	_status = "connected"


func _on_state(message: Dictionary) -> void:
	var cells: Dictionary = message["cells"]
	var channels: Array[PackedByteArray] = []
	for channel: String in ["material", "crack", "glow", "heat"]:
		var packed: Dictionary = cells[channel]
		channels.append(SliceNet.unpack_cells(packed))
	_voxels.show_cells(channels[0], channels[1], channels[2], channels[3])
	_server_tick = SliceNet.num_int(message["tick"])
	var body: Dictionary = message["body"]
	var v: Array = body["vel"]
	var now: Vector3 = SliceNet.vec3(body["pos"])
	_prev_pos = _pos if _have_state else now
	_pos = now
	_speed = Vector2(SliceNet.num(v[0]), SliceNet.num(v[1])).length()
	_work_j = SliceNet.num(body["work_j"])
	_since_state = 0.0
	_have_state = true
	var burning: Array = message["burning"]
	_show_flames(burning)
	var heat: Dictionary = message["heat"]
	_show_vitals(heat)
	var fires: Array = message["fires"]
	_show_fires(fires)
	var vendor: Dictionary = message["vendor"]
	_vendor.position = SliceNet.vec3(vendor["pos"]) + Vector3(0.0, 0.9, 0.0)
	_vendor.rotation.y = SliceNet.num(vendor["yaw"]) - PI / 2.0  # server yaw is from +x; Godot's from -z
	_vendor_state = vendor["state"]
	var room: Dictionary = message["room"]
	var fan: String = "on" if room["fan_on"] else "off"
	var fan_on: bool = room["fan_on"]
	var tripped: bool = room["rack_tripped"]
	_room_panel.show_room(SliceNet.num(room["air_c"]), fan_on, SliceNet.num(room["rack_c"]),
		SliceNet.num(room["rack_trip_c"]), tripped)
	var tank: String = "full" if room["tank_full"] else "spent"
	var ai_state: String = room["ai_state"]
	_room_line = "room air %.1f C   fan intake %.1f C   fan %s   rack %.1f / %.0f C%s\nAI %s   tank %s   exposure %d" % [
		SliceNet.num(room["air_c"]), SliceNet.num(room["intake_c"]), fan,
		SliceNet.num(room["rack_c"]), SliceNet.num(room["rack_trip_c"]), "  TRIPPED" if room["rack_tripped"] else "",
		ai_state, tank, SliceNet.num_int(room["exposure"]),
	]
	if _puddle == null:
		_puddle = _make_puddle(message["puddle"], now.y)
	_state_kb = JSON.stringify(message).length() / 1024.0


## A text bar: grey-box and readable without colour.
static func _bar(fraction: float, width: int) -> String:
	var filled: int = clampi(roundi(fraction * width), 0, width)
	return "#".repeat(filled) + "-".repeat(width - filled)


func _show_vitals(heat: Dictionary) -> void:
	var core: float = SliceNet.num(heat["core_c"])
	var warn: float = SliceNet.num(heat["warn_c"])
	var trip: float = SliceNet.num(heat["trip_c"])
	var start: float = SliceNet.num(heat["start_c"])  # from the body file, not a copy of it here
	var coolant: float = SliceNet.num(heat["coolant"])
	var tripped: bool = heat["tripped"]
	var overdrive: bool = heat["overdrive"]
	var in_puddle: bool = heat["in_puddle"]
	var boiling: bool = SliceNet.num(heat["boiling_w"]) > 0.0  # the server's fact: coolant is boiling off
	_track_core_rate(core)
	var hot: bool = tripped or core >= warn
	var state: String = "TRIPPED: cooling down" if tripped else ("WARN: overheating" if core >= warn else "ok")
	if hot and not in_puddle:
		state += ", standing water cools you"
	_show_cooling(hot, in_puddle, boiling)
	_vitals.text = "core  %5.1f C  [%s]  %s  %s\ncoolant      [%s] %3.0f%%%s\nOverdrive %s   radiant %.1f kW/m2" % [
		core, _bar((core - start) / (trip - start), 24), _trend(), state,
		_bar(coolant, 24), coolant * 100.0, "   (in the puddle: refilling)" if in_puddle else "",
		"ON" if overdrive else "off", SliceNet.num(heat["flux_w_m2"]) / 1000.0,
	]
	# Colour adds to the words, never replaces them.
	_vitals.modulate = Color(1.0, 0.45, 0.35) if tripped or core >= warn else Color.WHITE


## How fast the core is changing, smoothed: the server sends the temperature, the client only differences it.
func _track_core_rate(core: float) -> void:
	if _core_tick >= 0 and _server_tick > _core_tick:
		var rate: float = (core - _core_prev) / (float(_server_tick - _core_tick) * _tick_s)
		_core_rate = lerpf(_core_rate, rate, RATE_SMOOTHING)
	_core_prev = core
	_core_tick = _server_tick


## The trend in words (an arrow as well), never colour alone.
func _trend() -> String:
	if absf(_core_rate) < STEADY_C_S:
		return "= steady"
	return "%s %s %.1f C/s" % ["v" if _core_rate < 0.0 else "^", "cooling" if _core_rate < 0.0 else "heating", absf(_core_rate)]


## Make the water's use visible: its label while the player runs hot, steam while they stand in it and the server
## says coolant is boiling off (the water refills the coolant; the boiling is what cools the core).
func _show_cooling(hot: bool, in_puddle: bool, boiling: bool) -> void:
	_puddle_label.visible = hot and not in_puddle
	if _steam != null:
		_steam.emitting = in_puddle and boiling


## The connection is gone: the cues stop rather than keep showing the last state as if it were current.
func _show_disconnected() -> void:
	_core_rate = 0.0
	if _steam != null:
		_steam.emitting = false
	_puddle_label.visible = false
	_vitals.text = "(no longer updating: disconnected)\n" + _vitals.text


func _show_fires(fires: Array) -> void:
	_fire_lines.clear()
	for entry: Dictionary in fires:
		var name_: String = entry["region"]
		var burning: bool = entry["burning"]
		var burnt_out: bool = entry["burnt_out"]
		var what: String = "burnt out" if burnt_out else ("BURNING" if burning else "skin %.0f C" % SliceNet.num(entry["skin_c"]))
		var _added: bool = _fire_lines.append("%-9s fuel [%s] %s" % [name_, _bar(SliceNet.num(entry["fuel"]), 12), what])


## The puddle: a flat, glossy patch on the floor. Visual only; the server decides who stands in it.
func _make_puddle(xy: Variant, floor_y: float) -> MeshInstance3D:
	var r: Array = xy
	var x0: float = SliceNet.num(r[0])
	var y0: float = SliceNet.num(r[1])
	var x1: float = SliceNet.num(r[2])
	var y1: float = SliceNet.num(r[3])
	var plane: PlaneMesh = PlaneMesh.new()
	plane.size = Vector2(x1 - x0, y1 - y0)
	var water: StandardMaterial3D = StandardMaterial3D.new()
	water.albedo_color = Color(0.12, 0.22, 0.4)
	water.roughness = 0.05
	water.metallic = 0.4
	plane.material = water
	var puddle: MeshInstance3D = MeshInstance3D.new()
	puddle.mesh = plane
	puddle.position = SliceVoxels.to_godot((x0 + x1) / 2.0, (y0 + y1) / 2.0, 0.0) + Vector3(0.0, floor_y + 0.01, 0.0)
	add_child(puddle)
	_style_line_label(_puddle_label)
	_puddle_label.position = Vector3(0.0, 0.6, 0.0)
	_puddle_label.no_depth_test = true  # drawn over the wall beside the puddle, which hid half of it
	_puddle_label.text = "standing water: cools your rig"
	_puddle_label.visible = false
	puddle.add_child(_puddle_label)
	_steam = _make_steam()
	_body.add_child(_steam)
	return puddle


## Steam: pale, rising, fading puffs. Shape and motion carry it, not colour (CPU particles, as the flames are, since
## the Compatibility renderer the slice targets runs them everywhere).
static func _make_steam() -> CPUParticles3D:
	var steam: CPUParticles3D = CPUParticles3D.new()
	var quad: QuadMesh = QuadMesh.new()
	quad.size = Vector2(0.22, 0.22)
	var look: StandardMaterial3D = StandardMaterial3D.new()
	look.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	look.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED
	look.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	look.albedo_color = Color(0.9, 0.92, 0.95, 0.45)
	quad.material = look
	steam.mesh = quad
	steam.amount = 40
	steam.lifetime = 1.4
	steam.emitting = false
	steam.position = Vector3(0.0, 0.2, 0.0)
	steam.emission_shape = CPUParticles3D.EMISSION_SHAPE_SPHERE
	steam.emission_sphere_radius = 0.3
	steam.direction = Vector3.UP
	steam.spread = 25.0
	steam.gravity = Vector3(0.0, 0.6, 0.0)
	steam.initial_velocity_min = 0.3
	steam.initial_velocity_max = 0.7
	steam.scale_amount_min = 0.8
	steam.scale_amount_max = 2.0
	return steam


func _show_flames(burning: Array) -> void:
	var lit: Dictionary = {}
	for entry: Dictionary in burning:
		var region: String = entry["region"]
		lit[region] = true
		if not _flames.has(region):
			_flames[region] = _make_flame(SliceNet.vec3(entry["at"]))
	for region: String in _flames.keys():
		if not lit.has(region):
			var flame: CPUParticles3D = _flames[region]
			flame.queue_free()
			var _gone: bool = _flames.erase(region)


## Purely visual flames. CPUParticles3D, not GPUParticles3D: a handful of emitters costs nothing on the CPU, and it
## behaves the same on every Compatibility driver.
func _make_flame(at: Vector3) -> CPUParticles3D:
	var flame: CPUParticles3D = CPUParticles3D.new()
	var quad: QuadMesh = QuadMesh.new()
	quad.size = Vector2(0.18, 0.18)
	var look: StandardMaterial3D = StandardMaterial3D.new()
	look.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	look.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED
	look.albedo_color = Color(1.0, 0.55, 0.15)
	look.emission_enabled = true
	look.emission = Color(1.0, 0.45, 0.1)
	look.emission_energy_multiplier = 3.0
	quad.material = look
	flame.mesh = quad
	flame.amount = 60
	flame.lifetime = 0.8
	flame.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	flame.emission_box_extents = Vector3(0.25, 0.05, 0.25)
	flame.direction = Vector3.UP
	flame.spread = 15.0
	flame.gravity = Vector3(0.0, 1.5, 0.0)
	flame.initial_velocity_min = 0.4
	flame.initial_velocity_max = 0.9
	flame.scale_amount_min = 0.6
	flame.scale_amount_max = 1.4
	flame.position = at + Vector3(0.0, 0.3, 0.0)
	add_child(flame)
	return flame


func _pressed_once(key: Key) -> bool:
	var down: bool = Input.is_physical_key_pressed(key)
	var was: bool = _keys_down.get(key, false)
	_keys_down[key] = down
	return down and not was


func _on_say(text: String) -> void:
	var said: String = text.strip_edges().left(200)  # the server's MAX_SAY
	if not said.is_empty() and _net.is_connected_to_server():
		_net.send({"type": "say", "text": said, "to": _talk_to})
		_player_label.text = "you, to the %s: %s" % [_listener_name(_talk_to), said]  # an echo, drawn only
		_said_left_s = LINE_S
		_log_event("you -> %s: %s" % [_listener_name(_talk_to), said])
	_say_box.clear()
	_say_box.visible = false
	_say_to.visible = false
	_say_box.release_focus()
	_typing = false


func _read_input(delta: float) -> void:
	_line_left_s = maxf(0.0, _line_left_s - delta)
	_vendor_label.visible = _line_left_s > 0.0
	_ai_line_left_s = maxf(0.0, _ai_line_left_s - delta)
	_ai_label.visible = _ai_line_left_s > 0.0
	_said_left_s = maxf(0.0, _said_left_s - delta)
	_player_label.visible = _said_left_s > 0.0
	if _typing:
		_send_move(Vector2.ZERO, false, delta)  # stand still while typing: the keys are words now
		return
	if _pressed_once(KEY_ENTER):
		_typing = true
		_say_box.visible = true
		_say_to.visible = true
		_say_box.grab_focus()
		return
	if _pressed_once(KEY_SPACE) and _net.is_connected_to_server():
		_net.send({"type": "strike"})
	if Input.is_physical_key_pressed(KEY_Q):
		_orbit_deg += ORBIT_DEG_S * delta
	if Input.is_physical_key_pressed(KEY_E):
		_orbit_deg -= ORBIT_DEG_S * delta
	if _pressed_once(KEY_H):
		_heat_view = not _heat_view
		_voxels.set_show_heat(_heat_view)
	if _pressed_once(KEY_C):
		_cut_away = not _cut_away
	var wish: Vector2 = Vector2(_axis(KEY_D, KEY_A), _axis(KEY_W, KEY_S))
	var kindle: bool = _pressed_once(KEY_F)
	if _args.has("demo"):
		var demo: Array = _demo_input(delta)
		wish = demo[0]
		kindle = demo[1]
	_send_move(wish, Input.is_physical_key_pressed(KEY_SHIFT), delta)
	if kindle and _net.is_connected_to_server():
		_net.send({"type": "kindle"})



func _axis(positive: Key, negative: Key) -> float:
	return float(Input.is_physical_key_pressed(positive)) - float(Input.is_physical_key_pressed(negative))


## --demo: walk forward (east, toward the crate) for 38 server ticks, kindling it at tick 34 on the way. Counted in
## the server's ticks, not the client's seconds: under load the server dilates time, and a wall-clock script once
## kindled after 22 ticks of walking instead of 34, 2 m short of the crate (found by replaying the session log).
func _demo_input(_delta: float) -> Array:
	if not _have_state:
		return [Vector2.ZERO, false]
	if _demo_start_tick < 0:
		_demo_start_tick = _server_tick
	var walked: int = _server_tick - _demo_start_tick
	var kindle_now: bool = walked >= 34 and not _demo_kindled
	if kindle_now:
		_demo_kindled = true
	return [Vector2(0.0, 1.0) if walked < 38 else Vector2.ZERO, kindle_now]  # forward: east at the starting orbit


## Tab switches who the player talks to, typing or not. Engine choice: _input runs before the GUI, so the say box
## never takes Tab for its own focus change.
func _input(event: InputEvent) -> void:
	var key: InputEventKey = event as InputEventKey
	if key != null and key.pressed and not key.echo and key.physical_keycode == KEY_TAB:
		_talk_to = "ai" if _talk_to == "vendor" else "vendor"
		_say_box.placeholder_text = _say_prompt()  # the box says who, where the player is looking while typing
		_say_to.text = _say_heading()  # and so does the label above it, once words are in the box
		get_viewport().set_input_as_handled()


## Who the player's words go to, as the say box shows it.
func _say_prompt() -> String:
	return "say something to the %s, Enter to send (Tab: talk to the %s)" % [_listener_name(_talk_to),
		_listener_name("ai" if _talk_to == "vendor" else "vendor")]


## The label above the say box: who the words go to, whatever is typed.
func _say_heading() -> String:
	return "to the %s (Tab switches)" % _listener_name(_talk_to)


func _listener_name(to: String) -> String:
	return "AI" if to == "ai" else "vendor"


## A held mouse drag orbits and tilts the camera. Engine choice: _unhandled_input, not polling, so a click the chat
## box takes never reaches the camera (Godot offers each event to the UI first). The tilt is drawn only; the orbit,
## like Q/E's, also sets which way WASD walks (camera-relative input), and reaches the server only as a move's dir.
func _unhandled_input(event: InputEvent) -> void:
	var motion: InputEventMouseMotion = event as InputEventMouseMotion
	if motion == null or motion.button_mask == 0:
		return
	_orbit_deg -= motion.relative.x * DRAG_DEG_PER_PX  # drag right, look right (as E)
	_pitch_deg = clampf(_pitch_deg + motion.relative.y * DRAG_DEG_PER_PX, PITCH_MIN_DEG, PITCH_MAX_DEG)


## WASD is relative to the camera: forward is where the camera looks, flattened onto the ground.
func _send_move(wish: Vector2, overdrive: bool, delta: float) -> void:
	if not _net.is_connected_to_server():
		return
	var yaw: float = deg_to_rad(_orbit_deg)
	var forward: Vector2 = Vector2(-sin(yaw), cos(yaw))  # server x, y: orbit 0 faces north (+y)
	var right: Vector2 = Vector2(cos(yaw), sin(yaw))
	var direction: Vector2 = forward * wish.y + right * wish.x
	var message: Dictionary = {
		"type": "move", "dir": [direction.x, direction.y], "effort": 1.0 if direction.length() > 0.0 else 0.0,
		"overdrive": overdrive,
	}
	_since_move += delta
	if message != _last_move or _since_move >= RESEND_S:
		_net.send(message)
		_last_move = message
		_since_move = 0.0


func _place_camera() -> void:
	var target: Vector3 = _body.position + Vector3(0.0, 0.6, 0.0)
	if _args.has("look"):  # a capture aid: aim at a point in server metres, x,y,z (display only)
		var look: String = _args["look"]
		var p: PackedFloat64Array = look.split_floats(",")
		if p.size() == 3:
			target = SliceVoxels.to_godot(p[0], p[1], p[2])
		else:
			push_error("--look needs x,y,z in server metres, got %s" % look)  # once, then the body is the target
			var _dropped: bool = _args.erase("look")
	var yaw: float = deg_to_rad(_orbit_deg)
	var pitch: float = deg_to_rad(_pitch_deg)
	# Behind the body: server -forward is (sin, -cos) in x, y, which is Godot (sin, _, cos).
	var back: Vector3 = Vector3(sin(yaw) * cos(pitch), sin(pitch), cos(yaw) * cos(pitch))
	_camera.position = target + back * CAMERA_DISTANCE_M
	_camera.look_at(target)
	var feet: Vector3 = _body.position - Vector3(0.0, 0.9, 0.0)
	_voxels.set_cut(_cut_away, feet, Vector2(back.x, back.z), feet.y + CUT_HEIGHT_M)
	_room_panel.set_cut(_cut_away, feet, Vector2(back.x, back.z))


func _hud_text() -> String:
	var lines: PackedStringArray = PackedStringArray([
		"%s  %s  %d fps" % [SliceNet.VERSION, _status, Engine.get_frames_per_second()],
		"state %.1f KB/tick   speed %.2f m/s   drive work %.0f J" % [_state_kb, _speed, _work_j],
		"burning: %s   heat view (H): %s   cut-away (C): %s" % [", ".join(PackedStringArray(_flames.keys())),
			"on" if _heat_view else "off", "on" if _cut_away else "off"],
		_room_line,
		"WASD move   Shift Overdrive   F kindle   Space strike   Enter talk   Q/E or drag orbit   vendor: %s" % _vendor_state,
		"talk to (Tab): %s" % _listener_name(_talk_to),
	])
	lines.append_array(_fire_lines)
	lines.append_array(_events)
	return "\n".join(lines)


func _maybe_capture() -> void:
	if not _args.has("capture") or not _have_state:
		return
	_frames_since_state += 1
	var frames: String = _args.get("frames", "60")
	var wanted: int = frames.to_int()
	if _frames_since_state < wanted:
		return
	var path: String = _args["capture"]
	var err: Error = get_viewport().get_texture().get_image().save_png(path)
	print("slice: captured %s (%s)" % [path, error_string(err)])
	get_tree().quit()
