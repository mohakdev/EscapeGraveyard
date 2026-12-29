using System;
using UnityEngine;
using UnityEngine.Rendering;

/// <summary>Part 2 of the ending, from the driver's seat: out through the wood, a look at the empty back seat, first light, the radio, and
/// a second look. Everything follows from the time, so the road, the lamps and the eyes always meet.</summary>
public class Drive : TimedScene
{
    enum On { Road, Mirror, Radio, Sky }

    [Serializable]
    struct Look
    {
        [Tooltip("When the eyes start to move, and how long they take, in seconds.")]
        public float at, time;
        public On on;
        [Tooltip("Where that ends up in the picture: degrees left of the middle, and degrees above it.")]
        public Vector2 beside;
        [Tooltip("How far the head leans for it, in metres. Leaning up shows more of the seat in the mirror.")]
        public Vector3 lean;
        [Tooltip("Field of view there, in degrees.")]
        public float lens;
    }

    [Serializable]
    struct Crossing
    {
        [Tooltip("When a street lamp's light reaches the back seat, and when it has gone, in seconds.")]
        public float from, until;
        public float strength;
        [Tooltip("What it shines on, in the car's own space.")]
        public Vector3 on;
        [Tooltip("Where it comes from at the start and at the end: degrees to the right of straight ahead.")]
        public float first, last;
        [Tooltip("Its path between the two. Flat parts are where it lingers.")]
        public AnimationCurve path;
    }

    const float WideLens = 68f, Step = 0.01f;

    [Header("When, in seconds")]
    [Tooltip("The tight grip on the wheel loosens.")]
    [SerializeField] float loosens = 7.6f;
    [SerializeField] float radioOn = 10.4f;
    [Tooltip("The station comes in.")]
    [SerializeField] float hymnIn = 11.8f;
    [Tooltip("Static begins to swallow it. He is on the back seat from now on.")]
    [SerializeField] float radioFails = 20.5f;
    [Tooltip("The radio is dead, and so is every other sound.")]
    [SerializeField] float silent = 21.9f;
    [SerializeField] float silentFor = 1.05f;
    [SerializeField] float wheelGoes = 23.2f;
    [SerializeField] float crash = 25.2f;
    [SerializeField] float end = 25.95f;

    [Header("The way")]
    [SerializeField] WoodRoad road;
    [SerializeField] CrashSite site;
    [Tooltip("Where on the road the drive begins, and where the car leaves it, in metres.")]
    [SerializeField] float startsAt = 60f, siteAt = 470f;
    [Tooltip("The car's lane, and the crash site, in metres to the right of the middle.")]
    [SerializeField] float lane = -1.6f, siteRight = -4.6f;
    [Tooltip("Metres a second.")]
    [SerializeField] AnimationCurve speed = AnimationCurve.Linear(0f, 24f, 26f, 13f);

    [Header("Car")]
    [SerializeField] GetawayCar car;
    [SerializeField] RearMirror mirror;
    [SerializeField] Transform radioKnob;
    [Tooltip("Turns where its cord is tied. Y up.")]
    [SerializeField] Transform cross;
    [SerializeField] GameObject stranger;
    [Tooltip("What shines back from his eyes in the dark, before the light finds him.")]
    [SerializeField] Renderer eyeShine;
    [SerializeField, ColorUsage(false, true)] Color shine = new Color(2.4f, 0.05f, 0.012f);
    [Tooltip("Goes over the back seat in step with the street lamps, which stand too high to shine in themselves.")]
    [SerializeField] Light sweep;
    [Tooltip("Weak light from the other side, so that the dark half can still be read.")]
    [SerializeField] Light fill;
    [SerializeField, Range(0f, 1f)] float fillPart = 0.06f;
    [SerializeField] float sweepDistance = 4.5f, sweepHeight = 6.5f;
    [SerializeField] Crossing[] crossings = new Crossing[2];

    [Header("Driver")]
    [SerializeField] Camera eyes;
    [Tooltip("In order. The first is where the eyes are when it starts.")]
    [SerializeField] Look[] looks = {};
    [SerializeField] DriverHands hands;
    [Tooltip("Spots on the wheel: tight, and once he has calmed down.")]
    [SerializeField] Transform leftTight, leftLoose, rightTight, rightLoose;
    [Tooltip("Where the left hand turns the radio on.")]
    [SerializeField] Transform atKnob;

