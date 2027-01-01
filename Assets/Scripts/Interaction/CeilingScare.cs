using System.Collections;
using UnityEngine;
using UnityEngine.UI;

/// <summary>The player steps into the church, and the ghost drops out of the dark of the tower onto their face, screaming. It knocks them
/// down, comes closer twice, and is gone. Happens once. Goes on an empty object in the middle of the area that sets it off.</summary>
public class CeilingScare : MonoBehaviour
{
    [Header("When")]
    [Tooltip("Only during this chapter.")]
    [SerializeField] Chapter chapter = Chapter.FiveItems;
    [Tooltip("Also not before all of this has happened, in the words the story remembers it by, such as Taken: Broken Mirror.")]
    [SerializeField] string[] after = {};
    [Tooltip("The area that sets it off, in metres, with this object in the middle. It starts a step or two inside the door.")]
    [SerializeField] Vector3 area = new Vector3(3.5f, 3f, 6f);

    [Header("Timing, in seconds. The same as in the sound")]
    [Tooltip("From the first sound until it is on their face.")]
    [SerializeField] float landsAt = 0.22f;
    [Tooltip("When it comes closer.")]
    [SerializeField] float[] lunges = { 0.66f, 1.08f };
    [Tooltip("When it is gone, and the scream with it.")]
    [SerializeField] float goneAt = 1.42f;
    [Tooltip("When their eyes open again.")]
    [SerializeField] float opensAt = 2f;
    [Tooltip("When they are back on their feet and can move.")]
    [SerializeField] float endAt = 3.5f;

    [Header("The ghost")]
    [Tooltip("The whole Ghost model. Hidden until it is needed.")]
    [SerializeField] Transform ghost;
    [SerializeField] Transform head;
    [SerializeField] Transform hair;
    [SerializeField] Transform leftArm;
    [SerializeField] Transform rightArm;
    [Tooltip("The name of the head's shape that tears its mouth open.")]
    [SerializeField] string screamShape = "Scream";
    [Tooltip("How far above them it starts, in metres.")]
    [SerializeField] float height = 6.5f;
    [Tooltip("From their eyes to its face: as it lands, after each lunge, and at the very end, in metres.")]
    [SerializeField] float[] distances = { 0.36f, 0.29f, 0.21f, 0.09f };
    [Tooltip("Small cold light between them, on only while it is there.")]
    [SerializeField] Light glow;

    [Header("The player")]
    [SerializeField] FirstPersonController player;
    [SerializeField] PlayerInteractor interactor;
    [SerializeField] PlayerHands hands;
    [SerializeField] PlayerFear fear;
    [SerializeField, Range(0f, 1f)] float fright = 1f;
    [Tooltip("How far up they end up looking, in degrees.")]
    [SerializeField] float lookUp = 46f;
    [Tooltip("How far their eyes go down as it knocks them over, in metres.")]
    [SerializeField] float fall = 0.85f;
    [Tooltip("How far it drives them back, in metres.")]
    [SerializeField] float drivenBack = 0.5f;
    [Tooltip("Full-screen image with the Eyelids material.")]
    [SerializeField] Graphic eyelids;

    [Header("Light and sound")]
    [SerializeField] Flashlight torch;
    [Tooltip("The church's lamps. They are out while it lasts.")]
    [SerializeField] FlickerLight[] lamps = {};
    [SerializeField] AudioClip sound;
    [SerializeField, Range(0f, 1f)] float volume = 1f;

    static readonly int OpenId = Shader.PropertyToID("_Open");

    // The middle of its face, measured from the neck, and how far down its mouth is from there.
    static readonly Vector3 Face = new Vector3(0f, 0.124f, 0.13f);
    const float Mouth = 0.065f;

    CharacterController body;
    Transform eyes;
    Light beam;
    Material lidsBefore, lids;
    SkinnedMeshRenderer face;
    Vector3 standing, neck;
    float hush;
    bool started, holding, hushing, torchWasOn;

    string DoneId => "Scared: " + name;

    void Awake()
    {
        body = player.GetComponent<CharacterController>();
        eyes = interactor.transform;
        beam = torch.GetComponent<Light>();
        neck = head.localPosition;
        ghost.gameObject.SetActive(false);
        glow.enabled = false;
    }

    void Start()
    {
        // It already happened in the saved game.
        if (Story.Has(DoneId))
            enabled = false;
    }

    void Update()
    {
        if (!started && IsReady())
            Scare();
    }

    // Inside, free to move, and with their hand off the door: until then nothing has happened, and they have begun to believe it.
    bool IsReady() => Story.Chapter == chapter && Story.HasAll(after) && !player.InputBlocked && !BookReader.IsOpen && !Dialogue.IsTalking && body.isGrounded
        && (ReachingHand.Current == null || !ReachingHand.Current.IsBusy)
        && new Bounds(transform.position, area).Contains(player.transform.position);

