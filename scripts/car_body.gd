class_name CarBody
extends Node3D
## Visual side of the ambulance: materials, livery, hinges, sliding doors, windows, wipers, lamps, beacons, wheels, screens.
## Model space: front axle at z = 0, rear axle at z = 3.665, ground at y = 0, forward = -Z.

signal part_toggled(part: String, open: bool)

const WHEELBASE := 3.665
## hinges: [axis, degrees]   sliding doors: [outward step, travel to the rear]
const HINGES := {
	"Door_FL": [Vector3.UP, -68.0], "Door_FR": [Vector3.UP, 68.0], "Slide_L": [-0.085, 1.33], "Slide_R": [0.085, 1.33],
	"Door_BL": [Vector3.UP, -112.0], "Door_BR": [Vector3.UP, 112.0], "Hood": [Vector3.RIGHT, 52.0]}
const TITLES := {"Door_FL": "Sol ön kapı", "Door_FR": "Sağ ön kapı", "Slide_L": "Sol sürgülü kapı", "Slide_R": "Sağ sürgülü kapı", "Door_BL": "Sol arka kapı", "Door_BR": "Sağ arka kapı", "Hood": "Motor kaputu"}
const FACE := {"L": Vector3.LEFT, "R": Vector3.RIGHT, "B": Vector3.BACK, "F": Vector3(0, 0.5, -0.86), "H": Vector3(0, 0.86, -0.5)}
const ROOMS := ["Int", "Steering", "Pat", "PatFit", "Stretcher", "MirrorIn", "ScreenRadio", "ScreenCluster", "ScreenMon", "ScreenMon2", "BtnSiren", "L_PanelLed", "L_Dome", "L_Cabin"]
const CAB := 1 << 10                 # light layer of the driver's cab
const PAT := 1 << 11                 # light layer of the patient compartment

var meta: Dictionary
var model: Node3D
var nodes := {}
var lib := {}
var lamp := {}                      # node name -> own ShaderMaterials
var hinge := {}                     # name -> {node, t (0..1), target, vel}
var window := {"FL": 0.0, "FR": 0.0}          # 0 closed .. 1 open
var window_target := {"FL": 0.0, "FR": 0.0}
var wheel_order := ["FL", "FR", "RL", "RR"]
var glass_mats: Array[ShaderMaterial] = []
var front_glass: Array[ShaderMaterial] = []
var dark_glass: Array[ShaderMaterial] = []
var wiper_mats := {}
var windscreen: ShaderMaterial

# state set by the vehicle
var low_beam := false
var high_beam := false
var drl := true
var tail := false
var braking := false
var reversing := false
var dome := false                    # reading lamp of the cab
var ward := true                     # ceiling lights of the patient compartment
var left_on := false                 # current flash phase, already blinking
var right_on := false
var turn_l := false
var turn_r := false
var beacon := false                  # blue strobes
var siren := false
var alley := false                   # white work lights of the bar
var wiper_mode := 0                  # 0 off, 1 interval, 2 slow, 3 fast
var wet := 0.0
var steer_wheel := 0.0
var _wp := 0.0                       # wiper phase
var _wt := 0.0                       # pause timer
var _wa := 0.0
var _bt := 0.0                       # beacon clock
var _spots := {}
var fill: OmniLight3D
var fill2: OmniLight3D
var _struts: Array = []
var _lum := {}

