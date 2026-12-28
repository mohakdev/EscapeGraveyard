using System.Collections;
using System.Collections.Generic;
using UnityEngine;

/// <summary>Jumpscare with no warning. The player opens something, and the moment it is out of the way a spider is on their face.
/// Goes on the spider, which sits unseen at its hiding place. Happens once.</summary>
public class SpiderScare : MonoBehaviour
{
    [Tooltip("Opening this sets it off.")]
    [SerializeField] Openable trigger;

    [Header("Timing, in seconds")]
    [Tooltip("From opening it until the leap. A morgue hatch has swung clear of the player's view after 0.5.")]
    [SerializeField] float delay = 0.5f;
    [SerializeField] float leapTime = 0.16f;
    [SerializeField] float clingTime = 1f;
    [Tooltip("When it bites, counted from landing. Spider_Scare has a bite at each.")]
    [SerializeField] float[] bites = { 0.34f, 0.69f };

    [Header("On the face")]
    [Tooltip("Where it holds on, in metres from the player's eyes.")]
    [SerializeField] Vector3 facePosition = new Vector3(0f, -0.07f, 0.27f);
    [Tooltip("How much closer it comes when it bites, in metres.")]
    [SerializeField] float lunge = 0.09f;
    [SerializeField, Range(0f, 1f)] float fright = 1f;

    [Header("Light and sound")]
    [SerializeField] Flashlight torch;
    [Tooltip("Room lamps that go out while it attacks.")]
    [SerializeField] FlickerLight[] lamps = {};
    [Tooltip("Small light on the spider, on only while it attacks.")]
    [SerializeField] Light glow;
    [SerializeField] AudioClip attackSound;
    [SerializeField, Range(0f, 1f)] float volume = 1f;

    readonly List<Transform> legs = new List<Transform>();
    readonly List<Transform> fangs = new List<Transform>();
    readonly List<Quaternion> legRest = new List<Quaternion>();
    Light beam;
    FirstPersonController player;
    PlayerFear fear;
    PlayerInteractor hands;
    bool done, torchWasOn, holding;

    string DoneId => "Scared: " + name;

    void Awake()
    {
        foreach (Transform part in GetComponentsInChildren<Transform>(true))
        {
            if (part.name.StartsWith("Spider_Leg"))
            {
                legs.Add(part);
                legRest.Add(part.localRotation);
            }
            else if (part.name.StartsWith("Spider_Fang"))
                fangs.Add(part);
        }
        beam = torch.GetComponent<Light>();
        glow.enabled = false;
        // Hidden until it is needed, so it never shows through a gap.
        Show(false);
    }

    void Start()
    {
        // It already happened in the saved game.
        if (Story.Has(DoneId))
            gameObject.SetActive(false);
    }

    void OnEnable() => trigger.OnInteract.AddListener(OnUsed);

    void OnDisable()
    {
        trigger.OnInteract.RemoveListener(OnUsed);
        Release();
    }

    void OnUsed()
    {
        // A locked one was used but stayed shut.
        if (trigger.IsOpen)
            Scare();
    }

    /// <summary>Sets it off. Story scripts can call this too. Only works once.</summary>
    public void Scare()
    {
        Camera view = Camera.main;
        if (done || view == null)
            return;
        done = true;
        Story.Set(DoneId);
        StartCoroutine(Run(view.transform));
    }