    /// <summary>Sets it off, wherever the player stands. Story scripts can call this too. Only works once.</summary>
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
        standing = eyes.localPosition;
        torchWasOn = beam.enabled;
        WindController.Hush = hush = 1f;
        lidsBefore = eyelids.material;
        lids = new Material(lidsBefore);
        eyelids.material = lids;
        ghost.gameObject.SetActive(true);
        SetLamps(false);
        if (sound != null)
            AudioSource.PlayClipAtPoint(sound, eyes.position, volume);

        Vector3 ahead = Vector3.ProjectOnPlane(eyes.forward, Vector3.up).normalized;
        bool landed = false;
        int lunged = 0;
        float driven = 0f, low = hands.Lowered;
        for (float t = 0f; t < endAt; t += Time.deltaTime)
        {
            if (!landed && t >= landsAt)
            {
                landed = true;
                fear.Scare(fright);
            }
            if (lunged < lunges.Length && t >= lunges[lunged])
            {
                lunged++;
                fear.Jolt(fright * 0.8f);
            }

            // Down on their back in a third of a second, and up again once they have dared to open their eyes.
            float since = Mathf.Max(0f, t - landsAt);
            float down = 1f - Mathf.Exp(-since * 9f) * Mathf.Cos(since * 14f);
            down *= 1f - Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(opensAt + 0.35f, endAt, t));
            eyes.localPosition = standing + Vector3.down * (fall * down);
            float back = drivenBack * Mathf.SmoothStep(0f, 1f, since / 0.4f);
            body.Move(ahead * (driven - back));
            driven = back;

