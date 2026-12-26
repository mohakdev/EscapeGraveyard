using UnityEngine;
using UnityEngine.InputSystem;

/// <summary>A wall panel that sinks into the floor when the player looks at it from close by and presses Interact.</summary>
[RequireComponent(typeof(Collider))]
public class SecretDoor : MonoBehaviour
{
    [Tooltip("How close the player's eyes must be, in metres.")]
    [SerializeField] float reach = 2.5f;
    [Tooltip("How far the panel sinks, in metres.")]
    [SerializeField] float drop = 2.28f;
    [Tooltip("Seconds the slide takes. Stone_Grind.wav lands at 5 seconds.")]
    [SerializeField] float duration = 5f;
    [Tooltip("Sideways judder while moving, in metres.")]
    [SerializeField] float shake = 0.004f;
    [SerializeField] AudioSource grindSound;
    [SerializeField] string prompt = "Press E to push the stones";

    Collider panel;
    Camera view;
    InputAction interact;
    GUIStyle promptStyle;
    Vector3 closedPosition;
    float openedAt = -1f;
    bool aimedAt;

    /// <summary>True from the moment the panel starts to move.</summary>
    public bool IsOpen => openedAt >= 0f;

    void Awake()
    {
        panel = GetComponent<Collider>();
        closedPosition = transform.position;
        interact = InputSystem.actions.FindAction("Player/Interact", throwIfNotFound: true);
    }

    void Update()
    {
        if (IsOpen)
        {
            Slide();
            return;
        }
        aimedAt = IsAimedAt();
        if (aimedAt && interact.WasPressedThisFrame())
            Open();
    }

    public void Open()
    {
        if (IsOpen)
            return;
        openedAt = Time.time;
        aimedAt = false;
        if (grindSound != null)
            grindSound.Play();
    }

    bool IsAimedAt()
    {
        if (view == null)
            view = Camera.main;
        return view != null
            && Physics.Raycast(view.transform.position, view.transform.forward, out RaycastHit hit, reach, ~0, QueryTriggerInteraction.Ignore)
            && hit.collider == panel;
    }

    void Slide()
    {
        float t = Mathf.Clamp01((Time.time - openedAt) / duration);
        float judder = t < 1f ? Mathf.Sin(Time.time * 70f) * shake : 0f;
        transform.position = closedPosition + new Vector3(judder, -drop * t, 0f);
        if (t >= 1f)
            enabled = false;
    }

    void OnGUI()
    {
        if (!aimedAt)
            return;
        promptStyle ??= new GUIStyle(GUI.skin.label) { alignment = TextAnchor.MiddleCenter };
        promptStyle.fontSize = Mathf.RoundToInt(Screen.height * 0.026f);
        promptStyle.normal.textColor = new Color(0.85f, 0.8f, 0.72f, 0.8f);
        GUI.Label(new Rect(0f, Screen.height * 0.62f, Screen.width, Screen.height * 0.06f), prompt, promptStyle);
    }
}
