using System.Collections;
using System.Collections.Generic;
using UnityEngine;

/// <summary>Something scratches in the wall, then stops. In the silence a rat shrieks at the player's feet, runs out from under them,
/// looks back once and bolts into a hole. Happens once. Goes on an empty object in the middle of the room.</summary>
public class RatScare : MonoBehaviour
{
    [Header("When")]
    [Tooltip("Using this sets it off, such as the room's light switch.")]
    [SerializeField] Interactable trigger;
    [Tooltip("Seconds in the room without using the trigger that set it off too.")]
    [SerializeField] float wait = 1.5f;
    [Tooltip("The area the player has to be in, in metres, with this object in the middle.")]
    [SerializeField] Vector3 area = new Vector3(2.6f, 4f, 5f);

    [Header("The rat")]
    [SerializeField] Transform rat;
    [Tooltip("Small light over the rat, so its shape can be made out in the dark.")]
    [SerializeField] Light glow;
    [Tooltip("How much of that light is left if the lamp is off. More, and it looks like a spotlight.")]
    [SerializeField, Range(0f, 1f)] float glowInDark = 0.25f;
    [Tooltip("Where it goes. On the floor, with its forward (z) pointing out of the wall.")]
    [SerializeField] Transform hole;
    [Tooltip("Metres per second, from the player's feet to where it stops.")]
    [SerializeField] float runSpeed = 1.9f;
    [SerializeField] float dashSpeed = 2.8f;
    [Tooltip("How far from the hole it stops and looks back, in metres.")]
    [SerializeField] float stopBefore = 0.7f;
    [Tooltip("Seconds it looks back.")]
    [SerializeField] float lookTime = 0.8f;

    [Header("The player")]
    [SerializeField] FirstPersonController player;
    [SerializeField] PlayerInteractor interactor;
    [SerializeField] PlayerHands hands;
    [SerializeField] PlayerFear fear;
    [SerializeField, Range(0f, 1f)] float fright = 0.75f;
    [Tooltip("How fast their view is pulled down to it, in degrees per second.")]
    [SerializeField] float turnSpeed = 420f;
    [Tooltip("How far their view narrows on it, in degrees. It is small and on the floor.")]
    [SerializeField] float strain = 28f;

    [Header("Light and sound")]
    [Tooltip("The room's lamp. It stutters at first, and goes out while the rat looks back.")]
    [SerializeField] FlickerLight lamp;
    [Tooltip("Where the scratching in the wall comes from.")]
    [SerializeField] Transform wall;
    [SerializeField] AudioClip wallSound;
    [Tooltip("Seconds of silence between the scratching and the rat.")]
    [SerializeField] float silence = 1.1f;
    [SerializeField] AudioClip shriek;
    [SerializeField] AudioClip runSound;
    [SerializeField] AudioClip dashSound;
    [Tooltip("The last thing they hear, and where it comes from.")]
    [SerializeField] AudioClip lastSound;
    [SerializeField] Transform lastPlace;
    [Tooltip("Seconds from the rat being gone until then.")]
    [SerializeField] float lastDelay = 2.6f;

    const float Stride = 0.17f; // metres per leap

    readonly List<Transform> tail = new List<Transform>();
    Transform rump, chest, head, frontL, frontR, backL, backR;
    Vector3 rumpRest;
    AudioSource claws;
    Camera view;
    float gait, inside, glowLevel, normalView, focus;
    bool triggered, started, holding;

    string DoneId => "Scared: " + name;

    void Awake()
    {
        Transform Part(string part, Transform parent)
        {
            Transform found = rat.Find(part);
            found.SetParent(parent, true);
            return found;
        }
        rump = Part("Rat_Rump", rat);
        rumpRest = rump.localPosition;
        chest = Part("Rat_Chest", rump);
        head = Part("Rat_Head", chest);
        frontL = Part("Rat_Front_L", chest);
        frontR = Part("Rat_Front_R", chest);
        backL = Part("Rat_Back_L", rump);
        backR = Part("Rat_Back_R", rump);
        Transform before = rump;
        while (rat.Find("Rat_Tail_" + tail.Count) != null)
            tail.Add(before = Part("Rat_Tail_" + tail.Count, before));

        claws = rat.gameObject.AddComponent<AudioSource>();
        claws.playOnAwake = false;
        claws.spatialBlend = 1f;
        claws.minDistance = 0.8f;
        glowLevel = glow.intensity;
        view = interactor.GetComponent<Camera>();
        normalView = view.fieldOfView;
        rat.gameObject.SetActive(false);
    }

    void Start()
    {
        // It already happened in the saved game.
        if (Story.Has(DoneId))
            enabled = false;
    }

    void OnEnable() => trigger.OnInteract.AddListener(OnUsed);

    void OnDisable()
    {
        trigger.OnInteract.RemoveListener(OnUsed);
        Release();
    }

