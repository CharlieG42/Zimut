extends SceneTree
## Atelier de fusion : niveaux, stats, coût, fusion, réparation de deck, duel avec carte niveau 5, UI.
const CO := preload("res://scripts/JccCollection.gd")
const CC := preload("res://scripts/JccCards.gd")
const DD := preload("res://scripts/JccDuel.gd")
var fails: int = 0

func check(ok: bool, label: String) -> void:
	if ok:
		print("  ok  ", label)
	else:
		fails += 1
		print("  ÉCHEC  ", label)

func _initialize() -> void:
	root.size = Vector2i(1920, 1080)
	var base: Dictionary = CC.get_card("m_gobelin")
	var l3: Dictionary = CC.get_card("m_gobelin@3")
	var l5: Dictionary = CC.get_card("m_gobelin@5")
	check(int(base["lvl"]) == 1 and int(l3["lvl"]) == 3, "niveaux lus")
	check(int(l3["atk"]) == int(base["atk"]) + 2 and int(l3["hp"]) == int(base["hp"]) + 2, "créature +1/+1 par niveau")
	check(int(l3["cost"]) == maxi(1, int(base["cost"]) - 1), "coût −1 au niveau 3")
	check(int(l5["cost"]) == maxi(1, int(base["cost"]) - 2), "coût −2 au niveau 5")
	var sp: Dictionary = CC.get_card("s_eclair")
	var sp3: Dictionary = CC.get_card("s_eclair@3")
	check(int(sp3["valeur"]) == int(sp["valeur"]) + 2, "sort +1 par niveau")
	check(CC.get_card("zzz@2").is_empty(), "carte inconnue vide")
	var save: Dictionary = {"gold": 100000}
	CO.ensure(save)
	_rich(save)
	check(CO.owned(save, "m_gobelin") == 2 and not CO.can_fuse(save, "m_gobelin@2"), "départ : 2 gobelins niveau 1")
	var k: String = CO.fuse(save, "m_gobelin")
	check(k == "m_gobelin@2" and CO.owned(save, "m_gobelin") == 0 and CO.owned(save, "m_gobelin@2") == 1, "fusion 2 -> 1")
	check(CO.fuse(save, "m_gobelin") == "", "fusion impossible sans 2 exemplaires")
	# deck réparé : les gobelins retirés sont remplacés par la carte fusionnée (une seule fois)
	var d: Array = CO.deck_of(save, CO.active_deck_name(save))
	check(CO.deck_error(save, d) == "" or d.count("m_gobelin") == 0, "deck sans gobelin niveau 1 excédentaire")
	check(d.count("m_gobelin@2") <= 1, "au plus 1 carte fusionnée dans le deck")
	# niveau max
	for i in 40:
		CO.add_card(save, "m_loup")
	var key: String = "m_loup"
	var guard: int = 0
	while CO.can_fuse(save, key) and guard < 100:
		guard += 1
		CO.fuse(save, key)
	check(CO.owned(save, "m_loup") < 2, "épuise les niveaux 1")
	for lv in range(2, 5):
		var kk: String = CC.key_of("m_loup", lv)
		while CO.can_fuse(save, kk):
			CO.fuse(save, kk)
	check(CO.owned(save, "m_loup@5") >= 1 and not CO.can_fuse(save, "m_loup@5"), "niveau 5 non fusionnable")
	# duel avec carte niveau 5
	var dd = DD.new()
	var inst: Dictionary = dd._make_instance("m_gobelin@5")
	check(int(inst["hp"]) == int(CC.get_card("m_gobelin@5")["hp"]) and int(inst["max_hp"]) == int(inst["hp"]), "instance de duel niveau 5")
	# UI
	var ui := CardFusionUI.new()
	root.add_child(ui)
	var sv: Dictionary = {"gold": 100000}
	CO.ensure(sv)
	_rich(sv)
	ui.open(sv)
	await process_frame
	check(ui.owned_keys().size() > 10, "UI liste la collection")
	ui._selected = "m_loup"
	ui._refresh()
	await process_frame
	var before: int = CO.owned(sv, "m_loup@2")
	ui._do_fuse()
	check(CO.owned(sv, "m_loup@2") == before + 1, "UI fusionne")
	# fortification
	var fs: Dictionary = {"gold": 5000}
	CO.ensure(fs)
	var fb: Dictionary = CC.get_card("c_tank")
	check(CO.fort_error(fs, "c_tank", "A") != "", "anciens codes sans contrepartie : plus proposés")
	check(CO.fort_error(fs, "c_tank", "t") != "", "option d'une autre nation refusée")
	check(CO.fort_error(fs, "c_tank", "6") != "", "apogée refusée avant 2 fortifications")
	var gold0: int = int(fs["gold"])
	var cost0: int = CO.fort_cost("c_tank")
	var fk: String = CO.fortify(fs, "c_tank", "p")
	check(fk == "c_tank~p" and CO.owned(fs, fk) == 1 and int(fs["gold"]) == gold0 - cost0, "clé fortifiée, or dépensé")
	var fc: Dictionary = CC.get_card(fk)
	check((fc["keywords"] as Array).has("provocation") and int(fc["hp"]) == int(fb["hp"]) + 1 and int(fc["atk"]) == int(fb["atk"]) - 1, "gain et contrepartie")
	check(CO.fort_error(fs, fk, "p") != "", "même fortification refusée")
	check(CC.fort_price("s", fk) == "+1 mana", "PM déjà à 1 : la contrepartie devient +1 mana")
	var tank_s: Dictionary = CC.get_card("c_tank~ps")
	check(int(tank_s["pm"]) == 1 and int(tank_s["cost"]) == int(fb["cost"]) + 1, "et le PM reste à 1")
	for nid: String in ["c_chevalier", "c_druide"]:
		check(CC.fort_options(nid).size() == 4, "3 options + apogée (%s)" % nid)
	var w: String = CO.fortify(fs, "c_druide", "r")
	w = CO.fortify(fs, w, "s")
	check(w == "c_druide~rs", "2 fortifications (clé triée)")
	check(CO.fort_error(fs, w, "p") != "", "3e : seulement l'apogée")
	check(CO.fort_cost(w) > 2 * cost0, "apogée plus chère")
	var w3: String = CO.fortify(fs, w, "1")
	var wb: Dictionary = CC.get_card("c_druide")
	check(w3 == "c_druide~1rs" and int(CC.get_card(w3)["hp"]) == int(wb["hp"]) + 4 and int(CC.get_card(w3)["cost"]) == int(wb["cost"]) + 1, "apogée : +PV, +1 mana")
	check(CO.fort_error(fs, w3, "s") != "" and not CO.can_fuse(fs, w3), "4e refusée, non fusionnable")
	var old: Dictionary = CC.get_card("c_tank~AM")
	check(int(old["pa"]) == int(fb["pa"]) + 1 and int(old["pm"]) == int(fb["pm"]) + 1 and int(old["hp"]) == int(fb["hp"]), "ancienne carte fortifiée inchangée")
	check(CO.fortify({"gold": 5}, "c_tank", "p") == "", "or insuffisant")
	check(CO.fort_error(fs, "s_etincelle", "a") != "", "sort non fortifiable")
	var di = DD.new()
	var ins: Dictionary = di._make_instance("c_tank~AM")
	check(int(ins["max_pa"]) == int(fb["pa"]) + 1 and int(ins["max_pm"]) == int(fb["pm"]) + 1, "instance de duel fortifiée")
	# toutes les options de toutes les créatures donnent des stats valides
	var bad: Array = []
	for id: String in CC.collectible_ids():
		if String(CC.get_card(id)["type"]) != "Creature":
			continue
		for code: Variant in CC.fort_options(id):
			var x: Dictionary = CC.get_card("%s~%s" % [id, code])
			if int(x["hp"]) < 1 or int(x["atk"]) < 0 or int(x["pa"]) < 1 or int(x["pm"]) < 1:
				bad.append("%s~%s" % [id, code])
			if CC.fort_price(String(code)) == "":
				bad.append("sans contrepartie " + String(code))
	check(bad.is_empty(), "toutes les options valides %s" % str(bad.slice(0, 5)))
	var stuck: Array = []
	for id2: String in CC.collectible_ids():
		if String(CC.get_card(id2)["type"]) != "Creature":
			continue
		var k2: String = id2
		for step: int in CC.MAX_FORTS:
			var s2: Dictionary = {"gold": 99999}
			CO.add_card(s2, k2)
			var nxt: String = ""
			for code2: Variant in CC.fort_options(k2):
				if nxt == "":
					nxt = CO.fortify(s2, k2, String(code2))
			if nxt == "":
				stuck.append(id2)
				break
			k2 = nxt
	check(stuck.is_empty(), "toute créature atteint les 3 fortifications %s" % str(stuck.slice(0, 5)))
	_test_evolutions()
	_test_essences()
	_test_synergies()
	print("FUSION fails=", fails)
	quit(1 if fails > 0 else 0)


