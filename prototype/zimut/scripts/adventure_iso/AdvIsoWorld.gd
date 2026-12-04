class_name AdvIsoWorld
extends RefCounted
## AdvIsoWorld.gd — Monde du mode « Iso (bêta) » : la zone d'Aventure en vue isométrique façon Wakfu.
##
## Même terrain que les autres vues (AdventureTerrain : cases, obstacles, sentiers, vides), même repère
## (Adv3DWorld.CELL), mais rendu « peint » :
##   - sol : les tuiles isométriques 2:1 des combats (assets/sprites/tiles/<biome>_ground_XX.png), posées
##     à plat sur une grille 2 × 2 fois plus fine que les cases ; la caméra orthographique (lacet 45°,
##     tangage 30°) les fait apparaître exactement comme dans le mode Tactique ;
##   - décor : les sprites illustrés de la Sylve (assets/sprites/decor/sylve/) en cartes verticales
##     tournées vers la caméra (une MultiMesh par image : peu d'appels de dessin) ;
##   - pourtour : une forêt dense encadre la zone et comble les vides (plus d'île qui flotte).
## Les personnages (héros, PNJ, monstres) sont les vrais modèles 3D : voir AdvIsoActor.

const CAM_YAW := PI * 0.25           # caméra placée côté +x +z, regard vers -x -z
const SUB := 2                       # tuiles de sol par côté de case
const RING := 8                      # épaisseur (en cases) de la forêt autour de la zone
const TILE_INSET := 0.07             # rognage du losange : supprime le liseré sombre des tuiles
const DECOR_DIR := "res://assets/sprites/decor/sylve/"
const TILE_DIR := "res://assets/sprites/tiles/"

## Biome d'Aventure -> préfixe des tuiles de sol, et tuiles de sentier.
const TILESET := {
	"Forêt": ["forest", "marees"], "Brasier": ["brasier", "mountain"], "Brumes": ["brumes", "forest"],
	"Montagne": ["mountain", "desert"], "Vents": ["vents", "marees"], "Ombres": ["ombres", "mountain"],
	"Désert": ["desert", "marees"], "Marées": ["marees", "desert"], "Cristaux": ["cristaux", "mountain"],
	"Rouages": ["rouages", "mountain"], "Donjon": ["mountain", "ombres"],
}
## Poids des 6 variantes de tuile (la 1re, la plus neutre, domine).
const TILE_WEIGHTS: Array[float] = [5.0, 4.0, 2.0, 2.0, 2.0, 1.0]

## Familles de décor -> [image, largeur en mètres]. Le pied de l'image est posé sur le point.
const DECOR := {
	"tree": [["oak1", 3.3], ["oak2", 3.1], ["oak3", 3.0]],
	"pine": [["pine1", 2.2], ["pine2", 2.3], ["pine3", 2.4]],
	"rock": [["rock1", 2.4], ["rock2", 2.0], ["rock3", 1.9], ["rock4", 2.0], ["rock5", 1.8]],
	"bush": [["bush1", 2.1], ["bush_flowers", 1.6]],
	"stump": [["stump", 1.9]],
	"ruin": [["wall1", 2.0], ["wall2", 2.6], ["pillar2", 1.4], ["pillar1", 0.9], ["arch", 2.9], ["stairs", 2.3]],
	"log": [["log", 2.8]],
	"crystal": [["crystal", 1.6]],
	"flowers": [["flower_red", 0.9], ["flower_white", 0.85], ["flower_blue", 0.9], ["flower_purple", 1.0], ["flower_yellow", 1.1], ["flower_orange", 0.75]],
	"grass": [["grass1", 1.1], ["grass2", 1.0], ["grass3", 0.9], ["grass4", 1.1], ["grass5", 1.1], ["grass6", 0.8]],
	"mushrooms": [["mushroom1", 1.0], ["mushroom2", 1.0], ["mushroom_big", 1.5]],
}
## Clés d'obstacles d'AdventureTerrain (deux jeux selon le réglage « iso » de la Sylve) -> famille de décor.
const OBSTACLE_FAMILY := {
	"tree": "tree", "big_tree": "tree", "pine": "pine", "rock": "rock", "rock_snow": "rock", "hedge": "bush",
	"bush": "bush", "stump": "stump", "ruin": "ruin", "log": "log", "crystal": "crystal",
}
const GROUND_FAMILY := {"flowers": "flowers", "grass": "grass", "mushrooms": "mushrooms", "reeds": "grass"}

