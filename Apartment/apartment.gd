extends Node3D

func _ready():
    # Studio's decorative meshes lack the imported colliders used for walking.
    for prop: MeshInstance3D in $Studio.find_children("*", "MeshInstance3D", true, false):
        if prop.mesh == null or not prop.find_children("*", "StaticBody3D", false, false).is_empty():
            continue
        var body := StaticBody3D.new()
        body.collision_layer = 2
        body.collision_mask = 0
        var collider := CollisionShape3D.new()
        collider.shape = prop.mesh.create_trimesh_shape()
        body.add_child(collider)
        prop.add_child(body)
