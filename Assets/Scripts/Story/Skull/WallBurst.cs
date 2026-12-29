using System;
using UnityEngine;

/// <summary>Something that bursts into pieces. The way of every piece through the air and along the floor is worked out beforehand, without
/// physics, so any moment can be shown, and it goes the same way every time.</summary>
[Serializable]
public class Burst
{
    [Tooltip("Its children are the pieces, each with its pivot in its own middle, placed where they sit while it is whole.")]
    [SerializeField] Transform pieces;
    [Tooltip("Where the blow comes from. Its blue arrow points the way most of them fly.")]
    [SerializeField] Transform blow;
    [Tooltip("Slowest and fastest, in metres a second. Those nearest the blow are the fastest.")]
    [SerializeField] Vector2 speed = new Vector2(3f, 7f);
    [Tooltip("How fast they also go up, in metres a second.")]
    [SerializeField] Vector2 lift = new Vector2(0.4f, 2.8f);
    [Tooltip("How far they fan out to either side, in degrees.")]
    [SerializeField] float fan = 24f;
    [Tooltip("Part of them that only drops where it was, and part that falls out backwards.")]
    [SerializeField, Range(0f, 1f)] float drops = 0.24f, backwards = 0.09f;
    [Tooltip("Seconds until the blow reaches a piece one metre away.")]
    [SerializeField] float travel = 0.045f;
    [SerializeField] int seed = 1;

    [Header("The room")]
    [Tooltip("Height of the floor they fly over, and of the one behind them.")]
    [SerializeField] float floorAhead = -4.4f, floorBehind = -6f;
    [Tooltip("Lets them land on steps and furniture as well, wherever there is a collider.")]
    [SerializeField] bool feelFloor = true;
    [Tooltip("They stay this far to either side of the blow, and this far in front of it, in metres.")]
    [SerializeField] Vector2 room = new Vector2(4.2f, 5.6f);

    [Header("Keep clear")]
    [Tooltip("Where the player's eyes are. Pieces pass close by, but never through them.")]
    [SerializeField] Transform eyes;
    [SerializeField] float eyesRadius = 0.75f;
    [Tooltip("The way out: nothing comes to rest between these two.")]
    [SerializeField] Transform wayFrom, wayTo;
    [SerializeField] float wayRadius = 0.6f;

    const float Gravity = 9.81f, SlideTime = 0.4f;

    static readonly RaycastHit[] hits = new RaycastHit[16];

    // One piece: the first arc, a small bounce, and a slide.
    [Serializable]
    struct Flight
    {
        public Pose home, rest;
        public Vector3 speed, bounce, first, second, axis;
        public float leaves, lands, settles, turns, size;

        public Pose At(float time)
        {
            float t = time - leaves;
            if (t <= 0f)
                return home;
            Vector3 place;
            if (t < lands)
                place = home.position + speed * t + Vector3.down * (0.5f * Gravity * t * t);
            else if (t < settles)
                place = first + bounce * (t - lands) + Vector3.down * (0.5f * Gravity * (t - lands) * (t - lands));
            else
                place = Vector3.Lerp(second, rest.position, Slowing((t - settles) / SlideTime));
            // Whole turns on the way, so that it still ends up lying flat.
            float turned = t < lands ? 0.8f * t / lands : 0.8f + 0.2f * Slowing((t - lands) / (settles - lands + SlideTime * 0.5f));
            return new Pose(place, Quaternion.AngleAxis(360f * turns * turned, axis) * Quaternion.Slerp(home.rotation, rest.rotation, Mathf.SmoothStep(0f, 1f, turned)));
        }

        static float Slowing(float k) => 1f - (1f - Mathf.Clamp01(k)) * (1f - Mathf.Clamp01(k));
    }

    Pose[] homes;
    Flight[] flights;

    /// <summary>The parent of the pieces, to switch them on and off.</summary>
    public Transform Pieces => pieces;

    /// <summary>Puts every piece where it is this many seconds after the blow. Before it they are all in their places.</summary>
    /// <param name="strain">0 to 1: how hard it is being pushed at beforehand. The pieces tremble and give way a little.</param>
    public void Show(float seconds, float strain = 0f)
    {
        if (pieces == null || blow == null)
            return;
        // In the editor its settings may have changed since.
        if (flights == null || flights.Length != pieces.childCount || !Application.isPlaying)
            Prepare();
        for (int i = 0; i < flights.Length; i++)
        {
            Pose at = flights[i].At(seconds);
            if (seconds < 0f && strain > 0f)
            {
                float near = 1f / (1f + (at.position - blow.position).sqrMagnitude * 2f), t = seconds * 31f;
                at.position += blow.forward * (0.05f * strain * strain * near)
                    + new Vector3(Shiver(t, i), Shiver(t, i + 40.3f), Shiver(t, i + 80.7f)) * (0.006f * strain);
            }
            pieces.GetChild(i).SetPositionAndRotation(at.position, at.rotation);
        }
    }