    [Header("Picture")]
    [SerializeField] CinemaScreen screen;
    [SerializeField] Daylight daylight;
    [SerializeField] Daylight.Look night, firstLight;
    [Tooltip("0 is night, 1 first light, 2 the wood closing in again, which is the crash site's own look.")]
    [SerializeField] AnimationCurve hour = AnimationCurve.Linear(6f, 0f, 17f, 1f);
    [Tooltip("Blurs what is outside while the eyes are on the mirror.")]
    [SerializeField] Volume closeFocus;

    [Header("Sound")]
    [SerializeField] AudioSource engine;
    [SerializeField] AudioSource panting, breathing, hymn;
    [Tooltip("Plays the sounds in the list above. Silenced with everything else.")]
    [SerializeField] AudioSource effects;
    [SerializeField, Range(0f, 1f)] float engineVolume = 0.5f, breathVolume = 0.5f, hymnVolume = 0.6f;

    static readonly int EmissionId = Shader.PropertyToID("_EmissionColor");

    float[] metres; // driven by every step of time
    MaterialPropertyBlock block;

    public override float Length => end;

    void OnValidate() => metres = null;

    public override void Play(float from = 0f)
    {
        mirror.Viewer = eyes;
        foreach (AudioSource loop in new[] { engine, panting, breathing })
        {
            loop.volume = 0f;
            loop.Play();
        }
        base.Play(from);
    }

    public override void Stop()
    {
        base.Stop();
        Quiet();
    }

    void OnDisable() => Quiet();

    void Quiet()
    {
        foreach (AudioSource source in new[] { engine, panting, breathing, hymn, effects })
            if (source != null)
                source.Stop();
    }

    public override void Show(float time)
    {
        float driven = Driven(time), pace = Pace(time);
        float along = startsAt + driven;
        float bend = time < wheelGoes ? road.Bending(along) : 0f;
        // Metres a second squared, to the right.
        float pull = bend * Mathf.Deg2Rad * pace * pace;
        float since = time - wheelGoes;
        // From the static until the wheel goes, nothing inside the car moves.
        float still = Ease(radioFails + 0.6f, silent + 0.4f, time) * (1f - Ease(0f, 0.3f, since));

        Pose place = Place(time, along);
        car.transform.SetPositionAndRotation(place.position, place.rotation);
        car.Roll(driven);
        car.Steer(Steering(time, bend));
        Ride(time, pace, pull);
        Dash(time, pace);
        Hold(time);
        Swing(time, pull, still);
        See(time, pull, still, along);
        CrossSeat(time);

        stranger.SetActive(time >= radioFails);
        block ??= new MaterialPropertyBlock();
        block.SetColor(EmissionId, shine * (1f - Ease(crossings[1].from + 0.05f, crossings[1].from + 0.3f, time)));
        eyeShine.SetPropertyBlock(block);
        closeFocus.weight = Ease(silent + 0.05f, silent + 0.55f, time) * (1f - Ease(0.55f, 0.8f, since));
        float now = hour.Evaluate(time);
        daylight.Set(now < 1f ? Daylight.Look.Between(night, firstLight, now) : Daylight.Look.Between(firstLight, site.sky, now - 1f));
        screen.Black = time < 0.1f || time >= crash ? 1f : 0f;
        screen.Bars = 0f;
    }

    // ---- the car

    float Pace(float time) => Mathf.Max(0f, speed.Evaluate(time));

    float Driven(float time)
    {
        if (metres == null)
        {
            metres = new float[Mathf.CeilToInt(end / Step) + 2];
            for (int i = 1; i < metres.Length; i++)
                metres[i] = metres[i - 1] + Pace((i - 0.5f) * Step) * Step;
        }
        float at = Mathf.Clamp(time / Step, 0f, metres.Length - 1.001f);
        return Mathf.Lerp(metres[(int)at], metres[(int)at + 1], at - (int)at);
    }

