extends SceneTree
## Captures des passages entre Nations en vue Iso : sortie « Sentier de la Sylve » des Cendres (île peinte),
## porte est de la Sylve, et carte plein écran des Cendres.
##   xvfb-run -a -s "-screen 0 1920x1080x24" godot --rendering-method gl_compatibility --resolution 1280x720 --path . -s tests/shot_iso_passages.gd -- <dossier>
func _init() -> void:
	_boot.call_deferred()


func _shot(zone: String, cell: Vector2i, out: String, name: String, with_map: bool) -> void:
	var pm: Node = root.get_node("ProgressionManager")
	var gm: Node = root.get_node("GameManager")
	var data: Dictionary = pm.new_game(4, "CapturePassages")
	pm.rebuild_team(data, ["Sylvain", "Chasseur", "Tank"])
	data["campaign_mode"] = "adventure"
	data["adventure_view"] = "iso"
	data["iso_peint"] = true
	var adv: Dictionary = pm.adventure_state(data)
	adv["zone"] = zone
	adv["hero_pos"] = [cell.x, cell.y]
	var zl: Array = adv.get("zones_unlocked", [])
	for z: String in ["foret_sylve", "brasier_cendres"]:
		if not zl.has(z):
			zl.append(z)
	adv["zones_unlocked"] = zl
	gm.active_save = data
	gm.active_slot = 4
	var sc: Node = (load("res://scenes/AdventureIso.tscn") as PackedScene).instantiate()
	root.add_child(sc)
	await create_timer(2.0).timeout
	sc._close_modal()
	await create_timer(0.4).timeout
	root.get_texture().get_image().save_png("%s/%s.png" % [out, name])
	print("capture : ", name)
	if with_map:
		sc._open_full_map()
		await create_timer(0.8).timeout
		root.get_texture().get_image().save_png("%s/%s_carte.png" % [out, name])
		print("capture : ", name, "_carte")
	sc.queue_free()
	await create_timer(0.3).timeout


func _boot() -> void:
	var args: PackedStringArray = OS.get_cmdline_user_args()
	var out: String = args[0] if args.size() > 0 else "/tmp"
	await _shot("brasier_cendres", Vector2i(9, 21), out, "cendres_sortie_sylve", true)
	await _shot("foret_sylve", Vector2i(50, 18), out, "sylve_porte_est", true)
	quit()
