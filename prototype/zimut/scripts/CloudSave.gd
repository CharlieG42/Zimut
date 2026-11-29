class_name CloudSave
extends Node
## CloudSave.gd — Sauvegarde et restauration des parties sur Google Drive (V49).
##
## Connexion : flux OAuth « appareils à saisie limitée » (device flow). Pas de module Android
## natif ni d'empreinte SHA-1 : la première fois, le jeu affiche un code et ouvre
## google.com/device ; le joueur valide avec son compte Google, puis le jeton de
## rafraîchissement est gardé (user://cloud_token.json) et les sauvegardes suivantes sont directes.
##
## Stockage (V51) : portée drive.file — Google refuse drive.appdata pour la connexion par code
## (« Invalid device flow scope »). L'app ne voit QUE les fichiers qu'elle a créés ; la sauvegarde
## est un fichier visible dans « Mon Drive » (zimut_backup.json), que le joueur ne doit pas supprimer.
## Un seul fichier « zimut_backup.json » : toutes les parties + les réglages.
##
## Identifiants OAuth (client « TV et appareils à saisie limitée ») : res://cloud_oauth.json,
## écrit par le workflow GitHub depuis les secrets (ZIMUT_GDRIVE_CLIENT_ID / _SECRET),
## ou user://cloud_oauth.json. Format : {"client_id": "…", "client_secret": "…"}.

signal status(text: String)
## Code à saisir sur verification_url (premier branchement uniquement).
signal user_code(code: String, url: String)

const SCOPE := "https://www.googleapis.com/auth/drive.file"
const DEVICE_URL := "https://oauth2.googleapis.com/device/code"
const TOKEN_URL := "https://oauth2.googleapis.com/token"
const FILES_URL := "https://www.googleapis.com/drive/v3/files"
const UPLOAD_URL := "https://www.googleapis.com/upload/drive/v3/files"
const BACKUP_NAME := "zimut_backup.json"
const TOKEN_PATH := "user://cloud_token.json"
const FORMAT := "zimut-cloud-1"

var _cancel: bool = false
var _token: Dictionary = {}
## Dernier conflit détecté par backup() : {unix, device} de la sauvegarde Cloud plus récente.
var last_conflict: Dictionary = {}


# ═══════════════════════════════════════════════════════════════════════════
#  Appareil / dates (sécurités V49)
# ═══════════════════════════════════════════════════════════════════════════

static func device_id() -> String:
	var id: String = OS.get_unique_id()
	return id if id != "" else OS.get_model_name()


static func device_name() -> String:
	var n: String = OS.get_model_name()
	return n if n != "" and n != "GenericDevice" else OS.get_name()


## Date (heure Unix) de la partie la plus récemment enregistrée sur cet appareil (0 si aucune).
static func local_newest_unix() -> int:
	var best: int = 0
	for slot: int in range(ProgressionManager.MAX_SAVES):
		var path: String = "%s/partie_%d.json" % [ProgressionManager.SAVE_DIR, slot]
		if FileAccess.file_exists(path):
			best = maxi(best, int(FileAccess.get_modified_time(path)))
	return best


## « 24/10/2026 à 22:53 » en heure locale.
static func fmt_unix(unix: int) -> String:
	if unix <= 0:
		return "?"
	var bias: int = int(Time.get_time_zone_from_system().get("bias", 0))
	var d: Dictionary = Time.get_datetime_dict_from_unix_time(unix + bias * 60)
	return "%02d/%02d/%04d à %02d:%02d" % [d["day"], d["month"], d["year"], d["hour"], d["minute"]]


## Sauvegarde Cloud automatique (fin de combat) : silencieuse, jamais de demande de code,
## et jamais d'écrasement d'une sauvegarde plus récente faite sur un autre appareil.
static func auto_enabled(tree: SceneTree) -> bool:
	var gs: Node = tree.root.get_node_or_null("GameSettings")
	return gs != null and bool(gs.get("cloud_auto")) and is_configured() and is_linked()


## Retourne "" (option désactivée ou pas reliée), "ok", "conflict" ou "fail".
static var last_status: String = ""   ## dernier message d'état du Cloud (pour afficher la vraie cause d'un échec)

