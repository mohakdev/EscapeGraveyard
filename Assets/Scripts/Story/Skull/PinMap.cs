using System;
using System.Collections;
using UnityEngine;
using UnityEngine.Events;
using UnityEngine.InputSystem;
using UnityEngine.UI;

/// <summary>The caretaker's map of the graveyard. The player leans in and pins five name tags to the places where they were laid, as his register
/// says. A wrong one drops out again. With the fifth, red thread runs from pin to pin and makes a star, and a drawer in the desk slides open.
/// Goes on the map, whose middle is its origin and whose forward (z) points out of the wall.</summary>
public class PinMap : Interactable
{
    [Serializable]
    struct Hole
    {
        public string name;
        [Tooltip("From the left edge of the picture to its right, and from the bottom to the top, 0 to 1.")]
        public Vector2 at;

        public Hole(string name, float u, float v)
        {
            this.name = name;
            at = new Vector2(u, v);
        }
    }

    [Serializable]
    struct Pin
    {
        [Tooltip("Where it lies in the scene is its place on the rail.")]
        public Transform model;
        [Tooltip("What is written on it, shown on screen.")]
        public string tag;
        [Tooltip("The hole it belongs in: its place in the list above, counted from 0.")]
        public int hole;

        public Pin(string tag, int hole)
        {
            model = null;
            this.tag = tag;
            this.hole = hole;
        }
    }

    [Header("The map")]
    [Tooltip("Width and height of the picture, in metres.")]
    [SerializeField] Vector2 size = new Vector2(1.5f, 1.86f);
    [SerializeField] Hole[] holes =
    {
        new Hole("Vane", 0.639f, 0.832f), new Hole("The nameless fifth", 0.891f, 0.456f), new Hole("Marsh", 0.783f, 0.105f),
        new Hole("Thorne", 0.370f, 0.193f), new Hole("Pike", 0.109f, 0.561f),
        new Hole("Guard room", 0.745f, 0.917f), new Hole("Sealed tomb", 0.674f, 0.588f), new Hole("Church", 0.565f, 0.225f),
        new Hole("Corner plot", 0.804f, 0.842f), new Hole("Crossing", 0.370f, 0.785f), new Hole("North-west lanes", 0.185f, 0.851f),
        new Hole("Wood path", 0.304f, 0.474f), new Hole("No one", 0.139f, 0.467f), new Hole("West lanes", 0.109f, 0.193f),
    };

    [Header("The pins")]
    [Tooltip("In the order the player takes them from the rail.")]
    [SerializeField] Pin[] pins = { new Pin("Vane", 0), new Pin("Thorne", 3), new Pin("Marsh", 2), new Pin("Pike", 4), new Pin("No name", 1) };
    [Tooltip("The point of a pin, in its model's own space.")]
    [SerializeField] Vector3 pinPoint;
    [Tooltip("The middle of its head, in the same space: where the fingers hold it and the thread goes round it.")]
    [SerializeField] Vector3 pinHead = new Vector3(0f, 0f, 0.035f);
    [Tooltip("How the model is turned when it sticks in the map, in degrees. 0 if its point is towards -z and the writing faces +z.")]
    [SerializeField] Vector3 pinAngles;
    [Tooltip("How far it goes in, in metres.")]
    [SerializeField] float pinDepth = 0.012f;
    [Tooltip("How far its point is from the map while the player chooses, in metres.")]
    [SerializeField] float hover = 0.07f;
    [Tooltip("How far beside and below the place it is meanwhile, in metres, so that the hand doesn't cover it. It points up at it.")]
    [SerializeField] Vector2 beside = new Vector2(0.012f, 0.03f);

    [Header("The thread")]
    [Tooltip("An empty object whose Mesh Renderer has the red thread's material. The mesh is made here.")]
    [SerializeField] MeshFilter thread;
    [Tooltip("The way it runs, as holes counted from 0, and back to the first.")]
    [SerializeField] int[] star = { 0, 2, 4, 1, 3 };
    [SerializeField] float threadThickness = 0.006f;
    [Tooltip("Seconds from one pin to the next.")]
    [SerializeField] float threadTime = 0.55f;

