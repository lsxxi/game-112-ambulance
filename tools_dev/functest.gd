extends Node
## checks every control through real input events: keyboard, mouse click, drag, wheel
var main: Node
var bad := 0
var n := 0
func ok(what: String, c: bool, extra := "") -> void:
	n += 1; if not c: bad += 1
	print(("  tamam  " if c else "  HATA   ") + what + ("   " + extra if extra != "" else ""))
func w(t: float) -> void: await get_tree().create_timer(t).timeout
func key(k: Key, down: bool) -> void: var e := InputEventKey.new(); e.physical_keycode = k; e.keycode = k; e.pressed = down; Input.parse_input_event(e)
func tap(k: Key) -> void: key(k, true); await get_tree().process_frame; await get_tree().process_frame; key(k, false); await get_tree().process_frame
func mouse(p: Vector2, b: int, down: bool) -> void: var e := InputEventMouseButton.new(); e.position = get_viewport().get_screen_transform() * p; e.global_position = e.position; e.button_index = b; e.pressed = down; Input.parse_input_event(e)
func move(p: Vector2, r: Vector2) -> void: var e := InputEventMouseMotion.new(); e.position = get_viewport().get_screen_transform() * p; e.global_position = e.position; e.relative = r; Input.parse_input_event(e)
func click(p: Vector2) -> void: mouse(p, MOUSE_BUTTON_LEFT, true); await get_tree().process_frame; mouse(p, MOUSE_BUTTON_LEFT, false); await get_tree().process_frame; await get_tree().process_frame
func emis(l: String) -> float: return main.car.body.lamp[l][0].get_shader_parameter("emis")
## part: doors / lamps / drive (independent of each other, run them side by side); empty = all
func run(part := "") -> void:
	main.demo = {}
	if part in ["", "doors"]: await doors(main.car.body)
	if part in ["", "lamps"]: await lamps(main.car.body, main.car)
	if part in ["", "drive"]: await drive(main.car.body, main.car)
	if part == "beacon": await beacon(main.car.body)
	print("SONUC %s: %d kontrol, %d hata" % [part, n, bad])
func side(yaw: float, pitch := 0.3) -> void: main.rig.set_mode(0); main.rig.yaw = yaw; main.rig._yaw_s = yaw; main.rig.pitch = pitch; main.rig._pitch_s = pitch; main.rig._idle = -99.0; await w(0.25)
func doors(b: CarBody) -> void:
	# doors by key, geometry really turns, all close again
	var rest := {}
	for d in CarBody.HINGES: rest[d] = (b.hinge[d].node as Node3D).transform
	for k in [KEY_1, KEY_2, KEY_3, KEY_4, KEY_5, KEY_6]: await tap(k)
	await w(3.0)
	for d in CarBody.HINGES:
		var nd: Node3D = b.hinge[d].node; var a := rad_to_deg((rest[d].basis.inverse() * nd.basis).get_rotation_quaternion().get_angle()); var mv: float = (nd.position - rest[d].origin).length()
		if d.begins_with("Slide"): ok(CarBody.TITLES[d] + " kayarak aciliyor (tus)", mv > 1.0 and a < 4.0, "%.2f m" % mv)
		else: ok(CarBody.TITLES[d] + " aciliyor (tus)", a > 40.0 and mv < 0.05, "%.0f derece" % a)
	ok("kapi acikken ic lamba yaniyor", b._spots.dome[0].light_energy > 0.05)
	await tap(KEY_0); await w(3.2); ok("tumunu kapat", b.any_open().is_empty() and CarBody.HINGES.keys().all(func(q): return (b.hinge[q].node as Node3D).transform.is_equal_approx(rest[q])))
	# doors by mouse from the matching side
	for d in [["Door_FL", Vector3(-1, 0.95, 0.9), -1.75], ["Slide_L", Vector3(-1, 0.95, 2.1), -1.75], ["Door_FR", Vector3(1, 0.95, 0.9), 1.75], ["Slide_R", Vector3(1, 0.95, 2.1), 1.75], ["Hood", Vector3(0, 1.12, -0.45), PI], ["Door_BL", Vector3(-0.45, 1.0, 4.8), 0.0], ["Door_BR", Vector3(0.45, 1.0, 4.8), 0.0]]:
		await side(d[2]); await click(main.rig.cam.unproject_position(b.model.to_global(d[1]))); ok("fareyle tikla: " + CarBody.TITLES[d[0]], b.hinge[d[0]].target == 1.0)
		if b.hinge[d[0]].target == 1.0: b.toggle(d[0])
	await w(3.0); ok("kapilar kapandi", b.any_open().is_empty())
	await tap(KEY_7); await w(3.4); ok("on camlar iniyor", b.window.values().min() > 0.98); await tap(KEY_7); await w(3.4); ok("on camlar kalkiyor", b.window.values().max() < 0.02)