static func auto_backup(tree: SceneTree, from: String = "fin de combat") -> String:
	if not auto_enabled(tree):
		return ""
	var node := CloudSave.new()
	node.name = "CloudAutoBackup"
	node.source = from
	tree.root.add_child(node)
	last_status = ""
	node.status.connect(func(t: String) -> void: last_status = t)
	var r: String = await node.backup(false, false)
	node.queue_free()
	return r


## V460 : contrôle au démarrage — une sauvegarde Drive plus récente que les parties de cet appareil ?
## Une seule fois par lancement, seulement si le Cloud est relié ET l'option Auto activée.
## Silencieux hors connexion / jeton expiré (jamais de demande de code, ne bloque jamais le jeu).
## Retourne {} (rien à signaler) ou {unix, device, local}.
static var startup_done: bool = false

static func startup_check(tree: SceneTree) -> Dictionary:
	if startup_done or not auto_enabled(tree):
		return {}
	startup_done = true
	var node := CloudSave.new()
	node.name = "CloudStartupCheck"
	tree.root.add_child(node)
	var res: Dictionary = {}
	var token: String = await node.access_token(false)
	if token != "":
		var found: Dictionary = await node._find_file(token)
		if not found.has("error") and found.has("id"):
			var cu: int = int(String((found.get("appProperties", {}) as Dictionary).get("unix", "0")))
			var lu: int = local_newest_unix()
			if cu > lu + 60:
				res = {"unix": cu, "device": String((found.get("appProperties", {}) as Dictionary).get("device", "un autre appareil")), "local": lu}
	node.queue_free()
	return res


## Fenêtre « Sauvegarde plus récente sur le Cloud : Restaurer / Ignorer ».
static func startup_popup(tree: SceneTree, info: Dictionary) -> Control:
	var overlay := ColorRect.new()
	overlay.name = "CloudStartupPopup"
	overlay.color = Color(0, 0, 0, 0.7)
	overlay.set_anchors_preset(Control.PRESET_FULL_RECT)
	overlay.mouse_filter = Control.MOUSE_FILTER_STOP
	overlay.z_index = 500
	var center := CenterContainer.new()
	center.set_anchors_preset(Control.PRESET_FULL_RECT)
	overlay.add_child(center)
	var panel := PanelContainer.new()
	var sb := StyleBoxFlat.new()
	sb.bg_color = Color(0.91, 0.87, 0.74)
	sb.border_color = Color(0.72, 0.56, 0.20)
	sb.set_border_width_all(5)
	sb.set_corner_radius_all(18)
	sb.set_content_margin_all(30)
	panel.add_theme_stylebox_override("panel", sb)
	center.add_child(panel)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 18)
	v.custom_minimum_size = Vector2(900, 0)
	panel.add_child(v)
	var ink := Color(0.22, 0.15, 0.06)
	var t := Label.new()
	t.text = "☁ Sauvegarde plus récente sur le Cloud"
	t.add_theme_font_size_override("font_size", 36)
	t.add_theme_color_override("font_color", ink)
	t.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	v.add_child(t)
	var loc: int = int(info.get("local", 0))
	var msg := Label.new()
	msg.text = "Google Drive contient une sauvegarde du %s (envoyée depuis : %s), plus récente que les parties de cet appareil (%s).\n\nRestaurer remplace les parties de cet appareil par celles du Cloud." % [
		fmt_unix(int(info.get("unix", 0))), String(info.get("device", "un autre appareil")),
		("dernière partie le %s" % fmt_unix(loc)) if loc > 0 else "aucune partie enregistrée"]
	msg.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	msg.add_theme_font_size_override("font_size", 25)
	msg.add_theme_color_override("font_color", ink)
	v.add_child(msg)
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 20)
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	v.add_child(row)
	var ok: Button = UiKit.btn("Restaurer", Color(0.40, 0.75, 0.45), 28, Vector2(300, 72))
	var no: Button = UiKit.btn("Ignorer", Color(0.6, 0.62, 0.72), 28, Vector2(300, 72))
	row.add_child(ok)
	row.add_child(no)
	no.pressed.connect(func() -> void: overlay.queue_free())
	ok.pressed.connect(func() -> void:
		ok.disabled = true
		no.disabled = true
		msg.text = "Restauration en cours…"
		var node := CloudSave.new()
		tree.root.add_child(node)
		var bundle: Dictionary = await node.fetch()
		node.queue_free()
		if bundle.is_empty():
			msg.text = "Restauration impossible (hors connexion ?). Tes parties n'ont pas été modifiées."
			no.text = "Fermer"
			no.disabled = false
			return
		var n: int = apply_bundle(bundle)
		GameManager.active_save = {}
		GameManager.active_slot = -1
		msg.text = ("✓ %d partie(s) restaurée(s) depuis Google Drive." % n) if n >= 0 else "Sauvegarde Cloud illisible : rien n'a changé."
		no.text = "Continuer"
		no.disabled = false)
	return overlay