    // In its lane until the wheel goes, then over to the right, back to the left, off the road and up against the tree.
    Pose Place(float time, float along)
    {
        float wander = Wave(time, 0.35f, 2.3f) * 0.12f;
        if (time < wheelGoes)
            return road.At(along, lane + wander);
        float left = Driven(wheelGoes), length = siteAt - startsAt - left, from = startsAt + left;
        // It hits with the bumper, a little before it lies where the wreck lies.
        float part = Mathf.Clamp01((Driven(time) - left) / (Driven(crash) - left)) * (1f - 1.55f / length);
        // Metres to the right of the middle, in two bends that meet at 0.42 of the way.
        const float Middle = 0.42f, Furthest = -0.3f;
        float endSlope = Mathf.Tan(Mathf.DeltaAngle(road.At(siteAt).rotation.eulerAngles.y, site.transform.eulerAngles.y) * Mathf.Deg2Rad);
        float right = part < Middle
            ? Curve(lane + wander, 0f, Furthest, 0f, part / Middle, length * Middle, out float slope)
            : Curve(Furthest, 0f, siteRight, endSlope, (part - Middle) / (1f - Middle), length * (1f - Middle), out slope);
        Pose spot = road.At(from + length * part, right);
        // The back comes round further than the front goes.
        float slide = -9f * Mathf.Sin(Mathf.PI * Mathf.Clamp01((part - 0.3f) / 0.7f));
        Quaternion heading = spot.rotation * Quaternion.Euler(0f, Mathf.Atan(slope) * Mathf.Rad2Deg + slide, 0f);
        float settle = Ease(0.72f, 1f, part);
        return new Pose(spot.position + (site.transform.position - road.At(siteAt, siteRight).position) * settle, Quaternion.Slerp(heading, site.transform.rotation, settle));
    }

    // A smooth curve between two heights with a given slope at each end. Also gives its slope here.
    static float Curve(float a, float slopeA, float b, float slopeB, float k, float length, out float slope)
    {
        float k2 = k * k, k3 = k2 * k;
        slope = ((6f * k2 - 6f * k) * a + (6f * k - 6f * k2) * b) / length + (3f * k2 - 4f * k + 1f) * slopeA + (3f * k2 - 2f * k) * slopeB;
        return (2f * k3 - 3f * k2 + 1f) * a + (k3 - 2f * k2 + k) * length * slopeA + (3f * k2 - 2f * k3) * b + (k3 - k2) * length * slopeB;
    }

    float Steering(float time, float bend)
    {
        float tension = 1f - 0.6f * Ease(loosens, loosens + 3f, time);
        float since = time - wheelGoes;
        float held = bend * 55f + Wave(time, 1.1f, 7.7f) * 5f * tension;
        return Mathf.Lerp(Mathf.Lerp(held, 85f, Ease(0f, 0.22f, since)), -165f, Ease(0.4f, 0.82f, since));
    }

    void Ride(float time, float pace, float pull)
    {
        float rough = pace / 24f, since = time - wheelGoes;
        float up = (Wave(time, 2.7f, 1.3f) * 0.014f + Wave(time, 9f, 5.1f) * 0.004f) * rough;
        float noseDown = Wave(time, 1.9f, 8.4f) * 0.5f * rough;
        float left = pull * 0.9f + Wave(time, 1.4f, 4.6f) * 0.35f * rough;
        if (since > 0f)
        {
            // Thrown to one side, then to the other, then over the edge of the road.
            left += 5f * Ease(0f, 0.35f, since) - 11f * Ease(0.55f, 1f, since) + 4f * Ease(1.4f, 1.7f, since);
            noseDown += 2.2f * Ease(0f, 0.2f, since);
            float edge = Mathf.Max(0f, since - 1.45f);
            up += Mathf.Sin(edge * 26f) * 0.055f * Mathf.Exp(-edge * 3f);
            noseDown += Mathf.Sin(edge * 21f + 0.6f) * 3.4f * Mathf.Exp(-edge * 2.4f) * Mathf.Clamp01(edge * 20f);
        }
        car.Sway(up, noseDown, left);
    }