    [Header("The player")]
    [SerializeField] FirstPersonController player;
    [SerializeField] PlayerInteractor interactor;
    [SerializeField] PlayerHands hands;
    [Tooltip("Their hand holds the pins. Off, the pins move by themselves.")]
    [SerializeField] bool showHand = true;
    [Tooltip("Shown while the player is at the map: which keys do what.")]
    [SerializeField] GameObject keys;
    [Tooltip("Shows what is written on the pin in their hand.")]
    [SerializeField] Text tagText;
    [Tooltip("Metres from the eyes to the map: as they lean in, and with their eyes on one place.")]
    [SerializeField] float viewDistance = 1.15f, closeDistance = 0.82f;
    [Tooltip("The same at the end, to see all of the star.")]
    [SerializeField] float starDistance = 1.5f;
    [Tooltip("How far the eyes go along with the chosen place, 0 to 1.")]
    [SerializeField, Range(0f, 1f)] float drift = 0.62f;
    [Tooltip("Seconds to lean in, and to step back.")]
    [SerializeField] float leanTime = 0.7f;
    [Tooltip("Small light without shadows. It stays by the chosen place.")]
    [SerializeField] Light glow;
    [Tooltip("How uneasy each wrong place leaves the player, 0 to 1. It adds up, to 0.4 at most.")]
    [SerializeField, Range(0f, 1f)] float fearPerTry = 0.07f;

    [Header("What it opens")]
    [Tooltip("A drawer in the desk. Locked until then.")]
    [SerializeField] Openable drawer;
    [Tooltip("Seconds from having control again until it slides open.")]
    [SerializeField] float drawerDelay = 0.8f;
    [Tooltip("Runs as it opens. Not when a saved game is loaded.")]
    [SerializeField] UnityEvent onSolved = new UnityEvent();

    [Header("Sound")]
    [SerializeField] AudioClip moveSound;
    [SerializeField] AudioClip takeSound, rightSound, wrongSound, dropSound, threadSound;
    [SerializeField, Range(0f, 1f)] float volume = 0.7f;

    static PinMap current;

    const int Rings = 10, Sides = 5; // of each length of thread

    InputAction interact, move, back;
    Pose[] rests;
    Pose standing; // the eyes, from the player
    bool[] placed;
    int chosen, tries, taking;
    float repeatAt;
    Vector2Int heldStep;
    Transform eyes;
    Vector3 aim, eased; // where the eyes are drawn to, on the map; twice eased, so they start as softly as they stop
    float near, nearEased;
    bool atMap;
    Mesh mesh;
    Vector3[] corners, outwards;

    /// <summary>True while the player is at the map, so other scripts leave the keys alone.</summary>
    public static bool IsOpen => current != null;

    /// <summary>Remembered by the object's name.</summary>
    public bool IsSolved => Story.Has("Unlocked: " + name);

    public override string Prompt => "Press E to look closer";
    public override bool CanInteract => !IsSolved && current == null;
    public override float Reach => 2.2f;

    /// <summary>Where the thread goes round this pin once it is in its right place, in world space. Counted from 0, in the order on the rail.</summary>
    public Vector3 PinWorld(int pin) => Knot(pins[pin].hole);

    // The viewer looks along -z, so their right is this object's -x.
    Vector3 Spot(int hole) => new Vector3((0.5f - holes[hole].at.x) * size.x, (holes[hole].at.y - 0.5f) * size.y, 0f);

    Quaternion Upright => transform.rotation * Quaternion.Euler(pinAngles);

    // The pin with its point this far in front of a spot on the map.
    Pose Before(Vector3 spot, float away) => new Pose(transform.TransformPoint(spot + Vector3.forward * away) - Upright * pinPoint, Upright);

    Vector3 Knot(int hole) => Before(Spot(hole), -pinDepth).position + Upright * pinHead;

    void Awake()
    {
        interact = InputSystem.actions.FindAction("Player/Interact", throwIfNotFound: true);
        move = InputSystem.actions.FindAction("Player/Move", throwIfNotFound: true);
        back = InputSystem.actions.FindAction("Player/Crouch", throwIfNotFound: true);
        eyes = interactor.transform;
        placed = new bool[pins.Length];
        rests = Array.ConvertAll(pins, pin => new Pose(pin.model.position, pin.model.rotation));
        MakeThread();
        keys.SetActive(false);
        if (tagText != null)
            tagText.text = "";
        glow.enabled = false;
    }

