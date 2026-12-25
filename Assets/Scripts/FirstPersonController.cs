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
    [Tooltip("Degrees turned per pixel of mouse movement.")]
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
        UpdateCursor();
        if (Cursor.lockState == CursorLockMode.Locked)
            Look();
        Move();
    }

    void UpdateCursor()
    {
        if (Keyboard.current != null && Keyboard.current.escapeKey.wasPressedThisFrame)
            SetCursorLocked(false);
        else if (Mouse.current != null && Mouse.current.leftButton.wasPressedThisFrame)
            SetCursorLocked(true);
    }

    void Look()
    {
        if (Mouse.current == null)
            return;

        // Mouse delta is already per-frame, so it must not be scaled by deltaTime.
        Vector2 look = Mouse.current.delta.ReadValue() * mouseSensitivity;
        transform.Rotate(Vector3.up, look.x);
        pitch = Mathf.Clamp(pitch - look.y, -maxLookAngle, maxLookAngle);
        cameraTransform.localRotation = Quaternion.Euler(pitch, 0f, 0f);
    }

    void Move()
    {
        if (controller.isGrounded)
        {
            if (verticalVelocity < 0f)
                verticalVelocity = GroundedVelocity;
            if (jumpAction.WasPressedThisFrame())
                verticalVelocity = Mathf.Sqrt(-2f * gravity * jumpHeight);
        }
        verticalVelocity += gravity * Time.deltaTime;

        Vector2 input = moveAction.ReadValue<Vector2>();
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
