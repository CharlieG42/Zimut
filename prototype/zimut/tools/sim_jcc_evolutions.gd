extends SceneTree
## Équilibrage fusion / fortification (§25 et §29 de MODE_CARTES_TACTIQUE.md) : duels IA contre IA, graines appariées.
## godot --headless --path . -s tools/sim_jcc_evolutions.gd -- synergie|evolution|fort [graines] [nations,séparées]
## « écart » = points de victoire gagnés par la variante face à sa référence (même deck, mêmes graines).
const DD := preload("res://scripts/JccDuel.gd")
const CO := preload("res://scripts/JccCollection.gd")
const CC := preload("res://scripts/JccCards.gd")
var seeds: int = 8


func _play(d0: Array, d1: Array, seed_i: int, synergy: bool) -> int:
	var sim = DD.new()
	sim.synergies_enabled = synergy
	sim.setup(d0, d1, seed_i)
	var guard: int = 0
	while not sim.is_over() and guard < 300:
		guard += 1
		var who: int = sim.current
		var steps: int = 0
		while steps < 40:
			steps += 1
			if String(sim.ai_step(who)["type"]) == "end":
				break
		if not sim.is_over():
			sim.end_turn(who)
	return sim.winner


## % de victoires du deck contre les 14 adversaires, en commençant ou non.
func _rate(deck: Array, synergy: bool = true) -> float:
	var wins: int = 0
	var games: int = 0
	for o: int in CO.total_opponents():
		var foe: Array = CO.parse_deck(String(CO.opponent(o)["deck"]))
		for i: int in seeds:
			wins += 1 if _play(deck, foe, 4000 + i * 31 + o, synergy) == 0 else 0
			wins += 1 if _play(foe, deck, 9000 + i * 31 + o, synergy) == 1 else 0
			games += 2
	return 100.0 * wins / games


func _creatures_of(nation: String) -> Array:
	var out: Array = []
	for id: String in CC.collectible_ids():
		var c: Dictionary = CC.get_card(id)
		if String(c["type"]) == "Creature" and String(c["nation"]) == nation and String(c["rarity"]) != "L":
			out.append(id)
	return out


## Deck de départ dont les premières cases sont remplacées par `cards`.
func _deck_with(cards: Array) -> Array:
	var d: Array = CO.starter_deck()
	for i: int in cards.size():
		d[i] = cards[i]
	return d


func _synergy() -> void:
	for n: String in CC.SYNERGIES:
		var ids: Array = _creatures_of(n)
		for count: int in CC.SYNERGY_TIERS:
			var cards: Array = []
			for i: int in count:
				cards.append(String(ids[(i / 2) % ids.size()]) + "@2")
			var d: Array = _deck_with(cards)
			var base: float = _rate(d, false)
			print("synergie %-10s %d : réf %5.1f %%  écart %+5.1f" % [n, count, base, _rate(d, true) - base])


func _evolution() -> void:
	var sd: Array = CO.starter_deck()
	print("référence niveau 1 : %.1f %%" % _rate(sd))
	for kind: String in ["Creature", "Sort"]:
		for lvl: int in [3, 5]:
			var res: Array = []
			for p: String in ["a", "b"]:
				var d: Array = []
				for id: Variant in sd:
					if String(CC.get_card(String(id))["type"]) == kind:
						var paths: String = p if lvl == 3 else "a" + p
						d.append(CC.key_of(String(id), lvl, "", paths))
					else:
						d.append(id)
				res.append(_rate(d, false))
			print("évolution %-8s niv. %d : a %.1f %%  b %.1f %%  (b − a %+.1f)" % [kind, lvl, res[0], res[1], res[1] - res[0]])


func _fort() -> void:
	var only: PackedStringArray = OS.get_cmdline_user_args()
	for n: String in CC.NATION_FORTS:
		if only.size() > 2 and not only[2].split(",").has(n):
			continue
		var ids: Array = _creatures_of(n).slice(0, 3)
		var codes: Array = CC.NATION_FORTS[n]
		var sums: Dictionary = {}
		for id: String in ids:
			var base: float = _rate(_deck_with([id, id, id, id]))
			var two: String = ""
			for code: String in codes:
				if bool(CC.FORTS[code].get("apex", false)):
					continue
				if two.length() < 2 and not (CC.get_card(id)["keywords"] as Array).has(String(CC.FORTS[code].get("kw", ""))):
					two += code
				var k: String = "%s~%s" % [id, code]
				sums[code] = float(sums.get(code, 0.0)) + _rate(_deck_with([k, k, k, k])) - base
			var pair: String = "%s~%s" % [id, two]
			var apex: String = "%s~%s%s" % [id, String(codes[codes.size() - 1]), two]
			sums["apex"] = float(sums.get("apex", 0.0)) + _rate(_deck_with([apex, apex, apex, apex])) - _rate(_deck_with([pair, pair, pair, pair]))
		var parts: Array = []
		for c: String in sums:
			var label: String = "apogée" if c == "apex" else CC.fort_name(c)
			parts.append("%s %+.1f" % [label, float(sums[c]) / ids.size()])
		print("fort %-10s %s" % [n if n != "" else "(sans)", " | ".join(PackedStringArray(parts))])


func _initialize() -> void:
	var args: PackedStringArray = OS.get_cmdline_user_args()
	var what: String = args[0] if args.size() > 0 else "evolution"
	if args.size() > 1:
		seeds = int(args[1])
	match what:
		"synergie":
			_synergy()
		"evolution":
			_evolution()
		"fort":
			_fort()
	quit()
