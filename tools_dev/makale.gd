extends Node3D
## Pictures of the README article:  godot res://tools_dev/makale.tscn -- out_dir [name,name...]
## White studio for shape and parts, dark studio for the lamps.  Every picture is a plain render of the model.
const N := "natural"
var car: CarBody
var cam: Camera3D
var we: WorldEnvironment
var ak: Environment
var ka: Environment
var stage: Node3D
var zemin: MeshInstance3D
var out := ""

func _enter_tree() -> void: RenderingServer.set_debug_generate_wireframes(true)

func _ready() -> void:
	var a := OS.get_cmdline_user_args(); out = a[0]; var only := a[1].split(",") if a.size() > 1 else PackedStringArray()
	get_window().size = Vector2i(1600, 900); get_window().content_scale_mode = Window.CONTENT_SCALE_MODE_DISABLED
	we = WorldEnvironment.new(); add_child(we); ak = Studio.environment(); we.environment = ak; stage = Studio.stage(); add_child(stage)
	ka = Environment.new(); ka.background_mode = Environment.BG_COLOR; ka.background_color = Color(0.006, 0.008, 0.014); ka.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; ka.ambient_light_color = Color(0.62, 0.68, 0.82); ka.ambient_light_energy = 0.55
	ka.tonemap_mode = Environment.TONE_MAPPER_AGX; ka.tonemap_exposure = 1.5; ka.glow_enabled = true; ka.glow_intensity = 0.8; ka.glow_bloom = 0.05; ka.glow_hdr_threshold = 1.0; ka.ssr_enabled = true; ka.ssao_enabled = true; ka.volumetric_fog_enabled = true; ka.volumetric_fog_density = 0.004; ka.volumetric_fog_ambient_inject = 0.0
	zemin = MeshInstance3D.new(); var pm := PlaneMesh.new(); pm.size = Vector2(120, 120); zemin.mesh = pm; var zm := StandardMaterial3D.new(); zm.albedo_color = Color(0.10, 0.105, 0.115); zm.roughness = 0.5; zemin.material_override = zm; add_child(zemin); zemin.visible = false
	car = CarBody.new(); add_child(car); car.fill.light_energy = 0.30; car.fill2.light_energy = 0.30
	var sc: Node = load("res://scripts/screens.gd").new(); add_child(sc); sc.attach(car, null)
	cam = Camera3D.new(); add_child(cam); cam.current = true
	for i in 6: await get_tree().process_frame
	for n: String in ["Ext", "Lens_Bar", "Antenna"]: if car.nodes.has(n): print(n, " ", (car.nodes[n] as MeshInstance3D).get_aabb())
	var kare := {
		"kapak": func() -> void: _karanlik(true); car.beacon = true; car.drl = true; car.tail = true; _bak(Vector3(-5.4, 1.25, -6.6), Vector3(0.1, 1.34, 1.1), 27.0),
		"on_capraz": func() -> void: _bak(Vector3(-5.6, 2.0, -6.4), Vector3(0, 1.28, 1.7), 26.0),
		"arka_capraz": func() -> void: _bak(Vector3(5.6, 2.2, 10.0), Vector3(0, 1.28, 2.2), 27.0),
		"tel_kafes": func() -> void: get_viewport().debug_draw = Viewport.DEBUG_DRAW_WIREFRAME; _bak(Vector3(-3.3, 1.75, -3.9), Vector3(-0.25, 1.15, 0.15), 30.0),
		"patlatilmis": _patlat,
		"kapilar": func() -> void: _ac(["Door_FL", "Door_FR", "Slide_L", "Slide_R", "Door_BL", "Door_BR", "Hood"]); _bak(Vector3(-6.4, 3.0, -5.6), Vector3(-0.2, 1.2, 2.1), 31.0),
		"kapilar_arka": func() -> void: _ac(["Door_FL", "Door_FR", "Slide_L", "Slide_R", "Door_BL", "Door_BR"]); _bak(Vector3(4.6, 2.5, 10.4), Vector3(0, 1.25, 3.0), 31.0),
		"far": func() -> void: _bak(Vector3(-1.75, 1.05, -2.25), Vector3(-0.62, 0.86, -0.72), 24.0),
		"stop": func() -> void: _bak(Vector3(-1.9, 1.25, 6.9), Vector3(-0.72, 1.05, 5.0), 26.0),
		"jant": func() -> void: _bak(Vector3(-2.55, 0.72, -0.75), Vector3(-0.86, 0.40, 0.0), 32.0),
		"ayna": func() -> void: _bak(Vector3(-2.1, 1.72, -1.25), Vector3(-0.98, 1.45, 0.18), 24.0),
		"tepe": func() -> void: _karanlik(true); car.beacon = true; _bak(Vector3(-2.2, 3.3, -1.3), Vector3(0.0, 2.62, 1.45), 24.0),
		"motor": func() -> void: _ac(["Hood"]); _bak(Vector3(-0.75, 2.35, -2.35), Vector3(0, 0.98, -0.45), 42.0),
		"alt": func() -> void: stage.visible = false; _bak(Vector3(-3.6, -3.6, -2.4), Vector3(0, 0.55, 2.0), 40.0),
		"kokpit": func() -> void: car.set_inside(1); _bak(Vector3(0.0, 1.78, 1.18), Vector3(0.0, 1.27, 0.1), 52.0),
		"gosterge": func() -> void: car.set_inside(1); _bak(Vector3(-0.40, 1.60, 0.92), Vector3(-0.41, 1.30, 0.28), 40.0),
		"hasta": func() -> void: car.set_inside(2); _bak(Vector3(0.42, 1.92, 4.62), Vector3(-0.28, 1.22, 2.0), 62.0),
		"monitor": func() -> void: car.set_inside(2); _bak(Vector3(0.20, 1.66, 3.62), Vector3(-0.66, 1.51, 3.60), 40.0),
		"defib": func() -> void: car.set_inside(2); _bak(Vector3(0.30, 1.86, 1.86), Vector3(-0.60, 1.70, 1.60), 34.0),
		"oksijen": func() -> void: car.set_inside(2); _bak(Vector3(0.52, 1.80, 3.75), Vector3(-0.72, 1.25, 4.62), 52.0),
		"koltuk": func() -> void: car.set_inside(2); _bak(Vector3(-0.35, 1.75, 4.5), Vector3(0.62, 1.05, 2.75), 60.0),
		"sedye": func() -> void: _yalniz(["Stretcher"]); _yakin("Stretcher", Vector3(-1.35, 0.95, -1.5), 32.0),
		"motor_blok": func() -> void: _yalniz(["Engine"]); _yakin("Engine", Vector3(-1.0, 0.9, -1.4), 34.0),
		"direksiyon": func() -> void: _yalniz(["Steering"]); _yakin("Steering", Vector3(-0.45, 0.55, 1.2), 30.0),
		"kabin_ic": func() -> void: _yalniz(["Int", "Steering", "ScreenCluster", "ScreenRadio", "BtnSiren"]); _yakin("Int", Vector3(-1.1, 1.2, 1.5), 36.0),
		"hasta_ic": func() -> void: _yalniz(["PatFit", "Stretcher", "ScreenMon", "ScreenMon2"]); _yakin("PatFit", Vector3(1.6, 1.1, 1.1), 34.0),
		"isik_uzun": func() -> void: _karanlik(false); car.low_beam = true; car.high_beam = true; _bak(Vector3(-5.4, 1.5, -6.6), Vector3(0, 1.28, 1.3), 27.0),
		"isik_sinyal": func() -> void: _karanlik(false); car.left_on = true; car.right_on = true; car.tail = true; _bak(Vector3(-5.4, 1.5, -6.6), Vector3(0, 1.28, 1.3), 27.0),
		"isik_fren": func() -> void: _karanlik(false); car.braking = true; car.reversing = true; car.tail = true; _bak(Vector3(-4.2, 1.6, 11.0), Vector3(0, 1.28, 3.0), 27.0),
		"isik_calisma": func() -> void: _karanlik(false); car.alley = true; car.tail = true; car.beacon = true; _bak(Vector3(-6.6, 2.6, 8.6), Vector3(0, 1.28, 2.2), 32.0),
		"orto_sol": func() -> void: _orto(Vector3(-25, 1.45, 2.056), -90.0, 3.75),
		"orto_on": func() -> void: _orto(Vector3(0, 1.45, -25), 180.0, 3.75),
		"orto_arka": func() -> void: _orto(Vector3(0, 1.45, 25), 0.0, 3.75),
		"orto_ust": func() -> void: _orto(Vector3(0, 25, 2.056), 0.0, 3.75); cam.global_transform = Transform3D(Basis(Vector3(0, 0, 1), Vector3(1, 0, 0), Vector3(0, 1, 0)), Vector3(0, 25, 2.056)),
	}
	for ad: String in kare:
		if not only.is_empty() and not ad in only: continue
		_sifirla(); (kare[ad] as Callable).call()
		var t := 0.0
		while t < 0.5: await get_tree().process_frame; t += get_process_delta_time()
		if car.beacon: while fmod(car._bt / 0.42, 1.0) < 0.12 or fmod(car._bt / 0.42, 1.0) > 0.2: await get_tree().process_frame
		for i in 2: await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png("%s/m_%s.png" % [out, ad]); print("KARE ", ad)
	get_tree().quit()

