using System.Collections;
using UnityEngine;
using UnityEngine.AI;

/// <summary>He comes for the player. From the release until the escape takes over at the main gate he waits for them outside the church, dead still,
/// and then he glides after them, always nearer than he should be. Somebody who runs the right way just gets there. Anybody else is caught,
/// and starts again in the hidden room. Goes on an empty object.</summary>
public class Hunt : MonoBehaviour
{
    enum State { Before, Lurking, Waiting, Coming, Catching, Leaving, Over }

    [Header("Who and where")]
    [Tooltip("One of his own, not the one in the cell. Off until he is needed.")]
    [SerializeField] HoodedFigure figure;
    [Tooltip("Everywhere he can go. Made by Unholy Grave > Work out the devil's ways, after anything solid has been moved.")]
    [SerializeField] NavMeshData ways;
    [Tooltip("Things that are solid in the scene but will be gone by then, such as the earth in the grave. His ways are worked out without them.")]
    [SerializeField] GameObject[] goneByThen = {};
    [SerializeField] Escape escape;
    [Tooltip("Where the player has to get to.")]
    [SerializeField] Transform gate;

    [Header("The player")]
    [SerializeField] FirstPersonController player;
    [SerializeField] PlayerInteractor interactor;
    [SerializeField] PlayerHands arms;
    [SerializeField] PlayerFear fear;
    [Tooltip("The torch.")]
    [SerializeField] Light torch;

    [Header("How it begins")]
    [Tooltip("A box round the church and everything under it, sized by its scale. He shows himself as the player steps out of it.")]
    [SerializeField] Transform church;
    [Tooltip("Where he may stand and wait. The best one for where the player comes out is chosen.")]
    [SerializeField] Transform[] waitsAt = {};
    [Tooltip("How far from the player he waits, in metres.")]
    [SerializeField] Vector2 waitRange = new Vector2(22f, 32f);
    [Tooltip("He comes once they have looked at him for this long, or after the second number of seconds whether they have or not.")]
    [SerializeField] Vector2 waitTime = new Vector2(0.6f, 4f);
    [Tooltip("Or as soon as they are this near, in metres.")]
    [SerializeField] float waitDistance = 14f;
    [Tooltip("Seconds in the church until he comes in after them, and where from: outside its front door.")]
    [SerializeField] float patience = 22f;
    [SerializeField] Transform entersAt;

    [Header("How he comes")]
    [Tooltip("Metres a second, over the metres between them. The player walks at 4 and sprints at 7.")]
    [SerializeField] AnimationCurve speed = new AnimationCurve(
        new Keyframe(2f, 5.4f, 0f, 0.1f), new Keyframe(5f, 5.7f, 0.1f, 0.14f), new Keyframe(10f, 6.4f, 0.14f, 0.2f), new Keyframe(18f, 8f, 0.2f, 0f));
    [Tooltip("Nobody can lead him round a tomb for ever: after this many seconds he gets faster, by this many metres a second every second.")]
    [SerializeField] Vector2 impatience = new Vector2(40f, 0.04f);
    [Tooltip("While nobody sees him he may be further on than he should be: seconds unseen, metres at most, and never nearer to them than this.")]
    [SerializeField] float unseenFor = 1.2f, leap = 3f, leapNearest = 12f;
    [Tooltip("Only while he is further away than this, in metres.")]
    [SerializeField] float leapFrom = 15f;
    [Tooltip("While the player reads he comes no nearer than this, and waits.")]
    [SerializeField] float readingDistance = 4f;
    [Tooltip("How near he has to be to catch them, in metres along the ground, and how far above or below him they may be.")]
    [SerializeField] float catchDistance = 1.25f, catchHeight = 2f;

    [Header("What it does to the night")]
    [Tooltip("Lamps and candles that gutter as he goes by.")]
    [SerializeField] FlickerLight[] lamps = {};
    [SerializeField] float lampDistance = 7f;
    [SerializeField] float torchDistance = 6f;
    [Tooltip("Crows nearer to him than this fly off, in metres.")]
    [SerializeField] float crowDistance = 25f;

