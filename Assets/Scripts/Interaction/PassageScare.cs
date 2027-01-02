using System;
using System.Collections;
using UnityEngine;

/// <summary>Somebody stands at the far end of a passage, quite still. As soon as the player can see her, such as through the door they have just opened, she walks away into a side room, with her face turned to them.
/// Their torch goes out whenever it is on her. In the room she is gone as soon as she is out of their sight, and her footsteps with her: they can run after
/// her, but never see her disappear. Happens once. Goes on an empty object in the middle of the area that sets her off.</summary>
public class PassageScare : MonoBehaviour
{
    [Header("When")]
    [Tooltip("What must have happened, in the words the story remembers it by. From then on she stands there.")]
    [SerializeField] string[] after = { "Scared: Ghost From Above" };
    [Tooltip("From this chapter on she no longer does.")]
    [SerializeField] Chapter until = Chapter.Release;
    [Tooltip("Where the player can set her off from, in metres, with this object in the middle. Reaches out past the front door, so that opening it is enough.")]
    [SerializeField] Vector3 area = new Vector3(4.4f, 3f, 15f);
    [Tooltip("How near the middle of their view she has to be, in degrees to either side. Nearer to her than the distance, in metres, they needn't be looking.")]
    [SerializeField] float viewAngle = 36f, tooNear = 9f;

    [Header("Her way")]
    [Tooltip("She goes past all of these, in this order. The last has to be out of sight from outside the room.")]
    [SerializeField] Transform[] way = {};
    [Tooltip("The numbers of two of them, counted from 0: the one in the doorway, where she bows her head, and the first inside the room. She never disappears before that.")]
    [SerializeField] int doorway = 1, inside = 2;
    [Tooltip("How long she still stands there once they can see her, in seconds: just enough to notice her. Less if they come at her.")]
    [SerializeField] float waitTime = 0.7f;
    [Tooltip("Metres per second: her walk, and the fastest she gets away from them.")]
    [SerializeField] Vector2 speed = new Vector2(1.8f, 9.5f);
    [Tooltip("She goes just fast enough to be out of sight while they are still this far from the doorway, in metres.")]
    [SerializeField] float lead = 3f;
    [Tooltip("Metres from one footstep to the next.")]
    [SerializeField] float stride = 0.72f;
    [Tooltip("How far she leans forward at her fastest, and under the top of the doorway, in degrees. She is taller than it is.")]
    [SerializeField] float lean = 14f, bow = 17f;
    [Tooltip("How far she can turn her face to them, in degrees.")]
    [SerializeField] float neck = 82f;

    [Header("The ghost")]
    [Tooltip("The whole Ghost model. Where it stands and looks in the scene is where she stands.")]
    [SerializeField] Transform ghost;
    [SerializeField] Transform head, hair, leftArm, rightArm;
    [Tooltip("How her head hangs, in degrees.")]
    [SerializeField] Vector3 headTilt = new Vector3(6f, 0f, 14f);

    [Header("The player")]
    [SerializeField] FirstPersonController player;
    [SerializeField] PlayerInteractor interactor;
    [SerializeField] PlayerFear fear;
    [SerializeField, Range(0f, 1f)] float fright = 0.55f;
    [Tooltip("From the moment she is gone until they breathe in, in seconds.")]
    [SerializeField] float gaspAfter = 0.9f;

    [Header("The torch")]
    [Tooltip("How long it stutters before it is out, and as it comes back, in seconds.")]
    [SerializeField] float dyingTime = 0.45f;
    [Tooltip("How long it stays out after it was last on her, in seconds.")]
    [SerializeField] float deadTime = 1.1f;
    [SerializeField] AudioClip dies;
    [SerializeField, Range(0f, 1f)] float diesVolume = 0.5f;

    [Header("Lamps and steps")]
    [Tooltip("The lamps she is seen by. They don't fail while she is there. Only if they can still see her at the end of her way do these go out for a moment, and she disappears in the dark.")]
    [SerializeField] FlickerLight[] lamps = {};
    [Tooltip("Bare feet, one after the other, from where she is.")]
    [SerializeField] AudioClip[] footsteps = {};
    [SerializeField, Range(0f, 1f)] float footstepVolume = 0.8f;
    [Tooltip("Up to this far away they are at their loudest, in metres. They have to be heard from the front door.")]
    [SerializeField] float footstepReach = 6f;

