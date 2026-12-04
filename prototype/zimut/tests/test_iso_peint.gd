extends SceneTree
## Île peinte des Cendres (mode Iso) : planche active seulement en vue iso, terrain et masque de marche fin,
## sol reprojeté et calques debout, lieux de la planche, combat sur la peinture avec un plateau jouable.
##   godot --headless --path . -s tests/test_iso_peint.gd
var fails := 0


func ck(c: bool, m: String) -> void:
	print(("  ok  " if c else "  ÉCHEC  ") + m)
	if not c:
		fails += 1


func _init() -> void:
	_run.call_deferred()


func _run() -> void:
	create_timer(120.0).timeout.connect(func() -> void:
		print("délai dépassé")
		quit(2))
	var BA: GDScript = load("res://scripts/BoardArt.gd")
	var AT: GDScript = load("res://scripts/AdventureTerrain.gd")
	var AW: GDScript = load("res://scripts/adventure3d/Adv3DWorld.gd")
	var IW: GDScript = load("res://scripts/adventure_iso/AdvIsoWorld.gd")
	var IC: GDScript = load("res://scripts/adventure_iso/IsoCombat.gd")
	var gm: Node = root.get_node("GameManager")
	var pm: Node = root.get_node("ProgressionManager")
	var Z := "brasier_cendres"

	ck(FileAccess.file_exists("res://data/boards/brasier_cendres_peint.json"), "planche peinte présente")
	gm.active_save = {"adventure_view": "open3d"}
	ck(not BA.is_painted(Z), "vue 3D : pas d'île peinte (zone générée)")
	gm.active_save = {"adventure_view": "iso"}
	ck(BA.is_painted(Z), "vue iso : île peinte active")
	ck(not BA.is_painted("foret_sylve"), "la Sylve garde sa carte générée")
	var t: Dictionary = AT.zone_terrain(Z)
	var sz: Vector2i = t["size"]
	var walk: int = 0
	for y: int in range(sz.y):
		for x: int in range(sz.x):
			if AT.walkable(Z, Vector2i(x, y)):
				walk += 1
	ck(walk > 200, "cases jouables : %d" % walk)
	ck(t.get("fine_walk") is Callable and (t["fine_walk"] as Callable).is_valid(), "masque de marche fin branché")
	var d: Dictionary = BA.raw(Z)
	var blocked_ok: bool = true
	for o: Dictionary in d.get("occluders", []):
		var b: Array = o["base"]
		if AW.point_walkable(t, Vector3(float(b[0]), 0.0, float(b[1]))):
			blocked_ok = false
	ck(blocked_ok, "pied de chaque élément infranchissable")
	ck(AW.point_walkable(t, AW.cell_center(t["start"])), "départ praticable")
	ck((pm.pois_of(Z) as Dictionary).size() == 17, "lieux de la planche (%d)" % (pm.pois_of(Z) as Dictionary).size())
	var w: Node3D = IW.build(Z)
	root.add_child(w)
	ck(w.find_child("Ground", true, false) is MeshInstance3D, "sol : l'illustration reprojetée")
	var occ: int = 0
	for n: Node in w.find_children("Occ_*", "MeshInstance3D", true, false):
		occ += 1
	ck(occ == (d.get("occluders", []) as Array).size() and occ >= 15, "calques debout chargés (%d)" % occ)
	ck(absf(rad_to_deg(IW.pitch_for(Z)) + 36.87) < 0.1, "caméra à l'inclinaison de l'illustration")
	w.queue_free()

	# Plateau de combat sur la peinture : assez de cases libres près de chaque groupe possible.
	var worst: int = 999
	for y2: int in range(1, sz.y - 1, 3):
		for x2: int in range(1, sz.x - 1, 3):
			if not AT.walkable(Z, Vector2i(x2, y2)):
				continue
			var c: Vector3 = IC.best_center(t, AW.cell_center(Vector2i(x2, y2)))
			var c0 := Vector2i(roundi(c.x / 1.5), roundi(c.z / 1.5))
			var free: int = 0
			for gz: int in range(10):
				for gx: int in range(10):
					if AW.point_walkable(t, Vector3((float(c0.x - 5 + gx) + 0.5) * 1.5, 0.0, (float(c0.y - 5 + gz) + 0.5) * 1.5)):
						free += 1
			worst = mini(worst, free)
	ck(worst >= 30, "plateau de combat jouable partout sur l'île (au pire %d cases libres)" % worst)
	gm.active_save = {}
	print("RÉSULTAT : %s (%d échec(s))" % ["OK" if fails == 0 else "ÉCHEC", fails])
	quit(1 if fails > 0 else 0)
