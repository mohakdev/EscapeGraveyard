using System;
using UnityEngine;

/// <summary>The player's free hand when it touches something: it comes up into view, reaches the spot, stays on it while that moves,
/// and goes back. The ordinary arm drops out of sight meanwhile. Goes on an object under the camera, at real size.</summary>
[DefaultExecutionOrder(20)] // after everything the hand may be holding on to has moved
public class ReachingHand : MonoBehaviour
{
    public enum Shape { Key, Palm, Grip }

    [Serializable]
    struct Hand
    {
        public Transform model;
        [Tooltip("Middle of the wrist in the model, where the sleeve begins.")]
        public Vector3 wrist;
    }

    [SerializeField] PlayerHands arms;
    [Tooltip("In the order Key, Palm, Grip.")]
    [SerializeField] Hand[] hands = new Hand[3];
    [SerializeField] Transform sleeve;
    [Tooltip("Where the arm comes from, in metres from the eyes.")]
    [SerializeField] Vector3 shoulder = new Vector3(-0.34f, -0.5f, -0.05f);
    [Tooltip("Where the hand comes up from, in metres from the eyes. Must be out of view.")]
    [SerializeField] Vector3 rest = new Vector3(-0.26f, -0.5f, 0.3f);
    [SerializeField] float returnTime = 0.4f;

    int shown = -1;
    float progress, reachTime; // 0 out of sight, 1 touching
    Func<Pose> target;
    Pose last; // where it was, seen from the eyes

    /// <summary>The player's hand, or null if this scene has none.</summary>
    public static ReachingHand Current { get; private set; }

    /// <summary>True once the hand has arrived, until it is released.</summary>
    public bool IsTouching => target != null && progress >= 1f;

    /// <summary>True while it is anywhere in view, also on its way back.</summary>
    public bool IsBusy => shown >= 0;

    void OnEnable()
    {
        Current = this;
        Show(-1);
    }

    void OnDisable()
    {
        if (Current == this)
            Current = null;
        target = null;
        progress = 0f;
        Show(-1);
        if (arms != null)
            arms.FreeHandLowered = 0f;
    }

    /// <summary>Reaches for a spot, which may move. The hand's z points into the thing it touches. Returns the hand, for things it carries.</summary>
    public Transform Take(Shape shape, Func<Pose> spot, float time)
    {
        target = spot;
        reachTime = Mathf.Max(time, 0.01f);
        Show((int)shape);
        return hands[(int)shape].model;
    }

    /// <summary>Lets go. The hand drops back out of view.</summary>
    public void Release() => target = null;

    void LateUpdate()
    {
        if (shown < 0)
            return;
        progress = Mathf.MoveTowards(progress, target != null ? 1f : 0f, Time.deltaTime / (target != null ? reachTime : returnTime));
        // The ordinary hand is gone before this one is up.
        arms.FreeHandLowered = Mathf.Clamp01(progress * 3f);
        if (target == null && progress <= 0f)
        {
            Show(-1);
            return;
        }

        Transform eyes = transform;
        if (target != null)
        {
            Pose spot = target();
            last = new Pose(eyes.InverseTransformPoint(spot.position), Quaternion.Inverse(eyes.rotation) * spot.rotation);
        }
        float k = Mathf.SmoothStep(0f, 1f, progress);
        Hand hand = hands[shown];
        hand.model.localPosition = Vector3.Lerp(rest, last.position, k);
        hand.model.localRotation = Quaternion.Slerp(Quaternion.Euler(-25f, 15f, 0f), last.rotation, k);

        Vector3 wrist = eyes.InverseTransformPoint(hand.model.TransformPoint(hand.wrist));
        Vector3 arm = wrist - shoulder;
        sleeve.localPosition = wrist;
        sleeve.localRotation = Quaternion.LookRotation(arm);
        // The model is 1.1 m long. Stretched for a long reach, or its end would show.
        float size = hand.model.localScale.x;
        sleeve.localScale = new Vector3(size, size, Mathf.Max(1f, arm.magnitude / 1.05f));
    }

    void Show(int index)
    {
        shown = index;
        for (int i = 0; i < hands.Length; i++)
            if (hands[i].model != null)
                hands[i].model.gameObject.SetActive(i == index);
        if (sleeve != null)
            sleeve.gameObject.SetActive(index >= 0);
    }
}