    // Her outline, from the feet: half her width and depth with the arms and the robe, and her height, in metres.
    static readonly Vector3 Size = new Vector3(0.48f, 2.38f, 0.48f);
    const int Steps = 14;
    // She is put there while they are still this far away, outside.
    const float ComesAt = 26f;

    CharacterController body;
    Transform eyes;
    Camera view;
    Vector3[] path;
    float[] along;
    float insideAt, hush, turnedHead, dead, deadUntil;
    bool started, there, hushing, failing, lampsOut;

    string DoneId => "Scared: " + name;

    void Awake()
    {
        body = player.GetComponent<CharacterController>();
        eyes = interactor.transform;
        view = eyes.GetComponent<Camera>();
    }

    // Not in Awake: her neck and hair are made ready in theirs, and that would be a hitch as she comes.
    void Start()
    {
        ghost.gameObject.SetActive(false);
        if (Story.Has(DoneId))
            enabled = false;
    }

    void Update()
    {
        FailTorch();
        if (started)
            return;
        float away = Flat(ghost.position - eyes.position).magnitude;
        bool here = Story.Chapter < until && Story.HasAll(after) && (there || away < ComesAt);
        if (here != there)
        {
            SetThere(here);
        }
        if (!here)
            return;
        Pose(ghost.position, Quaternion.Euler(0f, ghost.eulerAngles.y, 0f), 0f, 0f, 0f);
        if (player.InputBlocked || !new Bounds(transform.position, area).Contains(player.transform.position)
            || (away > tooNear && (Vector3.Angle(Flat(eyes.forward), Flat(ghost.position - eyes.position)) > viewAngle || !IsInSight())))
            return;
        started = true;
        Story.Set(DoneId);
        StartCoroutine(Leave(away));
    }

    static Vector3 Flat(Vector3 v) => new Vector3(v.x, 0f, v.z);

    static bool IsClear(Vector3 from, Vector3 to) => !Physics.Linecast(from, to, ~0, QueryTriggerInteraction.Ignore);

    /// <summary>True if they can see more of her than a thin slice: there is a crack between the two leaves of the front door.</summary>
    bool IsInSight()
    {
        Vector3 side = Vector3.Cross(Vector3.up, Flat(head.position - eyes.position).normalized) * 0.3f;
        int clear = 0;
        for (int i = -1; i <= 1; i++)
            if (IsClear(eyes.position, head.position + side * i))
                clear++;
        return clear >= 2;
    }

    /// <summary>The torch won't show her: it stutters and goes out while it is on her, and comes back a moment after.</summary>
    void FailTorch()
    {
        if (there && IsInSight() && (Flashlight.IsLighting(head.position, ComesAt) || Flashlight.IsLighting(ghost.position + Vector3.up * 1.2f, ComesAt)
            || Flashlight.IsLighting(ghost.position + Vector3.up * 0.5f, ComesAt)))
            deadUntil = Time.time + deadTime;
        bool fails = Time.time < deadUntil;
        if (fails && !failing && dead <= 0f && dies != null)
            AudioSource.PlayClipAtPoint(dies, eyes.position, diesVolume);
        if (!fails && dead <= 0f && !failing)
            return;
        failing = fails;
        dead = Mathf.MoveTowards(dead, fails ? 1f : 0f, Time.deltaTime / dyingTime);
        Flashlight.Failure = dead >= 1f ? 1f : dead <= 0f ? 0f : Mathf.PerlinNoise(Time.time * 24f, 5f) < 0.25f + dead * 0.5f ? 0.97f : 0.35f * dead;
    }

