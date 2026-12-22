class_name World
extends Node3D
## Landscape with a 2.5 km road loop, forecourt, trees and grass. Data comes from tools/world/*.py

const W := "res://world/"
var info: Dictionary
var height: PackedFloat32Array
var sky_mat: ShaderMaterial
var env: Environment
var sun: DirectionalLight3D
var ground_mats: Array[ShaderMaterial] = []
var grass_mat: ShaderMaterial
var lamps: Array[Light3D] = []
var lamp_mats: Array[StandardMaterial3D] = []
var road_c: PackedFloat32Array
var rain: GPUParticles3D
var rain_mat: ShaderMaterial

func _raw(f: String) -> PackedByteArray: return FileAccess.get_file_as_bytes(W + f)

func _ready() -> void:
	info = JSON.parse_string(FileAccess.get_file_as_string(W + "world.json"))
	height = _raw("height.bin").to_float32_array(); road_c = _raw("road_c.bin").to_float32_array()
	var n := int(info.n)
	var htex := ImageTexture.create_from_image(Image.create_from_data(n, n, false, Image.FORMAT_RF, _raw("height.bin")))
	var noise: Texture2D = load(W + "noise.png"); var mask: Texture2D = load(W + "mask.png")
	_sky(noise)
	# --- terrain
	var tm := _shader("terrain", {"height_tex": htex, "mask_tex": mask, "noise_tex": noise}); ground_mats.append(tm)
	var q := 64
	for cz in (n - 1) / q:
		for cx in (n - 1) / q:
			var st := PackedVector3Array(); st.resize((q + 1) * (q + 1)); var nm := PackedVector3Array(); nm.resize(st.size()); nm.fill(Vector3.UP)
			for z in q + 1:
				for x in q + 1:
					var gx: int = cx * q + x; var gz: int = cz * q + z
					st[z * (q + 1) + x] = Vector3(gx * 2.0 - 512.0, height[gz * n + gx], gz * 2.0 - 512.0)
			var ix := PackedInt32Array(); ix.resize(q * q * 6); var k := 0
			for z in q:
				for x in q:
					var a := z * (q + 1) + x; var b := a + 1; var c := a + q + 1; var d := c + 1
					ix[k] = a; ix[k + 1] = b; ix[k + 2] = c; ix[k + 3] = b; ix[k + 4] = d; ix[k + 5] = c; k += 6
			_mesh(st, nm, PackedVector2Array(), ix, tm).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	var hs := HeightMapShape3D.new(); hs.map_width = n; hs.map_depth = n; var half := height.duplicate()
	for i in half.size(): half[i] *= 0.5
	hs.map_data = half; _body(hs, Transform3D(Basis.from_scale(Vector3(2, 2, 2)), Vector3.ZERO), "terrain")
	# --- road
	var rm := _shader("road", {"noise_tex": noise, "mode": 0}); ground_mats.append(rm)
	var rv := _raw("road_v.bin").to_vector3_array(); var ri := _raw("road_i.bin").to_int32_array()
	_mesh(rv, _raw("road_n.bin").to_vector3_array(), _raw("road_uv.bin").to_vector2_array(), ri, rm)
	var faces := PackedVector3Array(); faces.resize(ri.size())
	for i in ri.size(): faces[i] = rv[ri[i]]
	var cs := ConcavePolygonShape3D.new(); cs.set_faces(faces); cs.backface_collision = true; _body(cs, Transform3D.IDENTITY, "road")
	# --- forecourt
	var pm := _shader("road", {"noise_tex": noise, "mode": 1}); ground_mats.append(pm)
	var pl := MeshInstance3D.new(); var pq := PlaneMesh.new(); pq.size = Vector2(63, 60); pl.mesh = pq; pl.material_override = pm; pl.position = Vector3(-4.5, -0.012, 0); add_child(pl)
	var bs := BoxShape3D.new(); bs.size = Vector3(63, 1, 60); _body(bs, Transform3D(Basis(), Vector3(-4.5, -0.512, 0)), "road")
	_trees(); _grass(htex, mask, noise); _props(); _rain()

func _shader(f: String, p: Dictionary) -> ShaderMaterial:
	var m := ShaderMaterial.new(); m.shader = load("res://shaders/%s.gdshader" % f)
	for k in p: m.set_shader_parameter(k, p[k])
	return m