func _ready() -> void:
	meta = JSON.parse_string(FileAccess.get_file_as_string("res://models/ambulans.json"))
	model = (load("res://models/ambulans.glb") as PackedScene).instantiate()
	add_child(model)
	_collect(model)
	_materials()
	for k in HINGES:
		hinge[k] = {"node": nodes["P_" + k], "t": 0.0, "target": 0.0, "vel": 0.0, "home": (nodes["P_" + k] as Node3D).position}
		_pick_box(k, nodes[k], nodes["P_" + k])
	_pick_box("Lamp", nodes["Lenses"], model, AABB(Vector3(-0.97, 0.72, -0.96), Vector3(1.94, 0.34, 0.52)))
	for q in ["A", "B"]: var bc := (centre("L_Bcn" + q + "L") + centre("L_Bcn" + q + "R")) * 0.5; _pick_box("Beacon", nodes["Lens_Bar"], model, AABB(bc - Vector3(0.72, 0.13, 0.20), Vector3(1.44, 0.26, 0.40)))
	_pick_box("Steering", nodes["Steering"], nodes["Steering"])
	_pick_box("Siren", nodes["BtnSiren"], model)
	_lights()
	_make_struts()

func _collect(n: Node) -> void:
	nodes[String(n.name)] = n
	for c in n.get_children(): _collect(c)

func _film(m: ShaderMaterial, side: String) -> void:
	m.set_shader_parameter("film", true); m.set_shader_parameter("livery", load("res://textures/livery_%s.png" % side)); m.set_shader_parameter("face", (FACE[side] as Vector3).normalized())

func _mat(key: String) -> Material:
	if lib.has(key): return lib[key]
	var m := ShaderMaterial.new(); var t: Array = MatTable.T.get(key, [Vector3(0.5, 0, 0.5), 0.0, 0.5, 0.0, 0.0, 0.0, 1000.0])
	if key.begins_with("paint") and not key in ["paint_in", "paint_d"]:
		m.shader = preload("res://shaders/paint.gdshader")
		m.set_shader_parameter("col", Vector3(0.70, 0.705, 0.71)); m.set_shader_parameter("flop", Vector3(0.63, 0.64, 0.65)); m.set_shader_parameter("metal", 0.0); m.set_shader_parameter("rough", 0.42); m.set_shader_parameter("flake", 0.0)
		if key.length() == 7: _film(m, key[6])
	elif key.begins_with("glass") or key in ["lens", "lens_red", "lens_blue", "clear_pl"]:
		m.shader = preload("res://shaders/glass.gdshader")
		var g: Array = {"glass": [Vector3(0.010, 0.017, 0.020), 0.55], "glass_c": [Vector3(0.020, 0.028, 0.032), 0.16], "lens": [Vector3(0.002, 0.002, 0.003), 0.08], "lens_red": [Vector3(0.12, 0.004, 0.004), 0.62], "lens_blue": [Vector3(0.002, 0.012, 0.24), 0.74], "clear_pl": [Vector3(0.30, 0.32, 0.33), 0.45]}.get(key, [Vector3(0.0045, 0.0048, 0.0055), 0.93])
		m.set_shader_parameter("tint", g[0]); m.set_shader_parameter("opacity", g[1]); m.set_shader_parameter("spec", 0.25 if key == "lens" else 0.40)
		if key.begins_with("glass_d"): _film(m, key[8]); dark_glass.append(m)
		if key != "glass_c" and key != "clear_pl": glass_mats.append(m)
	elif key == "mirror":
		var s := StandardMaterial3D.new(); s.metallic = 1.0; s.roughness = 0.02; s.albedo_color = Color(0.86, 0.88, 0.9); lib[key] = s; return s
	else:
		m.shader = preload("res://shaders/part.gdshader")
		m.set_shader_parameter("col", t[0]); m.set_shader_parameter("metal", t[1]); m.set_shader_parameter("rough", t[2]); m.set_shader_parameter("coat", t[3])
		m.set_shader_parameter("grain", t[5]); m.set_shader_parameter("grain_scale", t[6])
		if key == "floor_g": m.set_shader_parameter("speck", 0.7)
		if key in ["fabric", "fabric_g", "headl", "belt", "medred", "net"]: m.set_shader_parameter("weave", 0.8)
		if key in ["led_low", "fog", "rev"]: m.set_shader_parameter("ribs", 0.35)
		if key in ["clad", "clad2", "tyre", "tyre_txt", "black", "dark", "under"]: m.set_shader_parameter("spec", 0.28 if key != "dark" else 0.05)
		if key == "fabric_g": m.set_shader_parameter("pattern", 1.0)
		if key == "gloss": m.set_shader_parameter("coat", 0.45)
		if key == "icon": m.set_shader_parameter("emis", 0.35)
	lib[key] = m
	return m

