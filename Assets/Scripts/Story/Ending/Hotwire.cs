using System;
using System.Collections;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.UI;

/// <summary>The hotwiring: two hands tear the cover from under the steering wheel, pull out two wires, and touch them together each time
/// the player presses E. The last try starts the engine. It waits for every press, however long that takes, and nothing can go wrong.</summary>
public class Hotwire : MonoBehaviour
{
    [Serializable]
    struct Try
    {
        [Tooltip("What the player is told before it.")]
        public string prompt;
        public AudioClip starter;
        [Tooltip("Seconds from the starter's first groan until it gives up and the lamps die. On the last try: until the engine catches.")]
        public float turning;
        [Tooltip("How often the starter turns over in that time. The lamps dip each time.")]
        public float turns;
        [Tooltip("Seconds the lamps stay out. The last try has none.")]
        public float dark;
        [Tooltip("Seconds into the dark at which something heavy gets in behind them. 0: nothing does.")]
        public float getsIn;
    }

    [Header("The car")]
    [SerializeField] GetawayCar car;
    [SerializeField] DriverHands hands;
    [SerializeField] Transform cover;
    [Tooltip("Left, then right. They turn about their bare ends.")]
    [SerializeField] Transform[] wires = new Transform[2];

    [Header("Where they look, as children of the car's Eye")]
    [SerializeField] Transform atGate;
    [SerializeField] Transform atWires;
    [Tooltip("Field of view at the gate, and at the wires.")]
    [SerializeField] Vector2 fieldOfView = new Vector2(62f, 42f);

    [Header("Where the hands go, left and then right")]
    [Tooltip("Out of sight, below the view.")]
    [SerializeField] Transform[] below = new Transform[2];
    [Tooltip("On the cover, and children of it.")]
    [SerializeField] Transform[] onCover = new Transform[2];
    [Tooltip("On the wires, and children of them.")]
    [SerializeField] Transform[] onWires = new Transform[2];

    [Header("The wires, in metres from where they hang in the model")]
    [Tooltip("Still up inside the column.")]
    [SerializeField] Vector3 tucked = new Vector3(0f, 0.02f, 0.06f);
    [Tooltip("Held apart, waiting for E. For the left one; the right one is the mirror image.")]
    [SerializeField] Vector3 apart = new Vector3(-0.015f, -0.005f, -0.058f);
    [Tooltip("How far apart the hands' wires still hang when the bare ends touch.")]
    [SerializeField] float touching = 0.02f;

    [Header("The tries")]
    [SerializeField] Try[] tries = new Try[3];
    [SerializeField] Text prompt;
    [Tooltip("Seconds from the press until the wires touch.")]
    [SerializeField] float toTouch = 0.32f;
    [SerializeField] Light spark;
    [SerializeField] float sparkStrength = 0.035f;
    [SerializeField] ParticleSystem sparks;

    [Header("Sounds")]
    [SerializeField] AudioSource sounds;
    [Tooltip("The starter, and the engine once it catches.")]
    [SerializeField] AudioSource engine;
    [Tooltip("On the back seat.")]
    [SerializeField] AudioSource behind;
    [SerializeField] AudioClip tear;
    [SerializeField] AudioClip touch;
    [SerializeField] AudioClip seatCreak;

    readonly Vector3[] hanging = new Vector3[2];
    Vector3 coverRest;
    Quaternion coverTurn;
    InputAction interact;
    float sinceSpark = 1f, sunk;

    /// <summary>Where the driver is looking: 0 at the gate, 1 at the wires.</summary>
    public float Down { get; private set; }

    /// <summary>What the battery gives the lamps, 0 to 1. The last try ends at 1.</summary>
    public float Power { get; private set; }

    /// <summary>True from the moment the engine catches.</summary>
    public bool Running { get; private set; }

    /// <summary>How far the car has sunk since somebody got in, in metres.</summary>
    public float Sunk => sunk;

    /// <summary>The shaking of the starter, -1 to 1.</summary>
    public float Shudder { get; private set; }

