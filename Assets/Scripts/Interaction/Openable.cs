using System.Collections;
using UnityEngine;

/// <summary>A drawer, cupboard door or tray that slides or swings open and shut. A door can have something inside it that only
/// comes out while the door is open, like a morgue tray behind its hatch.</summary>
public class Openable : Interactable
{
    [Header("Movement")]
    [Tooltip("How far it slides when open, in metres, along its own axes. Forward (z) points out of the furniture.")]
    [SerializeField] Vector3 slide;
    [Tooltip("How far it turns when open, in degrees.")]
    [SerializeField] Vector3 turn;
    [SerializeField] float duration = 0.6f;
    [SerializeField] bool startsOpen;
    [Tooltip("Leaves it partly open when the game starts: 0 shut, 1 fully open. Ignored if Starts Open is on.")]
    [SerializeField, Range(0f, 1f)] float startsAjar;
    [Tooltip("On for big things like morgue trays: they push the player back as they move and stand in the way once still. Small drawers never do, so nobody gets stuck.")]
    [SerializeField] bool blocksPlayer;

    [Header("Use")]
    [SerializeField] string openPrompt = "Press E to open";
    [SerializeField] string closePrompt = "Press E to close";
    [Tooltip("How far beside it the player may point and still use it, in metres.")]
    [SerializeField] float aimPadding = 0.14f;
    [Tooltip("Optional, for doors: something behind this, such as a morgue tray. It can only be used while this is open, and goes back in before this shuts.")]
    [SerializeField] Openable inside;
    [Tooltip("Optional, for double doors too narrow to pass one at a time: opens and shuts together with this. Set it on both.")]
    [SerializeField] Openable twin;

    [Header("Lock")]
    [SerializeField] bool locked;
    [SerializeField] string lockedPrompt = "It's locked";
    [Tooltip("Optional: the key that fits. Without one, only a story script can unlock it.")]
    [SerializeField] KeyItem key;
    [SerializeField] string keyPrompt = "Press E to use the key";
    [Tooltip("Where that key goes: a child of this. Empty unlocks without turning a key.")]
    [SerializeField] Keyhole keyhole;

    [Header("Sound")]
    [SerializeField] AudioClip openSound;
    [SerializeField] AudioClip closeSound;
    [SerializeField] AudioClip lockedSound;
    [SerializeField, Range(0f, 1f)] float volume = 0.6f;

    Vector3 closedPosition;
    Quaternion closedRotation;
    Collider[] parts;
    CharacterController player;
    float amount; // 0 shut, 1 fully open
    bool triedLock, shutIn, unlocking;
    Coroutine motion;

    public bool IsOpen { get; private set; }

    /// <summary>True while it is on its way open or shut.</summary>
    public bool IsMoving => motion != null;

    /// <summary>Degrees it turns to open.</summary>
    protected Vector3 Turn => turn;

    /// <summary>Lock or unlock from story scripts. Locking doesn't close it.</summary>
    public bool Locked
    {
        get => locked;
        set { locked = value; triedLock = false; }
    }

    // The player only learns it is locked by trying it.
    public override string Prompt => IsOpen ? closePrompt : locked && HasKey ? keyPrompt : locked && triedLock ? lockedPrompt : openPrompt;
    public override bool CanInteract => !shutIn && !unlocking;
    public override float AimPadding => aimPadding;

    bool HasKey => key != null && key.Taken;

    // Only for locks with a key. Remembered by the object's name, so each of those needs its own.
    string UnlockedId => "Unlocked: " + name;

    void Awake()
    {
        closedPosition = transform.localPosition;
        closedRotation = transform.localRotation;
        parts = GetComponentsInChildren<Collider>();
        amount = startsOpen ? 1f : AmountFor(startsAjar);
        IsOpen = amount >= 0.5f;
        Pose();
    }

    void Start()
    {
        if (Story.Has(UnlockedId))
            Locked = false;
        var playerObject = GameObject.FindGameObjectWithTag("Player");
        if (playerObject != null)
            player = playerObject.GetComponent<CharacterController>();
        LetPlayerThrough(!blocksPlayer);
    }

    // Unity forgets ignored collisions and stops coroutines when an object is switched off, so finish the move and set it up again.
    void OnEnable()
    {
        if (player != null)
            LetPlayerThrough(!blocksPlayer);
    }

    protected virtual void OnDisable()
    {
        motion = null;
        unlocking = false;
        amount = IsOpen ? 1f : 0f;
        Pose();
    }

    protected override void Use()
    {
        if (locked && !IsOpen)
        {
            if (HasKey)
            {
                StartCoroutine(Unlock());
                return;
            }
            triedLock = true;
            Play(lockedSound);
            return;
        }
        SetOpen(!IsOpen);
    }

    // It stays shut: opening it is a second press, as with the front door.
    IEnumerator Unlock()
    {
        unlocking = true;
        if (keyhole != null)
            yield return keyhole.Turn(key);
        unlocking = false;
        Locked = false;
        Story.Set(UnlockedId);
    }

    /// <summary>Opens or closes it, ignoring the lock.</summary>
    public void SetOpen(bool open)
    {
        if (IsOpen == open)
            return;
        IsOpen = open;
        if (motion != null)
            StopCoroutine(motion);
        motion = StartCoroutine(Move());
        if (twin != null)
            twin.SetOpen(open);
    }

    /// <summary>Opens it by itself along a curve, for cutscenes, with a sound of its own.</summary>
    /// <param name="opening">How far open it is over time, in seconds: 0 shut, 1 wide open.</param>
    public void OpenAlong(AnimationCurve opening, AudioClip sound)
    {
        IsOpen = true;
        if (motion != null)
            StopCoroutine(motion);
        motion = StartCoroutine(Follow(opening, sound));
    }

