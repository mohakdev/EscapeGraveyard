using System.Collections;
using UnityEngine;

/// <summary>The player walks up to a bed, and a hand shoots out from under it, takes hold of their ankle, pulls twice, and slips back
/// into the dark. Happens once. Goes on an empty object on the floor at the middle of the bed's edge, with its forward (z) pointing out into the room.</summary>
public class GrabScare : MonoBehaviour
{
    [Header("When")]
    [Tooltip("What the player is on their way to, such as a note beside the bed.")]
    [SerializeField] Transform bait;
    [Tooltip("It strikes once they are this near the bait, in metres along the floor.")]
    [SerializeField] float baitDistance = 1.35f;
    [Tooltip("And no further than this from the edge of the bed, or the arm is too short.")]
    [SerializeField] float armReach = 1.05f;
    [Tooltip("Length of the bed's edge, in metres.")]
    [SerializeField] float width = 2f;

    [Header("Timing, in seconds. The same as in the sound")]
    [Tooltip("From the first scrape until it has them.")]
    [SerializeField] float strikeTime = 0.12f;
    [SerializeField] float secondPull = 0.58f;
    [SerializeField] float letGoAt = 1.1f;
    [Tooltip("Until it is back under the bed.")]
    [SerializeField] float goneAt = 1.65f;
    [Tooltip("Until the player has control again.")]
    [SerializeField] float endAt = 2.4f;

    [Header("The hand")]
    [Tooltip("Reaches along its own z. Its pivot is the middle of the ankle it holds, and its blend shapes open the fingers one by one.")]
    [SerializeField] SkinnedMeshRenderer hand;
    [Tooltip("Height of the ankle above the floor, in metres.")]
    [SerializeField] float gripHeight = 0.17f;
    [Tooltip("Small light over it, on only while it is out.")]
    [SerializeField] Light glow;

    [Header("The player")]
    [SerializeField] FirstPersonController player;
    [SerializeField] PlayerInteractor interactor;
    [SerializeField] PlayerHands hands;
    [SerializeField] PlayerFear fear;
    [Tooltip("Their own legs, seen only while they look down at this. Pivots at the hips.")]
    [SerializeField] Transform legs;
    [Tooltip("The one it takes, a child of Legs.")]
    [SerializeField] Transform heldLeg;
    [Tooltip("The one they are left standing on, a child of Legs.")]
    [SerializeField] Transform otherLeg;
    [SerializeField, Range(0f, 1f)] float fright = 1f;
    [Tooltip("How far the leg is pulled out from under them, in degrees.")]
    [SerializeField] float pullAngle = 42f;
    [Tooltip("How far they are from the edge of the bed while it has them, in metres. Nearer, and they would be looking straight down.")]
    [SerializeField] float standBack = 0.8f;
    [Tooltip("How far their eyes are pulled down, in metres.")]
    [SerializeField] float sag = 0.3f;
    [Tooltip("How far their eyes go back as they lose their balance, in metres.")]
    [SerializeField] float lean = 0.08f;
    [Tooltip("How far they stumble back when it lets go, in metres.")]
    [SerializeField] float stumble = 0.5f;
    [Tooltip("How fast their view is pulled down to it, in degrees per second.")]
    [SerializeField] float turnSpeed = 620f;
    [Tooltip("How far their view narrows on it, in degrees.")]
    [SerializeField] float strain = 18f;

    [Header("Light and sound")]
    [Tooltip("The room's lamps. They stutter while it has them.")]
    [SerializeField] FlickerLight[] lamps = {};
    [SerializeField] AudioClip sound;
    [SerializeField, Range(0f, 1f)] float volume = 1f;

    CharacterController body;
    Transform eyes;
    Camera view;
    Vector3 standing, letGo; // where its hand was when it opened
    float normalView;
    bool started, holding;

    const float StepAngle = 18f; // they were walking

    string DoneId => "Scared: " + name;

    void Awake()
    {
        body = player.GetComponent<CharacterController>();
        eyes = interactor.transform;
        view = eyes.GetComponent<Camera>();
        normalView = view.fieldOfView;
        ShowParts(false);
    }

    void Start()
    {
        // It already happened in the saved game.
        if (Story.Has(DoneId))
            enabled = false;
    }

    void OnDisable() => Release();

    void Update()
    {
        if (!started && IsReady())
            Scare();
    }