func _variant(key: String, tag: String, ao_pow: float, ao_min: float) -> Material:
	var id := key + "@" + tag
	if not lib.has(id):
		var b := _mat(key)
		if b is ShaderMaterial and b.shader != preload("res://shaders/glass.gdshader"): b = b.duplicate(); b.set_shader_parameter("ao_pow", ao_pow); b.set_shader_parameter("ao_min", ao_min)
		lib[id] = b
	return lib[id]

func _materials() -> void:
	for n in nodes.values():
		if not n is MeshInstance3D: continue
		var mi := n as MeshInstance3D; mi.lod_bias = 6.0; var nm := String(mi.name)
		for i in mi.mesh.get_surface_count():
			var key: String = mi.mesh.surface_get_material(i).resource_name if mi.mesh.surface_get_material(i) else "trim"
			var m := _mat(key)
			if nm.begins_with("L_"):
				m = m.duplicate(); m.set_shader_parameter("ao_min", 0.35); lamp[nm] = lamp.get(nm, []) + [m]
			elif nm in ["Glass_FL", "Glass_FR", "Door_FL", "Door_FR"] and key == "glass": m = m.duplicate(); m.set_shader_parameter("opacity", 0.50); glass_mats.append(m); front_glass.append(m)
			elif nm == "Glass_Windshield": m = m.duplicate(); m.set_shader_parameter("opacity", 0.50); front_glass.append(m); windscreen = m; glass_mats.append(m)
			elif nm.begins_with("Wiper_"): m = m.duplicate(); wiper_mats[nm] = wiper_mats.get(nm, []) + [m]
			elif nm in ROOMS:
				m = _variant(key, "in" + ("c" if nm in ["Int", "Steering"] else "p"), 0.75, 0.05)
				if m is ShaderMaterial: m.set_shader_parameter("amb", 0.95 if nm in ["Int", "Steering"] else 0.36)
			elif (nm.begins_with("Door") or nm.begins_with("Slide")) and not key.begins_with("paint_") and key != "paint": m = _variant(key, "door", 0.26, 0.30)
			elif nm == "Under":
				m = _variant(key, "under", 1.0, 0.0)
				if key in ["chrome", "steel", "alu", "satin", "rust"]: m.set_shader_parameter("col", Vector3(0.13, 0.13, 0.135)); m.set_shader_parameter("rough", 0.55)
			elif nm == "Engine" and key in ["alu", "chrome"]: m = _variant(key, "eng", 0.6, 0.0); m.set_shader_parameter("col", Vector3(0.26, 0.265, 0.27)); m.set_shader_parameter("rough", 0.5)
			mi.set_surface_override_material(i, m)
		if nm.begins_with("Glass") or nm.begins_with("Lens") or nm.begins_with("MirLens"): mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var p := []; var a := []; var r := []; var l := []; var mx := []
	for w in ["Wiper_1", "Wiper_2"]:
		var t: Dictionary = meta[w].table
		p.append(_v(meta[w].pivot)); a.append(_v(t.axis)); r.append(_v(t.ref)); l.append(Vector2(t.len[0], t.len[1])); mx.append(deg_to_rad((t.q.size() - 1) * t.step))
		for m in wiper_mats[w]: m.set_shader_parameter("flex_r", Vector2(t.len[0], t.len[1]))
	windscreen.set_shader_parameter("wipers", 1); windscreen.set_shader_parameter("wpiv", p); windscreen.set_shader_parameter("wax", a); windscreen.set_shader_parameter("wref", r); windscreen.set_shader_parameter("wlen", l); windscreen.set_shader_parameter("wmax", mx)