    void Start()
    {
        if (drawer != null)
            drawer.Locked = !IsSolved;
        if (!IsSolved)
            return;
        // Solved in the saved game: everything is as it was left.
        for (int i = 0; i < pins.Length; i++)
        {
            placed[i] = true;
            Put(i, Before(Spot(pins[i].hole), -pinDepth));
        }
        Pull(star.Length);
        // Open at once, and without a sound.
        if (drawer != null)
            drawer.OpenAlong(new AnimationCurve(new Keyframe(0f, 1f)), null);
    }

    void OnDisable()
    {
        // Switching off only the script wouldn't stop them.
        StopAllCoroutines();
        if (current != this)
            return;
        LetGo();
        for (int i = 0; i < pins.Length; i++)
            if (!placed[i] && pins[i].model != null)
                Put(i, rests[i]);
    }

    void OnDestroy()
    {
        if (mesh != null)
            Destroy(mesh);
    }

    protected override void Use() => StartCoroutine(Work());

    IEnumerator Work()
    {
        current = this;
        player.InputBlocked = true;
        interactor.Allowed = false;
        standing = new Pose(eyes.localPosition, eyes.localRotation);
        var from = new Pose(eyes.position, eyes.rotation);
        aim = eased = Vector3.zero;
        near = nearEased = 0f;
        heldStep = Vector2Int.one; // ignore a walking key that is already down
        repeatAt = float.MaxValue;

        for (float t = 0f; t < 1f; t += Time.deltaTime / leanTime)
        {
            float k = Mathf.SmoothStep(0f, 1f, t);
            Pose at = View(0f);
            eyes.SetPositionAndRotation(Vector3.Lerp(from.position, at.position, k), Quaternion.Slerp(from.rotation, at.rotation, k));
            hands.Lowered = k;
            yield return null;
        }
        hands.Lowered = 1f;
        atMap = true;
        keys.SetActive(true);

        // Runs after every Update, so the Esc that steps back doesn't also open the pause menu.
        bool left = false;
        for (int pin = Next(); pin >= 0 && !left; pin = Next())
        {
            chosen = NearestFree(Vector3.zero);
            yield return Take(pin);
            Vector3 free = Spot(chosen);
            while (true)
            {
                yield return null;
                if (LeavePressed())
                {
                    left = true;
                    Drop();
                    StartCoroutine(PutBack(pin));
                    break;
                }
                Choose();
                Vector3 target = Spot(chosen);
                // It hangs in the hand: quick to follow, and never quite still.
                free = Vector3.Lerp(free, target, 1f - Mathf.Exp(-11f * Time.deltaTime));
                Pose at = Hover(free);
                Put(pin, at);
                Gaze(target, 1f);
                if (!interact.WasPressedThisFrame())
                    continue;
                bool right = chosen == pins[pin].hole;
                yield return Push(pin, at, right);
                if (right)
                {
                    placed[pin] = true;
                    break;
                }
                yield return FallOut(pin);
                free = Spot(chosen);
            }
        }

        keys.SetActive(false);
        Name("");
        glow.enabled = false;
        bool solved = Next() < 0;
        if (solved)
            yield return Tie();

        var gone = new Pose(eyes.position, eyes.rotation);
        atMap = false;
        for (float t = 0f; t < 1f; t += Time.deltaTime / leanTime)
        {
            float k = Mathf.SmoothStep(0f, 1f, t);
            eyes.SetPositionAndRotation(Vector3.Lerp(gone.position, from.position, k), Quaternion.Slerp(gone.rotation, from.rotation, k));
            hands.Lowered = 1f - k;
            yield return null;
        }
        LetGo();
        if (!solved)
            yield break;
        Story.Set("Unlocked: " + name);
        if (drawer != null)
            drawer.Locked = false;
        yield return new WaitForSeconds(drawerDelay);
        if (drawer != null)
            drawer.SetOpen(true);
        onSolved.Invoke();
    }

    // Gives the player back, also if this stops halfway.
    void LetGo()
    {
        current = null;
        atMap = false;
        Drop();
        if (eyes != null)
        {
            eyes.localPosition = standing.position;
            eyes.localRotation = standing.rotation;
        }
        if (hands != null)
            hands.Lowered = 0f;
        if (keys != null)
            keys.SetActive(false);
        Name("");
        if (glow != null)
            glow.enabled = false;
        if (interactor != null)
            interactor.Allowed = true;
        if (player != null)
            player.InputBlocked = false;
    }

