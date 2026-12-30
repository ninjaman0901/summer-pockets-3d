extends RefCounted
## Keep the new materials local to this street. Pigments in both GLBs are
## linear colors. Day / evening / night changes come from the existing sky.
const PAINT := preload("res://lighting/o_shop_ink.gdshader")
const COATS := {
	"ShopDiamond": 8, "ShopDitch": 2, "ShopSeawall": 5, "ShopRoof": 1,
	"ShopGuard": 3, "ShopTiles": 1, "ShopPlaster": 6, "ShopStone": 2,
	"ShopWindows": 4, "ShopMetal": 3, "ShopSigns": 7, "Capsules": 7, "ShopProps": 7
}
static func dress(node:Node3D) -> void:
	for part in node.find_children("*","MeshInstance3D",true,false):
		var mat := ShaderMaterial.new()
		match String(part.name):
			"ShopBank":
				mat.shader=preload("res://lighting/o_lane_banks.gdshader")
			"ShopPaving":
				mat.shader=preload("res://lighting/shop_paving.gdshader")
				part.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			"ShopIvy","YardGreen":
				mat.shader=preload("res://lighting/shop_ivy.gdshader")
			"CapsuleClear":
				part.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				continue
			_:
				mat.shader=PAINT
				mat.set_shader_parameter("finish",COATS.get(String(part.name),0))
				part.add_to_group("NorthPaint")
		part.material_override=mat
		part.lod_bias=3.0 if part.name==&"ShopBank" else 16.0
