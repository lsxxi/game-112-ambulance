class_name CameraRig
extends Node3D
## mouse: drag = look around, wheel = zoom.  Modes: chase / cockpit / patient compartment / bonnet / wheel / free orbit

const NAMES := ["Takip", "Sürücü koltuğu", "Hasta bölmesi", "Kaput üstü", "Tekerlek", "Serbest inceleme"]
var car: Vehicle
var cam: Camera3D
var mode := 0
var yaw := 0.0
var pitch := 0.24
var dist := 9.0
var _yaw_s := 0.0
var _pitch_s := 0.24
var _dist_s := 9.0
var _head := 0.0
var _idle := 0.0
var _focus := Vector3.ZERO
var _look := Vector2.ZERO
var eye_y := 1.735
var _acc := Vector3.ZERO
var _pv := Vector3.ZERO

func _ready() -> void:
	cam = Camera3D.new(); cam.fov = 55; cam.near = 0.05; cam.far = 2500; add_child(cam); cam.current = true; top_level = true
	process_priority = 10

func set_mode(m: int) -> void:
	mode = m % NAMES.size(); car.body.set_inside(mode if mode in [1, 2] else 0); _look = Vector2.ZERO; yaw = 0.0
	pitch = 0.17; dist = 9.0 if mode == 0 else 8.4
	if mode == 5: yaw = 2.5 - PI; pitch = 0.16
	_head = car.global_rotation.y; _focus = car.global_position; _yaw_s = yaw; _pitch_s = pitch; _dist_s = dist

func drag(d: Vector2) -> void:
	_idle = 0.0
	if mode in [1, 2, 3]: _look = Vector2(clampf(_look.x - d.x * 0.0035, -2.6, 2.6), clampf(_look.y - d.y * 0.0030, -0.9, 0.7))
	else: yaw -= d.x * 0.0055; pitch = clampf(pitch + d.y * 0.0045, -0.12, 1.45)

func zoom(s: float) -> void:
	if mode in [1, 2, 3]: cam.fov = clampf(cam.fov + s * 3.0, 28, 80)
	else: dist = clampf(dist * (1.0 + s * 0.10), 2.6, 26.0)

func _process(dt: float) -> void:
	if car == null: return
	var t := car.get_global_transform_interpolated(); _idle += dt; var v := car.linear_velocity; var a := (v - _pv) / maxf(dt, 0.001); _pv = v; _acc = _acc.lerp((t.basis.inverse() * a).limit_length(12.0), 1.0 - exp(-7.0 * dt))
	match mode:
		0, 5:
			var h := t.basis.get_euler().y
			if mode == 0:
				if _idle > 2.2 and car.kmh() > 8.0: yaw = lerp_angle(yaw, 0.0, 1.0 - exp(-1.6 * dt))
				_head = lerp_angle(_head, h, 1.0 - exp(-(3.2 + car.kmh() * 0.02) * dt))
			else: _head = h
			_yaw_s = lerpf(_yaw_s, yaw, 1.0 - exp(-16.0 * dt)); _pitch_s = lerpf(_pitch_s, pitch, 1.0 - exp(-16.0 * dt)); _dist_s = lerpf(_dist_s, dist, 1.0 - exp(-9.0 * dt))
			_focus = t.origin + Vector3.UP * lerpf(1.05, 1.35, clampf(_dist_s / 9.0, 0, 1))
			var b := Basis(Vector3.UP, _head + _yaw_s) * Basis(Vector3.RIGHT, -_pitch_s); var p := _focus + b.z * (_dist_s + car.kmh() * 0.006 * (1.0 if mode == 0 else 0.0))
			var q := PhysicsRayQueryParameters3D.create(_focus, p, 1); var r := get_world_3d().direct_space_state.intersect_ray(q)
			if r: p = r.position + r.normal * 0.15 + (_focus - p).normalized() * 0.1
			cam.global_transform = Transform3D(Basis(), p).looking_at(_focus, Vector3.UP); cam.fov = lerpf(cam.fov, 46.0 + car.kmh() * 0.08, 1.0 - exp(-4.0 * dt))
		1:
			var o := Vector3(-0.415, eye_y, 1.02 - CarBody.WHEELBASE * 0.5) + Vector3(-_acc.x * 0.0022, 0, -_acc.z * 0.0032)
			cam.global_transform = t * Transform3D(Basis(Vector3.UP, _look.x) * Basis(Vector3.RIGHT, _look.y - 0.17), o + Vector3(_look.x * -0.02, 0, 0))
		2: cam.global_transform = t * Transform3D(Basis(Vector3.UP, _look.x + 0.22) * Basis(Vector3.RIGHT, _look.y - 0.18), Vector3(0.42, 1.86, 4.45 - CarBody.WHEELBASE * 0.5) + Vector3(-_acc.x, 0, -_acc.z) * 0.0025)
		3: cam.global_transform = t * Transform3D(Basis(Vector3.UP, _look.x) * Basis(Vector3.RIGHT, _look.y - 0.06), Vector3(0, 1.62, -2.05))
		4: cam.global_transform = t * Transform3D(Basis(), Vector3(-2.05, 0.72, -3.4)).looking_at(Vector3(-0.86, 0.62, -1.25), Vector3.UP); cam.fov = 50