    bool LeavePressed() => back.WasPressedThisFrame() || (Keyboard.current != null && Keyboard.current.escapeKey.wasPressedThisFrame);

    // The next pin on the rail, or -1.
    int Next() => Array.IndexOf(placed, false);

    // ---- choosing

    /// <summary>Reads left, right, up and down, with a pause and then repeats while held, and goes to the nearest free hole that way.</summary>
    void Choose()
    {
        Vector2 stick = move.ReadValue<Vector2>();
        var step = Mathf.Abs(stick.x) > Mathf.Abs(stick.y)
            ? new Vector2Int(stick.x > 0.5f ? 1 : stick.x < -0.5f ? -1 : 0, 0)
            : new Vector2Int(0, stick.y > 0.5f ? 1 : stick.y < -0.5f ? -1 : 0);
        bool act = step != heldStep;
        if (act)
            repeatAt = Time.time + 0.42f;
        else if (Time.time >= repeatAt)
        {
            act = true;
            repeatAt = Time.time + 0.24f;
        }
        heldStep = step;
        if (!act || step == Vector2Int.zero)
            return;
        int next = Towards(chosen, step);
        if (next == chosen)
            return;
        chosen = next;
        Play(moveSound, Spot(chosen), 0.4f);
    }

    // Straight ahead counts for more than near.
    int Towards(int hole, Vector2Int step)
    {
        Vector2 here = Seen(hole), way = step;
        int best = hole;
        float least = float.MaxValue;
        for (int i = 0; i < holes.Length; i++)
        {
            if (i == hole || IsTaken(i))
                continue;
            Vector2 to = Seen(i) - here;
            float along = Vector2.Dot(to, way), beside = Mathf.Abs(to.x * way.y - to.y * way.x);
            if (along < 0.02f || beside > along * 2.6f)
                continue;
            float cost = along + beside * 1.7f;
            if (cost >= least)
                continue;
            least = cost;
            best = i;
        }
        return best;
    }

    // In metres, as the viewer sees it: right and up.
    Vector2 Seen(int hole) => Vector2.Scale(holes[hole].at, size);

    bool IsTaken(int hole)
    {
        for (int i = 0; i < pins.Length; i++)
            if (placed[i] && pins[i].hole == hole)
                return true;
        return false;
    }

    int NearestFree(Vector3 spot)
    {
        int best = 0;
        float least = float.MaxValue;
        for (int i = 0; i < holes.Length; i++)
        {
            float far = (Spot(i) - spot).sqrMagnitude;
            if (far >= least || IsTaken(i))
                continue;
            least = far;
            best = i;
        }
        return best;
    }

    // ---- the pins

    void Put(int pin, Pose at) => pins[pin].model.SetPositionAndRotation(at.position, at.rotation);

    Pose Hover(Vector3 spot)
    {
        float now = Time.time;
        spot += new Vector3(beside.x + 0.0022f * Mathf.Sin(now * 1.3f), -beside.y + 0.0025f * Mathf.Sin(now * 1.7f), 0f);
        Pose at = Before(spot, hover + 0.004f * Mathf.Sin(now * 1.9f));
        Vector3 point = at.position + at.rotation * pinPoint;
        at.rotation = transform.rotation * Quaternion.Euler(18f, 0f, 2.5f * Mathf.Sin(now * 1.5f)) * Quaternion.Euler(pinAngles);
        at.position = point - at.rotation * pinPoint;
        return at;
    }

    // The hand comes up to where the pin lies, and brings it to the chosen hole.
    IEnumerator Take(int pin)
    {
        taking = pin;
        Transform model = pins[pin].model;
        var from = new Pose(model.position, model.rotation);
        Vector3 lying = transform.InverseTransformPoint(from.position);
        const float reach = 0.34f, lift = 0.5f;
        if (showHand && ReachingHand.Current != null)
            ReachingHand.Current.Take(ReachingHand.Shape.Key, Fingers, reach);
        for (float t = 0f; t < reach; t += Time.deltaTime)
        {
            Gaze(Vector3.Lerp(lying, Spot(chosen), 0.35f), 0.3f);
            yield return null;
        }
        Name(pins[pin].tag);
        Play(takeSound, lying, 0.6f);
        for (float t = 0f; t < lift; t += Time.deltaTime)
        {
            float k = Mathf.SmoothStep(0f, 1f, t / lift);
            Pose to = Hover(Spot(chosen));
            Vector3 position = Vector3.Lerp(from.position, to.position, k) + transform.forward * (0.09f * Mathf.Sin(k * Mathf.PI));
            Put(pin, new Pose(position, Quaternion.Slerp(from.rotation, to.rotation, k)));
            Gaze(Spot(chosen), k);
            yield return null;
        }
    }

