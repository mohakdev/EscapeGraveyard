using UnityEngine;

/// <summary>Candle-like shimmer, or a failing bulb that cuts out at random. Also dims the glowing lamp glass to match.</summary>
[RequireComponent(typeof(Light))]
public class FlickerLight : MonoBehaviour
{
    static readonly int EmissionId = Shader.PropertyToID("_EmissionColor");

    [SerializeField, Range(0f, 1f)] float shimmer = 0.25f;
    [SerializeField] float shimmerSpeed = 6f;
    [Tooltip("Average blackouts per minute. 0 = never cuts out.")]
    [SerializeField] float blackoutsPerMinute = 0f;
    [Tooltip("Optional renderer with a glowing material to dim together with the light.")]
    [SerializeField] Renderer glowRenderer;
    [SerializeField] int glowMaterialIndex;

    Light lamp;
    Material glow;
    Color glowColor;
    float baseIntensity, offset, blackoutUntil;

    /// <summary>True stops the blackouts but not the shimmer. For cutscenes that need the light.</summary>
    public bool Steady { get; set; }

    /// <summary>True puts the lamp out until it is set back. For scares.</summary>
    public bool Out { get; set; }

    void Awake()
    {
        lamp = GetComponent<Light>();
        baseIntensity = lamp.intensity;
        offset = Random.value * 100f;
        if (glowRenderer != null)
        {
            glow = glowRenderer.materials[glowMaterialIndex];
            glowColor = glow.GetColor(EmissionId);
        }
    }

    void Update()
    {
        if (!Steady && Random.value < blackoutsPerMinute / 60f * Time.deltaTime)
            blackoutUntil = Time.time + Random.Range(0.15f, 1.6f);
        float level = 1f - shimmer * Mathf.PerlinNoise(Time.time * shimmerSpeed, offset);
        if (!Steady && Time.time < blackoutUntil)
            level *= Mathf.PerlinNoise(Time.time * 28f, offset) > 0.62f ? 0.7f : 0.02f;
        if (Out)
            level = 0f;
        lamp.intensity = baseIntensity * level;
        if (glow != null)
            glow.SetColor(EmissionId, glowColor * level);
    }
}
