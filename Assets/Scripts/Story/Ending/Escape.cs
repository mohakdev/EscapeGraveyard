using System;
using System.Collections;
using UnityEngine;

/// <summary>The way out, from chapter 8 on. The main gate breaks open, the player runs to the car that stands outside it, hotwires it,
/// and backs away into the fog until the next scene takes over in the dark. All of it is a cutscene except the three presses of E in
/// Hotwire. Nothing is saved from here on. Goes on an empty object.</summary>
public class Escape : MonoBehaviour
{
    [Serializable]
    struct Leaf
    {
        public Openable door;
        [Tooltip("How far open it is over time, in seconds: 0 shut, 1 wide open.")]
        public AnimationCurve opening;
    }

    [Header("When")]
    [SerializeField] Chapter chapter = Chapter.Release;
    [Tooltip("A box in front of the gate, sized by its scale. It starts as soon as the player is inside.")]
    [SerializeField] Transform area;

    [Header("The player")]
    [SerializeField] FirstPersonController player;
    [SerializeField] PlayerInteractor interactor;
    [SerializeField] PlayerHands arms;
    [SerializeField] PlayerFear fear;
    [SerializeField] Light torch;

    [Header("The gate")]
    [SerializeField] Leaf[] leaves = new Leaf[2];
    [Tooltip("What was inside the lock. Off until it breaks and they fly out.")]
    [SerializeField] Rigidbody[] pieces = {};
    [Tooltip("Where they look as it breaks.")]
    [SerializeField] EyePath watch = new EyePath();
    [Tooltip("Seconds until the lock snaps, and until the gate begins to move.")]
    [SerializeField] float snapAt = 0.55f, creakAt = 1.35f;

    [Header("The run")]
    [Tooltip("From the gate to the door of the car, with one look back.")]
    [SerializeField] EyePath run = new EyePath();
    [Tooltip("They go out one by one while the player looks back, the furthest first.")]
    [SerializeField] FlickerLight[] lamps = {};
    [Tooltip("Seconds into the run at which the first goes out, and from then until the last.")]
    [SerializeField] float firstLamp = 1.7f, lampsTime = 2f;
    [Tooltip("Steps in one round of the sound, and how long that is in seconds.")]
    [SerializeField] float steps = 8f, stepsTime = 2.5f;

    [Header("Getting in")]
    [SerializeField] GetawayCar car;
    [SerializeField] DriverHands hands;
    [SerializeField] RearMirror mirror;
    [Tooltip("From beside the door into the seat.")]
    [SerializeField] EyePath getIn = new EyePath();
    [Tooltip("On the outside of the door, and a child of it.")]
    [SerializeField] Transform doorHandle;
    [Tooltip("On the inside of the door, and a child of it.")]
    [SerializeField] Transform doorPull;
    [Tooltip("Below the view, for the hand that comes up.")]
    [SerializeField] Transform belowRight;
    [Tooltip("How far open the door is over time, in seconds.")]
    [SerializeField] AnimationCurve door = new AnimationCurve(new Keyframe(0.35f, 0f), new Keyframe(1f, 1f), new Keyframe(2.6f, 1f), new Keyframe(3.1f, 0f));

    [Tooltip("The lamp in the roof. It comes on with the door, and hangs on the same dying battery as the rest.")]
    [SerializeField] Light roofLamp;
    [SerializeField] float roofStrength = 1.1f;
    [Tooltip("How much stronger the headlights are for someone sitting behind them. From the front they would blind.")]
    [SerializeField] float fromInside = 2.2f;
    [Tooltip("The same once the engine runs: at the start, and when the gate is far away.")]
    [SerializeField] Vector2 fullBeam = new Vector2(6f, 32f);
    [Tooltip("Lights the road in front of the car. The headlights alone only graze it.")]
    [SerializeField] Light roadBeam;
    [SerializeField] float roadStrength = 480f;

    [Header("The way back")]
    [SerializeField] Hotwire hotwire;
    [SerializeField] Transform gearLever;
    [SerializeField] Transform belowLeft;
    [SerializeField] Transform holdLeft, holdRight;
    [Tooltip("Metres driven backwards over time, in seconds.")]
    [SerializeField] AnimationCurve driven = new AnimationCurve();
    [Tooltip("Degrees the car has turned.")]
    [SerializeField] AnimationCurve turned = new AnimationCurve();
    [Tooltip("Degrees of the steering wheel.")]
    [SerializeField] AnimationCurve steering = new AnimationCurve();
    [Tooltip("How far north the kerb between the parked cars is, in metres.")]
    [SerializeField] float kerb = 47.6f;
    [Tooltip("Seconds until the cut.")]
    [SerializeField] float cutAt = 4.8f;
    [Tooltip("The scene after the cut. It must be in the build's scene list.")]
    [SerializeField] string nextScene = "Ending";

