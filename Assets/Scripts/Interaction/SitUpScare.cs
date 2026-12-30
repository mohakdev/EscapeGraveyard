using System.Collections;
using UnityEngine;

/// <summary>The player lifts the broken mirror and looks into it. It mists over: somebody is breathing on it. The light goes out, and when
/// it comes back the dead man in the chest is sitting up under his sheet, an arm's length away. Then he breathes in. After that he
/// lies there as before, but his mouth is open. Happens once. Goes on an object with the tomb's own axes: z points out of its door.</summary>
public class SitUpScare : MonoBehaviour
{
    [Tooltip("Taking this sets it off.")]
    [SerializeField] PickUp mirror;

    [Header("Timing, in seconds. The same as in the sound")]
    [Tooltip("When the glass begins to mist over, and when it is white.")]
    [SerializeField] Vector2 mists = new Vector2(1.25f, 2.6f);
    [Tooltip("When the light goes out.")]
    [SerializeField] float darkAt = 2.75f;
    [Tooltip("When it comes back, and he is sitting there. He doesn't move.")]
    [SerializeField] float lightAt = 3.6f;
    [Tooltip("When he breathes in and comes over the lid at them.")]
    [SerializeField] float screamAt = 4.15f;
    [Tooltip("When it is dark again, and silent.")]
    [SerializeField] float goneAt = 4.95f;
    [Tooltip("When the light comes back for good, and he lies there.")]
    [SerializeField] float opensAt = 6.2f;
    [Tooltip("When they can move again.")]
    [SerializeField] float endAt = 6.9f;

    [Header("The mirror in their hand")]
    [Tooltip("Pivot at the top of the frame, the glass faces along z. Off in the scene.")]
    [SerializeField] Transform held;
    [SerializeField] Renderer mist;
    [Tooltip("From their eyes to the hand that holds it, in metres.")]
    [SerializeField] Vector3 holdAt = new Vector3(-0.02f, -0.27f, 0.42f);
    [Tooltip("From the top of the frame down to where the hand holds it, in metres.")]
    [SerializeField] float handleDown = 0.245f;

    [Header("The dead man")]
    [Tooltip("Pivot at his hips. Upright he looks along z.")]
    [SerializeField] Transform sleeper;
    [SerializeField] SkinnedMeshRenderer sheet;
    [Tooltip("How far forward he leans, how high he has risen and how far he has come, sitting there: degrees, metres, metres.")]
    [SerializeField] Vector3 sitting = new Vector3(6f, 0.28f, 0.22f);
    [Tooltip("The same once he has come at them.")]
    [SerializeField] Vector3 lunging = new Vector3(13f, 0.38f, 0.98f);
    [Tooltip("How far his mouth stays open afterwards.")]
    [SerializeField, Range(0f, 1f)] float mouthAfter = 0.8f;
    [Tooltip("Small cold light: on the mirror as it mists over, and on him from below while he sits.")]
    [SerializeField] Light glow;
    [Tooltip("How bright it is on the mirror, on him sitting there, and on him close by.")]
    [SerializeField] Vector3 glowing = new Vector3(0.045f, 0.30f, 0.14f);

    [Header("The player")]
    [SerializeField] FirstPersonController player;
    [SerializeField] PlayerInteractor interactor;
    [SerializeField] PlayerHands hands;
    [SerializeField] PlayerFear fear;
    [SerializeField, Range(0f, 1f)] float fright = 1f;
    [Tooltip("Where they stand meanwhile, at the foot of the chest.")]
    [SerializeField] Vector3 standAt = new Vector3(0f, 0.23f, 0.42f);
    [Tooltip("Where they look: into the glass with him behind it, and at him.")]
    [SerializeField] Vector3 lookAt = new Vector3(0f, 1.5f, -0.9f);

    [Header("Light and sound")]
    [SerializeField] Flashlight torch;
    [Tooltip("How much of the torch is kept off what is so close: the mirror, and him.")]
    [SerializeField] Vector2 shaded = new Vector2(0.85f, 0.94f);
    [SerializeField] AudioClip sound;
    [SerializeField, Range(0f, 1f)] float volume = 1f;

