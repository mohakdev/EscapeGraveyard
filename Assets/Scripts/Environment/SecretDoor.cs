using UnityEngine;

/// <summary>A wall panel that sinks into the floor. Nobody can push it: the story opens it, once, and it stays open.</summary>
public class SecretDoor : MonoBehaviour
{
    [Tooltip("How far the panel sinks, in metres.")]
    [SerializeField] float drop = 2.28f;
    [Tooltip("Seconds the slide takes. Stone_Grind.wav lands at 5 seconds.")]
    [SerializeField] float duration = 5f;
    [Tooltip("Sideways judder while moving, in metres.")]
    [SerializeField] float shake = 0.004f;
    [SerializeField] AudioSource grindSound;
    [Tooltip("In a saved game it is open from the start once the story has got this far.")]
    [SerializeField] Chapter openFrom = Chapter.Offering;

    Vector3 closedPosition;
    float openedAt = -1f;

    /// <summary>True from the moment the panel starts to move.</summary>
    public bool IsOpen => openedAt >= 0f;

    /// <summary>Seconds the slide takes.</summary>
    public float Duration => duration;

    /// <summary>How far it has sunk, 0 to 1.</summary>
    public float Sunk { get; private set; }

    void Awake() => closedPosition = transform.position;

    void Start()
    {
        if (Story.IsContinued && Story.Chapter >= openFrom && !IsOpen)
            OpenAtOnce();
    }

    public void Open()
    {
        if (IsOpen)
            return;
        openedAt = Time.time;
        if (grindSound != null)
            grindSound.Play();
    }

    /// <summary>Already open, without a sound.</summary>
    public void OpenAtOnce()
    {
        openedAt = Time.time - duration;
        Place(1f, 0f);
        enabled = false;
    }

    void Update()
    {
        if (!IsOpen)
            return;
        float t = Mathf.Clamp01((Time.time - openedAt) / duration);
        Place(t, t < 1f ? Mathf.Sin(Time.time * 70f) * shake : 0f);
        if (t >= 1f)
            enabled = false;
    }

    void Place(float sunk, float judder)
    {
        Sunk = sunk;
        transform.position = closedPosition + new Vector3(judder, -drop * sunk, 0f);
    }
}