    [Header("Sounds")]
    [Tooltip("At the lock.")]
    [SerializeField] AudioSource atGate;
    [Tooltip("In the player's ears.")]
    [SerializeField] AudioSource near;
    [Tooltip("Loops: running feet.")]
    [SerializeField] AudioSource feet;
    [Tooltip("The starter's own source, which fades as the car goes into reverse.")]
    [SerializeField] AudioSource engine;
    [Tooltip("Goes on across the cut.")]
    [SerializeField] AudioSource reversing;
    [Tooltip("A gust that comes up the path behind them as the lamps go out.")]
    [SerializeField] AudioSource gust;
    [Tooltip("On that gust. The shut door takes everything above the lower number of hertz out of it.")]
    [SerializeField] AudioLowPassFilter outside;
    [SerializeField] Vector2 outsideCutoff = new Vector2(380f, 9000f);
    [SerializeField] AudioClip chain, creak, lampOut, doorOpen, doorShut, jolt, skid;

    Transform eyes;
    Camera view;
    CharacterController body;
    NextScene next;
    Vector3 start;
    Quaternion heading;
    float normalView, stand;
    bool started, gateOpen, seated;

    /// <summary>True from the moment the gate takes over. Whatever is after the player stops then.</summary>
    public bool HasStarted => started;

    void Awake()
    {
        eyes = interactor.transform;
        view = eyes.GetComponent<Camera>();
        body = player.GetComponent<CharacterController>();
        normalView = view.fieldOfView;
        start = car.transform.position;
        heading = car.transform.rotation;
        stand = eyes.localPosition.y;
        car.Dials = car.Warnings = car.Radio = car.Blinkers = 0f;
        car.SpeedShown = car.RevsShown = 0f;
        car.Steer(steering.Evaluate(-10f)); // as it was left
    }

    // These outlast the scene, so never leave them changed.
    void OnDisable() => WindController.Hush = 0f;

    void Update()
    {
        if (started || !car.isActiveAndEnabled)
            return;
        // The headlights shine through the fog from the start of the chapter, for the player to run to.
        car.Headlights = Hotwire.Dying();
        car.Tails = 0.2f;
        if (Story.Chapter != chapter || player.InputBlocked || BookReader.IsOpen || Dialogue.IsTalking || !IsInside(area, player.transform.position + Vector3.up))
            return;
        started = true;
        StartCoroutine(Run());
    }

    static bool IsInside(Transform box, Vector3 point)
    {
        Vector3 spot = box.InverseTransformPoint(point);
        return Mathf.Abs(spot.x) < 0.5f && Mathf.Abs(spot.y) < 0.5f && Mathf.Abs(spot.z) < 0.5f;
    }

    IEnumerator Run()
    {
        player.InputBlocked = true;
        interactor.enabled = false; // the prompt is ours now
        yield return Leave();
        SitDown();
        next = NextScene.Prepare(nextScene);
        IEnumerator wires = hotwire.Run();
        while (Advance(wires))
        {
            Sit(hotwire.View, hotwire.FieldOfView);
            yield return null;
        }
        yield return BackAway();
        next.Cut(reversing);
    }

    // One frame of a scene made of smaller scenes. False when it is over.
    static bool Advance(IEnumerator scene)
    {
        while (scene.Current is IEnumerator inner && inner != scene)
        {
            if (Advance(inner))
                return true;
            break;
        }
        return scene.MoveNext();
    }

