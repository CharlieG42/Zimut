class_name CardFusionUI
extends Control
## CardFusionUI.gd — Atelier de fusion du mode Cartes : 2 exemplaires du même niveau -> 1 exemplaire de niveau +1 (max 5),
## contre de l'or et des essences de nation. Niveaux 3 et 5 : choix entre 2 évolutions.
## Fortification : options de la nation (gain + contrepartie) contre de l'or, 2 puis une apogée.

signal closed(changed: bool)

const CARD_W: float = 170.0
const CARD_H: float = 245.0

var save: Dictionary = {}
var _selected: String = ""
var _changed: bool = false
var _grid: GridContainer
var _scroll: ScrollContainer
var _detail: Control
var _msg: Label
var _essences: Label
var _path: String = ""             # évolution choisie ("" : pas encore)
var _path_key: String = ""
var _drag_sc: ScrollContainer = null
var _drag_start: Vector2 = Vector2.ZERO
var _drag_moved: bool = false


func open(save_ref: Dictionary) -> void:
	save = save_ref
	JccCollection.ensure(save)
	_build()
	_refresh()


func _build() -> void:
	position = Vector2.ZERO
	size = Vector2(1920, 1080)
	var bg := ColorRect.new()
	bg.color = Color(0.07, 0.05, 0.12, 1.0)
	bg.size = size
	bg.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(bg)
	var title: Label = UiKit.lbl("⚗  Fusion & fortification", 40, UiKit.C_GOLD, true)
	title.position = Vector2(40, 18)
	add_child(title)
	_essences = UiKit.lbl("", 19, UiKit.C_DIM)
	_essences.position = Vector2(540, 22)
	_essences.size = Vector2(1360, 60)
	_essences.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	add_child(_essences)
	var left := PanelContainer.new()
	left.position = Vector2(1250, 90)
	left.size = Vector2(640, 960)
	left.add_theme_stylebox_override("panel", UiKit.box(UiKit.C_PANEL, UiKit.C_BORDER, 14, 2, 14))
	add_child(left)
	_detail = Control.new()
	_detail.position = Vector2(1265, 105)
	_detail.size = Vector2(610, 930)
	add_child(_detail)
	_scroll = ScrollContainer.new()
	_scroll.position = Vector2(30, 90)
	_scroll.size = Vector2(1200, 960)
	_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	add_child(_scroll)
	_grid = GridContainer.new()
	_grid.columns = 6
	_grid.add_theme_constant_override("h_separation", 10)
	_grid.add_theme_constant_override("v_separation", 14)
	_scroll.add_child(_grid)


## Clés possédées triées : rareté, nom, niveau.
func owned_keys() -> Array:
	var keys: Array = []
	for k: Variant in (JccCollection.ensure(save)["collection"] as Dictionary):
		var ks: String = String(k)
		if JccCollection.owned(save, ks) > 0 and not JccCards.get_card(ks).is_empty():
			keys.append(ks)
	keys.sort_custom(func(a: String, b: String) -> bool:
		var ca: Dictionary = JccCards.get_card(a)
		var cb: Dictionary = JccCards.get_card(b)
		if String(ca["rarity"]) != String(cb["rarity"]):
			return "CRE L".find(String(ca["rarity"])) < "CRE L".find(String(cb["rarity"]))
		if String(ca["name"]) != String(cb["name"]):
			return String(ca["name"]) < String(cb["name"])
		return int(ca["lvl"]) < int(cb["lvl"]))
	return keys


func _refresh() -> void:
	for c: Node in _grid.get_children():
		c.queue_free()
	for key: String in owned_keys():
		var holder := Control.new()
		holder.custom_minimum_size = Vector2(CARD_W + 4, CARD_H + 4)
		_grid.add_child(holder)
		var v := JccCardView.new()
		v.position = Vector2(2, 2)
		v.size = Vector2(CARD_W, CARD_H)
		v.set_card(JccCards.get_card(key))
		v.count_badge = JccCollection.owned(save, key)
		v.selected = key == _selected
		v.release_tap = true
		v.owned_dim = not JccCollection.can_fuse(save, key)
		v.tapped.connect(func(_vw: JccCardView) -> void:
			_selected = key
			_refresh())
		holder.add_child(v)
	_refresh_detail()


func _tr2(fr: String, en: String) -> String:
	return en if JccCards.lang() == "en" else fr


func _refresh_essences() -> void:
	var parts: Array = []
	for n: String in JccCards.SYNERGIES:
		parts.append("%s %d" % [n, JccCollection.essence(save, n)])
	_essences.text = _tr2("Essences (gagnées en duel) : ", "Essences (won in duels): ") + " · ".join(PackedStringArray(parts))


