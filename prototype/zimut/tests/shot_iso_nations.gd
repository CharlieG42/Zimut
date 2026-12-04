extends SceneTree
## Captures du décor des nations en mode « Iso (bêta) » : une zone par biome, vue de départ sans HUD.
##   xvfb-run -a -s "-screen 0 1920x1080x24" godot --rendering-method gl_compatibility --resolution 1280x720 --path . -s tests/shot_iso_nations.gd -- <dossier> [zone,zone…]
func _init() -> void:
	_boot.call_deferred()


func _boot() -> void:
	var args: PackedStringArray = OS.get_cmdline_user_args()
	var out: String = args[0] if args.size() > 0 else "/tmp"
	var pm: Node = root.get_node("ProgressionManager")
	var gm: Node = root.get_node("GameManager")
	var zones: Array = []
	if args.size() > 1:
		zones = Array(args[1].split(","))
	else:
		var seen: Dictionary = {}
		for z: String in (pm.ADVENTURE_ZONES as Dictionary).keys():
			var b: String = String(pm.ADVENTURE_ZONES[z].get("biome", ""))
			if not seen.has(b):
				seen[b] = true
				zones.append(z)
	for z2: String in zones:
		var data: Dictionary = pm.new_game(4, "CaptureNations")
		pm.rebuild_team(data, ["Sylvain", "Chasseur", "Tank"])
		data["campaign_mode"] = "adventure"
		var adv: Dictionary = pm.adventure_state(data)
		adv["zone"] = z2
		adv.erase("pos")
		gm.active_save = data
		gm.active_slot = 4
		var sc: Node = (load("res://scenes/AdventureIso.tscn") as PackedScene).instantiate()
		root.add_child(sc)
		await create_timer(2.0).timeout
		sc._close_modal()
		sc._hud.visible = false
		await create_timer(0.4).timeout
		var path: String = "%s/nation_%s.png" % [out, z2]
		root.get_texture().get_image().save_png(path)
		print("capture : ", path)
		sc.queue_free()
		await create_timer(0.3).timeout
	quit()
