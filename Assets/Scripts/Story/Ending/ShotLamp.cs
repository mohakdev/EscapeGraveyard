using UnityEngine;

/// <summary>A lamp in the credits: an indicator that blinks in time with the music, a bulb that is failing, or one that only shimmers.</summary>
public class ShotLamp : ShotPart
{
    public enum Kind { Indicator, Failing, Shimmer }

    static readonly int EmissionId = Shader.PropertyToID("_EmissionColor");

    [SerializeField] Kind kind;
    [Tooltip("Lights that go with it, at full strength.")]
    [SerializeField] Light[] lights = {};
    [Tooltip("Full strength of each light.")]
    [SerializeField] float[] strengths = {};
    [Tooltip("Glasses that glow with it.")]
    [SerializeField] Renderer[] glasses = {};
    [ColorUsage(false, true)]
    [SerializeField] Color glow = Color.white;
    [Tooltip("Added to the time, so that two lamps don't do the same thing.")]
    [SerializeField] float offset;

    MaterialPropertyBlock block;

    public override void Show(float time)
    {
        float power = Power(time + offset);
        for (int i = 0; i < lights.Length; i++)
        {
            lights[i].intensity = strengths[i] * power;
            lights[i].enabled = power > 0.001f;
        }
        block ??= new MaterialPropertyBlock();
        block.SetColor(EmissionId, glow * power);
        foreach (Renderer glass in glasses)
            glass.SetPropertyBlock(block);
    }

    float Power(float time)
    {
        switch (kind)
        {
            case Kind.Indicator:
                // On for the first half of every beat, like the clicks in the music. A bulb takes a moment to warm up and to go dark.
                float beat = Mathf.Repeat(time / (Ending.Bar / 4f), 1f) * (Ending.Bar / 4f);
                float half = Ending.Bar / 8f;
                return beat < half ? 1f - Mathf.Exp(-beat / 0.03f) : Mathf.Exp(-(beat - half) / 0.05f);
            case Kind.Failing:
                // Mostly on, but weak, with bursts of dropouts that come and go.
                float mood = Mathf.PerlinNoise(time * 0.55f, 3.1f);
                float jitter = Mathf.PerlinNoise(time * 13f, 8.7f);
                float drop = jitter < Mathf.Lerp(0.18f, 0.62f, Mathf.InverseLerp(0.4f, 0.75f, mood)) ? 0.06f : 1f;
                return drop * (0.75f + 0.25f * Mathf.PerlinNoise(time * 5f, 1.3f));
            default:
                return 0.86f + 0.14f * Mathf.PerlinNoise(time * 6f, 5.5f);
        }
    }
}