    // How the hand holds the pin: its head between finger and thumb, pointing into the map.
    Pose Fingers()
    {
        Transform model = pins[taking].model;
        Vector3 into = model.rotation * Quaternion.Inverse(Quaternion.Euler(pinAngles)) * Vector3.back;
        return new Pose(model.TransformPoint(pinHead), Quaternion.LookRotation(into, transform.up));
    }

    void Drop()
    {
        if (showHand && ReachingHand.Current != null)
            ReachingHand.Current.Release();
    }

    // Back a little, and in. The tag swings on it afterwards.
    IEnumerator Push(int pin, Pose from, bool right)
    {
        const float draw = 0.13f, thrust = 0.09f;
        Vector3 spot = Spot(chosen);
        Pose drawn = Before(spot, hover * 1.45f), into = Before(spot, -pinDepth);
        for (float t = 0f; t < draw + thrust; t += Time.deltaTime)
        {
            float k = Mathf.InverseLerp(draw, draw + thrust, t);
            Pose a = t < draw ? from : drawn, b = t < draw ? drawn : into;
            float part = t < draw ? Mathf.SmoothStep(0f, 1f, t / draw) : k * k;
            Put(pin, new Pose(Vector3.Lerp(a.position, b.position, part), Quaternion.Slerp(a.rotation, b.rotation, part)));
            Gaze(spot, 1f + 0.35f * k);
            yield return null;
        }
        Put(pin, into);
        Play(right ? rightSound : wrongSound, spot, 1f);
        float swing = right ? 0.5f : 0.38f;
        for (float t = 0f; t < swing; t += Time.deltaTime)
        {
            if (t > 0.14f)
                Drop();
            // The right one holds. The wrong one works loose and hangs its head.
            float loose = right ? 0f : t / swing;
            float shiver = Mathf.Sin(t * (right ? 38f : 52f)) * (right ? 7f * Mathf.Exp(-9f * t) : 5f + 6f * loose);
            Pose at = into;
            at.position += transform.forward * (pinDepth * 0.9f * loose * loose);
            at.rotation = transform.rotation * Quaternion.Euler(24f * loose * loose, 0f, shiver) * Quaternion.Euler(pinAngles);
            // It turns about its point.
            at.position += (into.rotation * pinPoint) - (at.rotation * pinPoint);
            Put(pin, at);
            Gaze(spot, 1f + 0.35f * (1f - t / swing));
            yield return null;
        }
        if (right)
            Put(pin, into);
    }

    // It drops onto the rail, bounces once, and the hand goes after it.
    IEnumerator FallOut(int pin)
    {
        tries++;
        if (interactor.TryGetComponent(out PlayerFear fear))
            fear.Fear = Mathf.Max(fear.Fear, Mathf.Min(0.4f, tries * fearPerTry));
        Transform model = pins[pin].model;
        Vector3 position = transform.InverseTransformPoint(model.position), rail = transform.InverseTransformPoint(rests[pin].position);
        Quaternion turn = model.rotation;
        float start = position.y, speed = 0f, across = UnityEngine.Random.Range(-0.05f, 0.05f), side = Mathf.Sign(across);
        bool bounced = false;
        for (float t = 0f; t < 1.5f; t += Time.deltaTime)
        {
            speed -= 9.8f * Time.deltaTime;
            position.y += speed * Time.deltaTime;
            position.x += across * Time.deltaTime;
            float down = Mathf.InverseLerp(start, rail.y, position.y);
            position.z = Mathf.Lerp(position.z, rail.z, 1f - Mathf.Exp(-9f * Time.deltaTime));
            turn = Quaternion.AngleAxis(side * (bounced ? 200f : 420f) * Time.deltaTime, transform.forward) * turn;
            Quaternion lying = Quaternion.AngleAxis(side * 14f, transform.forward) * rests[pin].rotation;
            bool landed = position.y <= rail.y && speed < 0f;
            if (landed)
            {
                position.y = rail.y;
                Play(dropSound, position, bounced ? 0.3f : 1f);
            }
            Put(pin, new Pose(transform.TransformPoint(position), Quaternion.Slerp(turn, lying, landed ? 1f : bounced ? 0.7f : down * 0.4f)));
            Gaze(Vector3.Lerp(Spot(chosen), position, 0.5f * down), 1f - 0.6f * down);
            yield return null;
            if (landed && bounced)
                break;
            if (landed)
            {
                bounced = true;
                speed = Mathf.Min(-speed * 0.24f, 0.7f);
            }
        }
        for (float t = 0f; t < 0.25f; t += Time.deltaTime)
        {
            Gaze(Vector3.Lerp(Spot(chosen), rail, 0.4f), 0.4f);
            yield return null;
        }
        yield return Take(pin);
    }

