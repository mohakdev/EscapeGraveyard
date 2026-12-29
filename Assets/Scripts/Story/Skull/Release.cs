using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.Rendering;
using UnityEngine.UI;

/// <summary>The turn of the story. The player sets the skull down, blood draws a star round it, the wall bursts, and behind it stands what they
/// have been working for. Then somewhere else: he stands up, tears loose and comes. Runs by the clock, so any moment can be looked at in the
/// editor; dragging the slider back to 0 puts everything back. The seconds are those of the table in docs/story.md.</summary>
[DefaultExecutionOrder(-60)] // before PlayerFear shakes the view
public class Release : TimedScene
{
    // In the hidden room.
    const float Touches = 1.3f, HandsGone = 2.2f, BloodStarts = 2.2f, ShakeFrom = 3f, FloorDrawn = 9.5f, GlowFrom = 11.5f, LampDies = 12f;
    const float Silence = 13f, Bursts = 13.8f, HallFrom = 15.8f, HallUntil = 19.5f, StatueLooks = 20.4f, Speaks = 23.2f, Fades = 25f;
    // Under the grave.
    const float Below = 25.6f, CloseUp = 30f, EyesCatch = 31f, Rises = 33f, TearsLeft = 34f, TearsRight = 34.55f, Strains = 34.9f;
    const float HoldsLeft = 35.6f, HoldsRight = 36.1f, BarsGo = 37.4f, Dark = 38.3f;
    // In the wood, and back.
    const float Outside = 38.5f, Stops = 42.4f, Wakes = 43f, End = 45.5f;

    static readonly float[] bells = { 2.2f, 4.2f, 6.2f, 8.2f };

    /// <summary>Places passed at set times, smoothly, without stopping at any.</summary>
    [Serializable]
    class Track
    {
        [Serializable]
        public struct Step
        {
            [Tooltip("Where, and which way it faces.")]
            public Transform pose;
            [Tooltip("When it is there, in seconds of the scene.")]
            public float at;
            [Tooltip("Field of view there, in degrees. 0 is the player's own.")]
            public float lens;
        }

        public Step[] steps = {};

        // x, y, z, then degrees down, round and over, then the lens.
        [NonSerialized] AnimationCurve[] curves;

        /// <summary>Works out the way.</summary>
        /// <param name="from">Where it starts at 0 seconds, if that isn't one of the steps.</param>
        /// <param name="to">Where it ends, if that isn't one of the steps.</param>
        public void Begin(float normalLens, Pose? from = null, Pose? to = null, float end = 0f)
        {
            var poses = new List<Pose>();
            var times = new List<float>();
            var lenses = new List<float>();
            void Add(Pose pose, float at, float lens)
            {
                poses.Add(pose);
                times.Add(at);
                lenses.Add(lens > 0f ? lens : normalLens);
            }
            if (from.HasValue)
                Add(from.Value, 0f, 0f);
            foreach (Step step in steps)
                if (step.pose != null && (times.Count == 0 || step.at > times[times.Count - 1] + 0.001f))
                    Add(new Pose(step.pose.position, step.pose.rotation), step.at, step.lens);
            if (to.HasValue)
                Add(to.Value, end, 0f);
            int count = poses.Count;
            curves = null;
            if (count == 0)
                return;

            var values = new float[7, count];
            Vector3 angles = Vector3.zero;
            for (int i = 0; i < count; i++)
            {
                Vector3 turned = poses[i].rotation.eulerAngles;
                for (int a = 0; a < 3; a++)
                {
                    // The short way round from the last place.
                    angles[a] += Mathf.DeltaAngle(angles[a], turned[a]);
                    values[a, i] = poses[i].position[a];
                    values[a + 3, i] = angles[a];
                }
                values[6, i] = lenses[i];
            }
            curves = new AnimationCurve[7];
            for (int a = 0; a < 7; a++)
            {
                var keys = new Keyframe[count];
                for (int i = 0; i < count; i++)
                {
                    float slope = 0f;
                    if (i > 0 && i < count - 1)
                    {
                        float before = (values[a, i] - values[a, i - 1]) / Mathf.Max(times[i] - times[i - 1], 0.01f);
                        float after = (values[a, i + 1] - values[a, i]) / Mathf.Max(times[i + 1] - times[i], 0.01f);
                        // As in EyePath: gentle where the two differ, and level where it turns back.
                        slope = before * after > 0f ? 2f * before * after / (before + after) : 0f;
                    }
                    keys[i] = new Keyframe(times[i], values[a, i], slope, slope);
                }
                curves[a] = new AnimationCurve(keys);
            }
        }

        /// <summary>True once Begin has found somewhere to go.</summary>
        public bool IsKnown => curves != null;

        public Pose At(float time) => new Pose(
            new Vector3(curves[0].Evaluate(time), curves[1].Evaluate(time), curves[2].Evaluate(time)),
            Quaternion.Euler(curves[3].Evaluate(time), curves[4].Evaluate(time), curves[5].Evaluate(time)));

        public float Lens(float time) => curves[6].Evaluate(time);

        public void DrawGizmos()
        {
            for (int i = 0; i < steps.Length; i++)
            {
                if (steps[i].pose == null)
                    continue;
                Gizmos.DrawWireSphere(steps[i].pose.position, 0.05f);
                Gizmos.DrawRay(steps[i].pose.position, steps[i].pose.forward * 0.4f);
                if (i > 0 && steps[i - 1].pose != null)
                    Gizmos.DrawLine(steps[i - 1].pose.position, steps[i].pose.position);
            }
        }
    }

    [Serializable]
    class Shot : Track
    {
        [Tooltip("How much the camera breathes, in degrees.")]
        public float handheld = 0.5f;
        [Tooltip("How far the picture leans over, in degrees: at its first place, and at its last.")]
        public Vector2 dutch;

        public float Lean(float time) => steps.Length == 0 ? 0f : Mathf.Lerp(dutch.x, dutch.y, Ease(steps[0].at, steps[steps.Length - 1].at, time));
    }

    [Serializable]
    struct Faller
    {
        [Tooltip("Where it stands in the scene is where it falls from.")]
        public Transform thing;
        [Tooltip("How it ends up lying.")]
        public Transform lands;
        [Tooltip("When it starts to slide, in seconds.")]
        public float at;
    }

    [Serializable]
    struct Row
    {
        public Light[] lights;
        [Tooltip("Flames that are only there while it burns.")]
        public GameObject[] flames;
    }

