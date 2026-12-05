extends SceneTree
## Captures de l'île peinte des Cendres (mode Iso) et d'un combat sur la peinture :
##   xvfb-run -a -s "-screen 0 1920x1080x24" godot --rendering-method gl_compatibility --resolution 1920x864 --path . -s tests/shot_iso_peint.gd -- <dossier>
func _init() -> void:
	_boot.call_deferred()


func _shot(path: String) -> void:
	root.get_texture().get_image().save_png(path)
	print("capture : ", path)


func _boot() -> void:
	create_timer(420.0).timeout.connect(func() -> void: print("délai dépassé"); quit(2))
	var out: String = OS.get_cmdline_user_args()[0] if OS.get_cmdline_user_args().size() > 0 else "/tmp"
	var with_combat: bool = OS.get_cmdline_user_args().size() > 1 and OS.get_cmdline_user_args()[1] == "combat"
	var AT: GDScript = load("res://scripts/AdventureTerrain.gd")
	var AW: GDScript = load("res://scripts/adventure3d/Adv3DWorld.gd")
	var BA: GDScript = load("res://scripts/BoardArt.gd")
	var IW: GDScript = load("res://scripts/adventure_iso/AdvIsoWorld.gd")
	var AM: GDScript = load("res://scripts/AdventureMobs.gd")
	var pm: Node = root.get_node("ProgressionManager")
	var gm: Node = root.get_node("GameManager")
	var data: Dictionary = pm.new_game(4, "CaptureIsoPeint")
	pm.rebuild_team(data, ["Sylvain", "Chasseur", "Tank"])
	data["campaign_mode"] = "adventure"
	data["adventure_view"] = "iso"
	data["iso_peint"] = true
	var adv: Dictionary = pm.adventure_state(data)
	gm.active_save = data
	pm.adventure_unlock_zone(adv, "brasier_cendres")
	pm.adventure_enter_zone(adv, "brasier_cendres")
	pm.write_save(4, data)
	gm.active_save = pm.load_save(4)
	gm.active_slot = 4
	var sc: Node = (load("res://scenes/AdventureIso.tscn") as PackedScene).instantiate()
	root.add_child(sc)
	current_scene = sc
	await create_timer(2.5).timeout
	sc._close_modal()
	print("zone : ", sc.zone_id, " peinte=", BA.is_painted(sc.zone_id))
	await create_timer(0.5).timeout
	_shot(out + "/peint_depart.png")
	sc._hud.visible = false
	sc.explorer.zoom = 34.0
	await create_timer(1.5).timeout
	_shot(out + "/peint_vue.png")
	sc._hud.visible = true
	sc.explorer.zoom = IW.zoom_for(sc.zone_id, 15.0)
	# Passer derrière un bâtiment : aller vers une case jouable juste derrière la forge / le dôme.
	var targets: Array = []
	for o: Dictionary in BA.raw(sc.zone_id).get("occluders", []):
		var b: Array = o["base"]
		var behind := Vector3(float(b[0]) - 1.6, 0.0, float(b[1]) - 1.6)
		if AW.point_walkable(sc.terrain, behind):
			targets.append([String(o["name"]), behind])
	print("cases derrière un élément : ", targets.size())
	for i: int in range(mini(3, targets.size())):
		var t: Array = targets[[0, targets.size() / 2, targets.size() - 1][i]]
		sc.explorer.place_at(t[1])
		await create_timer(1.0).timeout
		_shot(out + "/peint_derriere_%d.png" % i)
		print("derrière : ", t[0])
	if with_combat:
		var mobs: Array = sc.manager.mobs()
		var g: Dictionary = mobs[0]
		var c: Vector2i = AM.pos_of(g)
		for d2: Vector2i in [Vector2i(-1, 0), Vector2i(0, -1), Vector2i(1, 0), Vector2i(0, 1)]:
			if AT.walkable(sc.zone_id, c + d2):
				sc.explorer.place_at(AW.cell_center(c + d2))
				break
		sc._go_combat(g)
		await create_timer(4.0).timeout
		_shot(out + "/peint_combat.png")
		var t0: int = Time.get_ticks_msec()
		while not gm.can_player_act() and Time.get_ticks_msec() - t0 < 20000:
			await process_frame
		gm.set_auto(true)
		await create_timer(20.0).timeout
		_shot(out + "/peint_combat_2.png")
	pm.delete_save(4)
	quit(0)