static func _v(a: Array) -> Vector3: return Vector3(a[0], a[1], a[2])

func _pick_box(key: String, mesh: MeshInstance3D, parent: Node3D, fixed := AABB()) -> void:
	var a := Area3D.new(); a.collision_layer = 16; a.collision_mask = 0; a.monitoring = false; a.set_meta("part", key)
	var bb := mesh.get_aabb() if fixed.size == Vector3.ZERO else fixed; parent.add_child(a)
	var sh := CollisionShape3D.new(); var b := BoxShape3D.new(); a.add_child(sh); sh.shape = b
	var off := mesh.position if mesh != parent and fixed.size == Vector3.ZERO else Vector3.ZERO
	b.size = bb.size.max(Vector3(0.03, 0.03, 0.03)); sh.position = bb.get_center() + off

func set_screens(tex: Dictionary) -> void:
	for k in tex:
		var m := StandardMaterial3D.new(); m.albedo_color = Color(0.01, 0.01, 0.012); m.roughness = 0.22; m.metallic_specular = 0.12; m.emission_enabled = true; m.emission_texture = tex[k]; m.emission = Color.BLACK; m.emission_operator = BaseMaterial3D.EMISSION_OP_ADD; m.emission_energy_multiplier = 1.0; m.cull_mode = BaseMaterial3D.CULL_DISABLED
		(nodes[k] as MeshInstance3D).set_surface_override_material(0, m)

## centre of a part in model space
func centre(n: String) -> Vector3:
	var mi: MeshInstance3D = nodes[n]; var t := mi.transform; var q := mi.get_parent()
	while q != model and q is Node3D: t = (q as Node3D).transform * t; q = q.get_parent()
	return t * mi.get_aabb().get_center()

func _spot(key: String, pos: Vector3, dir: Vector3, col: Color, range_: float, angle: float, energy: float, shadow := false) -> void:
	var s := SpotLight3D.new(); model.add_child(s); s.position = pos; s.look_at_from_position(model.to_global(pos), model.to_global(pos + dir), Vector3.UP if absf(dir.normalized().y) < 0.9 else Vector3.RIGHT)
	s.light_color = col; s.spot_range = range_; s.spot_angle = angle; s.spot_angle_attenuation = 0.8; s.spot_attenuation = 1.1; s.light_energy = 0.0; s.shadow_enabled = shadow; s.visible = false; s.light_specular = 0.6
	_spots[key] = [s, energy]

func _omni(key: String, pos: Vector3, col: Color, range_: float, energy: float, layer: int, att := 1.0) -> OmniLight3D:
	var o := OmniLight3D.new(); model.add_child(o); o.position = pos; o.omni_range = range_; o.omni_attenuation = att; o.light_color = col; o.light_energy = 0.0; o.visible = false; o.light_cull_mask = layer; o.light_specular = 0.3; _spots[key] = [o, energy]; return o

