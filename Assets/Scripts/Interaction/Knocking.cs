using System.Collections;
using UnityEngine;

/// <summary>Knocks in threes from wherever this object is, faster and louder each time it is told to.</summary>
[RequireComponent(typeof(AudioSource))]
public class Knocking : MonoBehaviour
{
    [SerializeField] AudioClip knock;
    [Tooltip("Seconds between groups of three at first.")]
    [SerializeField] float pause = 3.2f;
    [Tooltip("Seconds between the knocks in a group at first.")]
    [SerializeField] float gap = 0.42f;
    [Tooltip("What each Faster multiplies both by.")]
    [SerializeField, Range(0.3f, 1f)] float quicken = 0.72f;
    [Tooltip("Loudness at first. Goes up to 1.")]
    [SerializeField, Range(0f, 1f)] float volume = 0.45f;

    // Any quicker and the knocks run together.
    const float ShortestPause = 0.45f, ShortestGap = 0.2f;

    AudioSource source;
    Coroutine running;
    float currentPause, currentGap, currentVolume;

    /// <summary>True from Begin to Stop.</summary>
    public bool IsKnocking => running != null;

    void Awake() => source = GetComponent<AudioSource>();

    void OnDisable() => running = null;

    /// <summary>Starts, if it hasn't already.</summary>
    public void Begin()
    {
        if (running != null)
            return;
        currentPause = pause;
        currentGap = gap;
        currentVolume = volume;
        running = StartCoroutine(Run());
    }

    public void Faster()
    {
        currentPause = Mathf.Max(currentPause * quicken, ShortestPause);
        currentGap = Mathf.Max(currentGap * quicken, ShortestGap);
        currentVolume = Mathf.Min(currentVolume + 0.12f, 1f);
    }

    /// <summary>Silence at once, even halfway through a knock.</summary>
    public void Stop()
    {
        if (running != null)
            StopCoroutine(running);
        running = null;
        source.Stop();
    }

    IEnumerator Run()
    {
        yield return new WaitForSeconds(0.9f);
        while (true)
        {
            for (int i = 0; i < 3; i++)
            {
                source.pitch = Random.Range(0.94f, 1.05f);
                source.PlayOneShot(knock, currentVolume * Random.Range(0.85f, 1f));
                yield return new WaitForSeconds(currentGap);
            }
            // Counted out rather than waited for, so a wrong try speeds it up straight away.
            for (float t = 0f; t < currentPause; t += Time.deltaTime)
                yield return null;
        }
    }
}