func _sifirla() -> void:
	get_viewport().debug_draw = Viewport.DEBUG_DRAW_DISABLED; _karanlik(false); we.environment = ak; stage.visible = true; _golge(true); zemin.visible = false
	for l: String in ["low_beam", "high_beam", "tail", "braking", "reversing", "left_on", "right_on", "beacon", "alley", "ward"]: car.set(l, false)
	car.drl = true; car.set_inside(0); car.model.position = Vector3.ZERO
	for h: String in CarBody.HINGES: car.hinge[h].target = 0.0; car.hinge[h].t = 0.001
	for n: Node3D in car.nodes.values(): n.visible = true
	for k: String in _ev: (car.nodes[k] as Node3D).position = _ev[k]
	_ev = {}

func _karanlik(sis: bool) -> void: we.environment = ka; stage.visible = false; zemin.visible = true; ka.volumetric_fog_enabled = sis
func _bak(p: Vector3, h: Vector3, f: float) -> void: cam.set_perspective(f, 0.03, 300.0); cam.look_at_from_position(p, h)
func _orto(p: Vector3, y: float, boy: float) -> void: cam.set_orthogonal(boy, 0.1, 60.0); cam.position = p; cam.rotation = Vector3(0, deg_to_rad(y), 0)
func _ac(l: Array) -> void: for h: String in l: car.hinge[h].target = 1.0; car.hinge[h].t = 0.999
func _yalniz(l: Array) -> void:
	for n: Node in car.nodes.values(): if n is MeshInstance3D: (n as Node3D).visible = String(n.name) in l
	stage.visible = true; _golge(false)
