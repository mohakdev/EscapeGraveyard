using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

/// <summary>How frightened and out of breath the player is. Plays breathing, panting and heartbeat to match, and gives jumpscares
/// their jolt: call Scare(). Goes on the player camera.</summary>
[DefaultExecutionOrder(-50)] // Update takes last frame's shake off before anything reads the view
public class PlayerFear : MonoBehaviour
{
    [SerializeField] CharacterController controller;

    [Header("Breath")]
    [Tooltip("Faster than this counts as running, in metres per second.")]
    [SerializeField] float runningSpeed = 5f;
    [Tooltip("Seconds of running until the player is panting.")]
    [SerializeField] float tireTime = 6f;
    [Tooltip("Seconds to get the breath back.")]
    [SerializeField] float recoverTime = 9f;
    [Tooltip("Seconds until a full scare has worn off.")]
    [SerializeField] float calmTime = 16f;

    [Header("Sound")]
    [Tooltip("Slow, heavy breathing. Loops.")]
    [SerializeField] AudioClip heavyBreath;
    [Tooltip("Quick panting. Loops.")]
    [SerializeField] AudioClip panting;
    [SerializeField] AudioClip heartbeat;
    [Tooltip("Sharp breath in, just after a scare.")]
    [SerializeField] AudioClip gasp;
    [Tooltip("Breathing volume while calm and standing still.")]
    [SerializeField, Range(0f, 1f)] float calmVolume = 0.1f;
    [Tooltip("Seconds after a scare lands until the gasp. The scare's own sound covers anything sooner.")]
    [SerializeField] float gaspDelay = 1.9f;
    [SerializeField, Range(0f, 1f)] float breathVolume = 0.5f;
    [SerializeField, Range(0f, 1f)] float heartVolume = 0.6f;
    [Tooltip("How much of the breathing is left while the player speaks.")]
    [SerializeField, Range(0f, 1f)] float speakingBreath = 0.25f;

    [Header("Jolt")]
    [Tooltip("How far the view is thrown, in degrees.")]
    [SerializeField] float shakeAngle = 9f;
    [Tooltip("How far the head is knocked back, in degrees.")]
    [SerializeField] float knockAngle = 13f;
    [Tooltip("How far the view is thrown, in metres.")]
    [SerializeField] float shakeDistance = 0.035f;
    [SerializeField] float shakeTime = 1.1f;
    [Tooltip("The most the ground shakes the view, in degrees and in metres. See Tremor.")]
    [SerializeField] float tremorAngle = 1.6f, tremorDistance = 0.02f;
    [Tooltip("Degrees the field of view snaps inwards.")]
    [SerializeField] float zoomKick = 14f;
    [Tooltip("Seconds the red, warped edges take to clear.")]
    [SerializeField] float visionTime = 3f;

    Camera view;
    AudioSource heavySource, pantSource, heartSource, oneShots;
    Volume vision;
    VolumeProfile profile;
    float fear, tired, tremor, shake, blur, knock, shakeStrength, gaspAt = -1f;
    float zoom;
    Vector3 addedPosition;
    Quaternion shakenRotation, cleanRotation;
    bool shaken;

    /// <summary>0 calm, 1 terrified. Story scripts can raise it to make the player uneasy without a jumpscare.</summary>
    public float Fear
    {
        get => fear;
        set => fear = Mathf.Clamp01(value);
    }

    /// <summary>The ground shaking, 0 to 1, for as long as something sets it every frame. It dies down in half a second by itself.</summary>
    public float Tremor
    {
        get => tremor;
        set => tremor = Mathf.Clamp01(value);
    }

    /// <summary>How hard the player is breathing, 0 to 1, from fear or from running.</summary>
    public float Breathlessness => Mathf.Max(fear, tired);

    void Awake()
    {
        view = GetComponent<Camera>();
        heavySource = Loop(heavyBreath);
        pantSource = Loop(panting);
        heartSource = Loop(heartbeat);
        oneShots = Loop(null);

        profile = ScriptableObject.CreateInstance<VolumeProfile>();
        var vignette = profile.Add<Vignette>();
        vignette.intensity.Override(0.55f);
        vignette.smoothness.Override(0.6f);
        vignette.color.Override(new Color(0.16f, 0f, 0f));
        profile.Add<ChromaticAberration>().intensity.Override(1f);
        profile.Add<LensDistortion>().intensity.Override(-0.35f);
        var edges = new GameObject("Fear Vision");
        edges.transform.SetParent(transform, false);
        vision = edges.AddComponent<Volume>();
        vision.isGlobal = true;
        vision.priority = 100f;
        vision.weight = 0f;
        vision.sharedProfile = profile;
    }

    AudioSource Loop(AudioClip clip)
    {
        var source = gameObject.AddComponent<AudioSource>();
        source.clip = clip;
        source.loop = true;
        source.playOnAwake = false;
        source.spatialBlend = 0f;
        source.volume = 0f;
        return source;
    }