func _mesh(v: PackedVector3Array, n: PackedVector3Array, uv: PackedVector2Array, i: PackedInt32Array, m: Material) -> MeshInstance3D:
	var a := []; a.resize(Mesh.ARRAY_MAX); a[Mesh.ARRAY_VERTEX] = v; a[Mesh.ARRAY_NORMAL] = n; a[Mesh.ARRAY_INDEX] = i
	if uv.size(): a[Mesh.ARRAY_TEX_UV] = uv
	var am := ArrayMesh.new(); am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a); var mi := MeshInstance3D.new(); mi.mesh = am; mi.material_override = m; add_child(mi); return mi

func _body(s: Shape3D, t: Transform3D, kind: String) -> void:
	var b := StaticBody3D.new(); b.collision_layer = 1; b.set_meta("surface", kind); var c := CollisionShape3D.new(); c.shape = s; c.transform = t; b.add_child(c); add_child(b)

func height_at(x: float, z: float) -> float:
	var n := int(info.n); var fx := clampf((x + 512.0) * 0.5, 0, n - 1.001); var fz := clampf((z + 512.0) * 0.5, 0, n - 1.001); var ix := int(fx); var iz := int(fz); fx -= ix; fz -= iz
	return lerpf(lerpf(height[iz * n + ix], height[iz * n + ix + 1], fx), lerpf(height[(iz + 1) * n + ix], height[(iz + 1) * n + ix + 1], fx), fz)

func _trees() -> void:
	var meta: Array = JSON.parse_string(FileAccess.get_file_as_string(W + "trees.json")); var t := _raw("trees.bin").to_float32_array()
	var leaf := _shader("tree", {"tex": load(W + "leaves.png")}); var imp := _shader("tree", {"tex": load(W + "impostor.png"), "impostor": true})
	var near := []; var far := []
	for i in 4:
		var a := []; a.resize(Mesh.ARRAY_MAX); a[Mesh.ARRAY_VERTEX] = _raw("tree%d_v.bin" % i).to_vector3_array(); a[Mesh.ARRAY_NORMAL] = _raw("tree%d_n.bin" % i).to_vector3_array(); a[Mesh.ARRAY_TEX_UV] = _raw("tree%d_u.bin" % i).to_vector2_array()
		var c := PackedColorArray(); var cf := _raw("tree%d_c.bin" % i).to_float32_array(); c.resize(cf.size() / 4)
		for k in c.size(): c[k] = Color(cf[k * 4], cf[k * 4 + 1], cf[k * 4 + 2], 1)
		a[Mesh.ARRAY_COLOR] = c; a[Mesh.ARRAY_INDEX] = _raw("tree%d_i.bin" % i).to_int32_array()
		var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a); m.surface_set_material(0, leaf); near.append(m)
		var w: float = meta[i].w * 0.5; var h: float = meta[i].h; var v := PackedVector3Array(); var nn := PackedVector3Array(); var uv := PackedVector2Array(); var ix := PackedInt32Array(); var cc := PackedColorArray()
		for r in 3:
			var d := Vector3(cos(r * PI / 3.0), 0, sin(r * PI / 3.0)); var o := v.size()
			v.append_array([-d * w, d * w, d * w + Vector3.UP * h, -d * w + Vector3.UP * h]); nn.append_array([(-d + Vector3.UP * 0.6).normalized(), (d + Vector3.UP * 0.6).normalized(), (d + Vector3.UP).normalized(), (-d + Vector3.UP).normalized()])
			uv.append_array([Vector2(i * 0.25 + 0.002, 0.998), Vector2(i * 0.25 + 0.248, 0.998), Vector2(i * 0.25 + 0.248, 0.002), Vector2(i * 0.25 + 0.002, 0.002)]); ix.append_array([o, o + 1, o + 2, o, o + 2, o + 3]); cc.append_array([Color(0, 1, 0.5), Color(0, 1, 0.5), Color(0.5, 1, 0.5), Color(0.5, 1, 0.5)])
		var b := []; b.resize(Mesh.ARRAY_MAX); b[Mesh.ARRAY_VERTEX] = v; b[Mesh.ARRAY_NORMAL] = nn; b[Mesh.ARRAY_TEX_UV] = uv; b[Mesh.ARRAY_INDEX] = ix; b[Mesh.ARRAY_COLOR] = cc
		var fm := ArrayMesh.new(); fm.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, b); fm.surface_set_material(0, imp); far.append(fm)
	var cells := {}; var trunk := CylinderShape3D.new(); trunk.radius = 0.22; trunk.height = 5.0; var tb := StaticBody3D.new(); tb.collision_layer = 1; tb.set_meta("surface", "tree"); add_child(tb)
	for k in t.size() / 6:
		var p := Vector3(t[k * 6], t[k * 6 + 1], t[k * 6 + 2]); var ty := int(t[k * 6 + 5]); var key := Vector3i(floori(p.x / 96.0), floori(p.z / 96.0), ty)
		if not cells.has(key): cells[key] = []
		cells[key].append(Transform3D(Basis(Vector3.UP, t[k * 6 + 4]).scaled(Vector3.ONE * t[k * 6 + 3]), p))
		var cs := CollisionShape3D.new(); cs.shape = trunk; cs.position = p + Vector3.UP * 2.0; tb.add_child(cs)
	for key in cells:
		for lod in 2:
			var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.mesh = (near if lod == 0 else far)[key.z]; mm.instance_count = cells[key].size(); var org := Vector3((key.x + 0.5) * 96.0, 0, (key.y + 0.5) * 96.0)
			for i in mm.instance_count: var tr: Transform3D = cells[key][i]; tr.origin -= org; mm.set_instance_transform(i, tr)
			var mi := MultiMeshInstance3D.new(); mi.multimesh = mm; mi.position = org; add_child(mi)
			if lod == 0: mi.visibility_range_end = 170.0; mi.visibility_range_end_margin = 8.0
			else: mi.visibility_range_begin = 170.0; mi.visibility_range_begin_margin = 8.0; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF

