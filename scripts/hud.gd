class_name Hud
extends CanvasLayer
const KEYS := [["W / S", "Gaz  /  Fren - Geri"], ["A / D", "Direksiyon"], ["Boşluk", "El freni"], ["1 2 3 4", "Kapılar: sol ön, sağ ön, sol sürgü, sağ sürgü"], ["5 / 6", "Arka kapılar  /  Motor kaputu"], ["0", "Tüm kapıları aç / kapat"], ["7", "Ön camlar"], ["F / B / J", "Tepe lambası  /  Siren  /  Siren sesi"], ["U / O", "Çalışma lambaları  /  Hasta bölmesi ışıkları"], ["L", "Farlar (kapalı, park, kısa)"], ["K", "Uzun far"], ["Q / E", "Sol sinyal  /  Sağ sinyal"], ["H", "Dörtlü flaşör"], ["V", "Silecekler (aralıklı, yavaş, hızlı)"], ["I / N", "Kabin lambası  /  Korna"], ["C", "Kamera değiştir"], ["T / Y", "Gündüz, gün batımı, gece  /  Yağmur"], ["F2", "Beyaz stüdyo"], ["G, Z / X", "Manuel vites, küçült / büyüt"], ["P / R", "Motoru çalıştır - durdur  /  Aracı düzelt"], ["M", "Fare ile sürüş"], ["F1", "Bu yardımı gizle / göster"]]
const MOUSE := "Fare: sürükle = etrafında dön · tekerlek = yakınlaş · kapıya, kaputa, fara, tepe lambasına, siren düğmesine tıkla = aç / kapat"
var help: PanelContainer
var speed: Label
var gear: Label
var info: Label
var toast: Label
var hover: Label
var _tt := 0.0
var hover_t := 0.0
func _lab(size: int, c := Color.WHITE) -> Label:
	var l := Label.new(); l.add_theme_font_size_override("font_size", size); l.add_theme_color_override("font_color", c); l.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.55)); l.add_theme_constant_override("shadow_offset_x", 1); l.add_theme_constant_override("shadow_offset_y", 1); l.mouse_filter = Control.MOUSE_FILTER_IGNORE; return l
func _place(c: Control, p: int, r: Rect2) -> void:
	c.set_anchors_preset(p); c.offset_left = r.position.x; c.offset_top = r.position.y; c.offset_right = r.end.x; c.offset_bottom = r.end.y
func _ready() -> void:
	var root := Control.new(); root.set_anchors_preset(Control.PRESET_FULL_RECT); root.mouse_filter = Control.MOUSE_FILTER_IGNORE; add_child(root)
	speed = _lab(64); root.add_child(speed); _place(speed, Control.PRESET_BOTTOM_RIGHT, Rect2(-270, -118, 150, 80)); speed.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	gear = _lab(22, Color(0.85, 0.87, 0.84)); root.add_child(gear); _place(gear, Control.PRESET_BOTTOM_RIGHT, Rect2(-106, -96, 90, 60))
	info = _lab(16, Color(0.88, 0.89, 0.87)); root.add_child(info); _place(info, Control.PRESET_BOTTOM_LEFT, Rect2(28, -46, 500, 24))
	toast = _lab(26); root.add_child(toast); _place(toast, Control.PRESET_CENTER_TOP, Rect2(-350, 40, 700, 40)); toast.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	hover = _lab(18); root.add_child(hover)
	help = PanelContainer.new(); var sb := StyleBoxFlat.new(); sb.bg_color = Color(0.05, 0.057, 0.06, 0.80); sb.set_corner_radius_all(6); sb.set_content_margin_all(20); help.add_theme_stylebox_override("panel", sb); help.mouse_filter = Control.MOUSE_FILTER_IGNORE; root.add_child(help); help.position = Vector2(28, 28)
	var v := VBoxContainer.new(); v.add_theme_constant_override("separation", 10); help.add_child(v); v.add_child(_lab(22)); (v.get_child(0) as Label).text = "112 Acil Ambulans · Mercedes-Benz Sprinter"
	var g := GridContainer.new(); g.columns = 2; g.add_theme_constant_override("h_separation", 18); g.add_theme_constant_override("v_separation", 2); v.add_child(g)
	for k in KEYS: var a := _lab(15, Color(1.0, 0.52, 0.48)); a.text = k[0]; g.add_child(a); var b := _lab(15, Color(0.92, 0.93, 0.91)); b.text = k[1]; g.add_child(b)
	var m := _lab(14, Color(0.80, 0.82, 0.80)); m.text = MOUSE; m.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART; m.custom_minimum_size.x = 400; v.add_child(m)
func set_dark(on: bool) -> void:       # dark text on the white studio
	for l in [speed, gear, info, toast, hover]: l.add_theme_color_override("font_color", Color(0.13, 0.14, 0.14) if on else Color(0.95, 0.96, 0.94)); l.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.0 if on else 0.55))
func say(s: String) -> void: toast.text = s; _tt = 1.8
func _process(dt: float) -> void: _tt -= dt; hover_t -= dt; hover.modulate.a = clampf(hover_t * 3.0, 0, 1); toast.modulate.a = clampf(_tt * 2.0, 0, 1)