    // Shots 1 to 3: the gate, the run, and into the seat.
    IEnumerator Leave()
    {
        // The lock breaks, and both leaves swing out.
        Vector3 speed = body.velocity;
        speed.y = 0f;
        watch.Begin(new Pose(eyes.position, eyes.rotation), speed);
        Play(atGate, chain);
        bool snapped = false;
        for (float t = 0f; t < watch.Length; t += Time.deltaTime)
        {
            if (!snapped && t >= snapAt)
            {
                snapped = true;
                Break();
            }
            if (!gateOpen && t >= creakAt)
                OpenGate();
            fear.Fear = Mathf.Max(fear.Fear, 0.45f * Mathf.Clamp01(t / 1.5f));
            WindController.Hush = Mathf.Clamp01((t - creakAt) / 2f);
            float calm = Mathf.Clamp01(t / 0.8f);
            Follow(watch.At(t), Quaternion.Euler(Mathf.Sin(t * 1.9f) * 0.5f * calm, Mathf.Sin(t * 1.3f) * 0.6f * calm, 0f));
            view.fieldOfView = normalView - 7f * Mathf.SmoothStep(0f, 1f, (t - creakAt) / 2f);
            yield return null;
        }

        // The run. The feet and the eyes keep step.
        run.Begin(new Pose(eyes.position, eyes.rotation));
        feet.Play();
        int dark = 0;
        for (float t = 0f; t < run.Length; t += Time.deltaTime)
        {
            float effort = Mathf.SmoothStep(0f, 1f, t / 0.5f) * Mathf.SmoothStep(0f, 1f, (run.Length - t) / 0.5f);
            float step = t / stepsTime * steps;
            float land = Mathf.Abs(Mathf.Cos(step * Mathf.PI));
            Pose at = run.At(t);
            at.position += (Vector3.down * (0.055f * land * land * land) + at.rotation * Vector3.right * (0.022f * Mathf.Sin(step * Mathf.PI))) * effort;
            Follow(at, Quaternion.Euler(1.5f * land * land * effort, 0f, 1.3f * Mathf.Sin(step * Mathf.PI) * effort));
            feet.volume = 0.9f * effort;
            fear.Fear = Mathf.Max(fear.Fear, 0.45f + 0.35f * Mathf.Clamp01(t / 2f));
            view.fieldOfView = Mathf.Lerp(normalView - 7f, normalView + 5f, Mathf.SmoothStep(0f, 1f, t / 0.8f));
            if (!gust.isPlaying && t >= firstLamp - 0.4f)
                gust.Play();
            // They come faster as they come nearer.
            for (; dark < lamps.Length && t >= firstLamp + lampsTime * Mathf.Pow((float)dark / (lamps.Length - 1), 0.75f); dark++)
                PutOut(lamps[dark]);
            yield return null;
        }
        feet.Stop();

        // Into the car.
        getIn.Begin(new Pose(eyes.position, eyes.rotation));
        mirror.Viewer = view;
        ReachingHand reach = ReachingHand.Current;
        reach.Take(ReachingHand.Shape.Grip, () => new Pose(doorHandle.position, doorHandle.rotation), 0.3f);
        bool opened = false, shut = false;
        for (float t = 0f; t < getIn.Length; t += Time.deltaTime)
        {
            arms.Lowered = Mathf.MoveTowards(arms.Lowered, 1f, Time.deltaTime / 0.25f);
            if (t >= 0.55f)
                torch.enabled = false;
            if (!opened && t >= 0.33f)
            {
                opened = true;
                Play(near, doorOpen);
            }
            if (t >= 0.95f)
                reach.Release();
            float pull = Mathf.InverseLerp(2.35f, 2.65f, t);
            if (t >= 2.1f)
                hands.Put(DriverHands.Side.Right, ReachingHand.Shape.Grip, belowRight, doorPull, t < 3.15f ? Mathf.InverseLerp(2.1f, 2.5f, t) : 1f - Mathf.InverseLerp(3.15f, 3.5f, t));
            float wide = Mathf.Clamp01(door.Evaluate(t));
            car.Door = wide;
            if (!shut && t > 2.7f && wide < 0.04f)
            {
                shut = true;
                Play(near, doorShut);
            }
            Dull(1f - wide);
            // It gives under them, and shakes as the door slams.
            float sat = Mathf.Max(0f, t - 1.9f), slam = shut ? t - 3f : 9f;
            car.Sway(-0.03f * (1f - Mathf.Exp(-4f * sat) * Mathf.Cos(9f * sat)), 0f, 0.9f * Mathf.Exp(-7f * Mathf.Abs(slam)) * Mathf.Sin(30f * slam) - 0.7f * (1f - Mathf.Exp(-4f * sat)));
            float power = Hotwire.Dying();
            car.Headlights = power * Mathf.Lerp(1f, fromInside, Mathf.InverseLerp(1.6f, 2.4f, t));
            Roof(opened ? power + 0.25f : 0f);
            Pose at = getIn.At(t), driver = hotwire.View;
            float settled = Mathf.SmoothStep(0f, 1f, (t - getIn.Length + 0.8f) / 0.8f);
            Follow(new Pose(Vector3.Lerp(at.position, driver.position, settled), Quaternion.Slerp(at.rotation, driver.rotation, settled)), Quaternion.identity);
            view.fieldOfView = Mathf.Lerp(normalView + 5f, hotwire.FieldOfView, Mathf.SmoothStep(0f, 1f, t / 2f));
            yield return null;
        }
    }

