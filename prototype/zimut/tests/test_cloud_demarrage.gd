extends SceneTree
## V460 : contrôle Cloud au démarrage (sans réseau : on vérifie le silence, l'unicité et la fenêtre).
var fails := 0
func ck(c: bool, m: String) -> void:
	print(("  ok  " if c else "  ÉCHEC  ") + m)
	if not c: fails += 1

func _init() -> void:
	_run.call_deferred()

func _run() -> void:
	await create_timer(0.3).timeout
	var CS = load("res://scripts/CloudSave.gd")
	var gs: Node = root.get_node("GameSettings")
	gs.cloud_auto = false
	var r: Dictionary = await CS.startup_check(self)
	ck(r.is_empty(), "option Cloud Auto désactivée : aucun contrôle, aucun résultat")
	ck(not CS.startup_done, "…et le contrôle reste disponible pour plus tard")
	var info := {"unix": 1795000000, "device": "Pixel Test", "local": 1794000000}
	var pop: Control = CS.startup_popup(self, info)
	root.add_child(pop)
	await process_frame
	var txt := ""
	for l: Node in pop.find_children("*", "Label", true, false):
		txt += (l as Label).text + "\n"
	ck(txt.contains("Pixel Test") and txt.contains("plus récente"), "fenêtre : appareil et message affichés")
	var btns: Array = pop.find_children("*", "Button", true, false)
	ck(btns.size() == 2, "fenêtre : deux boutons (Restaurer / Ignorer)")
	for b: Button in btns:
		if b.text == "Ignorer":
			b.pressed.emit()
	await process_frame
	await process_frame
	ck(not is_instance_valid(pop), "« Ignorer » ferme la fenêtre sans rien changer")
	print("FIN – %d échec(s)" % fails)
	quit(1 if fails > 0 else 0)