    [Header("The player")]
    [SerializeField] FirstPersonController player;
    [SerializeField] PlayerInteractor interactor;
    [SerializeField] PlayerHands arms;
    [SerializeField] PlayerFear fear;
    [SerializeField] Flashlight flashlight;
    [Tooltip("Where they stand at the end, on the floor, facing the way out. Their body waits here through the whole scene.")]
    [SerializeField] Transform wakesAt;
    [Tooltip("Seconds of holding Interact that skip to the end. 0 turns skipping off.")]
    [SerializeField] float holdToSkip = 1f;

    [Header("Shots: in the hidden room")]
    [Tooltip("0 to 25 seconds, from wherever they stand: down on their knees, back, thrown on the floor, up on their elbows, the statue, the books.")]
    [SerializeField] Shot room = new Shot();
    [Tooltip("43 to 45.5 seconds: lying there, and getting up. It ends standing, by itself.")]
    [SerializeField] Shot waking = new Shot();

    [Header("Shots: elsewhere")]
    [Tooltip("25.6 to 30 seconds: slowly towards the bars.")]
    [SerializeField] Shot cell = new Shot { handheld = 0.15f };
    [Tooltip("30 to 33 seconds: close on the empty hood.")]
    [SerializeField] Shot closeUp = new Shot { handheld = 0.12f };
    [Tooltip("33 to 38.3 seconds: he stands up, and the bars go.")]
    [SerializeField] Shot rising = new Shot { handheld = 0.25f };
    [Tooltip("38.5 to 43 seconds: the grave, then round after him to the church.")]
    [SerializeField] Shot outside = new Shot { handheld = 0.15f };

    [Header("The skull")]
    [Tooltip("The one on the floor. It stands where it is set down.")]
    [SerializeField] Transform skull;
    [Tooltip("The hands that set it down, placed as they hold it there.")]
    [SerializeField] Transform[] skullHands = {};
    [Tooltip("Where it is held in front of the eyes on the way down, in metres from them.")]
    [SerializeField] Vector3 heldInView = new Vector3(0f, -0.2f, 0.46f);
    [Tooltip("Where the hands come from and go back to, for the right one. The left one mirrors it.")]
    [SerializeField] Vector3 outOfView = new Vector3(0.26f, -0.62f, 0.18f);

    [Header("The hidden room")]
    [SerializeField] BloodSigil floorStar;
    [Tooltip("The stream that carries it from the floor's star to the wall.")]
    [SerializeField] BloodSigil stream;
    [SerializeField] BloodSigil wallStar;
    [SerializeField] FlickerLight[] lamps = {};
    [Tooltip("Books and other things that fall as it shakes, between 4 and 12 seconds.")]
    [SerializeField] Faller[] fallers = {};
    [Tooltip("Optional. Hands of a clock, which run away. They turn round their own z.")]
    [SerializeField] Transform[] clockHands = {};
    [SerializeField] WallBurst wall;
    [Tooltip("Behind the wall and before it. They flare as the wall goes, and die away.")]
    [SerializeField] Light[] flares = {};

    [Header("The hall behind it")]
    [Tooltip("The nearest first. They come up one row after another.")]
    [SerializeField] Row[] rows = new Row[5];
    [Tooltip("The red light that climbs the statue, and where it goes.")]
    [SerializeField] Light climbing;
    [SerializeField] Transform climbsFrom, climbsTo;
    [Tooltip("The statue's eyes. They come last.")]
    [SerializeField] Renderer statueEyes;
    [SerializeField, ColorUsage(false, true)] Color statueGlow = new Color(6f, 0.3f, 0.06f);
    [SerializeField] string words = "What did I do?";

    [Header("Under the grave")]
    [Tooltip("The one in the cell. The same as in CellScare.")]
    [SerializeField] HoodedFigure figure;
    [Tooltip("Where he kneels, and where he stands to take the bars.")]
    [SerializeField] Transform kneelsAt, standsAt;
    [Tooltip("His wrists as he holds the bars. Blue arrow along the fingers, green one out of the back of the hand.")]
    [SerializeField] Transform leftOnBar, rightOnBar;
    [Tooltip("Optional. The rest of each chain, fastened in the wall, with its pivot there. Left, then right. They drop as they tear.")]
    [SerializeField] Transform[] tornChains = {};
    [Tooltip("The bars until he touches them. Empty if their pieces are always shown.")]
    [SerializeField] GameObject bars;
    [Tooltip("What is left of their frame. Only there once he has touched them.")]
    [SerializeField] GameObject bentFrame;
    [SerializeField] Burst barPieces = new Burst();
    [SerializeField] ParticleSystem[] barDust = {};
    [Tooltip("In the order in which the gust reaches them.")]
    [SerializeField] FlickerLight[] candles = {};
    [Tooltip("Only there for these shots, such as a light that picks him out.")]
    [SerializeField] GameObject[] belowOnly = {};

    [Header("In the wood")]
    [Tooltip("38.5 to 42.4 seconds: up the steps, past the camera, towards the church.")]
    [SerializeField] Track walk = new Track();
    [Tooltip("When his feet come down. The same as the steps in the sounds.")]
    [SerializeField] float[] footfalls = { 38.95f, 39.55f, 40.15f, 40.7f, 41.25f, 41.8f, 42.3f };
    [SerializeField] GameObject[] outsideOnly = {};
    [Tooltip("Red light in the church's windows. It stays from now on.")]
    [SerializeField] Light[] churchLights = {};
    [Tooltip("Anything else that is there from now on.")]
    [SerializeField] GameObject[] fromNowOn = {};

    [Header("Picture")]
    [SerializeField] CinemaScreen screen;
    [Tooltip("Full-screen image of its own with the Eyelids material.")]
    [SerializeField] Graphic eyelids;
    [Tooltip("How far the eyes are open over the last seconds of the scene.")]
    [SerializeField] AnimationCurve opening = new AnimationCurve(new Keyframe(43.3f, 0f), new Keyframe(43.75f, 0.42f), new Keyframe(43.95f, 0.02f), new Keyframe(44.05f, 0.02f), new Keyframe(44.5f, 1f));
    [Tooltip("Optional. A volume with a blur, for when they are thrown down and when they come to.")]
    [SerializeField] Volume dazed;

    [Header("Sound")]
    [Tooltip("Plays the sounds in the list above. Silent for the moment before the burst.")]
    [SerializeField] AudioSource effects;
    [Tooltip("Optional. Goes with him, for his steps.")]
    [SerializeField] AudioSource atHim;
    [Tooltip("Loops.")]
    [SerializeField] AudioSource quake;
    [SerializeField, Range(0f, 1f)] float quakeVolume = 0.8f;
    [Tooltip("The drone in the basement under the grave. It stops for good as his eyes light up.")]
    [SerializeField] AudioSource drone;

    static readonly int OpenId = Shader.PropertyToID("_Open");
    static readonly int EmissionId = Shader.PropertyToID("_EmissionColor");