    void Break()
    {
        foreach (Rigidbody piece in pieces)
        {
            piece.gameObject.SetActive(true);
            piece.isKinematic = false;
            piece.AddForce(new Vector3(UnityEngine.Random.Range(-0.5f, 0.5f), 0.6f, -1.1f), ForceMode.VelocityChange);
            piece.AddTorque(UnityEngine.Random.insideUnitSphere * 9f, ForceMode.VelocityChange);
        }
    }

    void OpenGate()
    {
        gateOpen = true;
        Play(atGate, creak);
        foreach (Leaf leaf in leaves)
            leaf.door.OpenAlong(leaf.opening, null);
    }

    // 0 with the door open, 1 with it shut.
    void Dull(float shut)
    {
        outside.cutoffFrequency = Mathf.Lerp(outsideCutoff.y, outsideCutoff.x, shut * shut);
        gust.volume = Mathf.Lerp(0.8f, 0.45f, shut);
    }

    void Roof(float power)
    {
        roofLamp.intensity = roofStrength * power;
        roofLamp.enabled = power > 0.01f;
    }

    static void Play(AudioSource from, AudioClip clip)
    {
        if (clip != null)
            from.PlayOneShot(clip);
    }

    void PutOut(FlickerLight lamp)
    {
        if (lamp.Out)
            return;
        lamp.Out = true;
        AudioSource.PlayClipAtPoint(lampOut, lamp.transform.position, 0.8f);
    }

    void SitDown()
    {
        WindController.Hush = 1f;
        fear.Fear = 0.75f;
        feet.Stop();
        ReachingHand.Current.Release();
        arms.Lowered = 1f;
        torch.enabled = false;
        car.Door = 0f;
        Dull(1f);
        hands.Hide(DriverHands.Side.Right);
        mirror.Viewer = view;
        seated = true;
        Follow(new Pose(car.Eye.position, car.Eye.rotation), Quaternion.identity);
    }

    // The eyes go anywhere; the body stays under them while it is outside.
    void Follow(Pose at, Quaternion loose)
    {
        if (!seated)
        {
            Vector3 way = at.position - body.transform.position;
            way.y = 0f;
            body.Move(way);
        }
        eyes.SetPositionAndRotation(at.position, at.rotation * loose);
    }

    // At the wheel. The car shakes, and the eyes with it.
    void Sit(Pose at, float width)
    {
        float t = Time.time;
        car.Headlights = hotwire.Power * fromInside;
        car.Dials = hotwire.Power;
        car.Tails = 0.4f * hotwire.Power;
        Roof(hotwire.Power);
        float rough = hotwire.Running ? 1f : 0f;
        car.Sway(-0.03f - hotwire.Sunk + 0.004f * hotwire.Shudder + 0.0016f * rough * Mathf.Sin(t * 71f), -26f * hotwire.Sunk + 0.35f * hotwire.Shudder, -0.7f - 0.5f * hotwire.Shudder + 0.12f * rough * Mathf.Sin(t * 53f));
        // Breathing hard.
        Quaternion breath = Quaternion.Euler(Mathf.Sin(t * 3.1f) * 0.45f, Mathf.Sin(t * 0.9f) * 0.5f, Mathf.Sin(t * 1.3f) * 0.3f);
        eyes.SetPositionAndRotation(at.position + at.rotation * new Vector3(0f, Mathf.Sin(t * 3.1f) * 0.004f, 0f), at.rotation * breath);
        view.fieldOfView = width;
        fear.Fear = Mathf.Max(fear.Fear, 0.42f);
    }