    IEnumerator Run(Transform eyes)
    {
        fear = eyes.GetComponent<PlayerFear>();
        player = eyes.GetComponentInParent<FirstPersonController>();
        hands = eyes.GetComponent<PlayerInteractor>();
        yield return new WaitForSeconds(delay);

        // Everything at once: sound, spider, no control.
        holding = true;
        torchWasOn = beam.enabled;
        if (hands != null)
            hands.Allowed = false;
        if (player != null)
            player.InputBlocked = true;
        if (attackSound != null)
            AudioSource.PlayClipAtPoint(attackSound, eyes.position, volume);
        Show(true);
        glow.enabled = true;
        SetFangs(1f);
        Vector3 from = transform.position;
        Quaternion fromRotation = Quaternion.LookRotation(eyes.position - from);
        Quaternion onFace = Quaternion.LookRotation(new Vector3(0f, 0.22f, -1f), Vector3.up);
        for (float t = 0f; t < leapTime; t += Time.deltaTime)
        {
            float k = t / leapTime;
            transform.SetPositionAndRotation(Vector3.Lerp(from, eyes.TransformPoint(facePosition), k), Quaternion.Slerp(fromRotation, eyes.rotation * onFace, k));
            MoveLegs(4f, 1f);
            yield return null;
        }

        transform.SetParent(eyes, true);
        SetLamps(false);
        if (fear != null)
            fear.Scare(fright);
        int bitten = 0;
        for (float t = 0f; t < clingTime; t += Time.deltaTime)
        {
            // Draws back before each bite, then snaps in.
            float next = bitten < bites.Length ? bites[bitten] : clingTime + 1f;
            float since = bitten > 0 ? t - bites[bitten - 1] : t;
            float draw = Mathf.Clamp01(1f - (next - t) / 0.16f) * 0.35f;
            float snap = Mathf.Exp(-since * 9f);
            if (t >= next)
            {
                bitten++;
                if (fear != null)
                    fear.Jolt(fright * 0.75f);
            }
            var thrash = new Vector3(Mathf.Sin(t * 27f) * 0.008f, Mathf.Sin(t * 21f) * 0.008f, lunge * (draw - snap));
            transform.localPosition = facePosition + thrash;
            transform.localRotation = Quaternion.Euler(Mathf.Sin(t * 19f) * 4f, Mathf.Sin(t * 15f) * 5f, Mathf.Sin(t * 11f) * 11f) * onFace;
            MoveLegs(15f, 0.8f);
            SetFangs(1f - snap);
            // The torch beam is knocked about.
            beam.enabled = Flashlight.IsHeld && Mathf.PerlinNoise(t * 17f, 3f) > 0.42f;
            glow.enabled = Mathf.PerlinNoise(t * 23f, 9f) > 0.3f;
            yield return null;
        }

        // Black, and it is gone.
        Show(false);
        glow.enabled = false;
        beam.enabled = false;
        if (player != null)
            player.InputBlocked = false;
        yield return new WaitForSeconds(0.45f);
        beam.enabled = torchWasOn;
        yield return new WaitForSeconds(1.4f);
        Release();
        gameObject.SetActive(false);
    }

    void SetLamps(bool on)
    {
        foreach (FlickerLight lamp in lamps)
            if (lamp != null)
                lamp.Out = !on;
    }

    // Puts everything back, also if the scene stops halfway.
    void Release()
    {
        if (!holding)
            return;
        holding = false;
        SetLamps(true);
        if (beam != null)
            beam.enabled = torchWasOn;
        if (hands != null)
            hands.Allowed = true;
        if (player != null)
            player.InputBlocked = false;
    }

    /// <param name="twitch">How far the legs wave, in degrees.</param>
    /// <param name="splay">0 standing, 1 thrown wide open.</param>
    void MoveLegs(float twitch, float splay)
    {
        for (int i = 0; i < legs.Count; i++)
        {
            float wave = Mathf.Sin(Time.time * 26f + i * 2.4f);
            float lift = Mathf.Cos(Time.time * 31f + i * 1.7f);
            // Each leg points along its own x, so z lifts it and y swings it forwards and back.
            legs[i].localRotation = legRest[i] * Quaternion.Euler(0f, wave * twitch, lift * twitch * 0.6f - splay * 22f);
        }
    }

    /// <param name="open">0 folded, 1 spread to bite.</param>
    void SetFangs(float open)
    {
        foreach (Transform fang in fangs)
            fang.localRotation = Quaternion.Euler(-38f * open, 0f, (fang.localPosition.x > 0f ? 1f : -1f) * 20f * open);
    }

    void Show(bool visible)
    {
        foreach (Renderer part in GetComponentsInChildren<Renderer>(true))
            part.enabled = visible;
    }
}
