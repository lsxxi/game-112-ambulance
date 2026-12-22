extends Node3D
## Scene set-up, keyboard and mouse input

var world: World
var car: Vehicle
var rig: CameraRig
var hud: Hud
var mirrors: Mirrors
var audio: CarAudio
var screens: Screens
var we: WorldEnvironment
var studio: Node3D
var in_studio := false
var time_i := 0
var raining := false
var lights := 0                     # 0 off (DRL), 1 side lamps, 2 dipped beam
var high := false
var ind := 0                        # -1 left, 1 right
var hazard := false
var mouse_drive := false
var last_road := Transform3D()
var _flash := 0.0
var _flash_on := false
var _press := Vector2.ZERO
var _drag := false
var _btn := 0
var _was_turned := false
var _road_t := 0.0
var demo := {}                      # scripted input used by the automatic test

func _ready() -> void:
	we = WorldEnvironment.new(); add_child(we); world = World.new(); add_child(world); we.environment = world.env
	studio = Studio.stage(); studio.visible = false; studio.position = Vector3(0, 300, -1.8325)
	add_child(studio); var sb := StaticBody3D.new(); sb.collision_layer = 1; sb.set_meta("surface", "road"); var sc := CollisionShape3D.new(); var bx := BoxShape3D.new(); bx.size = Vector3(80, 1, 80); sc.shape = bx; sc.position.y = -0.5; sb.add_child(sc); studio.add_child(sb)
	car = Vehicle.new(); car.position = Vector3(5, 0.02, 4); car.rotation.y = deg_to_rad(-90 + 32); add_child(car); last_road = car.global_transform
	audio = CarAudio.new(); audio.car = car; add_child(audio)
	screens = Screens.new(); add_child(screens); screens.attach(car.body, car)
	rig = CameraRig.new(); rig.car = car; add_child(rig); rig.set_mode(0); rig.yaw = 2.45; rig.pitch = 0.13; rig._yaw_s = 2.45; rig.dist = 9.2
	mirrors = Mirrors.new(); mirrors.car = car; mirrors.rig = rig; add_child(mirrors)
	hud = Hud.new(); add_child(hud); _apply_time()
	car.body.part_toggled.connect(func(p: String, o: bool) -> void: hud.say(CarBody.TITLES[p] + (" açıldı" if o else " kapandı")); audio.shot("slide" if p.begins_with("Slide") else "door_open") if o or p.begins_with("Slide") else null)
	if OS.get_cmdline_user_args().size() > 0 and ResourceLoader.exists("res://tools_dev/autotest.gd"): var t: Node = load("res://tools_dev/autotest.gd").new(); t.main = self; add_child(t)

func _key(c: Key) -> bool: return demo.get(c, false) if not demo.is_empty() else Input.is_physical_key_pressed(c)

