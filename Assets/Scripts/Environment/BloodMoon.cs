using UnityEngine;

/// <summary>The moon in the sky, in the direction its light comes from. As the devil comes after the player it turns to blood, and the whole night with it:
/// its light, the clouds, the fog and the mist. Goes on the moon's light. Drawn by the Graveyard/Night Sky shader.</summary>
[ExecuteAlways, RequireComponent(typeof(Light))]
public class BloodMoon : MonoBehaviour
{
    static readonly int MoonId = Shader.PropertyToID("_GraveyardMoon");
    static readonly int BloodId = Shader.PropertyToID("_GraveyardBlood");

    [Header("In the sky")]
    [Tooltip("How wide it is, in degrees. The real one is half a degree.")]
    [SerializeField, Range(0.5f, 20f)] float width = 6f;
    [Tooltip("How much lower it stands than its light comes from, in degrees, so that it is seen without looking up.")]
    [SerializeField, Range(0f, 30f)] float lowered = 9f;

    [Header("When it turns")]
    [SerializeField] Hunt hunt;
    [SerializeField] Escape escape;
    [Tooltip("Seconds until all of it is red, from the moment the devil shows himself.")]
    [SerializeField] float turnTime = 8f;
    [Tooltip("How much wider it is by then.")]
    [SerializeField] float swells = 1.35f;

    [Header("What a red night looks like")]
    [SerializeField] Color lightColour = new Color(1f, 0.2f, 0.13f);
    [SerializeField] float lightIntensity = 0.9f;
    [SerializeField] GraveyardFog fog;
    [SerializeField] Color fogColour = new Color(0.13f, 0.028f, 0.024f);
    [Tooltip("Light from the sky, from the sides and from the ground.")]
    [SerializeField] Color above = new Color(0.2f, 0.09f, 0.09f), around = new Color(0.15f, 0.065f, 0.065f), below = new Color(0.07f, 0.035f, 0.035f);

    Light moonlight;
    Color paleLight, paleFog, paleAbove, paleAround, paleBelow;
    float paleIntensity;

    /// <summary>How red the night is: 0 pale, 1 all of it.</summary>
    public float Blood { get; private set; }

    void Awake()
    {
        Blood = 0f;
        if (!Application.isPlaying)
            return;
        moonlight = GetComponent<Light>();
        paleLight = moonlight.color;
        paleIntensity = moonlight.intensity;
        paleFog = fog.Colour;
        paleAbove = RenderSettings.ambientSkyColor;
        paleAround = RenderSettings.ambientEquatorColor;
        paleBelow = RenderSettings.ambientGroundColor;
    }

    void OnEnable() => ShowMoon();

    void OnDisable()
    {
        Shader.SetGlobalVector(MoonId, Vector4.zero);
        Shader.SetGlobalFloat(BloodId, 0f);
    }

    void LateUpdate()
    {
        // Whoever gets to the gate before he has shown himself finds it red already.
        if (Application.isPlaying && Blood < 1f && (hunt.HasShownHimself || escape.HasStarted))
        {
            Blood = hunt.HasShownHimself ? Mathf.MoveTowards(Blood, 1f, Time.deltaTime / Mathf.Max(turnTime, 0.01f)) : 1f;
            Stain(Mathf.SmoothStep(0f, 1f, Blood));
        }
        ShowMoon();
    }

    // Every frame, so that it follows its light in the editor and survives a shader reload.
    void ShowMoon()
    {
        Vector3 angles = transform.eulerAngles;
        Vector3 way = -(Quaternion.Euler(angles.x - lowered, angles.y, 0f) * Vector3.forward);
        float wide = width * Mathf.Lerp(1f, swells, Mathf.SmoothStep(0f, 1f, Blood));
        Shader.SetGlobalVector(MoonId, new Vector4(way.x, way.y, way.z, Mathf.Sin(wide * 0.5f * Mathf.Deg2Rad)));
        Shader.SetGlobalFloat(BloodId, Blood);
    }

    void Stain(float k)
    {
        moonlight.color = Color.Lerp(paleLight, lightColour, k);
        moonlight.intensity = Mathf.Lerp(paleIntensity, lightIntensity, k);
        fog.Set(Color.Lerp(paleFog, fogColour, k), fog.Density);
        RenderSettings.ambientSkyColor = Color.Lerp(paleAbove, above, k);
        RenderSettings.ambientEquatorColor = Color.Lerp(paleAround, around, k);
        RenderSettings.ambientGroundColor = Color.Lerp(paleBelow, below, k);
    }
}