func _lights() -> void:
	for s in [-1, 1]:
		var k := "L" if s < 0 else "R"
		var lo := centre("L_Low_" + k); var hi := centre("L_High_" + k); var ta := centre("L_Tail_" + k); var fi := centre("L_IndFront_" + k)
		_spot("low" + k, lo + Vector3(0, 0, -0.10), Vector3(s * 0.04, -0.070, -1), Color(1.0, 0.95, 0.86), 80, 36, 62, true)
		_spot("high" + k, hi + Vector3(0, 0, -0.10), Vector3(0, -0.008, -1), Color(1.0, 0.95, 0.87), 260, 17, 260)
		_spot("rev" + k, ta + Vector3(0, 0, 0.12), Vector3(0, -0.35, 1), Color(1, 1, 1), 12, 55, 4)
		_spot("tail" + k, ta + Vector3(0, 0, 0.12), Vector3(s * 0.2, -0.25, 1), Color(1, 0.05, 0.03), 7, 70, 1.0)
		_spot("ind" + k + "f", fi + Vector3(s * 0.06, 0, -0.08), Vector3(s * 0.8, -0.3, -1), Color(1, 0.45, 0.05), 5, 65, 0.7)
		_spot("ind" + k + "r", ta + Vector3(s * 0.04, 0, 0.12), Vector3(s * 0.6, -0.3, 1), Color(1, 0.45, 0.05), 5, 65, 0.7)
		for f in ["A", "B"]:                                            # strobe light on the surroundings (bar in front / behind)
			var b := centre("L_Bcn" + f + k); _omni("bcn" + f + k, b + Vector3(s * 0.55, 0.22, -0.30 if f == "A" else 0.40), Color(0.07, 0.20, 1.0), 13.0, 2.2, 1, 0.9)
	_spot("alleyF", centre("L_AlleyF") + Vector3(0, 0.02, -0.12), Vector3(0, -0.42, -1), Color(1, 0.98, 0.94), 26, 58, 9); _spot("alleyR", centre("L_AlleyR") + Vector3(0, 0.02, 0.12), Vector3(0, -0.62, 1), Color(1, 0.98, 0.94), 18, 62, 7)
	for k in ["alleyF", "alleyR"]: (_spots[k][0] as SpotLight3D).light_cull_mask = 1
	for q in nodes: if q.begins_with("Glass_"): (nodes[q] as MeshInstance3D).layers = 1 << 12      # panes: sun and sky only, the roof lamps would fog them up
	_spot("plate", centre("L_Plate") + Vector3(0, 0, 0.03), Vector3(0, -1, -0.25), Color(1, 0.97, 0.9), 0.7, 60, 0.4)
	_omni("dome", Vector3(0, 1.86, 0.82), Color(1, 0.94, 0.84), 2.0, 0.6, CAB)
	for i in 3: _omni("ward%d" % i, Vector3(0.0, 2.12, 1.95 + i * 1.05), Color(0.97, 0.985, 1.0), 2.7, 0.42, PAT, 0.7)
	_omni("dash", Vector3(-0.30, 1.42, 0.62), Color(1.0, 0.55, 0.40), 0.9, 0.05, CAB)
	fill = _omni("fill", Vector3(0, 1.62, 0.70), Color(0.92, 0.96, 1.0), 2.6, 0.0, CAB, 0.5); fill.light_specular = 0.1; fill.visible = true      # daylight bounced around the rooms
	fill2 = _omni("fill2", Vector3(0, 1.70, 3.0), Color(0.92, 0.96, 1.0), 3.4, 0.0, PAT, 0.5); fill2.light_specular = 0.1; fill2.visible = true
	for n in ["Int", "Steering", "MirrorIn", "BtnSiren", "ScreenRadio", "ScreenCluster", "L_PanelLed", "L_Dome"]: (nodes[n] as MeshInstance3D).layers = CAB
	for n in ["PatFit", "Stretcher", "ScreenMon", "ScreenMon2", "L_Cabin"]: (nodes[n] as MeshInstance3D).layers = PAT
	(nodes["Pat"] as MeshInstance3D).layers = CAB | PAT
	for n in ["Door_FL", "Door_FR"]: (nodes[n] as MeshInstance3D).layers = 1 | CAB
	for n in ["Slide_L", "Slide_R", "Door_BL", "Door_BR"]: (nodes[n] as MeshInstance3D).layers = 1 | PAT