    // Beside the bed, free to move, and on their way to the bait.
    bool IsReady()
    {
        if (player.InputBlocked || BookReader.IsOpen || Dialogue.IsTalking || !body.isGrounded)
            return false;
        Vector3 there = Vector3.ProjectOnPlane(bait.position - player.transform.position, Vector3.up);
        return there.magnitude < baitDistance && Vector3.Angle(player.transform.forward, there) < 85f && IsInReach();
    }

    bool IsInReach()
    {
        Vector3 place = transform.InverseTransformPoint(player.transform.position);
        return place.z > 0f && place.z < armReach && Mathf.Abs(place.x) < width * 0.5f + 0.2f && Mathf.Abs(place.y) < 0.4f;
    }

    /// <summary>Sets it off, wherever the player stands along the bed. Story scripts can call this too. Only works once.</summary>
    public void Scare()
    {
        if (started || Story.Has(DoneId) || !IsInReach())
            return;
        started = true;
        Story.Set(DoneId);
        StartCoroutine(Run());
    }

    IEnumerator Run()
    {
        holding = true;
        standing = eyes.localPosition;
        player.InputBlocked = true;
        interactor.Allowed = false;
        if (sound != null)
            AudioSource.PlayClipAtPoint(sound, eyes.position, volume);

        Vector3 up = Vector3.up, toBed = -transform.forward, right = Vector3.Cross(up, toBed);
        float floor = transform.position.y;
        legs.rotation = Quaternion.LookRotation(toBed);
        PlaceLegs(floor, StepAngle);
        // It comes from a little to one side of the foot, so the arm lies across the view.
        Vector3 ankle = Ankle(), from = ankle + toBed * (Edge(ankle) + 0.45f) + right * 0.22f;
        float recoil = Mathf.Max(0f, standBack - Edge(player.transform.position)), recoiled = 0f;
        from.y = floor + 0.06f;
        ShowParts(true);

        float pull = 0f, dip = 0f, roll = 0f, narrow = 0f, stumbled = 0f, low = hands.Lowered;
        int pulls = 0;
        for (float t = 0f; t < endAt; t += Time.deltaTime)
        {
            bool held = t >= strikeTime && t < letGoAt;
            if (pulls == 0 && t >= strikeTime)
            {
                pulls = 1;
                fear.Scare(fright);
            }
            else if (pulls == 1 && t >= secondPull)
            {
                pulls = 2;
                fear.Jolt(fright * 0.7f);
            }

            // The leg goes in two jerks, and is fought for in between.
            float want = !held ? 0f : pulls == 1 ? 0.72f : 1f;
            pull = Mathf.MoveTowards(pull, want, Time.deltaTime * (held ? 11f : 4f));
            dip = Mathf.Lerp(dip, want, 1f - Mathf.Exp(-(held ? 16f : 6f) * Time.deltaTime));
            float fight = held ? Mathf.Sin(t * 37f) * 1.6f + Mathf.Sin(t * 23f) * 1.2f : 0f;
            // They start back as it comes at them.
            float back = recoil * Mathf.SmoothStep(0f, 1f, t / 0.2f);
            body.Move(transform.forward * (back - recoiled));
            recoiled = back;
            PlaceLegs(floor, Mathf.Lerp(StepAngle, pullAngle, pull) + fight * pull);
            ankle = Ankle();
            PlaceHand(t, ankle, from, floor);

            foreach (FlickerLight lamp in lamps)
                lamp.Out = t < letGoAt + 0.1f && Mathf.PerlinNoise(t * 13f, 4f) > 0.5f;
            glow.enabled = t < goneAt;
            glow.transform.position = hand.transform.position + up * 0.6f + transform.forward * 0.3f;

            // Down to the ankle in one snap. Afterwards up again, to the dark under the bed.
            float after = Mathf.SmoothStep(0f, 1f, (t - letGoAt - 0.15f) / 0.6f);
            Vector3 bed = transform.position + transform.right * transform.InverseTransformPoint(ankle).x + toBed * 0.35f + up * 0.55f;
            Vector3 grabbed = ankle + toBed * 0.22f; // the arm as well, and where it comes from
            grabbed += right * Vector3.Dot(eyes.position - grabbed, right) * 0.6f; // so that they face the bed
            player.TurnTowards(Vector3.Lerp(grabbed, bed, after), (t < letGoAt ? turnSpeed : 170f) * Time.deltaTime);
            roll = Mathf.Lerp(roll, held ? -9f * want : 0f, 1f - Mathf.Exp(-9f * Time.deltaTime));
            eyes.localRotation *= Quaternion.Euler(0f, 0f, roll);
            eyes.localPosition = standing + player.transform.InverseTransformVector(toBed * (-lean * dip)) + up * (-sag * dip);
            narrow = Mathf.MoveTowards(narrow, t < letGoAt + 0.3f ? 1f : 0f, Time.deltaTime * (t < letGoAt ? 7f : 1.6f));
            view.fieldOfView = normalView - strain * Mathf.SmoothStep(0f, 1f, narrow);
            hands.Lowered = low = Mathf.MoveTowards(low, 1f, Time.deltaTime * 12f);

            // It lets go in the middle of a pull, and they go over backwards.
            float gone = stumble * Mathf.SmoothStep(0f, 1f, (t - letGoAt) / 0.55f);
            if (gone > stumbled)
                body.Move(transform.forward * (gone - stumbled));
            stumbled = gone;
            yield return null;
        }

        Release();
        for (; low > 0f; low -= Time.deltaTime * 2f)
        {
            hands.Lowered = low;
            yield return null;
        }
        hands.Lowered = 0f;
        enabled = false;
    }