    [Header("Caught")]
    [Tooltip("His hand, a child of the camera. Blend shapes Close and Spread. Off until then.")]
    [SerializeField] SkinnedMeshRenderer palm;
    [Tooltip("Children of the camera: out of view, and over the eyes.")]
    [SerializeField] Transform palmBelow, palmOver;
    [Tooltip("How near his hood comes to their eyes, in metres.")]
    [SerializeField] float faceToFace = 0.55f;
    [Tooltip("Seconds until they look at him, until the hand is on their face, and until it is over. The last two are those in the sound.")]
    [SerializeField] float turnTime = 0.35f, handAt = 0.55f, snapAt = 1.15f;
    [SerializeField] AudioClip grab;

    [Header("Sound")]
    [Tooltip("Loops. These two go with him, so each needs an object of its own.")]
    [SerializeField] AudioSource drone;
    [SerializeField] AudioSource chains;
    [Tooltip("Loops, in the player's ears: he is near.")]
    [SerializeField] AudioSource near;
    [SerializeField] AudioSource effects;
    [SerializeField, Range(0f, 1f)] float droneVolume = 0.9f, chainsVolume = 0.7f, nearVolume = 0.8f;

    const float ThinkEvery = 0.2f, TrailStep = 0.4f;

    static readonly RaycastHit[] hits = new RaycastHit[16];

    CharacterController body;
    Camera view;
    Transform eyes;
    NavMeshDataInstance instance;
    NavMeshPath path;
    readonly Vector3[] corners = new Vector3[256];
    int cornerCount, nextCorner;
    // Where the player has been. What they could walk, he can glide along.
    readonly Vector3[] trail = new Vector3[1024];
    int trailCount, trailAt;
    float trailUntil;

    State state;
    Vector3 at, shown, lastPlayer, lastShown;
    float height, turn, lean, pace, stream;
    float since, seenFor, hiddenFor, thinkAt, leapAt, best, noNearerFor, playerSpeed, loud;
    float[] lampsUntil = {};
    bool[] lampsOut = {};
    bool torchOut, found, whole, hushing, reading, spares;

    /// <summary>True from the moment he stands outside the church, waiting for them.</summary>
    public bool HasShownHimself => state > State.Lurking;

    /// <summary>For the editor: what to leave out of his ways.</summary>
    public GameObject[] GoneByThen => goneByThen;

    void Awake()
    {
        body = player.GetComponent<CharacterController>();
        view = interactor.GetComponent<Camera>();
        eyes = view.transform;
        path = new NavMeshPath();
        lampsUntil = new float[lamps.Length];
        lampsOut = new bool[lamps.Length];
        figure.gameObject.SetActive(false);
        palm.gameObject.SetActive(false);
    }

    void OnEnable()
    {
        if (ways != null)
            instance = NavMesh.AddNavMeshData(ways);
        else
            Debug.LogWarning("The devil doesn't know his way. Use the menu Unholy Grave > Work out the devil's ways.", this);
    }

    // Puts everything back, also if it stops halfway.
    void OnDisable()
    {
        if (instance.valid)
            instance.Remove();
        if (state == State.Before)
            return;
        CalmNight();
        if (figure != null)
            figure.gameObject.SetActive(false);
        if (palm != null)
            palm.gameObject.SetActive(false);
        foreach (AudioSource source in new[] { drone, chains, near })
            if (source != null)
                source.Stop();
        StoryKeeper.Hold = false;
        if (state == State.Catching)
            LetGo();
        state = State.Over;
    }

    void LetGo()
    {
        if (interactor != null)
            interactor.Allowed = true;
        if (player != null)
            player.InputBlocked = false;
        if (arms != null)
            arms.Lowered = 0f;
    }