    // They step back without having placed it.
    IEnumerator PutBack(int pin)
    {
        Transform model = pins[pin].model;
        var from = new Pose(model.position, model.rotation);
        for (float t = 0f; t < 1f; t += Time.deltaTime / 0.35f)
        {
            float k = t * t;
            Put(pin, new Pose(Vector3.Lerp(from.position, rests[pin].position, k), Quaternion.Slerp(from.rotation, rests[pin].rotation, k)));
            yield return null;
        }
        Put(pin, rests[pin]);
    }

    // ---- the eyes

    // 0 at the whole map, 1 close to where they are drawn.
    Pose View(float further)
    {
        Vector3 spot = eased * drift;
        float now = Time.time;
        var at = new Vector3(spot.x + 0.006f * Mathf.Sin(now * 0.9f), spot.y + 0.006f * Mathf.Sin(now * 1.6f), Mathf.LerpUnclamped(viewDistance, closeDistance, nearEased) + further);
        Vector3 look = Vector3.Lerp(spot, eased, 0.5f);
        look.z = 0f;
        return new Pose(transform.TransformPoint(at), transform.rotation * Quaternion.LookRotation(look - at));
    }

    /// <summary>One frame of the eyes on their way to a spot on the map, and the small light with them.</summary>
    void Gaze(Vector3 spot, float close)
    {
        float k = 1f - Mathf.Exp(-6.5f * Time.deltaTime);
        spot.z = 0f;
        aim = Vector3.Lerp(aim, spot, k);
        eased = Vector3.Lerp(eased, aim, k);
        near = Mathf.Lerp(near, close, k);
        nearEased = Mathf.Lerp(nearEased, near, k);
        if (!atMap)
            return;
        Pose at = View(0f);
        eyes.SetPositionAndRotation(at.position, at.rotation);
        glow.enabled = true;
        glow.transform.position = transform.TransformPoint(aim + new Vector3(0f, 0.05f, 0.3f));
    }

    // ---- the thread

    // From pin to pin by itself, while the player looks on from further away.
    IEnumerator Tie()
    {
        Drop();
        Pose from = new Pose(eyes.position, eyes.rotation);
        float total = 0.5f + star.Length * threadTime + 1.1f;
        int pulled = 0;
        for (float t = 0f; t < total; t += Time.deltaTime)
        {
            float length = Mathf.Clamp((t - 0.5f) / threadTime, 0f, star.Length);
            if (pulled < star.Length && length > pulled)
            {
                Play(threadSound, Spot(star[pulled]), 1f);
                pulled++;
            }
            Pull(length);
            // The eyes only just follow the end of it.
            int leg = Mathf.Min((int)length, star.Length - 1);
            Vector3 end = Vector3.Lerp(Spot(star[leg]), Spot(star[(leg + 1) % star.Length]), Mathf.SmoothStep(0f, 1f, length - leg));
            float k = 1f - Mathf.Exp(-3f * Time.deltaTime);
            aim = Vector3.Lerp(aim, end * (length < star.Length ? 0.3f : 0f), k);
            eased = Vector3.Lerp(eased, aim, k);
            nearEased = Mathf.Lerp(nearEased, 0f, k);
            Pose at = View(starDistance - viewDistance);
            float back = Mathf.SmoothStep(0f, 1f, t / 0.9f);
            eyes.SetPositionAndRotation(Vector3.Lerp(from.position, at.position, back), Quaternion.Slerp(from.rotation, at.rotation, back));
            yield return null;
        }
        Pull(star.Length);
    }