func _grass(h: Texture2D, m: Texture2D, n: Texture2D) -> void:
	grass_mat = _shader("grass", {"height_tex": h, "mask_tex": m, "noise_tex": n, "area": 72.0})
	var v := PackedVector3Array(); var uv := PackedVector2Array(); var ix := PackedInt32Array(); var rng := RandomNumberGenerator.new(); rng.seed = 5
	for b in 7:
		var a := rng.randf() * TAU; var d := Vector3(cos(a), 0, sin(a)); var o := Vector3(rng.randf_range(-0.10, 0.10), 0, rng.randf_range(-0.10, 0.10)); var hh := rng.randf_range(0.14, 0.34); var ln := Vector3(-d.z, 0, d.x) * rng.randf_range(0.03, 0.13); var w := 0.0065; var i := v.size()
		v.append_array([o - d * w, o + d * w, o + d * w * 0.8 + ln * 0.35 + Vector3.UP * hh * 0.55, o - d * w * 0.8 + ln * 0.35 + Vector3.UP * hh * 0.55, o + ln + Vector3.UP * hh]); uv.append_array([Vector2(0, 0), Vector2(1, 0), Vector2(1, 0.55), Vector2(0, 0.55), Vector2(0.5, 1)]); ix.append_array([i, i + 1, i + 2, i, i + 2, i + 3, i + 3, i + 2, i + 4])
	var nn := PackedVector3Array(); nn.resize(v.size()); nn.fill(Vector3.UP); var a2 := []; a2.resize(Mesh.ARRAY_MAX); a2[Mesh.ARRAY_VERTEX] = v; a2[Mesh.ARRAY_NORMAL] = nn; a2[Mesh.ARRAY_TEX_UV] = uv; a2[Mesh.ARRAY_INDEX] = ix
	var am := ArrayMesh.new(); am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a2); var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.mesh = am; mm.instance_count = 52000
	for i in mm.instance_count: mm.set_instance_transform(i, Transform3D(Basis(Vector3.UP, rng.randf() * TAU), Vector3(rng.randf() * 72.0, 0, rng.randf() * 72.0)))
	var mi := MultiMeshInstance3D.new(); mi.multimesh = mm; mi.material_override = grass_mat; mi.custom_aabb = AABB(Vector3(-600, -100, -600), Vector3(1200, 300, 1200)); mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(mi)

func _std(c: Color, r := 0.6, m := 0.0) -> StandardMaterial3D:
	var s := StandardMaterial3D.new(); s.albedo_color = c; s.roughness = r; s.metallic = m; return s