func _make_struts() -> void:
	for s in [-1, 1]:
		var a := Vector3(s * 0.70, 1.00, -0.12); var c := Vector3(s * 0.62, 1.235, -0.42); var piv := _v(meta.Hood.pivot); var pair := []
		for r in [0.0095, 0.0045]:
			var m := MeshInstance3D.new(); var cy := CylinderMesh.new(); cy.top_radius = r; cy.bottom_radius = r; cy.height = 1.0; cy.radial_segments = 20; cy.rings = 1; m.mesh = cy
			var mt := StandardMaterial3D.new(); mt.albedo_color = Color(0.03, 0.03, 0.03) if r > 0.006 else Color(0.75, 0.75, 0.78); mt.metallic = 0.2 if r > 0.006 else 1.0; mt.roughness = 0.35; m.material_override = mt; m.visible = false; model.add_child(m); pair.append(m)
		_struts.append({"h": "Hood", "a": a, "b": c - piv, "m": pair, "l0": a.distance_to(c)})

func toggle(part: String) -> void:
	if not hinge.has(part): return
	var h: Dictionary = hinge[part]; h.target = 0.0 if h.target > 0.5 else 1.0
	part_toggled.emit(part, h.target > 0.5)

func any_open() -> Array:
	var r := []
	for k in hinge: if hinge[k].t > 0.02: r.append(k)
	return r

func _glow(node: String, on: float, col: Color, energy: float, dt: float, speed := 26.0) -> float:
	var v: float = lerpf(_lum.get(node, 0.0), on, 1.0 - exp(-speed * dt)); _lum[node] = v
	for m in lamp.get(node, []): m.set_shader_parameter("emis_col", Vector3(col.r, col.g, col.b)); m.set_shader_parameter("emis", v * energy)
	return v

## energy per lamp node
func _light(key: String, on: float) -> void:
	var s: Array = _spots[key]; s[0].light_energy = s[1] * on; s[0].visible = on > 0.01

## the leaf first swings out of the opening, then rolls along its rail towards the rear
func _slide_offset(k: String, t: float) -> Vector3:
	var h: Array = HINGES[k]; return Vector3(h[0] * smoothstep(0.0, 0.13, t), 0.0, h[1] * maxf(t - 0.06, 0.0) / 0.94)

