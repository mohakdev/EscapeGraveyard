using System;
using System.Collections;
using UnityEngine;
using UnityEngine.Events;
using UnityEngine.InputSystem;
using UnityEngine.UI;

/// <summary>The grave of no one. With the shovel, the player lays the torch in the grass and digs, one stroke for each press of E, until the
/// floor falls away and bares the steps. Every moment of a stroke is worked out from the time alone, so any of them can be looked at in the
/// editor. Goes on the grave, with a collider for the player to point at.</summary>
public class DigSite : Interactable
{
    [Serializable]
    struct Hold
    {
        [Tooltip("Metres to the right, up and ahead.")]
        public Vector3 position;
        [Tooltip("Degrees the blade points down, to the right, and is rolled over.")]
        public Vector3 angles;

        public Hold(float x, float y, float z, float down, float right, float over)
        {
            position = new Vector3(x, y, z);
            angles = new Vector3(down, right, over);
        }
    }

    [Serializable]
    struct Arm
    {
        [Tooltip("Pivot at the wrist, the arm along its -z.")]
        public Transform sleeve;
        [Tooltip("Middle of the wrist, in the shovel's own space.")]
        public Vector3 wrist;
        [Tooltip("Where the arm comes from, in metres from the eyes.")]
        public Vector3 shoulder;
    }

    // One press of E.
    struct Stroke
    {
        public int number; // counted from 1
        public Vector3 bite; // where the edge of the blade goes in
        public Vector3 eyesFrom, eyes;
        public Pose shovelFrom;
        public Quaternion lookFrom;
        public Vector3 loose; // no two are quite the same, in degrees
        public float push; // how far the boot drives it in
        public float shock; // how hard it stops
    }

    [Header("When")]
    [SerializeField] Chapter from = Chapter.DevilsGrave;
    [Tooltip("What the player must have, in the words the story remembers it by.")]
    [SerializeField] string needs = "Taken: Shovel";
    [SerializeField] string digPrompt = "Press E to dig";
    [Tooltip("The hint before that chapter.")]
    [SerializeField] string lookPrompt = "Press E to look";
    [Tooltip("Shown on screen before that chapter, and without the shovel.")]
    [SerializeField] string tooSoon = "HERE LIES NO ONE. That's odd.", noShovel = "I need something to dig with";

    [Header("The player")]
    [SerializeField] FirstPersonController player;
    [SerializeField] PlayerInteractor interactor;
    [SerializeField] PlayerHands arms;
    [SerializeField] PlayerFear fear;
    [Tooltip("The torch they carry.")]
    [SerializeField] Flashlight flashlight;
    [Tooltip("The hint in the middle of the screen, the same as the interactor's.")]
    [SerializeField] Text prompt;
    [Tooltip("Where their feet are while they dig, on the ground, facing the headstone.")]
    [SerializeField] Transform standAt;
    [Tooltip("Height of the camera above their feet when they stand, in metres.")]
    [SerializeField] float eyeHeight = 1.65f;
    [Tooltip("The torch lying in the grass, with a light of its own that shines on the grave. Where it is in the scene is where it is laid.")]
    [SerializeField] Transform torchOnGround;

    [Header("The shovel, in both hands")]
    [Tooltip("Off until it is needed. A child of the camera. Its origin is at the lower hand, z towards the blade.")]
    [SerializeField] Transform shovel;
    [Tooltip("From the lower hand to the edge of the blade, in metres.")]
    [SerializeField] float bladeLength = 0.75f;
    [Tooltip("The lower hand's arm, then the upper one's.")]
    [SerializeField] Arm[] sleeves =
    {
        new Arm { wrist = new Vector3(-0.05f, 0f, -0.09f), shoulder = new Vector3(-0.3f, -0.42f, -0.12f) },
        new Arm { wrist = new Vector3(0.05f, 0f, -0.46f), shoulder = new Vector3(0.32f, -0.42f, -0.12f) },
    };
    [Tooltip("Earth on the blade, a child of the shovel. Shown while there is any.")]
    [SerializeField] Transform load;

    [Header("Each stroke: seconds from the press")]
    [Tooltip("Lifted and swung back.")]
    [SerializeField] float backAt = 0.22f;
    [Tooltip("The blade goes in.")]
    [SerializeField] float inAt = 0.38f;
    [Tooltip("The boot has driven it down.")]
    [SerializeField] float sunkAt = 0.56f;
    [Tooltip("Levered out, with earth on it.")]
    [SerializeField] float leveredAt = 0.8f;
    [Tooltip("The earth flies.")]
    [SerializeField] float thrownAt = 1.1f;
    [Tooltip("Ready for the next.")]
    [SerializeField] float readyAt = 1.25f;

    [Header("How the shovel is held. Lower hand, from the eyes")]
    [SerializeField] Hold ready = new Hold(0.1f, -0.64f, 0.44f, 24f, -16f, 0f);
    [SerializeField] Hold back = new Hold(0.19f, -0.56f, 0.34f, 34f, -18f, 6f);
    [Tooltip("On the way up and over to the heap. For a heap on the left; one on the right mirrors it.")]
    [SerializeField] Hold lifted = new Hold(-0.04f, -0.62f, 0.42f, 6f, -36f, 4f);
    [SerializeField] Hold thrown = new Hold(-0.24f, -0.55f, 0.42f, -8f, -66f, -58f);

    [Tooltip("At their side, while they look down the steps.")]
    [SerializeField] Hold hanging = new Hold(0.36f, -0.74f, 0.4f, 46f, 34f, 12f);

    [Header("In the earth. Edge of the blade, from where it goes in")]
    [SerializeField] Hold thrust = new Hold(0f, 0f, 0f, 45f, -20f, 3f);
    [SerializeField] Hold sunk = new Hold(0f, 0f, 0f, 44f, -21f, 2f);
    [SerializeField] Hold levered = new Hold(0.01f, 0.2f, 0.02f, 16f, -15f, 0f);

