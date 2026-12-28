using System.Collections;
using UnityEngine;

/// <summary>A switch on the wall. The player's hand flips the lever, and the lamps go on or off. Forward (z) points out of the wall.</summary>
public class LightSwitch : Interactable
{
    [SerializeField] FlickerLight[] lamps = {};
    [Tooltip("The part that moves. Its forward (z) points out of the wall; up is on.")]
    [SerializeField] Transform lever;
    [Tooltip("How far the lever tilts each way, in degrees.")]
    [SerializeField] float tilt = 28f;
    [Tooltip("From the lever's pivot to its tip, where the fingers go, in metres.")]
    [SerializeField] float leverLength = 0.034f;
    [SerializeField] float reachTime = 0.3f;
    [Tooltip("Small glow that shows where the switch is while its lamps are off.")]
    [SerializeField] Light pilot;
    [SerializeField] AudioClip sound;
    [SerializeField, Range(0f, 1f)] float volume = 0.7f;

    bool reaching;

    /// <summary>True while its lamps are switched on.</summary>
    public bool IsOn => lamps.Length > 0 && lamps[0] != null && lamps[0].On;

    public override string Prompt => IsOn ? "Press E to turn off the light" : "Press E to turn on the light";
    public override bool CanInteract => !reaching;
    public override float Reach => HandDoor.ArmReach;

    protected override void Use() => StartCoroutine(Flip());

    IEnumerator Flip()
    {
        reaching = true;
        ReachingHand hand = ReachingHand.Current;
        if (hand != null)
        {
            // Finger and thumb close on the lever from either side, thumb up.
            Pose Spot() => new Pose(lever.TransformPoint(0f, 0f, leverLength), transform.rotation * Quaternion.Euler(0f, 180f, -90f));
            hand.Take(ReachingHand.Shape.Key, Spot, reachTime);
            while (!hand.IsTouching)
                yield return null;
        }
        bool on = !IsOn;
        foreach (FlickerLight lamp in lamps)
            if (lamp != null)
                lamp.On = on;
        if (sound != null)
            AudioSource.PlayClipAtPoint(sound, transform.position, volume);
        if (hand != null)
        {
            yield return new WaitForSeconds(0.15f);
            hand.Release();
        }
        reaching = false;
    }

    void Update()
    {
        // Follows the lamps, so it is right whatever switched them.
        Quaternion place = Quaternion.Euler(IsOn ? -tilt : tilt, 0f, 0f);
        lever.localRotation = Quaternion.RotateTowards(lever.localRotation, place, 700f * Time.deltaTime);
        if (pilot != null)
            pilot.enabled = !IsOn;
    }
}