func _process(dt: float) -> void:
	for k in hinge:
		var h: Dictionary = hinge[k]
		if h.t == h.target and h.vel == 0.0: continue
		var acc: float = (h.target - h.t) * (30.0 if HINGES[k][0] is Vector3 else 13.0) - h.vel * (9.5 if HINGES[k][0] is Vector3 else 6.4)
		h.vel += acc * dt; h.t += h.vel * dt
		if h.t < 0.0: h.t = 0.0; h.vel = 0.0
		if absf(h.t - h.target) < 0.0005 and absf(h.vel) < 0.004: h.t = h.target; h.vel = 0.0
		if HINGES[k][0] is Vector3: (h.node as Node3D).basis = Basis(HINGES[k][0], deg_to_rad(HINGES[k][1]) * h.t)
		else: (h.node as Node3D).position = h.home + _slide_offset(k, h.t)
	for s in _struts:
		var h: Dictionary = hinge[s.h]; var vis: bool = h.t > 0.015
		for m in s.m: m.visible = vis
		if vis:
			var b: Vector3 = (h.node as Node3D).transform * (s.b as Vector3); var a: Vector3 = s.a; var ln := a.distance_to(b); var d := (b - a) / ln
			var tube := minf(s.l0 * 0.92, ln * 0.62)
			for i in 2:
				var L: float = tube if i == 0 else ln; var y := d; var x := y.cross(Vector3.FORWARD).normalized(); var z := x.cross(y)
				s.m[i].transform = Transform3D(Basis(x, y * L, z), a + d * L * 0.5)
	for k in window:
		if window[k] == window_target[k]: continue
		window[k] = move_toward(window[k], window_target[k], dt * 0.32)
		_place_window(k)
	_wipers(dt); _beacons(dt)
	# lamps
	var b := 1.0 if braking else 0.0; var W := Color(1.0, 0.95, 0.88); var amber := Color(1.0, 0.36, 0.02); var red := Color(1.0, 0.02, 0.008); var side := tail or low_beam
	for s in ["L", "R"]:
		var ind: bool = left_on if s == "L" else right_on
		_glow("L_DRL_" + s, 1.0 if drl or low_beam else 0.0, Color(0.95, 0.97, 1.0), 2.6, dt)
		_light("low" + s, _glow("L_Low_" + s, 1.0 if low_beam else 0.0, W, 5.0, dt))
		_light("high" + s, _glow("L_High_" + s, 1.0 if high_beam else 0.0, W, 7.0, dt))
		_glow("L_Tail_" + s, maxf(b, 0.42 if side else 0.0), red, 2.2, dt)
		_light("tail" + s, _glow("L_Brake_" + s, maxf(b, 0.20 if side else 0.0), red, 2.6, dt))
		_light("rev" + s, _glow("L_Rev_" + s, 1.0 if reversing else 0.0, Color(1, 1, 1), 4.0, dt))
		var f := _glow("L_IndMirror_" + s, 1.0 if ind else 0.0, amber, 5.0, dt)
		_glow("L_IndFront_" + s, 1.0 if ind else 0.0, amber, 5.5, dt); _glow("L_IndRear_" + s, 1.0 if ind else 0.0, amber, 6.0, dt)
		_light("ind" + s + "f", f); _light("ind" + s + "r", f)
	_glow("L_Brake3", b, red, 2.8, dt); _glow("L_Marker_L", 1.0 if side else 0.0, amber, 1.6, dt); _light("plate", _glow("L_Plate", 1.0 if side else 0.0, Color(1, 0.97, 0.9), 2.0, dt))
	_light("alleyF", _glow("L_AlleyF", 1.0 if alley else 0.0, Color.WHITE, 5.0, dt)); _light("alleyR", _glow("L_AlleyR", 1.0 if alley else 0.0, Color.WHITE, 5.0, dt))
	var cab: bool = hinge.Door_FL.t > 0.03 or hinge.Door_FR.t > 0.03; var back: bool = hinge.Slide_L.t > 0.03 or hinge.Slide_R.t > 0.03 or hinge.Door_BL.t > 0.03 or hinge.Door_BR.t > 0.03
	_light("dome", _glow("L_Dome", 1.0 if dome or cab else 0.0, Color(1, 0.94, 0.84), 3.0, dt, 5.0)); _light("dash", 1.0)
	var w := _glow("L_Cabin", 1.0 if ward or back else 0.0, Color(0.97, 0.985, 1.0), 2.6, dt, 7.0)
	for i in 3: _light("ward%d" % i, w)
	(nodes["Steering"] as Node3D).basis = Basis(_v(meta.Steering.axis).normalized(), steer_wheel)
	for m in glass_mats: m.set_shader_parameter("wet", wet)

## double flash, sides alternate, front and rear bars offset; the body flashers follow their side
func _beacons(dt: float) -> void:
	_bt = fmod(_bt + dt, 0.84) if beacon else 0.0; var blue := Color(0.04, 0.16, 1.0); var ph := _bt / 0.42
	for s in ["L", "R"]:
		var u := fmod(ph + (0.0 if s == "L" else 1.0), 2.0); var fl := 1.0 if beacon and (u < 0.22 or (u > 0.36 and u < 0.58)) else 0.0; var v := fmod(u + 0.72, 2.0); var fr := 1.0 if beacon and (v < 0.22 or (v > 0.36 and v < 0.58)) else 0.0
		_light("bcnA" + s, _glow("L_BcnA" + s, fl, blue, 13.0, dt, 60.0)); _light("bcnB" + s, _glow("L_BcnB" + s, fr, blue, 13.0, dt, 60.0))
		if s == "L": _glow("L_BcnS_FL", fl, blue, 11.0, dt, 60.0); _glow("L_BcnS_RL", fl, blue, 11.0, dt, 60.0)
		else: _glow("L_BcnS_SL", fl, blue, 11.0, dt, 60.0); _glow("L_BcnS_RL2", fl, blue, 11.0, dt, 60.0)
	_glow("L_PanelLed", 1.0 if beacon or siren else 0.12, Color(1.0, 0.10, 0.05) if siren else Color(0.25, 0.55, 1.0), 2.2, dt)
	for m in [_btn()]: m.set_shader_parameter("emis_col", Vector3(1.0, 0.05, 0.03)); m.set_shader_parameter("emis", 0.9 if siren else 0.03)
