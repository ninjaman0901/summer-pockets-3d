extends RefCounted
## The new walks use the original WestRoad and JettyLane. Marker positions
## are design coordinates, not a surveyed route from the source material.
const SITES := {
	"NaruseCourt": Vector2(-391, -43),
	"OuterShelf": Vector2(-246, -319),
}
const GARDEN := Rect2(-393.2, -54.1, 19.1, 18.2)
const DRIVE := Rect2(-395.5, -45.1, 2.5, 4.2)
const LANDING := Rect2(-253.0,-313.5,14.0,21.5)
const BURIED := [Vector2(-252,-306), Vector2(-246,-306)]

static func is_court(p: Vector3) -> bool:
	var xz := Vector2(p.x, p.z)
	# The overhanging corner tree crosses the eaves even though its trunk
	# stands 10 cm outside the parcel. Preserve all other nearby trees.
	return GARDEN.has_point(xz) or DRIVE.has_point(xz) or xz == Vector2(-374,-36)

static func is_paved(p: Vector3) -> bool:
	return is_court(p) or LANDING.has_point(Vector2(p.x, p.z))

static func new_bodies(island: Node) -> Array[RID]:
	# Ignore ONLY the added hulls while calculating the old random dressing.
	# A new shadow or raised terrain cap must not reseed half the island.
	var ids: Array[RID] = []
	for key in ["NaruseCourt", "OuterShelf", "FishingTrack", "HarborRidgeStudy"]:
		var section := island.get_node_or_null("Landmarks/" + key)
		if section == null:
			continue
		for child in section.find_children("*", "StaticBody3D", true, false):
			ids.append((child as StaticBody3D).get_rid())
	return ids
