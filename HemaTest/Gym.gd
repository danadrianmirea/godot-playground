extends Node3D

func _ready():
	for part in $Hall.get_children():
		if part.name.begins_with("WindowPane"):
			part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	$Boundary.transform = $Hall.transform
	for part in $Hall.get_children():
		var size = Vector3.ZERO
		if part.name.begins_with("Bench"):
			size = Vector3(1.46, 0.24, 0.21)
		elif part.name.begins_with("WallBars"):
			size = Vector3(0.5, 1.5, 0.15)
		if size != Vector3.ZERO:
			var obstacle = CollisionShape3D.new()
			obstacle.shape = BoxShape3D.new()
			obstacle.shape.size = size * 2.0
			obstacle.position = part.position + Vector3.UP * size.y
			$Boundary.add_child(obstacle)
