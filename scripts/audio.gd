class_name CarAudio
extends Node3D
var car: Vehicle
var p := {}
const LOOPS := ["engine_900", "engine_1800", "engine_3000", "engine_4600", "road", "gravel", "wind", "skid", "rain", "horn", "window", "siren_wail", "siren_yelp", "siren_hilo"]
const SHOTS := ["tick", "tock", "door_open", "door_close", "hood_close", "starter", "wiper", "slide", "slide_close"]
var inside := 0.0
var raining := false
var horn := false
const TONES := ["uzun (wail)", "hızlı (yelp)", "iki tonlu"]
var tone := 0
var _wip := 0.0

func _ready() -> void:
	for n in LOOPS + SHOTS:
		var s: AudioStreamWAV = (load("res://sounds/%s.wav" % n) as AudioStreamWAV).duplicate()
		if n in LOOPS: s.loop_mode = AudioStreamWAV.LOOP_FORWARD; s.loop_begin = 0; s.loop_end = int(s.get_length() * s.mix_rate) - 1
		var a := AudioStreamPlayer.new(); a.stream = s; a.volume_db = -80 if n in LOOPS else -6; add_child(a); p[n] = a
		if n in LOOPS: a.play()

func shot(n: String, db := -6.0, pitch := 1.0) -> void: p[n].volume_db = db; p[n].pitch_scale = pitch; p[n].play()
func _vol(n: String, v: float, pitch := 1.0) -> void: p[n].volume_db = linear_to_db(maxf(v, 0.0001)); p[n].pitch_scale = clampf(pitch, 0.05, 4.0)

func _process(dt: float) -> void:
	if car == null: return
	var r := car.rpm; var on := clampf(r / 500.0, 0.0, 1.0); var ld := 0.35 + 0.65 * car.load_out; var cab := lerpf(1.0, 0.42, inside); var c := [900.0, 1800.0, 3000.0, 4600.0]
	for i in 4:
		var w := 0.0
		if i == 0 and r <= c[0]: w = 1.0
		elif i == 3 and r >= c[3]: w = 1.0
		elif i < 3 and r >= c[i] and r < c[i + 1]: w = cos((r - c[i]) / (c[i + 1] - c[i]) * PI * 0.5)
		elif i > 0 and r >= c[i - 1] and r < c[i]: w = sin((r - c[i - 1]) / (c[i] - c[i - 1]) * PI * 0.5)
		_vol("engine_%d" % c[i], w * on * ld * 0.42 * cab, r / c[i])
	var k := car.kmh(); var road := 0.0; var soft := 0.0; var slip := 0.0
	for w in car.wheels:
		if not w.contact: continue
		if w.surface == "road": road += 0.25; slip += w.slip * 0.25
		else: soft += 0.25
	_vol("road", road * clampf(k / 110.0, 0, 1) * 0.30 * lerpf(1, 0.7, inside), 0.6 + k / 130.0); _vol("gravel", soft * clampf(k / 45.0, 0, 1) * 0.38, 0.7 + k / 140.0)
	_vol("wind", pow(clampf(k / 150.0, 0, 1), 2.0) * 0.40 * lerpf(1, 0.6, inside), 0.7 + k / 200.0); _vol("skid", slip * 0.34 * (1.0 - car.wet * 0.7), 0.85 + slip * 0.2)
	_vol("rain", (0.16 if raining else 0.0) * lerpf(1.0, 0.9, inside)); _vol("horn", 0.32 if horn else 0.0)
	for i in 3: _vol(["siren_wail", "siren_yelp", "siren_hilo"][i], (0.30 if car.body.siren and tone == i else 0.0) * lerpf(1.0, 0.45, inside))
	var win := false
	for q in car.body.window: win = win or (car.body.window[q] != car.body.window_target[q])
	_vol("window", 0.10 if win else 0.0)
	var ph: float = car.body._wp
	if (_wip < 0.02 and ph >= 0.02) or (_wip < 0.5 and ph >= 0.5): shot("wiper", linear_to_db(0.12 if raining else 0.2))
	_wip = ph