    [Header("The digging")]
    [SerializeField] GraveEarth earth;
    [Tooltip("One for each stroke, in order: metres across, along from the pit's south end, and how deep a bite. The last one goes through.")]
    [SerializeField] Vector3[] bites =
    {
        new Vector3(-0.28f, 0.46f, 0.2f), new Vector3(0.29f, 0.4f, 0.2f), new Vector3(-0.04f, 0.98f, 0.21f),
        new Vector3(0.06f, 0.2f, 0.2f), new Vector3(0.33f, 0.92f, 0.2f), new Vector3(-0.33f, 0.88f, 0.21f),
        new Vector3(0.18f, 1.26f, 0.22f), new Vector3(-0.3f, 0.6f, 0.2f), new Vector3(0.02f, 0.86f, 0.17f),
        new Vector3(0.31f, 0.62f, 0.21f), new Vector3(-0.2f, 1.24f, 0.24f), new Vector3(0.02f, 1.02f, 0.2f),
    };
    [Tooltip("Width and length of a bite, in metres. More than one blade takes, so that twelve make a grave.")]
    [SerializeField] Vector2 biteSize = new Vector2(0.6f, 0.78f);
    [Tooltip("How far the boot drives the blade in, in metres.")]
    [SerializeField] float push = 0.1f;
    [Tooltip("The stroke that scrapes on the first step, and the one that knocks on something hollow. Counted from 1.")]
    [SerializeField] int woodAt = 4, hollowAt = 9;
    [Tooltip("Shown on screen at the first of those.")]
    [SerializeField] string woodMessage = "There's a step under here.";
    [Tooltip("Seconds they don't move after the second.")]
    [SerializeField] float freeze = 0.9f;
    [Tooltip("The heap beside the grave. It grows to the size it has in the scene, and earth is thrown towards it.")]
    [SerializeField] Transform heap;
    [Tooltip("A burst of earth, in world space, flying along its z. It is moved to the blade.")]
    [SerializeField] ParticleSystem spray;

    [Header("The eyes, in metres")]
    [Tooltip("How far behind the bite they are, and the furthest they go forward from Stand At for it.")]
    [SerializeField] float standOff = 0.74f, furthest = 1.15f;
    [Tooltip("How much lower than standing.")]
    [SerializeField] float bend = 0.24f;
    [Tooltip("How far beyond the bite they look.")]
    [SerializeField] float lookBeyond = 0.24f;

    [Header("The floor falls in")]
    [SerializeField] float collapseTime = 1.9f;
    [Tooltip("Seconds they look down the steps.")]
    [SerializeField] float lookTime = 3f;
    [Tooltip("How far they start back, in metres.")]
    [SerializeField] float stepBack = 0.45f;
    [Tooltip("What they look at: down on the steps.")]
    [SerializeField] Transform lookDown;
    [SerializeField] ParticleSystem[] dust = {};
    [Tooltip("Cold light from down there. Off until then.")]
    [SerializeField] Light below;
    [Tooltip("The basement's drone, and how loud it is while they look. Afterwards it is as loud as before.")]
    [SerializeField] AudioSource drone;
    [SerializeField, Range(0f, 1f)] float droneRaised = 1f;

    [Header("Before and after")]
    [Tooltip("They keep the player out of the pit until it is dug.")]
    [SerializeField] Collider[] blocker = {};
    [Tooltip("There once it is dug, such as the shovel left lying.")]
    [SerializeField] GameObject[] whenDug = {};
    [Tooltip("Gone once it is dug.")]
    [SerializeField] GameObject[] untilDug = {};
    [Tooltip("Runs as the player has control again. Not when a saved game is loaded.")]
    [SerializeField] UnityEvent onDug = new UnityEvent();

    [Header("Sound")]
    [Tooltip("In the pit.")]
    [SerializeField] AudioSource sounds;
    [Tooltip("One of these each time, never the same twice running.")]
    [SerializeField] AudioClip[] thrustSounds = {}, throwSounds = {};
    [SerializeField] AudioClip liftSound, woodSound, hollowSound, collapseSound;
    [Tooltip("The torch is put down or picked up, and the shovel comes up.")]
    [SerializeField] AudioClip torchSound, shovelSound;

    [Header("To look at one moment in the editor")]
    [Tooltip("Which bite.")]
    [SerializeField, Min(1)] int previewBite = 1;
    [Tooltip("How far through the stroke. It moves the real camera and shovel: put it back to 0 before saving.")]
    [SerializeField, Range(0f, 1f)] float previewStroke;

    const string DugId = "Dug: The Devil's Grave";

    CharacterController body;
    Transform eyes;
    Camera view;
    Light torch, groundLight;
    InputAction interact, crouch;
    Pose torchRest;
    Vector3 heapSize = Vector3.one, loadSize = Vector3.one;
    float normalView, belowStrength, droneUsual, heapShown, narrow;
    int done, throws; // for as long as the scene is loaded
    bool digging, bent, fallingIn, hushed; // bent: the eyes are ours, and no longer the player's

    static bool Dug => Story.Has(DugId);

    public override string Prompt => Story.Chapter < from ? lookPrompt : digPrompt;
    public override bool CanInteract => !digging && !Dug;

    // ---- before

