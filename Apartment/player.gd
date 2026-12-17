extends KinematicBody

# Root offsets fit the seated hip height to each cushion.
const SEATS = [
    Vector3(1.09, 0.15, -4.43),
    Vector3(5.70, 0, -3.38),
    Vector3(7.18, 0, -3.38)
]
var seat = -1
var standing_position = Vector3.ZERO
var standing_angle = 0.0
var blend = 0.0
var yaw = deg2rad(26)
var pitch = -0.22
onready var animations = $Model.find_node("AnimationPlayer", true, false)

func _ready():
    var bindings = {"move_W": KEY_W, "move_A": KEY_A, "move_S": KEY_S, "move_D": KEY_D, "move_Shift": KEY_SHIFT}
    for action in bindings:
        if not InputMap.has_action(action):
            InputMap.add_action(action)
            var event = InputEventKey.new()
            event.scancode = bindings[action]
            InputMap.action_add_event(action, event)
    translation = $"../Spawn".translation * Vector3(1, 0, 1)
    $Pivot/SpringArm.add_excluded_object(get_rid())
    for clip in animations.get_animation_list():
        animations.get_animation(clip).loop = true
    animations.play("Idle")
    Input.set_mouse_mode(Input.MOUSE_MODE_CAPTURED)

func _unhandled_input(event):
    if event.is_action_pressed("ui_cancel"):
        Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
    if event is InputEventMouseButton and event.pressed:
        Input.set_mouse_mode(Input.MOUSE_MODE_CAPTURED)
    if event is InputEventMouseMotion and Input.get_mouse_mode() == Input.MOUSE_MODE_CAPTURED:
        yaw -= event.relative.x * 0.003
        pitch = clamp(pitch - event.relative.y * 0.003, -1.12, 0.48)
    if event is InputEventKey and event.pressed and not event.echo and event.scancode == KEY_F:
        interact()

func nearest_seat():
    var best = -1
    var distance = 1.15
    for i in range(SEATS.size()):
        if i > 0 and (translation.x < 4.9 or translation.z > -2.7):
            continue
        var d = translation.distance_to(SEATS[i])
        if d < distance:
            distance = d
            best = i
    return best

func interact():
    if seat == -1:
        seat = nearest_seat()
        if seat == -1:
            return
        standing_position = translation
        standing_angle = $Model.rotation.y
        animations.play("Sit", 0.42)
    elif blend == 1.0:
        animations.play("Idle", 0.42)

func _physics_process(delta):
    $Pivot.rotation = Vector3(pitch, yaw, 0)
    if seat != -1:
        var sitting = animations.current_animation == "Sit"
        blend = move_toward(blend, 1.0 if sitting else 0.0, delta / 0.42)
        var weight = smoothstep(0, 1, blend)
        translation = standing_position.linear_interpolate(SEATS[seat], weight)
        $Model.rotation.y = lerp_angle(standing_angle, -PI/2 if seat == 2 else PI/2, weight)
        $Pivot.translation.y = 1.34 - 0.29 * weight
        $Prompt.text = "[F]  Stand up" if blend == 1.0 else ""
        if blend == 0.0:
            seat = -1
        return

    var direction = Vector3(Input.get_action_strength("move_D") - Input.get_action_strength("move_A"),
        0, Input.get_action_strength("move_S") - Input.get_action_strength("move_W"))
    direction = direction.normalized().rotated(Vector3.UP, yaw)
    var running = Input.is_action_pressed("move_Shift")
    var velocity = move_and_slide(direction * (3.4 if running else 1.55), Vector3.UP)
    translation.y = 0.0
    var clip = "Idle"
    if direction != Vector3.ZERO:
        $Model.rotation.y = lerp_angle($Model.rotation.y, atan2(direction.x, direction.z), min(1.0, delta * 16))
        if velocity.length() > 0.08:
            clip = "Run" if running else "Walk"
    if animations.current_animation != clip:
        animations.play(clip, 0.16)
    $Prompt.text = "[F]  Sit" if nearest_seat() != -1 else ""

func _process(_delta):
    $Model.visible = $Pivot/SpringArm.get_hit_length() > 0.44
