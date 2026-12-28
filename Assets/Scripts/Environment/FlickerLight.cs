using System.Collections;
using UnityEngine;

/// <summary>Candle-like shimmer, or a failing bulb that cuts out at random. Also dims the glowing lamp glass to match.</summary>
[RequireComponent(typeof(Light))]
public class FlickerLight : MonoBehaviour
{
    static readonly int EmissionId = Shader.PropertyToID("_EmissionColor");

    [Tooltip("Off for lamps the player has to switch on.")]
    [SerializeField] bool startsOn = true;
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
    bool stuttering;

    /// <summary>Whether it is switched on. Light switches set this.</summary>
    public bool On { get; set; }

    /// <summary>True stops the blackouts but not the shimmer. For cutscenes that need the light.</summary>
    public bool Steady { get; set; }

    /// <summary>True puts the lamp out until it is set back, whether or not it is switched on. For scares.</summary>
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
        On = startsOn;
        Apply(On ? 1f : 0f);
    }

    /// <summary>The bulb stutters for a moment and goes out. It can be switched on again.</summary>
    public void Fail() => StartCoroutine(Failing());

    IEnumerator Failing()
    {
        foreach (float wait in new[] { 0.07f, 0.12f, 0.05f, 0.3f, 0.09f, 0.06f })
        {
            stuttering = !stuttering;
            yield return new WaitForSeconds(wait);
        }
        stuttering = false;
        On = false;
    }

    void Update()
    {
        if (!Steady && Random.value < blackoutsPerMinute / 60f * Time.deltaTime)
            blackoutUntil = Time.time + Random.Range(0.15f, 1.6f);
        float level = 1f - shimmer * Mathf.PerlinNoise(Time.time * shimmerSpeed, offset);
        if (!Steady && Time.time < blackoutUntil)
            level *= Mathf.PerlinNoise(Time.time * 28f, offset) > 0.62f ? 0.7f : 0.02f;
        if (stuttering)
            level *= 0.05f;
        Apply(On && !Out ? level : 0f);
    }

    void Apply(float level)
    {
        // A light that is out still costs a shadow map, so switch it off properly.
        lamp.enabled = level > 0f;
        lamp.intensity = baseIntensity * level;
        if (glow != null)
            glow.SetColor(EmissionId, glowColor * level);
    }
}