    void Awake()
    {
        interact = InputSystem.actions.FindAction("Player/Interact", throwIfNotFound: true);
        crouch = InputSystem.actions.FindAction("Player/Crouch", throwIfNotFound: true);
        body = player.GetComponent<CharacterController>();
        eyes = interactor.transform;
        view = eyes.GetComponent<Camera>();
        normalView = view.fieldOfView;
        torch = flashlight.GetComponent<Light>();
        torchRest = new Pose(torchOnGround.position, torchOnGround.rotation);
        groundLight = torchOnGround.GetComponentInChildren<Light>(true);
        if (heap != null)
            heapSize = heap.localScale;
        if (load != null)
            loadSize = load.localScale;
        if (below != null)
            belowStrength = below.intensity;
        if (drone != null)
            droneUsual = drone.volume;
        torchOnGround.gameObject.SetActive(false);
        shovel.gameObject.SetActive(false);
        ShowLoad(0f);
    }

    void Start()
    {
        // Dug in the saved game: the steps lie bare.
        if (Dug)
            earth.Restore(true);
        SetDug(Dug);
        Shine(Dug ? 1f : 0f);
        Pile(Dug ? 1f : 0f);
    }

    void OnDisable()
    {
        StopAllCoroutines(); // switching off only the script wouldn't
        // Never leave them at a pit that nobody can finish.
        if (fallingIn)
            Finish();
        Release();
        if (hushed)
            Calm();
    }

    void Update()
    {
        if (heapShown < Heaped)
            Pile(Mathf.MoveTowards(heapShown, Heaped, Time.deltaTime * 0.25f));
    }

    // The first throws show most.
    float Heaped => throws <= 0 ? heapShown : Mathf.Lerp(0.05f, 1f, Mathf.Pow((float)throws / bites.Length, 0.5f));

    protected override void Use()
    {
        if (Story.Chapter < from)
            ScreenMessage.Show(tooSoon);
        else if (!Story.Has(needs))
            ScreenMessage.Show(noShovel);
        else
            StartCoroutine(Dig());
    }

    // ---- the whole of it

    IEnumerator Dig()
    {
        digging = true;
        player.InputBlocked = true;
        interactor.enabled = false; // the prompt is ours now
        yield return Walk();
        bent = true;
        Stroke stroke = Plan(done + 1);
        yield return LayTorch(At(stroke, readyAt));
        yield return Raise(stroke);

        // Each press is one stroke. One that comes a little early is remembered, so a steady rhythm flows.
        bool next = false;
        for (float waited = 0f; done < bites.Length;)
        {
            if (!next)
            {
                Hint(done < 2);
                Rest(stroke, waited);
                yield return null;
                waited += Time.deltaTime;
                next = interact.WasPressedThisFrame();
                if (!next && crouch.WasPressedThisFrame())
                {
                    Hint(false);
                    yield return Lower(0.35f);
                    yield return TakeTorch();
                    Release();
                    if (hushed)
                        Calm();
                    yield break;
                }
                continue;
            }
            Hint(false);
            stroke = FromHere(Plan(done + 1));
            IEnumerator one = Work(stroke);
            next = false;
            while (one.MoveNext())
            {
                yield return one.Current;
                next |= clock > readyAt * 0.67f && interact.WasPressedThisFrame();
            }
            waited = 0f;
            if (done < bites.Length)
                stroke = FromHere(Plan(done + 1));
        }

        yield return FallIn(stroke);
        yield return Lower(0.5f);
        yield return TakeTorch();
        Finish();
        Release();
        onDug.Invoke();
        for (float t = 0f; t < 4f; t += Time.deltaTime)
        {
            WindController.Hush = 1f - t / 4f;
            Hear(droneRaised, droneUsual, t / 4f);
            yield return null;
        }
        Calm();
    }

    void Calm()
    {
        hushed = false;
        WindController.Hush = 0f;
        Hear(droneRaised, droneUsual, 1f);
    }

    float clock; // seconds into the stroke

    // One stroke, and what happens in it. The last one is cut short, as the blade goes through.
    IEnumerator Work(Stroke stroke)
    {
        bool wood = stroke.number == woodAt, hollow = stroke.number == hollowAt, last = stroke.number == bites.Length;
        float pace = UnityEngine.Random.Range(0.96f, 1.06f) * Mathf.Lerp(1.04f, 0.95f, (float)done / bites.Length);
        float before = 0f;
        for (clock = 0f; clock < readyAt; clock += Time.deltaTime * pace)
        {
            if (Passed(inAt, before))
            {
                Play(wood ? woodSound : hollow ? hollowSound : Another(thrustSounds));
                if (wood)
                    ScreenMessage.Show(woodMessage);
                if (wood || hollow)
                    fear.Jolt(0.14f);
            }
            if (hollow && Passed(inAt + 0.05f, before))
                yield return Listen(stroke);
            if (last && clock >= inAt + 0.09f)
            {
                done = stroke.number;
                yield break;
            }
            if (Passed((inAt + sunkAt) * 0.5f, before))
            {
                done = stroke.number;
                Bite(stroke, wood);
            }
            if (Passed(sunkAt + 0.03f, before))
                Play(liftSound);
            if (Passed(thrownAt - 0.13f, before))
                Play(Another(throwSounds));
            if (Passed(thrownAt - 0.05f, before))
                Throw();
            if (clock >= sunkAt && clock < thrownAt - 0.05f)
                ShowLoad(Mathf.InverseLerp(sunkAt + 0.08f, leveredAt - 0.04f, clock));
            float effort = (float)stroke.number / bites.Length;
            fear.Fear = Mathf.Max(fear.Fear, Mathf.Lerp(0.12f, 0.46f, effort));
            narrow = Mathf.MoveTowards(narrow, 0f, Time.deltaTime * 0.8f);
            // The wind dares to come back.
            if (hushed)
                WindController.Hush = Mathf.MoveTowards(WindController.Hush, 0f, Time.deltaTime);
            Show(stroke, clock);
            before = clock;
            yield return null;
        }
        clock = readyAt;
    }

    bool Passed(float moment, float before) => before < moment && clock >= moment;