    void MakeThread()
    {
        int count = star.Length * Rings * Sides;
        corners = new Vector3[count];
        outwards = new Vector3[count];
        var triangles = new int[star.Length * (Rings - 1) * Sides * 6];
        for (int leg = 0, n = 0; leg < star.Length; leg++)
        {
            for (int ring = 0; ring < Rings - 1; ring++)
            {
                for (int side = 0; side < Sides; side++)
                {
                    int a = (leg * Rings + ring) * Sides + side, b = (leg * Rings + ring) * Sides + (side + 1) % Sides;
                    triangles[n++] = a;
                    triangles[n++] = b;
                    triangles[n++] = a + Sides;
                    triangles[n++] = a + Sides;
                    triangles[n++] = b;
                    triangles[n++] = b + Sides;
                }
            }
        }
        mesh = new Mesh { name = "Red Thread", hideFlags = HideFlags.DontSave };
        mesh.MarkDynamic();
        mesh.vertices = corners;
        mesh.uv = new Vector2[count];
        mesh.triangles = triangles;
        thread.sharedMesh = mesh;
        Pull(0f);
    }

    /// <summary>Shows this much of the thread, in lengths from pin to pin.</summary>
    void Pull(float length)
    {
        Transform space = thread.transform;
        Vector3 outward = transform.forward;
        for (int leg = 0; leg < star.Length; leg++)
        {
            Vector3 from = Knot(star[leg]), to = Knot(star[(leg + 1) % star.Length]);
            // Each length lies on top of the last, so they don't cut through one another.
            from += outward * (threadThickness * 0.5f * leg);
            to += outward * (threadThickness * 0.5f * leg);
            Vector3 along = (to - from).normalized, side = Vector3.Cross(outward, along);
            float shown = Mathf.Clamp01(length - leg), run = Mathf.SmoothStep(0f, 1f, shown);
            // The end comes away from the map on its way, and the thread is slack until it is pulled tight.
            float slack = shown <= 0f ? 0f : Mathf.Lerp(0.035f, 0.004f, shown * shown * shown), lift = 0.05f * Mathf.Sin(run * Mathf.PI);
            for (int ring = 0; ring < Rings; ring++)
            {
                float part = ring / (Rings - 1f), at = part * run;
                Vector3 middle = Vector3.Lerp(from, to, at) - transform.up * (4f * slack * part * (1f - part)) + outward * (lift * part * part);
                for (int i = 0; i < Sides; i++)
                {
                    float angle = i * Mathf.PI * 2f / Sides;
                    Vector3 away = side * Mathf.Cos(angle) + outward * Mathf.Sin(angle);
                    int n = (leg * Rings + ring) * Sides + i;
                    corners[n] = space.InverseTransformPoint(middle + away * (shown > 0f ? threadThickness * 0.5f : 0f));
                    outwards[n] = space.InverseTransformDirection(away);
                }
            }
        }
        mesh.vertices = corners;
        mesh.normals = outwards;
        mesh.RecalculateBounds();
        thread.gameObject.SetActive(length > 0f);
    }

    // ---- small things

    void Name(string tag)
    {
        if (tagText != null)
            tagText.text = tag;
    }

    void Play(AudioClip clip, Vector3 spot, float loud)
    {
        if (clip != null)
            AudioSource.PlayClipAtPoint(clip, transform.TransformPoint(spot), volume * loud);
    }

    void OnDrawGizmosSelected()
    {
        Gizmos.matrix = transform.localToWorldMatrix;
        Gizmos.color = new Color(1f, 0.5f, 0.2f);
        Gizmos.DrawWireCube(Vector3.zero, new Vector3(size.x, size.y, 0f));
        for (int i = 0; i < holes.Length; i++)
        {
            Gizmos.color = Array.Exists(pins, pin => pin.hole == i) ? new Color(0.9f, 0.15f, 0.1f) : new Color(0.7f, 0.7f, 0.7f);
            Gizmos.DrawWireSphere(Spot(i), 0.015f);
        }
        Gizmos.color = new Color(0.9f, 0.15f, 0.1f);
        for (int i = 0; i < star.Length; i++)
            Gizmos.DrawLine(Spot(star[i]), Spot(star[(i + 1) % star.Length]));
    }

    // The editor keeps static values between runs, so clear it.
    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
    static void ClearStatics() => current = null;
}
