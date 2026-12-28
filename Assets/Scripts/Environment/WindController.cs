using UnityEngine;

/// <summary>One wind for the whole scene: drives the grass shader and the wind sounds with the same gusts, and muffles them under a roof.</summary>
[ExecuteAlways]
public class WindController : MonoBehaviour
{
    static readonly int WindId = Shader.PropertyToID("_GraveyardWind");
    static readonly int WindTimeId = Shader.PropertyToID("_GraveyardWindTime");
    static readonly RaycastHit[] hits = new RaycastHit[16];

    [Tooltip("Wind blows along this object's forward (blue) axis.")]
    [SerializeField, Range(0f, 2f)] float baseStrength = 0.35f;
    [SerializeField, Range(0f, 2f)] float gustStrength = 0.75f;
    [Tooltip("How often gusts come and go.")]
    [SerializeField, Range(0.01f, 1f)] float gustFrequency = 0.13f;

    [Header("Sound")]
    [Tooltip("Steady wind that never stops.")]
    [SerializeField] AudioSource windAudio;
    [SerializeField, Range(0f, 1f)] float minVolume = 0.12f;
    [SerializeField, Range(0f, 1f)] float maxVolume = 0.5f;
    [Tooltip("Howling layer that swells with each gust.")]
    [SerializeField] AudioSource gustAudio;
    [SerializeField, Range(0f, 1f)] float gustVolume = 0.35f;
    [Tooltip("Loudness under a roof, as a fraction of outdoors.")]
    [SerializeField, Range(0f, 1f)] float indoorVolume = 0.4f;
    [Tooltip("Under a roof, sound above this frequency (Hz) is cut. Needs an AudioLowPassFilter next to the audio sources.")]
    [SerializeField] float indoorCutoff = 450f;

    const float OutdoorCutoff = 16000f;

    float windTime;
    AudioLowPassFilter muffle;
    Camera listener;

    /// <summary>0 between gusts, 1 at the peak of a gust.</summary>
    public static float Gust { get; private set; }

    /// <summary>1 when the player is under open sky, 0 under a roof, sliding between the two.</summary>
    public static float Openness { get; private set; } = 1f;

    /// <summary>Story scripts can quieten the night: 1 silences the wind and the crickets, 0 is normal.</summary>
    public static float Hush { get; set; }

    void OnEnable()
    {
        Hush = 0f;
        muffle = GetComponent<AudioLowPassFilter>();
        Openness = 1f;
    }

    void Update()
    {
        Gust = Mathf.SmoothStep(0f, 1f, Mathf.PerlinNoise(Time.time * gustFrequency, 3.7f));
        float strength = baseStrength + gustStrength * Gust;
        // Advancing our own clock keeps the waves smooth while the wind speed changes.
        windTime += Time.deltaTime * (0.6f + strength);

        Vector3 direction = transform.forward;
        direction.y = 0f;
        direction = direction.sqrMagnitude > 0.001f ? direction.normalized : Vector3.right;
        Shader.SetGlobalVector(WindId, new Vector4(direction.x, 0f, direction.z, strength));
        Shader.SetGlobalFloat(WindTimeId, windTime);

        if (Application.isPlaying)
            UpdateSound();
    }

    void UpdateSound()
    {
        if (listener == null)
            listener = Camera.main;
        if (listener != null)
            Openness = Mathf.MoveTowards(Openness, IsUnderRoof(listener.transform.position) ? 0f : 1f, Time.deltaTime / 1.2f);

        float loudness = Mathf.Lerp(indoorVolume, 1f, Openness) * (1f - Hush);
        if (windAudio != null)
        {
            windAudio.volume = Mathf.Lerp(minVolume, maxVolume, Gust) * loudness;
            windAudio.pitch = Mathf.Lerp(0.94f, 1.04f, Gust);
        }
        if (gustAudio != null)
        {
            gustAudio.volume = gustVolume * Gust * Gust * loudness;
            gustAudio.pitch = Mathf.Lerp(0.9f, 1.06f, Gust);
        }
        // Pitch is heard in ratios, so the cutoff slides in ratios too.
        if (muffle != null)
            muffle.cutoffFrequency = indoorCutoff * Mathf.Pow(OutdoorCutoff / indoorCutoff, Openness);
    }

    static bool IsUnderRoof(Vector3 ears)
    {
        int count = Physics.RaycastNonAlloc(ears, Vector3.up, hits, 30f, ~0, QueryTriggerInteraction.Ignore);
        for (int i = 0; i < count; i++)
        {
            string above = hits[i].collider.name;
            if (!above.StartsWith("Pine") && !above.StartsWith("DeadTree"))
                return true;
        }
        return false;
    }
}
