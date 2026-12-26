extends Node
## Independent, physical double-leaf gate. View 17 first shows the closed gate.
## Opening rotates actual imported collision children with the leaves.
const CENTER := Vector3(-8.35,0.,20.)
var open := false
var opening := false
var _elapsed := 0.
var _turn := 1.
@onready var parent_school := get_parent() as Node3D
@onready var left := parent_school.get_node("GateLeftLeafRoot") as Node3D
@onready var right := parent_school.get_node("GateRightLeafRoot") as Node3D

func _ready()->void:
	set_physics_process(false)

func can_request(local:Vector3)->bool:
	return not open and not opening and absf(local.x-CENTER.x)<3.18 and absf(local.z-CENTER.z)<2.5 and absf(local.y)<.4

func open_gate(from:Vector3)->void:
	if not can_request(from):return
	# Swing away from the visitor, without a close-on-touch/crushing operation.
	_turn=1. if from.z>=CENTER.z else -1.
	opening=true
	_elapsed=0.
	set_physics_process(true)

func _physics_process(delta:float)->void:
	_elapsed+=delta
	var t:=clampf(_elapsed/.92,0.,1.)
	var yaw:=deg_to_rad(93.)*_turn*t*t*(3.-2.*t)
	left.rotation.y=yaw
	right.rotation.y=-yaw
	if t>=1.:
		open=true
		opening=false
		set_physics_process(false)
