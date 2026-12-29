using System;
using UnityEngine;

/// <summary>Moves an object through a list of places, each at its own time. Between two places it eases, or falls, or jumps.</summary>
public class ShotMove : ShotPart
{
    public enum Way { Ease, Even, Fall, Land, Jump }

    [Serializable]
    struct Step
    {
        [Tooltip("In seconds from the start of the picture.")]
        public float at;
        public Vector3 position;
        public Vector3 angles;
        [Tooltip("How it gets here from the step before. Fall speeds up, Land slows down, Jump is there at once.")]
        public Way way;
    }

    [Tooltip("What moves. Empty means this object. Places are measured from its parent.")]
    [SerializeField] Transform what;
    [SerializeField] Step[] steps = {};

    public override void Show(float time)
    {
        if (steps.Length == 0)
            return;
        int next = 0;
        while (next < steps.Length && steps[next].at <= time)
            next++;
        Step from = steps[Mathf.Max(next - 1, 0)], to = steps[Mathf.Min(next, steps.Length - 1)];
        float k = Eased(to.way, Mathf.InverseLerp(from.at, to.at, time));
        Transform moved = what != null ? what : transform;
        moved.localPosition = Vector3.LerpUnclamped(from.position, to.position, k);
        moved.localRotation = Quaternion.SlerpUnclamped(Quaternion.Euler(from.angles), Quaternion.Euler(to.angles), k);
    }

    static float Eased(Way way, float k) => way switch
    {
        Way.Ease => Mathf.SmoothStep(0f, 1f, k),
        Way.Fall => k * k,
        Way.Land => 1f - (1f - k) * (1f - k),
        Way.Jump => k < 1f ? 0f : 1f,
        _ => k
    };
}