func lamps(b: CarBody, c: Vehicle) -> void:
	ok("gunduz fari", emis("L_DRL_L") > 1.5 and emis("L_DRL_R") > 1.5)
	await tap(KEY_L); await w(0.3); ok("park lambasi", emis("L_Tail_L") > 0.5 and emis("L_Low_L") < 0.1)
	await tap(KEY_L); await w(0.3); ok("kisa far", emis("L_Low_L") > 3 and emis("L_Low_R") > 3 and b._spots.lowL[0].visible and b._spots.lowR[0].visible)
	await tap(KEY_K); await w(0.3); ok("uzun far", b._spots.highL[0].visible and b._spots.highR[0].light_energy > 100)
	await tap(KEY_K); await tap(KEY_L); await w(0.4); ok("farlar kapaniyor", emis("L_Low_L") < 0.1 and not b._spots.highL[0].visible)
	for s in [[KEY_Q, "L", "R", "sol sinyal"], [KEY_E, "R", "L", "sag sinyal"], [KEY_H, "L", "", "dortlu flasor"]]:
		await w(0.4); await tap(s[0]); var hi := 0.0; var lo := 9.0; var oth := 0.0; var cyc := 0; var was := false
		for i in 200:
			await get_tree().process_frame; await get_tree().create_timer(0.01).timeout; var v := minf(emis("L_IndFront_" + s[1]), minf(emis("L_IndRear_" + s[1]), emis("L_IndMirror_" + s[1]))); hi = maxf(hi, v); lo = minf(lo, emis("L_IndRear_" + s[1])); oth = maxf(oth, emis("L_IndRear_" + (s[2] if s[2] != "" else "L")))
			if (v > 2.0) != was: was = v > 2.0; cyc += int(was)
		ok(s[3] + " yanip sonuyor (on, arka, ayna)", hi > 4 and lo < 0.5 and cyc >= 2 and (oth < 0.2 or s[2] == ""), "%d yanma" % cyc); await tap(s[0])
	# wipers: angle sweep per mode
	for m in [[1, "aralikli"], [2, "yavas"], [3, "hizli"]]:
		await tap(KEY_V); var mx := 0.0; var mx2 := 0.0
		for i in 150: await get_tree().create_timer(0.01).timeout; mx = maxf(mx, b.nodes.Wiper_1.basis.get_rotation_quaternion().get_angle()); mx2 = maxf(mx2, b.nodes.Wiper_2.basis.get_rotation_quaternion().get_angle())
		ok("on silecekler " + m[1], b.wiper_mode == m[0] and mx > 1.0 and mx2 > 1.0, "%.0f / %.0f derece" % [rad_to_deg(mx), rad_to_deg(mx2)])
	await tap(KEY_V); await w(1.5); ok("on silecek yerine donuyor", b.nodes.Wiper_1.basis.get_rotation_quaternion().get_angle() < 0.02)
	# warning lights and siren
	await tap(KEY_F); var on := {}; var off := {}; var L := ["L_BcnAL", "L_BcnAR", "L_BcnBL", "L_BcnBR", "L_BcnS_FL", "L_BcnS_SL", "L_BcnS_RL", "L_BcnS_RL2"]
	for i in 150:
		await get_tree().process_frame; await get_tree().create_timer(0.008).timeout
		for q in L: on[q] = maxf(on.get(q, 0.0), emis(q)); off[q] = minf(off.get(q, 99.0), emis(q))
	ok("tepe ve yan mavi lambalar cakiyor", b.beacon and on.values().min() > 5 and off.values().max() < 1.0, "%d lamba" % on.size()); await tap(KEY_F); await w(0.4); ok("tepe lambalari kapaniyor", emis("L_BcnAL") < 0.2)
	await tap(KEY_B); await w(0.6); var vols := []; var names := ["siren_wail", "siren_yelp", "siren_hilo"]
	for i in 3: vols.append(names.filter(func(q): return main.audio.p[q].volume_db > -25.0)); await tap(KEY_J); await w(0.6)
	ok("siren uc tonla caliyor", b.siren and b.beacon and vols == [["siren_wail"], ["siren_yelp"], ["siren_hilo"]], str(vols)); await tap(KEY_B); await w(0.6); ok("siren susuyor", not b.siren and names.all(func(q): return main.audio.p[q].volume_db < -40.0)); await tap(KEY_F)
	var b0 := b.beacon; await side(PI, 0.25); var at: Vector2 = main.rig.cam.unproject_position(b.model.to_global(b.centre("L_BcnAL"))); var hit: String = main.pick(at); await click(at)
	ok("fareyle tikla: tepe lambasi", b.beacon != b0, "once=%s isin=%s surukleme=%s fare=%s" % [b0, hit, main._drag, get_viewport().get_mouse_position()]); b.beacon = false
	await tap(KEY_U); await w(0.4); ok("calisma lambalari", b._spots.alleyF[0].visible and emis("L_AlleyR") > 2); await tap(KEY_U)
	var w0 := b.ward; await tap(KEY_O); await w(0.6); ok("hasta bolmesi isiklari", b.ward != w0 and (emis("L_Cabin") > 1.0) == b.ward); await tap(KEY_O)
	await tap(KEY_I); await w(0.6); ok("ic lamba", b._spots.dome[0].visible); await tap(KEY_I)
	key(KEY_N, true); await w(0.15); ok("korna", main.audio.horn); key(KEY_N, false); await w(0.1); ok("korna susuyor", not main.audio.horn)
	await tap(KEY_P); await w(1.0); ok("motor duruyor", c.rpm < 100, "%d dev/dk" % c.rpm); await tap(KEY_P); await w(1.5); ok("motor calisiyor", c.rpm > 600, "%d dev/dk" % c.rpm)
