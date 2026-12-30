using UnityEngine;
using UnityEngine.InputSystem;

[RequireComponent(typeof(CharacterController))]
public class FirstPersonController : MonoBehaviour
{
    [Header("Movement")]
    [SerializeField] float walkSpeed = 4f;
    [SerializeField] float sprintSpeed = 7f;
    [SerializeField] float jumpHeight = 1.2f;
    [SerializeField] float gravity = -20f;

    [Header("Mouse Look")]
    [SerializeField] Transform cameraTransform;
    [Tooltip("Degrees turned per pixel of mouse movement, before the player's own sensitivity option.")]
    [SerializeField] float mouseSensitivity = 0.1f;
    [SerializeField] float maxLookAngle = 85f;

    // Keeps the controller pressed to the ground so isGrounded stays reliable on slopes.
    const float GroundedVelocity = -2f;

    CharacterController controller;
    InputAction moveAction;
    InputAction jumpAction;
    InputAction sprintAction;
    float pitch;
    float verticalVelocity;

    /// <summary>While true the player can't walk, jump or look, but still falls. Used by the reading screen; cutscenes can use it too.</summary>
    public bool InputBlocked { get; set; }

    /// <summary>True while the player sits: they can look round, but not walk, jump or fall.</summary>
    public bool Seated { get; private set; }

    float seatHeading, seatRange;

    /// <summary>Sits the player down where they are. They can look this many degrees to each side of straight ahead, until Stand.</summary>
    public void Sit(float range)
    {
        Seated = true;
        seatHeading = transform.eulerAngles.y;
        seatRange = range;
    }

    public void Stand() => Seated = false;

    void Awake()
    {
        controller = GetComponent<CharacterController>();
        moveAction = InputSystem.actions.FindAction("Player/Move", throwIfNotFound: true);
        jumpAction = InputSystem.actions.FindAction("Player/Jump", throwIfNotFound: true);
        sprintAction = InputSystem.actions.FindAction("Player/Sprint", throwIfNotFound: true);
    }

    void OnEnable() => SetCursorLocked(true);

    void OnDisable() => SetCursorLocked(false);

    void Update()
    {
        if (PauseMenu.IsPaused)
            return;
        // The pointer comes free when the player switches to another window, so a click takes it back.
        if (!InputBlocked && Mouse.current != null && Mouse.current.leftButton.wasPressedThisFrame)
            SetCursorLocked(true);
        if (!InputBlocked && Cursor.lockState == CursorLockMode.Locked)
            Look();
        // A cutscene that carries the player somewhere switches the controller off meanwhile.
        if (!Seated && controller.enabled)
            Move();
    }

    void Look()
    {
        if (Mouse.current == null)
            return;

        // Mouse delta is already per-frame, so it must not be scaled by deltaTime.
        Vector2 look = Mouse.current.delta.ReadValue() * (mouseSensitivity * GameSettings.Sensitivity);
        transform.Rotate(Vector3.up, look.x);
        if (Seated)
        {
            float turned = Mathf.DeltaAngle(seatHeading, transform.eulerAngles.y);
            transform.rotation = Quaternion.Euler(0f, seatHeading + Mathf.Clamp(turned, -seatRange, seatRange), 0f);
        }
        pitch = Mathf.Clamp(pitch - look.y, -maxLookAngle, maxLookAngle);
        cameraTransform.localRotation = Quaternion.Euler(pitch, 0f, 0f);
    }

    /// <summary>Turns the player's view towards a point by at most this many degrees. For scripts that hold the player with InputBlocked.</summary>
    public void TurnTowards(Vector3 point, float maxDegrees)
    {
        Vector3 to = point - cameraTransform.position;
        float yaw = Mathf.Atan2(to.x, to.z) * Mathf.Rad2Deg;
        float down = -Mathf.Atan2(to.y, new Vector2(to.x, to.z).magnitude) * Mathf.Rad2Deg;
        transform.rotation = Quaternion.Euler(0f, Mathf.MoveTowardsAngle(transform.eulerAngles.y, yaw, maxDegrees), 0f);
        pitch = Mathf.Clamp(Mathf.MoveTowards(pitch, down, maxDegrees), -maxLookAngle, maxLookAngle);
        cameraTransform.localRotation = Quaternion.Euler(pitch, 0f, 0f);
    }

    void Move()
    {
        if (controller.isGrounded)
        {
            if (verticalVelocity < 0f)
                verticalVelocity = GroundedVelocity;
            if (!InputBlocked && jumpAction.WasPressedThisFrame())
                verticalVelocity = Mathf.Sqrt(-2f * gravity * jumpHeight);
        }
        verticalVelocity += gravity * Time.deltaTime;

        Vector2 input = InputBlocked ? Vector2.zero : moveAction.ReadValue<Vector2>();
        Vector3 direction = Vector3.ClampMagnitude(transform.right * input.x + transform.forward * input.y, 1f);
        float speed = sprintAction.IsPressed() ? sprintSpeed : walkSpeed;
        controller.Move((direction * speed + Vector3.up * verticalVelocity) * Time.deltaTime);
    }

    static void SetCursorLocked(bool locked)
    {
        Cursor.lockState = locked ? CursorLockMode.Locked : CursorLockMode.None;
        Cursor.visible = !locked;
    }
}