    // It sounded hollow. They don't breathe, and nor does the night.
    IEnumerator Listen(Stroke stroke)
    {
        for (float t = 0f; t < freeze; t += Time.deltaTime)
        {
            hushed = true;
            WindController.Hush = Mathf.Clamp01(t / 0.15f);
            narrow = Mathf.SmoothStep(0f, 0.7f, t / freeze);
            Show(stroke, clock);
            yield return null;
        }
    }

    void Bite(in Stroke stroke, bool wood)
    {
        Vector3 bite = bites[stroke.number - 1], spot = Surface(bite);
        Vector3 ahead = Heading * Vector3.forward;
        // The one that scrapes on the step also bares it.
        float depth = wood ? Mathf.Max(bite.z, spot.y - earth.StepHeight(spot) + 0.07f) : bite.z;
        earth.Bite(spot, new Vector2(ahead.x, ahead.z), biteSize.x, biteSize.y, depth);
    }

    void Throw()
    {
        ShowLoad(0f);
        throws = done;
        if (spray == null)
            return;
        Vector3 blade = shovel.position + shovel.forward * bladeLength;
        Vector3 way = heap != null ? heap.position - blade : shovel.forward;
        way.y = 0f;
        spray.transform.SetPositionAndRotation(blade, Quaternion.LookRotation(way.normalized + Vector3.up * 0.45f));
        spray.Play();
    }

    // ---- where everything is at one moment of a stroke

    Quaternion Heading => Quaternion.Euler(0f, standAt.eulerAngles.y, 0f);

    // The heap is on the left if this is -1.
    float Side => heap != null && (Quaternion.Inverse(Heading) * (heap.position - standAt.position)).x > 0f ? 1f : -1f;

    Vector3 Surface(Vector3 bite)
    {
        Vector3 spot = earth.transform.TransformPoint(bite.x, 0f, bite.y);
        spot.y = earth.Height(spot);
        return spot;
    }

    Stroke Plan(int number)
    {
        number = Mathf.Clamp(number, 1, bites.Length);
        Vector3 bite = Surface(bites[number - 1]);
        // The further and the deeper, the further they lean over it.
        Vector3 spot = Quaternion.Inverse(Heading) * (bite - standAt.position);
        float ahead = Mathf.Clamp(Mathf.LerpUnclamped(furthest * 0.55f, spot.z - standOff, 0.65f), 0f, furthest);
        var over = new Vector3(spot.x * 0.5f, eyeHeight - bend + 0.6f * Mathf.Min(spot.y, 0f) - 0.05f * ahead, ahead);
        bool wood = number == woodAt, hollow = number == hollowAt;
        if (wood)
            bite.y = Mathf.Min(bite.y, earth.StepHeight(bite) + 0.02f);
        Vector3 at = standAt.position + Heading * over;
        // The same every time for the same stroke, or the editor couldn't show it.
        var chance = new System.Random(number * 31);
        float Loose(float most) => ((float)chance.NextDouble() * 2f - 1f) * most;
        var stroke = new Stroke
        {
            number = number,
            bite = bite,
            eyes = at,
            eyesFrom = at,
            loose = new Vector3(Loose(3f), Loose(5f), Loose(4f)),
            push = wood ? -0.025f : hollow ? 0.012f : push,
            shock = wood ? 1.6f : hollow ? 1.1f : 0.7f,
        };
        stroke.shovelFrom = Held(ready, at, stroke, false);
        stroke.lookFrom = Quaternion.LookRotation(Watched(bite) - at);
        return stroke;
    }

    // The same stroke, begun from however they stand now.
    Stroke FromHere(Stroke stroke)
    {
        stroke.eyesFrom = eyes.position;
        stroke.lookFrom = eyes.rotation;
        stroke.shovelFrom = new Pose(shovel.position, shovel.rotation);
        return stroke;
    }

    Vector3 Watched(Vector3 bite) => bite + Heading * new Vector3(0f, 0f, lookBeyond);

    // The shovel in the hands, moving with the eyes.
    Pose Held(in Hold hold, Vector3 from, in Stroke stroke, bool aside)
    {
        Vector3 position = hold.position, angles = hold.angles;
        if (aside && Side > 0f)
        {
            position.x = -position.x;
            angles.y = -angles.y;
            angles.z = -angles.z;
        }
        return new Pose(from + Heading * position, Heading * Quaternion.Euler(angles + stroke.loose));
    }

    // The shovel with its blade in the earth, part of the way from one hold to another. It turns about the blade.
    Pose Stuck(in Hold a, in Hold b, float part, float driven, in Stroke stroke)
    {
        Quaternion turn = Heading * Quaternion.SlerpUnclamped(Quaternion.Euler(a.angles + stroke.loose), Quaternion.Euler(b.angles + stroke.loose), part);
        Vector3 edge = stroke.bite + Heading * Vector3.LerpUnclamped(a.position, b.position, part);
        return new Pose(edge + turn * Vector3.forward * (driven - bladeLength), turn);
    }