    /// <summary>Forgets where the pieces belong. For the editor, after they have been put back or moved.</summary>
    public void Forget() => homes = null;

    static float Shiver(float t, float seed) => Mathf.PerlinNoise(t, seed) * 2f - 1f;

    void Prepare()
    {
        int count = pieces.childCount;
        if (homes == null || homes.Length != count)
        {
            homes = new Pose[count];
            for (int i = 0; i < count; i++)
                homes[i] = new Pose(pieces.GetChild(i).position, pieces.GetChild(i).rotation);
        }
        flights = new Flight[count];
        for (int i = 0; i < count; i++)
        {
            const int Tries = 40;
            for (int attempt = 0; attempt <= Tries; attempt++)
            {
                // If nothing else will do, it only drops.
                flights[i] = Throw(i, attempt, attempt == Tries, 0f, 0);
                if (!IsClear(flights[i]))
                    continue;
                int under = Under(i, out float height);
                if (under > 0)
                    flights[i] = Throw(i, attempt, attempt == Tries, height, under);
                break;
            }
        }
    }

    // How many pieces lie where this one ends up, and how high they are.
    int Under(int index, out float height)
    {
        int count = 0;
        height = 0f;
        for (int i = 0; i < index; i++)
        {
            Vector3 gap = flights[i].rest.position - flights[index].rest.position;
            if (new Vector2(gap.x, gap.z).magnitude > (flights[i].size + flights[index].size) * 0.5f || Mathf.Abs(gap.y) > 0.5f)
                continue;
            count++;
            height += 0.045f;
        }
        height = Mathf.Min(height, 0.22f);
        return count;
    }

    Flight Throw(int index, int attempt, bool onlyDrops, float raised, int under)
    {
        var dice = new System.Random(seed * 7919 + index * 10473 + attempt * 131);
        float Roll(float from, float to) => Mathf.Lerp(from, to, (float)dice.NextDouble());

        Transform piece = pieces.GetChild(index);
        Pose home = homes[index];
        Vector3 ahead = blow.forward, right = blow.right, offset = home.position - blow.position;
        float side = Vector3.Dot(offset, right), away = Vector3.ProjectOnPlane(offset, ahead).magnitude;
        Vector3 size = Size(piece);
        int thin = size.x <= size.y && size.x <= size.z ? 0 : size.y <= size.z ? 1 : 2;
        float half = size[thin] * 0.5f;
        size[thin] = 0f;

        float kind = Roll(0f, 1f);
        Vector3 speed;
        if (onlyDrops || kind < drops)
            speed = ahead * Roll(0.25f, 1.1f) + right * Roll(-0.3f, 0.3f) + Vector3.up * Roll(-0.2f, 0.3f);
        else if (kind < drops + backwards)
            speed = -ahead * Roll(0.8f, 2f) + right * Roll(-0.4f, 0.4f) + Vector3.up * Roll(0.1f, 0.8f);
        else
        {
            float strength = Mathf.Lerp(this.speed.y, this.speed.x, Mathf.Clamp01(away / 3.5f + Roll(-0.25f, 0.25f)));
            float turn = Mathf.Clamp(side * 7f, -fan, fan) * Roll(0f, 1f) + Roll(-fan, fan) * 0.6f;
            speed = Quaternion.AngleAxis(turn, Vector3.up) * ahead * strength + Vector3.up * Roll(lift.x, lift.y);
        }

        var flight = new Flight { home = home, size = size.magnitude * 0.5f, leaves = away * travel + Roll(0f, 0.05f) };
        // Where it lands depends on the floor, and the floor on where it lands: twice is near enough.
        float floor = Vector3.Dot(speed, ahead) > 0f ? floorAhead : floorBehind, floorAfter = floor;
        Vector3 flat = Vector3.ProjectOnPlane(speed, Vector3.up);
        for (int pass = 0; pass < 3; pass++)
        {
            float ground = floor + half + raised;
            flight.lands = Falling(speed.y, home.position.y - ground);
            float up = Mathf.Min(0.24f * (Gravity * flight.lands - speed.y), 1.5f);
            Vector3 on = flat * 0.42f;
            // It can drop off a step or a bed, but not climb one.
            if (floorAfter > floor + 0.03f)
            {
                on = Vector3.zero;
                floorAfter = floor;
            }
            float hop = Falling(up, floor - floorAfter);
            flight.settles = flight.lands + hop;
            flight.bounce = on + Vector3.up * up;
            flight.first = home.position + flat * flight.lands;
            flight.first.y = ground;
            flight.second = flight.first + on * hop;
            flight.second.y = floorAfter + half + raised;
            flight.rest.position = flight.second + on * (0.55f * SlideTime * 0.5f);

            // Held inside the room.
            Vector3 gone = flight.rest.position - home.position;
            float sideways = Vector3.Dot(gone, right), forwards = Vector3.Dot(gone, ahead), front = Vector3.Dot(offset, ahead);
            float limit = room.x - flight.size * 0.6f;
            if (Mathf.Abs(side + sideways) > limit && Mathf.Abs(sideways) > 0.01f)
                flat -= right * (Vector3.Dot(flat, right) * (1f - (Mathf.Clamp(side + sideways, -limit, limit) - side) / sideways));
            float depth = room.y - flight.size * 0.6f;
            if (front + forwards > depth && forwards > 0.01f)
                flat *= Mathf.Max(0f, depth - front) / forwards;
            if (pass == 2)
                break;
            floor = Floor(flight.first, floor);
            floorAfter = Floor(flight.rest.position, floor);
        }
        flight.speed = flat + Vector3.up * speed.y;

        // It ends up on its flattest side, turned at random, and tilted if it lies on others.
        Vector3 axis = Vector3.zero;
        axis[thin] = 1f;
        Vector3 face = home.rotation * axis;
        Quaternion flatten = Quaternion.FromToRotation(face, face.y < 0f ? Vector3.down : Vector3.up);
        Vector3 lean = Quaternion.AngleAxis(Roll(0f, 360f), Vector3.up) * Vector3.right;
        flight.rest.rotation = Quaternion.AngleAxis(Roll(0.5f, 2.5f) + Mathf.Min(under * 5f, 16f), lean) * Quaternion.AngleAxis(Roll(-75f, 75f), Vector3.up) * flatten * home.rotation;
        float fast = flat.magnitude;
        flight.axis = (Vector3.Cross(Vector3.up, fast > 0.01f ? flat / fast : ahead) + new Vector3(Roll(-0.5f, 0.5f), Roll(-0.5f, 0.5f), Roll(-0.5f, 0.5f))).normalized;
        flight.turns = fast < 1.4f ? 0f : Mathf.Clamp(Mathf.Round(fast * flight.lands / Mathf.Max(3f * flight.size, 0.5f) + Roll(-0.5f, 0.5f)), 0f, 3f);
        return flight;
    }