    static readonly int ColourId = Shader.PropertyToID("_BaseColor");
    const float Lying = -90f;

    // The middle of his face, from his hips.
    static readonly Vector3 Face = new Vector3(0f, 0.79f, 0.12f);

    CharacterController body;
    Transform eyes;
    Light beam;
    MaterialPropertyBlock block;
    Color mistColour;
    Vector3 hips;
    float hush;
    bool started, holding, hushing, torchWasOn;

    string DoneId => "Scared: " + name;

    void Awake()
    {
        body = player.GetComponent<CharacterController>();
        eyes = interactor.transform;
        beam = torch.GetComponent<Light>();
        hips = sleeper.localPosition;
        block = new MaterialPropertyBlock();
        mistColour = mist.sharedMaterial.GetColor(ColourId);
        held.gameObject.SetActive(false);
        glow.enabled = false;
        Lie(0f);
    }

    void Start()
    {
        if (Story.Has(DoneId))
            Lie(mouthAfter);
    }

    void OnEnable() => mirror.OnInteract.AddListener(Scare);

    /// <summary>Sets it off, wherever the player stands. Only works once.</summary>
    public void Scare()
    {
        if (started || Story.Has(DoneId))
            return;
        started = true;
        Story.Set(DoneId);
        StartCoroutine(Run());
    }

    IEnumerator Run()
    {
        holding = hushing = true;
        player.InputBlocked = true;
        interactor.Allowed = false;
        torchWasOn = beam.enabled;
        if (sound != null)
            AudioSource.PlayClipAtPoint(sound, eyes.position, volume);

        ReachingHand hand = ReachingHand.Current;
        Transform holder = hand == null ? null : hand.Take(ReachingHand.Shape.Grip, () => new Pose(eyes.TransformPoint(holdAt), eyes.rotation), 0.8f);
        SetMist(0f);
        held.gameObject.SetActive(true);

        Vector3 stand = transform.TransformPoint(standAt), look = transform.TransformPoint(lookAt);
        bool screamed = false;
        float low = hands.Lowered;
        for (float t = 0f; t < endAt; t += Time.deltaTime)
        {
            WindController.Hush = hush = Mathf.Clamp01(t / mists.x);
            Vector3 gap = Vector3.ProjectOnPlane(stand - player.transform.position, Vector3.up);
            body.Move(Vector3.ClampMagnitude(gap, 0.9f * Time.deltaTime) + Vector3.down * 0.005f);
            // Once he sits there they can't look anywhere else.
            bool him = t >= lightAt && t < goneAt;
            player.TurnTowards(him ? sleeper.TransformPoint(Face) : look, (him ? 200f : 75f) * Time.deltaTime);

            bool withMirror = t < darkAt;
            if (!withMirror && held.gameObject.activeSelf)
            {
                held.gameObject.SetActive(false);
                if (hand != null)
                    hand.Release();
            }
            hands.Lowered = low = Mathf.MoveTowards(low, t < goneAt ? 1f : 0f, Time.deltaTime * 2f);
            if (!screamed && t >= screamAt)
            {
                screamed = true;
                fear.Scare(fright);
            }

            // The torch dies, comes back on him, dies again as his breath stops, and stutters before it stays on.
            bool stutter = t > opensAt - 0.5f && Mathf.PerlinNoise(t * 19f, 3f) > 0.6f;
            bool dying = t > darkAt - 0.35f && t < darkAt && Mathf.PerlinNoise(t * 23f, 7f) > 0.5f;
            beam.enabled = torchWasOn && (t < darkAt && !dying || him || t > opensAt || stutter);
            Flashlight.Aside = Mathf.MoveTowards(Flashlight.Aside, withMirror ? shaded.x : t < goneAt ? shaded.y : 0f, Time.deltaTime * (withMirror ? 1.2f : 9f));
            Pose(t);
            glow.enabled = him || withMirror && t > 0.5f;
            if (withMirror)
            {
                glow.transform.position = eyes.TransformPoint(0.16f, 0.05f, 0.12f);
                glow.intensity = glowing.x * Mathf.InverseLerp(0.5f, mists.x, t);
            }
            yield return null;
            if (withMirror && t < darkAt)
                Hold(holder);
        }

        Release();
        // The wind dares to come back.
        for (float t = 0f; t < 6f && Mathf.Approximately(WindController.Hush, hush); t += Time.deltaTime)
        {
            WindController.Hush = hush = 1f - t / 6f;
            yield return null;
        }
        EndHush();
    }

