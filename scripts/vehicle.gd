class_name Vehicle
extends RigidBody3D
## Sprinter 316 CDI ambulance: ray-cast suspension, brush tyres with relaxation length, clutch, six gears, rear-wheel drive.
## Body origin = point on the ground half way between the axles, forward = -Z.

const WB := 3.665
const TRACK := 0.845
const R := 0.369
const COG := Vector3(0, 0.88, 0.12)
const GEARS: Array[float] = [-4.72, 0.0, 5.08, 2.61, 1.52, 1.0, 0.79, 0.68]        # R N 1..6 (approximate ratios)
const FINAL := 3.92
const IDLE := 760.0
const RPM_MAX := 4600.0
const TORQUE := [[600, 130], [1000, 245], [1400, 355], [2400, 360], [3000, 334], [3800, 304], [4200, 240], [4700, 90]]
const TOP := 0.72                 # ray start above the ground plane
const DROOP := 0.115              # static deflection
const MU := {"road": 0.90, "terrain": 0.62, "wall": 0.7, "tree": 0.6}

class Wheel:
	var key: String; var pos: Vector3; var front: bool; var side: float
	var k: float; var cb: float; var cr: float; var arb: float
	var comp := 0.0; var prev := 0.0; var load := 0.0; var contact := false; var surface := "road"
	var omega := 0.0; var spin := 0.0; var kappa := 0.0; var alpha := 0.0; var y := R; var steer := 0.0; var slip := 0.0; var fx := 0.0; var fy := 0.0

var wheels: Array[Wheel] = []
var body: CarBody
# input
var throttle := 0.0
var brake := 0.0
var steer_in := 0.0
var handbrake := 0.0
# state
var engine_on := true
var rpm := IDLE
var gear := 1                      # index in GEARS (1 = N)
var manual := false
var shift_t := 0.0
var clutch := 0.0
var load_out := 0.0
var speed := 0.0                   # m/s along the car
var steer_angle := 0.0
var odo := 0.0
var fuel := 0.78
var tc_active := false
var abs_active := false
var wet := 0.0
var impact := 0.0
var starter := 0.0
var _place: Transform3D
var _has_place := false
var _shift_target := 1
var _last_v := Vector3.ZERO

func _ready() -> void:
	mass = 3150.0; center_of_mass_mode = RigidBody3D.CENTER_OF_MASS_MODE_CUSTOM; center_of_mass = COG
	inertia = Vector3(8200, 8600, 2300); can_sleep = false; collision_layer = 2; collision_mask = 1; continuous_cd = true; linear_damp_mode = RigidBody3D.DAMP_MODE_REPLACE; angular_damp_mode = RigidBody3D.DAMP_MODE_REPLACE; linear_damp = 0.0; angular_damp = 0.05
	var pm := PhysicsMaterial.new(); pm.friction = 0.35; pm.bounce = 0.05; physics_material_override = pm
	for f in [true, false]:
		for s in [-1.0, 1.0]:
			var w := Wheel.new(); w.front = f; w.side = s; w.key = ("F" if f else "R") + ("L" if s < 0 else "R"); w.pos = Vector3(s * TRACK, TOP, -WB * 0.5 if f else WB * 0.5)
			var st := mass * 9.81 * (0.5 + (-COG.z if f else COG.z) / WB) * 0.5
			w.k = st / DROOP; var c := 2.0 * sqrt(w.k * st / 9.81); w.cb = c * 0.30; w.cr = c * 0.46; w.arb = 34000.0 if f else 16000.0; wheels.append(w)
	for b in [[Vector3(1.92, 0.80, 5.80), Vector3(0, 0.86, 0.21), 0.12], [Vector3(1.78, 1.24, 4.05), Vector3(0, 1.82, 1.02), 0.12]]:
		var c := CollisionShape3D.new(); var h := ConvexPolygonShape3D.new(); var pts := PackedVector3Array(); var e: Vector3 = b[0] * 0.5; var v: float = b[2]
		for i in 8:
			var q := Vector3(e.x if i & 1 else -e.x, e.y if i & 2 else -e.y, e.z if i & 4 else -e.z); var sg := q.sign()
			pts.append_array([q - Vector3(v, 0, 0) * sg, q - Vector3(0, v, 0) * sg, q - Vector3(0, 0, v * 2.0) * sg])
		h.points = pts; c.shape = h; c.position = b[1]; add_child(c)
	contact_monitor = true; max_contacts_reported = 4; body_entered.connect(func(_b: Node) -> void: impact = maxf(impact, (_last_v - linear_velocity).length()))
	body = CarBody.new(); body.position = Vector3(0, 0, -WB * 0.5); add_child(body)

