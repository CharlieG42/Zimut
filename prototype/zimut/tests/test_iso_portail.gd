extends SceneTree
## Vue Iso : le « Sentier de la Sylve » de l'île peinte des Cendres fait voyager jusqu'à la Sylve, devant sa porte est.
##   godot --headless --path . -s tests/test_iso_portail.gd
var fails := 0


func ck(c: bool, m: String) -> void:
	print(("  ok  " if c else "  ÉCHEC  ") + m)
	if not c:
		fails += 1


func _init() -> void:
	_run.call_deferred()


func _run() -> void:
	create_timer(90.0).timeout.connect(func() -> void: print("délai dépassé"); quit(2))
	var pm: Node = root.get_node("ProgressionManager")
	var gm: Node = root.get_node("GameManager")
	var data: Dictionary = pm.new_game(4, "IsoPortail")
	pm.rebuild_team(data, ["Sylvain", "Chasseur", "Tank"])
	data["campaign_mode"] = "adventure"
	data["adventure_view"] = "iso"
	data["iso_peint"] = true
	var adv: Dictionary = pm.adventure_state(data)
	adv["zones_unlocked"] = ["foret_sylve", "brasier_cendres"]
	adv["zone"] = "brasier_cendres"
	adv["hero_pos"] = [7, 22]
	pm.write_save(4, data)
	gm.active_save = pm.load_save(4)
	gm.active_slot = 4
	var sc: Node = (load("res://scenes/AdventureIso.tscn") as PackedScene).instantiate()
	root.add_child(sc)
	current_scene = sc
	await create_timer(1.0).timeout
	sc._close_modal()
	ck(not sc._painted_exit("7,22").is_empty(), "sentier de la Sylve reconnu sur l'île peinte")
	sc._act_poi_key = "7,22"
	sc._update_action_button(Vector2(sc.explorer.position.x, sc.explorer.position.z))
	ck(not sc._act_btn.disabled and String(sc._act_btn.text).contains("Sylve"), "bouton « ➜ Vers … Sylve » actif (%s)" % sc._act_btn.text)
	ck(not sc._painted_exit("21,7").is_empty(), "portail vers les Brumes reconnu")
	ck(not sc.travel_exit("21,7"), "Brumes pas encore débloquées : pas de voyage")
	var went: bool = sc.travel_exit("7,22")
	ck(went, "voyage lancé")
	await create_timer(1.0).timeout
	var st: Dictionary = gm.active_save.get("adventure", {})
	ck(String(st.get("zone", "")) == "foret_sylve", "arrivée dans la Sylve (%s)" % String(st.get("zone", "")))
	var hp: Array = st.get("hero_pos", [0, 0])
	ck(int(hp[0]) >= 49, "arrivée côté est, devant la porte des Cendres (%s)" % str(hp))
	pm.delete_save(4)
	print("RÉSULTAT : %s (%d échec(s))" % ["OK" if fails == 0 else "ÉCHEC", fails])
	quit(1 if fails > 0 else 0)
