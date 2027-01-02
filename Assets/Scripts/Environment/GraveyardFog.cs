using UnityEngine;

/// <summary>
/// Fog for the open air only. Each child is a box, sized by its scale, that covers the inside of a building.
/// The boxes must stay square to the world: turning one has no effect.
/// Drawn by the Graveyard/Fog shader; Unity's own fog must stay off, or everything is fogged twice.
/// </summary>
[ExecuteAlways]
public class GraveyardFog : MonoBehaviour
{
    const int MaxBoxes = 16; // the same as in FogFree.hlsl

    static readonly int MinId = Shader.PropertyToID("_FogFreeMin");
    static readonly int MaxId = Shader.PropertyToID("_FogFreeMax");
    static readonly int CountId = Shader.PropertyToID("_FogFreeCount");
    static readonly int ColourId = Shader.PropertyToID("_GraveyardFogColor");
    static readonly int DensityId = Shader.PropertyToID("_GraveyardFogDensity");

    [SerializeField] Color colour = new Color(0.064f, 0.075f, 0.092f);
    [Tooltip("The same scale as the density in Unity's exponential squared fog.")]
    [SerializeField, Range(0f, 0.2f)] float density = 0.045f;

    readonly Vector4[] mins = new Vector4[MaxBoxes];
    readonly Vector4[] maxs = new Vector4[MaxBoxes];

    public Color Colour => colour;
    public float Density => density;

    void OnEnable() => Apply();

    /// <summary>Changes the fog, for scenes in which the hour or the weather moves on.</summary>
    public void Set(Color newColour, float newDensity)
    {
        colour = newColour;
        density = newDensity;
        Apply();
    }

    void OnDisable()
    {
        Shader.SetGlobalFloat(DensityId, 0f);
        Shader.SetGlobalInteger(CountId, 0);
    }

    // Every frame, so the fog follows a box that is moved in the editor and survives a shader reload.
    void LateUpdate() => Apply();

    void Apply()
    {
        int count = Mathf.Min(transform.childCount, MaxBoxes);
        for (int i = 0; i < count; i++)
        {
            Transform box = transform.GetChild(i);
            mins[i] = box.position - box.lossyScale * 0.5f;
            maxs[i] = box.position + box.lossyScale * 0.5f;
        }
        Shader.SetGlobalVectorArray(MinId, mins);
        Shader.SetGlobalVectorArray(MaxId, maxs);
        Shader.SetGlobalInteger(CountId, count);
        Shader.SetGlobalVector(ColourId, colour.linear); // globals aren't converted to linear light for us
        Shader.SetGlobalFloat(DensityId, density);
    }

    void OnDrawGizmosSelected()
    {
        Gizmos.color = new Color(0.4f, 0.8f, 1f, 0.8f);
        foreach (Transform box in transform)
            Gizmos.DrawWireCube(box.position, box.lossyScale);
    }
}
