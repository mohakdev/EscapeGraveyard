using UnityEngine;

/// <summary>Crickets hidden in the grass around the player. Each sings from one spot for a while, falls silent when the
/// player comes close, and moves on once it is left behind.</summary>
public class CricketChorus : MonoBehaviour
{
    [SerializeField] AudioClip[] songs;
    [SerializeField, Range(1, 12)] int crickets = 6;
    [SerializeField, Range(0f, 1f)] float volume = 0.22f;
    [Tooltip("How far from the player a cricket settles (nearest, furthest), in metres.")]
    [SerializeField] Vector2 distance = new Vector2(7f, 20f);
    [Tooltip("A cricket goes quiet when the player is closer than this.")]
    [SerializeField] float hushDistance = 4.5f;
    [Tooltip("Seconds a cricket sings before resting (shortest, longest).")]
    [SerializeField] Vector2 singTime = new Vector2(14f, 40f);
    [Tooltip("Seconds of rest between songs, and after being disturbed (shortest, longest).")]
    [SerializeField] Vector2 restTime = new Vector2(4f, 16f);

    const float HearingRange = 30f;

    class Cricket
    {
        public AudioSource source;
        public float loudness, changeAt;
        public bool singing, placed;
    }

    Cricket[] chorus;
    Transform player;

    void Start()
    {
        var playerObject = GameObject.FindGameObjectWithTag("Player");
        if (playerObject == null || songs == null || songs.Length == 0)
        {
            enabled = false;
            return;
        }
        player = playerObject.transform;
        chorus = new Cricket[crickets];
        for (int i = 0; i < crickets; i++)
        {
            var source = new GameObject("Cricket " + (i + 1)).AddComponent<AudioSource>();
            source.transform.SetParent(transform);
            source.clip = songs[i % songs.Length];
            source.loop = true;
            source.playOnAwake = false;
            source.volume = 0f;
            source.spatialBlend = 1f;
            source.dopplerLevel = 0f;
            source.rolloffMode = AudioRolloffMode.Linear;
            source.minDistance = 2f;
            source.maxDistance = HearingRange;
            chorus[i] = new Cricket { source = source, changeAt = Time.time + Random.Range(0f, 6f) };
        }
    }

    void Update()
    {
        // Crickets quieten in strong gusts and can't be heard from inside a building.
        float weather = volume * Mathf.Lerp(1f, 0.45f, WindController.Gust) * WindController.Openness * (1f - WindController.Hush);
        foreach (Cricket cricket in chorus)
        {
            float away = cricket.placed ? Vector3.Distance(cricket.source.transform.position, player.position) : float.MaxValue;
            if (cricket.singing && away < hushDistance)
                Rest(cricket);
            else if (cricket.singing && away > HearingRange)
            {
                // Left behind: start again somewhere nearer.
                cricket.singing = false;
                cricket.changeAt = Time.time + Random.Range(0.5f, 4f);
            }
            else if (Time.time >= cricket.changeAt)
            {
                if (cricket.singing)
                    Rest(cricket);
                else if (away > hushDistance * 1.3f)
                    Sing(cricket, away);
            }

            // Silence falls at once; the song creeps back slowly.
            cricket.loudness = Mathf.MoveTowards(cricket.loudness, cricket.singing ? 1f : 0f, Time.deltaTime * (cricket.singing ? 0.5f : 6f));
            cricket.source.volume = cricket.loudness * weather;
            if (cricket.loudness <= 0f && cricket.source.isPlaying)
                cricket.source.Stop();
        }
    }

    void Rest(Cricket cricket)
    {
        cricket.singing = false;
        cricket.changeAt = Time.time + Random.Range(restTime.x, restTime.y);
    }

    void Sing(Cricket cricket, float away)
    {
        // Stay put while still within earshot; otherwise settle somewhere near the player.
        if (away > distance.y * 1.2f && !(cricket.placed = TrySettle(cricket.source.transform)))
        {
            cricket.changeAt = Time.time + 1f;
            return;
        }
        cricket.singing = true;
        cricket.changeAt = Time.time + Random.Range(singTime.x, singTime.y);
        cricket.source.pitch = Random.Range(0.94f, 1.06f);
        cricket.source.time = Random.Range(0f, cricket.source.clip.length * 0.95f);
        cricket.source.Play();
    }

    bool TrySettle(Transform cricket)
    {
        for (int attempt = 0; attempt < 8; attempt++)
        {
            float angle = Random.Range(0f, Mathf.PI * 2f), radius = Random.Range(distance.x, distance.y);
            var above = new Vector3(player.position.x + Mathf.Cos(angle) * radius, 20f, player.position.z + Mathf.Sin(angle) * radius);
            if (Physics.Raycast(above, Vector3.down, out RaycastHit hit, 30f, ~0, QueryTriggerInteraction.Ignore) && hit.collider.name.StartsWith("Ground"))
            {
                cricket.position = hit.point + Vector3.up * 0.1f;
                return true;
            }
        }
        return false;
    }
}
