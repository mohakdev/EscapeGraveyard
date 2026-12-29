using System;
using UnityEngine;

/// <summary>The car at the end of the game: its wheel, doors, dials, lamps and springs. It does nothing by itself. The scene it is in
/// sets everything, every frame, so that any moment of the drive can be shown at once.</summary>
public class GetawayCar : MonoBehaviour
{
    [Serializable]
    struct Lamp
    {
        public Renderer glass;
        [ColorUsage(false, true)] public Color glow;
        [Tooltip("The light it gives, if any. Its own intensity is full strength.")]
        public Light light;
        [Tooltip("Full strength of that light.")]
        public float intensity;
    }

    static readonly int EmissionId = Shader.PropertyToID("_EmissionColor");
    const float TyreRadius = 0.325f;

    [Header("Moving parts, each an empty object that turns about one of its axes")]
    [Tooltip("Everything on the springs: all but the tyres.")]
    [SerializeField] Transform body;
    [Tooltip("Where the body sits when the car stands still, from the car's own middle.")]
    [SerializeField] Vector3 bodyRest = new Vector3(0f, 0.45f, 0f);
    [Tooltip("Steering wheel. Z points at the driver.")]
    [SerializeField] Transform wheel;
    [Tooltip("Z points at the driver.")]
    [SerializeField] Transform speedNeedle, revNeedle;
    [Tooltip("Hinges, Y up. Both doors are on the right.")]
    [SerializeField] Transform frontDoor, rearDoor;
    [Tooltip("The two front wheels' uprights. Y up.")]
    [SerializeField] Transform[] uprights = new Transform[2];
    [Tooltip("All four tyres. X runs along the axle.")]
    [SerializeField] Transform[] tyres = new Transform[4];
    [Tooltip("The driver's eyes, a child of the body.")]
    [SerializeField] Transform eye;

    [Header("Lamps")]
    [SerializeField] Lamp[] headlamps = {};
    [SerializeField] Lamp[] dials = {};
    [SerializeField] Lamp[] tails = {};
    [SerializeField] Lamp[] blinkers = {};
    [Tooltip("The red lamps that are lit while the engine is not running.")]
    [SerializeField] Lamp warnings;
    [SerializeField] Lamp radio;

    MaterialPropertyBlock block;

    /// <summary>Where the driver's eyes are. It rides on the springs.</summary>
    public Transform Eye => eye;

    /// <summary>The steering wheel, for hands that hold on to it.</summary>
    public Transform Wheel => wheel;

    /// <summary>Headlights, 0 to 1.</summary>
    public float Headlights { set => Light(headlamps, value); }

    /// <summary>The lamps behind the dials, 0 to 1.</summary>
    public float Dials { set => Light(dials, value); }

    /// <summary>Red lamps at the back, 0 to 1. Above 0.5 is braking.</summary>
    public float Tails { set => Light(tails, value); }

    /// <summary>Indicators, 0 or 1. Whoever sets it does the blinking.</summary>
    public float Blinkers { set => Light(blinkers, value); }

    /// <summary>The red lamps for oil and ignition, 0 to 1.</summary>
    public float Warnings { set => Light(warnings, value); }

    /// <summary>The lit window of the radio, 0 to 1.</summary>
    public float Radio { set => Light(radio, value); }

    /// <summary>Miles an hour on the dial, 0 to 110.</summary>
    public float SpeedShown { set => speedNeedle.localRotation = Needle(value / 110f); }

    /// <summary>Thousands of turns a minute on the dial, 0 to 7.</summary>
    public float RevsShown { set => revNeedle.localRotation = Needle(value / 7f); }

    /// <summary>How far the driver's door is open, 0 to 1.</summary>
    public float Door { set => frontDoor.localRotation = Quaternion.Euler(0f, -66f * value, 0f); }

    /// <summary>How far the door behind the driver is open, 0 to 1.</summary>
    public float RearDoor { set => rearDoor.localRotation = Quaternion.Euler(0f, -72f * value, 0f); }

    /// <summary>Turns the steering wheel, in degrees. Right is positive. The front tyres follow.</summary>
    public void Steer(float degrees)
    {
        wheel.localRotation = Quaternion.Euler(0f, 0f, degrees);
        foreach (Transform upright in uprights)
            upright.localRotation = Quaternion.Euler(0f, Mathf.Clamp(degrees / 14f, -36f, 36f), 0f);
    }

    /// <summary>Turns the tyres as if the car had driven this far, in metres.</summary>
    public void Roll(float metres)
    {
        float turn = Mathf.Repeat(metres / TyreRadius * Mathf.Rad2Deg, 360f);
        foreach (Transform tyre in tyres)
            tyre.localRotation = Quaternion.Euler(turn, 0f, 0f);
    }

    /// <summary>Moves the body on its springs: metres up, degrees nose down, degrees over to the left.</summary>
    public void Sway(float up, float noseDown, float left)
    {
        body.localPosition = bodyRest + Vector3.up * up;
        body.localRotation = Quaternion.Euler(noseDown, 0f, left);
    }

    // Zero is at half past seven on the dial, full at half past four.
    static Quaternion Needle(float part) => Quaternion.Euler(0f, 0f, -135f + 270f * Mathf.Clamp01(part));

    void Light(Lamp[] lamps, float power)
    {
        foreach (Lamp lamp in lamps)
            Light(lamp, power);
    }

    void Light(Lamp lamp, float power)
    {
        if (lamp.glass != null)
        {
            block ??= new MaterialPropertyBlock();
            block.SetColor(EmissionId, lamp.glow * power);
            lamp.glass.SetPropertyBlock(block);
        }
        if (lamp.light == null)
            return;
        lamp.light.intensity = lamp.intensity * power;
        lamp.light.enabled = power > 0.001f;
    }
}