# ═══════════════════════════════════════════════════════════════════════════
#  Configuration / jeton
# ═══════════════════════════════════════════════════════════════════════════

static func oauth_config() -> Dictionary:
	for path: String in ["user://cloud_oauth.json", "res://cloud_oauth.json"]:
		if FileAccess.file_exists(path):
			var d: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
			if d is Dictionary and String((d as Dictionary).get("client_id", "")).strip_edges() != "":
				# Espaces / retours à la ligne collés avec les secrets : Google répondrait 400.
				return {"client_id": String(d["client_id"]).strip_edges(),
					"client_secret": String((d as Dictionary).get("client_secret", "")).strip_edges()}
	return {}


static func is_configured() -> bool:
	return not oauth_config().is_empty()


static func is_linked() -> bool:
	if not FileAccess.file_exists(TOKEN_PATH):
		return false
	var d: Variant = JSON.parse_string(FileAccess.get_file_as_string(TOKEN_PATH))
	return d is Dictionary and String((d as Dictionary).get("refresh_token", "")) != ""


## Oublie le compte Google (le prochain envoi redemandera le code).
static func unlink() -> void:
	if FileAccess.file_exists(TOKEN_PATH):
		DirAccess.remove_absolute(ProjectSettings.globalize_path(TOKEN_PATH))


func cancel() -> void:
	_cancel = true


func _load_token() -> void:
	_token = {}
	if FileAccess.file_exists(TOKEN_PATH):
		var d: Variant = JSON.parse_string(FileAccess.get_file_as_string(TOKEN_PATH))
		if d is Dictionary:
			_token = d


func _save_token() -> void:
	var f := FileAccess.open(TOKEN_PATH, FileAccess.WRITE)
	if f != null:
		f.store_string(JSON.stringify(_token))
		f.close()


static func _form(fields: Dictionary) -> String:
	var parts: PackedStringArray = []
	for k in fields.keys():
		parts.append("%s=%s" % [String(k).uri_encode(), String(fields[k]).uri_encode()])
	return "&".join(parts)


func _http(url: String, headers: PackedStringArray, method: int, body: Variant = "") -> Dictionary:
	var h := HTTPRequest.new()
	h.timeout = 40.0
	add_child(h)
	var err: int
	if body is PackedByteArray:
		err = h.request_raw(url, headers, method, body)
	else:
		err = h.request(url, headers, method, String(body))
	if err != OK:
		h.queue_free()
		return {"ok": false, "code": 0, "text": "", "json": {}}
	var r: Array = await h.request_completed
	h.queue_free()
	var text: String = (r[3] as PackedByteArray).get_string_from_utf8()
	var js: Variant = JSON.parse_string(text) if text.begins_with("{") else null
	return {"ok": int(r[0]) == HTTPRequest.RESULT_SUCCESS and int(r[1]) >= 200 and int(r[1]) < 300,
		"code": int(r[1]), "text": text, "json": js if js is Dictionary else {}, "net": int(r[0])}


