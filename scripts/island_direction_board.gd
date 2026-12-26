@tool
extends Node3D
## Original painted trail marker. Local +Z is the readable face.
## Arrows: -1 = left, 0 = straight, 1 = right.
@export var top_caption := "LIGHTHOUSE"
@export_range(-1, 1, 1) var top_arrow := 0
@export var bottom_caption := ""
@export_range(-1, 1, 1) var bottom_arrow := 0
@export var top_uses_sea_blue := false
@export var top_double_faced := false

var _iron: StandardMaterial3D
var _paint: StandardMaterial3D
var _edge: StandardMaterial3D
var _anchor: StandardMaterial3D
var _navy: StandardMaterial3D
var _sea: StandardMaterial3D

func _ready() -> void:
	if has_node("TrailBoardGeometry"):
		return
	_iron = _paint_material(Color("#667876"), 0.82)
	_paint = _paint_material(Color("#d6c9aa"), 0.92)
	_edge = _paint_material(Color("#a7a28a"), 0.90)
	_anchor = _paint_material(Color("#a09a86"), 0.94)
	_navy = _paint_material(Color("#315967"), 0.77)
	_sea = _paint_material(Color("#437c86"), 0.77)
	var fixture := Node3D.new()
	fixture.name = "TrailBoardGeometry"
	add_child(fixture)
	_box(fixture, "GraniteFoot", Vector3(0, 0.08, 0), Vector3(0.29, 0.16, 0.24), _anchor)
	_box(fixture, "WeatheredPaintedPost", Vector3(0, 0.89, 0), Vector3(0.105, 1.72, 0.104), _iron)
	_box(fixture, "SmallPostCap", Vector3(0, 1.75, 0), Vector3(0.113, 0.075, 0.112), _edge)
	_board(fixture, "PrimaryPanel", top_caption, top_arrow, 1.58, _sea if top_uses_sea_blue else _navy, top_double_faced)
	if not bottom_caption.is_empty():
		_board(fixture, "SecondaryPanel", bottom_caption, bottom_arrow, 1.21, _navy if top_uses_sea_blue else _sea)
	_post_collision(fixture)

func _paint_material(pigment: Color, finish: float) -> StandardMaterial3D:
	var material := StandardMaterial3D.new()
	material.albedo_color = pigment
	material.roughness = finish
	return material

func _box(parent: Node3D, object_name: String, center: Vector3, size: Vector3, finish: Material) -> void:
	var shape := BoxMesh.new()
	shape.size = size
	var model := MeshInstance3D.new()
	model.name = object_name
	model.mesh = shape
	model.material_override = finish
	model.position = center
	parent.add_child(model)

func _board(parent: Node3D, object_name: String, text_value: String, arrow: int, y: float, accent: Material, double_face := false) -> void:
	var panel := Node3D.new()
	panel.name = object_name
	parent.add_child(panel)
	panel.position = Vector3(0, y, 0.074)
	_box(panel, "PaintedSheetEdge", Vector3.ZERO, Vector3(1.22, 0.282, 0.053), _edge)
	_add_face(panel, "Front", text_value, arrow, accent, 0.0)
	if double_face:
		# One independent enamel sheet each side of the central pole.
		# Previously the back lettering was INSIDE the 104 mm post.
		var rear:=Node3D.new()
		rear.name="ReversePlate"
		panel.add_child(rear)
		rear.position.z=-.148
		_box(rear,"RearEdge", Vector3.ZERO, Vector3(1.22,.282,.053), _edge)
		_add_face(rear, "Back", text_value, -arrow, accent, PI)

func _add_face(parent: Node3D, face_name: String, text_value: String, arrow: int, accent: Material, yaw: float) -> void:
	var panel := Node3D.new()
	panel.name = face_name
	panel.rotation.y = yaw
	parent.add_child(panel)
	_box(panel, "PaleEnamelFace", Vector3(0, 0, 0.028), Vector3(1.182, 0.246, 0.015), _paint)
	_box(panel, "RouteAccentBlock", Vector3(-0.453, 0, 0.039), Vector3(0.237, 0.218, 0.012), accent)
	for x in [-0.57, 0.567]:
		for v in [-0.088, 0.088]:
			_box(panel, "Rivet", Vector3(x, v, 0.039), Vector3(0.012, 0.014, 0.013), _iron)
	var lettering := Label3D.new()
	lettering.name = "Caption"
	lettering.text = text_value
	lettering.font_size = 56
	lettering.pixel_size = 0.00235
	lettering.modulate = Color("#233d47")
	lettering.outline_size = 0
	lettering.alpha_cut = Label3D.ALPHA_CUT_DISCARD
	lettering.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	lettering.double_sided = false
	lettering.position = Vector3(0.115, 0.001, 0.050)
	panel.add_child(lettering)
	_arrow(panel, Vector3(-0.453, 0, 0.047), arrow)

func _arrow(parent: Node3D, center: Vector3, heading: int) -> void:
	# A crisp hand-made enamel symbol, independent of a system arrow glyph.
	var pointer := MeshInstance3D.new()
	pointer.name = "RouteArrow"
	var mesh := ImmediateMesh.new()
	var back: float = -0.057
	var tip: float = 0.073
	var neck: float = 0.012
	var h: float = 0.045
	var w: float = 0.017
	var points: Array[Vector2] = [Vector2(back,-w), Vector2(neck,-w), Vector2(neck,-h), Vector2(tip,0),
		Vector2(neck,h), Vector2(neck,w), Vector2(back,w)]
	var tri: Array[int] = [0,6,5, 0,5,1, 2,4,3]
	var ink := _paint_material(Color("#eee5cd"), 0.92)
	ink.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	ink.cull_mode = BaseMaterial3D.CULL_DISABLED
	mesh.surface_begin(Mesh.PRIMITIVE_TRIANGLES, ink)
	for i in tri:
		var v := points[i]
		if heading == -1:
			v = v.rotated(PI)
		elif heading == 0:
			v = v.rotated(PI / 2)
		mesh.surface_add_vertex(Vector3(v.x, v.y, 0.002))
	mesh.surface_end()
	pointer.mesh = mesh
	pointer.position = center
	pointer.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	parent.add_child(pointer)

func _post_collision(parent: Node3D) -> void:
	var body := StaticBody3D.new()
	body.name = "RoadsidePost"
	body.collision_layer = 1
	body.collision_mask = 0
	var col := CollisionShape3D.new()
	col.name = "PostAndFoot"
	var foot := BoxShape3D.new()
	foot.size = Vector3(0.21, 1.78, 0.18)
	col.shape = foot
	col.position.y = 0.885
	body.add_child(col)
	parent.add_child(body)
