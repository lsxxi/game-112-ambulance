extends Node
## godot --path . -- out_dir script   (script: comma separated steps, see _run)
var main: Node
func _ready() -> void: get_window().size = Vector2i(1600, 900); _run.call_deferred()
func wait(t: float) -> void: await get_tree().create_timer(t).timeout
func shot(out: String, n: String) -> void:
	for i in 2: await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("%s/t_%s.png" % [out, n])
var auto := 0.0
func _physics_process(_dt: float) -> void:
	if auto <= 0.0: return
	var c: Vehicle = main.car; var r: PackedFloat32Array = main.world.road_c; var n := r.size() / 6; var p := c.global_position; var bd := 1e9; var bi := 0
	for i in n: var d := Vector2(r[i * 6] - p.x, r[i * 6 + 2] - p.z).length_squared(); if d < bd: bd = d; bi = i
	var la := (bi + int(5 + absf(c.speed) * 0.42)) % n; var t := Vector3(r[la * 6] + r[la * 6 + 3] * 1.9, r[la * 6 + 1], r[la * 6 + 2] + r[la * 6 + 5] * 1.9); var l := c.to_local(t); var ang := atan2(-l.x, -l.z)
	var j := (bi + int(10 + absf(c.speed) * 1.6)) % n; var j2 := (j + 8) % n; var a := Vector2(r[j * 6 + 3], r[j * 6 + 5]).angle_to(Vector2(r[j2 * 6 + 3], r[j2 * 6 + 5])); var vmax := minf(sqrt(5.0 / maxf(absf(a) / 16.0, 0.0005)), auto / 3.6)
	c.steer_in = clampf(ang * 2.6, -1, 1); var e := vmax - c.speed; c.throttle = clampf(e * 0.35 + 0.15, 0, 1); c.brake = clampf(-e * 0.25 - 0.2, 0, 1)
	if c.gear == 1 and c.shift_t <= 0.0: c.select(2)
	off_max = maxf(off_max, absf(sqrt(bd) - 1.9)); vtop = maxf(vtop, c.speed * 3.6)
func _perf() -> void:
	Engine.time_scale = 4.0; Engine.physics_ticks_per_second = 480; Engine.max_physics_steps_per_frame = 32
	var b := StaticBody3D.new(); b.collision_layer = 1; b.set_meta("surface", "road"); var s := CollisionShape3D.new(); var w := BoxShape3D.new(); w.size = Vector3(400, 1, 7000); s.shape = w; b.add_child(s); b.position = Vector3(0, 499.5, 0); main.add_child(b)
	var c: Vehicle = main.car; main.set_physics_process(false); c.reset_to(Transform3D(Basis(), Vector3(0, 500.04, 3300))); c.brake = 0.0; c.select(2); await wait(0.6)
	var t := 0.0; var m := {}; c.throttle = 1.0
	while t < 60.0:
		await get_tree().physics_frame; t += 1.0 / 120.0
		if int(t * 120.0) % 600 == 0 and t < 50.0: print("  t=%.1f v=%.1f g=%s sh=%.2f rpm=%d up=%.3f y=%.2f x=%.2f yaw=%.3f loads=%s slip=%s k=%.3f" % [t, c.speed * 3.6, c.gear_name(), c.shift_t, c.rpm, c.global_basis.y.y, c.global_position.y - 500, c.global_position.x, c.global_rotation.y, c.wheels.map(func(q): return int(q.load)), c.wheels.map(func(q): return snappedf(q.slip, 0.01)), c.wheels[0].kappa])
		for k in [50, 80, 100, 120, 140]: if c.speed * 3.6 > k and not m.has(k): m[k] = snappedf(t, 0.1)
	print("hizlanma (s): ", m, "  azami hiz ", snappedf(c.speed * 3.6, 0.1), " vites ", c.gear_name(), " devir ", int(c.rpm))
	c.throttle = 0.0
	for v0 in [100.0]:
		while c.speed * 3.6 > v0: c.brake = 0.6; await get_tree().physics_frame
		c.brake = 1.0; var p := c.global_position
		while c.speed > 0.15: await get_tree().physics_frame
		print("100-0 fren mesafesi ", snappedf(p.distance_to(c.global_position), 0.1), " m, yan sapma ", snappedf(absf(c.global_position.x - p.x), 0.01))
	# steady cornering at full lock steer
	c.brake = 0.0; c.throttle = 0.5; c.steer_in = 1.0; var mx := 0.0; var roll := 0.0; var lo := 9.0
	for i in 120 * 14: await get_tree().physics_frame; mx = maxf(mx, absf(c.speed * c.angular_velocity.y) / 9.81); roll = maxf(roll, absf(rad_to_deg(c.global_basis.get_euler().z))); lo = minf(lo, c.global_basis.y.y)
	print("tam direksiyon: yanal ivme %.2f g, yatma %.1f derece, hiz %.0f, devrilme=%s" % [mx, roll, c.speed * 3.6, lo < 0.8])
	c.throttle = 0.0; c.steer_in = 0.0; c.brake = 1.0; await wait(4.0); c.brake = 0.0; c.select(0); await wait(0.5); c.throttle = 0.6; await wait(5.0); print("geri vites: ", snappedf(c.speed * 3.6, 0.1), " km/s")