    readonly Dictionary<Light, float> strengths = new Dictionary<Light, float>();
    Transform eyes;
    Camera view;
    CharacterController body;
    AudioSource[] voices = {}; // breath and heart
    Light torch;
    InputAction interact;
    Material lids;
    MaterialPropertyBlock block;
    Pose[] fallerStarts, skullHolds, chainStarts;
    Quaternion[] clockStarts;
    Vector3 standing;
    Pose cameFrom, skullHome;
    float normalView = 68f, heard, held, skipBlack;
    [NonSerialized] bool learned;
    bool holding, freshPress, skipping, elsewhere;

    public override float Length => End;

    // ---- starting and ending

    void Awake()
    {
        Learn();
        interact = InputSystem.actions.FindAction("Player/Interact", throwIfNotFound: true);
        lids = new Material(eyelids.material);
        eyelids.material = lids;
        Ended += Finish;
    }

    void Start()
    {
        voices = fear.GetComponents<AudioSource>(); // it has made them by now
        // Before it, or long after it.
        bool done = Story.Chapter >= Chapter.Release;
        ShowRoom(done ? End : 0f);
        ShowWood(done ? End : 0f);
        ShowScreen(0f);
        if (!done)
        {
            // The cell is CellScare's until then. Only what belongs to the shots waits out of sight.
            foreach (GameObject thing in belowOnly)
                thing.SetActive(false);
            if (bars != null)
            {
                bars.SetActive(true);
                barPieces.Pieces.gameObject.SetActive(false);
            }
            if (bentFrame != null)
                bentFrame.SetActive(false);
            return;
        }
        ShowCell(End);
        wall.Finish(true);
        if (drone != null)
            drone.mute = true;
    }

    void OnDestroy()
    {
        if (lids != null)
            Destroy(lids);
    }

    // Puts the player's things back, also if the scene stops halfway.
    void OnDisable() => GiveBack();

    public override void Play(float from = 0f)
    {
        if (IsPlaying)
            return;
        Story.Set(SkullPlace.PlacedId);
        holding = true;
        player.InputBlocked = true;
        interactor.Allowed = false;
        cameFrom = new Pose(eyes.position, eyes.rotation);
        standing = eyes.localPosition;
        // Their body waits where they will get up. A CharacterController puts itself back unless it is off while it is moved.
        body.enabled = false;
        player.transform.SetPositionAndRotation(wakesAt.position, wakesAt.rotation);
        body.enabled = true;
        heard = from - 0.001f;
        held = skipBlack = 0f;
        freshPress = skipping = elsewhere = false;
        WindController.Hush = 1f;
        FindWays();
        base.Play(from);
    }

    public override void Stop()
    {
        base.Stop();
        GiveBack();
    }

    void Finish()
    {
        GiveBack();
        // Saved as soon as they stand there with the controls in their hands.
        Story.StartChapter(Chapter.Release);
    }

    void GiveBack()
    {
        if (!holding)
            return;
        holding = false;
        WindController.Hush = 0f;
        Quiet();
        foreach (AudioSource voice in voices)
            if (voice != null)
                voice.mute = false;
        if (screen != null)
        {
            screen.Black = 0f;
            screen.Bars = 0f;
        }
        if (eyelids != null)
            eyelids.gameObject.SetActive(false);
        if (dazed != null)
            dazed.weight = 0f;
        if (arms != null)
            arms.Lowered = 0f;
        if (flashlight != null)
        {
            flashlight.enabled = true;
            torch.enabled = Flashlight.IsHeld;
        }
        if (fear != null)
            fear.Tremor = 0f;
        if (view != null)
            view.fieldOfView = normalView;
        if (eyes != null && player != null)
        {
            eyes.localPosition = standing;
            // Also makes the controls forget how far down they were looking.
            player.TurnTowards(eyes.position + player.transform.forward * 5f, 360f);
        }
        if (interactor != null)
            interactor.Allowed = true;
        if (player != null)
            player.InputBlocked = false;
    }

    // Sounds under this object, and those in the list that play from everywhere.
    void Quiet()
    {
        foreach (AudioSource source in GetComponentsInChildren<AudioSource>())
            source.Stop();
        foreach (AudioSource source in new[] { effects, atHim, quake })
            if (source != null)
                source.Stop();
    }

    protected override void LateUpdate()
    {
        if (IsPlaying)
            Skip();
        base.LateUpdate();
    }

    // Held for a second, it goes black and on to where they wake up.
    void Skip()
    {
        bool pressed = interact.IsPressed();
        // The press that set the skull down doesn't count.
        freshPress |= !pressed;
        held = pressed && freshPress ? held + Time.deltaTime : 0f;
        if (holdToSkip > 0f && held >= holdToSkip && Now < Wakes - 1f)
            skipping = true;
        skipBlack = Mathf.MoveTowards(skipBlack, skipping ? 1f : 0f, Time.deltaTime / 0.4f);
        if (!skipping || skipBlack < 1f)
            return;
        skipping = false;
        Quiet();
        heard = Wakes;
        base.Play(Wakes);
    }

    // ---- what is where

    // How things are before the scene touches them.
    void Learn()
    {
        if (learned)
            return;
        learned = true;
        eyes = interactor.transform;
        view = eyes.GetComponent<Camera>();
        body = player.GetComponent<CharacterController>();
        torch = flashlight.GetComponent<Light>();
        normalView = view.fieldOfView;
        standing = eyes.localPosition;
        cameFrom = new Pose(eyes.position, eyes.rotation);
        fallerStarts = Array.ConvertAll(fallers, faller => new Pose(faller.thing.position, faller.thing.rotation));
        clockStarts = Array.ConvertAll(clockHands, hand => hand.localRotation);
        chainStarts = Array.ConvertAll(tornChains, chain => new Pose(chain.position, chain.rotation));
        skullHome = new Pose(skull.position, skull.rotation);
        skullHolds = Array.ConvertAll(skullHands, hand => new Pose(skull.InverseTransformPoint(hand.position), Quaternion.Inverse(skull.rotation) * hand.rotation));
        strengths.Clear();
        foreach (Row row in rows)
            foreach (Light light in row.lights ?? new Light[0])
                strengths[light] = light.intensity;
        foreach (Light light in churchLights)
            strengths[light] = light.intensity;
        if (climbing != null)
            strengths[climbing] = climbing.intensity;
        foreach (Light light in flares)
            strengths[light] = light.intensity;
        FindWays();
    }

    void FindWays()
    {
        bool live = Application.isPlaying && holding;
        room.Begin(normalView, live ? cameFrom : (Pose?)null);
        cell.Begin(normalView);
        closeUp.Begin(normalView);
        rising.Begin(normalView);
        outside.Begin(normalView);
        walk.Begin(normalView);
        waking.Begin(normalView, null, new Pose(wakesAt.position + Vector3.up * standing.y, wakesAt.rotation), End - 0.1f);
    }