    Pose ShovelAt(in Stroke stroke, float t)
    {
        Vector3 from = Stance(stroke, t);
        if (t < backAt)
            return Mix(stroke.shovelFrom, Held(back, from, stroke, false), Settle(t / backAt));
        if (t < inAt)
            // All their weight comes into it at the end.
            return Mix(Held(back, from, stroke, false), Stuck(thrust, thrust, 0f, 0f, stroke), Mathf.Pow((t - backAt) / (inAt - backAt), 2.4f));
        if (t < sunkAt)
        {
            // It rings from the blow, and then the boot comes down on it.
            float since = t - inAt, boot = Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(0.05f, sunkAt - inAt, since));
            Pose pose = Stuck(thrust, sunk, boot, stroke.push * (stroke.push < 0f ? Mathf.Clamp01(since / 0.04f) : boot), stroke);
            pose.rotation *= Quaternion.Euler(1.6f * stroke.shock * Mathf.Exp(-22f * since) * Mathf.Sin(95f * since), 0f, 0f);
            return pose;
        }
        if (t < leveredAt)
        {
            float part = Give((t - sunkAt) / (leveredAt - sunkAt));
            return Stuck(sunk, levered, part, stroke.push * (1f - Mathf.Clamp01(part)), stroke);
        }
        Pose aside = Held(thrown, from, stroke, true);
        if (t < thrownAt)
        {
            // Heavy at first, and quicker and quicker, round in one curve.
            float part = Mathf.Pow((t - leveredAt) / (thrownAt - leveredAt), 1.45f);
            Pose up = Held(lifted, from, stroke, true), loaded = Stuck(levered, levered, 0f, 0f, stroke);
            return Mix(Mix(loaded, up, part), Mix(up, aside, part), part);
        }
        // The arms swing on a little, and come back.
        float rest = Mathf.Clamp01((t - thrownAt) / (readyAt - thrownAt));
        float on = Mathf.Sin(rest * Mathf.PI) * (1f - rest);
        aside.rotation = Quaternion.AngleAxis(16f * on * Side, Vector3.up) * aside.rotation;
        aside.position += Heading * new Vector3(0.05f * Side, 0.03f, 0.02f) * on;
        return Mix(aside, Held(ready, from, stroke, false), Mathf.SmoothStep(0f, 1f, rest));
    }

    Vector3 Stance(in Stroke stroke, float t) => Vector3.Lerp(stroke.eyesFrom, stroke.eyes, Mathf.SmoothStep(0f, 1f, t / sunkAt));

    // The head goes with the work, a little behind the blade.
    Pose At(in Stroke stroke, float t)
    {
        const float lag = 0.1f;
        float knock = t < inAt ? 0f : stroke.shock * Mathf.Exp(-15f * (t - inAt)) * Mathf.Sin(42f * (t - inAt));
        Vector3 position = Stance(stroke, t) + Heading * new Vector3(
            Side * Track(t, 0f, 0f, 0f, 0f, 0.055f, 0f),
            Track(t, 0.035f, -0.05f, -0.1f, -0.015f, 0.025f, 0f) - 0.03f * knock,
            Track(t, -0.045f, 0.03f, 0.03f, -0.04f, -0.02f, 0f));
        Pose blade = ShovelAt(stroke, Mathf.Max(t - lag, 0f));
        Vector3 edge = blade.position + blade.rotation * Vector3.forward * bladeLength;
        float drawn = Track(t, 0.25f, 0.1f, 0.1f, 0.3f, 0.4f, 0f);
        Quaternion look = Quaternion.LookRotation(Vector3.Lerp(Watched(stroke.bite), edge, drawn) - position);
        look *= Quaternion.Euler(1.8f * knock, 0f, Side * Track(t, -0.6f, 0.8f, 1.4f, -1f, -3.2f, 0f));
        return new Pose(position, Quaternion.Slerp(stroke.lookFrom, look, Mathf.SmoothStep(0f, 1f, t / 0.26f)));
    }

    // A value that starts at 0, and what it is at each of the six moments of a stroke.
    float Track(float t, float atBack, float atIn, float atSunk, float atLevered, float atThrown, float atReady)
    {
        if (t < backAt)
            return Mathf.SmoothStep(0f, atBack, t / backAt);
        if (t < inAt)
            return Mathf.Lerp(atBack, atIn, Mathf.Pow((t - backAt) / (inAt - backAt), 2f));
        if (t < sunkAt)
            return Mathf.SmoothStep(atIn, atSunk, (t - inAt) / (sunkAt - inAt));
        if (t < leveredAt)
            return Mathf.SmoothStep(atSunk, atLevered, (t - sunkAt) / (leveredAt - sunkAt));
        if (t < thrownAt)
            return Mathf.SmoothStep(atLevered, atThrown, (t - leveredAt) / (thrownAt - leveredAt));
        return Mathf.SmoothStep(atThrown, atReady, (t - thrownAt) / (readyAt - thrownAt));
    }

    // Goes a touch too far and comes back.
    static float Settle(float k)
    {
        float left = Mathf.Clamp01(k) - 1f;
        return 1f + left * left * (2.3f * left + 1.3f);
    }

    // The earth holds, and then gives all at once.
    static float Give(float k) => k < 0.35f ? 0.1f * Mathf.SmoothStep(0f, 1f, k / 0.35f) : 0.1f + 0.9f * Settle((k - 0.35f) / 0.65f);

    static Pose Mix(in Pose a, in Pose b, float part) =>
        new Pose(Vector3.LerpUnclamped(a.position, b.position, part), Quaternion.SlerpUnclamped(a.rotation, b.rotation, part));

    void Show(in Stroke stroke, float t) => Place(At(stroke, t), ShovelAt(stroke, t));

    // Waiting for the next press, already on their way to where it goes in: out of breath, and more so the longer they have dug.
    void Rest(in Stroke stroke, float waited)
    {
        float tired = Mathf.Lerp(0.5f, 1.3f, (float)done / bites.Length) * Mathf.Clamp01(waited / 0.5f), now = Time.time;
        float there = Mathf.SmoothStep(0f, 1f, waited / 0.6f);
        Pose look = Mix(new Pose(stroke.eyesFrom, stroke.lookFrom), At(stroke, readyAt), there), held = Mix(stroke.shovelFrom, ShovelAt(stroke, readyAt), there);
        float breath = Mathf.Sin(now * 2.3f) * tired;
        look.position += Vector3.up * (0.009f * breath);
        look.rotation *= Quaternion.Euler(0.55f * breath, 0.35f * Mathf.Sin(now * 0.8f) * tired, 0f);
        held.position += Vector3.up * (0.013f * Mathf.Sin(now * 2.3f - 0.5f) * tired);
        held.rotation *= Quaternion.Euler(0.8f * Mathf.Sin(now * 2.3f - 0.9f) * tired, 0f, 0.7f * Mathf.Sin(now * 1.1f) * tired);
        narrow = Mathf.MoveTowards(narrow, 0f, Time.deltaTime * 0.8f);
        Place(look, held);
    }

    void Place(in Pose look, in Pose held)
    {
        eyes.SetPositionAndRotation(look.position, look.rotation);
        if (view != null && Application.isPlaying)
            view.fieldOfView = normalView - 9f * narrow;
        shovel.SetPositionAndRotation(held.position, held.rotation);
        foreach (Arm arm in sleeves)
        {
            if (arm.sleeve == null)
                continue;
            Vector3 wrist = shovel.TransformPoint(arm.wrist), shoulder = eyes.TransformPoint(arm.shoulder);
            arm.sleeve.SetPositionAndRotation(wrist, Quaternion.LookRotation(wrist - shoulder, eyes.up));
            // The model is 1.1 m long. Stretched for a long reach, or its end would show.
            Vector3 size = arm.sleeve.localScale;
            arm.sleeve.localScale = new Vector3(size.x, size.y, Mathf.Max(1f, (wrist - shoulder).magnitude / 1.05f));
        }
    }

    // ---- between standing and digging

    // To the foot of the grave, over the mound if need be.
    IEnumerator Walk()
    {
        LetThrough(true);
        Vector3 start = body.transform.position, way = standAt.position - start;
        way.y = 0f;
        float far = way.magnitude, time = Mathf.Clamp(far / 1.7f, 0.45f, 2.6f);
        Vector3 there = Watched(Surface(bites[Mathf.Min(done, bites.Length - 1)]));
        for (float t = 0f; t < time; t += Time.deltaTime)
        {
            float part = Mathf.SmoothStep(0f, 1f, t / time);
            Vector3 step = start + way * part - body.transform.position;
            step.y = 0f;
            body.Move(step);
            float bob = Mathf.Abs(Mathf.Sin(part * far / 0.72f * Mathf.PI)) * Mathf.Clamp01((time - t) / 0.3f);
            eyes.localPosition = new Vector3(0f, eyeHeight - 0.03f * bob, 0f);
            float left = Vector3.Angle(eyes.forward, there - eyes.position);
            player.TurnTowards(there, 190f * Mathf.Clamp01(t / 0.25f) * Mathf.Clamp01(left / 25f + 0.04f) * Time.deltaTime);
            yield return null;
        }
        // Something was in the way. A CharacterController puts itself back unless it is off while it is moved.
        way = standAt.position - body.transform.position;
        way.y = 0f;
        if (way.magnitude > 0.06f)
        {
            body.enabled = false;
            body.transform.position += way;
            body.enabled = true;
        }
        LetThrough(false);
    }

    void LetThrough(bool through)
    {
        foreach (Collider wall in blocker)
            if (wall != null && wall.enabled && wall.gameObject.activeInHierarchy && body != null)
                Physics.IgnoreCollision(wall, body, through);
    }

    // They crouch, put the torch in the grass, and come up over the grave.
    IEnumerator LayTorch(Pose to)
    {
        const float grab = 0.3f, down = 0.78f, time = 1.3f;
        var start = new Pose(eyes.position, eyes.rotation);
        bool held = Flashlight.IsHeld, taken = false, landed = false;
        Pose hand = default;
        for (float t = 0f; t < time; t += Time.deltaTime)
        {
            arms.Lowered = Mathf.Max(arms.Lowered, Mathf.Clamp01(t / grab));
            if (held && !taken && t >= grab)
            {
                taken = true;
                hand = new Pose(torch.transform.position, torch.transform.rotation);
                CarryTorch(false);
            }
            if (taken)
            {
                float part = Mathf.Clamp01((t - grab) / (down - grab)), settled = Mathf.Max(t - down, 0f);
                Pose at = Mix(hand, torchRest, Mathf.SmoothStep(0f, 1f, part));
                at.position += Vector3.up * (0.1f * Mathf.Sin(part * Mathf.PI));
                // It rolls a little in the grass.
                float roll = part < 1f ? 40f * part : 40f * Mathf.Exp(-7f * settled) * Mathf.Cos(11f * settled);
                torchOnGround.SetPositionAndRotation(at.position, at.rotation * Quaternion.Euler(0f, 0.12f * roll, roll));
                if (!landed && part >= 1f)
                {
                    landed = true;
                    Play(torchSound);
                }
            }
            Crouch(start, to, t, time, down, held);
            yield return null;
        }
        if (held)
            torchOnGround.SetPositionAndRotation(torchRest.position, torchRest.rotation);
        eyes.SetPositionAndRotation(to.position, to.rotation);
        arms.Lowered = 1f;
    }

    // And the other way round. They end up standing.
    IEnumerator TakeTorch()
    {
        const float grab = 0.42f, up = 0.8f, time = 1.2f;
        var start = new Pose(eyes.position, eyes.rotation);
        Vector3 standing = body.transform.position + Vector3.up * eyeHeight;
        Vector3 there = earth.IsOpen ? Down : Watched(Surface(bites[Mathf.Min(done, bites.Length - 1)]));
        var to = new Pose(standing, Quaternion.LookRotation(there - standing));
        bool lying = torchOnGround.gameObject.activeSelf, held = lying;
        for (float t = 0f; t < time; t += Time.deltaTime)
        {
            Crouch(start, to, t, time, grab, lying);
            if (held && t >= grab)
            {
                float part = Mathf.SmoothStep(0f, 1f, (t - grab) / (up - grab));
                Pose at = Mix(torchRest, new Pose(torch.transform.position, torch.transform.rotation), part);
                torchOnGround.SetPositionAndRotation(at.position, at.rotation);
                if (part >= 1f)
                {
                    held = false;
                    Play(torchSound);
                    CarryTorch(true);
                }
            }
            if (t > up)
                arms.Lowered = Mathf.Clamp01(1f - (t - up) / (time - up));
            narrow = Mathf.MoveTowards(narrow, 0f, Time.deltaTime);
            view.fieldOfView = normalView - 9f * narrow;
            yield return null;
        }
        eyes.SetPositionAndRotation(to.position, to.rotation);
    }

    // From one view to another, down to the torch on the way.
    void Crouch(in Pose start, in Pose to, float t, float time, float lowest, bool torchThere)
    {
        float low = Mathf.SmoothStep(0f, 1f, t / lowest) * Mathf.SmoothStep(0f, 1f, (time - t) / (time - lowest));
        if (!torchThere)
            low *= 0.15f;
        Vector3 position = Vector3.Lerp(start.position, to.position, Mathf.SmoothStep(0f, 1f, t / time)) + Vector3.down * (0.5f * low);
        Quaternion look = Quaternion.Slerp(start.rotation, to.rotation, Mathf.SmoothStep(0f, 1f, (t - lowest * 0.7f) / (time - lowest * 0.7f)));
        Vector3 there = torchRest.position - position;
        eyes.SetPositionAndRotation(position, Quaternion.Slerp(look, Quaternion.LookRotation(there), 0.75f * low));
    }

    /// <summary>True: the torch is in their hand. False: it lies on the ground.</summary>
    void CarryTorch(bool inHand)
    {
        if (torch != null)
            torch.enabled = inHand;
        // Its own script would let F switch it, and dim it on the ground close by.
        if (flashlight != null)
            flashlight.enabled = inHand;
        if (torchOnGround != null)
            torchOnGround.gameObject.SetActive(!inHand);
        if (groundLight != null)
            groundLight.enabled = !inHand;
    }

    IEnumerator Raise(Stroke stroke)
    {
        const float time = 0.5f;
        shovel.gameObject.SetActive(true);
        Play(shovelSound);
        for (float t = 0f; t < time; t += Time.deltaTime)
        {
            Pose held = ShovelAt(stroke, readyAt);
            Place(At(stroke, readyAt), OutOfView(held, 1f - Settle(t / time)));
            yield return null;
        }
    }

    IEnumerator Lower(float time)
    {
        var look = new Pose(eyes.position, eyes.rotation);
        var held = new Pose(shovel.position, shovel.rotation);
        for (float t = 0f; t < time; t += Time.deltaTime)
        {
            float part = t / time;
            Place(look, OutOfView(held, part * part));
            yield return null;
        }
        shovel.gameObject.SetActive(false);
    }

    Pose OutOfView(Pose held, float part)
    {
        held.position += eyes.rotation * new Vector3(0.12f, -0.75f, -0.2f) * part;
        held.rotation *= Quaternion.Euler(28f * part, 0f, 0f);
        return held;
    }

    // ---- the floor falls in

    IEnumerator FallIn(Stroke stroke)
    {
        fallingIn = true;
        throws = done = bites.Length;
        Play(collapseSound);
        earth.Collapse(collapseTime);
        foreach (ParticleSystem cloud in dust)
            cloud.Play();
        hushed = true;
        WindController.Hush = 1f;
        fear.Fear = Mathf.Max(fear.Fear, 0.6f);

        const float lurch = 0.16f, recover = 1.15f;
        var look = new Pose(eyes.position, eyes.rotation);
        var held = new Pose(shovel.position, shovel.rotation);
        Vector3 ahead = Heading * Vector3.forward, start = body.transform.position;
        Vector3 deep = Down;
        // With nothing under the blade they go forward after it, and then throw themselves back.
        var pitched = new Pose(look.position + ahead * 0.13f + Vector3.down * 0.13f, look.rotation * Quaternion.Euler(7f, 0f, 3f));
        var plunged = new Pose(held.position + held.rotation * Vector3.forward * 0.42f + Vector3.down * 0.05f, held.rotation * Quaternion.Euler(9f, 0f, 0f));
        for (float t = 0f; t < recover + lookTime; t += Time.deltaTime)
        {
            float backed = Mathf.SmoothStep(0f, 1f, (t - lurch) / 0.9f);
            Vector3 step = start - ahead * (stepBack * backed) - body.transform.position;
            step.y = 0f;
            if (t > lurch && t < recover)
                body.Move(step);
            // Then they lean in again to see.
            float closer = Mathf.SmoothStep(0f, 1f, (t - recover) / lookTime);
            Vector3 stand = start - ahead * stepBack + Vector3.up * (eyeHeight - 0.08f - 0.1f * closer) + ahead * (0.28f * closer);
            var away = new Pose(stand, Quaternion.LookRotation(deep - stand));
            Pose now = t < lurch ? Mix(look, pitched, Mathf.Pow(t / lurch, 0.7f)) : Mix(pitched, away, Mathf.SmoothStep(0f, 1f, Mathf.Pow((t - lurch) / 0.95f, 0.8f)));
            float shake = Mathf.Sin(Time.time * 2.6f);
            now.rotation *= Quaternion.Euler(0.5f * shake, 0.3f * Mathf.Sin(Time.time * 1.1f), 0f);
            now.position += Vector3.up * (0.008f * shake);

            Pose chest = Held(ready, now.position, stroke, false);
            chest.position += Vector3.up * 0.1f + ahead * -0.06f;
            chest.rotation *= Quaternion.Euler(-22f, 0f, 0f); // held up in front of them, and then forgotten
            chest = Mix(chest, Held(hanging, now.position, stroke, false), Mathf.SmoothStep(0f, 1f, (t - 0.75f) / 0.9f));
            Pose tool = t < lurch ? Mix(held, plunged, Mathf.Pow(t / lurch, 0.6f)) : Mix(plunged, chest, Settle((t - lurch) / 0.6f));

            fear.Tremor = 0.9f * Mathf.Clamp01(t / 0.08f) * Mathf.SmoothStep(1f, 0f, t / (collapseTime + 0.3f));
            Shine(Mathf.SmoothStep(0f, 1f, (t - 0.5f) / 1.8f) * (0.9f + 0.1f * Mathf.PerlinNoise(t * 2.1f, 8f)));
            Hear(droneUsual, droneRaised, (t - 0.4f) / 1.6f);
            narrow = Mathf.SmoothStep(0f, 1f, (t - recover) / (lookTime * 0.8f));
            Place(now, tool);
            yield return null;
        }
        fallingIn = false;
    }

    Vector3 Down => lookDown != null ? lookDown.position : earth.transform.TransformPoint(0f, -1.3f, 1.7f);

    // From here on it is an open grave.
    void Finish()
    {
        fallingIn = false;
        done = bites.Length;
        if (earth != null && !earth.IsOpen)
            earth.Restore(true);
        Story.Set(DugId);
        SetDug(true);
        Shine(1f);
    }

    void SetDug(bool dug)
    {
        foreach (Collider wall in blocker)
            if (wall != null)
                wall.enabled = !dug;
        foreach (GameObject thing in whenDug)
            if (thing != null)
                thing.SetActive(dug);
        foreach (GameObject thing in untilDug)
            if (thing != null)
                thing.SetActive(!dug);
    }

    // ---- small things

    void Shine(float part)
    {
        if (below == null)
            return;
        below.enabled = part > 0f;
        below.intensity = belowStrength * part;
    }

    void Hear(float quiet, float loud, float part)
    {
        if (drone != null)
            drone.volume = Mathf.Lerp(quiet, loud, part);
    }

    void Pile(float part)
    {
        heapShown = part;
        if (heap == null)
            return;
        heap.gameObject.SetActive(part > 0f);
        heap.localScale = heapSize * Mathf.Max(part, 0.05f);
    }

    void ShowLoad(float part)
    {
        if (load == null)
            return;
        load.gameObject.SetActive(part > 0f);
        load.localScale = loadSize * Mathf.Lerp(0.3f, 1f, part);
    }

    void Hint(bool visible)
    {
        string text = visible ? digPrompt : "";
        if (prompt != null && prompt.text != text)
            prompt.text = text;
    }

    AudioClip Another(AudioClip[] clips)
    {
        if (clips.Length == 0)
            return null;
        // The one just used waits at the front.
        int next = clips.Length > 1 ? UnityEngine.Random.Range(1, clips.Length) : 0;
        (clips[0], clips[next]) = (clips[next], clips[0]);
        return clips[0];
    }

    void Play(AudioClip clip)
    {
        if (clip == null || sounds == null)
            return;
        sounds.pitch = UnityEngine.Random.Range(0.95f, 1.05f);
        sounds.PlayOneShot(clip);
    }

    // Gives the player back, also if the scene stops halfway.
    void Release()
    {
        if (!digging)
            return;
        digging = false;
        LetThrough(false);
        Hint(false);
        if (shovel != null)
            shovel.gameObject.SetActive(false);
        ShowLoad(0f);
        if (torchOnGround != null && torchOnGround.gameObject.activeSelf)
            CarryTorch(true);
        if (view != null)
            view.fieldOfView = normalView;
        narrow = 0f;
        if (arms != null)
            arms.Lowered = 0f;
        if (eyes != null && player != null)
        {
            // They go on looking the same way.
            Vector3 ahead = eyes.forward;
            eyes.localPosition = new Vector3(0f, eyeHeight, 0f);
            if (bent)
                player.TurnTowards(eyes.position + ahead * 5f, 360f);
            bent = false;
        }
        if (interactor != null)
            interactor.enabled = true;
        if (player != null)
            player.InputBlocked = false;
    }