    void OnUsed() => triggered = true;

    void Update()
    {
        if (started)
            return;
        inside = IsInside() ? inside + Time.deltaTime : 0f;
        if (inside > 0f && (triggered || inside > wait))
            Scare();
    }

    /// <summary>Sets it off. Story scripts can call this too. Only works once.</summary>
    public void Scare()
    {
        if (started || Story.Has(DoneId))
            return;
        started = true;
        StartCoroutine(Run());
    }

    bool IsInside() => new Bounds(transform.position, area).Contains(player.transform.position);

    // In the room, free to move, and looking more or less that way, so the view isn't wrenched right round.
    bool IsReady()
    {
        Vector3 there = Flat(hole.position - player.transform.position);
        return IsInside() && !player.InputBlocked && !Dialogue.IsTalking && there.magnitude > stopBefore + 0.35f
            && Vector3.Angle(player.transform.forward, there) < 80f;
    }

    IEnumerator Run()
    {
        // The hand is still on the switch.
        yield return new WaitForSeconds(0.7f);
        Play(wallSound, wall.position, 0.9f);
        foreach (float time in new[] { 0.06f, 0.11f, 0.05f, 0.3f, 0.12f, 0.05f, 0.07f, 0.4f })
        {
            lamp.Out = !lamp.Out;
            yield return new WaitForSeconds(time);
        }
        lamp.Out = false;
        yield return new WaitForSeconds(1f + silence);
        while (!IsReady())
            yield return null;

        Story.Set(DoneId);
        holding = true;
        player.InputBlocked = true;
        interactor.Allowed = false;
        fear.Fear = Mathf.Max(fear.Fear, fright);
        fear.Jolt(0.3f);

        if (!lamp.On)
        {
            // Fainter, and wider so that it has no edge.
            glowLevel *= glowInDark;
            glow.range *= 2f;
        }
        glow.intensity = glowLevel;

        // From behind their heels, between their feet, to just short of the hole, then straight in.
        Vector3 feet = player.transform.position;
        feet.y = hole.position.y;
        Vector3 stop = hole.position + hole.forward * stopBefore;
        Vector3 ahead = Flat(stop - feet).normalized;
        Vector3 from = feet - ahead * 0.4f;
        Vector3 bend = Vector3.Lerp(feet, stop, 0.6f) + Vector3.Cross(Vector3.up, ahead) * 0.22f;
        Play(shriek, feet + ahead * 0.2f + Vector3.up * 0.3f, 1f);
        Place(from, ahead);
        rat.gameObject.SetActive(true);

        // Their eyes go to the floor first.
        for (float t = 0f; t < 0.16f; t += Time.deltaTime)
        {
            Watch(feet + ahead * 0.6f, t / 0.16f);
            yield return null;
        }
        PlayClaws(runSound);
        float length = Vector3.Distance(from, feet) + Vector3.Distance(feet, stop);
        float near = Vector3.Distance(from, feet) / length;
        for (float t = 0f; t < 1f; t += Time.deltaTime * runSpeed / length)
        {
            // It has to squeeze out, and then it is off.
            float k = Mathf.Pow(t, 1.25f);
            Place(PathAt(k), PathAt(k + 0.03f) - PathAt(k));
            Gallop(runSpeed);
            Watch(k < near + 0.25f ? feet + ahead * 0.6f : rat.position, 1f);
            yield return null;
        }
        Place(stop, stop - bend);

        // It stops dead and looks back. The lamp goes, and only its eyes are left.
        claws.Stop();
        fear.Gasp();
        Vector3 along = rat.forward;
        for (float t = 0f; t < lookTime; t += Time.deltaTime)
        {
            lamp.Out = t > lookTime * 0.4f && t < lookTime * 0.85f;
            glow.intensity = lamp.Out ? Mathf.Min(glowLevel, 0.08f) : glowLevel;
            Freeze(Mathf.SmoothStep(0f, 1f, t / 0.12f), t);
            Watch(rat.position, 1f);
            yield return null;
        }
        lamp.Out = false;

        PlayClaws(dashSound);
        Vector3 end = hole.position - hole.forward * 0.55f; // tail and all
        for (float t = 0f; t < 1f; t += Time.deltaTime * dashSpeed / Vector3.Distance(stop, end))
        {
            Place(Vector3.Lerp(stop, end, t), Vector3.Slerp(along, -hole.forward, t * 5f));
            Gallop(dashSpeed);
            glow.intensity = glowLevel * Mathf.Clamp01(1f - t * 3f); // or it lights up the wall
            Watch(hole.position, 1f);
            yield return null;
        }
        // Still heard for a moment, inside.
        foreach (Renderer part in rat.GetComponentsInChildren<Renderer>())
            part.enabled = false;
        glow.enabled = false;
        float low = hands.Lowered;
        float narrow = focus;
        Release();
        for (float t = 0f; t < lastDelay; t += Time.deltaTime)
        {
            hands.Lowered = low = Mathf.MoveTowards(low, 0f, Time.deltaTime * 2.5f);
            narrow = Mathf.MoveTowards(narrow, 0f, Time.deltaTime * 2f);
            view.fieldOfView = normalView - strain * Mathf.SmoothStep(0f, 1f, narrow);
            yield return null;
        }
        Play(lastSound, lastPlace.position, 0.9f);
        rat.gameObject.SetActive(false);
        enabled = false;

        Vector3 PathAt(float k)
        {
            if (k < near)
                return Vector3.Lerp(from, feet, k / near);
            k = (k - near) / (1f - near);
            return Vector3.LerpUnclamped(Vector3.LerpUnclamped(feet, bend, k), Vector3.LerpUnclamped(bend, stop, k), k);
        }
    }