    /// <summary>The whole scene at one moment.</summary>
    public override void Show(float time)
    {
#if UNITY_EDITOR
        if (!Application.isPlaying)
        {
            if (time <= 0f)
            {
                PutBack();
                return;
            }
            if (before == null || before.IsEmpty)
                TakeDown();
            Learn();
            FindWays();
            arms.gameObject.SetActive(false);
            torch.enabled = time < LampDies || time >= Wakes;
        }
#endif
        See(time);
        ShowRoom(time);
        // Before that, whoever is down there can wait.
        elsewhere |= time >= Fades || !Application.isPlaying;
        if (elsewhere)
            ShowCell(Mathf.Max(time, Below));
        ShowWood(time);
        ShowScreen(time);
        if (Application.isPlaying)
            HoldPlayer(time);
    }

    void HoldPlayer(float time)
    {
        arms.Lowered = Mathf.Clamp01(time / 0.35f) * (1f - Ease(End - 0.75f, End - 0.1f, time));
        // It dies with the lamp, and the player only gets it back at the end. Off, so that F does nothing meanwhile.
        bool lit = Flashlight.IsHeld && (time < LampDies || time >= End - 0.6f);
        flashlight.enabled = lit;
        // Nobody holds a torch while both hands are on the skull.
        torch.enabled = lit && (time < 0.15f || time > HandsGone + 0.3f) && !Stutters(time, 10.2f, LampDies, 7.7f) && !Stutters(time, End - 0.6f, End - 0.1f, 3.3f);
    }

    // ---- the camera

    void See(float time)
    {
        Shot shot = time < Below ? room : time < CloseUp ? cell : time < Rises ? closeUp : time < Outside ? rising : time < Wakes ? outside : waking;
        if (!shot.IsKnown)
            return;
        Pose at = shot.At(time);
        // Even the breath stops for the silence.
        float loose = shot.handheld * (1f - Ease(Silence - 0.4f, Silence, time) * (1f - Ease(Bursts, Bursts + 0.1f, time)));
        // Shaken off their feet, and up on trembling elbows.
        loose *= 1f + 2.2f * Fading(time, Bursts, 1.1f);
        if (shot == waking)
            loose *= 1f - Ease(End - 0.8f, End - 0.1f, time);
        var drift = new Vector3(Wave(time, 0.42f, 1.1f) + 0.35f * Wave(time, 1.9f, 2.2f), 1.15f * Wave(time, 0.35f, 3.3f) + 0.3f * Wave(time, 1.6f, 4.4f), 0.6f * Wave(time, 0.3f, 5.5f)) * loose;
        float breath = Mathf.Sin(time * 2.4f) * 0.006f * loose;
        eyes.SetPositionAndRotation(at.position + Vector3.up * breath, at.rotation * Quaternion.Euler(drift) * Quaternion.Euler(0f, 0f, shot.Lean(time)));
        view.fieldOfView = shot.Lens(time);
        if (time < Below)
            ShowSkull(time);
        else
            HideSkullHands();
    }

    // Up into view, down onto the boards, and the hands let go and draw back.
    void ShowSkull(float time)
    {
        skull.gameObject.SetActive(true);
        if (time >= HandsGone)
            HideSkullHands();
        Vector3 floor = skullHome.position;
        Quaternion lies = skullHome.rotation;
        Vector3 below = eyes.TransformPoint(new Vector3(0f, outOfView.y, 0.4f)), shown = eyes.TransformPoint(heldInView);
        float up = Ease(0.05f, 0.6f, time), down = Ease(0.55f, Touches, time);
        // The last of it goes slowly, as with something that mustn't make a sound.
        down = 1f - Mathf.Pow(1f - down, 1.6f);
        Vector3 place = Vector3.Lerp(Vector3.Lerp(below, shown, up), floor, down);
        Quaternion turn = Quaternion.Slerp(lies * Quaternion.Euler(-14f, 4f, 5f), lies, down);
        skull.SetPositionAndRotation(place, turn);
        for (int i = 0; i < skullHands.Length && time < HandsGone; i++)
        {
            Transform hand = skullHands[i];
            hand.gameObject.SetActive(true);
            Vector3 holds = skull.TransformPoint(skullHolds[i].position);
            float side = Vector3.Dot(holds - skull.position, eyes.right) < 0f ? -1f : 1f;
            // They open first, wait a moment, and then can't get away fast enough.
            float opens = Ease(Touches + 0.12f, Touches + 0.4f, time), leaves = Mathf.InverseLerp(Touches + 0.35f, HandsGone, time);
            leaves *= leaves;
            Vector3 away = eyes.TransformPoint(new Vector3(outOfView.x * side, outOfView.y, outOfView.z));
            Vector3 at = holds + eyes.right * (side * 0.05f * opens) + Vector3.up * (0.03f * opens);
            hand.SetPositionAndRotation(Vector3.Lerp(at, away, leaves), Quaternion.AngleAxis(side * 14f * opens, eyes.forward) * skull.rotation * skullHolds[i].rotation);
        }
    }

    void HideSkullHands()
    {
        foreach (Transform hand in skullHands)
            if (hand != null)
                hand.gameObject.SetActive(false);
    }

    // ---- the hidden room and the hall

    void ShowRoom(float time)
    {
        if (time <= 0f || time >= HandsGone)
        {
            // Nothing lies there yet, or it has been set down.
            skull.gameObject.SetActive(time > 0f);
            skull.SetPositionAndRotation(skullHome.position, skullHome.rotation);
            HideSkullHands();
        }

        // Each stroke of the bell drives it on. It flares as the wall goes, and smoulders from then on.
        float glow = 0.9f * Ease(GlowFrom, Silence, time) * (1f + 1.6f * Fading(time, Bursts, 1.4f)) * (0.93f + 0.07f * Mathf.PerlinNoise(time * 3f, 1.7f));
        floorStar.Set(Blood(time), Mathf.Lerp(1f, 0.45f, Ease(Silence, 40f, time)), glow);
        if (stream != null)
            stream.Set(Mathf.InverseLerp(FloorDrawn - 0.2f, FloorDrawn + 0.4f, time), 1f, glow);
        float climbed = Mathf.InverseLerp(FloorDrawn + 0.3f, Silence - 0.15f, time);
        wallStar.Set(time < Bursts ? climbed * climbed * (3f - 2f * climbed) * 0.5f + climbed * 0.5f : 0f, 1f, glow * 1.15f);

        for (int i = 0; i < lamps.Length; i++)
        {
            // One after the other, and the last of them as the star is whole.
            float dies = LampDies - 0.45f * (lamps.Length - 1 - i);
            PutOut(lamps[i], time >= dies || Stutters(time, 6f, dies, 1.9f + 3.3f * i) || Dips(time));
        }
        for (int i = 0; i < fallers.Length; i++)
        {
            Pose at = Tumble(fallerStarts[i], new Pose(fallers[i].lands.position, fallers[i].lands.rotation), time - fallers[i].at);
            fallers[i].thing.SetPositionAndRotation(at.position, at.rotation);
        }
        // They race, and stop dead with everything else.
        float raced = Mathf.Clamp(time, ShakeFrom, Silence) - ShakeFrom;
        for (int i = 0; i < clockHands.Length; i++)
            clockHands[i].localRotation = clockStarts[i] * Quaternion.Euler(0f, 0f, -26f * Mathf.Pow(raced, 2.3f) / (1f + 11f * i));

        wall.Show(time - Bursts);
        foreach (Light light in flares)
            Burn(light, Mathf.Max(0f, Fading(time, Bursts, 1.7f) * (0.8f + 0.2f * Mathf.PerlinNoise(time * 17f, 3.7f)) - 0.02f));
        LightHall(time);
    }

