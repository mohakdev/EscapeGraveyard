using UnityEngine;

/// <summary>Somebody knocks on a door from outside, and the door shows it: it jumps in its frame as hard as the sound is loud.</summary>
[DefaultExecutionOrder(5)]
public class DoorKnocks : MonoBehaviour
{
    [SerializeField] AudioSource source;
    [Tooltip("From polite to furious.")]
    [SerializeField] AudioClip[] knocks = {};
    [Tooltip("How far the door jumps for each of them, 0 to 1.")]
    [SerializeField] float[] force = {};
    [SerializeField] Transform door;
    [Tooltip("The most the door turns on its hinges, in degrees, and is knocked in, in metres.")]
    [SerializeField] float turn = 0.55f, give = 0.006f;
    [Tooltip("Optional: dust from the frame at the hardest blows.")]
    [SerializeField] ParticleSystem dust;

    Loudness[] loudness;
    Vector3 position;
    Quaternion rotation;
    int current;
    float hit, dustAt;
    bool moved;

    void Awake()
    {
        loudness = new Loudness[knocks.Length];
        for (int i = 0; i < knocks.Length; i++)
            loudness[i] = new Loudness(knocks[i]);
        position = door.localPosition;
        rotation = door.localRotation;
    }

    /// <summary>How hard the door is being hit right now, 0 to 1.</summary>
    public float Hit => hit;

    /// <summary>Knocks once through. Returns how long that takes, in seconds.</summary>
    public float Knock(int number)
    {
        current = number;
        source.clip = knocks[number];
        source.Play();
        return source.clip.length;
    }

    /// <summary>Silence at once, even halfway through.</summary>
    public void Stop()
    {
        source.Stop();
        hit = 0f;
        Rest();
    }

    void LateUpdate()
    {
        float now = source.isPlaying ? loudness[current].At(source.time) * force[current] : 0f;
        // Hit in an instant, still again in a tenth of a second.
        hit = Mathf.Max(now, Mathf.MoveTowards(hit, 0f, Time.deltaTime * 9f));
        if (hit < 0.01f)
        {
            Rest();
            return;
        }
        moved = true;
        float shiver = Mathf.Sin(Time.time * 97f);
        door.localRotation = rotation * Quaternion.Euler(0f, turn * hit * (0.65f + 0.35f * shiver), 0f);
        door.localPosition = position + rotation * new Vector3(0f, 0.0015f * shiver * hit, -give * hit);
        if (dust != null && hit > 0.75f && Time.time > dustAt)
        {
            dustAt = Time.time + 0.15f;
            dust.Emit(Random.Range(5, 12));
        }
    }

    // Once only, so that the door is free to be opened afterwards.
    void Rest()
    {
        if (!moved)
            return;
        moved = false;
        door.localPosition = position;
        door.localRotation = rotation;
    }
}