    static Vector3 Flat(Vector3 way) => Vector3.ProjectOnPlane(way, Vector3.up);

    void Place(Vector3 where, Vector3 way)
    {
        way = Flat(way);
        if (way.sqrMagnitude > 1e-8f)
            rat.rotation = Quaternion.LookRotation(way);
        rat.position = where;
    }

    void Watch(Vector3 point, float strength)
    {
        player.TurnTowards(point, turnSpeed * strength * Time.deltaTime);
        hands.Lowered = Mathf.MoveTowards(hands.Lowered, 1f, Time.deltaTime * 6f);
        // Wide while it comes out from under them, then closer and closer.
        focus = Mathf.MoveTowards(focus, 1f, Time.deltaTime * 0.9f);
        view.fieldOfView = normalView - strain * Mathf.SmoothStep(0f, 1f, focus);
    }

    // It bounds: the back bunches and stretches, the front feet land together and the back feet push off together.
    void Gallop(float speed)
    {
        gait += speed * Time.deltaTime / Stride * Mathf.PI * 2f;
        float bunch = Mathf.Sin(gait);
        rump.localPosition = rumpRest + Vector3.up * (0.012f * Mathf.Abs(Mathf.Sin(gait * 0.5f + 0.6f)));
        rump.localRotation = Quaternion.Euler(-9f * bunch, 0f, 0f);
        chest.localRotation = Quaternion.Euler(18f * bunch, 0f, 0f);
        head.localRotation = Quaternion.Euler(-9f * bunch, 0f, 0f);
        frontL.localRotation = Leg(gait + 0.5f, 48f);
        frontR.localRotation = Leg(gait - 0.2f, 48f);
        backL.localRotation = Leg(gait + 3.4f, 42f);
        backR.localRotation = Leg(gait + 2.9f, 42f);
        for (int i = 0; i < tail.Count; i++)
            tail[i].localRotation = Quaternion.Euler(4f * Mathf.Sin(gait * 0.5f - i * 0.7f), 9f * Mathf.Sin(gait * 0.35f - i * 0.65f), 0f);

        static Quaternion Leg(float phase, float swing) => Quaternion.Euler(-swing * Mathf.Sin(phase), 0f, 0f);
    }

    /// <param name="settled">0 as it was running, 1 crouched and still.</param>
    void Freeze(float settled, float time)
    {
        float breath = Mathf.Sin(time * 34f); // quick and shallow
        rump.localPosition = Vector3.Lerp(rump.localPosition, rumpRest, settled);
        Settle(rump, Quaternion.identity);
        Settle(chest, Quaternion.Euler(-2f + breath, 0f, 0f));
        foreach (Transform leg in new[] { frontL, frontR, backL, backR })
            Settle(leg, Quaternion.identity);
        // As far round as a neck goes, towards the player.
        Vector3 to = rat.InverseTransformPoint(interactor.transform.position);
        float side = Mathf.Clamp(Mathf.Atan2(to.x, to.z) * Mathf.Rad2Deg, -105f, 105f);
        Settle(head, Quaternion.Euler(0f, side, 0f) * Quaternion.Euler(-34f + breath * 1.5f, 0f, 0f));
        for (int i = 0; i < tail.Count; i++)
            Settle(tail[i], Quaternion.Euler(0f, 7f * Mathf.Sin(1f + i * 0.5f), 0f));

        void Settle(Transform part, Quaternion pose) => part.localRotation = Quaternion.Slerp(part.localRotation, pose, settled);
    }

    static void Play(AudioClip clip, Vector3 where, float volume)
    {
        if (clip != null)
            AudioSource.PlayClipAtPoint(clip, where, volume);
    }

    void PlayClaws(AudioClip clip)
    {
        claws.clip = clip;
        claws.Play();
    }

    // Puts everything back, also if the scene stops halfway.
    void Release()
    {
        if (lamp != null)
            lamp.Out = false;
        if (!holding)
            return;
        holding = false;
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
        Gizmos.DrawWireCube(transform.position, area);
    }
}