func _torque(r: float) -> float:
	for i in range(1, TORQUE.size()):
		if r < TORQUE[i][0]: return lerpf(TORQUE[i - 1][1], TORQUE[i][1], clampf((r - TORQUE[i - 1][0]) / float(TORQUE[i][0] - TORQUE[i - 1][0]), 0, 1))
	return 0.0

func kmh() -> float: return absf(speed) * 3.6
func gear_name() -> String: return "R" if gear == 0 else "N" if gear == 1 else str(gear - 1)
func select(g: int) -> void:
	g = clampi(g, 0, 7)
	if g == gear and shift_t <= 0.0: return
	_shift_target = g; shift_t = 0.30 if gear > 1 and g > 1 else 0.18

## applied now and once more at the next physics tick, otherwise a step already in flight can overwrite it
func reset_to(t: Transform3D) -> void:
	_place = t; _has_place = true; _put(t)

func _put(t: Transform3D) -> void:
	global_transform = t; linear_velocity = Vector3.ZERO; angular_velocity = Vector3.ZERO
	for w in wheels: w.omega = 0.0; w.kappa = 0.0; w.alpha = 0.0; w.prev = 0.0
	reset_physics_interpolation()

func _gearbox(dt: float) -> void:
	if shift_t > 0.0:
		shift_t -= dt
		if shift_t <= 0.12: gear = _shift_target
		return
	if manual or gear < 2: return
	var th := throttle; var up := lerpf(1750.0, 3900.0, th * th * 0.6 + th * 0.4); var down := lerpf(1050.0, 1900.0, th * th)
	var wr := absf(speed) / R * 9.549 * FINAL
	var r := wr * GEARS[gear]
	if r > up and gear < 7 and wheels[2].slip < 0.4: select(gear + 1)
	elif gear > 2 and r < down and wr * GEARS[gear - 1] < up * 0.92: select(gear - 1)

