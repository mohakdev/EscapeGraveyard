using System.Collections;
using UnityEngine;
using UnityEngine.Events;
using UnityEngine.InputSystem;

/// <summary>Cutscene: the five offerings are made, and the church answers. A second of silence, then the ground shakes, and the panel behind
/// the altar grinds down into the floor with lamplight behind it. Happens once. Goes on an empty object.</summary>
public class ChurchOpens : MonoBehaviour
{
    [Header("When")]
    [Tooltip("What has to have happened, in the words the story remembers it by.")]
    [SerializeField] string after = "Offered: All Five";
    [Tooltip("A box round the inside of the church, sized by its scale. It waits until the player is in there.")]
    [SerializeField] Transform area;

    [Header("The panel")]
    [SerializeField] SecretDoor door;
    [Tooltip("The lamps behind it. Off until the panel sinks, and they come up with it. They may have a Flicker Light.")]
    [SerializeField] Light[] glow = {};

    [Header("The quake")]
    [Tooltip("Dust from the roof. They start one after another, so put them in the order it should run through the church.")]
    [SerializeField] ParticleSystem[] dust = {};
    [Tooltip("Seconds from one to the next.")]
    [SerializeField] float dustGap = 0.18f;
    [Tooltip("Candles and lamps that gutter.")]
    [SerializeField] FlickerLight[] lamps = {};
    [Tooltip("How hard the ground shakes at its worst, 0 to 1.")]
    [SerializeField, Range(0f, 1f)] float strength = 0.8f;

    [Header("The player")]
    [SerializeField] FirstPersonController player;
    [SerializeField] PlayerInteractor interactor;
    [SerializeField] PlayerHands hands;
    [SerializeField] PlayerFear fear;
    [Tooltip("Where they look: the middle of the panel.")]
    [SerializeField] Transform lookAt;
    [Tooltip("How far their eyes go down with the panel, in metres.")]
    [SerializeField] float follow = 0.45f;
    [Tooltip("How fast they turn to it, in degrees per second.")]
    [SerializeField] float turnSpeed = 140f;
    [Tooltip("How far their view narrows on it, in degrees.")]
    [SerializeField] float strain = 9f;
    [Tooltip("How far their knees give as it starts, in metres.")]
    [SerializeField] float stagger = 0.07f;
    [SerializeField, Range(0f, 1f)] float fright = 0.45f;

    [Header("Sound")]
    [Tooltip("Loops while the ground shakes, and fades with it. Its volume here is its loudest.")]
    [SerializeField] AudioSource rumble;
    [Tooltip("Plays the sound below once, as the quake starts.")]
    [SerializeField] AudioSource sounds;
    [SerializeField] AudioClip opening;
    [SerializeField, Range(0f, 1f)] float volume = 1f;

    [Header("Timing, in seconds")]
    [Tooltip("Of nothing at all, before the ground moves.")]
    [SerializeField] float silence = 1f;
    [Tooltip("Into the quake until they turn. They feel it first.")]
    [SerializeField] float turnDelay = 0.35f;
    [Tooltip("Into the quake until the panel moves.")]
    [SerializeField] float opensAt = 1.6f;
    [Tooltip("They go on looking this long after the panel has landed.")]
    [SerializeField] float linger = 0.4f;
    [Tooltip("Of holding Interact that open it at once. 0 turns skipping off.")]
    [SerializeField] float holdToSkip = 1f;

    [Tooltip("Runs as the player has control again, for a spoken line. Not when a saved game is loaded.")]
    [SerializeField] UnityEvent onOpened = new UnityEvent();

    Transform eyes;
    Camera view;
    AudioSource grind;
    FlickerLight[] shimmer;
    float[] full;
    Vector3 standing;
    float normalView, loudest, shaking, lit;
    bool started, holding;

    void Awake()
    {
        eyes = interactor.transform;
        view = eyes.GetComponent<Camera>();
        normalView = view.fieldOfView;
        door.TryGetComponent(out grind);
        if (rumble != null)
            loudest = rumble.volume;
        full = System.Array.ConvertAll(glow, lamp => lamp.intensity);
        shimmer = System.Array.ConvertAll(glow, lamp => lamp.GetComponent<FlickerLight>());
    }

