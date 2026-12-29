using System;
using UnityEngine;

/// <summary>A way for the eyes to go: through a row of places at set times, without stopping at any of them.</summary>
[Serializable]
public class EyePath
{
    [Serializable]
    struct Step
    {
        [Tooltip("Where the eyes are and which way they look.")]
        public Transform pose;
        [Tooltip("When they are there, in seconds from the start.")]
        public float at;
    }

    [SerializeField] Step[] steps = {};

    // x, y, z, then degrees down, round and over.
    readonly AnimationCurve[] curves = new AnimationCurve[6];

    /// <summary>Seconds until the last place.</summary>
    public float Length => steps[steps.Length - 1].at;

    /// <summary>Works out the way from where the eyes are now, and how fast they are moving. It never swings past a place it is meant to turn round at.</summary>
    public void Begin(Pose from, Vector3 velocity = default)
    {
        int count = steps.Length + 1;
        var times = new float[count];
        var values = new float[6, count];
        Vector3 angles = Vector3.zero;
        for (int i = 0; i < count; i++)
        {
            Pose pose = i == 0 ? from : new Pose(steps[i - 1].pose.position, steps[i - 1].pose.rotation);
            times[i] = i == 0 ? 0f : steps[i - 1].at;
            Vector3 turned = pose.rotation.eulerAngles;
            // The short way round from the last place.
            for (int a = 0; a < 3; a++)
            {
                angles[a] += Mathf.DeltaAngle(angles[a], turned[a]);
                values[a, i] = pose.position[a];
                values[a + 3, i] = angles[a];
            }
        }
        for (int a = 0; a < 6; a++)
        {
            var keys = new Keyframe[count];
            for (int i = 0; i < count; i++)
            {
                float slope = i == 0 && a < 3 ? velocity[a] : 0f;
                if (i > 0 && i < count - 1)
                {
                    float before = (values[a, i] - values[a, i - 1]) / Mathf.Max(times[i] - times[i - 1], 0.01f);
                    float after = (values[a, i + 1] - values[a, i]) / Mathf.Max(times[i + 1] - times[i], 0.01f);
                    // The harmonic mean: gentle where the two differ, and level where it turns back.
                    slope = before * after > 0f ? 2f * before * after / (before + after) : 0f;
                }
                keys[i] = new Keyframe(times[i], values[a, i], slope, slope);
            }
            curves[a] = new AnimationCurve(keys);
        }
    }

    /// <summary>Where the eyes are at this moment.</summary>
    public Pose At(float time) => new Pose(
        new Vector3(curves[0].Evaluate(time), curves[1].Evaluate(time), curves[2].Evaluate(time)),
        Quaternion.Euler(curves[3].Evaluate(time), curves[4].Evaluate(time), curves[5].Evaluate(time)));
}
