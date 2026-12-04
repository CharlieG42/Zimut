extends SceneTree
## Captures du mode « Iso (bêta) » (écran virtuel) :
##   xvfb-run -a -s "-screen 0 1920x1080x24" godot --rendering-method gl_compatibility --resolution 1920x864 --path . -s tests/shot_adventure_iso.gd -- <dossier> [classe]
## Produit : départ (PNJ), marche au toucher, groupe de monstres, grille d'entrée en combat, zoom arrière.
func _init() -> void:
	_boot.call_deferred()


func _shot(path: String) -> void:
	var img: Image = root.get_texture().get_image()
	img.save_png(path)
	print("capture : ", path)


func _boot() -> void:
	# Classes résolues à l'exécution : les autoloads n'existent pas encore quand ce script est compilé.
	var AT: GDScript = load("res://scripts/AdventureTerrain.gd")
	var AW: GDScript = load("res://scripts/adventure3d/Adv3DWorld.gd")
	var AM: GDScript = load("res://scripts/AdventureMobs.gd")
	var AE: GDScript = load("res://scripts/adventure_iso/AdvIsoExplorer.gd")
	var args: PackedStringArray = OS.get_cmdline_user_args()
	var out: String = args[0] if args.size() > 0 else "/tmp"
	var lead: String = args[1] if args.size() > 1 else "Sylvain"
	var pm: Node = root.get_node("ProgressionManager")
	var gm: Node = root.get_node("GameManager")
	var data: Dictionary = pm.new_game(4, "CaptureIso")
	pm.rebuild_team(data, [lead, "Chasseur", "Tank"])
	data["campaign_mode"] = "adventure"
	pm.adventure_state(data)
	gm.active_save = data
	gm.active_slot = 4
	var sc: Node = (load("res://scenes/AdventureIso.tscn") as PackedScene).instantiate()
	root.add_child(sc)
	await create_timer(2.0).timeout
	_shot(out + "/iso_depart.png")
	sc._close_modal()
	# Marche au toucher vers un point à quelques cases.
	var t: Dictionary = AT.zone_terrain(sc.zone_id)
	var st: Vector2i = t["start"]
	for d: Vector2i in [Vector2i(5, 3), Vector2i(4, 4), Vector2i(6, 1), Vector2i(3, 5)]:
		if AT.walkable(sc.zone_id, st + d):
			print("go_to : ", sc.go_to_world(AW.cell_center(st + d)))
			break
	await create_timer(0.9).timeout
	_shot(out + "/iso_marche.png")
	await create_timer(2.5).timeout
	sc._close_modal()
	# Marche vers le haut de l'écran (dos du héros).
	var here: Vector2i = AW.world_to_cell(sc.explorer.position)
	for d3: Vector2i in [Vector2i(-4, -4), Vector2i(-3, -5), Vector2i(-5, -2), Vector2i(-2, -4)]:
		if AT.walkable(sc.zone_id, here + d3):
			sc.go_to_world(AW.cell_center(here + d3))
			break
	await create_timer(0.8).timeout
	_shot(out + "/iso_dos.png")
	await create_timer(2.0).timeout
	sc._close_modal()
	# Vignette du menu des modes : sans HUD.
	sc._hud.visible = false
	await create_timer(0.3).timeout
	_shot(out + "/iso_vignette.png")
	sc._hud.visible = true
	# Près d'un groupe de monstres éloigné des lieux (pas caché par un bâtiment).
	var mobs: Array = sc.manager.mobs()
	var pois: Array = AT.zone_terrain(sc.zone_id)["pois"]
	var best: Dictionary = {}
	var best_d: float = -1.0
	for gg: Dictionary in mobs:
		var dmin: float = 999.0
		for pp: Vector2i in pois:
			dmin = minf(dmin, Vector2(pp).distance_to(Vector2(AM.pos_of(gg))))
		if dmin > best_d:
			best_d = dmin
			best = gg
	if not best.is_empty():
		var g: Dictionary = best
		var n: Node3D = sc._mob_nodes[int(g["id"])]
		var c: Vector2i = AM.pos_of(g)
		for d2: Vector2i in [Vector2i(-2, 0), Vector2i(0, -2), Vector2i(2, 0), Vector2i(0, 2), Vector2i(-2, -1)]:
			if AT.walkable(sc.zone_id, c + d2):
				sc.explorer.place_at(AW.cell_center(c + d2))
				break
		sc._declined_mobs[int(g["id"])] = true
		await create_timer(1.2).timeout
		_shot(out + "/iso_groupe.png")
		sc._light_arena((sc.explorer.position + n.position) * 0.5)
		await create_timer(0.9).timeout
		_shot(out + "/iso_arene.png")
	sc.explorer.zoom = AE.ZOOM_MAX
	await create_timer(1.2).timeout
	_shot(out + "/iso_zoom.png")
	pm.delete_save(4)
	quit(0)
