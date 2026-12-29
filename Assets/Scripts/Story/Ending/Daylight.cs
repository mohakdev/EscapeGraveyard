using System;
using UnityEngine;
using UnityEngine.Rendering;

/// <summary>The hour and the weather: sky, light from above and fog. The ending sets it for every picture, and slides from night to
/// first light while the car drives.</summary>
public class Daylight : MonoBehaviour
{
    [Serializable]
    public struct Look
    {
        [Tooltip("Colour of the clouds.")]
        public Color sky;
        public float skyExposure;
        [Tooltip("Light from the sky, from the sides and from the ground.")]
        [ColorUsage(false, true)] public Color above, around, below;
        public Color fog;
        [Range(0f, 0.2f)] public float fogDensity;
        [Tooltip("Moon or first light.")]
        public Color sun;
        public float sunIntensity;
        [Tooltip("Which way it shines: degrees down, then degrees round.")]
        public Vector2 sunAngles;

        /// <summary>Part of the way from one look to another.</summary>
        public static Look Between(Look a, Look b, float k) => new Look
        {
            sky = Color.Lerp(a.sky, b.sky, k),
            skyExposure = Mathf.Lerp(a.skyExposure, b.skyExposure, k),
            above = Color.Lerp(a.above, b.above, k),
            around = Color.Lerp(a.around, b.around, k),
            below = Color.Lerp(a.below, b.below, k),
            fog = Color.Lerp(a.fog, b.fog, k),
            fogDensity = Mathf.Lerp(a.fogDensity, b.fogDensity, k),
            sun = Color.Lerp(a.sun, b.sun, k),
            sunIntensity = Mathf.Lerp(a.sunIntensity, b.sunIntensity, k),
            sunAngles = new Vector2(Mathf.LerpAngle(a.sunAngles.x, b.sunAngles.x, k), Mathf.LerpAngle(a.sunAngles.y, b.sunAngles.y, k))
        };
    }

    static readonly int TintId = Shader.PropertyToID("_Tint");
    static readonly int ExposureId = Shader.PropertyToID("_Exposure");

    [SerializeField] Light sun;
    [SerializeField] GraveyardFog fog;
    [Tooltip("The sky's material. A copy is used, so the original stays as it is.")]
    [SerializeField] Material sky;

    Material copy;

    void OnDestroy()
    {
        if (copy == null)
            return;
        if (RenderSettings.skybox == copy)
            RenderSettings.skybox = sky;
        if (Application.isPlaying)
            Destroy(copy);
        else
            DestroyImmediate(copy);
    }

    public void Set(Look look)
    {
        if (copy == null)
            copy = new Material(sky) { name = "Sky (now)", hideFlags = HideFlags.HideAndDontSave };
        copy.SetColor(TintId, look.sky);
        copy.SetFloat(ExposureId, look.skyExposure);
        RenderSettings.skybox = copy;
        RenderSettings.ambientMode = AmbientMode.Trilight;
        RenderSettings.ambientSkyColor = look.above;
        RenderSettings.ambientEquatorColor = look.around;
        RenderSettings.ambientGroundColor = look.below;
        fog.Set(look.fog, look.fogDensity);
        sun.color = look.sun;
        sun.intensity = look.sunIntensity;
        sun.enabled = look.sunIntensity > 0.001f;
        sun.transform.rotation = Quaternion.Euler(look.sunAngles.x, look.sunAngles.y, 0f);
    }
}
