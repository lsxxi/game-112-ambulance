class_name Studio
extends RefCounted
## white photo studio used for the showroom mode (F2) and for the comparison pictures

static func environment() -> Environment:
	var e := Environment.new(); var s := Sky.new(); var m := ShaderMaterial.new(); m.shader = preload("res://shaders/studio_sky.gdshader"); s.sky_material = m; s.radiance_size = Sky.RADIANCE_SIZE_512
	e.background_mode = Environment.BG_SKY; e.sky = s; e.ambient_light_source = Environment.AMBIENT_SOURCE_SKY; e.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	e.tonemap_mode = Environment.TONE_MAPPER_LINEAR; e.ssao_enabled = true; e.ssao_radius = 0.6; e.ssao_intensity = 1.6; e.ssao_power = 1.4
	e.glow_enabled = true; e.glow_intensity = 0.25; e.glow_bloom = 0.0; e.glow_hdr_threshold = 1.6
	return e

static func stage() -> Node3D:
	var n := Node3D.new(); var f := MeshInstance3D.new(); var q := PlaneMesh.new(); q.size = Vector2(80, 80); f.mesh = q
	var m := ShaderMaterial.new(); m.shader = preload("res://shaders/studio_floor.gdshader"); f.material_override = m; n.add_child(f)
	var l := DirectionalLight3D.new(); l.rotation_degrees = Vector3(-72, 25, 0); l.light_energy = 0.55; l.light_specular = 0.0; l.shadow_enabled = true; l.light_angular_distance = 7.0; l.shadow_blur = 2.5; l.directional_shadow_max_distance = 40; l.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS; n.add_child(l)
	return n
