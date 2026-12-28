using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.UI;

/// <summary>Finds the Interactable the player is pointing at, with a little room for error round each one, shows its hint and uses it
/// when Interact is pressed. Goes on the player camera.</summary>
public class PlayerInteractor : MonoBehaviour
{
    [Tooltip("How far the player can reach, in metres.")]
    [SerializeField] float reach = 2.6f;
    [Tooltip("Scales the room for error round everything usable. 1 is normal, 0 means the crosshair must be exactly on it.")]
    [SerializeField, Range(0f, 2f)] float forgiveness = 1f;
    [SerializeField] Text promptText;
    [Tooltip("Small mark in the middle of the screen, brighter over something usable.")]
    [SerializeField] Graphic dot;
    [SerializeField] Color dotIdle = new Color(1f, 1f, 1f, 0.12f);
    [SerializeField] Color dotActive = new Color(0.95f, 0.88f, 0.7f, 0.85f);

    readonly Collider[] nearby = new Collider[128];
    readonly RaycastHit[] hits = new RaycastHit[32];
    InputAction interact;

    /// <summary>What the player is looking at and could use now, or null.</summary>
    public Interactable Target { get; private set; }

    /// <summary>Set false to stop the player using things, for example during a cutscene.</summary>
    public bool Allowed { get; set; } = true;

    void Awake() => interact = InputSystem.actions.FindAction("Player/Interact", throwIfNotFound: true);

    void OnDisable()
    {
        Target = null;
        Show(false);
    }

    void Update()
    {
        bool reading = BookReader.IsOpen;
        Target = Allowed && !reading ? FindTarget() : null;
        if (Target != null && interact.WasPressedThisFrame())
            Target.Interact();
        Show(Allowed && !reading && !BookReader.IsOpen);
    }

    void Show(bool visible)
    {
        if (promptText != null)
            promptText.text = visible && Target != null ? Target.Prompt : "";
        if (dot != null)
        {
            dot.enabled = visible;
            dot.color = Target != null ? dotActive : dotIdle;
        }
    }

    Interactable FindTarget() => Find(transform.position, transform.rotation);

    /// <summary>What a player with their eyes here, looking this way, would use. Null if there is nothing.</summary>
    public Interactable Find(Vector3 eye, Quaternion view)
    {
        Vector3 forward = view * Vector3.forward;
        bool blocked = Cast(eye, forward, reach, out RaycastHit hit);
        Interactable aimedAt = blocked ? Usable(hit.collider) : null;
        if (aimedAt != null && hit.distance > aimedAt.Reach)
            aimedAt = null;
        float length = blocked ? hit.distance : reach;

        // Not exactly on something: take whatever the crosshair passes closest to, if it is within that thing's own padding.
        // Exactly on something: only a small thing kept inside it, like a note in a drawer, can still be meant instead.
        Interactable best = null;
        float bestMiss = float.MaxValue;
        int count = Physics.OverlapSphereNonAlloc(eye, reach, nearby, ~0, QueryTriggerInteraction.Ignore);
        for (int i = 0; i < count; i++)
        {
            Interactable candidate = Usable(nearby[i]);
            if (candidate == null || candidate == aimedAt || (aimedAt != null && !candidate.transform.IsChildOf(aimedAt.transform)))
                continue;
            float miss = Miss(nearby[i], eye, forward, length, out Vector3 nearest, out Vector3 middle);
            if (miss >= bestMiss || miss > candidate.AimPadding * forgiveness || Vector3.Distance(eye, nearest) > candidate.Reach)
                continue;
            if (!Sees(eye, nearest, candidate) && !Sees(eye, Vector3.Lerp(nearest, middle, 0.4f), candidate) && !Sees(eye, middle, candidate))
                continue;
            best = candidate;
            bestMiss = miss;
        }
        return best != null ? best : aimedAt;
    }

    /// <summary>How far the line of sight passes from the collider's box, in metres.</summary>
    static float Miss(Collider collider, Vector3 eye, Vector3 forward, float length, out Vector3 nearest, out Vector3 middle)
    {
        // Measured in the collider's own space, because doors stand open at an angle.
        Bounds box;
        Transform space = collider.transform;
        if (collider is MeshCollider mesh && mesh.sharedMesh != null)
            box = mesh.sharedMesh.bounds;
        else if (collider is BoxCollider cube)
            box = new Bounds(cube.center, cube.size);
        else
        {
            box = collider.bounds;
            space = null;
        }
        Vector3 from = space != null ? space.InverseTransformPoint(eye) : eye;
        Vector3 along = space != null ? space.InverseTransformVector(forward) : forward;

        // The distance to a box only falls and then rises along a line, so close in on the lowest point.
        float a = 0f, b = length;
        for (int i = 0; i < 14; i++)
        {
            float third = (b - a) / 3f;
            if (box.SqrDistance(from + along * (a + third)) <= box.SqrDistance(from + along * (b - third)))
                b -= third;
            else
                a += third;
        }
        Vector3 passing = from + along * ((a + b) * 0.5f);
        nearest = box.ClosestPoint(passing);
        middle = box.center;
        if (space != null)
        {
            passing = space.TransformPoint(passing);
            nearest = space.TransformPoint(nearest);
            middle = space.TransformPoint(middle);
        }
        return Vector3.Distance(passing, nearest);
    }

    /// <summary>True if nothing else is between the eye and that point, or just beyond it. A clear line counts, as between the bars of a gate.</summary>
    bool Sees(Vector3 eye, Vector3 point, Interactable target) =>
        !Cast(eye, (point - eye).normalized, Vector3.Distance(eye, point) + 0.1f, out RaycastHit hit) || Usable(hit.collider) == target;

    /// <summary>The first thing in that direction other than the player. The eyes sit at the very top of the player's own capsule,
    /// so looking down, a plain raycast would stop at the player's body.</summary>
    bool Cast(Vector3 from, Vector3 direction, float distance, out RaycastHit first)
    {
        first = default;
        bool found = false;
        int count = Physics.RaycastNonAlloc(from, direction, hits, distance, ~0, QueryTriggerInteraction.Ignore);
        for (int i = 0; i < count; i++)
        {
            if ((found && hits[i].distance >= first.distance) || transform.IsChildOf(hits[i].collider.transform))
                continue;
            first = hits[i];
            found = true;
        }
        return found;
    }

    static Interactable Usable(Collider collider)
    {
        var part = collider.GetComponentInParent<InteractablePart>();
        Interactable interactable = part != null ? part.Whole : collider.GetComponentInParent<Interactable>();
        return interactable != null && interactable.isActiveAndEnabled && interactable.CanInteract ? interactable : null;
    }
}
