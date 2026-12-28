using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

/// <summary>The player's spoken lines. Each is heard once per game. Other things that want the player's attention, such as a new
/// objective, wait until IsTalking is false.</summary>
public class Dialogue : MonoBehaviour
{
    [Serializable]
    public struct Line
    {
        public AudioClip clip;
        [Tooltip("Seconds of quiet before it, for example for a gate to finish rattling.")]
        public float delay;
    }

    [Tooltip("In the order they are numbered. Remembered by the clip's name.")]
    [SerializeField] Line[] lines = {};
    [SerializeField] AudioSource voice;
    [Tooltip("Seconds of quiet after a line before anything else happens.")]
    [SerializeField] float pause = 0.4f;

    readonly Queue<Line> waiting = new Queue<Line>();

    /// <summary>True from the moment a line is asked for until just after it ends.</summary>
    public static bool IsTalking { get; private set; }

    void OnDisable()
    {
        waiting.Clear();
        IsTalking = false;
    }

    /// <summary>Says a line, after any that is still being said. Does nothing if it has been heard. Events in the Inspector can call this.</summary>
    /// <param name="number">Counted from 1, like the clips' names.</param>
    public void Say(int number)
    {
        if (number < 1 || number > lines.Length || lines[number - 1].clip == null)
        {
            Debug.LogWarning("There is no spoken line " + number + ".", this);
            return;
        }
        Line line = lines[number - 1];
        string id = "Said: " + line.clip.name;
        if (Story.Has(id))
            return;
        Story.Set(id);
        waiting.Enqueue(line);
        if (IsTalking)
            return;
        IsTalking = true;
        StartCoroutine(Talk());
    }

    IEnumerator Talk()
    {
        while (waiting.Count > 0)
        {
            Line line = waiting.Dequeue();
            yield return new WaitForSeconds(line.delay);
            voice.PlayOneShot(line.clip);
            // Game time, so it waits along with the sound while the game is paused.
            yield return new WaitForSeconds(line.clip.length + pause);
        }
        IsTalking = false;
    }

    // The editor keeps static values between runs, so clear it.
    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
    static void ClearStatics() => IsTalking = false;
}