## Jeton d'accès valide ("" si échec). Lance la connexion par code au premier usage.
func access_token(interactive: bool = true) -> String:
	var cfg: Dictionary = oauth_config()
	if cfg.is_empty():
		status.emit("Cloud non configuré : identifiants Google absents de cette version du jeu.")
		return ""
	_load_token()
	var now: float = Time.get_unix_time_from_system()
	if String(_token.get("access_token", "")) != "" and float(_token.get("expires_at", 0.0)) > now + 60.0:
		return String(_token["access_token"])
	if String(_token.get("refresh_token", "")) != "":
		status.emit("Connexion à Google Drive…")
		var r: Dictionary = await _http(TOKEN_URL, PackedStringArray(["Content-Type: application/x-www-form-urlencoded"]),
			HTTPClient.METHOD_POST, _form({"client_id": cfg["client_id"], "client_secret": cfg.get("client_secret", ""),
				"refresh_token": _token["refresh_token"], "grant_type": "refresh_token"}))
		if r["ok"]:
			_token["access_token"] = String(r["json"].get("access_token", ""))
			_token["expires_at"] = now + float(r["json"].get("expires_in", 3000))
			_save_token()
			return String(_token["access_token"])
		if int(r["code"]) == 0:
			status.emit("Pas de connexion Internet.")
			return ""
		if int(r["code"]) >= 500:
			status.emit("Google Drive ne répond pas (erreur %d) : réessaie plus tard." % int(r["code"]))
			return ""
		# Jeton révoqué ou expiré (400 invalid_grant / 401)
		if not interactive:
			# V448 : en mode silencieux on NE débranche PAS le compte (avant, l'envoi automatique se coupait
			# définitivement et sans message dès que Google expirait le jeton) : on explique quoi faire.
			status.emit("Connexion Google expirée : reconnecte-toi dans Réglages → Sauvegarde.")
			return ""
		unlink()
		_token = {}
	if not interactive:
		return ""
	return await _device_login(cfg)


## Erreur Google lisible : code HTTP + raison (« invalid_client », « invalid_scope »…) et aide.
static func _google_error(r: Dictionary) -> String:
	var j: Dictionary = r.get("json", {})
	var e: String = String(j.get("error", ""))
	var d: String = String(j.get("error_description", ""))
	var hint: String = ""
	match e:
		"invalid_client", "unauthorized_client":
			hint = " — vérifie que l'ID client est de type « TV et appareils à entrée limitée » et que les secrets GitHub sont exacts"
		"invalid_scope":
			hint = " — ajoute la portée drive.file dans « Accès aux données »"
		"access_denied":
			hint = " — ton compte doit figurer dans les utilisateurs test"
	return "erreur %d%s%s%s" % [int(r["code"]), (" : " + e) if e != "" else "", (" (" + d + ")") if d != "" else "", hint]


func _device_login(cfg: Dictionary) -> String:
	_cancel = false
	status.emit("Demande d'un code de connexion Google…")
	var r: Dictionary = await _http(DEVICE_URL, PackedStringArray(["Content-Type: application/x-www-form-urlencoded"]),
		HTTPClient.METHOD_POST, _form({"client_id": cfg["client_id"], "scope": SCOPE}))
	if not r["ok"]:
		status.emit("Impossible de joindre Google (%s)." % ("hors ligne" if int(r["code"]) == 0 else _google_error(r)))
		return ""
	var j: Dictionary = r["json"]
	var device_code: String = String(j.get("device_code", ""))
	var url: String = String(j.get("verification_url", j.get("verification_uri", "https://www.google.com/device")))
	var interval: float = maxf(2.0, float(j.get("interval", 5)))
	var deadline: float = Time.get_unix_time_from_system() + float(j.get("expires_in", 1800))
	user_code.emit(String(j.get("user_code", "")), url)
	status.emit("En attente de ta validation sur Google…")
	while Time.get_unix_time_from_system() < deadline:
		await get_tree().create_timer(interval).timeout
		if _cancel:
			status.emit("Connexion annulée.")
			return ""
		var p: Dictionary = await _http(TOKEN_URL, PackedStringArray(["Content-Type: application/x-www-form-urlencoded"]),
			HTTPClient.METHOD_POST, _form({"client_id": cfg["client_id"], "client_secret": cfg.get("client_secret", ""),
				"device_code": device_code, "grant_type": "urn:ietf:params:oauth:grant-type:device_code"}))
		if p["ok"]:
			var now: float = Time.get_unix_time_from_system()
			_token = {"access_token": String(p["json"].get("access_token", "")),
				"refresh_token": String(p["json"].get("refresh_token", "")),
				"expires_at": now + float(p["json"].get("expires_in", 3000))}
			_save_token()
			status.emit("Compte Google relié !")
			return String(_token["access_token"])
		var e: String = String(p["json"].get("error", ""))
		if e == "authorization_pending":
			continue
		if e == "slow_down":
			interval += 5.0
			continue
		status.emit("Connexion refusée." if e == "access_denied" else "Connexion impossible (%s)." % _google_error(p))
		return ""
	status.emit("Le code a expiré : réessaie.")
	return ""