    // It comes in surges, one for every bell.
    static float Blood(float time)
    {
        if (time <= BloodStarts)
            return 0f;
        float drawn = 0f;
        for (int i = 0; i < bells.Length; i++)
        {
            float until = i + 1 < bells.Length ? bells[i + 1] : FloorDrawn, k = Mathf.InverseLerp(bells[i], until, time);
            drawn += Mathf.Lerp(k, 1f - Mathf.Pow(1f - k, 3f), 0.6f) / bells.Length;
        }
        return drawn;
    }

    void LightHall(float time)
    {
        for (int i = 0; i < rows.Length; i++)
        {
            float since = time - Mathf.Lerp(HallFrom, HallUntil, rows.Length > 1 ? (float)i / (rows.Length - 1) : 0f);
            // A gulp of flame, then steady.
            float level = since < 0f ? 0f : Mathf.Clamp01(since / 0.1f) * (1f + 0.9f * Mathf.Exp(-since * 4f)) * (0.86f + 0.14f * Mathf.PerlinNoise(time * 6f, i * 3.1f));
            foreach (Light light in rows[i].lights ?? new Light[0])
                Burn(light, level);
            foreach (GameObject flame in rows[i].flames ?? new GameObject[0])
                flame.SetActive(since >= 0f);
        }
        if (climbing != null)
        {
            float up = Ease(HallFrom + 0.3f, StatueLooks - 0.2f, time);
            climbing.transform.position = Vector3.Lerp(climbsFrom.position, climbsTo.position, up);
            Burn(climbing, Ease(HallFrom, HallFrom + 0.8f, time) * (0.9f + 0.1f * Mathf.PerlinNoise(time * 4f, 8.8f)));
        }
        if (statueEyes == null)
            return;
        float looks = time < StatueLooks ? 0f : Mathf.Clamp01((time - StatueLooks) / 0.15f) * (1f + 1.5f * Fading(time, StatueLooks, 2.5f));
        block ??= new MaterialPropertyBlock();
        block.SetColor(EmissionId, statueGlow * looks);
        statueEyes.SetPropertyBlock(block);
    }

    void Burn(Light light, float level)
    {
        if (light == null)
            return;
        // Those that shimmer by themselves go on doing it after the scene.
        if (light.TryGetComponent(out FlickerLight shimmer))
            shimmer.Out = level <= 0f;
        light.enabled = level > 0f;
        light.intensity = strengths[light] * level;
    }

    static void PutOut(FlickerLight lamp, bool dark)
    {
        if (lamp == null)
            return;
        lamp.Out = dark;
        // It doesn't run in the editor.
        if (!Application.isPlaying)
            lamp.GetComponent<Light>().enabled = !dark;
    }

    // Slides off its shelf, turns over once on the way down, and gives one small hop.
    static Pose Tumble(Pose from, Pose to, float time)
    {
        const float Slide = 0.3f, Hop = 0.17f;
        if (time <= 0f)
            return from;
        Vector3 flat = Vector3.ProjectOnPlane(to.position - from.position, Vector3.up);
        float drop = Mathf.Max(from.position.y - to.position.y, 0.02f), fall = Mathf.Sqrt(2f * drop / 9.81f);
        if (time < Slide)
        {
            float k = time / Slide;
            return new Pose(from.position + flat * (0.3f * k * k), Quaternion.Slerp(from.rotation, to.rotation, 0.05f * k * k));
        }
        float falling = (time - Slide) / fall, hop = Mathf.Clamp01((time - Slide - fall) / Hop);
        if (falling < 1f)
            return new Pose(from.position + flat * (0.3f + 0.6f * falling) + Vector3.down * (drop * falling * falling), Quaternion.SlerpUnclamped(from.rotation, to.rotation, 0.05f + 1.03f * falling));
        Vector3 place = Vector3.Lerp(from.position + flat * 0.9f, to.position, hop);
        place.y = to.position.y + 0.16f * hop * (1f - hop);
        return new Pose(place, Quaternion.SlerpUnclamped(from.rotation, to.rotation, 1.08f - 0.08f * hop));
    }

    // ---- under the grave

    void ShowCell(float time)
    {
        bool there = time < Dark, gone = time >= Wakes;
        foreach (GameObject thing in belowOnly)
            thing.SetActive(there && time >= Below);
        for (int i = 0; i < candles.Length; i++)
        {
            float reached = BarsGo + 0.06f + 0.4f * i / Mathf.Max(candles.Length - 1, 1);
            PutOut(candles[i], time >= reached || Stutters(time, reached - 0.5f, reached, i * 1.3f) || Stutters(time, TearsLeft, TearsLeft + 0.35f, i * 2.1f));
        }

        // The bars tremble under his hands, bend, and go.
        float strain = Ease(HoldsLeft - 0.1f, BarsGo - 0.15f, time);
        bool touched = bars == null || time >= HoldsLeft - 0.1f;
        if (bars != null)
            bars.SetActive(!touched);
        if (bentFrame != null)
            bentFrame.SetActive(touched);
        if (barPieces.Pieces != null)
            barPieces.Pieces.gameObject.SetActive(touched);
        barPieces.Show(time - BarsGo, strain);
        foreach (ParticleSystem dust in barDust)
            Burst.Puff(dust, time - BarsGo);

        DropChain(0, time - TearsLeft);
        DropChain(1, time - TearsRight);

        if (gone && Application.isPlaying)
        {
            figure.gameObject.SetActive(false);
            return;
        }
        figure.gameObject.SetActive(!gone);
        if (time < Outside)
            PoseInCell(time);
    }