            // The view is thrown up to it. Afterwards they stare into the empty dark it came from, and only then look ahead again.
            float up = Mathf.Lerp(lookUp, 0f, Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(opensAt + 0.5f, endAt - 0.1f, t)));
            Vector3 way = Quaternion.AngleAxis(-up, Vector3.Cross(Vector3.up, ahead)) * ahead;
            player.TurnTowards(eyes.position + way * 5f, (t < goneAt ? 480f : 120f) * Time.deltaTime);
            eyes.localRotation *= Quaternion.Euler(0f, 0f, 13f * down * Mathf.Clamp01(1.4f - since * 0.35f));
            hands.Lowered = low = Mathf.MoveTowards(low, 1f, Time.deltaTime * 14f);

            bool there = t < goneAt;
            if (ghost.gameObject.activeSelf != there)
                ghost.gameObject.SetActive(there);
            if (there)
                Pose(t, eyes.position, eyes.rotation);
            glow.enabled = there && (t < landsAt || Mathf.PerlinNoise(t * 26f, 9f) > 0.27f);
            // So close, the torch would only make it a white blur. It is knocked about, and comes back by itself.
            beam.enabled = torchWasOn && t > opensAt + 0.25f && (t > opensAt + 0.8f || Mathf.PerlinNoise(t * 17f, 3f) > 0.5f);
            if (t > opensAt + 0.7f)
                SetLamps(true);

            // Its mouth closes over them, and it is black. Then they open their eyes, and nobody is there.
            bool shut = !there && t < opensAt + 0.5f;
            if (eyelids.gameObject.activeSelf != shut)
                eyelids.gameObject.SetActive(shut);
            lids.SetFloat(OpenId, Mathf.SmoothStep(0f, 1f, (t - opensAt) / 0.5f));
            yield return null;
        }

        Release();
        for (; low > 0f; low -= Time.deltaTime * 2f)
        {
            hands.Lowered = low;
            yield return null;
        }
        hands.Lowered = 0f;
        // The wind dares to come back.
        for (float t = 0f; t < 5f && Mathf.Approximately(WindController.Hush, hush); t += Time.deltaTime)
        {
            WindController.Hush = hush = 1f - t / 5f;
            yield return null;
        }
        EndHush();
        enabled = false;
    }

    /// <summary>Where the ghost is at one moment, for somebody with their eyes there, looking that way.</summary>
    /// <param name="t">Seconds since it let go of the ceiling.</param>
    public void Pose(float t, Vector3 eye, Quaternion view)
    {
        if (neck == Vector3.zero)
            neck = head.localPosition; // tried out in the editor
        if (face == null)
            face = head.GetComponent<SkinnedMeshRenderer>();
        float drop = Mathf.Clamp01(t / landsAt);
        bool falling = t < landsAt;

        // It falls along a line that swings into the middle of their view, faster and faster.
        Vector3 ahead = Vector3.ProjectOnPlane(view * Vector3.forward, Vector3.up).normalized;
        Quaternion above = Quaternion.LookRotation(Quaternion.AngleAxis(-74f, Vector3.Cross(Vector3.up, ahead)) * ahead);
        Quaternion line = Quaternion.Slerp(above, view, drop * drop);

        int step = 0;
        while (step < lunges.Length && t >= lunges[step])
            step++;
        float from = step == 0 ? landsAt : lunges[step - 1], next = step < lunges.Length ? lunges[step] : goneAt;
        float snap = Mathf.Exp(-(t - from) * 13f), draw = Mathf.Clamp01(1f - (next - t) / 0.14f);
        float distance = Mathf.Lerp(height, distances[0], drop * drop);
        float swallow = 0f;
        if (!falling)
        {
            // Snaps in too far, settles, and draws back just before it comes again. The last time it doesn't stop.
            distance = distances[step] - 0.07f * snap;
            if (step < lunges.Length)
                distance += 0.10f * draw;
            else
            {
                swallow = Mathf.Clamp01(1f - (goneAt - t) / 0.13f);
                swallow *= swallow;
                distance = Mathf.Lerp(distance, distances[distances.Length - 1], swallow);
            }
        }

        // Its head shakes far too fast for a head.
        float rage = falling ? 0.2f : 1f - swallow;
        var shake = Quaternion.Euler(Mathf.Sin(t * 83f) * 4.5f * rage, Mathf.Sin(t * 61f) * 7f * rage, Mathf.Sin(t * 47f) * 11f * rage + 8f * (step % 2 == 0 ? 1f : -1f));
        var aside = new Vector3(Mathf.Sin(t * 71f) * 0.010f, Mathf.Sin(t * 59f) * 0.012f, 0f) * rage;
        aside.y += Mathf.Lerp(0.015f, Mouth, swallow);
        // Shut while it is still up there. It tears open on the way down, and trembles with the scream.
        int shape = face != null ? face.sharedMesh.GetBlendShapeIndex(screamShape) : -1;
        if (shape >= 0)
            face.SetBlendShapeWeight(shape, 100f * (falling ? Mathf.SmoothStep(0f, 1f, drop * 1.4f - 0.4f) : Mathf.Lerp(0.90f + 0.10f * Mathf.Sin(t * 67f), 1f, Mathf.Max(snap, swallow))));
        float grown = falling ? 1f : 1.06f + 0.10f * snap;

        // Face to face with them, and the rest of it behind that, still up in the air.
        Quaternion facing = line * Quaternion.Euler(0f, 180f, 0f) * shake;
        Vector3 pivot = eye + line * (aside + Vector3.forward * distance) - facing * Vector3.Scale(Face, new Vector3(1f, grown, 1f));
        Quaternion trunk = line * Quaternion.LookRotation(new Vector3(0f, -1f, 0.45f), new Vector3(0f, -0.45f, -1f));
        ghost.SetPositionAndRotation(pivot - trunk * Vector3.Scale(neck, ghost.lossyScale), trunk);
        head.rotation = facing;
        head.localScale = new Vector3(1f, grown, 1f);
        hair.rotation = Quaternion.Slerp(trunk, facing, falling ? 0.55f : 0.86f) * Quaternion.Euler(Mathf.Sin(t * 23f) * 4f, 0f, Mathf.Sin(t * 19f) * 5f);

        // Both arms stretched out for them, and then round their head.
        float grip = falling ? 0f : 1f;
        for (int side = -1; side <= 1; side += 2)
        {
            Transform arm = side < 0 ? leftArm : rightArm;
            float claw = Mathf.Sin(t * 37f + side) * 3f;
            arm.localRotation = Quaternion.Euler(Mathf.Lerp(-150f, -172f, grip) + claw, 0f, Mathf.Sign(arm.localPosition.x) * Mathf.Lerp(13f, 5f, grip));
        }
        // From below, like a torch held under a chin.
        glow.transform.position = eye + line * new Vector3(0.05f, -0.17f, Mathf.Min(distance * 0.4f, 0.9f));
    }

    void SetLamps(bool on)
    {
        foreach (FlickerLight lamp in lamps)
            if (lamp != null)
                lamp.Out = !on;
    }

    // Puts everything back, also if the scene stops halfway.
    void OnDisable()
    {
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
        if (ghost != null)
            ghost.gameObject.SetActive(false);
        if (glow != null)
            glow.enabled = false;
        SetLamps(true);
        if (beam != null)
            beam.enabled = torchWasOn;
        if (eyelids != null)
        {
            eyelids.gameObject.SetActive(false);
            eyelids.material = lidsBefore;
        }
        Destroy(lids);
        if (eyes != null)
            eyes.localPosition = standing;
        if (hands != null)
            hands.Lowered = 0f;
        if (interactor != null)
            interactor.Allowed = true;
        if (player != null)
            player.InputBlocked = false;
    }

    void OnDrawGizmosSelected()
    {
        Gizmos.color = new Color(1f, 0.5f, 0.2f);
        Gizmos.DrawWireCube(transform.position, area);
    }
}