    void Update()
    {
        if (Time.deltaTime <= 0f || state == State.Over)
            return;
        if (state == State.Before)
        {
            // First the game has to save, with the player standing in the hidden room: that is where they start again.
            if (Story.Chapter != Chapter.Release || escape.HasStarted || player.InputBlocked || Story.Unsaved)
                return;
            Begin();
        }
        if (escape.HasStarted && state < State.Catching)
            Leave();

        Follow();
        since += Time.deltaTime;
        switch (state)
        {
            case State.Lurking:
                Lurk();
                break;
            case State.Waiting:
                Wait();
                break;
            case State.Coming:
                Come();
                break;
            case State.Leaving:
                if (!InView(figure.Face) && !InView(shown + Vector3.up * 0.5f))
                    figure.gameObject.SetActive(false);
                if (!figure.gameObject.activeSelf && loud <= 0f)
                    state = State.Over;
                break;
        }
        Sound();
        if (state == State.Waiting || state == State.Coming)
            Trouble();
    }

    void Begin()
    {
        StoryKeeper.Hold = true;
        lastPlayer = player.transform.position;
        Change(State.Lurking);
    }

    void Change(State to)
    {
        state = to;
        since = 0f;
    }

    // ---- the player

    // Remembers where they have walked, and how fast they are.
    void Follow()
    {
        Vector3 here = player.transform.position;
        playerSpeed = Mathf.Lerp(playerSpeed, Flat(here - lastPlayer).magnitude / Time.deltaTime, 1f - Mathf.Exp(-3f * Time.deltaTime));
        lastPlayer = here;
        if (!body.isGrounded || (trailCount > 0 && (Trail(trailCount - 1) - here).sqrMagnitude < TrailStep * TrailStep))
            return;
        trail[trailCount % trail.Length] = here;
        trailCount++;
    }

    Vector3 Trail(int index) => trail[index % trail.Length];

    int OldestTrail => Mathf.Max(0, trailCount - trail.Length);

    static Vector3 Flat(Vector3 way) => new Vector3(way.x, 0f, way.z);

    static bool IsInside(Transform box, Vector3 point)
    {
        Vector3 spot = box.InverseTransformPoint(point);
        return Mathf.Abs(spot.x) < 0.5f && Mathf.Abs(spot.y) < 0.5f && Mathf.Abs(spot.z) < 0.5f;
    }

    // A little beyond the edges of the screen, as he has a size.
    bool InView(Vector3 point)
    {
        const float Edge = 0.06f;
        Vector3 spot = view.WorldToViewportPoint(point);
        return spot.z > 0f && spot.x > -Edge && spot.x < 1f + Edge && spot.y > -Edge && spot.y < 1f + Edge
            && !Physics.Linecast(eyes.position, point, ~0, QueryTriggerInteraction.Ignore);
    }

    // ---- before he comes

    void Lurk()
    {
        if (!IsInside(church, player.transform.position + Vector3.up))
        {
            Appear(ChooseSpot());
            Change(State.Waiting);
            return;
        }
        if (since < patience)
            return;
        // Not in front of their eyes. Then he starts from further off, and is at the door a moment later.
        bool fits = entersAt != null && !InView(entersAt.position + Vector3.up * 1.7f) && Vector3.Distance(entersAt.position, player.transform.position) > 12f;
        Appear(fits ? entersAt.position : ChooseSpot());
        Change(State.Coming);
    }

    // Far enough, near enough, behind their back, and never on their way to the gate.
    Vector3 ChooseSpot()
    {
        Vector3 here = player.transform.position, spot = entersAt != null ? entersAt.position : here - player.transform.forward * waitRange.y;
        float least = float.MaxValue;
        foreach (Transform place in waitsAt)
        {
            Vector3 way = Flat(place.position - here), home = Flat(gate.position - here);
            float cost = Mathf.Abs(way.magnitude - Mathf.Clamp(way.magnitude, waitRange.x, waitRange.y));
            if (Vector3.Angle(way, home) < 55f && way.magnitude < home.magnitude + 5f)
                cost += 100f;
            if (InView(place.position + Vector3.up * 1.7f))
                cost += 12f;
            // Better a little to the side than right behind them: he should be found.
            cost += 0.03f * Mathf.Abs(Vector3.Angle(way, home) - 110f);
            if (cost >= least)
                continue;
            least = cost;
            spot = place.position;
        }
        return spot;
    }

