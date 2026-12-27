using UnityEngine;

/// <summary>A wall panel that sinks into the floor when the player uses it. Opens once and stays open.</summary>
[RequireComponent(typeof(Collider))]
public class SecretDoor : Interactable
{
    [Tooltip("How far the panel sinks, in metres.")]
    [SerializeField] float drop = 2.28f;
    [Tooltip("Seconds the slide takes. Stone_Grind.wav lands at 5 seconds.")]
    [SerializeField] float duration = 5f;
    [Tooltip("Sideways judder while moving, in metres.")]
    [SerializeField] float shake = 0.004f;
    [SerializeField] AudioSource grindSound;
    [SerializeField] string prompt = "Press E to push the stones";

    Vector3 closedPosition;
    float openedAt = -1f;

    /// <summary>True from the moment the panel starts to move.</summary>
    public bool IsOpen => openedAt >= 0f;

    public override string Prompt => prompt;
    public override bool CanInteract => !IsOpen;

    void Awake() => closedPosition = transform.position;

    protected override void Use() => Open();

    public void Open()
    {
        if (IsOpen)
            return;
        openedAt = Time.time;
        if (grindSound != null)
            grindSound.Play();
    }

    void Update()
    {
        if (!IsOpen)
            return;
        float t = Mathf.Clamp01((Time.time - openedAt) / duration);
        float judder = t < 1f ? Mathf.Sin(Time.time * 70f) * shake : 0f;
        transform.position = closedPosition + new Vector3(judder, -drop * t, 0f);
        if (t >= 1f)
            enabled = false;
    }
}