func _rich(save: Dictionary) -> void:
	for n: String in CC.SYNERGIES:
		save["jcc"]["essences"][n] = 500


func _test_evolutions() -> void:
	var b: Dictionary = CC.get_card("c_tank")
	var a3: Dictionary = CC.get_card("c_tank@3")
	var b3: Dictionary = CC.get_card("c_tank@3.b")
	check(int(a3["cost"]) == int(b["cost"]) - 1 and int(b3["cost"]) == int(b["cost"]), "niv. 3 : a = coût −1, b = coût inchangé")
	check(int(b3["atk"]) == int(a3["atk"]) + 1 and int(b3["hp"]) == int(a3["hp"]), "niv. 3 b : +1 ATQ")
	check(CC.paths_of("c_tank@5") == "aa" and CC.paths_of("c_tank@4.b") == "b" and CC.key_of("c_tank", 5, "", "aa") == "c_tank@5", "chemins par défaut")
	check((CC.get_card("c_druide@5.ab")["keywords"] as Array).has("regeneration"), "niv. 5 b : mot-clé de nation")
	var save: Dictionary = {"gold": 100000}
	CO.ensure(save)
	_rich(save)
	for i in 4:
		CO.add_card(save, "c_tank@2")
	check(CO.fuse(save, "c_tank@2", "b") == "c_tank@3.b", "fusion avec évolution b")
	check(CO.fuse(save, "c_tank@2", "a") == "c_tank@3", "fusion avec évolution a")
	# 2 exemplaires de même niveau mais de chemins différents : le chemin sélectionné est gardé
	check(CO.fuse(save, "c_tank@3.b") == "c_tank@4.b" and CO.owned(save, "c_tank@3") == 0, "partenaire de chemin différent")
	var echo: Dictionary = {}
	for id: String in CC.collectible_ids():
		var c: Dictionary = CC.get_card(id)
		if String(c["type"]) == "Sort" and String(c["effet"]) == "etourdir":
			echo = CC.get_card(id + "@3.b")
	check(echo.is_empty() or (int(echo.get("draw", 0)) == 1 and CC.effect_text(echo).length() > 0), "sort sans valeur : Écho (pioche)")