    IEnumerator Leave(float distance)
    {
        FindPath();
        WindController.Hush = hush = 1f;
        hushing = true;
        fear.Fear = Mathf.Max(fear.Fear, fright);
        Quaternion facing = Quaternion.Euler(0f, ghost.eulerAngles.y, 0f);
        for (float t = 0f; t < waitTime && Flat(ghost.position - eyes.position).magnitude > distance - 2.5f; t += Time.deltaTime)
        {
            Pose(ghost.position, facing, 0f, 0f, 0f);
            yield return null;
        }

        float gone = 0f, end = along[along.Length - 1], pace = 0f;
        int trod = 0;
        while (true)
        {
            // How long they need at the speed they have now, and how far she still has to go.
            Vector3 toDoor = Flat(way[doorway].position - eyes.position);
            float coming = Mathf.Max(0f, Vector3.Dot(Flat(body.velocity), toDoor.normalized)), room = toDoor.magnitude - lead;
            float want = room <= 0f ? speed.y : Mathf.Clamp((insideAt + 0.8f - gone) * coming / room, speed.x, speed.y);
            pace = Mathf.MoveTowards(pace, want, 20f * Time.deltaTime);
            float phase = gone / stride;
            // Every step carries her forward and then nearly stops.
            gone = Mathf.Min(end, gone + pace * (1f + 0.4f * Mathf.Cos(phase * 2f * Mathf.PI)) * Time.deltaTime);
            Vector3 spot = At(gone), next = At(Mathf.Min(end, gone + 0.35f));
            if ((next - spot).sqrMagnitude > 0.0001f)
                facing = Quaternion.RotateTowards(facing, Quaternion.LookRotation(Flat(next - spot)), (140f + pace * 70f) * Time.deltaTime);
            Pose(spot, facing, phase, Mathf.Clamp01(pace / speed.x), Mathf.InverseLerp(speed.x, speed.y, pace));

            if (phase >= trod + 0.5f)
            {
                if (footsteps.Length > 0)
                    Tread(footsteps[trod % footsteps.Length], spot);
                trod++;
            }
            if (gone >= insideAt && IsHidden())
                break;
            if (gone >= end)
            {
                // They were faster than anybody should be, or they stood there already. Then it is dark for a moment.
                if (IsInView())
                {
                    SetLampsOut(true);
                    Flashlight.Failure = 1f;
                    deadUntil = Time.time + deadTime;
                    dead = 1f;
                    yield return new WaitForSeconds(0.1f);
                    ghost.gameObject.SetActive(false);
                    yield return new WaitForSeconds(0.25f);
                    SetLampsOut(false);
                }
                break;
            }
            yield return null;
        }
        // The last step is never finished.
        SetThere(false);

        yield return new WaitForSeconds(gaspAfter);
        fear.Gasp();
        yield return new WaitForSeconds(5f);
        for (float t = 0f; t < 6f && Mathf.Approximately(WindController.Hush, hush); t += Time.deltaTime)
        {
            WindController.Hush = hush = 1f - t / 6f;
            yield return null;
        }
        EndHush();
        enabled = false;
    }

    void Tread(AudioClip clip, Vector3 spot)
    {
        var source = new GameObject("Sound " + clip.name).AddComponent<AudioSource>();
        source.transform.position = spot + Vector3.up * 0.1f;
        source.clip = clip;
        source.volume = footstepVolume;
        source.spatialBlend = 1f;
        source.minDistance = footstepReach;
        source.Play();
        Destroy(source.gameObject, clip.length + 0.1f);
    }

    /// <summary>A smooth line from where she stands through all the points of her way, and how far along it each bit is.</summary>
    void FindPath()
    {
        var points = new Vector3[way.Length + 1];
        points[0] = ghost.position;
        for (int i = 0; i < way.Length; i++)
            points[i + 1] = way[i].position;
        path = new Vector3[way.Length * Steps + 1];
        along = new float[path.Length];
        for (int i = 0; i < path.Length; i++)
        {
            int k = Mathf.Min(i / Steps, way.Length - 1);
            float t = (i - k * Steps) / (float)Steps;
            Vector3 a = points[Mathf.Max(k - 1, 0)], b = points[k], c = points[k + 1], d = points[Mathf.Min(k + 2, way.Length)];
            path[i] = 0.5f * (2f * b + (c - a) * t + (2f * a - 5f * b + 4f * c - d) * (t * t) + (3f * b - a - 3f * c + d) * (t * t * t));
            along[i] = i == 0 ? 0f : along[i - 1] + Vector3.Distance(path[i - 1], path[i]);
        }
        insideAt = along[(inside + 1) * Steps];
    }

    Vector3 At(float distance)
    {
        int i = Array.BinarySearch(along, distance);
        if (i < 0)
            i = ~i;
        i = Mathf.Clamp(i, 1, path.Length - 1);
        return Vector3.Lerp(path[i - 1], path[i], Mathf.InverseLerp(along[i - 1], along[i], distance));
    }

