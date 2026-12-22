class_name Monitor
extends Control
## patient monitor: running ECG, pulse and breathing curves with their values
var flags := {}
var small := false
var F: Font = ThemeDB.fallback_font
var t := 0.0
func _process(d: float) -> void: t += d
static func _g(x: float, m: float, s: float) -> float: return exp(-((x - m) / s) ** 2)
static func ecg(p: float) -> float: return 0.13 * _g(p, 0.18, 0.035) - 0.12 * _g(p, 0.285, 0.010) + 1.0 * _g(p, 0.31, 0.012) - 0.24 * _g(p, 0.338, 0.012) + 0.26 * _g(p, 0.56, 0.055)
static func pleth(p: float) -> float: return _g(p, 0.35, 0.13) + 0.38 * _g(p, 0.62, 0.12)
func _curve(r: Rect2, c: Color, kind: int, f: float) -> void:
	var span := 5.0; var x0 := fmod(t, span) / span; var pts := PackedVector2Array(); var n := int(r.size.x / 2.5)
	for i in n + 1:
		var u := float(i) / n; var gap := fposmod(u - x0, 1.0)
		if gap < 0.035:
			if pts.size() > 1: draw_polyline(pts, c, 3.0, true)
			pts = PackedVector2Array(); continue
		var tt := t - fposmod(x0 - u, 1.0) * span; var p := fposmod(tt * f, 1.0); var y := ecg(p) if kind == 0 else pleth(p) if kind == 1 else 0.5 + 0.45 * sin(p * TAU)
		pts.append(r.position + Vector2(u * r.size.x, r.size.y * (0.88 - 0.80 * y)))
	if pts.size() > 1: draw_polyline(pts, c, 3.0, true)
func _val(p: Vector2, name_: String, v: String, c: Color, s: float, unit := "") -> void:
	draw_string(F, p, name_, HORIZONTAL_ALIGNMENT_LEFT, -1, int(26 * s), c); draw_string(F, p + Vector2(0, 92 * s), v, HORIZONTAL_ALIGNMENT_LEFT, -1, int(92 * s), c); draw_string(F, p + Vector2(170 * s, 0), unit, HORIZONTAL_ALIGNMENT_LEFT, -1, int(20 * s), Color(c, 0.6))
func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO, size), Color(0.004, 0.006, 0.010)); var g := Color(0.15, 1.0, 0.30); var cy := Color(0.10, 0.85, 1.0); var ye := Color(1.0, 0.88, 0.15); var hr := 72 + roundi(1.6 * sin(t * 0.35))
	if small:
		_curve(Rect2(14, 60, 380, 190), g, 0, hr / 60.0); _val(Vector2(410, 60), "NABIZ", str(hr), g, 0.95); _val(Vector2(410, 220), "SpO2", "98", cy, 0.95); draw_string(F, Vector2(16, 36), "DEFİBRİLATÖR   HAZIR", HORIZONTAL_ALIGNMENT_LEFT, -1, 28, Color.WHITE); draw_string(F, Vector2(16, 350), "150 J", HORIZONTAL_ALIGNMENT_LEFT, -1, 64, ye); return
	draw_rect(Rect2(0, 0, size.x, 46), Color(0.05, 0.08, 0.13)); draw_string(F, Vector2(18, 33), "112 ACİL   YETİŞKİN", HORIZONTAL_ALIGNMENT_LEFT, -1, 26, Color.WHITE); draw_string(F, Vector2(900, 33), Time.get_time_string_from_system(), HORIZONTAL_ALIGNMENT_LEFT, -1, 26, Color.WHITE)
	_curve(Rect2(18, 60, 780, 190), g, 0, hr / 60.0); _curve(Rect2(18, 262, 780, 150), cy, 1, hr / 60.0); _curve(Rect2(18, 430, 780, 120), ye, 2, 16.0 / 60.0)
	draw_string(F, Vector2(22, 84), "II", HORIZONTAL_ALIGNMENT_LEFT, -1, 24, g); draw_string(F, Vector2(22, 282), "PLETH", HORIZONTAL_ALIGNMENT_LEFT, -1, 24, cy); draw_string(F, Vector2(22, 446), "SOLUNUM", HORIZONTAL_ALIGNMENT_LEFT, -1, 24, ye)
	draw_line(Vector2(812, 56), Vector2(812, 560), Color(0.2, 0.25, 0.3), 2); draw_line(Vector2(12, 564), Vector2(1124, 564), Color(0.2, 0.25, 0.3), 2)
	_val(Vector2(834, 92), "KALP ATIMI", str(hr), g, 1.35, ""); _val(Vector2(834, 282), "SpO2 %", "98", cy, 1.35); _val(Vector2(834, 460), "SOL/dk", "16", ye, 0.95)
	_val(Vector2(24, 604), "NIBP mmHg", "120/80", Color(1, 1, 1), 1.05, ""); draw_string(F, Vector2(400, 690), "(93)", HORIZONTAL_ALIGNMENT_LEFT, -1, 40, Color.WHITE); _val(Vector2(560, 604), "ISI °C", "36.6", Color(1.0, 0.45, 0.85), 1.05); _val(Vector2(834, 604), "etCO2", "38", Color(1.0, 0.75, 0.3), 1.05)