    void OnDisable() => RemoveShake();

    void OnDestroy()
    {
        foreach (VolumeComponent part in profile.components)
            Destroy(part);
        Destroy(profile);
    }

    /// <summary>A jumpscare lands now: the view jolts, its edges go red and warped, and the player gasps and pants.</summary>
    /// <param name="strength">1 for a full scare, less for a fright.</param>
    public void Scare(float strength = 1f)
    {
        strength = Mathf.Clamp01(strength);
        fear = Mathf.Max(fear, strength);
        gaspAt = Time.time + gaspDelay;
        Jolt(strength);
    }

    /// <summary>A sharp breath in, now.</summary>
    public void Gasp() => gaspAt = Time.time;

    /// <summary>Only the blow to the view: shake, knock back, red edges. For each hit after the first.</summary>
    public void Jolt(float strength = 1f)
    {
        shakeStrength = Mathf.Clamp01(strength);
        shake = 1f;
        blur = 1f;
        knock = 1f;
    }

    void Update()
    {
        RemoveShake();
        Vector3 velocity = controller.velocity;
        bool running = new Vector2(velocity.x, velocity.z).magnitude > runningSpeed;
        tired = Mathf.MoveTowards(tired, running ? 1f : 0f, Time.deltaTime / Mathf.Max(running ? tireTime : recoverTime, 0.01f));
        fear = Mathf.MoveTowards(fear, 0f, Time.deltaTime / Mathf.Max(calmTime, 0.01f));
        shake = Mathf.MoveTowards(shake, 0f, Time.deltaTime / Mathf.Max(shakeTime, 0.01f));
        knock = Mathf.MoveTowards(knock, 0f, Time.deltaTime / 0.45f);
        blur = Mathf.MoveTowards(blur, 0f, Time.deltaTime / Mathf.Max(visionTime, 0.01f));

        float breath = Breathlessness;
        float pant = Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(0.4f, 0.75f, breath));
        // The gasp comes first, then the panting.
        float held = gaspAt >= 0f ? 0f : Dialogue.IsTalking ? speakingBreath : 1f;
        SetVolume(heavySource, Mathf.Lerp(calmVolume, breathVolume, breath / 0.4f) * (1f - pant) * held);
        SetVolume(pantSource, breathVolume * pant * held);
        SetVolume(heartSource, heartVolume * Mathf.InverseLerp(0.15f, 0.8f, fear));
        heartSource.pitch = Mathf.Lerp(0.95f, 1.7f, fear);

        if (gaspAt >= 0f && Time.time >= gaspAt)
        {
            gaspAt = -1f;
            oneShots.volume = 1f;
            if (gasp != null)
                oneShots.PlayOneShot(gasp, breathVolume);
        }
    }

    void LateUpdate()
    {
        // The edges of the view throb with the heart as they clear.
        float throb = 0.85f + 0.15f * Mathf.Sin(Time.time * 11f);
        vision.weight = blur * blur * shakeStrength * throb;
        if (shake <= 0f && tremor <= 0f)
            return;

        float amount = shake * shake * shakeStrength;
        float t = Time.time * 19f;
        var turn = new Vector3(Noise(t, 1f), Noise(t, 5f), Noise(t, 9f) * 1.4f) * (shakeAngle * amount + tremorAngle * tremor);
        turn.x -= knockAngle * knock * knock * shakeStrength;
        addedPosition = new Vector3(Noise(t, 13f), Noise(t, 17f), Noise(t, 21f)) * (shakeDistance * amount + tremorDistance * tremor);
        zoom = zoomKick * shakeStrength * shake * shake * shake;
        tremor = Mathf.MoveTowards(tremor, 0f, Time.deltaTime / 0.5f);
        cleanRotation = transform.localRotation;
        transform.localPosition += addedPosition;
        transform.localRotation = cleanRotation * Quaternion.Euler(turn);
        shakenRotation = transform.localRotation;
        view.fieldOfView -= zoom;
        shaken = true;
    }

    // The shake lasts only while the frame is drawn, so aiming and walking never feel it.
    void RemoveShake()
    {
        if (!shaken)
            return;
        shaken = false;
        transform.localPosition -= addedPosition;
        // If something has turned the view since, that is the new view: leave it.
        if (transform.localRotation == shakenRotation)
            transform.localRotation = cleanRotation;
        view.fieldOfView += zoom;
    }

    static float Noise(float t, float seed) => Mathf.PerlinNoise(t, seed + 0.5f) * 2f - 1f;

    static void SetVolume(AudioSource source, float target)
    {
        source.volume = Mathf.MoveTowards(source.volume, target, Time.deltaTime * 0.8f);
        if (source.volume > 0.001f && !source.isPlaying && source.clip != null)
            source.Play();
        else if (source.volume <= 0.001f && source.isPlaying)
            source.Stop();
    }
}