#if UNITY_EDITOR
    bool previewing;

    // Not while the Inspector is still being read: objects can't be switched on then.
    void OnValidate()
    {
        if (!Application.isPlaying && (previewStroke > 0f || previewing))
            UnityEditor.EditorApplication.delayCall += Preview;
    }

    void Preview()
    {
        if (this == null || Application.isPlaying || interactor == null || shovel == null || earth == null || standAt == null)
            return;
        eyes = interactor.transform;
        previewing = previewStroke > 0f;
        shovel.gameObject.SetActive(previewing);
        if (previewing)
        {
            float t = previewStroke * readyAt;
            Show(Plan(previewBite), t);
            if (load != null)
                load.gameObject.SetActive(t > sunkAt && t < thrownAt);
            return;
        }
        eyes.localPosition = new Vector3(0f, eyeHeight, 0f);
        eyes.localRotation = Quaternion.identity;
    }
#endif

    void OnDrawGizmosSelected()
    {
        if (earth == null || standAt == null)
            return;
        Gizmos.color = new Color(1f, 0.5f, 0.2f);
        Gizmos.DrawWireSphere(standAt.position, 0.35f);
        Gizmos.DrawRay(standAt.position, Heading * Vector3.forward);
        Vector3 before = standAt.position;
        foreach (Vector3 bite in bites)
        {
            Vector3 spot = earth.transform.TransformPoint(bite.x, 0f, bite.y);
            Gizmos.DrawWireSphere(spot, 0.05f);
            Gizmos.DrawLine(before, spot);
            before = spot;
        }
    }
}
