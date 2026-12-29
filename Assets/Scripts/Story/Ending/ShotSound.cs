using UnityEngine;

/// <summary>The sound of the place in one picture of the credits, such as rain or steam. Fades in and out with the picture.</summary>
[RequireComponent(typeof(AudioSource))]
public class ShotSound : ShotPart
{
    [SerializeField, Range(0f, 1f)] float volume = 0.5f;
    [Tooltip("When it starts and when it has gone, in seconds from the start of the picture.")]
    [SerializeField] Vector2 time = new Vector2(0f, 10f);
    [Tooltip("Seconds to fade in, seconds to fade out.")]
    [SerializeField] Vector2 fade = new Vector2(0.05f, 0.05f);

    AudioSource source;

    public override void Show(float now)
    {
        if (!Application.isPlaying)
            return;
        if (source == null)
            source = GetComponent<AudioSource>();
        float level = Mathf.Clamp01((now - time.x) / Mathf.Max(fade.x, 0.001f)) * Mathf.Clamp01((time.y - now) / Mathf.Max(fade.y, 0.001f));
        source.volume = volume * level;
        if (level > 0f && !source.isPlaying && !AudioListener.pause)
            source.Play();
    }
}
