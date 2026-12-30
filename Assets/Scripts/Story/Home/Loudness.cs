using UnityEngine;

/// <summary>How loud a sound is from moment to moment, measured once. For lips that follow a voice, and doors that jump when they are hit.
/// The clip's Load Type must be Decompress On Load.</summary>
public class Loudness
{
    const int PerSecond = 60;

    readonly float[] levels;

    public Loudness(AudioClip clip)
    {
        var samples = new float[clip.samples * clip.channels];
        clip.GetData(samples, 0);
        int step = Mathf.Max(1, clip.frequency * clip.channels / PerSecond);
        levels = new float[samples.Length / step + 1];
        float loudest = 0.0001f;
        for (int i = 0; i < levels.Length; i++)
        {
            float sum = 0f;
            int end = Mathf.Min((i + 1) * step, samples.Length);
            for (int k = i * step; k < end; k++)
                sum += samples[k] * samples[k];
            levels[i] = Mathf.Sqrt(sum / step);
            loudest = Mathf.Max(loudest, levels[i]);
        }
        for (int i = 0; i < levels.Length; i++)
            levels[i] /= loudest;
    }

    /// <summary>0 silent, 1 as loud as this sound ever gets.</summary>
    public float At(float seconds)
    {
        int i = Mathf.FloorToInt(seconds * PerSecond);
        return i >= 0 && i < levels.Length ? levels[i] : 0f;
    }
}
