class_name IsoCombat
extends Node3D
## IsoCombat.gd — Combat « façon Wakfu » : le combat se joue SUR la carte isométrique, à l'endroit de la rencontre.
##
## Mêmes règles, même IA, même HUD et mêmes récompenses que le combat Tactique : GameManager (règles),
## TurnManager (IA) et UIManager (HUD, sorts, timeline, fenêtre de résultat) sont repris tels quels ; seule la
## vue change (IsoGridView à la place de GridManager). La scène s'appelle « Main » à l'exécution, comme la
## scène de combat Tactique : GameManager, UIManager et TurnManager y retrouvent /root/Main/GridManager.
##
## Le plateau 10 × 10 est découpé dans la carte autour du point de rencontre (une case = une tuile de sol) :
## arbres et rochers de la carte deviennent des obstacles, les vides et le hors-zone des cases « void ».
## Les héros se placent du côté du joueur, les monstres du côté du groupe rencontré.
## En fin de combat, la fenêtre de résultat ramène à la carte (GameSettings.adventure_scene() → vue iso).

## Rencontre à jouer, posée par AdventureIso avant le changement de scène :
## {zone_id, center: Vector3, player: Vector3, mob: Vector3}
static var pending: Dictionary = {}

const MIN_FREE := 40                 # cases libres minimales, sinon plateau dégagé

var gm: Node = null
var grid_view: IsoGridView = null
var ui: CanvasLayer = null
var turns: Node = null
var camera: Camera3D = null
var zone_id: String = ""
var terrain: Dictionary = {}
var world_root: Node3D = null
var _info: Dictionary = {}


func _exit_tree() -> void:
	Engine.time_scale = 1.0
	AdvIsoWorld.set_arena_strength(0.0)


func _ready() -> void:
	name = "Main"
	gm = GameManager
	_info = pending.duplicate()
	if _info.is_empty() or gm.active_save.is_empty():
		get_tree().change_scene_to_file.call_deferred("res://scenes/Main.tscn")
		return
	zone_id = String(_info["zone_id"])
	terrain = AdventureTerrain.zone_terrain(zone_id)
	AdvIsoWorld.make_environment(self, AdvIsoWorld.background_for(zone_id))
	world_root = AdvIsoWorld.build(zone_id)
	add_child(world_root)

	grid_view = IsoGridView.new()
	grid_view.name = "GridManager"
	var center: Vector3 = _info["center"]      # déjà choisi par AdventureIso (best_center)
	var half: float = IsoGridView.STEP
	var c0 := Vector2i(roundi(center.x / half), roundi(center.z / half))
	grid_view.origin = Vector3(float(c0.x - 5) * half, 0.0, float(c0.y - 5) * half)
	grid_view.apply_biome(String(gm.fight_biome))
	add_child(grid_view)
	# Contraste façon Wakfu : le plateau ressort, le décor autour s'efface.
	var o: Vector3 = grid_view.origin
	AdvIsoWorld.set_arena(o.x, o.z, o.x + 10.0 * half, o.z + 10.0 * half)
	AdvIsoWorld.set_arena_strength(0.0)
	create_tween().tween_method(AdvIsoWorld.set_arena_strength, 0.0, 1.0, 0.45)

	camera = Camera3D.new()
	camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	camera.size = maxf(17.0, AdvIsoWorld.zoom_for(zone_id, 17.0))
	camera.near = 1.0
	camera.far = 200.0
	add_child(camera)
	var look: Vector3 = grid_view.center_world() + Vector3(0.0, 0.6, 0.0)
	var offset: Vector3 = Basis(Vector3.UP, AdvIsoWorld.CAM_YAW) * Basis(Vector3.RIGHT, AdvIsoWorld.pitch_for(zone_id)) * Vector3(0.0, 0.0, AdvIsoExplorer.CAM_BACK)
	camera.global_position = look + offset
	camera.look_at(look, Vector3.UP)
	camera.current = true
	grid_view.set_camera(camera)

	ui = CanvasLayer.new()
	ui.set_script(load("res://scripts/UIManager.gd"))
	ui.name = "UIManager"
	add_child(ui)
	turns = Node.new()
	turns.set_script(load("res://scripts/TurnManager.gd"))
	turns.name = "TurnManager"
	add_child(turns)

	grid_view.init(gm)
	Music.play_combat(String(gm.fight_biome))
	ui.init(gm)
	turns.init(gm)
	_start_on_map()
	_connect_signals()