    void Dash(float time, float pace)
    {
        float since = time - wheelGoes;
        car.SpeedShown = pace * 2.237f + Wave(time, 1.7f, 6.1f) * 0.8f;
        car.RevsShown = Mathf.Lerp(1.2f, 4.9f, Mathf.InverseLerp(6f, 25f, pace)) + Wave(time, 3f, 9.3f) * 0.08f + 2.3f * Ease(0f, 0.4f, since);
        // Bark this close would burn out to white.
        car.Headlights = 1f - 0.82f * Ease(1.1f, 1.95f, since);
        car.Dials = 0.7f;
        car.Tails = 0.4f;
        car.Blinkers = 0f;
        car.Warnings = 0f;
        car.Door = car.RearDoor = 0f;
        // The window of the radio lights up, and stutters while the static eats the station.
        float lit = Ease(radioOn, radioOn + 0.25f, time);
        if (time >= radioFails)
            lit *= Mathf.Clamp01(0.55f + Wave(time, 17f, 3.9f)) * (1f - Ease(silent - 0.25f, silent, time));
        car.Radio = time >= silent ? 0f : lit;
    }

    // ---- the driver

    void Hold(float time)
    {
        const float Reach = 0.75f;
        float loose = Mathf.InverseLerp(loosens, loosens + 1.1f, time);
        hands.Put(DriverHands.Side.Right, ReachingHand.Shape.Grip, rightTight, rightLoose, Mathf.InverseLerp(loosens + 0.5f, loosens + 1.8f, time));
        if (time < radioOn - Reach)
            hands.Put(DriverHands.Side.Left, ReachingHand.Shape.Grip, leftTight, leftLoose, loose);
        else if (time < radioOn + 0.4f)
            Reaching(Mathf.InverseLerp(radioOn - Reach, radioOn - 0.05f, time));
        else
            Reaching(1f - Mathf.InverseLerp(radioOn + 0.4f, radioOn + 0.4f + Reach, time));
    }

    // The left hand between the wheel and the knob. Its fingers close on the way.
    void Reaching(float part) => hands.Put(DriverHands.Side.Left, part > 0.35f ? ReachingHand.Shape.Key : ReachingHand.Shape.Grip, leftLoose, atKnob, part);

    // Fields of view narrower than normal make every movement look bigger, so the head moves less there.
    void See(float time, float pull, float still, float along)
    {
        Look before = looks[0], now = looks[0];
        for (int i = 1; i < looks.Length && time >= looks[i].at; i++)
        {
            before = now;
            now = looks[i];
        }
        float k = Ease(now.at, now.at + now.time, time);
        eyes.fieldOfView = Mathf.Lerp(before.lens, now.lens, k);
        Quaternion turn = Quaternion.Slerp(Towards(before, along), Towards(now, along), k);

        float loose = (1f - still) * eyes.fieldOfView / WideLens;
        float fright = 1f - 0.75f * Ease(5f, 14f, time);
        var shiver = new Vector3(Wave(time, 0.55f, 1.1f) * 1.3f + Wave(time, 3.3f, 2.2f) * 0.45f * fright, Wave(time, 0.45f, 3.3f) * 1.6f + Wave(time, 2.9f, 4.4f) * 0.4f * fright, Wave(time, 0.5f, 5.5f) * 0.9f) * loose;
        // Breath: quick at first, then slow.
        float calm = Ease(3f, 11f, time);
        float breath = Mathf.Lerp(Mathf.Sin(time * 8.5f) * 0.006f, Mathf.Sin(time * 2.1f) * 0.0025f, calm) * (1f - still);
        float slump = Ease(loosens, loosens + 2f, time);
        var head = new Vector3(-pull * 0.006f, breath - 0.018f * slump, 0.02f * (1f - slump)) + Vector3.Lerp(before.lean, now.lean, k);
        float since = time - wheelGoes;
        if (since > 0f)
        {
            float thrown = Ease(0.1f, 0.4f, since) - 2f * Ease(0.6f, 1.05f, since);
            head += new Vector3(-0.055f * thrown, 0f, 0.05f * Ease(1.3f, 2f, since));
            shiver += new Vector3(Wave(time, 7f, 6.6f) * 2.2f, Wave(time, 6f, 7.1f) * 1.8f, -5f * thrown + Wave(time, 5f, 8.2f) * 1.5f) * Ease(0.35f, 0.7f, since);
        }
        Transform eye = car.Eye;
        eyes.transform.SetPositionAndRotation(eye.TransformPoint(head), eye.rotation * turn * Quaternion.Euler(shiver));
    }