    /// <summary>Puts her somewhere. Her face stays on the player as far as her neck goes.</summary>
    /// <param name="phase">How many steps she has taken.</param>
    /// <param name="going">0 standing, 1 walking.</param>
    /// <param name="fast">0 walking, 1 at her fastest.</param>
    void Pose(Vector3 spot, Quaternion facing, float phase, float going, float fast)
    {
        float step = phase * Mathf.PI, left = Mathf.Sin(step), down = Mathf.Abs(Mathf.Cos(step)), much = going * (0.5f + 0.5f * fast);
        float under = going * Mathf.SmoothStep(1f, 0f, Flat(spot - way[doorway].position).magnitude / 1.3f);
        float forward = Mathf.Max(Mathf.Lerp(3f, lean, fast) * going, bow * under);
        ghost.SetPositionAndRotation(spot + Vector3.down * (0.03f * down * going), facing * Quaternion.Euler(forward, left * 7f * much, left * 5f * much));

        Vector3 to = ghost.InverseTransformDirection(eyes.position - head.position);
        float turn = Mathf.Clamp(Mathf.Atan2(to.x, to.z) * Mathf.Rad2Deg, -neck, neck);
        // When they are straight behind her, she keeps looking over the same shoulder.
        if (Mathf.Abs(turn) >= neck && Mathf.Abs(turnedHead) > 30f)
            turn = Mathf.Abs(turn) * Mathf.Sign(turnedHead);
        turnedHead = Mathf.MoveTowards(turnedHead, turn, (going > 0f ? 420f : 60f) * Time.deltaTime);
        head.localRotation = Quaternion.Euler(0f, turnedHead, 0f) * Quaternion.Euler(headTilt.x - forward * Mathf.Cos(turnedHead * Mathf.Deg2Rad), 0f, headTilt.z);
        // Her hair hangs, and is left behind a little.
        hair.localRotation = Quaternion.Euler(-forward * 0.6f + 12f * fast, turnedHead * 0.35f, left * 5f * much);
        // Her arms only hang there.
        for (int side = -1; side <= 1; side += 2)
        {
            Transform arm = side < 0 ? leftArm : rightArm;
            float swing = Mathf.Sin(step + (side < 0 ? 0.4f : Mathf.PI - 0.5f));
            arm.localRotation = Quaternion.Euler(-forward * 0.7f + (12f * fast + swing * 18f) * much, 0f, Mathf.Sign(arm.localPosition.x) * 6f * much);
        }
    }

    /// <summary>True if nothing of her can be seen from where the player's eyes are, whichever way they look.</summary>
    bool IsHidden()
    {
        for (int i = 0; i < 27; i++)
        {
            var corner = new Vector3((i % 3 - 1) * Size.x, 0.06f + i / 9 * 0.5f * (Size.y - 0.06f), (i / 3 % 3 - 1) * Size.z);
            if (IsClear(eyes.position, ghost.position + Quaternion.Euler(0f, ghost.eulerAngles.y, 0f) * corner))
                return false;
        }
        return true;
    }

    bool IsInView() => GeometryUtility.TestPlanesAABB(GeometryUtility.CalculateFrustumPlanes(view),
        new Bounds(ghost.position + Vector3.up * (Size.y * 0.5f), new Vector3(Size.x * 2.6f, Size.y, Size.z * 2.6f)));

    void SetThere(bool on)
    {
        there = on;
        ghost.gameObject.SetActive(on);
        foreach (FlickerLight lamp in lamps)
            if (lamp != null)
                lamp.Steady = on;
    }

    void SetLampsOut(bool on)
    {
        lampsOut = on;
        foreach (FlickerLight lamp in lamps)
            if (lamp != null)
                lamp.Out = on;
    }

    // Puts everything back, also if the scene stops halfway.
    void OnDisable()
    {
        if (lampsOut)
            SetLampsOut(false);
        if (dead > 0f)
            Flashlight.Failure = 0f;
        dead = 0f;
        if (ghost != null)
            SetThere(false);
        EndHush();
    }

    void EndHush()
    {
        if (hushing && Mathf.Approximately(WindController.Hush, hush))
            WindController.Hush = 0f;
        hushing = false;
    }

    void OnDrawGizmosSelected()
    {
        Gizmos.color = new Color(1f, 0.5f, 0.2f);
        Gizmos.DrawWireCube(transform.position, area);
        if (ghost == null || way.Length == 0 || Array.Exists(way, point => point == null))
            return;
        FindPath();
        for (int i = 1; i < path.Length; i++)
            Gizmos.DrawLine(path[i - 1] + Vector3.up * 0.1f, path[i] + Vector3.up * 0.1f);
    }
}
