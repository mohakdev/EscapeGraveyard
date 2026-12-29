using UnityEngine;

/// <summary>A star of blood that draws itself, stroke by stroke. The one in the hidden room is drawn by its cutscene. Those in the graveyard
/// draw themselves as the player comes by, from the release on. Goes on a quad with the shader Graveyard/Blood Sigil.</summary>
[RequireComponent(typeof(Renderer))]
public class BloodSigil : MonoBehaviour
{
    static readonly int DrawnId = Shader.PropertyToID("_Drawn");
    static readonly int WetId = Shader.PropertyToID("_Wet");
    static readonly int GlowId = Shader.PropertyToID("_Glow");

    [Header("In the graveyard")]
    [Tooltip("On for those that draw themselves. Off leaves it to a cutscene.")]
    [SerializeField] bool drawsItself;
    [SerializeField] Chapter from = Chapter.Release;
    [Tooltip("It starts when the player first comes this near, in metres.")]
    [SerializeField] float range = 9f;
    [Tooltip("Seconds until it is whole.")]
    [SerializeField] float drawTime = 2.6f;
    [Tooltip("How brightly it burns once it is whole. It flares above this for a moment.")]
    [SerializeField] float burning = 1.4f;
    [Tooltip("Optional. Plays once as it is drawn.")]
    [SerializeField] AudioSource sound;

    Renderer picture;
    MaterialPropertyBlock block;
    Transform eyes;
    float drawn, wet = 1f, glow, since = -1f;

    /// <summary>How much of it is there: 0 nothing, 1 all of it.</summary>
    public float Drawn
    {
        get => drawn;
        set { drawn = Mathf.Clamp01(value); Apply(); }
    }

    /// <summary>1 fresh, 0 dried.</summary>
    public float Wet
    {
        get => wet;
        set { wet = Mathf.Clamp01(value); Apply(); }
    }

    /// <summary>Light of its own. 0 is only blood.</summary>
    public float Glow
    {
        get => glow;
        set { glow = Mathf.Max(0f, value); Apply(); }
    }

    /// <summary>All three at once.</summary>
    public void Set(float drawn, float wet, float glow)
    {
        this.drawn = Mathf.Clamp01(drawn);
        this.wet = Mathf.Clamp01(wet);
        this.glow = Mathf.Max(0f, glow);
        Apply();
    }

    void Awake() => Apply();

    void Apply()
    {
        if (picture == null)
            picture = GetComponent<Renderer>();
        picture.enabled = drawn > 0f;
        if (drawn <= 0f)
            return;
        block ??= new MaterialPropertyBlock();
        block.SetFloat(DrawnId, drawn);
        block.SetFloat(WetId, wet);
        block.SetFloat(GlowId, glow);
        picture.SetPropertyBlock(block);
    }

    void Update()
    {
        if (!drawsItself || Story.Chapter < from)
            return;
        if (since < 0f)
        {
            if (eyes == null && Camera.main != null)
                eyes = Camera.main.transform;
            if (eyes == null || (eyes.position - transform.position).sqrMagnitude > range * range)
                return;
            since = 0f;
            if (sound != null)
                sound.Play();
        }
        since += Time.deltaTime;
        float part = Mathf.Clamp01(since / Mathf.Max(drawTime, 0.01f));
        // Quick at first. It catches fire behind the last stroke, flares, and goes on smouldering.
        float lit = Mathf.Clamp01((part - 0.55f) / 0.45f), after = Mathf.Max(0f, since - drawTime);
        float flare = lit * lit * (1f + 1.2f * Mathf.Exp(-after * 1.8f)) * (0.88f + 0.12f * Mathf.PerlinNoise(Time.time * 5f, transform.position.x));
        Set(1f - (1f - part) * (1f - part), Mathf.Lerp(1f, 0.4f, after / 12f), burning * flare);
    }

    void OnDrawGizmosSelected()
    {
        if (!drawsItself)
            return;
        Gizmos.color = new Color(1f, 0.15f, 0.1f);
        Gizmos.DrawWireSphere(transform.position, range);
    }
}