# ═══════════════════════════════════════════════════════════════════════════
#  Contenu de la sauvegarde
# ═══════════════════════════════════════════════════════════════════════════

## Toutes les parties + réglages, prêts à être envoyés.
static func build_bundle() -> Dictionary:
	var saves: Dictionary = {}
	for slot: int in range(ProgressionManager.MAX_SAVES):
		if ProgressionManager.save_exists(slot):
			var d: Dictionary = ProgressionManager.load_save(slot)
			if not d.is_empty():
				saves[str(slot)] = d
	var settings: Variant = null
	if FileAccess.file_exists(GameSettings.SETTINGS_PATH):
		settings = JSON.parse_string(FileAccess.get_file_as_string(GameSettings.SETTINGS_PATH))
	return {"format": FORMAT, "date": Time.get_datetime_string_from_system(),
		"unix": int(Time.get_unix_time_from_system()), "device_id": device_id(), "device": device_name(),
		"version": str(ProjectSettings.get_setting("application/config/version", "")),
		"saves": saves, "settings": settings}


## Résumé lisible d'une sauvegarde Cloud.
static func describe(bundle: Dictionary) -> String:
	var names: PackedStringArray = []
	for k in (bundle.get("saves", {}) as Dictionary).keys():
		names.append(String(bundle["saves"][k].get("name", "Partie %d" % (int(k) + 1))))
	var date: String = fmt_unix(int(bundle["unix"])) if bundle.has("unix") else String(bundle.get("date", "?")).replace("T", " à ")
	if String(bundle.get("device", "")) != "":
		date += " (%s)" % String(bundle["device"])
	return "Sauvegarde du %s : %d partie(s)%s" % [date, names.size(), (" — " + ", ".join(names)) if not names.is_empty() else ""]


## Écrit les parties d'une sauvegarde Cloud sur l'appareil (remplace les emplacements
## concernés ; les autres emplacements locaux sont supprimés pour retrouver l'état sauvegardé).
static func apply_bundle(bundle: Dictionary) -> int:
	if String(bundle.get("format", "")) != FORMAT:
		return -1
	var saves: Dictionary = bundle.get("saves", {})
	var n: int = 0
	for slot: int in range(ProgressionManager.MAX_SAVES):
		var key: String = str(slot)
		if saves.has(key) and saves[key] is Dictionary:
			var d: Dictionary = (saves[key] as Dictionary).duplicate(true)
			ProgressionManager.ensure_roster(d)
			ProgressionManager.ensure_playtime(d)
			if ProgressionManager.write_save(slot, d):
				n += 1
		elif ProgressionManager.save_exists(slot):
			ProgressionManager.delete_save(slot)
	var st: Variant = bundle.get("settings", null)
	if st is Dictionary:
		var f := FileAccess.open(GameSettings.SETTINGS_PATH, FileAccess.WRITE)
		if f != null:
			f.store_string(JSON.stringify(st, "\t"))
			f.close()
		if GameSettings.has_method("load_settings"):
			GameSettings.call("load_settings")
	return n


# ═══════════════════════════════════════════════════════════════════════════
#  Drive
# ═══════════════════════════════════════════════════════════════════════════

func _find_file(token: String) -> Dictionary:
	var q: String = ("name='%s' and trashed=false" % BACKUP_NAME).uri_encode()
	var r: Dictionary = await _http("%s?spaces=drive&orderBy=modifiedTime%%20desc&q=%s&fields=files(id,modifiedTime,appProperties)" % [FILES_URL, q],
		PackedStringArray(["Authorization: Bearer " + token]), HTTPClient.METHOD_GET)
	if not r["ok"]:
		return {"error": int(r["code"])}
	var files: Array = r["json"].get("files", [])
	return files[0] if not files.is_empty() else {}


## Envoie toutes les parties sur Drive. Retourne "ok", "conflict" (une sauvegarde plus récente
## faite sur un autre appareil existe : voir last_conflict, relancer avec force = true) ou "fail".
## V451 : dernier envoi Cloud (date, résultat, d'où il est parti, motif), relu dans Réglages > Sauvegarde.
const LAST_PATH := "user://cloud_last.json"
var _last_msg: String = ""
var source: String = "manuel"   ## origine de l'envoi : « manuel », « fin de combat », « fin de duel de Cartes »…

