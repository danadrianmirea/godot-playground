extends Spatial

func _ready():
	for part in $Hall.get_children():
		if part.name.begins_with("WindowPane"):
			part.cast_shadow = GeometryInstance.SHADOW_CASTING_SETTING_OFF
