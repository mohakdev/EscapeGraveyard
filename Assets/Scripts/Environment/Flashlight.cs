using UnityEngine;
using UnityEngine.InputSystem;

/// <summary>Handheld torch: F toggles it, it trails slightly behind the camera, and it dims on close objects so they don't wash out.</summary>
[RequireComponent(typeof(Light))]
public class Flashlight : MonoBehaviour
{
    [SerializeField] Key toggleKey = Key.F;
    [SerializeField] float followSpeed = 12f;

    [Tooltip("Full brightness beyond this distance; closer surfaces get less light.")]
    [SerializeField] float fullPowerDistance = 7f;
    [SerializeField, Range(0.01f, 1f)] float minimumPower = 0.05f;

    Light lamp;
    float baseIntensity, power = 1f;
    Quaternion rotation;

    void Awake()
    {
        lamp = GetComponent<Light>();
        baseIntensity = lamp.intensity;
        rotation = transform.parent.rotation;
    }

    void LateUpdate()
    {
        if (Keyboard.current != null && Keyboard.current[toggleKey].wasPressedThisFrame)
            lamp.enabled = !lamp.enabled;
        rotation = Quaternion.Slerp(rotation, transform.parent.rotation, 1f - Mathf.Exp(-followSpeed * Time.deltaTime));
        transform.rotation = rotation;

        // Light falls off with distance squared, so scaling by distance squared keeps nearby surfaces evenly lit.
        float distance = Physics.Raycast(transform.parent.position, transform.forward, out RaycastHit hit, fullPowerDistance, ~0, QueryTriggerInteraction.Ignore)
            ? hit.distance / fullPowerDistance : 1f;
        power = Mathf.Lerp(power, Mathf.Max(distance * distance, minimumPower), 1f - Mathf.Exp(-8f * Time.deltaTime));
        lamp.intensity = baseIntensity * power;
    }
}