func _text(t: String, fs: int, col: Color, y: float) -> Label:
	var l: Label = UiKit.lbl(t, fs, col)
	l.position = Vector2(10, y)
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.size = Vector2(590, 0)
	l.custom_minimum_size = Vector2(590, 0)
	_detail.add_child(l)
	return l


func _card_view(key: String, x: float) -> void:
	var v := JccCardView.new()
	v.position = Vector2(x, 10)
	v.size = Vector2(270, 390)
	v.set_card(JccCards.get_card(key))
	v.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_detail.add_child(v)


func _refresh_detail() -> void:
	for c: Node in _detail.get_children():
		c.queue_free()
	_refresh_essences()
	_msg = null
	if _selected == "" or JccCollection.owned(save, _selected) <= 0:
		_selected = ""
		_text(_tr2("Touchez une carte pour la fusionner.", "Tap a card to fuse it."), 24, UiKit.C_DIM, 0.0)
		_add_close()
		return
	if _path_key != _selected:
		_path_key = _selected
		_path = ""
	var lvl: int = JccCards.level_of(_selected)
	var forts: String = JccCards.forts_of(_selected)
	var can_level: bool = lvl < JccCards.MAX_LEVEL and forts == ""
	var evolves: bool = can_level and (lvl + 1) in JccCards.EVO_LEVELS
	_card_view(_selected, 10.0)
	if can_level:
		var arrow: Label = UiKit.lbl("→", 60, UiKit.C_GOLD, true)
		arrow.position = Vector2(290, 160)
		_detail.add_child(arrow)
		var path: String = _path if _path != "" else ("a" if JccCards.evolution_useful(_selected, "a") else "b")
		_card_view(JccCards.key_of(JccCards.base_of(_selected), lvl + 1, "", JccCards.paths_of(_selected) + (path if evolves else "")), 340.0)
	_text(_tr2("Possédées : %d · Niveau %d/%d", "Owned: %d · Level %d/%d") % [JccCollection.owned(save, _selected), lvl, JccCards.MAX_LEVEL], 22, UiKit.C_TXT, 405.0)
	if can_level:
		var nat: String = JccCollection.essence_nation(_selected)
		var have: int = JccCollection.essence_total(save) if nat == "" else JccCollection.essence(save, nat)
		_text(_tr2("Fusion : %d or (vous : %d) · %d essence(s) %s (vous : %d)", "Fusion: %d gold (you: %d) · %d %s essence(s) (you: %d)")
			% [JccCollection.fuse_gold(_selected), int(save.get("gold", 0)), JccCollection.fuse_essence(_selected), nat if nat != "" else _tr2("au choix", "any"), have], 19, UiKit.C_DIM, 437.0)
		if evolves:
			var px: float = 10.0
			for p: String in ["a", "b"]:
				var info: Dictionary = JccCards.evolution_info(_selected, lvl + 1, p)
				var eb: Button = UiKit.btn("%s%s\n%s" % ["✔ " if _path == p else "", info["name"], info["text"]], Color(0.55, 0.8, 0.95) if _path == p else Color(0.5, 0.52, 0.62), 19, Vector2(290, 76))
				eb.name = "Evo_" + p
				eb.position = Vector2(px, 470)
				eb.disabled = not JccCards.evolution_useful(_selected, p)
				eb.pressed.connect(func() -> void:
					_path = p
					_refresh_detail())
				_detail.add_child(eb)
				px += 300.0
		else:
			_text(_bonus_text(), 19, UiKit.C_DIM, 480.0)
	if String(JccCards.get_card(_selected)["type"]) == "Creature":
		_build_forts(forts)
	var b: Button = UiKit.btn(_tr2("⚗  Fusionner (2 → 1)", "⚗  Fuse (2 → 1)"), Color(0.75, 0.5, 0.95), 30, Vector2(590, 74))
	b.name = "FuseButton"
	b.position = Vector2(10, 745)
	b.disabled = not JccCollection.can_fuse(save, _selected) or (evolves and _path == "")
	b.pressed.connect(_do_fuse)
	_detail.add_child(b)
	var why: String = JccCollection.fuse_error(save, _selected)
	if why == "" and evolves and _path == "":
		why = _tr2("Choisissez une évolution.", "Choose an evolution.")
	_msg = _text(why, 20, UiKit.C_DIM, 828.0)
	_add_close()