    void Start()
    {
        // In a saved game from here on, the way is open and the lamps are simply on.
        lit = Story.Chapter >= Chapter.Offering ? 1f : 0f;
        Shine();
    }

    void OnDisable()
    {
        StopAllCoroutines(); // switching off only the script wouldn't
        Release();
        if (started)
            WindController.Hush = 0f;
        Quieten(rumble, loudest);
        // Stopped before the panel moved: it can still happen.
        started = false;
    }

    void Update()
    {
        if (started || !IsReady())
            return;
        started = true;
        StartCoroutine(Run());
    }

    // The light comes up the stairs with the panel, even if the player has long turned away. After Update, in which a flicker light
    // sets its own brightness.
    void LateUpdate()
    {
        if (lit >= 1f)
            return;
        if (Story.Chapter >= Chapter.Offering)
            lit = Mathf.Max(lit, door.Sunk);
        Shine();
    }

    bool IsReady() => Story.Chapter == Chapter.FiveItems && Story.Has(after) && !player.InputBlocked && !BookReader.IsOpen && !Dialogue.IsTalking && IsInside();

    bool IsInside()
    {
        Vector3 spot = area.InverseTransformPoint(player.transform.position + Vector3.up);
        return Mathf.Abs(spot.x) < 0.5f && Mathf.Abs(spot.y) < 0.5f && Mathf.Abs(spot.z) < 0.5f;
    }

    IEnumerator Run()
    {
        holding = true;
        standing = eyes.localPosition;
        player.InputBlocked = true;
        interactor.Allowed = false;
        InputAction interact = InputSystem.actions.FindAction("Player/Interact", throwIfNotFound: true);
        for (float t = 0f; t < silence; t += Time.deltaTime)
        {
            WindController.Hush = Mathf.Clamp01(t / 0.3f);
            yield return null;
        }
        WindController.Hush = 1f;

        if (rumble != null)
        {
            rumble.volume = 0f;
            rumble.loop = true;
            rumble.Play();
        }
        if (sounds != null && opening != null)
            sounds.PlayOneShot(opening, volume);
        float lands = opensAt + door.Duration, end = lands + linger, held = 0f;
        int falling = 0;
        for (float t = 0f; t < end && (holdToSkip <= 0f || held < holdToSkip); t += Time.deltaTime)
        {
            for (; falling < dust.Length && t >= falling * dustGap; falling++)
                dust[falling].Play();
            if (!door.IsOpen && t >= opensAt)
                Begin();

            // It grows, breaks loose with the panel, grumbles on while that sinks, and ends as it lands.
            shaking = strength * (0.75f * Mathf.SmoothStep(0f, 1f, t / opensAt) + 0.25f * Bump(t - opensAt, 0.5f));
            if (t > opensAt)
                shaking *= Mathf.Lerp(1f, 0.55f, Mathf.SmoothStep(0f, 1f, (t - opensAt - 0.3f) / 1.2f)) * (0.8f + 0.4f * Mathf.PerlinNoise(t * 1.7f, 3f));
            shaking *= 1f - Mathf.SmoothStep(0f, 1f, (t - lands + 0.5f) / 0.5f);
            shaking = Mathf.Max(shaking, strength * 0.6f * Bump(t - lands, 0.35f));
            fear.Tremor = shaking;
            fear.Fear = Mathf.Max(fear.Fear, fright * Mathf.Clamp01(t / 2f));
            if (rumble != null)
                rumble.volume = loudest * Mathf.Clamp01(shaking / Mathf.Max(strength * 0.6f, 0.01f));
            for (int i = 0; i < lamps.Length; i++)
                lamps[i].Out = shaking > 0.12f && Mathf.PerlinNoise(t * 9f, i * 7.3f) < 0.18f + 0.38f * shaking;

            Look(t);
            held = interact.IsPressed() ? held + Time.deltaTime : 0f;
            yield return null;
        }

        bool cut = !door.IsOpen || door.Sunk < 1f;
        if (cut)
        {
            Begin();
            door.OpenAtOnce();
        }

        // Control comes back at once, and the rest eases off behind it.
        float low = hands.Lowered, narrow = normalView - view.fieldOfView;
        Release();
        onOpened.Invoke();
        float loudGrind = grind != null ? grind.volume : 0f, loudSounds = sounds != null ? sounds.volume : 0f, loudRumble = rumble != null ? rumble.volume : 0f;
        for (float t = 0f; t < 4f; t += Time.deltaTime)
        {
            hands.Lowered = low * Mathf.SmoothStep(1f, 0f, t / 0.6f);
            view.fieldOfView = normalView - narrow * Mathf.SmoothStep(1f, 0f, t / 0.8f);
            WindController.Hush = 1f - t / 4f;
            float fade = Mathf.Clamp01(1f - t / 0.3f);
            if (rumble != null)
                rumble.volume = loudRumble * fade;
            if (cut && grind != null)
                grind.volume = loudGrind * fade;
            if (cut && sounds != null)
                sounds.volume = loudSounds * fade;
            yield return null;
        }
        Quieten(rumble, loudest);
        if (cut)
        {
            Quieten(grind, loudGrind);
            Quieten(sounds, loudSounds);
        }
        hands.Lowered = 0f;
        view.fieldOfView = normalView;
        WindController.Hush = 0f;
    }

