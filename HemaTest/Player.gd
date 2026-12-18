extends KinematicBody

# Each item lists the meshes to put on, then the layers they replace.
const KIT = [
    [["Breeches", "Stocking"], ["Shorts", "Calf", "Sock"]],
    [["Knee"], []],
    [["Jacket", "UpperPad", "LowerPad"], ["Tee", "Sleeve", "Forearm"]],
    [["Elbow"], []],
    [["Glove"], ["Hand"]],
    [["Mask"], ["Face"]],
    [["Feder"], []]
]
const SLOTS = ["Pants", "Knees", "Gambeson", "Elbows", "Gloves", "Headgear", "Sword"]
const TITLES = ["HEMA pants", "knee protectors", "gambeson", "elbow protectors", "gloves", "HEMA mask", "feder"]
const REACH = 1.0
onready var rack = get_node_or_null("../GearRack")
var equipped = {}
var parts = {}
var velocity = Vector3.ZERO
var phase = 0.0
var zoom = 3.35
onready var model = $Model
onready var orbit = $Orbit

func _ready():
    index_parts(model)
    dress()
    Input.set_mouse_mode(Input.MOUSE_MODE_CAPTURED)

func index_parts(parent):
    for child in parent.get_children():
        parts[child.name] = child
        if child is MeshInstance:
            child.layers = 3
        index_parts(child)

func dress():
    for i in range(KIT.size()):
        if rack:
            rack.get_node(SLOTS[i]).visible = not equipped.has(SLOTS[i])
            rack.get_node(SLOTS[i]).layers = 5
        for layer in [0, 1]:
            for item in KIT[i][layer]:
                for suffix in ["", "R", "L"]:
                    if parts.has(item + suffix):
                        parts[item + suffix].visible = equipped.has(SLOTS[i]) == (layer == 0)

func rack_distance():
    if not rack:
        return INF
    # Horizontal distance from the player center to the nearest rack edge.
    var box = rack.get_node("Stand/Shape")
    var pos = box.to_local(global_transform.origin).abs()
    var half = box.shape.extents
    return Vector2(max(0.0, pos.x-half.x), max(0.0, pos.z-half.z)).length()

# Hidden rack meshes retain their home positions for returns.
func nearest_slot(returning):
    var nearest = -1
    var best = INF
    for i in range(SLOTS.size()):
        if equipped.has(SLOTS[i]) != returning:
            continue
        var offset = rack.get_node(SLOTS[i]).global_transform.origin - global_transform.origin
        var distance_sq = Vector2(offset.x, offset.z).length_squared()
        if distance_sq < best:
            best = distance_sq
            nearest = i
    return nearest

func update_prompt():
    var distance = rack_distance()
    var message = ""
    if distance <= REACH:
        var pickup = nearest_slot(false)
        var drop = nearest_slot(true)
        if pickup >= 0:
            message = "[E]  Equip " + TITLES[pickup]
        if drop >= 0:
            if message != "":
                message += "       "
            message += "[F]  Return " + TITLES[drop]
    elif distance < 7.0:
        message = "Gear rack   •   %.1f m   •   Move within 1 m" % distance
    $HUD/Prompt.text = message

func _unhandled_input(event):
    if event is InputEventKey and event.pressed and not event.echo:
        if event.scancode == KEY_ESCAPE:
            Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
        if not (event.scancode in [KEY_E, KEY_F]) or rack_distance() > REACH:
            return
        var returning = event.scancode == KEY_F
        var index = nearest_slot(returning)
        if index < 0:
            return
        if returning:
            equipped.erase(SLOTS[index])
        else:
            equipped[SLOTS[index]] = true
        dress()
        update_prompt()
    if event is InputEventMouseButton and event.pressed:
        if event.button_index == BUTTON_LEFT:
            Input.set_mouse_mode(Input.MOUSE_MODE_CAPTURED)
        if event.button_index == BUTTON_WHEEL_UP:
            zoom = max(1.45, zoom - 0.3)
        if event.button_index == BUTTON_WHEEL_DOWN:
            zoom = min(5.0, zoom + 0.3)
    if event is InputEventMouseMotion and Input.get_mouse_mode() == Input.MOUSE_MODE_CAPTURED:
        orbit.rotation.y -= event.relative.x * 0.003
        orbit.rotation.x = clamp(orbit.rotation.x - event.relative.y * 0.003, -1.05, 0.32)

func _physics_process(dt):
    update_prompt()
    var dir = Vector3.ZERO
    if Input.get_mouse_mode() == Input.MOUSE_MODE_CAPTURED:
        dir.x = int(Input.is_key_pressed(KEY_D)) - int(Input.is_key_pressed(KEY_A))
        dir.z = int(Input.is_key_pressed(KEY_S)) - int(Input.is_key_pressed(KEY_W))
    dir = dir.normalized().rotated(Vector3.UP, orbit.rotation.y)
    var target = dir * (4.8 if Input.is_key_pressed(KEY_SHIFT) else 1.65)
    var horizontal = Vector3(velocity.x,0,velocity.z).move_toward(target, dt * 17)
    velocity = move_and_slide(horizontal + Vector3.UP * (velocity.y - dt * 18), Vector3.UP)
    if dir.length_squared() > 0.1:
        model.rotation.y = lerp_angle(model.rotation.y, atan2(dir.x,dir.z), min(dt*14,1.0))
    animate_stride(Vector2(velocity.x,velocity.z).length(),dt)
    var origin = orbit.global_transform.origin
    var offset = Vector3(min(0.64,zoom*0.26),0,zoom)
    var back = orbit.global_transform.basis.xform(offset).normalized()
    var hit = get_world().direct_space_state.intersect_ray(origin,origin+back*offset.length(),[self])
    $Orbit/Camera.translation = offset if hit.empty() else offset.normalized()*max(0.1,origin.distance_to(hit.position)-0.16)

func animate_stride(speed, dt):
    var moving = clamp(speed / 1.65, 0.0, 1.0)
    var run = clamp((speed-1.65)/3.15,0.0,1.0)
    phase = fmod(phase + dt * speed * TAU / lerp(1.55,3.25,run),TAU)
    var swing = sin(phase)*moving
    model.translation.y = -0.85 * (1.0-cos(swing*(0.39+run*0.30))) + run*0.14*swing*swing
    parts.Torso.rotation.x = 0.15 * run
    parts.Torso.rotation.y = swing * 0.12
    for side in ["R","L"]:
        var sign_side = 1 if side == "R" else -1
        var step = sign_side * swing
        var lift = max(0.0,cos(phase)*sign_side)*moving
        parts["Thigh"+side].rotation.x = -step*(0.39+run*0.3)-lift*(0.24+run*0.34)
        parts["Shin"+side].rotation.x = lift*(0.57+run*0.76)
        var leg_angle = parts["Thigh"+side].rotation.x + parts["Shin"+side].rotation.x
        parts["Trainer"+side].rotation.x = -leg_angle + lift*(0.24+run*0.48)
        var armed = equipped.has("Sword") and side == "R"
        var arm = parts["Arm"+side]
        arm.rotation.z = -sign_side*(0.126 if equipped.has("Gambeson") or equipped.has("Sword") else 0.052)
        arm.rotation.x = step*(0.08 if armed else 0.32+run*0.24)
        parts["Fore"+side].rotation.x = -0.17 if armed else -0.08-moving*0.23-run*0.74
