class_name Cluster
extends Control
## instrument cluster after the reference: two dials with red needles, clock / outside temperature / odometer between them (1280 x 600)
var car: Vehicle
var body: CarBody
var flags := {}
var F: Font = ThemeDB.fallback_font
const WH := Color(0.92, 0.94, 0.95)
const GREY := Color(0.50, 0.53, 0.56)
const RED := Color(1.0, 0.14, 0.05)
func txt(p: Vector2, s: String, sz: int, c := WH, al := HORIZONTAL_ALIGNMENT_CENTER, w := 200.0) -> void: draw_string(F, p - Vector2(w * 0.5 if al == HORIZONTAL_ALIGNMENT_CENTER else 0.0, 0), s, al, w, sz, c)
func _dial(c: Vector2, r: float, mx: float, step: float, sub: int, v: float, unit: String, k := 1.0, warn := 1e9) -> void:
	draw_circle(c, r, Color(0.016, 0.018, 0.021)); draw_arc(c, r - 5, 0, TAU, 96, Color(0.16, 0.18, 0.20), 3)
	var a0 := deg_to_rad(140.0); var sw := deg_to_rad(260.0); var n := int(mx / step) * sub
	for i in n + 1:
		var a := a0 + sw * i / n; var d := Vector2(cos(a), sin(a)); var major := i % sub == 0; var red := mx * i / n >= warn
		draw_line(c + d * (r - 12), c + d * (r - (40 if major else 25)), RED if red else WH, 6.0 if major else 2.5)
		if major: txt(c + d * (r - 76) + Vector2(0, 14), "%d" % roundi(mx * i / n * k), 38 if mx * k > 10 else 46, RED if red else WH, HORIZONTAL_ALIGNMENT_CENTER, 110)
	txt(c + Vector2(0, r * 0.52), unit, 26, GREY); var an := a0 + sw * clampf(v / mx, 0.0, 1.02); var dn := Vector2(cos(an), sin(an)); var s := dn.orthogonal()
	draw_colored_polygon(PackedVector2Array([c - dn * 34 + s * 7, c + dn * (r - 34) + s * 2.5, c + dn * (r - 34) - s * 2.5, c - dn * 34 - s * 7]), RED); draw_circle(c, 32, Color(0.05, 0.055, 0.06)); draw_arc(c, 32, 0, TAU, 40, Color(0.2, 0.22, 0.24), 2)
func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO, size), Color(0.006, 0.007, 0.009)); if not flags.get("ign", true): return
	var kmh := car.kmh() if car else 0.0; var rpm := car.rpm if car else 0.0
	_dial(Vector2(241, 308), 246, 6000, 1000, 5, rpm, "x100 dev/dk", 0.01, 4600); _dial(Vector2(1039, 308), 246, 180, 20, 4, kmh, "km/s")
	# centre display
	draw_rect(Rect2(500, 138, 280, 324), Color(0.012, 0.015, 0.019)); draw_rect(Rect2(500, 138, 280, 324), Color(0.13, 0.15, 0.17), false, 2); var am0 := Color(1.0, 0.62, 0.12)
	var tm := Time.get_time_string_from_system().substr(0, 5) if car else "10:24"; txt(Vector2(566, 184), tm, 34, am0); txt(Vector2(720, 184), "18°C", 34, am0); draw_line(Vector2(512, 204), Vector2(768, 204), Color(0.2, 0.23, 0.26), 2)
	txt(Vector2(618, 300), "%d" % roundi(kmh), 84); txt(Vector2(722, 298), "km/s", 26, GREY); var g := car.gear_name() if car else "N"; txt(Vector2(640, 372), "Vites  " + (g if car == null or car.manual or car.gear < 2 else "D" + g), 36, GREY)
	draw_line(Vector2(512, 398), Vector2(768, 398), Color(0.2, 0.23, 0.26), 2); txt(Vector2(640, 444), "%06d km" % (112 + int((car.odo if car else 0.0) / 1000.0)), 36)
	# fuel and coolant
	txt(Vector2(520, 520), "E", 24, GREY, HORIZONTAL_ALIGNMENT_LEFT); txt(Vector2(742, 520), "F", 24, GREY, HORIZONTAL_ALIGNMENT_LEFT); var fu := car.fuel if car else 0.78
	for i in 12: draw_rect(Rect2(548 + i * 15.5, 500, 11, 22), (RED if i < 2 else WH) if float(i) / 12.0 < fu else Color(0.10, 0.11, 0.12))
	# tell-tales
	var gr := Color(0.20, 0.95, 0.35); var bl := Color(0.25, 0.50, 1.0); var am := Color(1.0, 0.62, 0.08); var dim := Color(0.07, 0.078, 0.085)
	_arrow(Vector2(535, 40), -1, gr if flags.get("left", false) else dim); _arrow(Vector2(745, 40), 1, gr if flags.get("right", false) else dim)
	_lamp(Vector2(598, 40), gr if flags.get("low", false) else dim, 0.35); _lamp(Vector2(684, 40), bl if flags.get("high", false) else dim, 0.0)
	var hb: bool = flags.get("hand", false); draw_arc(Vector2(545, 100), 17, 0, TAU, 28, RED if hb else dim, 3); txt(Vector2(545, 110), "P", 27, RED if hb else dim)
	txt(Vector2(610, 110), "ABS", 25, am if car and car.abs_active else dim); txt(Vector2(674, 110), "ESP", 25, am if car and car.tc_active else dim)
	var op := body != null and not body.any_open().is_empty(); draw_rect(Rect2(722, 88, 26, 24), RED if op else dim, false, 4); draw_line(Vector2(722, 92), Vector2(708, 108), RED if op else dim, 4)
	if flags.get("beacon", false): draw_circle(Vector2(640, 566), 13, bl); txt(Vector2(640, 512 + 80), "", 10)
	if flags.get("siren", false): txt(Vector2(720, 576), "SİREN", 26, RED)
	if car and not car.engine_on: txt(Vector2(560, 576), "MOTOR", 26, am)
func _arrow(p: Vector2, s: float, c: Color) -> void: draw_colored_polygon(PackedVector2Array([p + Vector2(22 * s, 0), p + Vector2(-2 * s, -20), p + Vector2(-2 * s, -9), p + Vector2(-22 * s, -9), p + Vector2(-22 * s, 9), p + Vector2(-2 * s, 9), p + Vector2(-2 * s, 20)]), c)
func _lamp(p: Vector2, c: Color, sl: float) -> void:
	draw_arc(p + Vector2(2, 0), 14, -PI / 2, PI / 2, 14, c, 3.5); draw_line(p + Vector2(2, -14), p + Vector2(2, 14), c, 3.5)
	for i in 4: draw_line(p + Vector2(-4, -10 + i * 7), p + Vector2(-21, -10 + i * 7 + 16 * sl), c, 3)