var _btn_mat: ShaderMaterial
func _btn() -> ShaderMaterial:
	if _btn_mat == null: _btn_mat = (nodes["BtnSiren"] as MeshInstance3D).get_surface_override_material(0).duplicate(); (nodes["BtnSiren"] as MeshInstance3D).set_surface_override_material(0, _btn_mat)
	return _btn_mat

## seen from the seats the tint must hardly darken the view. 0 outside, 1 driver, 2 patient compartment
func set_inside(m: int) -> void:
	for g in front_glass: g.set_shader_parameter("opacity", 0.12 if m > 0 else 0.50)
	for g in dark_glass: g.set_shader_parameter("opacity", 0.55 if m > 0 else 0.93)

func _place_window(k: String) -> void:
	var g: Node3D = nodes["Glass_" + k]; var t: float = window[k]; var s := -1.0 if k[1] == "L" else 1.0
	if not g.has_meta("home"): g.set_meta("home", g.position)
	g.position = (g.get_meta("home") as Vector3) + Vector3(s * 0.050 * t, -0.56 * t, 0.0)
	g.visible = t < 0.985

func _wipers(dt: float) -> void:
	var p: float = [1.4, 1.4, 1.4, 0.95][wiper_mode]; var on := wiper_mode > 0
	if _wt > 0.0: _wt -= dt
	if (on and _wt <= 0.0) or _wp > 0.0:
		_wp += dt / p
		if _wp >= 1.0:
			_wp = 0.0 if not on or wiper_mode == 1 else fmod(_wp, 1.0)
			if wiper_mode == 1: _wt = 2.6
	_wa = move_toward(_wa, 1.0 if on or _wp > 0.0 else 0.0, dt * (3.0 if on else 0.35))
	windscreen.set_shader_parameter("wphase", _wp); windscreen.set_shader_parameter("wperiod", p); windscreen.set_shader_parameter("wactive", _wa)
	for w in ["Wiper_1", "Wiper_2"]:
		var t: Dictionary = meta[w].table; var a: float = (0.5 - 0.5 * cos(TAU * _wp)) * (t.q.size() - 1); var i := int(a); var j := mini(i + 1, t.q.size() - 1)
		var q0 := Quaternion(t.q[i][0], t.q[i][1], t.q[i][2], t.q[i][3]).normalized(); var q1 := Quaternion(t.q[j][0], t.q[j][1], t.q[j][2], t.q[j][3]).normalized()
		var bs := Basis(q0.slerp(q1, a - i)); (nodes[w] as Node3D).basis = bs; var fx := PackedFloat32Array(); fx.resize(12)
		for n in 12: fx[n] = lerpf(t.flex[i][n], t.flex[j][n], a - i)
		for m in wiper_mats[w]: m.set_shader_parameter("flex", fx); m.set_shader_parameter("flex_ax", bs.inverse() * _v(t.axis).normalized())

## y = wheel centre height in model space, steer about +Y, spin about the axle (rolling forward is positive)
func set_wheel(key: String, y: float, steer: float, spin: float) -> void:
	var c := _v(meta.wheels[key]); c.y = y
	var hb := Basis(Vector3.UP, steer)
	(nodes["Hub_" + key] as Node3D).transform = Transform3D(hb, c)
	(nodes["Wheel_" + key] as Node3D).transform = Transform3D(hb * Basis(Vector3.RIGHT, -spin), c)
