class_name Screens
extends Node
## every lit display of the vehicle, each drawn live into its own SubViewport
var draws := {}
var flags := {}
func attach(body: CarBody, car: Vehicle) -> void:
	var tex := {}
	for s in [["ScreenCluster", Cluster.new(), Vector2i(1280, 600)], ["ScreenRadio", RadioPanel.new(), Vector2i(460, 150)], ["ScreenMon", Monitor.new(), Vector2i(1136, 736)], ["ScreenMon2", Monitor.new(), Vector2i(580, 400)]]:
		var vp := SubViewport.new(); vp.size = s[2]; vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS; vp.disable_3d = true; vp.msaa_2d = Viewport.MSAA_4X; s[1].size = s[2]; vp.add_child(s[1]); add_child(vp); tex[s[0]] = vp.get_texture(); draws[s[0]] = s[1]
		if "car" in s[1]: s[1].car = car; s[1].body = body
	draws.ScreenMon2.small = true
	body.set_screens(tex)
func _process(_d: float) -> void: for k in draws: draws[k].flags = flags; draws[k].queue_redraw()