    // The frame's top is above the hand, and the glass looks back at them, tipped a little.
    void Hold(Transform holder)
    {
        Quaternion facing = eyes.rotation * Quaternion.Euler(-6f, 180f, 0f);
        Vector3 at = holder != null ? holder.position : eyes.TransformPoint(holdAt);
        held.SetPositionAndRotation(at + facing * Vector3.up * handleDown, facing);
    }

    /// <summary>Where he is and what the mirror shows, so many seconds after it was taken. For trying it out in the editor too.</summary>
    public void Pose(float t)
    {
        SetMist(Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(mists.x, mists.y, t)));
        if (t < lightAt - 0.2f || t >= goneAt)
        {
            // The sheet over his mouth goes in and out with the mist.
            Lie(t >= goneAt ? mouthAfter : 0.22f * Mathf.Sin(Mathf.PI * Mathf.InverseLerp(mists.x - 0.6f, mists.y, t)));
            return;
        }
        float come = Mathf.Clamp01((t - screamAt) / 0.13f);
        come = 1f - (1f - come) * (1f - come);
        Vector3 pose = Vector3.Lerp(sitting, lunging, come);
        float rage = come * Mathf.Clamp01((goneAt - t) * 8f);
        // Quite still at first, with his head a little on one side. Then he shakes as he breathes in.
        var shake = Quaternion.Euler(Mathf.Sin(t * 79f) * 2.4f * rage, Mathf.Sin(t * 57f) * 3.5f * rage, Mathf.Lerp(6f, -5f, come) + Mathf.Sin(t * 43f) * 3f * rage);
        sleeper.localPosition = Hips + new Vector3(Mathf.Sin(t * 67f) * 0.006f * rage, pose.y, pose.z);
        sleeper.localRotation = Quaternion.Euler(pose.x, 0f, 0f) * shake;
        sheet.SetBlendShapeWeight(0, 100f * Mathf.Clamp01((t - screamAt) / 0.07f) * (1f + 0.10f * Mathf.Sin(t * 51f) * rage));
        // From below, like a torch under a chin.
        glow.transform.position = sleeper.TransformPoint(new Vector3(0.12f, 0.46f, 0.42f));
        glow.intensity = Mathf.Lerp(glowing.y, glowing.z, come);
    }

    Vector3 Hips => hips == Vector3.zero ? hips = sleeper.localPosition : hips; // tried out in the editor

    void Lie(float mouth)
    {
        sleeper.localPosition = Hips;
        sleeper.localRotation = Quaternion.Euler(Lying, 0f, 0f);
        sheet.SetBlendShapeWeight(0, 100f * mouth);
    }

    void SetMist(float amount)
    {
        if (block == null)
            return;
        mist.enabled = amount > 0f;
        block.SetColor(ColourId, new Color(mistColour.r, mistColour.g, mistColour.b, mistColour.a * amount));
        mist.SetPropertyBlock(block);
    }

    // Puts everything back, also if the scene stops halfway.
    void OnDisable()
    {
        if (mirror != null)
            mirror.OnInteract.RemoveListener(Scare);
        Release();
        EndHush();
    }

    void EndHush()
    {
        if (hushing && Mathf.Approximately(WindController.Hush, hush))
            WindController.Hush = 0f;
        hushing = false;
    }

    void Release()
    {
        if (!holding)
            return;
        holding = false;
        Flashlight.Aside = 0f;
        if (held != null)
            held.gameObject.SetActive(false);
        if (ReachingHand.Current != null)
            ReachingHand.Current.Release();
        if (glow != null)
            glow.enabled = false;
        if (sleeper != null && sheet != null)
            Lie(mouthAfter);
        if (beam != null)
            beam.enabled = torchWasOn;
        if (hands != null)
            hands.Lowered = 0f;
        if (interactor != null)
            interactor.Allowed = true;
        if (player != null)
            player.InputBlocked = false;
    }
}
