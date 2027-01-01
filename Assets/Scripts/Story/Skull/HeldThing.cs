using UnityEngine;

/// <summary>Something the player carries in their free hand, for as long as the story says so. It sways with the step, trails behind quick
/// turns, drops out of sight whenever the hand is needed, and is drawn back from walls. Goes on an object under the camera, at the camera's
/// own place. Scaled down to about 0.5 it looks the same and never reaches into a wall, as with the arms.</summary>
[DefaultExecutionOrder(30)] // after ReachingHand, which would bring the ordinary arm back
public class HeldThing : MonoBehaviour
{
    [Header("When, in the words the story remembers things by")]
    [Tooltip("Carried from then on, such as Taken: Shovel.")]
    [SerializeField] string after = "Taken: Shovel";
    [Tooltip("Until then. Empty: for good.")]
    [SerializeField] string until = "Dug: The Devil's Grave";

    [Header("What")]
    [Tooltip("The thing with the hand on it, a child of this. Where it stands in the scene is how it is carried.")]
    [SerializeField] GameObject content;
    [Tooltip("The arm, a child of this but not of Content. It is turned from the wrist towards the shoulder.")]
    [SerializeField] Transform sleeve;
    [Tooltip("Middle of the wrist, in Content's own space.")]
    [SerializeField] Vector3 wrist;
    [Tooltip("Where the arm comes from, in metres from the eyes.")]
    [SerializeField] Vector3 shoulder = new Vector3(-0.34f, -0.5f, -0.05f);

    [Tooltip("Optional. What hangs from the fingers and swings by itself, such as a chain: a child of Content, with its pivot where it is held. It always hangs straight down, whichever way the player looks.")]
    [SerializeField] Transform dangling;

    [Tooltip("Optional. A small light on it, a child of Content. Like the one on the hands it is only on while the torch is.")]
    [SerializeField] Light spill;
    [SerializeField] Light torch;
    [Header("The player")]
    [SerializeField] CharacterController controller;
    [SerializeField] PlayerHands arms;

    [Header("Up and down")]
    [SerializeField] float raiseTime = 0.65f;
    [SerializeField] float lowerTime = 0.3f;
    [Tooltip("How far down it waits out of view, in metres, and how far it is tipped forward there, in degrees.")]
    [SerializeField] float lowered = 0.55f, tipped = 22f;

    [Header("Movement")]
    [Tooltip("Metres walked per full left-right step cycle. The same as the arms.")]
    [SerializeField] float strideLength = 2.6f;
    [Tooltip("Size of the swing with each step, in metres and in degrees.")]
    [SerializeField] float stepSway = 0.011f, stepTilt = 1.4f;
    [SerializeField] float breathing = 0.0025f;
    [Tooltip("How quickly it catches up with the view. A heavy thing is slow.")]
    [SerializeField] float followSpeed = 9f;
    [Tooltip("Most it may trail behind the view, in degrees.")]
    [SerializeField] float maxLag = 7f;

    [Header("Near walls")]
    [Tooltip("How far its front end is from Content's origin along its z, in metres. 0: walls don't matter.")]
    [SerializeField, Min(0f)] float length;
    [Tooltip("Kept clear between that end and a wall, in metres.")]
    [SerializeField] float room = 0.12f;
    [Tooltip("How it is moved and turned when there is no room at all, on top of how it is carried.")]
    [SerializeField] Vector3 drawnBack = new Vector3(0.02f, -0.05f, -0.2f);
    [SerializeField] Vector3 drawnBackAngles = new Vector3(-45f, 0f, 0f);

    static readonly RaycastHit[] hits = new RaycastHit[8];
    static HeldThing current;
    static float away; // how far the ordinary hand has made way, 0 to 1. Shared, so that it stays down from one thing to the next

    Vector3 restPosition;
    Quaternion restRotation, trailing;
    float raised, stride, effort, fall, crowded;
    Vector2 swing, swingSpeed; // how far what dangles is from straight down, in degrees: forward and sideways
    Vector3 going;
    float heading;
    bool returning; // the ordinary hand is on its way back

    /// <summary>For scripts: true takes it out of view for as long as it is set. The player still has it.</summary>
    public bool Hidden { get; set; }

    /// <summary>True while any of it may be in view.</summary>
    public bool IsShown => raised > 0f;