func _test_essences() -> void:
	var save: Dictionary = {"gold": 100000}
	CO.ensure(save)
	check(CO.essence(save, "Cimes") == CO.START_ESSENCE, "stock de départ")
	CO.add_card(save, "c_tank")
	var before: int = CO.essence(save, "Cimes")
	CO.fuse(save, "c_tank")
	check(CO.essence(save, "Cimes") == before - 1 and int(save["gold"]) == 100000 - 40, "fusion : or et essence de la nation")
	save["jcc"]["essences"]["Cimes"] = 0
	CO.add_card(save, "c_tank")
	CO.add_card(save, "c_tank")
	check(CO.fuse(save, "c_tank") == "", "sans essence : refus")
	var total: int = CO.essence_total(save)
	check(CO.fuse(save, "s_etincelle") != "" and CO.essence_total(save) == total - 1, "sort : essence au choix")
	var rng := RandomNumberGenerator.new()
	rng.seed = 5
	var got: Dictionary = CO.essence_reward(save, ["c_tank"], ["c_druide"], true, rng)
	check(int(got.get("Cimes", 0)) == 3 and int(got.get("Sylvestre", 0)) == 2, "récompense : 3 de mon deck, 2 du boss")
	var json: Dictionary = JSON.parse_string(JSON.stringify(save))
	check(CO.essence(json, "Cimes") == CO.essence(save, "Cimes"), "essences relues après sauvegarde")


func _test_synergies() -> void:
	check(CC.synergies(["c_tank", "c_tank", "c_tank"]).is_empty(), "cartes non fusionnées : pas de synergie")
	var d: Array = ["c_tank@2", "c_tank@2", "c_tank@2"]
	var s: Array = CC.synergies(d)
	check(s.size() == 1 and int(s[0]["tier"]) == 1 and CC.synergy_text(s[0]) != "", "palier 1 à 3 créatures")
	d.append_array(d)
	check(int(CC.synergies(d)[0]["tier"]) == 2, "palier 2 à 6")
	var duel = DD.new()
	duel.setup(d, ["c_mage"], 3)
	var u: Dictionary = (duel.side(0)["hand"] as Array)[0]
	check(int(u["hp"]) == int(CC.get_card("c_tank@2")["hp"]) + 2 and int(u["max_hp"]) == int(u["hp"]), "synergie appliquée en duel")
