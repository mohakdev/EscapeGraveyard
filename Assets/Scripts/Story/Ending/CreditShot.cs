using System;
using UnityEngine;

/// <summary>One picture of the credits: its set, the hour, one camera move, what moves in it and its lettering. Everything follows from
/// the seconds since the picture began.</summary>
public class CreditShot : MonoBehaviour
{
    [Serializable]
    public struct Place
    {
        [Tooltip("The camera passes here, looking along the blue arrow.")]
        public Transform pose;
        [Tooltip("When, in seconds from the start of the picture.")]
        public float at;
        [Tooltip("Field of view from top to bottom, in degrees.")]
        public float lens;
        [Tooltip("How far away things are sharp, in metres.")]
        public float focus;
    }

    /// <summary>What the camera has to do at one moment.</summary>
    public struct Frame
    {
        public Vector3 position;
        public Quaternion rotation;
        public float lens, focus, aperture;
    }

    [Tooltip("How long it stays, in bars of the music.")]
    [SerializeField] int bars = 3;
    [Tooltip("On for this picture. Pictures can share a set.")]
    [SerializeField] GameObject[] sets = {};
    [SerializeField] Daylight.Look look;
    [Tooltip("Makes the fog thicker or thinner over the picture, in seconds: 1 is as set above.")]
    [SerializeField] AnimationCurve fog = AnimationCurve.Constant(0f, 14f, 1f);

    [Header("Camera")]
    [Tooltip("It is already moving when the picture begins and still moving when it ends, unless two places are the same.")]
    [SerializeField] Place[] path = {};
    [Tooltip("How open the lens is. A small number blurs everything that is out of focus.")]
    [SerializeField, Range(1f, 32f)] float aperture = 4f;
    [Tooltip("How much the camera breathes, in degrees. 0 is on rails.")]
    [SerializeField] float handheld = 0.12f;

    [Header("Lettering")]
    [SerializeField] CreditTitle title;
    [Tooltip("When it starts to soak in and when it has gone, in seconds.")]
    [SerializeField] Vector2 titleTime = new Vector2(1f, 8f);

    [Header("What moves")]
    [SerializeField] ShotPart[] parts = {};

    /// <summary>How long it stays, in seconds.</summary>
    public float Length => bars * Ending.Bar;

    /// <summary>The lettering, if it has any.</summary>
    public CreditTitle Title => title;

    /// <summary>Switches its set on or off.</summary>
    public void Dress(bool on)
    {
        foreach (GameObject set in sets)
            if (set.activeSelf != on)
                set.SetActive(on);
    }

    /// <summary>Puts everything in the picture where it belongs at this moment.</summary>
    public void Show(float time, Daylight daylight)
    {
        Daylight.Look now = look;
        now.fogDensity *= fog.Evaluate(time);
        daylight.Set(now);
        foreach (ShotPart part in parts)
            part.Show(time);
        if (title != null)
            title.Show(time - titleTime.x, titleTime.y - titleTime.x);
    }

    /// <summary>What the camera has to do at this moment.</summary>
    public Frame At(float time)
    {
        var sway = new Vector3(Noise(time, 1f), Noise(time, 2f), Noise(time, 3f) * 0.5f) * handheld;
        return new Frame
        {
            position = new Vector3(Along(0, time), Along(1, time), Along(2, time)),
            rotation = Quaternion.LookRotation(new Vector3(Along(3, time), Along(4, time), Along(5, time)), new Vector3(Along(6, time), Along(7, time), Along(8, time))) * Quaternion.Euler(sway),
            lens = Along(9, time),
            focus = Along(10, time),
            aperture = aperture
        };
    }

    static float Noise(float time, float row) => Mathf.PerlinNoise(time * 0.35f, row * 7.3f) * 2f - 1f;

    // One number of the camera at one place: where it is, which way it looks, which way is up, lens and focus.
    float Value(int place, int number)
    {
        Place p = path[place];
        if (number < 3)
            return p.pose.position[number];
        if (number < 6)
            return p.pose.forward[number - 3];
        if (number < 9)
            return p.pose.up[number - 6];
        return number == 9 ? p.lens : p.focus;
    }

    // A smooth curve through the places that never swings past one of them.
    float Along(int number, float time)
    {
        int last = path.Length - 1;
        if (last == 0)
            return Value(0, number);
        int i = 0;
        while (i < last - 1 && time > path[i + 1].at)
            i++;
        float span = path[i + 1].at - path[i].at, k = (time - path[i].at) / span;
        k = Mathf.Clamp01(k);
        float a = Value(i, number), b = Value(i + 1, number), goingIn = Slope(i, number) * span, goingOut = Slope(i + 1, number) * span;
        float k2 = k * k, k3 = k2 * k;
        return a * (2f * k3 - 3f * k2 + 1f) + goingIn * (k3 - 2f * k2 + k) + b * (3f * k2 - 2f * k3) + goingOut * (k3 - k2);
    }

    float Slope(int place, int number)
    {
        float Rate(int i) => (Value(i + 1, number) - Value(i, number)) / (path[i + 1].at - path[i].at);
        if (place == 0)
            return Rate(0);
        if (place == path.Length - 1)
            return Rate(place - 1);
        float before = Rate(place - 1), after = Rate(place);
        if (before * after <= 0f)
            return 0f;
        float spanBefore = path[place].at - path[place - 1].at, spanAfter = path[place + 1].at - path[place].at;
        float w1 = 2f * spanAfter + spanBefore, w2 = spanAfter + 2f * spanBefore;
        return (w1 + w2) / (w1 / before + w2 / after);
    }

#if UNITY_EDITOR
    void OnDrawGizmosSelected()
    {
        if (path.Length < 2)
            return;
        Gizmos.color = new Color(1f, 0.75f, 0.35f);
        Vector3 At(float time) => new Vector3(Along(0, time), Along(1, time), Along(2, time));
        for (int i = 0; i < 40; i++)
            Gizmos.DrawLine(At(Length * i / 40f), At(Length * (i + 1) / 40f));
        foreach (Place place in path)
            Gizmos.DrawRay(place.pose.position, place.pose.forward * 0.5f);
    }
#endif
}
