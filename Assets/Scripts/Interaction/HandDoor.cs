using System.Collections;
using UnityEngine;

/// <summary>A hinged door or gate the player moves by hand. If it swings away from them they push it with a flat palm; if it swings
/// towards them they take hold of it and pull. It only starts to move once the hand is on it.</summary>
public class HandDoor : Openable
{
    /// <summary>How close the player's eyes must be to a door to use it, in metres.</summary>
    public const float ArmReach = 1.5f;

    [Header("Hand")]
    [Tooltip("What the hand closes round to pull, along this object's own axes. Z is the distance out from the middle of the door and works on both sides.")]
    [SerializeField] Vector3 handle = new Vector3(0.95f, 1.2f, 0.05f);
    [Tooltip("Where a palm may push: nearest and furthest from the hinge, in metres.")]
    [SerializeField] Vector2 pushArea = new Vector2(0.6f, 0.9f);
    [Tooltip("From the middle of the door to its face, in metres.")]
    [SerializeField] float halfThickness = 0.05f;
    [Tooltip("Seconds the hand takes to reach it.")]
    [SerializeField] float reachTime = 0.4f;

    // The hand lets go once the door has turned this far, or got this far from the eyes.
    const float LetGoAngle = 50f;
    const float LetGoDistance = 1.6f;

    Coroutine push;
    bool reaching;

    public override bool CanInteract => base.CanInteract && !reaching;
    public override float Reach => ArmReach;

    protected override void Use()
    {
        ReachingHand hand = ReachingHand.Current;
        if (hand == null || (Locked && !IsOpen))
        {
            base.Use();
            return;
        }
        if (push != null)
            StopCoroutine(push);
        push = StartCoroutine(Push(hand, !IsOpen));
    }

    IEnumerator Push(ReachingHand hand, bool open)
    {
        reaching = true;
        Transform eyes = hand.transform;
        Pose touch = Touch(transform.InverseTransformPoint(eyes.position), transform.InverseTransformDirection(eyes.forward), open, out ReachingHand.Shape shape);
        Pose Spot() => new Pose(transform.TransformPoint(touch.position), transform.rotation * touch.rotation);

        hand.Take(shape, Spot, reachTime);
        while (!hand.IsTouching)
            yield return null;
        reaching = false;
        Quaternion from = transform.rotation;
        SetOpen(open);
        while (IsMoving && Quaternion.Angle(from, transform.rotation) < LetGoAngle && Vector3.Distance(eyes.position, Spot().position) < LetGoDistance)
            yield return null;
        hand.Release();
        push = null;
    }

    /// <summary>Where the hand goes for a player with their eyes there, looking that way. All in the door's own space.</summary>
    Pose Touch(Vector3 eyes, Vector3 look, bool open, out ReachingHand.Shape shape)
    {
        float side = eyes.z < 0f ? -1f : 1f;
        float free = Mathf.Sign(handle.x); // which way the door reaches from its hinge
        float swing = -Mathf.Sign(Turn.y) * free * (open ? 1f : -1f); // the way its free edge moves, along z
        Quaternion facing = Quaternion.LookRotation(new Vector3(0f, 0f, -side));
        if (swing == side)
        {
            shape = ReachingHand.Shape.Grip;
            return new Pose(new Vector3(handle.x, handle.y, handle.z * side), facing);
        }
        shape = ReachingHand.Shape.Palm;
        float along = Mathf.Clamp(eyes.x * free, pushArea.x, pushArea.y) * free;
        // A little below where they look, so the hand is in view, but never lower or higher than an arm would push.
        float aim = look.z * side < -0.1f ? eyes.y - look.y * eyes.z / look.z : eyes.y;
        float height = Mathf.Clamp(aim - 0.1f, eyes.y - 0.55f, eyes.y - 0.15f);
        return new Pose(new Vector3(along, height, halfThickness * side), facing);
    }

    protected override void OnDisable()
    {
        base.OnDisable();
        // Unity has stopped the coroutine, so nothing else would let go.
        if (push != null && ReachingHand.Current != null)
            ReachingHand.Current.Release();
        push = null;
        reaching = false;
    }
}