    IEnumerator Follow(AnimationCurve opening, AudioClip sound)
    {
        Play(sound);
        LetPlayerThrough(true);
        float end = opening[opening.length - 1].time;
        for (float t = 0f; amount < 1f;)
        {
            float before = amount;
            t += Time.deltaTime;
            amount = t >= end ? 1f : AmountFor(opening.Evaluate(t));
            Pose();
            if (blocksPlayer && !PushPlayer())
            {
                amount = before;
                t -= Time.deltaTime;
                Pose();
            }
            yield return null;
        }
        yield return Settle();
    }

    IEnumerator Move()
    {
        if (!IsOpen && inside != null)
        {
            inside.SetOpen(false);
            while (inside.motion != null)
                yield return null;
            // The player pulled it out again meanwhile, so stay open.
            if (inside.IsOpen)
            {
                IsOpen = true;
                motion = null;
                yield break;
            }
        }
        // Already partly there: skip that much of the sound, so it still ends as this stops.
        Play(IsOpen ? openSound : closeSound, (IsOpen ? amount : 1f - amount) * duration);
        // While it moves it pushes the player itself, which is smoother than two solid things meeting.
        LetPlayerThrough(true);
        float target = IsOpen ? 1f : 0f;
        while (!Mathf.Approximately(amount, target))
        {
            float before = amount;
            amount = Mathf.MoveTowards(amount, target, Time.deltaTime / Mathf.Max(duration, 0.01f));
            Pose();
            // Something behind the player: wait until they step aside.
            if (blocksPlayer && !PushPlayer())
            {
                amount = before;
                Pose();
            }
            yield return null;
        }
        yield return Settle();
    }

    IEnumerator Settle()
    {
        // Turning solid around the player would trap them, so wait until they have stepped away.
        while (blocksPlayer && TouchesPlayer(0f, out _))
            yield return null;
        LetPlayerThrough(!blocksPlayer);
        motion = null;
    }

    // Undoes the easing in Pose, so half ajar really is half open.
    static float AmountFor(float open) => 0.5f - Mathf.Sin(Mathf.Asin(1f - 2f * Mathf.Clamp01(open)) / 3f);

    void Pose()
    {
        float eased = Mathf.SmoothStep(0f, 1f, amount);
        transform.localPosition = closedPosition + closedRotation * slide * eased;
        transform.localRotation = closedRotation * Quaternion.Euler(turn * eased);
        if (inside != null)
            inside.shutIn = amount < 0.8f;
    }

    /// <summary>Moves the player out of the way. False if they are stuck against something.</summary>
    bool PushPlayer()
    {
        const float room = 0.08f; // kept clear, so nothing comes close enough to be seen through
        const float step = 0.01f;
        if (player == null)
            return true;
        // A door pushes straight away from its frame, to the side the player is on: following the swing would sweep them behind it.
        Vector3 straight = transform.parent != null ? transform.parent.rotation * closedRotation * Vector3.forward : closedRotation * Vector3.forward;
        if (Vector3.Dot(straight, player.transform.position - transform.position) < 0f)
            straight = -straight;
        for (int i = 0; i < 30; i++)
        {
            if (!TouchesPlayer(room, out Vector3 away))
                return true;
            Vector3 was = player.transform.position;
            // A little downwards too, or the controller thinks it has left the ground.
            player.Move((turn == Vector3.zero ? away : straight) * step + Vector3.down * 0.005f);
            Vector3 moved = player.transform.position - was;
            moved.y = 0f;
            if (moved.magnitude < step * 0.2f)
                break;
        }
        // Still in the kept-clear strip is fine; only stop for real contact.
        return !TouchesPlayer(0f, out _);
    }

    /// <summary>True if a part is within that distance of the player's body. Measured in the part's own space, so an open door is exact.</summary>
    bool TouchesPlayer(float room, out Vector3 away)
    {
        away = Vector3.zero;
        if (player == null)
            return false;
        Vector3 body = player.transform.TransformPoint(player.center);
        float half = player.height * 0.5f;
        foreach (Collider part in parts)
        {
            if (part == null || !part.enabled || !part.gameObject.activeInHierarchy)
                continue;
            Bounds box;
            if (part is MeshCollider mesh && mesh.sharedMesh != null)
                box = mesh.sharedMesh.bounds;
            else if (part is BoxCollider cube)
                box = new Bounds(cube.center, cube.size);
            else
                continue;
            Vector3 beside = body;
            beside.y = Mathf.Clamp(part.transform.TransformPoint(box.center).y, body.y - half, body.y + half);
            Vector3 gap = beside - part.transform.TransformPoint(box.ClosestPoint(part.transform.InverseTransformPoint(beside)));
            if (Mathf.Abs(gap.y) > 0.01f)
                continue; // passes over their head or under their feet
            gap.y = 0f;
            if (gap.magnitude >= player.radius + room)
                continue;
            away = gap.sqrMagnitude > 1e-6f ? gap.normalized : transform.forward;
            return true;
        }
        return false;
    }

    void LetPlayerThrough(bool through)
    {
        if (player == null)
            return;
        foreach (Collider part in parts)
            if (part != null && part.enabled && part.gameObject.activeInHierarchy)
                Physics.IgnoreCollision(part, player, through);
    }

    void Play(AudioClip clip, float from = 0f)
    {
        if (clip == null || from >= clip.length)
            return;
        var source = new GameObject("Sound " + clip.name).AddComponent<AudioSource>();
        source.transform.position = transform.position;
        source.clip = clip;
        source.volume = volume;
        source.spatialBlend = 1f;
        source.time = from;
        source.Play();
        Destroy(source.gameObject, clip.length - from + 0.1f);
    }
}