func _physics_process(dt: float) -> void:
	if _has_place: _has_place = false; _put(_place); return
	var xf := global_transform; var up := xf.basis.y; var fwd := -xf.basis.z; speed = linear_velocity.dot(fwd); odo += absf(speed) * dt; _last_v = linear_velocity
	_gearbox(dt)
	# --- steering: speed dependent lock, Ackermann
	var lock := deg_to_rad(lerpf(38.0, 6.0, clampf(kmh() / 130.0, 0, 1) ** 0.55)); var rate := lerpf(2.6, 1.3, clampf(kmh() / 100.0, 0, 1))
	steer_angle = move_toward(steer_angle, steer_in * lock, rate * lock * dt * (1.5 if absf(steer_in) < 0.05 else 1.0))
	for w in wheels:
		w.steer = 0.0
		if w.front and absf(steer_angle) > 0.0001: var rad := WB / tan(steer_angle); w.steer = atan(WB / (rad + w.side * TRACK))
	# --- suspension
	var space := get_world_3d().direct_space_state; var q := PhysicsRayQueryParameters3D.new(); q.collision_mask = 1; q.hit_from_inside = false
	var hit := {}; var maxl := TOP - R + DROOP * 0.95 + R
	for w in wheels:
		var o := xf * w.pos; q.from = o; q.to = o - up * maxl; var h := space.intersect_ray(q); w.contact = not h.is_empty(); w.prev = w.comp
		if w.contact:
			w.comp = DROOP + TOP - o.distance_to(h.position); w.surface = h.collider.get_meta("surface", "road") if h.collider else "road"; hit[w] = h
		else: w.comp = 0.0
		w.y = R - DROOP + w.comp
	for i in 4:
		var w := wheels[i]; var other := wheels[i ^ 1]
		if not w.contact: w.load = 0.0; w.fx = 0.0; w.fy = 0.0; continue
		var vel := (w.comp - w.prev) / dt; vel = clampf(vel, -4.0, 4.0)
		var f := w.k * w.comp + (w.cb if vel > 0 else w.cr) * vel + w.arb * (w.comp - other.comp)
		if w.comp > 0.185: f += (w.comp - 0.185) * 520000.0
		w.load = clampf(f, 0.0, 52000.0)
	# --- drivetrain + tyres in sub-steps
	var sub := 4; var h2 := dt / sub; var ratio := GEARS[gear] * FINAL; var eng_i := 0.26; var iw := 2.1
	var c_on := 1.0 if gear != 1 and shift_t <= 0.0 else 0.0
	var ground := {}
	for w in wheels:
		w.slip = 0.0
		if not w.contact: continue
		var h: Dictionary = hit[w]; var n: Vector3 = h.normal; var d := fwd.rotated(up, w.steer); d = (d - n * d.dot(n)).normalized(); var s := d.cross(n).normalized()
		var p: Vector3 = h.position; var v := linear_velocity + angular_velocity.cross(p - (xf * center_of_mass)); ground[w] = [d, s, n, p, v.dot(d), v.dot(s), 0.0, 0.0]
	var abs_now := false; var tc_now := false
	for step in sub:
		var wr := (wheels[2].omega + wheels[3].omega) * 0.5; var we := rpm / 9.549
		# engine
		var thr := throttle if engine_on else 0.0
		if gear == 1 or shift_t > 0.0: thr = throttle * (0.55 if gear == 1 else 0.0) if engine_on else 0.0
		var ks := maxf(wheels[2].kappa, wheels[3].kappa) if gear > 1 else -minf(wheels[2].kappa, wheels[3].kappa)
		if ks > 0.14 and c_on > 0.0: thr *= clampf(1.0 - (ks - 0.14) * 5.0, 0.12, 1.0); tc_now = tc_now or (throttle > 0.2 and absf(speed) > 1.0)
		if rpm > 4300.0: thr *= clampf((4550.0 - rpm) / 250.0, 0.0, 1.0)
		var te := 0.0
		if engine_on: te = _torque(maxf(rpm, 700.0)) * thr + clampf((IDLE - rpm) * 0.5, 0.0, 130.0); load_out = thr
		else: load_out = 0.0
		te -= (18.0 + rpm * 0.012) * (1.0 if rpm > 20.0 else 0.0) * (1.0 - thr * 0.6)
		# clutch between engine and gearbox input (drives the rear differential)
		var tc := 0.0; var wg := wr * ratio
		if c_on > 0.0 and ratio != 0.0:
			var iref := (2.0 * iw + mass * R * R * 0.12) / (ratio * ratio); var cap := 520.0
			if rpm < 1500.0 and absf(wg) * 9.549 < 1250.0: cap = clampf((rpm - 700.0) / 600.0, 0.0, 1.0) * (480.0 * throttle + 45.0) if engine_on else 0.0
			var need := (we - wg) / (h2 * (1.0 / eng_i + 1.0 / iref)); tc = clampf(need * 0.55, -cap, cap); clutch = cap / 520.0
		if not engine_on and gear > 1 and absf(speed) < 0.4: tc = 0.0
		rpm = clampf((we + (te - tc) / eng_i * h2) * 9.549, 0.0, 5000.0)
		for w in wheels:
			var drive := 0.0 if w.front else tc * ratio * 0.5 - (w.omega - wr) * 14.0
			var bt := brake * (5000.0 if w.front else 3000.0); 
			if absf(speed) > 2.0 and w.contact and brake > 0.0:
				var kk := absf(w.kappa)
				if kk > 0.11 and w.omega * speed >= -0.1 and signf(w.kappa) != signf(speed): bt *= clampf(1.0 - (kk - 0.11) * 9.0, 0.05, 1.0); abs_now = true
			if not w.front: bt += handbrake * 5200.0
			var fx := 0.0
			if ground.has(w):
				var g: Array = ground[w]; var vx: float = g[4]; var vy: float = g[5]
				var mu: float = MU.get(w.surface, 0.8) * (1.0 - wet * (0.26 if w.surface == "road" else 0.18)); mu *= clampf(1.10 - w.load / 80000.0, 0.75, 1.1)
				var vs := w.omega * R - vx; var av := absf(vx)
				w.kappa += (vs - av * w.kappa) / 0.16 * h2 / (1.0 + av * h2 / 0.16); w.alpha += (-vy - av * w.alpha) / 0.24 * h2 / (1.0 + av * h2 / 0.24)
				w.kappa = clampf(w.kappa, -1.2, 1.2); w.alpha = clampf(w.alpha, -1.2, 1.2)
				var sx := w.kappa / 0.088; var sy := w.alpha / 0.125; var sm := sqrt(sx * sx + sy * sy)
				var cf := (1.5 * sm - 0.5 * sm * sm * sm) if sm < 1.0 else lerpf(1.0, 0.80 if w.surface == "road" else 0.90, clampf((sm - 1.0) / 3.5, 0, 1))
				if sm > 0.0001: fx = mu * w.load * cf * sx / sm; w.fy = mu * w.load * cf * sy / sm
				else: w.fy = 0.0
				var damp := clampf(1.0 - av / 3.0, 0.0, 1.0); fx += clampf(vs * 2000.0 * damp, -mu * w.load * 0.4, mu * w.load * 0.4) * (1.0 if sm < 1.0 else 0.0); w.fy += clampf(-vy * 2000.0 * damp, -mu * w.load * 0.4, mu * w.load * 0.4) * (1.0 if sm < 1.0 else 0.0)
				g[6] += fx / sub; g[7] += w.fy / sub; w.slip = maxf(w.slip, clampf((sm - 0.9) * 0.6, 0.0, 1.0) * clampf(maxf(absf(vs), absf(vy)) / 3.0, 0, 1))
				fx += signf(vx) * 0.0
			w.fx = fx
			var rr := w.load * (0.012 if w.surface == "road" else 0.045) * R
			w.omega += (drive - fx * R) / iw * h2
			var stop := (bt + rr) / iw * h2; w.omega = move_toward(w.omega, 0.0, stop)
	abs_active = abs_now; tc_active = tc_now
	for w in wheels:
		w.spin = fmod(w.spin + w.omega * dt, TAU)
		if not ground.has(w): continue
		var g: Array = ground[w]; var p: Vector3 = g[3]; var c := global_position
		apply_force(up * w.load * clampf(up.dot(g[2]) * 1.2, 0, 1), p - c); apply_force(g[0] * g[6], p + up * 0.16 - c); apply_force(g[1] * g[7], p + up * 0.26 - c)
	# --- air, stability assistance
	var v2 := linear_velocity.length(); apply_central_force(-linear_velocity * v2 * 0.5 * 1.2 * 1.65)
	if kmh() > 25.0 and wheels[0].contact and wheels[2].contact and handbrake < 0.1:
		var want := speed * tan(steer_angle) / (WB + 0.0030 * speed * speed); want = clampf(want, -6.0 / maxf(absf(speed), 4.0), 6.0 / maxf(absf(speed), 4.0)); var err := want - angular_velocity.dot(up)
		if absf(err) > 0.06: apply_torque(up * clampf(err * 16000.0, -9000.0, 9000.0))
	fuel = maxf(fuel - (0.0000012 * load_out * rpm / 3000.0 + 0.00000005) * dt, 0.05)
	impact = move_toward(impact, 0.0, dt * 30.0)
	for w in wheels: body.set_wheel(w.key, clampf(w.y, 0.26, 0.49), w.steer, w.spin)
	body.steer_wheel = steer_angle * 14.2