    /// <summary>The driver's view at this moment.</summary>
    public Pose View
    {
        get
        {
            float k = Mathf.SmoothStep(0f, 1f, Down);
            return new Pose(Vector3.Lerp(atGate.position, atWires.position, k), Quaternion.Slerp(atGate.rotation, atWires.rotation, k));
        }
    }

    public float FieldOfView => Mathf.Lerp(fieldOfView.x, fieldOfView.y, Mathf.SmoothStep(0f, 1f, Down));

    void Awake()
    {
        interact = InputSystem.actions.FindAction("Player/Interact", throwIfNotFound: true);
        for (int i = 0; i < 2; i++)
            hanging[i] = wires[i].localPosition;
        coverRest = cover.localPosition;
        coverTurn = cover.localRotation;
        spark.enabled = false;
        ShowWires(false);
        Power = Dying();
    }

    void Update()
    {
        // A hard flash of two or three frames, and a weaker one after it.
        sinceSpark += Time.deltaTime;
        float power = sinceSpark < 0.05f ? 1f : sinceSpark > 0.09f && sinceSpark < 0.125f ? 0.4f : 0f;
        spark.intensity = sparkStrength * power;
        spark.enabled = power > 0f;
    }

    /// <summary>The lamps of a car whose battery is nearly flat.</summary>
    public static float Dying()
    {
        float level = Mathf.Lerp(0.34f, 0.78f, Mathf.PerlinNoise(Time.time * 5.5f, 2.3f));
        return Mathf.PerlinNoise(Time.time * 1.7f, 8.1f) > 0.68f ? level * 0.25f : level;
    }

    /// <summary>From sitting down until the engine runs.</summary>
    public IEnumerator Run()
    {
        yield return PullOut();
        for (int i = 0; i < tries.Length; i++)
        {
            prompt.text = tries[i].prompt;
            while (PauseMenu.IsPaused || !interact.WasPressedThisFrame())
            {
                Power = Dying();
                Hold(0f);
                yield return null;
            }
            prompt.text = "";
            yield return Attempt(tries[i], i == tries.Length - 1);
        }
    }

    // The cover comes off, and two wires come out.
    IEnumerator PullOut()
    {
        const float grab = 0.75f, off = 1.2f, reach = 1.75f, pinched = 2.2f, drawn = 2.7f, end = 3.35f;
        bool torn = false;
        for (float t = 0f; t < end; t += Time.deltaTime)
        {
            Power = Dying();
            Down = t < 2.8f ? Part(0f, 0.6f, t) : 1f - Part(2.8f, end, t);
            if (!torn && t >= grab - 0.05f)
            {
                torn = true;
                Play(sounds, tear);
            }
            // It gives in jerks, comes away in their hands and drops to the floor.
            float pull = Part(grab, off, t);
            pull = Mathf.Clamp01(pull + 0.10f * Mathf.Sin(pull * Mathf.PI * 3f) * (1f - pull));
            float fall = Mathf.Max(0f, t - off);
            cover.localPosition = coverRest + new Vector3(0.01f * pull, -0.085f * pull - Mathf.Min(4.9f * fall * fall, 0.29f), -0.05f * pull);
            cover.localRotation = coverTurn * Quaternion.Euler(-26f * pull - Mathf.Min(fall * 200f, 60f), 0f, 12f * pull + Mathf.Min(fall * 120f, 24f));
            // They were behind the cover.
            if (t >= off)
                ShowWires(true);
            Tuck(1f - Part(pinched, drawn, t));
            for (int i = 0; i < 2; i++)
            {
                var side = (DriverHands.Side)i;
                if (t < off + 0.05f)
                    hands.Put(side, ReachingHand.Shape.Grip, below[i], onCover[i], Part(0.1f + 0.08f * i, grab, t));
                else
                    hands.Put(side, ReachingHand.Shape.Key, below[i], onWires[i], Part(off + 0.12f + 0.1f * i, reach + 0.2f * i, t));
            }
            yield return null;
        }
        Down = 0f;
    }

