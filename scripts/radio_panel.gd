class_name RadioPanel
extends Control
## radio display (460 x 150)
var car: Vehicle
var body: CarBody
var flags := {}
var F: Font = ThemeDB.fallback_font
func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO, size), Color(0.012, 0.016, 0.022)); if not flags.get("ign", true): return
	var c := Color(0.75, 0.90, 1.0); draw_string(F, Vector2(24, 44), "FM1", HORIZONTAL_ALIGNMENT_LEFT, -1, 30, Color(0.45, 0.60, 0.72)); draw_string(F, Vector2(320, 44), "RDS", HORIZONTAL_ALIGNMENT_LEFT, -1, 30, Color(0.45, 0.60, 0.72))
	draw_string(F, Vector2(0, 104), "112.0 MHz", HORIZONTAL_ALIGNMENT_CENTER, 460, 62, c); draw_string(F, Vector2(0, 138), "ACİL TELSİZ", HORIZONTAL_ALIGNMENT_CENTER, 460, 26, Color(0.45, 0.60, 0.72))
