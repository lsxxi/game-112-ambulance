class_name Mirrors
extends Node
## Live door mirrors and rear-view mirror, rendered only in the driver's seat; one mirror per frame
var car: Vehicle
var rig: CameraRig
var env: Environment
var items := []
var _n := 0

func _ready() -> void:
	process_priority = 20
	for d in [["MirrorIn", Vector2i(560, 150), 0.0, 1.0, 0.05], ["MirU_L", Vector2i(300, 330), -0.16, 0.60, 0.12], ["MirU_R", Vector2i(300, 330), 0.16, 0.60, 0.12], ["MirD_L", Vector2i(300, 160), -0.26, 0.36, 0.12], ["MirD_R", Vector2i(300, 160), 0.26, 0.36, 0.12]]:
		var mi: MeshInstance3D = car.body.nodes[d[0]]
		for i in mi.mesh.get_surface_count():
			if mi.mesh.surface_get_material(i).resource_name != "mirror": continue
			var v: PackedVector3Array = mi.mesh.surface_get_arrays(i)[Mesh.ARRAY_VERTEX]; var nn: PackedVector3Array = mi.mesh.surface_get_arrays(i)[Mesh.ARRAY_NORMAL]
			var n := Vector3.ZERO
			for q in nn: if q.z > 0.5: n += q
			n = n.normalized(); var ax := Vector3.UP.cross(-n).normalized() * -1.0; ax = n.cross(Vector3.UP).normalized(); var ay := ax.cross(n).normalized(); var lo := Vector2(1e9, 1e9); var hi := -lo
			for q in v: var p := Vector2(q.dot(ax), q.dot(ay)); lo = lo.min(p); hi = hi.max(p)
			var sz := hi - lo; var mid := (lo + hi) * 0.5; var depth := 0.0
			for q in v: depth += q.dot(n) / v.size()
			var c := ax * mid.x + ay * mid.y + n * depth
			var vp := SubViewport.new(); vp.size = d[1]; vp.use_hdr_2d = true; vp.msaa_3d = Viewport.MSAA_2X; vp.render_target_update_mode = SubViewport.UPDATE_DISABLED; vp.positional_shadow_atlas_size = 0; add_child(vp)
			var cam := Camera3D.new(); vp.add_child(cam); cam.current = true
			var m := ShaderMaterial.new(); m.shader = preload("res://shaders/mirror.gdshader"); m.set_shader_parameter("tex", vp.get_texture()); m.set_shader_parameter("c", c); m.set_shader_parameter("ax", ax / sz.x); m.set_shader_parameter("ay", ay / sz.y); mi.set_surface_override_material(i, m)
			items.append({"mi": mi, "c": c, "ay": ay, "sz": sz, "vp": vp, "cam": cam, "m": m, "out": d[2], "k": d[3], "gap": d[4], "live": false})

func sync_env(e: Environment) -> void:
	env = e.duplicate(); env.tonemap_mode = Environment.TONE_MAPPER_LINEAR; env.tonemap_exposure = 1.0; env.glow_enabled = false; env.ssao_enabled = false; env.ssr_enabled = false; env.adjustment_enabled = false
	for i in items: i.cam.environment = env

func _process(_dt: float) -> void:
	var on := rig.mode == 1; _n += 1
	for k in items.size():
		var i: Dictionary = items[k]
		if i.live != on: i.live = on; i.m.set_shader_parameter("live", 1.0 if on else 0.0)
		if not on: continue
		var t: Transform3D = (i.mi as Node3D).global_transform; var c: Vector3 = t * (i.c as Vector3); var b := car.global_basis; var eye := rig.cam.global_position
		# ideal adjustment for this driver: the centre of the glass shows the road behind
		var rear: Vector3 = (b.z + b.x * i.out - b.y * 0.02).normalized(); var n: Vector3 = ((eye - c).normalized() + rear).normalized(); var e2: Vector3 = eye - n * 2.0 * (eye - c).dot(n); e2 = c + (e2 - c) * i.k     # k < 1: convex glass
		var fwd := n; var up: Vector3 = (b.y - fwd * b.y.dot(fwd)).normalized(); var right: Vector3 = fwd.cross(up); var cam: Camera3D = i.cam
		cam.global_transform = Transform3D(Basis(right, up, -fwd), e2); var rel: Vector3 = c - e2; var d: float = rel.dot(fwd)
		var nr: float = d + i.gap; var f: float = nr / d; cam.set_frustum(i.sz.y * f, Vector2(rel.dot(right), rel.dot(up)) * f, nr, 900.0)        # near plane just in front of the housing
		if _n % items.size() == k: i.vp.render_target_update_mode = SubViewport.UPDATE_ONCE