    void Appear(Vector3 spot)
    {
        at = shown = lastShown = Ground(spot);
        height = at.y;
        turn = Quaternion.LookRotation(Facing(player.transform.position - at)).eulerAngles.y;
        lean = pace = stream = seenFor = hiddenFor = noNearerFor = 0f;
        best = float.MaxValue;
        cornerCount = 0;
        thinkAt = trailUntil = 0f;
        figure.gameObject.SetActive(true);
        figure.Relax();
        figure.transform.SetPositionAndRotation(at, Quaternion.Euler(0f, turn, 0f));
    }

    Vector3 Facing(Vector3 way)
    {
        way = Flat(way);
        return way.sqrMagnitude > 0.0001f ? way : Vector3.forward;
    }

    void Wait()
    {
        // Nothing of him moves. That is what makes them look twice.
        figure.Still = 1f;
        turn = Quaternion.LookRotation(Facing(player.transform.position - at)).eulerAngles.y;
        figure.transform.rotation = Quaternion.Euler(0f, turn, 0f);
        figure.LookAt(eyes.position, 1f);
        float gap = Flat(player.transform.position - at).magnitude;
        Glare(gap);
        if (InView(figure.Face))
            seenFor += Time.deltaTime;
        if (seenFor >= waitTime.x || since >= waitTime.y || gap < waitDistance)
            Change(State.Coming);
    }

    // The two points have to carry through the fog.
    void Glare(float gap) => figure.Eyes = 1f + 2.5f * Mathf.InverseLerp(5f, 26f, gap);

    // ---- coming

    void Come()
    {
        Vector3 here = player.transform.position;
        float gap = Flat(here - shown).magnitude;
        if (Time.time >= thinkAt)
        {
            thinkAt = Time.time + ThinkEvery;
            Think(here, gap);
        }
        bool onTrail = Time.time < trailUntil;
        float left = onTrail || !found ? gap : Mathf.Max(gap, Remaining());

        if (gap < catchDistance && Mathf.Abs(here.y - shown.y) < catchHeight && ((whole && left < 2.2f) || CanTouch()))
        {
            StartCoroutine(Catch());
            return;
        }

        // Whoever opens a book in time finds him standing over them when they shut it. Any later, and it doesn't help.
        if (BookReader.IsOpen && !reading)
            spares = gap >= readingDistance;
        reading = BookReader.IsOpen;
        float wanted = speed.Evaluate(left) + Mathf.Clamp((since - impatience.x) * impatience.y, 0f, 3f);
        if (reading && spares)
            wanted = Mathf.Clamp((gap - readingDistance) * 5f, 0f, wanted);
        pace = Mathf.MoveTowards(pace, wanted, Time.deltaTime * (wanted < pace ? 60f : 11f));

        if (!onTrail && !reading)
            Leap(here, gap);
        // The last few steps go straight at them, not to where they were a moment ago.
        if (whole && gap < 3f && left < 3.5f)
            at = Vector3.MoveTowards(at, new Vector3(here.x, Level(here, at.y), here.z), pace * Time.deltaTime);
        else
            Advance(pace * Time.deltaTime, onTrail, here);
        Glide(gap, pace < 0.3f);
    }

    // The way to them, over the floors and stairs he knows.
    void Think(Vector3 here, float gap)
    {
        found = NavMesh.SamplePosition(at, out NavMeshHit from, 2f, NavMesh.AllAreas) && NavMesh.SamplePosition(here, out NavMeshHit to, 3f, NavMesh.AllAreas)
            && NavMesh.CalculatePath(from.position, to.position, NavMesh.AllAreas, path) && path.status != NavMeshPathStatus.PathInvalid;
        whole = found && path.status == NavMeshPathStatus.PathComplete;
        cornerCount = found ? path.GetCornersNonAlloc(corners) : 0;
        nextCorner = 1;
        found &= cornerCount > 1 || gap < 1.5f;

        // Nobody is safe on top of something, or behind something he hasn't been told about.
        float left = found ? Mathf.Max(gap, Remaining()) : gap;
        if (left < best - 0.25f || playerSpeed > 5f || BookReader.IsOpen)
        {
            best = left;
            noNearerFor = 0f;
        }
        else
            noNearerFor += ThinkEvery;
        if ((!found || noNearerFor > 2f) && Time.time >= trailUntil && trailCount > 0)
        {
            trailUntil = Time.time + 2.5f;
            noNearerFor = 0f;
            best = float.MaxValue;
            trailAt = NearestTrail();
        }
    }