    // Seconds until something that starts this fast upwards has come down this far.
    static float Falling(float up, float height)
    {
        float under = up * up + 2f * Gravity * height;
        return Mathf.Max(0.05f, (up + Mathf.Sqrt(Mathf.Max(0f, under))) / Gravity);
    }

    static Vector3 Size(Transform piece)
    {
        Vector3 size = piece.TryGetComponent(out MeshFilter filter) && filter.sharedMesh != null ? filter.sharedMesh.bounds.size : Vector3.one * 0.3f;
        Vector3 scale = piece.lossyScale;
        return new Vector3(size.x * Mathf.Abs(scale.x), size.y * Mathf.Abs(scale.y), size.z * Mathf.Abs(scale.z));
    }

    // The highest thing under this spot that isn't the player.
    float Floor(Vector3 spot, float otherwise)
    {
        if (!feelFloor)
            return Vector3.Dot(spot - blow.position, blow.forward) > 0f ? floorAhead : floorBehind;
        float top = Mathf.Max(floorAhead, floorBehind) + 1.3f, best = float.MinValue;
        int count = Physics.RaycastNonAlloc(new Vector3(spot.x, top, spot.z), Vector3.down, hits, top - Mathf.Min(floorAhead, floorBehind) + 0.3f, ~0, QueryTriggerInteraction.Ignore);
        for (int i = 0; i < count; i++)
            if (!(hits[i].collider is CharacterController) && !hits[i].collider.transform.IsChildOf(pieces))
                best = Mathf.Max(best, hits[i].point.y);
        return best > float.MinValue ? best : otherwise;
    }

    bool IsClear(Flight flight)
    {
        if (wayFrom != null && wayTo != null && ToLine(flight.rest.position, wayFrom.position, wayTo.position) < wayRadius + flight.size)
            return false;
        if (eyes == null)
            return true;
        for (float t = 0f; t < flight.settles + SlideTime; t += 0.03f)
            if (Vector3.Distance(flight.At(flight.leaves + t).position, eyes.position) < eyesRadius + flight.size * 0.6f)
                return false;
        return true;
    }

