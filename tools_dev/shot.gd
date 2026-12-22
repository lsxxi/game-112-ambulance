extends Node3D
## studio pictures of the model:  godot res://tools_dev/shot.tscn -- out_dir view[:flags] ...
const FREE := {"P": [Vector3(-5.6, 2.2, -5.8), Vector3(0, 1.12, 1.5), 40.0], "PR": [Vector3(5.6, 2.2, -5.8), Vector3(0, 1.12, 1.5), 40.0], "Q": [Vector3(-5.6, 2.6, 9.6), Vector3(0, 1.10, 2.4), 38.0], "QR": [Vector3(5.6, 2.6, 9.6), Vector3(0, 1.10, 2.4), 38.0], "O": [Vector3(-7.4, 5.6, -5.4), Vector3(0, 1.0, 1.8), 40.0],
	"C": [Vector3(-2.2, 1.5, -3.2), Vector3(-0.3, 0.9, -0.4), 36.0], "D": [Vector3(-2.4, 1.6, 7.2), Vector3(-0.2, 1.2, 4.6), 34.0], "W": [Vector3(-3.0, 0.8, -1.6), Vector3(-0.8, 0.5, 0.0), 34.0], "M": [Vector3(-2.9, 2.0, -1.3), Vector3(-0.8, 1.4, 0.4), 36.0],
	"V": [Vector3(-0.42, 1.74, 1.05), Vector3(-0.30, 1.30, 0.0), 68.0], "K": [Vector3(0.0, 1.80, 1.22), Vector3(0.0, 1.25, 0.1), 74.0], "KS": [Vector3(0, 1.75, 0.35), Vector3(0, 1.0, 1.1), 76.0], "I": [Vector3(0.0, 1.85, 6.4), Vector3(0, 1.35, 3.0), 44.0], "J": [Vector3(0.45, 1.95, 4.55), Vector3(-0.35, 1.25, 2.2), 70.0], "J2": [Vector3(0.1, 1.75, 1.75), Vector3(-0.1, 1.2, 4.0), 74.0], "J3": [Vector3(0.40, 1.60, 2.4), Vector3(-0.6, 1.35, 3.4), 64.0],
	"EB": [Vector3(-0.5, 2.5, -2.3), Vector3(0, 0.95, -0.35), 40.0], "SL": [Vector3(-3.6, 1.9, 0.9), Vector3(0, 1.25, 1.9), 48.0], "DI": [Vector3(-2.6, 1.6, 1.2), Vector3(-0.2, 1.2, 0.5), 40.0], "BX": [Vector3(-1.6, 3.2, 0.0), Vector3(0, 2.4, 1.5), 40.0]}
var car: CarBody
func _ready() -> void:
	var a := OS.get_cmdline_user_args(); var out := a[0]
	var we := WorldEnvironment.new(); add_child(we); we.environment = Studio.environment(); add_child(Studio.stage())
	car = CarBody.new(); add_child(car); car.fill.light_energy = 0.30; car.fill2.light_energy = 0.30
	if ResourceLoader.exists("res://scripts/screens.gd"): var sc: Node = load("res://scripts/screens.gd").new(); add_child(sc); sc.attach(car, null)
	var cam := Camera3D.new(); add_child(cam); cam.current = true
	get_window().size = Vector2i(1344, 896); get_window().content_scale_mode = Window.CONTENT_SCALE_MODE_DISABLED
	for i in 4: await get_tree().process_frame
	for v in a.slice(1):
		var p := v.split(":"); var k := p[0]; var fl := p[1] if p.size() > 1 else ""
		for h in CarBody.HINGES: car.hinge[h].target = 0.0
		if "o" in fl: for h in CarBody.HINGES: car.hinge[h].target = 1.0
		if "h" in fl: car.hinge.Hood.target = 1.0
		if "d" in fl: car.hinge.Door_FL.target = 1.0
		if "s" in fl: car.hinge.Slide_L.target = 1.0
		if "t" in fl: car.hinge.Door_BL.target = 1.0; car.hinge.Door_BR.target = 1.0
		for h in CarBody.HINGES: if car.hinge[h].target != car.hinge[h].t: car.hinge[h].t = car.hinge[h].target - 0.001 * signf(car.hinge[h].target - 0.5)
		car.low_beam = "l" in fl; car.high_beam = "l" in fl; car.tail = "l" in fl; car.braking = "b" in fl; car.left_on = "i" in fl; car.right_on = "i" in fl; car.reversing = "b" in fl; car.beacon = "e" in fl; car.ward = "c" in fl or k[0] in ["I", "J"]
		car.set_inside(1 if k in ["V", "K", "KS"] else 2 if k[0] == "J" else 0)
		if "w" in fl: car._wp = 0.27; car.wiper_mode = 0; car.wet = 1.0
		if "g" in fl: for w in car.window_target: car.window_target[w] = 1.0; car.window[w] = 0.6
		if k in ["S", "RS", "F", "R"]:           # same scale as the reference sheet, 2 pixels per sheet pixel
			var q := 104.2 if k in ["S", "RS"] else 133.5 if k == "F" else 132.0; cam.set_orthogonal(448.0 / q, 0.1, 60.0)
			cam.position = {"S": Vector3(-25, (772 - 635) / q, (414 - 212) / q), "RS": Vector3(25, (772 - 635) / q, (414 - 212) / q), "F": Vector3(0, (453 - 278) / q, -25), "R": Vector3(0, (450 - 278) / q, 25)}[k]; cam.rotation = Vector3(0, deg_to_rad({"S": -90.0, "RS": 90.0, "F": 180.0, "R": 0.0}[k]), 0)
		else:
			var f: Array = FREE[k]; cam.set_perspective(f[2], 0.03, 200.0); cam.look_at_from_position(f[0], f[1])
		var t := 0.0
		while t < 0.35: await get_tree().process_frame; t += get_process_delta_time()
		if "e" in fl: while fmod(car._bt / 0.42, 1.0) < 0.10 or fmod(car._bt / 0.42, 1.0) > 0.2: await get_tree().process_frame
		if "w" in fl: car._wp = 0.27; car.wiper_mode = 0; await get_tree().process_frame
		for i in 2: await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png("%s/g_%s.png" % [out, v.replace(":", "_")])
	get_tree().quit()