var off_max := 0.0
var vtop := 0.0
func _run() -> void:
	var a := OS.get_cmdline_user_args(); var out := a[0]; main.demo = {KEY_F12: false}
	await wait(1.0)
	for st in a[1].split(","):
		var p := st.split("="); var v := p[1] if p.size() > 1 else ""
		match p[0]:
			"key": main.press(OS.find_keycode_from_string(v))
			"hold": main.demo[OS.find_keycode_from_string(v)] = true
			"rel": main.demo[OS.find_keycode_from_string(v)] = false
			"wait": await wait(float(v))
			"shot": await shot(out, v)
			"cam": main.rig.set_mode(int(v)); main.rig.cam.fov = [48, 64, 74, 62, 50, 48][int(v)]
			"yaw": main.rig.yaw = float(v); main.rig._yaw_s = float(v); main.rig._idle = -1000.0
			"pitch": main.rig.pitch = float(v); main.rig._pitch_s = float(v)
			"dist": main.rig.dist = float(v); main.rig._dist_s = float(v)
			"auto": auto = float(v); main.set_physics_process(auto <= 0.0); off_max = 0.0
			"track": print("otopilot: en büyük şerit sapması %.2f m, en yüksek hız %.0f km/s" % [off_max, vtop])
			"studio": main.set_studio(true)
			"hide": main.car.body.nodes[v].visible = not main.car.body.nodes[v].visible
			"fov": main.rig.cam.fov = float(v); main.rig._idle = 0.0
			"look": var lq := v.split("/"); main.rig._look = Vector2(float(lq[0]), float(lq[1]))
			"tex": for q in main.screens.draws: main.screens.draws[q].get_viewport().get_texture().get_image().save_png("%s/t_%s.png" % [out, q])
			"mirtex": for q in main.mirrors.items.size(): (main.mirrors.items[q].vp as SubViewport).get_texture().get_image().save_exr("%s/t_mir%d.exr" % [out, q]); var im: Image = (main.mirrors.items[q].vp as SubViewport).get_texture().get_image(); im.convert(Image.FORMAT_RGB8); im.linear_to_srgb(); im.save_png("%s/t_mir%d.png" % [out, q])
			"box":
				for q in ["ScreenCluster", "ScreenRadio", "Steering", "MirrorIn"]: var mi: MeshInstance3D = main.car.body.nodes[q]; print(q, " ", (main.car.body.model.global_transform.affine_inverse() * mi.global_transform) * mi.get_aabb())
				for q in main.mirrors.items: print(q.c, q.sz)
			"st": print("studio ", main.in_studio, " ", main.studio.global_position, " car ", main.car.global_position)
			"perf": await _perf()
			"func": var ft: Node = load("res://tools_dev/functest.gd").new(); ft.main = main; add_child(ft); await ft.run(v)
			"span":
				var f := v.split("/"); var inv: Transform3D = main.car.body.model.global_transform.affine_inverse()
				for nm in ["Hood", "Ext", "Engine", "Int", "Under", "Glass_Windshield", "Wiper_1"]:
					var nd: MeshInstance3D = main.car.body.nodes[nm]; var tr: Transform3D = inv * nd.global_transform
					for si in nd.mesh.get_surface_count():
						var lo := 9.0; var hi := -9.0
						for vv in nd.mesh.surface_get_arrays(si)[Mesh.ARRAY_VERTEX]:
							var pp: Vector3 = tr * vv
							if absf(pp.x - float(f[0])) < 0.04 and absf(pp.z - float(f[1])) < 0.03 and pp.y > 0.75: lo = minf(lo, pp.y); hi = maxf(hi, pp.y)
						if hi > 0: print("  %s x=%s z=%s %s y %.3f..%.3f" % [nm, f[0], f[1], nd.mesh.surface_get_material(si).resource_name, lo, hi])
			"blame":
				var bf := v.split("/"); var rc := Rect2i(int(bf[0]), int(bf[1]), int(bf[2]), int(bf[3])); var ref_im: Image
				for nd in [null] + main.car.body.nodes.values():
					if nd != null and not nd is MeshInstance3D: continue
					if nd: nd.visible = false
					for ii in 3: await RenderingServer.frame_post_draw
					var g := get_viewport().get_texture().get_image().get_region(rc); if nd: nd.visible = true
					if nd == null: ref_im = g; continue
					var df := 0.0
					for yy in g.get_height(): for xx in g.get_width(): df += absf(g.get_pixel(xx, yy).get_luminance() - ref_im.get_pixel(xx, yy).get_luminance())
					df /= g.get_width() * g.get_height(); if df > 0.03: print("  blame ", nd.name, " ", snappedf(df, 0.001))
			"who":
				var f := v.split("/"); var bb := AABB(Vector3(float(f[0]), float(f[1]), float(f[2])), Vector3(float(f[3]), float(f[4]), float(f[5]))); var inv: Transform3D = main.car.body.model.global_transform.affine_inverse()
				for nd in main.car.body.nodes.values():
					if not nd is MeshInstance3D: continue
					var tr: Transform3D = inv * nd.global_transform
					for si in nd.mesh.get_surface_count():
						var cnt := 0; var ex := Vector3.ZERO
						for vv in nd.mesh.surface_get_arrays(si)[Mesh.ARRAY_VERTEX]: if bb.has_point(tr * vv): cnt += 1; ex = tr * vv
						if cnt > 0: print("  who ", nd.name, " ", nd.mesh.surface_get_material(si).resource_name, " ", cnt, " ", ex)
			"nohelp": main.hud.help.visible = false
			"nohud": main.hud.visible = false
			"at": var q := v.split("/"); main.car.reset_to(Transform3D(Basis(Vector3.UP, deg_to_rad(float(q[2]))), Vector3(float(q[0]), main.world.height_at(float(q[0]), float(q[1])) + 0.15, float(q[1]))))
			"log": print("%-10s v=%.1f km/s rpm=%d gear=%s y=%.2f up=%.3f steer=%.2f loads=%s comp=%s fps=%d" % [v, main.car.speed * 3.6, main.car.rpm, main.car.gear_name(), main.car.global_position.y, main.car.global_basis.y.y, main.car.steer_angle, main.car.wheels.map(func(w): return int(w.load)), main.car.wheels.map(func(w): return snappedf(w.comp, 0.001)), Engine.get_frames_per_second()])
	get_tree().quit()
