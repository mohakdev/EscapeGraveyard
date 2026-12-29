using System;
using UnityEngine;

/// <summary>A cutscene that runs by the clock. Show puts everything where it belongs at one moment, whatever was shown before, so any
/// moment can be looked at in the editor by dragging the slider in the Inspector.</summary>
public abstract class TimedScene : MonoBehaviour
{
    [Serializable]
    struct Sound
    {
        [Tooltip("When it starts, in seconds.")]
        public float at;
        public AudioClip clip;
        [Range(0f, 1f)] public float volume;
        [Tooltip("Where it comes from. Empty: from everywhere.")]
        public AudioSource from;
    }

    [Tooltip("Sounds that start at a set moment.")]
    [SerializeField] Sound[] sounds = {};

    AudioSource everywhere;

    /// <summary>How long it lasts, in seconds.</summary>
    public abstract float Length { get; }

    /// <summary>Puts the whole picture where it belongs at this moment. Must not depend on what was shown before, or make any sound.</summary>
    public abstract void Show(float time);

    /// <summary>Seconds since the scene began.</summary>
    public float Now { get; private set; }

    public bool IsPlaying { get; private set; }

    /// <summary>Runs once, when the last moment has been shown.</summary>
    public event Action Ended;

    /// <summary>Starts at this moment.</summary>
    public virtual void Play(float from = 0f)
    {
        Now = from;
        IsPlaying = true;
        Show(Now);
    }

    public virtual void Stop() => IsPlaying = false;

    /// <summary>The next moment to show. Scenes that follow a piece of music read it from there.</summary>
    protected virtual float Next(float now) => now + Time.deltaTime;

    /// <summary>For sounds that change all the time, such as an engine. Only runs while playing.</summary>
    protected virtual void Listen(float time) { }

    protected virtual void LateUpdate()
    {
        if (!IsPlaying)
            return;
        float before = Now;
        Now = Mathf.Min(Next(Now), Length);
        foreach (Sound sound in sounds)
            if (sound.at >= before && sound.at < Now && sound.clip != null)
                (sound.from != null ? sound.from : Everywhere()).PlayOneShot(sound.clip, sound.volume);
        Show(Now);
        Listen(Now);
        if (Now < Length)
            return;
        IsPlaying = false;
        Ended?.Invoke();
    }

    AudioSource Everywhere()
    {
        if (everywhere == null)
        {
            everywhere = gameObject.AddComponent<AudioSource>();
            everywhere.spatialBlend = 0f;
            everywhere.playOnAwake = false;
        }
        return everywhere;
    }

    /// <summary>0 before the first moment, 1 after the second, eased in between.</summary>
    protected static float Ease(float from, float to, float time) => Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(from, to, time));
}