func press(k: Key) -> void:
	var b := car.body
	match k:
		KEY_1: b.toggle("Door_FL")
		KEY_2: b.toggle("Door_FR")
		KEY_3: b.toggle("Slide_L")
		KEY_4: b.toggle("Slide_R")
		KEY_5:
			var o: bool = b.hinge.Door_BL.target < 0.5 or b.hinge.Door_BR.target < 0.5
			for d in ["Door_BL", "Door_BR"]: if (b.hinge[d].target > 0.5) != o: b.toggle(d)
			hud.say("Arka kapılar açıldı" if o else "Arka kapılar kapandı")
		KEY_6: b.toggle("Hood")
		KEY_0:
			var open := false
			for h in b.hinge: open = open or b.hinge[h].target > 0.5
			for h in b.hinge: if (b.hinge[h].target > 0.5) == open: b.toggle(h)
			hud.say("Tüm kapılar kapandı" if open else "Tüm kapılar açıldı")
		KEY_7:
			var o: bool = b.window_target.FL < 0.5
			for w in b.window_target: b.window_target[w] = 1.0 if o else 0.0
			hud.say("Camlar iniyor" if o else "Camlar kalkıyor")
		KEY_F: b.beacon = not b.beacon; b.siren = b.siren and b.beacon; audio.shot("tock"); hud.say("Tepe lambaları açık" if b.beacon else "Tepe lambaları kapalı")
		KEY_B:
			b.siren = not b.siren; audio.shot("tock"); hud.say("Siren: " + CarAudio.TONES[audio.tone] if b.siren else "Siren kapalı")
			if b.siren: b.beacon = true
		KEY_J: audio.tone = (audio.tone + 1) % 3; audio.shot("tock"); hud.say("Siren sesi: " + CarAudio.TONES[audio.tone])
		KEY_U: b.alley = not b.alley; audio.shot("tock"); hud.say("Çalışma lambaları açık" if b.alley else "Çalışma lambaları kapalı")
		KEY_O: b.ward = not b.ward; audio.shot("tock"); hud.say("Hasta bölmesi ışıkları açık" if b.ward else "Hasta bölmesi ışıkları kapalı")
		KEY_L: lights = (lights + 1) % 3; high = high and lights == 2; audio.shot("tock"); hud.say(["Farlar kapalı (gündüz farı)", "Park lambaları", "Kısa farlar"][lights])
		KEY_K:
			high = not high; audio.shot("tock"); hud.say("Uzun farlar açık" if high else "Uzun farlar kapalı")
			if high: lights = 2
		KEY_Q: ind = 0 if ind == -1 else -1; _flash = 0.0; _flash_on = false; hud.say("Sol sinyal" if ind else "Sinyal kapalı")
		KEY_E: ind = 0 if ind == 1 else 1; _flash = 0.0; _flash_on = false; hud.say("Sağ sinyal" if ind else "Sinyal kapalı")
		KEY_H: hazard = not hazard; _flash = 0.0; _flash_on = false; hud.say("Dörtlü flaşör açık" if hazard else "Dörtlü flaşör kapalı")
		KEY_V: b.wiper_mode = (b.wiper_mode + 1) % 4; hud.say("Silecekler: " + ["kapalı", "aralıklı", "yavaş", "hızlı"][b.wiper_mode])
		KEY_I: b.dome = not b.dome; hud.say("Kabin lambası açık" if b.dome else "Kabin lambası kapalı")
		KEY_C: rig.set_mode(rig.mode + 1); rig.cam.fov = [48, 64, 74, 62, 50, 48][rig.mode]; hud.say("Kamera: " + CameraRig.NAMES[rig.mode])
		KEY_T: time_i = (time_i + 1) % 3; _apply_time(); hud.say(World.TIMES[time_i].name)
		KEY_Y: raining = not raining; _apply_time(); hud.say("Yağmur başladı" if raining else "Yağmur durdu")
		KEY_G: car.manual = not car.manual; hud.say("Manuel vites (Z küçült, X büyüt)" if car.manual else "Otomatik vites")
		KEY_X: if car.manual: car.select(car.gear + 1)
		KEY_Z: if car.manual: car.select(car.gear - 1)
		KEY_P:
			car.engine_on = not car.engine_on; hud.say("Motor çalıştı" if car.engine_on else "Motor durdu")
			if car.engine_on: audio.shot("starter", -8.0)
		KEY_R: _recover()
		KEY_M: mouse_drive = not mouse_drive; hud.say("Fare ile sürüş: sağa-sola direksiyon, sol tuş gaz, sağ tuş fren" if mouse_drive else "Klavye ile sürüş")
		KEY_F1: hud.help.visible = not hud.help.visible
		KEY_F2: set_studio(not in_studio)
		KEY_F11: get_window().mode = Window.MODE_WINDOWED if get_window().mode == Window.MODE_FULLSCREEN else Window.MODE_FULLSCREEN

func _apply_time() -> void:
	world.set_time(time_i, raining); mirrors.sync_env(world.env); car.body.fill.light_energy = [0.95, 0.50, 0.11][time_i] * (0.6 if raining else 1.0); car.body.fill2.light_energy = car.body.fill.light_energy * 0.45
	for l in car.body._spots.values(): if l[0] is SpotLight3D: l[0].light_volumetric_fog_energy = 0.0

