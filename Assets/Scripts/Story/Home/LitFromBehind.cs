using System.Collections;
using UnityEngine;

/// <summary>A curtain or a pane of frosted glass with the light outside behind it. Somebody out there shows as a shadow, and the headlights of
/// a car sweep across it. Its renderers must share one Backlit material.</summary>
public class LitFromBehind : MonoBehaviour
{
    [SerializeField] Renderer[] surfaces = {};
    [Tooltip("Shadow size on it, 1 being its whole width and height. The picture is 1 by 2 metres.")]
    [SerializeField] Vector2 shapeSize = new Vector2(0.52f, 1.27f);
    [Tooltip("Middle of the shadow, from the bottom, 1 being the top.")]
    [SerializeField] float shapeHeight = 0.07f;
    [SerializeField, Range(0f, 1f)] float shapeStrength = 0.92f;
    [ColorUsage(false, true)]
    [SerializeField] Color headlights = new Color(3f, 2.6f, 1.9f);
    [Tooltip("Optional: light that comes through with the headlights.")]
    [SerializeField] Light spill;

    static readonly int ShapePlaceId = Shader.PropertyToID("_ShapePlace"), ShapeStrengthId = Shader.PropertyToID("_ShapeStrength"),
        SweepId = Shader.PropertyToID("_Sweep"), SweepPlaceId = Shader.PropertyToID("_SweepPlace"), GlowId = Shader.PropertyToID("_Glow");

    Material lit;
    Color glow;
    float spillStrength;

    void Awake()
    {
        lit = new Material(surfaces[0].sharedMaterial);
        foreach (Renderer surface in surfaces)
            surface.sharedMaterial = lit;
        glow = lit.GetColor(GlowId);
        lit.SetFloat(ShapeStrengthId, 0f);
        lit.SetColor(SweepId, Color.black);
        if (spill != null)
        {
            spillStrength = spill.intensity;
            spill.intensity = 0f;
        }
    }

    void OnDestroy() => Destroy(lit);

    /// <summary>The light outside, 1 as it was. Lightning is more.</summary>
    public void SetGlow(float strength) => lit.SetColor(GlowId, glow * strength);

    /// <summary>Somebody stands there, or doesn't.</summary>
    /// <param name="across">0 the left edge, 1 the right.</param>
    public void Stand(float across, float strength = 1f)
    {
        lit.SetVector(ShapePlaceId, new Vector4(across, shapeHeight, shapeSize.x, shapeSize.y));
        lit.SetFloat(ShapeStrengthId, shapeStrength * strength);
    }

    /// <summary>Somebody walks past, with a step in it.</summary>
    /// <param name="stops">Where they stop for a moment, or less than 0 to walk on.</param>
    public IEnumerator Pass(float from, float to, float seconds, float stops = -1f)
    {
        float x = from, speed = (to - from) / seconds;
        bool stopped = stops < 0f;
        for (float walked = 0f; (to - x) * speed > 0f;)
        {
            if (!stopped && (stops - x) * speed <= 0f)
            {
                stopped = true;
                yield return new WaitForSeconds(0.9f);
            }
            x += speed * Time.deltaTime;
            walked += Mathf.Abs(speed) * Time.deltaTime;
            float bob = Mathf.Abs(Mathf.Sin(walked * 8f)) * 0.018f;
            lit.SetVector(ShapePlaceId, new Vector4(x, shapeHeight + bob, shapeSize.x, shapeSize.y));
            lit.SetFloat(ShapeStrengthId, shapeStrength);
            yield return null;
        }
        lit.SetFloat(ShapeStrengthId, 0f);
    }

    /// <summary>A car comes round the corner, stops, and puts its lights out.</summary>
    public IEnumerator Headlights(float turning, float standing)
    {
        const float fade = 0.25f;
        for (float t = 0f; t < turning + standing + fade; t += Time.deltaTime)
        {
            float k = Mathf.SmoothStep(0f, 1f, t / turning);
            float strength = Mathf.SmoothStep(0f, 1f, t / (turning * 0.45f)) * Mathf.Lerp(1f, 0.45f, k) * Mathf.Clamp01((turning + standing + fade - t) / fade);
            lit.SetVector(SweepPlaceId, new Vector4(Mathf.Lerp(-0.25f, 0.82f, k), 0.42f, Mathf.Lerp(0.16f, 0.34f, k), 0.55f));
            lit.SetColor(SweepId, headlights * strength);
            if (spill != null)
                spill.intensity = spillStrength * strength;
            yield return null;
        }
        lit.SetColor(SweepId, Color.black);
        if (spill != null)
            spill.intensity = 0f;
    }
}