    void PoseInCell(float time)
    {
        // He pulls once before the first chain goes, gives with each of them, and is up before the second has stopped swinging.
        float left = 1f - Ease(TearsLeft, TearsLeft + 0.22f, time), right = 1f - Ease(TearsRight, TearsRight + 0.22f, time);
        float heave = Ease(Rises + 0.2f, TearsLeft, time) * left + 0.7f * Ease(TearsLeft + 0.2f, TearsRight, time) * right * (1f - left);
        float up = Ease(TearsLeft + 0.05f, 36f, time);
        // He has to duck under the lintel.
        figure.Kneel = Mathf.Max(1f - up, 0.38f * Ease(BarsGo, BarsGo + 0.25f, time));

        // To the bars, and through them.
        float walked = Ease(Strains - 0.1f, HoldsLeft + 0.35f, time), through = Mathf.Max(0f, time - BarsGo);
        Vector3 place = Vector3.Lerp(kneelsAt.position, standsAt.position, walked);
        Quaternion faces = Quaternion.Slerp(kneelsAt.rotation, standsAt.rotation, walked);
        Vector3 ahead = faces * Vector3.forward;
        // Leaning on them, back for the last push, and then nothing stands in his way.
        float push = Ease(HoldsRight, BarsGo - 0.25f, time) * 0.05f - Ease(BarsGo - 0.3f, BarsGo - 0.08f, time) * 0.12f + Mathf.Min(1f, through / 0.12f) * 0.2f;
        place += ahead * (push + 0.035f * heave + 1.9f * through * through);
        float tremble = Ease(HoldsRight, BarsGo - 0.1f, time) * (1f - Mathf.Min(1f, through * 8f));
        place += new Vector3(Wave(time, 21f, 1.2f), 0f, Wave(time, 23f, 4.8f)) * (0.006f * Mathf.Max(tremble, heave * 0.7f));
        figure.transform.SetPositionAndRotation(place, faces * Quaternion.Euler(5f * heave + 60f * push, 0f, 0f));

        // Two coals that catch, sink, and burn up.
        float lit = time < EyesCatch ? 0f : 0.55f * Ease(EyesCatch, EyesCatch + 0.12f, time) - 0.35f * Ease(EyesCatch + 0.16f, EyesCatch + 0.4f, time) + 0.8f * Ease(EyesCatch + 0.5f, EyesCatch + 1.3f, time);
        figure.Eyes = lit * (1f + 0.8f * Ease(BarsGo, BarsGo + 0.4f, time));
        // The head hangs until they have caught. It comes up last of all, and stays down with every pull.
        float lifts = Ease(EyesCatch + 0.6f, EyesCatch + 1.8f, time);
        figure.Bow = 40f - 6f * lifts + 10f * heave;
        // Into the lens in the close-up. Afterwards past it, until he has the bars in his hands.
        Vector3 looksAt = place + ahead * 4f + Vector3.up * 1.35f;
        if (time < Rises && closeUp.IsKnown)
            looksAt = closeUp.At(CloseUp).position;
        else if (rising.IsKnown)
            looksAt = Vector3.Lerp(looksAt, rising.At(Dark).position, Ease(35f, 36.5f, time));
        figure.LookAt(looksAt, lifts * (1f - 0.55f * heave));
        figure.Still = Mathf.Max(1f - Ease(CloseUp, EyesCatch + 0.4f, time), 0.85f * Ease(HoldsRight, HoldsRight + 0.4f, time));
        figure.Stream = 0.25f * Ease(Strains, Strains + 0.4f, time) * (1f - Ease(HoldsLeft, HoldsLeft + 0.5f, time)) + 0.6f * Ease(0f, 0.4f, through);
        figure.Sway = 0.5f * Fading(time, TearsLeft, 2.5f) - 0.6f * Fading(time, TearsRight, 2.5f);

        PoseArm(HoodedFigure.Side.Left, leftOnBar, time, TearsLeft, HoldsLeft, left, ahead, through);
        PoseArm(HoodedFigure.Side.Right, rightOnBar, time, TearsRight, HoldsRight, right, ahead, through);
        figure.Show(time);
        if (atHim != null)
            atHim.transform.position = figure.Neck;
    }

    // Chained, flung loose, then out to the bar: fingers wide on the way, shut round it on arrival.
    void PoseArm(HoodedFigure.Side side, Transform onBar, float time, float tears, float takes, float held, Vector3 ahead, float through)
    {
        figure.Hold(side, held);
        float since = time - tears;
        figure.Swing(side, since > 0f ? (ahead + Vector3.up * 0.4f) * (1.3f * Mathf.Exp(-1.7f * since) * Mathf.Cos(7f * since)) : Vector3.zero);
        float reach = Ease(takes - 0.55f, takes, time);
        var grip = new Pose(onBar.position, onBar.rotation);
        // From above, so that it comes down on the iron.
        grip.position += (Vector3.up * 0.16f - ahead * 0.12f) * (1f - reach) + ahead * Mathf.Min(0.35f, through * 2.5f);
        figure.Reach(side, grip, reach);
        float shut = Ease(takes - 0.04f, takes + 0.14f, time) * (1f - Ease(0.04f, 0.18f, through));
        figure.Grip(side, Mathf.Max(shut, 0.75f * held + 0.25f * (1f - reach) * (1f - held)));
        figure.Spread(side, Mathf.Clamp01(Ease(takes - 0.4f, takes - 0.12f, time) - shut + 0.5f * Fading(time, tears, 4f)));
    }

    // The part that stays in the wall falls against it, and swings until it hangs.
    void DropChain(int index, float since)
    {
        if (index >= tornChains.Length || tornChains[index] == null)
            return;
        Transform chain = tornChains[index];
        Pose start = chainStarts[index];
        if (since <= 0f)
        {
            chain.SetPositionAndRotation(start.position, start.rotation);
            return;
        }
        HoodedFigure.Side side = index == 0 ? HoodedFigure.Side.Left : HoodedFigure.Side.Right;
        Vector3 taut = figure.HeldAt(side, out Vector3 wrist) ? (wrist - start.position).normalized : kneelsAt.position - start.position;
        Quaternion fallen = Quaternion.FromToRotation(taut, Vector3.down);
        float swung = 1f - Mathf.Exp(-2.4f * since) * Mathf.Cos(8f * since);
        chain.SetPositionAndRotation(start.position, Quaternion.SlerpUnclamped(Quaternion.identity, fallen, swung) * start.rotation);
    }

    // ---- in the wood