func _recover() -> void:
	if in_studio: car.reset_to(studio.global_transform.translated(Vector3(0, 0.03, 1.8325))); return
	var p := car.global_position; var best := 0; var bd := 1e9; var c := world.road_c
	for i in c.size() / 6:
		var d := Vector2(c[i * 6] - p.x, c[i * 6 + 2] - p.z).length_squared()
		if d < bd: bd = d; best = i
	var pos := Vector3(c[best * 6], c[best * 6 + 1], c[best * 6 + 2]); var sd := Vector3(c[best * 6 + 3], c[best * 6 + 4], c[best * 6 + 5]).normalized()
	if absf(p.x) < 34 and absf(p.z) < 30 and p.y > -3 and p.y < 8: car.reset_to(Transform3D(Basis(Vector3.UP, car.global_rotation.y), Vector3(clampf(p.x, -20, 22), 0.05, p.z)))
	else:
		var f := Vector3.UP.cross(sd).normalized(); if f.dot(-car.global_basis.z) < 0: f = -f; sd = -sd
		car.reset_to(Transform3D(Basis(sd, -sd.cross(f).normalized() if sd.cross(f).y < 0 else sd.cross(f).normalized(), -f).orthonormalized(), pos + Vector3.UP * 0.06 + sd * 1.8))
	hud.say("Araç düzeltildi")

func set_studio(on: bool) -> void:
	in_studio = on; hud.set_dark(on); studio.visible = on; world.visible = not on; world.sun.visible = not on
	if on: last_road = car.global_transform; we.environment = Studio.environment(); mirrors.sync_env(we.environment); car.reset_to(studio.global_transform.translated(Vector3(0, 0.03, 1.8325))); rig.set_mode(4); hud.say("Beyaz stüdyo")
	else: we.environment = world.env; mirrors.sync_env(world.env); car.reset_to(last_road.translated(Vector3.UP * 0.05)); rig.set_mode(0); hud.say("Parkur")

func pick(at: Vector2) -> String:
	var o := rig.cam.project_ray_origin(at); var q := PhysicsRayQueryParameters3D.create(o, o + rig.cam.project_ray_normal(at) * 40.0, 16); q.collide_with_areas = true; q.collide_with_bodies = false
	if rig.mode in [1, 2]: q.hit_from_inside = false
	var h := get_world_3d().direct_space_state.intersect_ray(q); return h.collider.get_meta("part", "") if h else ""

func _click(at: Vector2) -> void:
	var p := pick(at)
	if car.body.hinge.has(p): car.body.toggle(p)
	elif p == "Lamp": press(KEY_L)
	elif p == "Beacon": press(KEY_F)
	elif p == "Siren": press(KEY_B)
	elif p == "Steering": audio.horn = true; get_tree().create_timer(0.35).timeout.connect(func() -> void: audio.horn = false)

func _unhandled_input(e: InputEvent) -> void:
	if e is InputEventKey and e.pressed and not e.echo: press(e.physical_keycode)
	elif e is InputEventMouseButton:
		if e.button_index == MOUSE_BUTTON_WHEEL_UP and e.pressed: rig.zoom(-1)
		elif e.button_index == MOUSE_BUTTON_WHEEL_DOWN and e.pressed: rig.zoom(1)
		elif not mouse_drive:
			if e.pressed: _press = e.position; _drag = false; _btn = e.button_index
			else:
				if not _drag and _btn == MOUSE_BUTTON_LEFT: _click(e.position)
				_btn = 0
	elif e is InputEventMouseMotion:
		if _btn != 0:
			if e.position.distance_to(_press) > 5.0: _drag = true
			if _drag: rig.drag(e.relative)
		elif not mouse_drive:
			var p := pick(e.position); hud.hover_t = 1.4; hud.hover.text = (CarBody.TITLES.get(p, {"Lamp": "Farlar", "Steering": "Korna", "Beacon": "Tepe lambaları", "Siren": "Siren"}.get(p, "")) as String); hud.hover.position = e.position + Vector2(18, 4)
			Input.set_default_cursor_shape(Input.CURSOR_POINTING_HAND if p != "" else Input.CURSOR_ARROW)

