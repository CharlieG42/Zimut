extends SceneTree
## Captures « exploration » puis « début de combat » (contraste plateau / décor) pour des zones de la vue Iso.
##   xvfb-run -a -s "-screen 0 1920x1080x24" godot --rendering-method gl_compatibility --resolution 1280x720 --path . -s tests/shot_iso_contraste.gd -- <dossier> [zone,zone…]
func _init() -> void:
	_boot.call_deferred()


func _boot() -> void:
	create_timer(300.0).timeout.connect(func() -> void: print("délai dépassé"); quit(2))
	var args: PackedStringArray = OS.get_cmdline_user_args()
	var out: String = args[0] if args.size() > 0 else "/tmp"
	var zones: PackedStringArray = args[1].split(",") if args.size() > 1 else PackedStringArray(["foret_sylve", "brasier_cendres"])
	var pm: Node = root.get_node("ProgressionManager")
	var gm: Node = root.get_node("GameManager")
	for z: String in zones:
		var data: Dictionary = pm.new_game(4, "CaptureContraste")
		pm.rebuild_team(data, ["Sylvain", "Chasseur", "Tank"])
		data["campaign_mode"] = "adventure"
		data["adventure_view"] = "iso"
		var adv: Dictionary = pm.adventure_state(data)
		adv["zone"] = z
		adv["hero_pos"] = (pm.ADVENTURE_ZONES[z]["start"] as Array).duplicate()
		if z == "brasier_cendres":
			adv["hero_pos"] = [12, 21]
		pm.write_save(4, data)
		gm.active_save = pm.load_save(4)
		gm.active_slot = 4
		var sc: Node = (load("res://scenes/AdventureIso.tscn") as PackedScene).instantiate()
		root.add_child(sc)
		current_scene = sc
		await create_timer(2.0).timeout
		sc._close_modal()
		await create_timer(0.4).timeout
		root.get_texture().get_image().save_png("%s/%s_explo.png" % [out, z])
		var best: Dictionary = {}
		var bd: float = 1e9
		for g: Dictionary in sc.manager.mobs():
			var d: float = (sc._mob_nodes[int(g["id"])] as Node3D).position.distance_to(sc.explorer.position)
			if d < bd:
				bd = d
				best = g
		sc._start_mob_combat(best)
		await create_timer(4.0).timeout
		root.get_texture().get_image().save_png("%s/%s_combat.png" % [out, z])
		print("capture : ", z)
		var cs: Node = current_scene
		gm.set_auto(true)
		cs.queue_free()
		current_scene = null
		await create_timer(0.5).timeout
	pm.delete_save(4)
	quit(0)