    // Along the floor.
    static float ToLine(Vector3 point, Vector3 from, Vector3 to)
    {
        point.y = from.y = to.y = 0f;
        Vector3 along = to - from;
        float k = along.sqrMagnitude > 0f ? Mathf.Clamp01(Vector3.Dot(point - from, along) / along.sqrMagnitude) : 0f;
        return Vector3.Distance(point, from + along * k);
    }

    /// <summary>Shows a puff of dust this long after it was thrown up. It runs by itself in the game; in the editor it is worked out anew.</summary>
    public static void Puff(ParticleSystem dust, float seconds)
    {
        if (dust == null)
            return;
        if (!Application.isPlaying)
        {
            if (seconds >= 0f && seconds < 20f)
                dust.Simulate(seconds, true, true);
            else
                dust.Stop(true, ParticleSystemStopBehavior.StopEmittingAndClear);
        }
        else if (seconds >= 0f && seconds < 0.25f && !dust.isPlaying)
            dust.Play(true);
    }

    public void DrawGizmos()
    {
        if (blow != null)
        {
            Gizmos.color = new Color(1f, 0.5f, 0.2f);
            Gizmos.DrawWireSphere(blow.position, 0.15f);
            Gizmos.DrawRay(blow.position, blow.forward * 1.5f);
        }
        Gizmos.color = new Color(0.3f, 0.9f, 1f);
        if (eyes != null)
            Gizmos.DrawWireSphere(eyes.position, eyesRadius);
        if (wayFrom == null || wayTo == null)
            return;
        Gizmos.DrawLine(wayFrom.position, wayTo.position);
        Gizmos.DrawWireSphere(wayFrom.position, wayRadius);
        Gizmos.DrawWireSphere(wayTo.position, wayRadius);
    }
}

/// <summary>The false wall in the hidden room, and how it bursts. Whoever runs the scene says which moment to show.</summary>
public class WallBurst : MonoBehaviour
{
    [Tooltip("The wall until then.")]
    [SerializeField] GameObject whole;
    [Tooltip("The broken edge that stays round the hole. On from the burst.")]
    [SerializeField] GameObject frame;
    [Tooltip("What hangs on the wall and goes with it, such as the map.")]
    [SerializeField] GameObject[] goesWithIt = {};
    [Tooltip("Optional. Shown in a saved game in place of the pieces. Without it they lie where they fell.")]
    [SerializeField] GameObject rubble;
    [SerializeField] Burst burst = new Burst();
    [Tooltip("Play On Awake off.")]
    [SerializeField] ParticleSystem[] dust = {};

    bool loose;

    /// <summary>How the pieces fly.</summary>
    public Burst Pieces => burst;

    /// <summary>Everything this moves or switches.</summary>
    public GameObject[] Parts
    {
        get
        {
            var parts = new System.Collections.Generic.List<GameObject>(goesWithIt) { whole, frame, rubble };
            if (burst.Pieces != null)
                parts.Add(burst.Pieces.gameObject);
            foreach (ParticleSystem puff in dust)
                if (puff != null)
                    parts.Add(puff.gameObject);
            return parts.ToArray();
        }
    }

    /// <summary>Puts everything where it is this many seconds after the burst. Below 0 the wall is whole.</summary>
    public void Show(float seconds)
    {
        bool gone = seconds >= 0f;
        Switch(whole, !gone);
        Switch(frame, gone);
        Switch(rubble, false);
        foreach (GameObject thing in goesWithIt)
            Switch(thing, !gone);
        if (burst.Pieces != null)
            Switch(burst.Pieces.gameObject, gone);
        if (gone)
        {
            if (!loose && Application.isPlaying && burst.Pieces != null)
            {
                // Walking over them would jolt the player, and they never lie where anyone has to walk.
                loose = true;
                foreach (Collider solid in burst.Pieces.GetComponentsInChildren<Collider>())
                    solid.enabled = false;
            }
            burst.Show(seconds);
        }
        foreach (ParticleSystem puff in dust)
            Burst.Puff(puff, seconds);
    }

    /// <summary>The wall is down and everything has come to rest.</summary>
    /// <param name="atOnce">For a saved game: nobody saw it happen, so the rubble may stand in for the pieces.</param>
    public void Finish(bool atOnce)
    {
        Show(60f);
        if (!atOnce || rubble == null)
            return;
        rubble.SetActive(true);
        if (burst.Pieces != null)
            burst.Pieces.gameObject.SetActive(false);
    }

    static void Switch(GameObject thing, bool on)
    {
        if (thing != null && thing.activeSelf != on)
            thing.SetActive(on);
    }

    void OnDrawGizmosSelected() => burst.DrawGizmos();
}