    void ShowWood(float time)
    {
        bool there = time >= Dark && time < Wakes;
        foreach (GameObject thing in outsideOnly)
            thing.SetActive(there);
        foreach (GameObject thing in fromNowOn)
            thing.SetActive(time >= Dark);
        foreach (Light light in churchLights)
            Burn(light, time >= Dark ? 0.85f + 0.15f * Mathf.PerlinNoise(time * 2.5f, 6.1f) : 0f);
        if (time < Outside || time >= Wakes || !walk.IsKnown)
            return;

        // Every step carries him on, and between them he almost stands.
        float warped = Stepped(time, out float landed);
        Pose at = walk.At(warped);
        at.position += Vector3.down * (0.035f * Mathf.Exp(-landed * 7f)) + Vector3.up * (0.02f * Mathf.Clamp01(landed / 0.3f));
        figure.gameObject.SetActive(true);
        figure.Relax();
        figure.transform.SetPositionAndRotation(at.position, at.rotation * Quaternion.Euler(0f, 0f, Wave(time, 0.8f, 2.4f) * 1.2f));
        figure.Eyes = 1.5f;
        figure.Bow = 6f;
        figure.Stream = 0.3f * (1f - Ease(Stops - 0.2f, Stops + 0.2f, time));
        // He stops, and only then does the hood come round to us.
        Vector3 us = outside.IsKnown ? outside.At(time).position : at.position + at.rotation * Vector3.forward;
        figure.LookAt(us, Ease(Stops + 0.05f, Stops + 0.45f, time));
        figure.Still = Ease(Stops - 0.1f, Stops, time);
        figure.Show(time);
        if (atHim != null)
            atHim.transform.position = at.position;
    }

    // Time that runs in steps. Also how long ago the last foot came down.
    float Stepped(float time, out float landed)
    {
        float last = Outside, next = Stops;
        foreach (float fall in footfalls)
        {
            if (fall <= time)
                last = fall;
            else if (fall < next)
                next = fall;
        }
        landed = time - last;
        if (last >= next)
            return last;
        float k = Mathf.Clamp01((time - last) / (next - last));
        return Mathf.Lerp(last, next, Mathf.Lerp(k, Mathf.SmoothStep(0f, 1f, k), 0.7f));
    }

    // ---- the picture

    void ShowScreen(float time)
    {
        bool cut = (time >= Fades && time < Below) || (time >= Dark && time < Outside);
        float black = cut ? Mathf.Clamp01((time - Fades) / 0.12f) : time >= Below ? 1f - Mathf.Clamp01((time - Below) / 0.35f) : 0f;
        if (time >= CloseUp && !cut)
            black = 0f;
        screen.Black = Mathf.Max(black, skipBlack);
        screen.Bars = time >= Below - 0.4f && time < Wakes ? 1f : 0f;
        bool waking = time >= Wakes && time < End;
        eyelids.gameObject.SetActive(waking);
        if (waking && lids != null)
            lids.SetFloat(OpenId, Mathf.Clamp01(opening.Evaluate(time)));
        else if (waking && !Application.isPlaying)
            screen.Black = 1f - Mathf.Clamp01(opening.Evaluate(time)); // never touches the material's file
        if (dazed != null)
            dazed.weight = Mathf.Max(Ease(Bursts + 0.45f, Bursts + 0.75f, time) * (1f - Ease(Bursts + 1f, 16.8f, time)), time >= Wakes ? 1f - Ease(Wakes + 0.8f, End - 0.4f, time) : 0f);
    }

    // ---- what is heard and felt

    protected override void Listen(float time)
    {
        bool silent = time >= Silence && time < Bursts, away = time >= Fades && time < Wakes;
        effects.volume = silent ? 0f : 1f - skipBlack;
        foreach (AudioSource voice in voices)
            voice.mute = silent || away;
        float shaking = Shaking(time);
        fear.Tremor = shaking;
        if (!away)
            fear.Fear = Mathf.Max(fear.Fear, 0.7f * Ease(1f, Silence, time));

        float rumble = quakeVolume * (1f - skipBlack) * Mathf.Clamp01(shaking * 1.1f);
        if (time >= Outside)
            rumble = 0f;
        quake.volume = silent ? 0f : Mathf.MoveTowards(quake.volume, rumble, Time.deltaTime * 2.5f);
        if (quake.volume > 0.001f && !quake.isPlaying)
            quake.Play();
        else if (quake.volume <= 0.001f && quake.isPlaying)
            quake.Stop();
        if (drone != null && time >= CloseUp)
            drone.mute = true;
        WindController.Hush = time < Outside || time >= Wakes ? 1f : 0.72f;

        if (Passes(Bursts, time))
            fear.Scare(1f);
        if (Passes(BarsGo, time))
            fear.Jolt(0.55f);
        if (Passes(Speaks, time))
            ScreenMessage.Show(words);
        heard = time;
    }

    bool Passes(float moment, float time) => heard < moment && time >= moment;

    // How much the ground moves, 0 to 1.
    float Shaking(float time)
    {
        if (time < Silence)
        {
            float growing = Mathf.Pow(Mathf.InverseLerp(ShakeFrom, Silence, time), 1.4f);
            foreach (float bell in bells)
                growing += 0.14f * Fading(time, bell, 4f);
            return Mathf.Clamp01(growing);
        }
        if (time < Bursts)
            return 0f;
        float shaking = 0.9f * Fading(time, Bursts, 1.5f) + 0.45f * Fading(time, TearsLeft, 5f) + 0.45f * Fading(time, TearsRight, 5f) + 0.9f * Fading(time, BarsGo, 3f);
        if (time < BarsGo)
            shaking += 0.18f * Ease(HoldsRight, BarsGo, time);
        if (time >= Outside && time < Wakes)
        {
            Stepped(time, out float landed);
            shaking = 0.14f * Mathf.Exp(-landed * 9f);
        }
        return Mathf.Clamp01(shaking);
    }

    // 1 at this moment, and dying away after it. 0 before it.
    static float Fading(float time, float from, float pace) => time < from ? 0f : Mathf.Exp(-(time - from) * pace);

    // A lamp that is losing its hold: more and more often dark between these two moments.
    static bool Stutters(float time, float from, float until, float seed) =>
        time > from && time < until && Mathf.PerlinNoise(time * 13f, seed) < Mathf.Lerp(0.18f, 0.62f, Mathf.InverseLerp(from, until, time));

    // Every bell takes the light away for an instant.
    static bool Dips(float time)
    {
        foreach (float bell in bells)
            if (time > bell && time < bell + 0.09f)
                return true;
        return false;
    }

    // A smooth random number between -1 and 1, the same every time it is asked for.
    static float Wave(float time, float pace, float seed) => Mathf.PerlinNoise(time * pace + 10f, seed) * 2f - 1f;

