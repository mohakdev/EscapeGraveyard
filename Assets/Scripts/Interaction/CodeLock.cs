using System;
using System.Collections;
using UnityEngine;
using UnityEngine.Events;
using UnityEngine.InputSystem;

/// <summary>A padlock with number wheels. The player leans in, turns the wheels and pulls. Goes on the padlock, whose forward (z)
/// points out of the door. An Interactable Part on the door points here until it is solved; then the door opens by itself.</summary>
public class CodeLock : Interactable
{
    [SerializeField] string code = "0140";
    [Tooltip("What the wheels show at first. As long as the code.")]
    [SerializeField] string startsAt = "5829";
    [SerializeField] Openable door;

    [Header("Parts")]
    [Tooltip("From left to right.")]
    [SerializeField] Transform[] wheels = {};
    [SerializeField] Transform shackle;

    [Header("Player")]
    [SerializeField] FirstPersonController player;
    [SerializeField] PlayerInteractor interactor;
    [SerializeField] PlayerHands hands;
    [Tooltip("Shown while the player is at the lock: which keys do what.")]
    [SerializeField] GameObject keys;
    [Tooltip("Metres from the eyes to the lock.")]
    [SerializeField] float viewDistance = 0.2f;
    [Tooltip("Seconds to lean in, and to step back.")]
    [SerializeField] float leanTime = 0.5f;
    [Tooltip("Small light on the lock, on only while the player is at it.")]
    [SerializeField] Light glow;

    [Header("Knocking")]
    [Tooltip("Optional. Starts when the player first tries the lock and gets faster with each wrong try.")]
    [SerializeField] Knocking knocking;
    [Tooltip("How frightened each wrong try leaves the player, 0 to 1. It adds up, to 0.7 at most.")]
    [SerializeField, Range(0f, 1f)] float fearPerTry = 0.12f;
    [Tooltip("Seconds of silence from the lock falling until the door swings open.")]
    [SerializeField] float silence = 2f;

    [Header("Sound")]
    [SerializeField] AudioClip turnSound;
    [SerializeField] AudioClip wrongSound;
    [SerializeField] AudioClip openSound;
    [SerializeField] AudioClip dropSound;
    [SerializeField, Range(0f, 1f)] float volume = 0.8f;

    [Tooltip("Runs when the door starts to open.")]
    [SerializeField] UnityEvent onOpened = new UnityEvent();

    static readonly int BaseColorId = Shader.PropertyToID("_BaseColor");
    static CodeLock current;

    InputAction interact, move, back;
    Renderer[] faces;
    MaterialPropertyBlock tint;
    Quaternion[] rests;
    int[] digits;
    float[] angles;
    int chosen, tries;
    float repeatAt;
    Vector2Int heldStep;

    /// <summary>True while the player is at a lock, so other scripts leave the keys alone.</summary>
    public static bool IsOpen => current != null;

    /// <summary>Remembered by the object's name, so each lock needs its own.</summary>
    public bool IsSolved => Story.Has("Unlocked: " + name);

    public override string Prompt => "Press E to try the lock";
    public override bool CanInteract => !IsSolved && current == null;
    public override float Reach => HandDoor.ArmReach;

    void Awake()
    {
        interact = InputSystem.actions.FindAction("Player/Interact", throwIfNotFound: true);
        move = InputSystem.actions.FindAction("Player/Move", throwIfNotFound: true);
        back = InputSystem.actions.FindAction("Player/Crouch", throwIfNotFound: true);
        tint = new MaterialPropertyBlock();
        faces = Array.ConvertAll(wheels, wheel => wheel.GetComponent<Renderer>());
        rests = Array.ConvertAll(wheels, wheel => wheel.localRotation);
        digits = Array.ConvertAll(startsAt.ToCharArray(), c => c - '0');
        angles = Array.ConvertAll(digits, digit => digit * 36f);
        for (int i = 0; i < wheels.Length; i++)
            Pose(i);
        keys.SetActive(false);
        glow.enabled = false;
    }

    void Start()
    {
        // Solved in the saved game: the door is an ordinary one, shut.
        if (!IsSolved)
            return;
        FreeDoor();
        gameObject.SetActive(false);
    }

    void OnDisable()
    {
        if (current == this)
            LetGo();
    }

    protected override void Use() => StartCoroutine(Work());