func _golge(var_: bool) -> void:
	((stage.get_child(0) as MeshInstance3D).material_override as ShaderMaterial).set_shader_parameter("centre", Vector3(0, 0, 1.8325) if var_ else Vector3(500, 0, 500)); (stage.get_child(1) as DirectionalLight3D).shadow_enabled = var_
func _yakin(ad: String, yon: Vector3, f: float) -> void:
	var m := car.nodes[ad] as MeshInstance3D; var b := m.get_aabb(); var c := m.transform * b.get_center(); var r := b.size.length() * 0.5 * (0.62 if ad in ["PatFit", "Int"] else 0.72)
	if ad != "PatFit" and ad != "Int": stage.visible = true
	_bak(c + yon.normalized() * r / sin(deg_to_rad(f * 0.5)) * 0.98, c, f)

var _ev := {}
## exploded view: every group moves away from the middle along its own side
func _patlat() -> void:
	var k := {"P_Door_FL": Vector3(-1.5, 0, -0.5), "P_Door_FR": Vector3(1.5, 0, -0.5), "P_Slide_L": Vector3(-1.7, 0, 0.3), "P_Slide_R": Vector3(1.7, 0, 0.3), "P_Door_BL": Vector3(-0.35, 0, 1.7), "P_Door_BR": Vector3(0.35, 0, 1.7), "P_Hood": Vector3(0, 0.8, -0.9),
		"Lens_Bar": Vector3(0, 0.55, 0), "L_BcnAL": Vector3(0, 0.55, 0), "L_BcnAR": Vector3(0, 0.55, 0), "L_BcnBL": Vector3(0, 0.55, 0), "L_BcnBR": Vector3(0, 0.55, 0), "Glass_Windshield": Vector3(0, 0.45, -1.1), "Engine": Vector3(0, 0.15, -1.9), "Stretcher": Vector3(0, 0.0, 3.4),
		"Wheel_FL": Vector3(-0.9, 0, 0), "Wheel_RL": Vector3(-0.9, 0, 0), "Wheel_FR": Vector3(0.9, 0, 0), "Wheel_RR": Vector3(0.9, 0, 0), "Lenses": Vector3(0, 0, -0.5)}
	for n: String in k: var d := car.nodes[n] as Node3D; _ev[n] = d.position; d.position += k[n]
	_bak(Vector3(-8.4, 5.0, -7.4), Vector3(0.0, 1.05, 1.9), 34.0)