    void OnDrawGizmosSelected()
    {
        Gizmos.color = new Color(1f, 0.5f, 0.2f);
        foreach (Track way in new Track[] { room, waking, cell, closeUp, rising, outside })
            way.DrawGizmos();
        Gizmos.color = new Color(1f, 0.15f, 0.1f);
        walk.DrawGizmos();
        barPieces.DrawGizmos();
        if (wakesAt != null)
            Gizmos.DrawWireCube(wakesAt.position + Vector3.up * 0.9f, new Vector3(0.7f, 1.8f, 0.7f));
    }

#if UNITY_EDITOR
    // ---- the slider in the editor moves the real objects, so they are remembered first, and put back at 0, on saving and on Play

    /// <summary>How a part of the scene stood before the slider moved it.</summary>
    [Serializable]
    class Before
    {
        [SerializeField] List<GameObject> things = new List<GameObject>();
        [SerializeField] List<bool> on = new List<bool>();
        [SerializeField] List<Vector3> places = new List<Vector3>();
        [SerializeField] List<Quaternion> turns = new List<Quaternion>();
        [SerializeField] List<Light> lights = new List<Light>();
        [SerializeField] List<bool> lit = new List<bool>();
        [SerializeField] List<float> strengths = new List<float>();
        [SerializeField] List<Renderer> renderers = new List<Renderer>();
        [SerializeField] List<bool> shown = new List<bool>();
        [SerializeField] List<SkinnedMeshRenderer> bodies = new List<SkinnedMeshRenderer>();
        [SerializeField] List<float> shapes = new List<float>();

        public bool IsEmpty => things.Count == 0;

        public void Add(GameObject thing, bool withChildren)
        {
            if (thing == null || things.Contains(thing))
                return;
            things.Add(thing);
            on.Add(thing.activeSelf);
            places.Add(thing.transform.localPosition);
            turns.Add(thing.transform.localRotation);
            if (thing.TryGetComponent(out Light light))
            {
                lights.Add(light);
                lit.Add(light.enabled);
                strengths.Add(light.intensity);
            }
            if (thing.TryGetComponent(out Renderer renderer))
            {
                renderers.Add(renderer);
                shown.Add(renderer.enabled);
            }
            if (thing.TryGetComponent(out SkinnedMeshRenderer body) && body.sharedMesh != null)
            {
                bodies.Add(body);
                for (int i = 0; i < body.sharedMesh.blendShapeCount; i++)
                    shapes.Add(body.GetBlendShapeWeight(i));
            }
            if (!withChildren)
                return;
            foreach (Transform child in thing.transform)
                Add(child.gameObject, true);
        }

        public void PutBack()
        {
            for (int i = 0; i < things.Count; i++)
            {
                if (things[i] == null)
                    continue;
                things[i].transform.localPosition = places[i];
                things[i].transform.localRotation = turns[i];
                if (things[i].activeSelf != on[i])
                    things[i].SetActive(on[i]);
            }
            for (int i = 0; i < lights.Count; i++)
            {
                if (lights[i] == null)
                    continue;
                lights[i].enabled = lit[i];
                lights[i].intensity = strengths[i];
            }
            for (int i = 0; i < renderers.Count; i++)
            {
                if (renderers[i] == null)
                    continue;
                renderers[i].enabled = shown[i];
                renderers[i].SetPropertyBlock(null);
            }
            int next = 0;
            foreach (SkinnedMeshRenderer body in bodies)
                for (int i = 0; body != null && i < body.sharedMesh.blendShapeCount; i++)
                    body.SetBlendShapeWeight(i, shapes[next++]);
            foreach (object list in new object[] { things, on, places, turns, lights, lit, strengths, renderers, shown, bodies, shapes })
                ((System.Collections.IList)list).Clear();
        }
    }

    Before before = new Before();

    void TakeDown()
    {
        before ??= new Before();
        void Add(Component part, bool withChildren = true) => before.Add(part != null ? part.gameObject : null, withChildren);
        normalView = interactor.GetComponent<Camera>().fieldOfView;
        Add(interactor, false);
        Add(arms, false);
        Add(flashlight, false);
        Add(skull);
        Add(floorStar);
        Add(stream);
        Add(wallStar);
        foreach (FlickerLight lamp in lamps)
            Add(lamp);
        Add(climbing);
        Add(statueEyes);
        Add(figure);
        Add(barPieces.Pieces);
        Add(eyelids, false);
        Add(atHim, false);
        foreach (Transform hand in skullHands)
            Add(hand);
        foreach (Faller faller in fallers)
            Add(faller.thing);
        foreach (Transform hand in clockHands)
            Add(hand);
        foreach (Transform chain in tornChains)
            Add(chain);
        foreach (FlickerLight candle in candles)
            Add(candle);
        foreach (Light light in churchLights)
            Add(light);
        foreach (ParticleSystem dust in barDust)
            Add(dust);
        foreach (Row row in rows)
        {
            foreach (Light light in row.lights ?? new Light[0])
                Add(light);
            foreach (GameObject flame in row.flames ?? new GameObject[0])
                before.Add(flame, true);
        }
        before.Add(bars, false);
        before.Add(bentFrame, false);
        foreach (Light light in flares)
            Add(light);
        foreach (GameObject[] some in new[] { wall.Parts, belowOnly, outsideOnly, fromNowOn })
            foreach (GameObject thing in some)
                before.Add(thing, true);
        UnityEditor.EditorApplication.playModeStateChanged += OnPlayMode;
        UnityEditor.SceneManagement.EditorSceneManager.sceneSaving += OnSaving;
    }

    [ContextMenu("Put everything back")]
    void PutBack()
    {
        UnityEditor.EditorApplication.playModeStateChanged -= OnPlayMode;
        UnityEditor.SceneManagement.EditorSceneManager.sceneSaving -= OnSaving;
        learned = false;
        if (this == null || Application.isPlaying || before == null || before.IsEmpty)
            return;
        before.PutBack();
        interactor.GetComponent<Camera>().fieldOfView = normalView;
        screen.Black = 0f;
        screen.Bars = 0f;
        if (dazed != null)
            dazed.weight = 0f;
        wall.Pieces.Forget();
        barPieces.Forget();
    }

    void OnPlayMode(UnityEditor.PlayModeStateChange change)
    {
        if (change == UnityEditor.PlayModeStateChange.ExitingEditMode)
            PutBack();
    }

    void OnSaving(UnityEngine.SceneManagement.Scene scene, string path) => PutBack();

    // After a change to the settings, or to a script. Not at once: Unity doesn't allow objects to be switched on or off in here.
    void OnValidate()
    {
        if (!Application.isPlaying && before != null && !before.IsEmpty)
            UnityEditor.EditorApplication.delayCall += PutBack;
    }
#endif
}