    IEnumerator Work()
    {
        current = this;
        player.InputBlocked = true;
        interactor.Allowed = false;
        if (knocking != null)
            knocking.Begin();
        Transform eyes = interactor.transform;
        Vector3 standing = eyes.localPosition;
        Quaternion looking = eyes.localRotation;
        Vector3 fromPosition = eyes.position;
        Quaternion fromRotation = eyes.rotation;
        Vector3 toPosition = transform.position + transform.forward * viewDistance;
        Quaternion toRotation = Quaternion.LookRotation(-transform.forward);
        glow.enabled = true;
        for (float t = 0f; t < 1f; t += Time.deltaTime / leanTime)
        {
            float k = Mathf.SmoothStep(0f, 1f, t);
            eyes.SetPositionAndRotation(Vector3.Lerp(fromPosition, toPosition, k), Quaternion.Slerp(fromRotation, toRotation, k));
            hands.Lowered = k;
            yield return null;
        }
        eyes.SetPositionAndRotation(toPosition, toRotation);
        hands.Lowered = 1f;
        keys.SetActive(true);
        heldStep = Vector2Int.one; // ignore a walking key that is already down
        repeatAt = float.MaxValue;
        Tint(chosen);

        // Runs after every Update, so the Esc that steps back doesn't also open the pause menu.
        bool solved = false;
        while (!solved)
        {
            yield return null;
            Turn();
            if (LeavePressed())
                break;
            if (!interact.WasPressedThisFrame())
                continue;
            solved = string.Concat(digits) == code;
            if (!solved)
                yield return Refuse();
        }

        Tint(-1);
        keys.SetActive(false);
        if (solved)
        {
            Story.Set("Unlocked: " + name);
            if (knocking != null)
                knocking.Stop();
            Play(openSound);
            Vector3 shut = shackle.localPosition;
            for (float t = 0f; t < 1f; t += Time.deltaTime / 0.12f)
            {
                shackle.localPosition = shut + Vector3.up * (0.014f * Mathf.Min(t, 1f));
                yield return null;
            }
            yield return new WaitForSeconds(0.45f);
        }
        for (float t = 0f; t < 1f; t += Time.deltaTime / leanTime)
        {
            float k = Mathf.SmoothStep(0f, 1f, t);
            eyes.SetPositionAndRotation(Vector3.Lerp(toPosition, fromPosition, k), Quaternion.Slerp(toRotation, fromRotation, k));
            hands.Lowered = 1f - k;
            yield return null;
        }
        eyes.localPosition = standing;
        eyes.localRotation = looking;
        LetGo();
        if (solved)
            yield return Fall();
    }

    void LetGo()
    {
        current = null;
        hands.Lowered = 0f;
        keys.SetActive(false);
        glow.enabled = false;
        interactor.Allowed = true;
        player.InputBlocked = false;
    }

    bool LeavePressed() => back.WasPressedThisFrame() || (Keyboard.current != null && Keyboard.current.escapeKey.wasPressedThisFrame);

    /// <summary>Reads left, right, up and down, with a pause and then repeats while held, and turns the wheels towards their numbers.</summary>
    void Turn()
    {
        Vector2 stick = move.ReadValue<Vector2>();
        var step = Mathf.Abs(stick.x) > Mathf.Abs(stick.y)
            ? new Vector2Int(stick.x > 0.5f ? 1 : stick.x < -0.5f ? -1 : 0, 0)
            : new Vector2Int(0, stick.y > 0.5f ? 1 : stick.y < -0.5f ? -1 : 0);
        bool act = step != heldStep;
        if (act)
            repeatAt = Time.time + 0.4f;
        else if (Time.time >= repeatAt)
        {
            act = true;
            repeatAt = Time.time + 0.16f;
        }
        heldStep = step;
        if (act && step.x != 0)
        {
            chosen = Mathf.Clamp(chosen + step.x, 0, wheels.Length - 1);
            Tint(chosen);
        }
        if (act && step.y != 0)
        {
            digits[chosen] = (digits[chosen] + step.y + 10) % 10;
            Play(turnSound);
        }
        for (int i = 0; i < wheels.Length; i++)
        {
            angles[i] = Mathf.MoveTowardsAngle(angles[i], digits[i] * 36f, 260f * Time.deltaTime);
            Pose(i);
        }
    }

    void Pose(int i) => wheels[i].localRotation = rests[i] * Quaternion.Euler(angles[i], 0f, 0f);

    IEnumerator Refuse()
    {
        tries++;
        Play(wrongSound);
        if (knocking != null)
            knocking.Faster();
        if (interactor.TryGetComponent(out PlayerFear fear))
            fear.Fear = Mathf.Max(fear.Fear, Mathf.Min(0.7f, tries * fearPerTry));
        Vector3 shut = shackle.localPosition;
        for (float t = 0f; t < 0.35f; t += Time.deltaTime)
        {
            shackle.localPosition = shut + Vector3.up * (0.003f * Mathf.Abs(Mathf.Sin(t * 34f)));
            yield return null;
        }
        shackle.localPosition = shut;
    }

    // It drops off its staple, everything is quiet, and then the door comes open.
    IEnumerator Fall()
    {
        float floor = Physics.Raycast(transform.position + transform.forward * 0.12f, Vector3.down, out RaycastHit hit, 3f, ~0, QueryTriggerInteraction.Ignore) ? hit.point.y + 0.02f : 0f;
        Vector3 position = transform.position;
        Quaternion hanging = transform.rotation, lying = hanging * Quaternion.Euler(-90f, 0f, 25f);
        float start = position.y, speed = 0f;
        while (position.y > floor)
        {
            speed += 9.8f * Time.deltaTime;
            position.y = Mathf.Max(position.y - speed * Time.deltaTime, floor);
            float k = Mathf.InverseLerp(start, floor, position.y);
            transform.SetPositionAndRotation(position + hanging * Vector3.forward * (0.12f * k), Quaternion.Slerp(hanging, lying, k));
            yield return null;
        }
        Play(dropSound);
        yield return new WaitForSeconds(silence);
        FreeDoor();
        door.SetOpen(true);
        onOpened.Invoke();
    }

    void FreeDoor()
    {
        if (door.TryGetComponent(out InteractablePart part))
            Destroy(part);
    }

    /// <summary>Lights up the wheel being turned. -1 for none.</summary>
    void Tint(int wheel)
    {
        for (int i = 0; i < faces.Length; i++)
        {
            tint.SetColor(BaseColorId, wheel < 0 || i == wheel ? Color.white : new Color(0.42f, 0.42f, 0.42f));
            faces[i].SetPropertyBlock(tint);
        }
    }

    void Play(AudioClip clip)
    {
        if (clip != null)
            AudioSource.PlayClipAtPoint(clip, transform.position, volume);
    }
}