func _box(size: Vector3, pos: Vector3, m: Material, solid := false) -> MeshInstance3D:
	var mi := MeshInstance3D.new(); var b := BoxMesh.new(); b.size = size; mi.mesh = b; mi.position = pos; mi.material_override = m; add_child(mi)
	if solid: var s := BoxShape3D.new(); s.size = size; _body(s, Transform3D(Basis(), pos), "wall")
	return mi

func _props() -> void:
	# showroom building at the west edge of the forecourt
	var white := _std(Color(0.72, 0.72, 0.70), 0.55); var dark := _std(Color(0.055, 0.06, 0.062), 0.5); var khaki := _std(Color(0.50, 0.03, 0.035), 0.5); var tile := _std(Color(0.42, 0.42, 0.41), 0.18)
	var gl := _std(Color(0.05, 0.07, 0.075, 0.35), 0.03, 0.2); gl.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	_box(Vector3(9.5, 0.10, 28), Vector3(-31.5, 0.03, 0), tile); _box(Vector3(10.5, 0.9, 30), Vector3(-31.2, 5.05, 0), khaki, true); _box(Vector3(0.3, 4.6, 28.2), Vector3(-36.1, 2.3, 0), white, true)
	for s in [-1, 1]: _box(Vector3(9.4, 4.6, 0.3), Vector3(-31.4, 2.3, s * 14.0), white, true)
	_box(Vector3(0.04, 4.5, 27.6), Vector3(-26.9, 2.3, 0), gl, true); _box(Vector3(4.2, 0.14, 27.4), Vector3(-34.0, 3.3, 0), white); _box(Vector3(0.12, 3.2, 27.4), Vector3(-35.8, 1.7, 0), khaki)
	for i in 8: _box(Vector3(0.09, 4.6, 0.06), Vector3(-26.9, 2.3, -13.8 + i * 27.6 / 7.0), dark)
	var t := MeshInstance3D.new(); var tx := TextMesh.new(); tx.text = "112 ACİL SAĞLIK HİZMETLERİ İSTASYONU"; tx.font_size = 64; tx.pixel_size = 0.0085; tx.depth = 0.05; t.mesh = tx; t.rotation_degrees.y = 90; t.position = Vector3(-25.93, 5.05, 0); var wm := _std(Color(0.9, 0.9, 0.88), 0.4); wm.emission_enabled = true; wm.emission = Color(1, 1, 0.96); wm.emission_energy_multiplier = 0.0; t.material_override = wm; add_child(t); lamp_mats.append(wm)
	for z in [-9.0, 0.0, 9.0]: var o := OmniLight3D.new(); o.position = Vector3(-31, 3.9, z); o.omni_range = 13; o.light_energy = 0; o.light_color = Color(1, 0.95, 0.88); o.set_meta("e", 2.2); add_child(o); lamps.append(o)
	# lamp posts
	var steel := _std(Color(0.16, 0.17, 0.17), 0.45, 0.5); var hd := _std(Color(0.8, 0.8, 0.78), 0.3); hd.emission_enabled = true; hd.emission = Color(1.0, 0.90, 0.76); hd.emission_energy_multiplier = 0.0; lamp_mats.append(hd)
	for p in [Vector2(-18, -28), Vector2(8, -28), Vector2(-18, 28), Vector2(8, 28), Vector2(-5, -28), Vector2(-5, 28), Vector2(38.5, -48), Vector2(38.5, 0), Vector2(38.5, 48)]:
		var y := height_at(p.x, p.y) - 0.2; var s := -signf(p.y) if absf(p.x) < 30 else 0.0; var ax := Vector3(0, 0, s) if s != 0.0 else Vector3(-1, 0, 0)
		var c := MeshInstance3D.new(); var cm := CylinderMesh.new(); cm.bottom_radius = 0.085; cm.top_radius = 0.05; cm.height = 7.4; c.mesh = cm; c.position = Vector3(p.x, y + 3.7, p.y); c.material_override = steel; add_child(c)
		var arm := _box(Vector3(0.08, 0.06, 1.7) if s != 0.0 else Vector3(1.7, 0.06, 0.08), Vector3(p.x, y + 7.38, p.y) + ax * 0.8, steel); arm.name = "Arm"; _box(Vector3(0.24, 0.05, 0.62) if s != 0.0 else Vector3(0.62, 0.05, 0.24), Vector3(p.x, y + 7.33, p.y) + ax * 1.5, hd)
		var l := SpotLight3D.new(); l.position = Vector3(p.x, y + 7.2, p.y) + ax * 1.5; l.rotation_degrees.x = -90; l.spot_range = 30; l.spot_angle = 74; l.spot_attenuation = 0.7; l.light_color = Color(1.0, 0.88, 0.70); l.light_energy = 0; l.shadow_enabled = false; l.set_meta("e", 13.0); l.light_specular = 0.7; add_child(l); lamps.append(l)
		var sh := CylinderShape3D.new(); sh.radius = 0.09; sh.height = 7.4; _body(sh, Transform3D(Basis(), Vector3(p.x, y + 3.7, p.y)), "wall")
	# delineator posts along the road
	var post := BoxMesh.new(); post.size = Vector3(0.11, 1.0, 0.045); var refl := BoxMesh.new(); refl.size = Vector3(0.05, 0.16, 0.052)
	var tr := []; var n := road_c.size() / 6
	for i in range(0, n, 12):
		var c := Vector3(road_c[i * 6], road_c[i * 6 + 1], road_c[i * 6 + 2]); var sd := Vector3(road_c[i * 6 + 3], 0, road_c[i * 6 + 5])
		for s in [-1, 1]:
			var p: Vector3 = c + sd * 5.35 * s
			if p.x < 30 and absf(p.z) < 32 and p.x > -40: continue
			p.y = height_at(p.x, p.z) + 0.42; tr.append(Transform3D(Basis(sd, Vector3.UP, sd.cross(Vector3.UP)), p))
	for k in 2:
		var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.mesh = post if k == 0 else refl; mm.instance_count = tr.size()
		for i in tr.size(): mm.set_instance_transform(i, tr[i].translated_local(Vector3(0, 0.30 * k, 0)))
		var mi := MultiMeshInstance3D.new(); mi.multimesh = mm; mi.material_override = white if k == 0 else _std(Color(0.9, 0.25, 0.05), 0.2, 0.3); mi.visibility_range_end = 260; add_child(mi)

