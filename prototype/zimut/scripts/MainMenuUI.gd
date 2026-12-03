extends CanvasLayer

## MainMenuUI.gd — Écran d'accueil illustré de Zimut (artwork assets/accueil.jpg).
## Les plaques sont peintes dans l'image ; les zones interactives restent de vrais
## contrôles Godot afin de fonctionner avec la souris, le tactile et les builds Android.
## Les fractions ci-dessous correspondent aux plaques de l'illustration (liserés dorés).

const BG_TEXTURE: Texture2D = preload("res://assets/accueil_1920.jpg")

func _ready() -> void:
	# V46 : écran d'accueil — le temps de jeu de la partie active est en pause.
	PlayTimer.flush()
	layer = 10
	Music.play("menu")
	var root := Control.new()
	root.name = "MainMenuRoot"
	root.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(root)

	var bg := TextureRect.new()
	bg.name = "MainMenuArtwork"
	bg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	bg.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	## accueil_1920.jpg est déjà au ratio de l'écran (extension des bords par
	## miroir flouté) : aucun recadrage ni déformation à l'affichage.
	bg.stretch_mode = TextureRect.STRETCH_SCALE
	bg.mouse_filter = Control.MOUSE_FILTER_IGNORE
	bg.texture = BG_TEXTURE
	root.add_child(bg)

	# Les zones sont relatives à la fenêtre : elles restent alignées sur les plaques
	# peintes même si la résolution ou le ratio de l'écran Android change.
	_add_menu_hitbox(root, "NouvellePartie", 0.646, 0.578, 0.828, 0.648, _start_new_game)
	_add_menu_hitbox(root, "Continuer", 0.646, 0.666, 0.828, 0.737, _continue_game)
	_add_menu_hitbox(root, "Options", 0.646, 0.752, 0.828, 0.824, func() -> void:
		get_tree().change_scene_to_file("res://scenes/Settings.tscn"))
	_add_menu_hitbox(root, "Quitter", 0.646, 0.839, 0.828, 0.911, func() -> void:
		get_tree().quit())
	if Edition.is_demo():
		_add_demo_banner(root)
	var news: Dictionary = Changelog.pending()
	if not news.is_empty():
		root.add_child(Changelog.build_popup(news))
	_cloud_startup_check(root)
	# V455 : popup de mise à jour si le contrôle GitHub (lancé au démarrage par
	# l'autoload UpdateChecker) a déjà trouvé une version plus récente.
	if not UpdateChecker.latest_update.is_empty():
		root.add_child(UpdateChecker.build_popup())
	UpdateChecker.checked.connect(func(res: Dictionary) -> void:
		if bool(res.get("update", false)) and not UpdateChecker.latest_update.is_empty():
			root.add_child(UpdateChecker.build_popup()))


## V460 : bandeau « VERSION DÉMO » en haut de l'accueil + bouton vers la version complète.
func _add_demo_banner(root: Control) -> void:
	var btn := Button.new()
	btn.name = "DemoBanner"
	btn.text = "%s   ·   ⭐ Version complète" % Edition.demo_banner_text()
	btn.anchor_left = 0.5
	btn.anchor_right = 0.5
	btn.anchor_top = 0.0
	btn.anchor_bottom = 0.0
	btn.offset_left = -330.0
	btn.offset_right = 330.0
	btn.offset_top = 18.0
	btn.offset_bottom = 78.0
	btn.add_theme_font_size_override("font_size", 22)
	btn.add_theme_color_override("font_color", Color(0.20, 0.12, 0.02))
	var sb := StyleBoxFlat.new()
	sb.bg_color = Color(0.97, 0.80, 0.30, 0.94)
	sb.set_corner_radius_all(18)
	sb.set_border_width_all(2)
	sb.border_color = Color(0.45, 0.28, 0.05)
	btn.add_theme_stylebox_override("normal", sb)
	btn.add_theme_stylebox_override("hover", sb)
	btn.add_theme_stylebox_override("pressed", sb)
	btn.pressed.connect(Edition.open_full_version)
	root.add_child(btn)


## V460 : au démarrage, signale une sauvegarde Google Drive plus récente que celle de l'appareil.
func _cloud_startup_check(root: Control) -> void:
	var info: Dictionary = await CloudSave.startup_check(get_tree())
	if info.is_empty() or not is_instance_valid(root) or not root.is_inside_tree():
		return
	root.add_child(CloudSave.startup_popup(get_tree(), info))


func _start_new_game() -> void:
	PlayTimer.flush()
	GameManager.active_save = {}
	GameManager.active_slot = -1
	GameManager.clear_custom_team()
	GameManager.menu_intent = "new"
	get_tree().change_scene_to_file("res://scenes/SaveSlots.tscn")


## Ouvre « Mes Parties » : la sauvegarde la plus récente y est déjà présélectionnée
## (détail affiché), le joueur la lance depuis cet écran.
func _continue_game() -> void:
	if ProgressionManager.list_saves().is_empty():
		# Première visite : le bouton Continuer propose simplement de créer la partie.
		_start_new_game()
		return
	PlayTimer.flush()
	GameManager.active_save = {}
	GameManager.active_slot = -1
	GameManager.clear_custom_team()
	GameManager.menu_intent = ""
	get_tree().change_scene_to_file("res://scenes/SaveSlots.tscn")


func _add_menu_hitbox(parent: Control, node_name: String, left: float, top: float, right: float, bottom: float, action: Callable) -> void:
	var button := Button.new()
	button.name = node_name
	button.text = ""
	button.tooltip_text = node_name
	button.anchor_left = left
	button.anchor_top = top
	button.anchor_right = right
	button.anchor_bottom = bottom
	button.offset_left = 0.0
	button.offset_top = 0.0
	button.offset_right = 0.0
	button.offset_bottom = 0.0
	button.focus_mode = Control.FOCUS_ALL
	button.mouse_filter = Control.MOUSE_FILTER_STOP

	var normal := StyleBoxFlat.new()
	normal.bg_color = Color(0.15, 0.35, 0.2, 0.0)
	normal.set_corner_radius_all(24)
	var hover := normal.duplicate() as StyleBoxFlat
	hover.bg_color = Color(0.7, 0.9, 0.45, 0.14)
	hover.border_color = Color(1.0, 0.86, 0.4, 0.55)
	hover.set_border_width_all(2)
	var pressed := normal.duplicate() as StyleBoxFlat
	pressed.bg_color = Color(0.05, 0.12, 0.08, 0.28)
	button.add_theme_stylebox_override("normal", normal)
	button.add_theme_stylebox_override("hover", hover)
	button.add_theme_stylebox_override("pressed", pressed)
	button.add_theme_stylebox_override("focus", hover)
	button.pressed.connect(action)
	parent.add_child(button)