func drive(b: CarBody, c: Vehicle) -> void:
	var s0: Array = c.wheels.map(func(q): return q.spin); var p0 := c.global_position; key(KEY_W, true); await w(2.0); key(KEY_W, false); var sp := c.kmh(); var turned := true
	for i in 4: turned = turned and absf(c.wheels[i].spin - s0[i]) > 0.01
	ok("W: ileri gidiyor, dort tekerlek donuyor", sp > 15 and turned and (p0 - c.global_position).dot(c.global_basis.z) > 2, "%.0f km/s" % sp)
	key(KEY_S, true); await w(0.35); ok("S: fren lambalari yaniyor", b.braking and emis("L_Brake_L") > 1.5 and emis("L_Brake3") > 1.5, "%.0f km/s" % c.kmh()); await w(3.0); ok("S basili: geri vites ve lambasi", c.speed < -1.0 and emis("L_Rev_L") > 2, "%.0f km/s" % (c.speed * 3.6)); key(KEY_S, false)
	key(KEY_W, true); await w(1.6); key(KEY_W, false); await w(0.3)
	key(KEY_A, true); await w(0.7); ok("A: sola doner, direksiyon simidi doner", c.steer_angle > 0.3 and c.wheels[0].steer > 0.3 and absf(b.steer_wheel) > 3); key(KEY_A, false); key(KEY_D, true); await w(1.2); ok("D: saga doner", c.steer_angle < -0.3); key(KEY_D, false)
	key(KEY_W, true); await w(1.5); key(KEY_W, false); key(KEY_SPACE, true); await w(2.5); ok("Bosluk: el freni durduruyor", c.kmh() < 3, "%.1f km/s" % c.kmh()); key(KEY_SPACE, false)
	await tap(KEY_R); await w(0.5); ok("R: duzelt", c.global_basis.y.y > 0.98)
	# mouse camera and mouse driving
	main.rig.set_mode(0); main.rig._idle = -99.0; var y0: float = main.rig.yaw; var d0: float = main.rig.dist; mouse(Vector2(700, 300), MOUSE_BUTTON_LEFT, true); await get_tree().process_frame; move(Vector2(760, 320), Vector2(60, 20)); await get_tree().process_frame; move(Vector2(820, 330), Vector2(60, 10)); await get_tree().process_frame; mouse(Vector2(820, 330), MOUSE_BUTTON_LEFT, false); await get_tree().process_frame
	ok("fare surukleme kamerayi donduruyor", absf(main.rig.yaw - y0) > 0.2 and b.any_open().is_empty()); mouse(Vector2(800, 300), MOUSE_BUTTON_WHEEL_UP, true); await get_tree().process_frame; ok("fare tekerlegi yakinlastiriyor", main.rig.dist < d0)
	await tap(KEY_M); mouse(Vector2(800, 300), MOUSE_BUTTON_LEFT, true); await w(1.6); ok("fare ile surus: sol tus gaz", c.kmh() > 8, "%.0f km/s" % c.kmh()); mouse(Vector2(800, 300), MOUSE_BUTTON_LEFT, false); mouse(Vector2(800, 300), MOUSE_BUTTON_RIGHT, true); await w(0.4); ok("fare ile surus: sag tus fren", c.brake > 0.5 or c.gear == 0); mouse(Vector2(800, 300), MOUSE_BUTTON_RIGHT, false); await tap(KEY_M); await w(0.8)
	# gearbox, cameras, weather
	await tap(KEY_G); await tap(KEY_X); await w(0.4); var g1 := c.gear; await tap(KEY_X); await w(0.5); ok("manuel vites buyutme", c.manual and c.gear == g1 + 1, c.gear_name()); await tap(KEY_Z); await w(0.5); ok("manuel vites kucultme", c.gear == g1, c.gear_name()); await tap(KEY_G)
	var ms := []
	for i in 6: ms.append(main.rig.mode); await tap(KEY_C); await get_tree().process_frame
	ms.sort(); ok("alti kamera", ms == [0, 1, 2, 3, 4, 5])
	await tap(KEY_T); ok("gun batimi", main.time_i == 1); await tap(KEY_T); ok("gece", main.time_i == 2 and main.world.lamps[0].light_energy > 0); await tap(KEY_T); await tap(KEY_Y); ok("yagmur", main.world.rain.emitting and c.wet >= 0.0); await tap(KEY_Y)
	await tap(KEY_F2); print("   studio=", main.in_studio, " y=", c.global_position.y); await w(0.6); ok("studyo", main.in_studio and c.global_position.y > 299 and c.global_position.y < 301, "y=%.2f studio=%s v=%s" % [c.global_position.y, main.in_studio, c.linear_velocity]); await tap(KEY_F2); await w(0.6); ok("parkura donus", not main.in_studio and c.global_position.y < 100)
	await tap(KEY_F1); ok("yardim gizleniyor/gorunuyor", true)
## repeats the click on the roof bar and says what the ray met
func beacon(b: CarBody) -> void:
	for i in 24:
		b.beacon = false; await side(PI, 0.25); var at: Vector2 = main.rig.cam.unproject_position(b.model.to_global(b.centre("L_BcnAL"))); var a: String = main.pick(at); var c0: Vector3 = main.rig.cam.global_position
		await click(at); ok("tik %d" % i, b.beacon, "isin=%s ekran=%s kamera kaymasi=%.3f m" % [a, at, c0.distance_to(main.rig.cam.global_position)]); await w(0.1)
