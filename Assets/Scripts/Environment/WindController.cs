using UnityEngine;

/// <summary>One wind for the whole scene: drives the grass shader and the wind sound with the same gusts.</summary>
[ExecuteAlways]
public class WindController : MonoBehaviour
{
    static readonly int WindId = Shader.PropertyToID("_GraveyardWind");
    static readonly int WindTimeId = Shader.PropertyToID("_GraveyardWindTime");

    [Tooltip("Wind blows along this object's forward (blue) axis.")]
    [SerializeField, Range(0f, 2f)] float baseStrength = 0.35f;
    [SerializeField, Range(0f, 2f)] float gustStrength = 0.75f;
    [Tooltip("How often gusts come and go.")]
    [SerializeField, Range(0.01f, 1f)] float gustFrequency = 0.13f;
    [SerializeField] AudioSource windAudio;
    [SerializeField, Range(0f, 1f)] float minVolume = 0.12f;
    [SerializeField, Range(0f, 1f)] float maxVolume = 0.5f;

    float windTime;

    void Update()
    {
        float gust = Mathf.SmoothStep(0f, 1f, Mathf.PerlinNoise(Time.time * gustFrequency, 3.7f));
        float strength = baseStrength + gustStrength * gust;
        // Advancing our own clock keeps the waves smooth while the wind speed changes.
        windTime += Time.deltaTime * (0.6f + strength);

        Vector3 direction = transform.forward;
        direction.y = 0f;
        direction = direction.sqrMagnitude > 0.001f ? direction.normalized : Vector3.right;
        Shader.SetGlobalVector(WindId, new Vector4(direction.x, 0f, direction.z, strength));
        Shader.SetGlobalFloat(WindTimeId, windTime);

        if (windAudio != null && Application.isPlaying)
        {
            windAudio.volume = Mathf.Lerp(minVolume, maxVolume, gust);
            windAudio.pitch = Mathf.Lerp(0.8f, 1.05f, gust);
        }
    }
}