func _build_forts(forts: String) -> void:
	var y: float = 560.0
	var title: String = _tr2("✚ Fortification %d/%d", "✚ Fortification %d/%d") % [forts.length(), JccCards.MAX_FORTS]
	if forts.length() < JccCards.MAX_FORTS:
		title += _tr2(" — %d or", " — %d gold") % JccCollection.fort_cost(_selected)
	_text(title, 21, UiKit.C_GOLD, y)
	if forts != "":
		var names: Array = []
		for ch in forts:
			names.append(JccCards.fort_name(String(ch)))
		_text(_tr2("Déjà : ", "Applied: ") + ", ".join(PackedStringArray(names)), 18, UiKit.C_DIM, y + 28.0)
	if forts.length() >= JccCards.MAX_FORTS:
		return
	var apex_turn: bool = forts.length() == JccCards.MAX_FORTS - 1
	var codes: Array = []
	for code: Variant in JccCards.fort_options(_selected):
		if bool(JccCards.FORTS[String(code)].get("apex", false)) == apex_turn:
			codes.append(String(code))
	var x: float = 10.0
	var bw: float = 590.0 if apex_turn else 190.0
	for code: String in codes:
		var price: String = JccCards.fort_price(code, _selected)
		var label: String = "%s\n%s\n%s" % [JccCards.fort_name(code), JccCards.fort_gain(code), price]
		var fb: Button = UiKit.btn(label, Color(0.95, 0.75, 0.3), 17, Vector2(bw, 100))
		fb.name = "Fort_" + code
		fb.clip_text = true
		fb.position = Vector2(x, y + 58.0)
		fb.disabled = JccCollection.fort_error(save, _selected, code) != ""
		fb.tooltip_text = JccCollection.fort_error(save, _selected, code)
		fb.pressed.connect(func() -> void: _do_fortify(code))
		_detail.add_child(fb)
		x += 200.0


func _bonus_text() -> String:
	var creature: bool = String(JccCards.get_card(_selected)["type"]) == "Creature"
	if creature:
		return _tr2("Niveau suivant : +1 ATQ / +1 PV.", "Next level: +1 ATK / +1 HP.")
	return _tr2("Niveau suivant : effet +1.", "Next level: effect +1.")


func _add_close() -> void:
	var back: Button = UiKit.btn("Retour", Color(0.7, 0.45, 0.4), 26, Vector2(590, 64))
	back.position = Vector2(10, 872)
	back.pressed.connect(func() -> void: closed.emit(_changed))
	_detail.add_child(back)


func _do_fortify(code: String) -> void:
	var res: String = JccCollection.fortify(save, _selected, code)
	if res == "":
		return
	_changed = true
	_selected = res
	_refresh()
	if _msg != null and is_instance_valid(_msg):
		_msg.text = _tr2("Fortification : %s !", "Fortified: %s!") % JccCards.fort_name(code)
		_msg.add_theme_color_override("font_color", UiKit.C_GOOD)


func _do_fuse() -> void:
	var next: int = JccCards.level_of(_selected) + 1
	if next in JccCards.EVO_LEVELS and _path == "":
		return
	var res: String = JccCollection.fuse(save, _selected, _path if _path != "" else "a")
	if res == "":
		return
	_changed = true
	_selected = res
	var ach: Array = JccCollection.check_achievements(save)
	_refresh()
	if _msg != null and is_instance_valid(_msg):
		_msg.text = _tr2("Fusion réussie : niveau %d !", "Fusion done: level %d!") % JccCards.level_of(res)
		_msg.add_theme_color_override("font_color", UiKit.C_GOOD)
		for a: Variant in ach:
			_msg.text += "  🏆 %s (+%d or)" % [String((a as Dictionary)["name"]), int((a as Dictionary)["gold"])]


func _input(event: InputEvent) -> void:
	if event is InputEventScreenDrag:
		if Rect2(_scroll.global_position, _scroll.size).has_point((event as InputEventScreenDrag).position):
			get_viewport().set_input_as_handled()
		return
	if event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT:
		if event.pressed:
			_drag_sc = null
			_drag_moved = false
			var mp: Vector2 = (event as InputEventMouseButton).global_position
			if Rect2(_scroll.global_position, _scroll.size).has_point(mp):
				_drag_sc = _scroll
				_drag_start = mp
		else:
			_drag_sc = null
			if _drag_moved:
				get_tree().create_timer(0.05).timeout.connect(func() -> void: JccCardView.drag_active = false)
			_drag_moved = false
	elif event is InputEventMouseMotion and _drag_sc != null \
			and ((event as InputEventMouseMotion).button_mask & MOUSE_BUTTON_MASK_LEFT) != 0:
		var mm: InputEventMouseMotion = event
		if not _drag_moved and (mm.global_position - _drag_start).length() > 14.0:
			_drag_moved = true
			JccCardView.drag_active = true
		if _drag_moved:
			var bar: VScrollBar = _drag_sc.get_v_scroll_bar()
			_drag_sc.scroll_vertical = clampi(_drag_sc.scroll_vertical - int(mm.relative.y), 0, int(bar.max_value))
			get_viewport().set_input_as_handled()