func _rain() -> void:
	rain = GPUParticles3D.new(); rain.amount = 7000; rain.lifetime = 0.75; rain.emitting = false; rain.visible = false; rain.visibility_aabb = AABB(Vector3(-20, -14, -20), Vector3(40, 28, 40)); rain.local_coords = false
	var p := ParticleProcessMaterial.new(); p.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX; p.emission_box_extents = Vector3(16, 0.5, 16); p.direction = Vector3(0.08, -1, 0.03); p.spread = 1.5; p.initial_velocity_min = 13; p.initial_velocity_max = 16; p.gravity = Vector3.ZERO; rain.process_material = p
	var q := QuadMesh.new(); q.size = Vector2(0.006, 0.42); rain_mat = _shader("rain", {}); q.material = rain_mat; rain.draw_pass_1 = q; add_child(rain)

func _sky(noise: Texture2D) -> void:
	env = Environment.new(); var s := Sky.new(); sky_mat = ShaderMaterial.new(); sky_mat.shader = preload("res://shaders/sky.gdshader"); sky_mat.set_shader_parameter("noise_tex", noise); s.sky_material = sky_mat; s.radiance_size = Sky.RADIANCE_SIZE_256; s.process_mode = Sky.PROCESS_MODE_INCREMENTAL
	env.background_mode = Environment.BG_SKY; env.sky = s; env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY; env.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	env.tonemap_mode = Environment.TONE_MAPPER_AGX; env.ssao_enabled = true; env.ssao_radius = 0.8; env.ssao_intensity = 1.8; env.ssr_enabled = true; env.ssr_max_steps = 48; env.ssr_fade_out = 3.0
	env.glow_enabled = true; env.glow_intensity = 0.55; env.glow_bloom = 0.02; env.glow_hdr_threshold = 2.1; env.glow_blend_mode = Environment.GLOW_BLEND_MODE_SOFTLIGHT if false else Environment.GLOW_BLEND_MODE_SCREEN
	env.adjustment_enabled = true; env.adjustment_contrast = 1.07; env.adjustment_saturation = 1.10
	env.fog_enabled = true; env.fog_aerial_perspective = 0.75; env.fog_density = 0.0009; env.fog_sky_affect = 0.0
	sun = DirectionalLight3D.new(); sun.shadow_enabled = true; sun.directional_shadow_max_distance = 140; sun.directional_shadow_split_1 = 0.055; sun.directional_shadow_split_2 = 0.16; sun.directional_shadow_split_3 = 0.42; sun.light_angular_distance = 0.5; sun.shadow_blur = 1.0; sun.shadow_bias = 0.03; sun.shadow_normal_bias = 1.0; add_child(sun)