    // The hips stay behind the eyes, as they do when somebody looks down. The further the legs are apart, the lower they are.
    void PlaceLegs(float floor, float angle)
    {
        Vector3 feet = player.transform.position;
        legs.position = new Vector3(feet.x, floor + 0.93f * Mathf.Cos(angle * Mathf.Deg2Rad), feet.z) + transform.forward * 0.28f;
        heldLeg.localRotation = Quaternion.Euler(-angle, 0f, 0f);
        otherLeg.localRotation = Quaternion.Euler(angle, 0f, 0f);
    }

    Vector3 Ankle() => heldLeg.TransformPoint(new Vector3(0f, gripHeight - 0.93f, 0f));

    // Metres from a point to the edge of the bed.
    float Edge(Vector3 point) => transform.InverseTransformPoint(point).z;

    void PlaceHand(float t, Vector3 ankle, Vector3 from, float floor)
    {
        Vector3 along = Vector3.ProjectOnPlane(ankle - from, Vector3.up);
        Quaternion grip = Quaternion.LookRotation(along) * Quaternion.Euler(-4f, 0f, 0f);
        Quaternion crawl = Quaternion.LookRotation(along) * Quaternion.Euler(0f, 0f, 78f); // palm down
        if (t < letGoAt)
        {
            // Fingers spread until it has them, and then shut all at once.
            float k = Mathf.Clamp01(t / strikeTime);
            hand.transform.SetPositionAndRotation(Vector3.Lerp(from, ankle, k * k), Quaternion.Slerp(crawl, grip, k));
            letGo = hand.transform.position;
            for (int i = 0; i < 5; i++)
                hand.SetBlendShapeWeight(i, 100f * Mathf.Clamp01(1f - (t - strikeTime) / 0.05f));
            return;
        }
        // The fingers come off one after another. It drops to the floor and is dragged in, nails last.
        float back = (t - letGoAt) / (goneAt - letGoAt);
        for (int i = 0; i < 5; i++)
            hand.SetBlendShapeWeight(i, 100f * Mathf.Clamp01((t - letGoAt - i * 0.022f) / 0.06f) * Mathf.Lerp(1f, 0.55f, back));
        Vector3 place = Vector3.Lerp(letGo, from, Mathf.Pow(Mathf.Clamp01(back), 1.7f));
        place.y = Mathf.Lerp(letGo.y, floor + 0.05f, Mathf.Clamp01(back * 3.5f));
        hand.transform.SetPositionAndRotation(place, Quaternion.Slerp(grip, crawl, back * 3f));
        if (back >= 1f)
            hand.enabled = false;
    }

    void ShowParts(bool visible)
    {
        hand.enabled = visible;
        legs.gameObject.SetActive(visible);
        glow.enabled = visible;
    }

    // Puts everything back, also if the scene stops halfway.
    void Release()
    {
        if (!holding)
            return;
        holding = false;
        if (hand != null && legs != null && glow != null)
            ShowParts(false);
        foreach (FlickerLight lamp in lamps)
            if (lamp != null)
                lamp.Out = false;
        if (eyes != null)
            eyes.localPosition = standing;
        if (view != null)
            view.fieldOfView = normalView;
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
        if (bait != null)
            Gizmos.DrawWireSphere(bait.position, baitDistance);
        Gizmos.matrix = transform.localToWorldMatrix;
        Gizmos.DrawWireCube(new Vector3(0f, 0.2f, armReach * 0.5f), new Vector3(width, 0.4f, armReach));
    }
}
