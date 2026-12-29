using System;
using UnityEngine;

/// <summary>The two hands of someone sitting at the wheel. Each is put on a spot, or part of the way from one spot to another, and its
/// sleeve follows from the shoulder. Uses the same hands as ReachingHand; the right one is the left one mirrored.</summary>
public class DriverHands : MonoBehaviour
{
    public enum Side { Left, Right }

    [Serializable]
    struct Arm
    {
        [Tooltip("In the order Key, Palm, Grip.")]
        public Transform[] hands;
        public Transform sleeve;
        [Tooltip("Where the arm comes from, in metres from the eyes.")]
        public Vector3 shoulder;
    }

    [Tooltip("Middle of the wrist in each hand's model: Key, Palm, Grip.")]
    [SerializeField] Vector3[] wrists = new Vector3[3];
    [Tooltip("Left, then right.")]
    [SerializeField] Arm[] arms = new Arm[2];
    [Tooltip("The shoulders are measured from here.")]
    [SerializeField] Transform eyes;
    [Tooltip("How far a hand lifts off on its way from one spot to the next, in metres.")]
    [SerializeField] float lift = 0.05f;

    /// <summary>Puts a hand on a spot. The spot's z points into what the hand touches, its y along the back of the hand.</summary>
    public void Put(Side side, ReachingHand.Shape shape, Transform spot) => Put(side, shape, spot, spot, 1f);

    /// <summary>Puts a hand on its way between two spots: 0 is at the first, 1 at the second.</summary>
    public void Put(Side side, ReachingHand.Shape shape, Transform from, Transform to, float part)
    {
        float k = Mathf.SmoothStep(0f, 1f, part);
        Vector3 away = -(from.forward + to.forward).normalized * (lift * 4f * k * (1f - k));
        Put(side, shape, Vector3.Lerp(from.position, to.position, k) + away, Quaternion.Slerp(from.rotation, to.rotation, k));
    }

    /// <summary>Puts a hand anywhere.</summary>
    public void Put(Side side, ReachingHand.Shape shape, Vector3 position, Quaternion rotation)
    {
        Arm arm = arms[(int)side];
        for (int i = 0; i < arm.hands.Length; i++)
            arm.hands[i].gameObject.SetActive(i == (int)shape);
        arm.sleeve.gameObject.SetActive(true);
        Transform hand = arm.hands[(int)shape];
        hand.SetPositionAndRotation(position, rotation);

        Vector3 wrist = hand.TransformPoint(wrists[(int)shape]);
        Vector3 shoulder = eyes.TransformPoint(arm.shoulder);
        arm.sleeve.SetPositionAndRotation(wrist, Quaternion.LookRotation(wrist - shoulder, eyes.up));
        // The model is 1.1 m long. Stretched for a long reach, or its end would show.
        Vector3 size = arm.sleeve.localScale;
        arm.sleeve.localScale = new Vector3(size.x, size.y, Mathf.Max(1f, (wrist - shoulder).magnitude / 1.05f));
    }

    /// <summary>Takes a hand out of sight.</summary>
    public void Hide(Side side)
    {
        Arm arm = arms[(int)side];
        foreach (Transform hand in arm.hands)
            hand.gameObject.SetActive(false);
        arm.sleeve.gameObject.SetActive(false);
    }
}