## Centre du plateau : autour du point de rencontre, l'endroit qui laisse le plus de cases jouables
## (une île peinte est encombrée de bâtiments ; à égalité, le plus proche de la rencontre).
static func best_center(t: Dictionary, around: Vector3) -> Vector3:
	var half: float = IsoGridView.STEP
	var best: Vector3 = around
	var best_score: float = -1.0
	for dz: int in range(-4, 5):
		for dx: int in range(-4, 5):
			var c: Vector3 = around + Vector3(float(dx) * half, 0.0, float(dz) * half)
			var c0 := Vector2i(roundi(c.x / half), roundi(c.z / half))
			var free: int = 0
			for gz: int in range(10):
				for gx: int in range(10):
					var p := Vector3((float(c0.x - 5 + gx) + 0.5) * half, 0.0, (float(c0.y - 5 + gz) + 0.5) * half)
					if Adv3DWorld.point_walkable(t, p):
						free += 1
			var score: float = float(free) - Vector2(dx, dz).length() * 1.5
			if score > best_score:
				best_score = score
				best = c
	return best


## Équivalent de GameManager.reset_game(), avec le plateau tiré de la carte au lieu d'une forme aléatoire.
func _start_on_map() -> void:
	gm._epoch += 1
	gm._stop_turn_timer()
	gm.turn_timer_duration = 0.0
	gm.game_over = false
	gm.victory = false
	gm.selected_spell = null
	gm.selected_entity = null
	gm.current_turn = 0
	gm.current_player_index = 0
	gm.turn_count = 1
	gm.active_entity = {}
	if ui.has_method("hide_game_over_panel"):
		ui.hide_game_over_panel()
	gm.init_grid()
	gm.obstacles = arena_obstacles()
	gm.board_shape = "square"
	gm.init_entities()
	_place_teams()
	gm._refresh_grid()
	gm.start_battle()


func _connect_signals() -> void:
	grid_view.cell_clicked.connect(gm.handle_cell_selected)
	ui.end_turn_requested.connect(gm.next_player)
	ui.restart_requested.connect(func() -> void: get_tree().reload_current_scene())
	ui.spell_selected.connect(gm.handle_spell_selected)
	var refresh: Callable = func(_a: Variant = null, _b: Variant = null, _c: Variant = null, _d: Variant = null) -> void:
		grid_view.update_entity_display()
	gm.entity_moved.connect(refresh)
	gm.entity_attacked.connect(refresh)
	gm.spell_casted.connect(refresh)