    // Which way the eyes turn for this, seen from the car.
    Quaternion Towards(Look look, float along)
    {
        Transform eye = car.Eye;
        Quaternion turn = look.on switch
        {
            On.Mirror => Quaternion.LookRotation(eye.InverseTransformPoint(mirror.Position)),
            On.Radio => Quaternion.LookRotation(eye.InverseTransformPoint(radioKnob.position)),
            On.Sky => Quaternion.Euler(-9f, 7f, 0f),
            // Into the bend, as drivers do.
            _ => Quaternion.Euler(3f, Mathf.DeltaAngle(road.At(along).rotation.eulerAngles.y, road.At(along + 24f).rotation.eulerAngles.y) * 0.55f, 0f)
        };
        return turn * Quaternion.Euler(look.beside.y, look.beside.x, 0f);
    }

    // ---- the back seat

    // The cross swings with the car. Once he is there it hangs as if nailed to the air.
    void Swing(float time, float pull, float still)
    {
        float free = 1f - still, calm = Mathf.Lerp(1f, 0.45f, Ease(6f, 12f, time));
        float side = (-pull * 3.2f + Mathf.Sin(time * 7.3f) * 5f * calm * (0.6f + 0.4f * Wave(time, 0.5f, 1.9f))) * free;
        float fore = (Mathf.Sin(time * 6.1f + 1f) * 3.5f * calm + Wave(time, 0.8f, 2.9f) * 2f) * free;
        cross.localRotation = Quaternion.Euler(fore, Mathf.Sin(time * 1.7f) * 14f * free, side);
    }

    void CrossSeat(float time)
    {
        sweep.enabled = fill.enabled = false;
        foreach (Crossing pass in crossings)
        {
            if (time <= pass.from || time >= pass.until)
                continue;
            float k = Mathf.InverseLerp(pass.from, pass.until, time);
            float round = Mathf.Lerp(pass.first, pass.last, pass.path.Evaluate(k));
            Transform frame = car.Eye.parent;
            Vector3 way = Quaternion.Euler(-sweepHeight, round, 0f) * Vector3.forward;
            Vector3 lit = car.transform.TransformPoint(pass.on);
            sweep.transform.position = lit + frame.rotation * way * sweepDistance;
            sweep.transform.rotation = Quaternion.LookRotation(lit - sweep.transform.position, frame.up);
            sweep.intensity = pass.strength * Mathf.SmoothStep(0f, 1f, k / 0.10f) * Mathf.SmoothStep(0f, 1f, (1f - k) / 0.22f);
            fill.transform.position = lit + frame.rotation * Quaternion.Euler(10f, -14f, 0f) * Vector3.forward * 0.36f;
            fill.intensity = sweep.intensity * fillPart * 0.008f;
            sweep.enabled = fill.enabled = true;
        }
    }

    // ---- sound

    protected override void Listen(float time)
    {
        float pace = Pace(time) / 24f, since = time - wheelGoes;
        bool heard = (time < silent || time >= silent + silentFor) && time < crash;
        engine.pitch = Mathf.Lerp(0.8f, 1.05f, pace) + 0.12f * Ease(0f, 0.5f, since);
        engine.volume = heard ? engineVolume * Mathf.Lerp(0.45f, 1f, pace) : 0f;
        panting.volume = heard ? breathVolume * (1f - Ease(5f, 9f, time)) : 0f;
        breathing.volume = heard && time < silent ? breathVolume * 0.7f * Ease(5.5f, 8f, time) * (1f - 0.8f * Ease(9f, 14f, time)) : 0f;
        bool playing = time >= hymnIn && time < silent;
        if (playing && !hymn.isPlaying)
        {
            hymn.time = time - hymnIn;
            hymn.Play();
        }
        hymn.volume = playing ? hymnVolume * Ease(hymnIn, hymnIn + 0.5f, time) * (1f - Ease(radioFails, radioFails + 0.9f, time)) : 0f;
        hymn.pitch = 1f - 0.35f * Ease(radioFails + 0.2f, silent, time);
        // The crash has its own end, so it plays on in the black.
        effects.volume = time < silent || time >= silent + silentFor ? 1f : 0f;
    }

    // A smooth random number between -1 and 1, the same every time it is asked for.
    static float Wave(float time, float pace, float seed) => Mathf.PerlinNoise(time * pace + 10f, seed) * 2f - 1f;
}