    // The newest of the places near him, so that he leaves out their detours.
    int NearestTrail()
    {
        int nearest = trailCount - 1;
        float distance = float.MaxValue;
        for (int i = OldestTrail; i < trailCount; i++)
        {
            float away = (Trail(i) - at).magnitude;
            if (away > Mathf.Max(distance, 0.8f))
                continue;
            distance = Mathf.Min(distance, away);
            nearest = i;
        }
        return nearest;
    }

    float Remaining()
    {
        float length = 0f;
        Vector3 from = at;
        for (int i = nextCorner; i < cornerCount; i++)
        {
            length += Vector3.Distance(from, corners[i]);
            from = corners[i];
        }
        return length;
    }

    // Further along his way than he has any right to be, but only while nobody looks, and never into their view.
    void Leap(Vector3 here, float gap)
    {
        hiddenFor = InView(figure.Face) || InView(shown + Vector3.up * 0.4f) ? 0f : hiddenFor + Time.deltaTime;
        if (hiddenFor < unseenFor || gap < leapFrom || Time.time < leapAt || cornerCount < 2)
            return;
        for (float far = leap; far >= 1f; far -= 1f)
        {
            Vector3 spot = Ahead(far, out int corner);
            // In short steps, so that the floor under it is found on stairs too.
            float level = at.y;
            for (float step = 0.4f; step < far; step += 0.4f)
                level = Level(Ahead(step, out _), level);
            spot.y = Level(spot, level);
            if (Flat(spot - here).magnitude < leapNearest || InView(spot + Vector3.up * 1.7f) || InView(spot + Vector3.up * 0.4f))
                continue;
            at = shown = lastShown = spot;
            height = spot.y;
            nextCorner = corner;
            leapAt = Time.time + unseenFor;
            return;
        }
    }

    // The place this far along the way, and the corner that comes after it.
    Vector3 Ahead(float distance, out int corner)
    {
        Vector3 from = at;
        for (corner = nextCorner; corner < cornerCount; corner++)
        {
            float step = Vector3.Distance(from, corners[corner]);
            if (step >= distance)
                return from + (corners[corner] - from) * (distance / step);
            distance -= step;
            from = corners[corner];
        }
        corner = Mathf.Max(cornerCount - 1, 0);
        return from;
    }

    // The way only bends where it turns, so between two corners it may run far above a flight of stairs. This is the height of his floor there,
    // near the height he had a moment ago.
    static float Level(Vector3 place, float before)
    {
        place.y = before;
        return NavMesh.SamplePosition(place, out NavMeshHit floor, 1.5f, NavMesh.AllAreas) && Flat(floor.position - place).sqrMagnitude < 0.25f ? floor.position.y : before;
    }

    void Advance(float distance, bool onTrail, Vector3 here)
    {
        if (!onTrail && cornerCount > 1)
        {
            float level = at.y;
            at = Ahead(distance, out nextCorner);
            at.y = Level(at, level);
            return;
        }
        // In their own steps, and from the last of those straight to them.
        for (int guard = 0; distance > 0f && guard < 64; guard++)
        {
            bool last = !onTrail || trailAt >= trailCount;
            Vector3 way = (last ? here : Trail(Mathf.Max(trailAt, OldestTrail))) - at;
            float length = way.magnitude;
            if (length > distance)
            {
                at += way * (distance / length);
                return;
            }
            at += way;
            distance -= length;
            if (last)
                return;
            trailAt = Mathf.Max(trailAt, OldestTrail) + 1;
        }
    }