    IEnumerator Attempt(Try now, bool last)
    {
        // Down to the wires, and they touch.
        for (float t = 0f; t < toTouch; t += Time.deltaTime)
        {
            Down = Mathf.Clamp01(t / toTouch) * 0.92f;
            Power = Dying();
            Hold(Mathf.Pow(t / toTouch, 2f));
            yield return null;
        }
        Hold(1f);
        sinceSpark = 0f;
        sparks.Play();
        Play(sounds, touch);
        car.Warnings = 1f;
        for (float t = 0f; t < 0.14f; t += Time.deltaTime)
            yield return null;

        // The starter turns, slower and slower, and the lamps sink with it. They look up before it is over.
        engine.clip = now.starter;
        engine.Play();
        float up = Mathf.Max(now.turning - 0.95f, 0.25f);
        for (float t = 0f; t < now.turning; t += Time.deltaTime)
        {
            float part = t / now.turning;
            float turn = Mathf.Sin(Mathf.PI * now.turns * part);
            Shudder = turn * turn * (1f - 0.5f * part);
            Power = Mathf.Lerp(0.62f, 0.22f, turn * turn) * (1f - 0.55f * part);
            Down = 0.92f * (1f - Part(up, now.turning, t));
            Hold(1f - Part(0.25f, 0.7f, t));
            yield return null;
        }
        if (last)
        {
            Running = true;
            Power = 1f;
            car.Warnings = 0f;
            Down = 0f;
            yield break;
        }

        // Dark. On the second try the car settles under a weight that wasn't there.
        bool creaked = false;
        for (float t = 0f; t < now.dark; t += Time.deltaTime)
        {
            Shudder = 0f;
            Down = 0f;
            Power = Mathf.Max(0f, 0.10f * (1f - t / 0.35f));
            car.Warnings = Mathf.Max(0f, 1f - t / 0.5f);
            Hold(0f);
            if (now.getsIn > 0f && t >= now.getsIn)
            {
                if (!creaked)
                    Play(behind, seatCreak);
                creaked = true;
                float since = t - now.getsIn;
                sunk = 0.034f * (1f - Mathf.Exp(-3.2f * since) * Mathf.Cos(7f * since));
            }
            yield return null;
        }

        // They stutter back. Nobody is there.
        for (float t = 0f; t < 1.1f; t += Time.deltaTime)
        {
            bool on = t > 0.42f || (t > 0.06f && t < 0.11f) || (t > 0.20f && t < 0.29f);
            Power = on ? Dying() : 0.03f;
            car.Warnings = on ? 0.5f : 0f;
            Hold(0f);
            yield return null;
        }
    }

    // Both hands on their wires: 0 apart, 1 with the bare ends together.
    void Hold(float together)
    {
        Vector3 middle = (hanging[0] + hanging[1]) * 0.5f;
        for (int i = 0; i < 2; i++)
        {
            float side = i == 0 ? 1f : -1f;
            Vector3 wait = hanging[i] + new Vector3(apart.x * side, apart.y, apart.z);
            Vector3 meet = middle + new Vector3((hanging[i].x < middle.x ? -0.5f : 0.5f) * touching, apart.y, apart.z);
            // The hands aren't steady.
            Vector3 tremble = new Vector3(Mathf.PerlinNoise(Time.time * 9f, i) - 0.5f, Mathf.PerlinNoise(Time.time * 8f, i + 5f) - 0.5f, 0f) * 0.004f;
            wires[i].localPosition = Vector3.Lerp(wait + tremble, meet, together);
            hands.Put((DriverHands.Side)i, ReachingHand.Shape.Key, onWires[i]);
        }
    }

    void ShowWires(bool visible)
    {
        foreach (Transform wire in wires)
            foreach (Renderer strand in wire.GetComponentsInChildren<Renderer>(true))
                strand.enabled = visible;
    }

    void Tuck(float part)
    {
        for (int i = 0; i < 2; i++)
            wires[i].localPosition = Vector3.Lerp(hanging[i] + new Vector3(apart.x * (i == 0 ? 1f : -1f), apart.y, apart.z), hanging[i] + tucked, part);
    }

    static void Play(AudioSource from, AudioClip clip)
    {
        if (clip != null)
            from.PlayOneShot(clip);
    }

    static float Part(float from, float to, float time) => Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(from, to, time));
}