const TIMES := [
	{"name": "Gündüz", "rot": Vector3(-44, 128, 0), "sun": Color(1.0, 0.95, 0.86), "e": 2.5, "zen": Vector3(0.085, 0.20, 0.46), "hor": Vector3(0.52, 0.66, 0.82), "lit": Vector3(1.05, 1.03, 1.0), "dark": Vector3(0.50, 0.57, 0.66), "energy": 1.0, "expo": 1.18, "stars": 0.0, "lamps": 0.0, "fog": Color(0.60, 0.70, 0.80)},
	{"name": "Gün batımı", "rot": Vector3(-9.5, 118, 0), "sun": Color(1.0, 0.70, 0.44), "e": 2.1, "zen": Vector3(0.075, 0.12, 0.27), "hor": Vector3(0.74, 0.50, 0.34), "lit": Vector3(1.15, 0.66, 0.42), "dark": Vector3(0.24, 0.22, 0.30), "energy": 0.75, "expo": 1.15, "stars": 0.0, "lamps": 0.7, "fog": Color(0.70, 0.46, 0.32)},
	{"name": "Gece", "rot": Vector3(-38, 150, 0), "sun": Color(0.70, 0.79, 1.0), "e": 0.22, "zen": Vector3(0.010, 0.014, 0.027), "hor": Vector3(0.034, 0.040, 0.054), "lit": Vector3(0.040, 0.044, 0.054), "dark": Vector3(0.014, 0.017, 0.023), "energy": 1.0, "expo": 1.75, "stars": 0.8, "lamps": 1.0, "fog": Color(0.012, 0.017, 0.028)}]

func set_time(i: int, raining: bool) -> void:
	var t: Dictionary = TIMES[i]; sun.rotation_degrees = t.rot; sun.light_color = t.sun; sun.light_energy = t.e * (0.22 if raining else 1.0)
	var d := sun.global_basis.z if sun.is_inside_tree() else sun.basis.z
	var g := Vector3(0.30, 0.31, 0.33) if raining else Vector3.ONE; var grey := 0.75 if raining else 0.0
	var mixg := func(v: Vector3) -> Vector3: var l := v.dot(Vector3(0.3, 0.5, 0.2)); return v.lerp(Vector3(l, l * 1.02, l * 1.06), grey) * (0.72 if raining else 1.0)
	for p in [["zenith", t.zen if not raining else t.hor * 0.75], ["horizon", t.hor], ["cloud_lit", t.lit * (0.62 if raining else 1.0)], ["cloud_dark", t.dark * (0.8 if raining else 1.0)]]: sky_mat.set_shader_parameter(p[0], mixg.call(p[1]))
	sky_mat.set_shader_parameter("sun_dir", d); sky_mat.set_shader_parameter("sun_col", Vector3(t.sun.r, t.sun.g, t.sun.b) * (1.0 if i < 2 else 0.05) * (0.12 if raining else 1.0)); sky_mat.set_shader_parameter("cover", 0.86 if raining else (0.50 if i < 2 else 0.42)); sky_mat.set_shader_parameter("energy", t.energy); sky_mat.set_shader_parameter("stars", t.stars * (0.0 if raining else 1.0)); sky_mat.set_shader_parameter("disk", 40.0 if i < 2 else 12.0)
	sky_mat.set_shader_parameter("ground", Vector3(0.13, 0.135, 0.10) * (1.0 if i == 0 else 0.6 if i == 1 else 0.03))
	env.tonemap_exposure = t.expo; env.fog_light_color = t.fog; env.fog_density = 0.0040 if raining else 0.0009; env.fog_light_energy = 0.6 if raining else 1.0
	for l in lamps: l.light_energy = l.get_meta("e") * t.lamps; l.visible = t.lamps > 0.0
	for m in lamp_mats: m.emission_energy_multiplier = 5.0 * t.lamps
	for m in ground_mats: m.set_shader_parameter("wet", 1.0 if raining else 0.0)
	rain.emitting = raining; rain.visible = raining; rain_mat.set_shader_parameter("tint", Vector3(0.75, 0.80, 0.86) * [0.9, 0.7, 0.16][i])