    void Begin()
    {
        door.Open();
        Story.StartChapter(Chapter.Offering);
    }

    // Their knees give, they steady themselves, and turn to the noise. The eyes go down with the panel, into the light.
    void Look(float t)
    {
        Vector3 there = lookAt.position + Vector3.down * (follow * door.Sunk);
        float turned = Mathf.SmoothStep(0f, 1f, (t - turnDelay) / 0.5f);
        // Slower as they get there, so the view doesn't stop dead.
        float left = Vector3.Angle(eyes.forward, there - eyes.position);
        player.TurnTowards(there, turnSpeed * turned * Mathf.Clamp01(left / 30f + 0.04f) * Time.deltaTime);
        float sway = shaking / Mathf.Max(strength, 0.01f);
        eyes.localRotation *= Quaternion.Euler(0f, 0f, 2.2f * sway * Mathf.Sin(t * 2.3f));
        eyes.localPosition = standing + new Vector3(0.03f * sway * Mathf.Sin(t * 1.9f), -stagger * (Bump(t - 0.25f, 0.9f) + 0.35f * sway), 0f);
        hands.Lowered = Mathf.MoveTowards(hands.Lowered, 1f, Time.deltaTime * 1.5f);
        view.fieldOfView = normalView - strain * Mathf.SmoothStep(0f, 1f, (t - turnDelay) / (opensAt + 1f));
    }

    // Up and down again, in this many seconds from 0.
    static float Bump(float t, float time) => t <= 0f || t >= time ? 0f : Mathf.Sin(Mathf.Sqrt(t / time) * Mathf.PI);

    void Shine()
    {
        float part = Mathf.SmoothStep(0f, 1f, lit);
        for (int i = 0; i < glow.Length; i++)
        {
            if (shimmer[i] != null)
            {
                shimmer[i].Out = part <= 0f;
                glow[i].intensity *= part;
                continue;
            }
            glow[i].enabled = part > 0f;
            glow[i].intensity = full[i] * part;
        }
    }

    static void Quieten(AudioSource source, float usual)
    {
        if (source == null)
            return;
        source.Stop();
        source.volume = usual;
    }

    // Puts everything back, also if the scene stops halfway.
    void Release()
    {
        if (!holding)
            return;
        holding = false;
        shaking = 0f;
        foreach (FlickerLight lamp in lamps)
            if (lamp != null)
                lamp.Out = false;
        if (eyes != null)
            eyes.localPosition = standing;
        if (hands != null)
            hands.Lowered = 0f;
        if (view != null)
            view.fieldOfView = normalView;
        if (interactor != null)
            interactor.Allowed = true;
        if (player != null)
            player.InputBlocked = false;
    }

    void OnDrawGizmosSelected()
    {
        Gizmos.color = new Color(1f, 0.5f, 0.2f);
        if (lookAt != null)
            Gizmos.DrawWireSphere(lookAt.position, 0.15f);
        if (area == null)
            return;
        Gizmos.matrix = area.localToWorldMatrix;
        Gizmos.DrawWireCube(Vector3.zero, Vector3.one);
    }
}
