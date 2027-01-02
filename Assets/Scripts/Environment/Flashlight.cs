using UnityEngine;
using UnityEngine.InputSystem;

/// <summary>Handheld torch. The player has to find it first; then F toggles it, it trails slightly behind the camera, and it dims on close objects so they don't wash out.</summary>
[RequireComponent(typeof(Light))]
public class Flashlight : MonoBehaviour
{
    [SerializeField] Key toggleKey = Key.F;
    [SerializeField] float followSpeed = 12f;

    [Tooltip("Full brightness beyond this distance; closer surfaces get less light.")]
    [SerializeField] float fullPowerDistance = 7f;
    [SerializeField, Range(0.0001f, 1f)] float minimumPower = 0.0005f;

    static readonly RaycastHit[] hits = new RaycastHit[16];
    static Flashlight current;

    Light lamp;
    bool held;
    float baseIntensity, power = 1f;
    Quaternion rotation;

    /// <summary>True once the player has found it. Taking a PickUp named "Flashlight" gives it to them.</summary>
    public static bool IsHeld => Story.Has("Taken: Flashlight");

    /// <summary>0 as bright as ever, 1 dark: held aside, for when the player's other hand is right in front of it.</summary>
    public static float Aside { get; set; }

    /// <summary>0 as bright as ever, 1 dark: something stops it from working. It still counts as switched on, for IsLighting and the F key.</summary>
    public static float Failure { get; set; }

    void Awake()
    {
        lamp = GetComponent<Light>();
        held = IsHeld;
        lamp.enabled = held;
        baseIntensity = lamp.intensity;
        rotation = transform.parent.rotation;
    }

    void OnEnable()
    {
        current = this;
        Aside = 0f;
        Failure = 0f;
    }

    void OnDisable()
    {
        if (current == this)
            current = null;
    }

    /// <summary>True when the torch is on and its beam reaches the point with nothing solid in between.</summary>
    public static bool IsLighting(Vector3 point, float maxDistance)
    {
        if (current == null || !current.lamp.enabled)
            return false;
        Transform beam = current.transform;
        Vector3 toPoint = point - beam.position;
        float distance = toPoint.magnitude;
        // The outer rim of the cone is too faint to count.
        if (distance > Mathf.Min(maxDistance, current.lamp.range) || Vector3.Angle(beam.forward, toPoint) > current.lamp.spotAngle * 0.4f)
            return false;
        // Stop just short of the point so the target's own perch or collider doesn't block it.
        int count = Physics.RaycastNonAlloc(beam.position, toPoint, hits, Mathf.Max(distance - 0.4f, 0f), ~0, QueryTriggerInteraction.Ignore);
        for (int i = 0; i < count; i++)
        {
            // Railings and gates have solid colliders but light shines between the bars.
            string blocker = hits[i].collider.name;
            if (!blocker.StartsWith("Fence_Panel") && !blocker.StartsWith("Gate"))
                return false;
        }
        return true;
    }

    void LateUpdate()
    {
        if (!held && IsHeld)
        {
            // It comes on as they take it.
            held = true;
            lamp.enabled = true;
        }
        else if (held && !PauseMenu.IsPaused && Keyboard.current != null && Keyboard.current[toggleKey].wasPressedThisFrame)
            lamp.enabled = !lamp.enabled;
        rotation = Quaternion.Slerp(rotation, transform.parent.rotation, 1f - Mathf.Exp(-followSpeed * Time.deltaTime));
        transform.rotation = rotation;

        // Light falls off with distance squared, so scaling by distance squared keeps nearby surfaces evenly lit.
        // Measured from the light itself, which sits at the front of the torch and can be centimetres from a wall.
        float distance = Physics.Raycast(transform.position, transform.forward, out RaycastHit hit, fullPowerDistance, ~0, QueryTriggerInteraction.Ignore)
            ? hit.distance / fullPowerDistance : 1f;
        power = Mathf.Lerp(power, Mathf.Max(distance * distance, minimumPower), 1f - Mathf.Exp(-8f * Time.deltaTime));
        lamp.intensity = baseIntensity * power * (1f - Aside) * (1f - Failure);
    }
}