## Obstacles du plateau d'après la carte : décor bloquant → arbre / rocher, hors zone ou vide → « void ».
## Seule la plus grande région connexe reste jouable ; plateau dégagé si elle est trop petite.
func arena_obstacles() -> Dictionary:
	var n: int = int(gm.GRID_SIZE)
	var obs: Dictionary = {}
	var t_obs: Dictionary = terrain["obstacles"]
	for y: int in range(n):
		for x: int in range(n):
			var c := Vector2i(x, y)
			var p: Vector3 = grid_view.cell_world(c)
			var mc: Vector2i = Adv3DWorld.world_to_cell(p)
			if not AdvIsoWorld.in_zone(terrain, mc):
				obs[c] = "void"
			elif not Adv3DWorld.point_walkable(terrain, p):
				var kind: String = String(t_obs.get(mc, "rock"))
				obs[c] = "rock" if kind.begins_with("rock") or kind in ["ruin", "crystal", "stump", "log"] else "tree"
	# plus grande région libre
	var seen: Dictionary = {}
	var best: Array = []
	for y2: int in range(n):
		for x2: int in range(n):
			var s := Vector2i(x2, y2)
			if obs.has(s) or seen.has(s):
				continue
			var comp: Array = []
			var stack: Array = [s]
			seen[s] = true
			while not stack.is_empty():
				var cur: Vector2i = stack.pop_back()
				comp.append(cur)
				for d: Vector2i in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
					var nb: Vector2i = cur + d
					if nb.x < 0 or nb.y < 0 or nb.x >= n or nb.y >= n or obs.has(nb) or seen.has(nb):
						continue
					seen[nb] = true
					stack.append(nb)
			if comp.size() > best.size():
				best = comp
	if best.size() < MIN_FREE:
		return {}
	var keep: Dictionary = {}
	for b: Vector2i in best:
		keep[b] = true
	for y3: int in range(n):
		for x3: int in range(n):
			var c3 := Vector2i(x3, y3)
			if not keep.has(c3) and not obs.has(c3):
				obs[c3] = "void"
	return obs


## Héros près de la position du joueur sur la carte, monstres près du groupe rencontré.
func _place_teams() -> void:
	var n: int = int(gm.GRID_SIZE)
	var p_side: Vector2i = _nearest_cell(_info.get("player", grid_view.center_world()))
	var m_side: Vector2i = _nearest_cell(_info.get("mob", grid_view.center_world()))
	if p_side == m_side:
		m_side = Vector2i(n - 1 - p_side.x, n - 1 - p_side.y)
	var taken: Dictionary = {}
	var allies: Array = gm.players.duplicate()
	for s: Dictionary in gm.summons:
		if String(s.get("team", "")) == "player":
			allies.append(s)
	_place_group(allies, p_side, taken)
	var foes: Array = gm.enemies.duplicate()
	for s2: Dictionary in gm.summons:
		if String(s2.get("team", "")) == "enemy":
			foes.append(s2)
	_place_group(foes, m_side, taken)


func _place_group(list: Array, around: Vector2i, taken: Dictionary) -> void:
	var n: int = int(gm.GRID_SIZE)
	var free: Array[Vector2i] = []
	for y: int in range(n):
		for x: int in range(n):
			var c := Vector2i(x, y)
			if not gm.obstacles.has(c):
				free.append(c)
	free.sort_custom(func(a: Vector2i, b: Vector2i) -> bool:
		return Vector2(a).distance_squared_to(Vector2(around)) < Vector2(b).distance_squared_to(Vector2(around)))
	# libérer les positions tirées par init_entities
	for e: Dictionary in list:
		var p: Vector2i = gm.pos_of(e)
		if gm._in_bounds(p) and gm.grid[p.y][p.x] == e:
			gm.grid[p.y][p.x] = null
	for e2: Dictionary in list:
		for c2: Vector2i in free:
			if taken.has(c2) or gm.grid[c2.y][c2.x] != null:
				continue
			taken[c2] = true
			gm.grid[c2.y][c2.x] = e2
			e2["x"] = c2.x
			e2["y"] = c2.y
			break


## Case libre la plus proche d'un point du monde.
func _nearest_cell(p: Vector3) -> Vector2i:
	var n: int = int(gm.GRID_SIZE)
	var best := Vector2i(n / 2, n / 2)
	var bd: float = 1e9
	for y: int in range(n):
		for x: int in range(n):
			var c := Vector2i(x, y)
			if gm.obstacles.has(c):
				continue
			var d: float = grid_view.cell_world(c).distance_squared_to(Vector3(p.x, 0.0, p.z))
			if d < bd:
				bd = d
				best = c
	return best


func _process(_delta: float) -> void:
	if grid_view != null and grid_view.game_manager != null:
		AdvIsoWorld.set_foci(grid_view.focus_points())