    // Shot 5: into reverse, over the kerb, and round. The cut comes in the middle of the turn.
    IEnumerator BackAway()
    {
        const float settle = 1.15f; // the engine has caught, and they take hold
        bool gear = false, bumped = false, spun = false;
        Vector3 place = start;
        Quaternion going = heading;
        float gone = 0f;
        for (float t = 0f; t < settle + cutAt; t += Time.deltaTime)
        {
            float drive = t - settle;
            if (!gear && drive >= 0f)
            {
                gear = true;
                reversing.Play();
            }
            engine.volume = Mathf.Clamp01(1f - drive / 0.45f);
            float back = driven.Evaluate(drive), before = driven.Evaluate(drive - 0.02f);
            float metresPerSecond = (back - before) / 0.02f;
            Quaternion facing = heading * Quaternion.Euler(0f, turned.Evaluate(drive), 0f);
            if (!spun)
                going = facing; // it goes where it points, until the wheel is spun: then it slides on
            place -= going * Vector3.forward * (back - gone);
            gone = back;
            car.transform.SetPositionAndRotation(place, facing);
            float wheel = steering.Evaluate(drive);
            car.Steer(wheel);
            car.Roll(-back);
            car.SpeedShown = metresPerSecond * 2.24f;
            float revs = drive < 0f ? 1f + 3.4f * Mathf.Exp(-Mathf.Pow((t - 0.35f) / 0.35f, 2f)) : Mathf.Lerp(1.4f, 5.6f, drive / 3.5f);
            car.RevsShown = revs;
            float on = Mathf.SmoothStep(0f, 1f, (t - 0.1f) / 0.3f);
            car.Headlights = Mathf.Lerp(fromInside, Mathf.Lerp(fullBeam.x, fullBeam.y, back / 22f), on);
            roadBeam.intensity = roadStrength * on;
            roadBeam.enabled = on > 0f;
            car.Dials = 1f;
            Roof(1f - drive / 0.6f);
            car.Tails = drive < 0f ? 0.8f : 0.4f;

            // First the back wheels meet the kerb, then the front ones.
            Vector3 middle = car.transform.position, ahead = car.transform.forward;
            float rear = Hump(kerb - (middle - ahead * 1.36f).z), front = Hump(kerb - (middle + ahead * 1.40f).z);
            if (!bumped && rear > 0.3f)
            {
                bumped = true;
                Play(near, jolt);
            }
            if (!spun && drive >= 3.75f)
            {
                spun = true;
                Play(near, skid);
            }
            float speed = Mathf.Clamp01(metresPerSecond / 9f), time = Time.time;
            float pull = Mathf.Clamp01(drive / 0.4f) * Mathf.Clamp01(1f - (drive - 1.2f) / 1.5f);
            float rough = 0.0016f + 0.007f * speed;
            car.Sway(-0.03f - hotwire.Sunk + 0.10f * (rear + front) + rough * (Mathf.PerlinNoise(time * 17f, 1f) - 0.5f) * 2f,
                -26f * hotwire.Sunk + 2.4f * pull + 4.2f * (rear - front) + 40f * rough * (Mathf.PerlinNoise(time * 13f, 4f) - 0.5f),
                -0.7f + 0.03f * wheel * speed + 50f * rough * (Mathf.PerlinNoise(time * 15f, 7f) - 0.5f));

            Hands(t, settle);
            // The head is thrown forward as the car leaps back, and lags behind the turn.
            float kick = rear + front;
            float glance = Mathf.SmoothStep(0f, 1f, (t - 0.45f) / 0.25f) * Mathf.SmoothStep(1f, 0f, (t - settle) / 0.3f);
            Transform eye = car.Eye;
            eyes.SetPositionAndRotation(
                eye.position + eye.rotation * new Vector3(0f, -0.03f * kick, 0.05f * pull),
                eye.rotation * Quaternion.Euler(3f + 3f * pull + 5f * kick + 16f * glance, -21f * glance - 0.05f * wheel * speed, 2.2f * (Mathf.PerlinNoise(time * 9f, 3f) - 0.5f) * speed));
            view.fieldOfView = Mathf.Lerp(62f, 70f, speed);
            fear.Fear = Mathf.Max(fear.Fear, 0.8f);
            yield return null;
        }
    }

    // One hand to the lever and back; the other goes straight to the wheel.
    void Hands(float t, float settle)
    {
        hands.Put(DriverHands.Side.Right, ReachingHand.Shape.Grip, belowRight, holdRight, Mathf.InverseLerp(0f, 0.45f, t));
        if (t < settle + 0.12f)
            hands.Put(DriverHands.Side.Left, ReachingHand.Shape.Grip, belowLeft, gearLever, Mathf.InverseLerp(0.25f, 0.8f, t));
        else
            hands.Put(DriverHands.Side.Left, ReachingHand.Shape.Grip, gearLever, holdLeft, Mathf.InverseLerp(settle + 0.12f, settle + 0.5f, t));
    }

    // 0 to 1 and back while a wheel is on the kerb, which is this far behind it.
    static float Hump(float away) => Mathf.Exp(-Mathf.Pow(away / 0.32f, 2f));

    void OnDrawGizmosSelected()
    {
        if (area == null)
            return;
        Gizmos.color = new Color(1f, 0.5f, 0.2f);
        Gizmos.matrix = area.localToWorldMatrix;
        Gizmos.DrawWireCube(Vector3.zero, Vector3.one);
    }
}