func _drive(dt: float) -> void:
	var f := 1.0 if _key(KEY_W) or _key(KEY_UP) else 0.0; var b := 1.0 if _key(KEY_S) or _key(KEY_DOWN) else 0.0; var s := (1.0 if _key(KEY_A) or _key(KEY_LEFT) else 0.0) - (1.0 if _key(KEY_D) or _key(KEY_RIGHT) else 0.0)
	if mouse_drive:
		var m := get_viewport().get_mouse_position().x / get_viewport().get_visible_rect().size.x * 2.0 - 1.0; m = signf(m) * maxf(absf(m) - 0.04, 0.0) / 0.80
		if s == 0.0: s = -clampf(signf(m) * pow(absf(m), 1.35), -1, 1)
		if Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT): f = 1.0
		if Input.is_mouse_button_pressed(MOUSE_BUTTON_RIGHT): b = 1.0
	car.steer_in = s; car.handbrake = move_toward(car.handbrake, 1.0 if _key(KEY_SPACE) else 0.0, dt * 8.0)
	var v := car.speed
	if not car.manual and car.shift_t <= 0.0:
		if car.gear == 0:
			if f > 0.0 and v > -0.6: car.select(2)
		elif b > 0.0 and f == 0.0 and v < 0.5: car.select(0)
		elif car.gear == 1 and f > 0.0: car.select(2)
	var rev := car.gear == 0 and not car.manual; var gas := b if rev else f; var brk := f if rev else b
	if car.manual and car.gear == 0: gas = f; brk = b
	car.throttle = move_toward(car.throttle, gas, dt * (2.8 if gas > car.throttle else 7.0)); car.brake = move_toward(car.brake, brk, dt * (4.5 if brk > car.brake else 9.0))
	if gas == 0.0 and brk == 0.0 and absf(v) < 0.35: car.brake = 0.25        # auto-hold
	if not car.body.any_open().is_empty() and absf(v) > 4.0:
		for h in car.body.hinge: if car.body.hinge[h].target > 0.5: car.body.toggle(h)

func _physics_process(dt: float) -> void: _drive(dt)

func _process(dt: float) -> void:
	var b := car.body
	# indicators, self cancelling
	if ind != 0:
		if car.steer_angle * -ind > 0.22: _was_turned = true
		elif _was_turned and absf(car.steer_angle) < 0.05: ind = 0; _was_turned = false
	else: _was_turned = false
	if ind != 0 or hazard:
		_flash -= dt
		if _flash <= 0.0: _flash = 0.36; _flash_on = not _flash_on; audio.shot("tick" if _flash_on else "tock", -12.0)
	else: _flash_on = false
	b.turn_l = hazard or ind == -1; b.turn_r = hazard or ind == 1; b.left_on = _flash_on and b.turn_l; b.right_on = _flash_on and b.turn_r
	b.low_beam = lights == 2; b.high_beam = high; b.tail = lights > 0; b.drl = car.engine_on or lights > 0; b.braking = (car.brake > 0.05 and absf(car.speed) > 0.3) or _key(KEY_S) and car.gear != 0; b.reversing = car.gear == 0 and car.engine_on
	b.wet = 1.0 if raining and not in_studio else 0.0; car.wet = b.wet
	for h in b.hinge:                                                                # slam sound at the end of closing
		var q: Dictionary = b.hinge[h]
		if q.get("was", 0.0) > 0.0 and q.t == 0.0: audio.shot("hood_close" if h == "Hood" else "slide_close" if h.begins_with("Slide") else "door_close", -5.0)
		q["was"] = q.t
	audio.horn = _key(KEY_N) or audio.horn and not demo.is_empty(); audio.inside = 1.0 if rig.mode in [1, 2] else 0.0; audio.raining = raining and not in_studio
	var fl := {"ign": true, "left": b.left_on, "right": b.right_on, "low": b.low_beam, "high": high, "beacon": b.beacon, "siren": b.siren, "hand": car.handbrake > 0.1, "wiper": b.wiper_mode > 0}
	screens.flags = fl
	world.grass_mat.set_shader_parameter("car_inv", car.global_transform.affine_inverse()); world.rain_mat.set_shader_parameter("car_inv", car.global_transform.affine_inverse()); world.rain.global_position = rig.cam.global_position + Vector3.UP * 7.0 + car.linear_velocity * 0.35
	if in_studio: var fm: ShaderMaterial = (studio.get_child(0) as MeshInstance3D).material_override; fm.set_shader_parameter("centre", car.global_position); fm.set_shader_parameter("yaw", car.global_rotation.y)
	hud.speed.text = str(roundi(car.kmh())); hud.gear.text = "km/s\n" + ("R" if car.gear == 0 else "N" if car.gear == 1 else ("M" if car.manual else "D") + car.gear_name()); hud.speed.visible = not rig.mode in [1, 2]; hud.gear.visible = hud.speed.visible
	hud.info.text = "%s   ·   F1 yardım" % CameraRig.NAMES[rig.mode]
	if car.global_position.y < -60.0: _recover()