static func last_attempt() -> Dictionary:
	if not FileAccess.file_exists(LAST_PATH):
		return {}
	var d: Variant = JSON.parse_string(FileAccess.get_file_as_string(LAST_PATH))
	return d if d is Dictionary else {}


func backup(force: bool = false, interactive: bool = true) -> String:
	_last_msg = ""
	var keep := func(t: String) -> void: _last_msg = t
	status.connect(keep)
	var r: String = await _backup_run(force, interactive)
	if status.is_connected(keep):
		status.disconnect(keep)
	var f := FileAccess.open(LAST_PATH, FileAccess.WRITE)
	if f != null:
		f.store_string(JSON.stringify({"unix": int(Time.get_unix_time_from_system()), "result": r, "source": source, "message": _last_msg}))
		f.close()
	return r


func _backup_run(force: bool, interactive: bool) -> String:
	var token: String = await access_token(interactive)
	if token == "":
		return "fail"
	status.emit("Envoi des parties sur Google Drive…")
	var found: Dictionary = await _find_file(token)
	if found.has("error"):
		status.emit("Drive inaccessible (erreur %d)." % int(found["error"]))
		return "fail"
	var props: Dictionary = found.get("appProperties", {})
	var cloud_unix: int = int(props.get("unix", "0"))
	last_conflict = {}
	if not force and String(props.get("device_id", "")) != "" and String(props.get("device_id", "")) != device_id() \
			and cloud_unix > local_newest_unix() + 60:
		last_conflict = {"unix": cloud_unix, "device": String(props.get("device", "un autre appareil"))}
		status.emit("La sauvegarde Cloud est plus récente que tes parties sur cet appareil : rien n'a été envoyé.")
		return "conflict"
	var bundle: Dictionary = build_bundle()
	var content: String = JSON.stringify(bundle)
	var meta_d: Dictionary = {"name": BACKUP_NAME, "mimeType": "application/json",
		"appProperties": {"unix": str(bundle["unix"]), "device_id": device_id(), "device": device_name()}}
	var url: String
	var method: int
	if found.has("id"):
		url = "%s/%s?uploadType=multipart" % [UPLOAD_URL, String(found["id"])]
		method = HTTPClient.METHOD_PATCH
	else:
		meta_d["description"] = "Sauvegarde du jeu Zimut (ne pas supprimer : sert à la restauration Cloud)."
		url = "%s?uploadType=multipart" % UPLOAD_URL
		method = HTTPClient.METHOD_POST
	var boundary: String = "zimut_%d" % (Time.get_ticks_usec() % 1000000007)
	var body: String = "--%s\r\nContent-Type: application/json; charset=UTF-8\r\n\r\n%s\r\n--%s\r\nContent-Type: application/json\r\n\r\n%s\r\n--%s--\r\n" % [boundary, JSON.stringify(meta_d), boundary, content, boundary]
	var r: Dictionary = await _http(url, PackedStringArray(["Authorization: Bearer " + token,
		"Content-Type: multipart/related; boundary=" + boundary]), method, body.to_utf8_buffer())
	if r["ok"]:
		status.emit("✓ Parties sauvegardées sur Google Drive (%s)." % fmt_unix(int(bundle["unix"])))
		return "ok"
	status.emit("Échec de l'envoi (erreur %d)." % int(r["code"]))
	return "fail"


## Télécharge la sauvegarde Cloud (sans l'appliquer). {} si absente ou erreur.
func fetch() -> Dictionary:
	var token: String = await access_token()
	if token == "":
		return {}
	status.emit("Recherche de ta sauvegarde sur Google Drive…")
	var found: Dictionary = await _find_file(token)
	if found.has("error"):
		status.emit("Drive inaccessible (erreur %d)." % int(found["error"]))
		return {}
	if not found.has("id"):
		status.emit("Aucune sauvegarde Cloud pour ce compte Google.")
		return {}
	var r: Dictionary = await _http("%s/%s?alt=media" % [FILES_URL, String(found["id"])],
		PackedStringArray(["Authorization: Bearer " + token]), HTTPClient.METHOD_GET)
	if not r["ok"] or (r["json"] as Dictionary).is_empty():
		status.emit("Téléchargement impossible (erreur %d)." % int(r["code"]))
		return {}
	status.emit(describe(r["json"]))
	return r["json"]