    bool IsCarried => Story.Has(after) && (until.Length == 0 || !Story.Has(until));

    void Awake()
    {
        restPosition = content.transform.localPosition;
        restRotation = content.transform.localRotation;
        Show(false);
    }

    void OnEnable()
    {
        trailing = transform.parent.rotation;
        heading = transform.parent.eulerAngles.y;
    }

    void Start()
    {
        // Carried in the saved game: it is simply there.
        if (!IsCarried || current != null)
            return;
        current = this;
        raised = away = 1f;
        arms.FreeHandLowered = 1f;
    }

    void OnDisable()
    {
        raised = 0f;
        Show(false);
        if (current != this && !returning)
            return;
        if (current == this)
            current = null;
        returning = false;
        away = 0f;
        if (arms != null)
            arms.FreeHandLowered = 0f;
    }

    void LateUpdate()
    {
        bool carried = IsCarried;
        bool reaching = ReachingHand.Current != null && ReachingHand.Current.IsBusy;
        // Only one hand is free, so the next thing waits until the last one is out of view.
        if (carried && current == null)
            current = this;
        bool up = carried && current == this && !Hidden && !reaching;
        raised = Mathf.MoveTowards(raised, up ? 1f : 0f, Time.deltaTime / Mathf.Max(up ? raiseTime : lowerTime, 0.01f));
        if (current == this)
        {
            MakeWay(1f, 0.2f, reaching);
            if (!carried && raised <= 0f)
            {
                current = null;
                returning = true;
            }
        }
        // The ordinary hand comes back, unless something else is taken meanwhile.
        else if (returning)
        {
            if (current == null)
                MakeWay(0f, 0.4f, reaching);
            returning = current == null && away > 0f;
        }

        Transform eyes = transform.parent;
        trailing = Quaternion.Slerp(trailing, eyes.rotation, 1f - Mathf.Exp(-followSpeed * Time.deltaTime));
        float low = 1f - Settle(raised);
        if (arms.Lowered > 0f)
            low = Mathf.Max(low, arms.Lowered);
        Show(raised > 0f && low < 1f);
        if (raised > 0f && low < 1f)
            Pose(eyes, low);
        if (spill != null)
            spill.enabled = torch == null || torch.enabled;
    }

    void MakeWay(float to, float time, bool reaching)
    {
        away = Mathf.MoveTowards(away, to, Time.deltaTime / time);
        // ReachingHand has set its own part of it just before.
        arms.FreeHandLowered = reaching ? Mathf.Max(arms.FreeHandLowered, away) : away;
    }

    void Pose(Transform eyes, float low)
    {
        Quaternion lag = Quaternion.Inverse(eyes.rotation) * trailing;
        transform.localRotation = Quaternion.RotateTowards(Quaternion.identity, lag, Mathf.Min(maxLag, Quaternion.Angle(Quaternion.identity, lag) * 0.5f));

        Vector3 velocity = controller.velocity;
        float speed = new Vector2(velocity.x, velocity.z).magnitude;
        float blend = 1f - Mathf.Exp(-8f * Time.deltaTime);
        effort = Mathf.Lerp(effort, controller.isGrounded ? speed / 4f : 0f, blend);
        fall = Mathf.Lerp(fall, controller.isGrounded ? 0f : Mathf.Clamp(-velocity.y, -5f, 5f) * 0.006f, blend);
        stride = Mathf.Repeat(stride + speed * Time.deltaTime / strideLength, 1f);
        crowded = Mathf.Lerp(crowded, Crowding(eyes), 1f - Mathf.Exp(-10f * Time.deltaTime));

        // It sinks after each foot has landed, a little later than the arms do.
        float phase = (stride - 0.06f) * Mathf.PI * 2f;
        var step = new Vector3(Mathf.Sin(phase), -1.3f * Mathf.Abs(Mathf.Cos(phase)), 0.8f * Mathf.Sin(phase)) * (stepSway * effort);
        float breath = Mathf.Sin(Time.time * 1.6f) * breathing;
        float near = Mathf.SmoothStep(0f, 1f, crowded);
        Vector3 position = restPosition + step + drawnBack * near + Vector3.up * (breath + fall - low * lowered);
        Quaternion turn = Quaternion.Euler(tipped * low + stepTilt * effort * Mathf.Cos(phase * 2f) * 0.5f, 0f, stepTilt * effort * Mathf.Sin(phase));
        content.transform.localPosition = position;
        content.transform.localRotation = turn * restRotation * Quaternion.Euler(drawnBackAngles * near);
        AimSleeve();
        if (dangling != null)
            Dangle(eyes, velocity, Mathf.Sin(phase) * effort);
    }