    // What is seen of it: no steps, corners rounded off, leaning into every turn.
    void Glide(float gap, bool waits)
    {
        float dt = Time.deltaTime;
        shown = Vector3.Lerp(shown, at, 1f - Mathf.Exp(-Mathf.Lerp(26f, 13f, Mathf.InverseLerp(2f, 6f, gap)) * dt));
        height = Mathf.Lerp(height, Ground(shown).y, 1f - Mathf.Exp(-11f * dt));
        Vector3 moved = Flat(shown - lastShown), way = gap < 3.5f || moved.magnitude < 0.3f * dt ? Facing(player.transform.position - shown) : moved;
        lastShown = shown;
        float before = turn;
        turn = Mathf.LerpAngle(turn, Quaternion.LookRotation(way).eulerAngles.y, 1f - Mathf.Exp(-7f * dt));
        lean = Mathf.Lerp(lean, Mathf.Clamp(-Mathf.DeltaAngle(before, turn) / dt * 0.05f, -9f, 9f), 1f - Mathf.Exp(-5f * dt));
        stream = Mathf.Lerp(stream, pace / 9f, 1f - Mathf.Exp(-4f * dt));

        figure.transform.SetPositionAndRotation(new Vector3(shown.x, height, shown.z), Quaternion.Euler(6f * stream, turn, lean));
        figure.Still = Mathf.MoveTowards(figure.Still, waits ? 1f : 0f, dt * 3f);
        figure.Stream = stream;
        figure.LookAt(eyes.position, 1f);
        Glare(gap);
        // The nearer, the higher his hands come up.
        float reach = Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(7f, 2.2f, gap));
        ReachOut(HoodedFigure.Side.Left, -1f, reach);
        ReachOut(HoodedFigure.Side.Right, 1f, reach);
    }

    void ReachOut(HoodedFigure.Side side, float sign, float reach)
    {
        Transform he = figure.transform;
        Vector3 wrist = he.TransformPoint(new Vector3(0.23f * sign, 1.42f + 0.03f * Mathf.Sin(Time.time * 2.1f + sign), 0.5f));
        Quaternion palmDown = Quaternion.LookRotation(eyes.position - wrist, Vector3.up) * Quaternion.Euler(-12f, 0f, -14f * sign);
        figure.Reach(side, new Pose(wrist, palmDown), reach);
        figure.Spread(side, reach);
        figure.Grip(side, 0.2f * reach);
    }

    // The ground under a place on his way. The way itself is only roughly at its height, and stairs have steps.
    Vector3 Ground(Vector3 place)
    {
        float floor = float.MinValue;
        int count = Physics.RaycastNonAlloc(place + Vector3.up * 0.9f, Vector3.down, hits, 1.8f, ~0, QueryTriggerInteraction.Ignore);
        for (int i = 0; i < count; i++)
            if (hits[i].collider != body && Mathf.Abs(hits[i].point.y - place.y) < 0.65f)
                floor = Mathf.Max(floor, hits[i].point.y);
        if (floor > float.MinValue)
            place.y = floor;
        return place;
    }

    // Not through a wall.
    bool CanTouch() => !Physics.Linecast(figure.Neck, eyes.position, out RaycastHit hit, ~0, QueryTriggerInteraction.Ignore) || hit.collider == body;

    // ---- the night around him

    void Trouble()
    {
        float gap = Vector3.Distance(player.transform.position, shown), nearness = Mathf.InverseLerp(30f, 3f, gap);
        fear.Fear = Mathf.Max(fear.Fear, Mathf.Lerp(0.3f, 1f, nearness));
        hushing = true;
        WindController.Hush = Mathf.Lerp(0.55f, 1f, nearness);
        Crow.Startle(shown, crowDistance);

        for (int i = 0; i < lamps.Length; i++)
        {
            if (lamps[i] == null)
                continue;
            float away = Vector3.Distance(lamps[i].transform.position, shown);
            if (away < lampDistance)
                lampsUntil[i] = Time.time + 0.8f;
            // They go under as he comes, are dark as he passes, and find themselves again behind him.
            bool dark = Time.time < lampsUntil[i] && Mathf.PerlinNoise(Time.time * 11f, i * 1.7f) < Mathf.Lerp(0.95f, 0.35f, Mathf.InverseLerp(2.5f, lampDistance, away));
            if (dark == lampsOut[i] || (dark && lamps[i].Out))
                continue; // already put out by somebody else
            lampsOut[i] = dark;
            lamps[i].Out = dark;
        }

        bool stutters = gap < torchDistance && Mathf.PerlinNoise(Time.time * 15f, 6.6f) < Mathf.Lerp(0.62f, 0.3f, Mathf.InverseLerp(1.5f, torchDistance, gap));
        if (stutters && torch.enabled)
        {
            torch.enabled = false;
            torchOut = true;
        }
        else if (!stutters && torchOut)
        {
            torch.enabled = true;
            torchOut = false;
        }
    }

    // Gives the lamps, the torch and the wind back.
    void CalmNight()
    {
        for (int i = 0; i < lampsOut.Length; i++)
        {
            if (lampsOut[i] && lamps[i] != null)
                lamps[i].Out = false;
            lampsOut[i] = false;
        }
        if (torchOut && torch != null)
            torch.enabled = true;
        torchOut = false;
        if (hushing)
            WindController.Hush = 0f;
        hushing = false;
    }

    void Sound()
    {
        bool there = state == State.Waiting || state == State.Coming || state == State.Catching;
        loud = Mathf.MoveTowards(loud, there ? 1f : 0f, Time.deltaTime / (there ? 1.5f : 1f));
        Vector3 chest = shown + Vector3.up * 1.4f;
        float gap = Vector3.Distance(player.transform.position, shown);
        Hum(drone, chest, droneVolume * loud);
        Hum(chains, shown + Vector3.up * 0.3f, chainsVolume * loud * Mathf.Clamp01(pace / 6f));
        float nearness = Mathf.InverseLerp(20f, 2f, gap);
        Hum(near, null, nearVolume * loud * nearness * nearness);
        if (chains != null)
            chains.pitch = Mathf.Lerp(0.85f, 1.1f, pace / 9f);
    }

    static void Hum(AudioSource source, Vector3? from, float volume)
    {
        if (source == null)
            return;
        if (from.HasValue)
            source.transform.position = from.Value;
        source.volume = volume;
        if (volume > 0.001f && !source.isPlaying)
            source.Play();
        else if (volume <= 0.001f && source.isPlaying)
            source.Stop();
    }

    // The gate has opened. From here on the night belongs to the escape.
    void Leave()
    {
        CalmNight();
        StoryKeeper.Hold = false;
        pace = 0f;
        figure.Still = 1f;
        Change(State.Leaving);
    }

    // ---- caught

    IEnumerator Catch()
    {
        Change(State.Catching);
        player.InputBlocked = true;
        interactor.Allowed = false;
        BookReader.Close();
        if (torchOut)
            torch.enabled = true; // they have to see that there is nothing in the hood
        torchOut = false;
        if (ReachingHand.Current != null)
            ReachingHand.Current.Release();
        if (grab != null)
            effects.PlayOneShot(grab);
        fear.Fear = 1f;
        fear.Jolt(0.45f);

        Vector3 from = figure.transform.position;
        Quaternion faced = figure.transform.rotation;
        Vector3 side = Facing(from - eyes.position).normalized;
        int blend = HoodedFigure.Find(palm.sharedMesh, "Close"), spread = HoodedFigure.Find(palm.sharedMesh, "Spread");
        bool touched = false;
        for (float t = 0f; t < snapAt; t += Time.deltaTime)
        {
            // Closing a book gives the controls back, so take them again.
            player.InputBlocked = true;
            arms.Lowered = Mathf.MoveTowards(arms.Lowered, 1f, Time.deltaTime * 7f);

            // He bends down to them until the hood is all there is.
            float k = Mathf.SmoothStep(0f, 1f, t / turnTime);
            Vector3 hoodOff = figure.Face - figure.transform.position;
            Vector3 place = eyes.position + side * Mathf.Lerp(faceToFace, faceToFace - 0.12f, Mathf.InverseLerp(turnTime, snapAt, t)) + Vector3.up * 0.05f - hoodOff;
            figure.transform.SetPositionAndRotation(Vector3.Lerp(from, place, k), Quaternion.Slerp(faced, Quaternion.LookRotation(-side), k));
            shown = figure.transform.position;
            figure.Still = k;
            figure.Stream = Mathf.MoveTowards(figure.Stream, 0f, Time.deltaTime * 3f);
            figure.Eyes = 1.2f;
            figure.LookAt(eyes.position, 1f);
            ReachOut(HoodedFigure.Side.Left, -1f, 1f - k);
            ReachOut(HoodedFigure.Side.Right, 1f, 1f - k);

            // The view is dragged round to it, and held.
            float angle = Vector3.Angle(eyes.forward, figure.Face - eyes.position);
            player.TurnTowards(figure.Face, t < turnTime ? angle * Mathf.Clamp01(Time.deltaTime / Mathf.Max(turnTime - t, 0.001f)) * 1.35f : 500f * Time.deltaTime);
            // At the very end their head goes round.
            float snap = Mathf.Clamp01((t - snapAt + 0.09f) / 0.09f);
            eyes.localRotation *= Quaternion.Euler(-4f * k, 0f, 5f * k + 46f * snap * snap);

            // The hand comes up from below, wide open, and shuts.
            float up = Mathf.InverseLerp(handAt - 0.2f, handAt, t);
            palm.gameObject.SetActive(up > 0f);
            up *= up;
            palm.transform.localPosition = Vector3.Lerp(palmBelow.localPosition, palmOver.localPosition, up);
            palm.transform.localRotation = Quaternion.Slerp(palmBelow.localRotation, palmOver.localRotation, up);
            float shuts = 0.75f * Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(handAt - 0.03f, handAt + 0.3f, t)) + 0.25f * Mathf.InverseLerp(snapAt - 0.15f, snapAt, t);
            if (blend >= 0)
                palm.SetBlendShapeWeight(blend, 100f * shuts);
            if (spread >= 0)
                palm.SetBlendShapeWeight(spread, 100f * (1f - Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(handAt - 0.06f, handAt + 0.12f, t))));
            if (!touched && t >= handAt)
            {
                touched = true;
                fear.Jolt(0.5f);
                torch.enabled = false;
            }
            DeathScreen.Cover(Mathf.InverseLerp(handAt + 0.12f, snapAt - 0.06f, t));
            yield return null;
        }

        // Nothing goes on behind the black. The controls stay blocked: nobody is there to use them.
        state = State.Over;
        DeathScreen.Show();
        figure.gameObject.SetActive(false);
        palm.gameObject.SetActive(false);
        CalmNight();
        foreach (AudioSource source in new[] { drone, chains, near })
            if (source != null)
                source.Stop();
    }

    void OnDrawGizmosSelected()
    {
        Gizmos.color = new Color(1f, 0.15f, 0.1f);
        foreach (Transform place in waitsAt)
            if (place != null)
                Gizmos.DrawWireCube(place.position + Vector3.up * 1.05f, new Vector3(0.7f, 2.1f, 0.7f));
        if (entersAt != null)
            Gizmos.DrawWireSphere(entersAt.position, 0.4f);
        for (int i = 1; i < cornerCount; i++)
            Gizmos.DrawLine(corners[i - 1] + Vector3.up * 0.1f, corners[i] + Vector3.up * 0.1f);
        if (church == null)
            return;
        Gizmos.color = new Color(1f, 0.5f, 0.2f);
        Gizmos.matrix = church.localToWorldMatrix;
        Gizmos.DrawWireCube(Vector3.zero, Vector3.one);
    }
}