## Décor « peint » : texture découpée (alpha), sans lumière. Ce qui se trouve DEVANT le joueur (plus près de la
## caméra) et le recouvre à l'écran devient ajouré (trame), comme les arbres transparents de Wakfu.
const DECOR_SHADER := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_prepass_alpha;
uniform sampler2D tex : source_color, filter_linear_mipmap;
uniform vec3 focus = vec3(0.0, -1000.0, 0.0);   // position du joueur (monde) ; y très bas = pas de joueur
uniform float fade_radius = 1.5;                // rayon (m, plan de l'écran) de la zone ajourée
void fragment() {
	vec4 c = texture(tex, UV);
	if (c.a < 0.45) { discard; }
	if (focus.y > -500.0) {
		vec3 fv = (VIEW_MATRIX * vec4(focus + vec3(0.0, 1.0, 0.0), 1.0)).xyz;
		vec2 dd = VERTEX.xy - fv.xy;
		dd.y *= 0.75;
		if (VERTEX.z > fv.z + 1.0 && length(dd) < fade_radius) {
			ivec2 p = ivec2(FRAGCOORD.xy) % 2;
			if (p.x + p.y != 1) { discard; }
			c.rgb = mix(c.rgb, vec3(0.75, 0.85, 0.70), 0.15);
		}
	}
	ALBEDO = c.rgb;
}
"""

static var _tex_cache: Dictionary = {}
## Matériaux de décor de la zone en cours (mis à jour chaque image par set_focus).
static var decor_materials: Array[ShaderMaterial] = []
static var _decor_shader: Shader = null


## Racine 3D de la zone : sol peint + décor. Le terrain est celui d'AdventureTerrain.
static func build(zone_id: String) -> Node3D:
	Adv3DWorld.set_relief(zone_id, false)
	var t: Dictionary = AdventureTerrain.zone_terrain(zone_id)
	decor_materials.clear()
	var root := Node3D.new()
	root.name = "IsoWorld"
	var rng := RandomNumberGenerator.new()
	rng.seed = absi(zone_id.hash()) + 77031
	root.add_child(_build_ground(t, rng))
	root.add_child(_build_decor(t, rng))
	return root


## Position du joueur pour l'ajourage du décor qui le masque (à appeler chaque image).
static func set_focus(p: Vector3) -> void:
	for m: ShaderMaterial in decor_materials:
		m.set_shader_parameter("focus", p)


## Appartient-on à la zone jouable (case dans la grille et pas un vide) ?
static func in_zone(t: Dictionary, c: Vector2i) -> bool:
	var size: Vector2i = t["size"]
	return c.x >= 0 and c.y >= 0 and c.x < size.x and c.y < size.y and not (t["voids"] as Dictionary).has(c)


# ═══════════════════════════════════════════════════════════════════════
#  Sol : tuiles isométriques des combats posées à plat
# ═══════════════════════════════════════════════════════════════════════

## Une seule maille pour tout le sol : un atlas (6 tuiles de biome + 3 de sentier) et, par sous-case, un
## carré dont les coins reçoivent les 4 sommets du losange de la tuile (application affine exacte).
static func _build_ground(t: Dictionary, rng: RandomNumberGenerator) -> MeshInstance3D:
	var biome: String = String(t["biome"])
	var ts: Array = TILESET.get(biome, TILESET["Forêt"])
	var names: Array[String] = []
	for k: int in range(1, 7):
		names.append("%s_ground_%02d" % [ts[0], k])
	for k2: int in range(1, 4):
		names.append("%s_ground_%02d" % [ts[1], k2])
	var atlas_info: Dictionary = _ground_atlas(names)
	var cols: int = int(atlas_info["cols"])
	var rows: int = int(atlas_info["rows"])
	var size: Vector2i = t["size"]
	var paths: Dictionary = t["paths"]
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	st.set_normal(Vector3.UP)
	var step: float = Adv3DWorld.CELL / float(SUB)
	for cy: int in range(-RING, size.y + RING):
		for cx: int in range(-RING, size.x + RING):
			var c := Vector2i(cx, cy)
			var on_path: bool = paths.has(c)
			for sy: int in range(SUB):
				for sx: int in range(SUB):
					var idx: int = 6 + rng.randi_range(0, 2) if on_path else _weighted(rng)
					var col: int = idx % cols
					var row: int = idx / cols
					var x0: float = float(cx) * Adv3DWorld.CELL + float(sx) * step
					var z0: float = float(cy) * Adv3DWorld.CELL + float(sy) * step
					_tile_quad(st, x0, z0, step, col, row, cols, rows)
	var mesh: ArrayMesh = st.commit()
	var mat := StandardMaterial3D.new()
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.albedo_texture = atlas_info["tex"]
	mat.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	mat.albedo_color = Color(1.0, 1.0, 1.0)
	var mi := MeshInstance3D.new()
	mi.name = "Ground"
	mi.mesh = mesh
	mi.material_override = mat
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return mi


static func _weighted(rng: RandomNumberGenerator) -> int:
	var total: float = 0.0
	for w: float in TILE_WEIGHTS:
		total += w
	var r: float = rng.randf() * total
	for i: int in range(TILE_WEIGHTS.size()):
		r -= TILE_WEIGHTS[i]
		if r <= 0.0:
			return i
	return 0


## Carré [x0, x0+s] × [z0, z0+s] : coin (x0, z0) = sommet haut du losange (le plus loin de la caméra),
## (x0+s, z0) = droite, (x0+s, z0+s) = bas, (x0, z0+s) = gauche.
static func _tile_quad(st: SurfaceTool, x0: float, z0: float, s: float, col: int, row: int, cols: int, rows: int) -> void:
	var cw: float = 1.0 / float(cols)
	var ch: float = 1.0 / float(rows)
	var cu: float = (float(col) + 0.5) * cw
	var cv: float = (float(row) + 0.5) * ch
	var k: float = 0.5 - TILE_INSET * 0.5
	var uv_top := Vector2(cu, cv - ch * k)
	var uv_right := Vector2(cu + cw * k, cv)
	var uv_bottom := Vector2(cu, cv + ch * k)
	var uv_left := Vector2(cu - cw * k, cv)
	var p_top := Vector3(x0, 0.0, z0)
	var p_right := Vector3(x0 + s, 0.0, z0)
	var p_bottom := Vector3(x0 + s, 0.0, z0 + s)
	var p_left := Vector3(x0, 0.0, z0 + s)
	for pair: Array in [[p_top, uv_top], [p_right, uv_right], [p_bottom, uv_bottom],
			[p_top, uv_top], [p_bottom, uv_bottom], [p_left, uv_left]]:
		st.set_uv(pair[1])
		st.add_vertex(pair[0])


## Atlas des tuiles (cases de 256 × 128) avec mipmaps. Une tuile absente laisse sa case vert sombre.
static func _ground_atlas(names: Array[String]) -> Dictionary:
	var key: String = ",".join(names)
	if _tex_cache.has(key):
		return _tex_cache[key]
	var cols: int = 4
	var rows: int = int(ceil(float(names.size()) / float(cols)))
	var tw: int = 256
	var th: int = 128
	var atlas := Image.create(cols * tw, rows * th, false, Image.FORMAT_RGBA8)
	atlas.fill(Color(0.24, 0.36, 0.17))
	for i: int in range(names.size()):
		var img: Image = _image(TILE_DIR + names[i] + ".png")
		if img == null:
			continue
		if img.get_width() != tw or img.get_height() != th:
			img.resize(tw, th, Image.INTERPOLATE_LANCZOS)
		atlas.blend_rect(img, Rect2i(0, 0, tw, th), Vector2i((i % cols) * tw, (i / cols) * th))
	atlas.generate_mipmaps()
	var out: Dictionary = {"tex": ImageTexture.create_from_image(atlas), "cols": cols, "rows": rows}
	_tex_cache[key] = out
	return out


## Image RGBA8 d'une ressource (décompressée au besoin) ; null si absente.
static func _image(path: String) -> Image:
	if not ResourceLoader.exists(path):
		return null
	var tex: Texture2D = load(path) as Texture2D
	if tex == null:
		return null
	var img: Image = tex.get_image()
	if img == null:
		return null
	if img.is_compressed():
		img.decompress()
	if img.get_format() != Image.FORMAT_RGBA8:
		img.convert(Image.FORMAT_RGBA8)
	return img


# ═══════════════════════════════════════════════════════════════════════
#  Décor : sprites illustrés en cartes verticales (MultiMesh par image)
# ═══════════════════════════════════════════════════════════════════════

## Texture d'un sprite de décor, avec mipmaps (sinon scintillement une fois réduit par la caméra).
static func decor_texture(name: String) -> Texture2D:
	var key: String = "decor:" + name
	if _tex_cache.has(key):
		return _tex_cache[key]
	var img: Image = _image(DECOR_DIR + name + ".png")
	var tex: Texture2D = null
	if img != null:
		img.generate_mipmaps()
		tex = ImageTexture.create_from_image(img)
	_tex_cache[key] = tex
	return tex


## Liste des décors à poser : [famille, x, z, échelle] — obstacles du terrain, décor de sol, herbes
## semées, pourtour forestier. Séparé de la construction pour être testable sans rendu.
static func decor_list(t: Dictionary, rng: RandomNumberGenerator) -> Array:
	var out: Array = []
	var size: Vector2i = t["size"]
	var obstacles: Dictionary = t["obstacles"]
	var ground: Dictionary = t["decor"]
	var paths: Dictionary = t["paths"]
	var keep_clear: Dictionary = {}
	for p: Vector2i in (t["pois"] as Array):
		keep_clear[p] = true
	for g: Vector2i in (t["gates"] as Array):
		keep_clear[g] = true
	keep_clear[t["start"]] = true
	var cs: float = Adv3DWorld.CELL
	for cy: int in range(-RING, size.y + RING):
		for cx: int in range(-RING, size.x + RING):
			var c := Vector2i(cx, cy)
			var ctr := Vector2((float(cx) + 0.5) * cs, (float(cy) + 0.5) * cs)
			if not in_zone(t, c):
				# Pourtour et vides : forêt serrée (2 arbres par case, quelques rochers et buissons).
				for k: int in range(2):
					var fam: String = ["tree", "tree", "pine", "tree", "pine", "bush", "rock"][rng.randi_range(0, 6)]
					var j := Vector2(rng.randf_range(-0.9, 0.9), rng.randf_range(-0.9, 0.9))
					out.append([fam, ctr.x + j.x, ctr.y + j.y, rng.randf_range(0.9, 1.15)])
				continue
			if obstacles.has(c):
				var fam2: String = String(OBSTACLE_FAMILY.get(String(obstacles[c]), "tree"))
				out.append([fam2, ctr.x + rng.randf_range(-0.25, 0.25), ctr.y + rng.randf_range(-0.25, 0.25), rng.randf_range(0.92, 1.08)])
				# Les obstacles se garnissent d'un buisson ou d'une touffe à leur pied.
				if rng.randf() < 0.45:
					out.append([["grass", "flowers", "bush"][rng.randi_range(0, 2)], ctr.x + rng.randf_range(-1.1, 1.1), ctr.y + rng.randf_range(0.4, 1.1), rng.randf_range(0.7, 0.9)])
				continue
			if keep_clear.has(c):
				continue
			if ground.has(c):
				var fam3: String = String(GROUND_FAMILY.get(String(ground[c]), "grass"))
				out.append([fam3, ctr.x + rng.randf_range(-0.8, 0.8), ctr.y + rng.randf_range(-0.8, 0.8), rng.randf_range(0.85, 1.1)])
			# Semis d'herbes hors sentiers : densité « Wakfu » sans bloquer le passage.
			if not paths.has(c) and rng.randf() < 0.55:
				var n: int = rng.randi_range(1, 2)
				for k2: int in range(n):
					out.append([["grass", "grass", "flowers", "grass", "mushrooms"][rng.randi_range(0, 4)],
						ctr.x + rng.randf_range(-1.3, 1.3), ctr.y + rng.randf_range(-1.3, 1.3), rng.randf_range(0.6, 0.85)])
	return out


static func _build_decor(t: Dictionary, rng: RandomNumberGenerator) -> Node3D:
	var root := Node3D.new()
	root.name = "Decor"
	# image -> liste de Transform3D
	var groups: Dictionary = {}
	var shadows: Array = []
	for e: Array in decor_list(t, rng):
		var fam: String = String(e[0])
		var choices: Array = DECOR.get(fam, DECOR["grass"])
		var pick: Array = choices[rng.randi_range(0, choices.size() - 1)]
		var tex: Texture2D = decor_texture(String(pick[0]))
		if tex == null:
			continue
		var w: float = float(pick[1]) * float(e[3])
		var h: float = w * float(tex.get_height()) / float(tex.get_width())
		var flip: float = -1.0 if rng.randf() < 0.5 else 1.0
		var basis := Basis(Vector3.UP, CAM_YAW) * Basis.from_scale(Vector3(w * flip, h, 1.0))
		var key: String = String(pick[0])
		if not groups.has(key):
			groups[key] = []
		(groups[key] as Array).append(Transform3D(basis, Vector3(float(e[1]), 0.0, float(e[2]))))
		if not fam in ["grass", "flowers"]:
			shadows.append(Vector3(float(e[1]), float(e[2]), w * 0.42))
	for key2: String in groups.keys():
		var list: Array = groups[key2]
		var quad := QuadMesh.new()
		quad.size = Vector2(1.0, 1.0)
		quad.center_offset = Vector3(0.0, 0.5, 0.0)
		if _decor_shader == null:
			_decor_shader = Shader.new()
			_decor_shader.code = DECOR_SHADER
		var mat := ShaderMaterial.new()
		mat.shader = _decor_shader
		mat.set_shader_parameter("tex", decor_texture(key2))
		# les petites plantes ne masquent personne : pas d'ajourage
		mat.set_shader_parameter("fade_radius", 1.5 if not (key2.begins_with("grass") or key2.begins_with("flower")) else 0.0)
		decor_materials.append(mat)
		quad.material = mat
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.mesh = quad
		mm.instance_count = list.size()
		for i: int in range(list.size()):
			mm.set_instance_transform(i, list[i])
		var mmi := MultiMeshInstance3D.new()
		mmi.name = "D_" + key2
		mmi.multimesh = mm
		mmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		root.add_child(mmi)
	root.add_child(make_shadows(shadows))
	return root


## Ombres rondes au sol (x, z, rayon) : une MultiMesh de disques dégradés, juste au-dessus du sol.
static func make_shadows(list: Array) -> MultiMeshInstance3D:
	var quad := PlaneMesh.new()
	quad.size = Vector2(2.0, 2.0)
	var mat := StandardMaterial3D.new()
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mat.albedo_texture = shadow_texture()
	mat.albedo_color = Color(0.06, 0.10, 0.05, 0.55)
	mat.depth_draw_mode = BaseMaterial3D.DEPTH_DRAW_DISABLED
	quad.material = mat
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = quad
	mm.instance_count = list.size()
	for i: int in range(list.size()):
		var s: Vector3 = list[i]
		var b := Basis(Vector3.UP, CAM_YAW) * Basis.from_scale(Vector3(s.z * 1.25, 1.0, s.z * 0.7))
		mm.set_instance_transform(i, Transform3D(b, Vector3(s.x, 0.02, s.y)))
	var mmi := MultiMeshInstance3D.new()
	mmi.name = "Shadows"
	mmi.multimesh = mm
	mmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return mmi


## Disque blanc à bord doux (l'alpha porte l'ombre) : partagé par toutes les ombres rondes.
static func shadow_texture() -> Texture2D:
	if _tex_cache.has("shadow"):
		return _tex_cache["shadow"]
	var g := Gradient.new()
	g.set_color(0, Color(1, 1, 1, 1))
	g.set_color(1, Color(1, 1, 1, 0))
	g.add_point(0.55, Color(1, 1, 1, 0.75))
	var gt := GradientTexture2D.new()
	gt.gradient = g
	gt.fill = GradientTexture2D.FILL_RADIAL
	gt.fill_from = Vector2(0.5, 0.5)
	gt.fill_to = Vector2(1.0, 0.5)
	gt.width = 64
	gt.height = 64
	_tex_cache["shadow"] = gt
	return gt