    // A pendulum that is pushed by every start, stop and turn, and a little by each step.
    void Dangle(Transform eyes, Vector3 velocity, float step)
    {
        float time = Mathf.Clamp(Time.deltaTime, 0.001f, 0.033f);
        float turned = Mathf.DeltaAngle(heading, eyes.eulerAngles.y);
        heading = eyes.eulerAngles.y;
        // A quick turn carries the hand sideways, half a metre from the eyes.
        Vector3 now = Quaternion.Euler(0f, -heading, 0f) * velocity + Vector3.right * (turned * Mathf.Deg2Rad / time * 0.5f);
        Vector3 push = (now - going) / time;
        going = now;
        var towards = new Vector2(Mathf.Clamp(push.z * 2.5f, -28f, 28f), Mathf.Clamp(-push.x * 2.5f, -28f, 28f) + step * 4f);
        const float Quick = 7.5f, Calm = 0.16f;
        swingSpeed += ((towards - swing) * (Quick * Quick) - swingSpeed * (2f * Calm * Quick)) * time;
        swing += swingSpeed * time;
        dangling.rotation = Quaternion.Euler(0f, heading, 0f) * Quaternion.Euler(swing.x, 0f, swing.y);
    }

    /// <summary>Turns the arm from the hand to the shoulder. Also for setting up the pose in the editor.</summary>
    [ContextMenu("Aim the sleeve")]
    public void AimSleeve()
    {
        if (sleeve == null)
            return;
        Vector3 hand = content.transform.TransformPoint(wrist), from = transform.TransformPoint(shoulder);
        sleeve.SetPositionAndRotation(hand, Quaternion.LookRotation(hand - from, transform.up));
        // The model is 1.1 m long. Stretched for a long reach, or its end would show.
        Vector3 size = sleeve.localScale;
        sleeve.localScale = new Vector3(size.x, size.y, Mathf.Max(1f, transform.InverseTransformVector(hand - from).magnitude / 1.05f));
    }

    /// <summary>0 with room for it as it is carried, 1 with none at all.</summary>
    float Crowding(Transform eyes)
    {
        if (length <= 0f)
            return 0f;
        Vector3 end = eyes.TransformPoint(Vector3.Scale(transform.localScale, restPosition + restRotation * Vector3.forward * length));
        Vector3 way = end - eyes.position;
        float reach = way.magnitude, free = reach + room;
        int count = Physics.RaycastNonAlloc(eyes.position, way, hits, free, ~0, QueryTriggerInteraction.Ignore);
        for (int i = 0; i < count; i++)
            if (hits[i].collider != controller)
                free = Mathf.Min(free, hits[i].distance);
        return Mathf.Clamp01((reach + room - free) / (reach * 0.6f));
    }

    // Comes up a touch too far and settles.
    static float Settle(float k)
    {
        float back = k - 1f;
        return 1f + back * back * (1.9f * back + 0.9f);
    }

    void Show(bool visible)
    {
        if (content != null && content.activeSelf != visible)
            content.SetActive(visible);
        if (sleeve != null && sleeve.gameObject.activeSelf != visible)
            sleeve.gameObject.SetActive(visible);
    }

    void OnDrawGizmosSelected()
    {
        if (content == null)
            return;
        Gizmos.color = new Color(1f, 0.5f, 0.2f);
        Vector3 hand = content.transform.TransformPoint(wrist);
        Gizmos.DrawWireSphere(hand, 0.02f * transform.lossyScale.x);
        Gizmos.DrawLine(hand, transform.TransformPoint(shoulder));
        Gizmos.DrawLine(content.transform.position, content.transform.TransformPoint(0f, 0f, length));
    }

    // The editor keeps static values between runs, so clear it.
    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
    static void ClearStatics()
    {
        current = null;
        away = 0f;
    }
}
