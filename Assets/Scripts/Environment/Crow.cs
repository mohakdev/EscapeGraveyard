using UnityEngine;

/// <summary>A crow that perches and fidgets, then takes off when the player gets too close and lands somewhere else.
/// The flock shares one timer for its occasional caws; a crow also caws when the flashlight catches it.</summary>
[RequireComponent(typeof(AudioSource))]
public class Crow : MonoBehaviour
{
    [Header("Parts")]
    [SerializeField] Transform leftWing;
    [SerializeField] Transform rightWing;
    [SerializeField] GameObject foldedWings;

    [Header("Behaviour")]
    [Tooltip("Parent whose children are the spots crows can land on.")]
    [SerializeField] Transform perches;
    [SerializeField] float fleeDistance = 6f;
    [SerializeField] float flySpeed = 8f;
    [SerializeField] Vector2 circleTime = new Vector2(5f, 12f);

    [Header("Sound")]
    [SerializeField] AudioClip[] caws;
    [SerializeField] AudioClip wingFlap;
    [Tooltip("Seconds of quiet between random caws, shared by the whole flock (shortest, longest).")]
    [SerializeField] Vector2 flockCawGap = new Vector2(35f, 90f);
    [Tooltip("How far away a crow still reacts to the flashlight.")]
    [SerializeField] float lightReactDistance = 22f;
    [Tooltip("Seconds before the same crow reacts to the flashlight again.")]
    [SerializeField] float lightCawCooldown = 8f;

    enum State { Perched, Circling, Landing }

    // Keeps a beam swept across several crows from setting them all off at once.
    const float MinGapBetweenCrows = 1.2f;

    static readonly System.Collections.Generic.HashSet<Transform> taken = new System.Collections.Generic.HashSet<Transform>();
    static readonly System.Collections.Generic.List<Crow> flock = new System.Collections.Generic.List<Crow>();
    static float nextFlockCaw, lastCaw;

    AudioSource source;
    Transform player;
    Transform perch;
    State state;
    Vector3 velocity;
    Vector3 circleCentre;
    float circleRadius, circleHeight, circleAngle, circleDirection;
    float circleUntil, nextCaw, nextFidget, landingStarted;
    int cawsLeft;
    float nextLightCaw;
    bool wasLit;
    float yaw, targetYaw, bob;

    // Static state survives between Play sessions when domain reload is off.
    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
    static void ResetStatics()
    {
        taken.Clear();
        flock.Clear();
        nextFlockCaw = 0f;
        lastCaw = float.NegativeInfinity;
    }

    void Awake() => source = GetComponent<AudioSource>();

    void OnEnable() => flock.Add(this);

    void Start()
    {
        var playerObject = GameObject.FindGameObjectWithTag("Player");
        if (playerObject != null)
            player = playerObject.transform;
        yaw = targetYaw = transform.eulerAngles.y;
        if (nextFlockCaw <= 0f)
            nextFlockCaw = Time.time + Random.Range(flockCawGap.x, flockCawGap.y);
        perch = NearestFreePerch(transform.position, 0.5f);
        if (perch != null)
            taken.Add(perch);
        Settle();
    }

    void OnDisable()
    {
        flock.Remove(this);
        if (perch != null)
            taken.Remove(perch);
    }

    void Update()
    {
        if (state == State.Perched)
            UpdatePerched();
        else
            UpdateFlight();

        UpdateVoice();
    }

    void UpdateVoice()
    {
        if (Time.time >= nextFlockCaw)
        {
            nextFlockCaw = Time.time + Random.Range(flockCawGap.x, flockCawGap.y);
            flock[Random.Range(0, flock.Count)].StartCawing(Random.Range(1, 3), 0f);
        }

        bool lit = Flashlight.IsLighting(transform.position + Vector3.up * 0.2f, lightReactDistance);
        if (!lit)
            wasLit = false;
        else if (!wasLit && Time.time >= nextLightCaw && Time.time - lastCaw > MinGapBetweenCrows)
        {
            wasLit = true;
            nextLightCaw = Time.time + lightCawCooldown;
            StartCawing(Random.Range(1, 4), Random.Range(0.1f, 0.35f));
        }

        if (cawsLeft > 0 && Time.time >= nextCaw)
            Caw();
    }

    void StartCawing(int count, float delay)
    {
        cawsLeft = count;
        nextCaw = Time.time + delay;
        lastCaw = nextCaw;
    }

    /// <summary>Something they fear more than the player goes by here: every crow that sits within this many metres takes off.</summary>
    public static void Startle(Vector3 at, float within)
    {
        foreach (Crow crow in flock)
            if (crow.state == State.Perched && (crow.transform.position - at).sqrMagnitude < within * within)
                crow.TakeOff();
    }

    void UpdatePerched()
    {
        if (player != null && (player.position - transform.position).sqrMagnitude < fleeDistance * fleeDistance)
        {
            TakeOff();
            return;
        }
        if (Time.time >= nextFidget)
        {
            nextFidget = Time.time + Random.Range(0.8f, 4f);
            targetYaw = yaw + Random.Range(-70f, 70f);
            bob = Random.value < 0.4f ? 1f : 0f;
        }
        yaw = Mathf.LerpAngle(yaw, targetYaw, Time.deltaTime * 9f);
        bob = Mathf.MoveTowards(bob, 0f, Time.deltaTime * 2.2f);
        transform.rotation = Quaternion.Euler(Mathf.Sin(bob * Mathf.PI) * 24f, yaw, 0f);
    }

    void TakeOff()
    {
        state = State.Circling;
        if (perch != null)
            taken.Remove(perch);
        perch = null;
        SetWings(true);
        Vector3 away = player != null ? transform.position - player.position : transform.forward;
        away.y = 0f;
        velocity = (away.normalized + Vector3.up * 1.1f).normalized * flySpeed * 0.7f;
        circleCentre = transform.position + away.normalized * 8f;
        circleRadius = Random.Range(8f, 15f);
        circleHeight = Random.Range(7f, 12f);
        circleAngle = Random.Range(0f, 360f);
        circleDirection = Random.value < 0.5f ? -1f : 1f;
        circleUntil = Time.time + Random.Range(circleTime.x, circleTime.y);
        source.pitch = Random.Range(0.9f, 1.15f);
        if (wingFlap != null)
            source.PlayOneShot(wingFlap, 0.9f);
    }

    void UpdateFlight()
    {
        Vector3 target;
        if (state == State.Circling)
        {
            circleAngle += circleDirection * flySpeed / circleRadius * Mathf.Rad2Deg * Time.deltaTime;
            target = circleCentre + Quaternion.Euler(0f, circleAngle, 0f) * Vector3.forward * circleRadius + Vector3.up * circleHeight;
            if (Time.time > circleUntil)
            {
                perch = FindSafePerch();
                if (perch != null)
                {
                    taken.Add(perch);
                    state = State.Landing;
                    landingStarted = Time.time;
                }
                else
                {
                    circleUntil = Time.time + 3f;
                }
            }
        }
        else
        {
            target = perch.position;
            float distance = Vector3.Distance(transform.position, target);
            // Stay high until close, then drop in; stops crows clipping through fences and headstones.
            target += Vector3.up * Mathf.Clamp((distance - 2f) * 0.35f, 0f, 6f);
            if (distance < 0.35f)
            {
                transform.position = perch.position;
                yaw = targetYaw = transform.eulerAngles.y;
                Settle();
                return;
            }
        }

        float remaining = Vector3.Distance(transform.position, target);
        float speed = state == State.Landing ? Mathf.Clamp(remaining * 1.8f, 1.5f, flySpeed) : flySpeed;
        // Turning tightens over time so a landing crow can never orbit its perch forever.
        float agility = state == State.Landing ? 3f + (Time.time - landingStarted) * 1.5f : 2f;
        velocity = Vector3.Lerp(velocity, (target - transform.position).normalized * speed, 1f - Mathf.Exp(-agility * Time.deltaTime));
        transform.position += velocity * Time.deltaTime;
        if (velocity.sqrMagnitude > 0.01f)
            transform.rotation = Quaternion.Slerp(transform.rotation, Quaternion.LookRotation(velocity), Time.deltaTime * 6f);

        float effort = Mathf.InverseLerp(-2f, 3f, velocity.y);
        float flap = Mathf.Sin(Time.time * Mathf.Lerp(13f, 24f, effort) + circleRadius) * Mathf.Lerp(22f, 48f, effort) + 8f;
        leftWing.localRotation = Quaternion.Euler(0f, 0f, -flap);
        rightWing.localRotation = Quaternion.Euler(0f, 0f, flap);
    }

    void Settle()
    {
        state = State.Perched;
        velocity = Vector3.zero;
        SetWings(false);
        nextFidget = Time.time + Random.Range(0.3f, 2f);
    }

    void SetWings(bool spread)
    {
        leftWing.gameObject.SetActive(spread);
        rightWing.gameObject.SetActive(spread);
        foldedWings.SetActive(!spread);
    }

    void Caw()
    {
        if (caws != null && caws.Length > 0)
        {
            source.pitch = Random.Range(0.82f, 1.08f);
            source.PlayOneShot(caws[Random.Range(0, caws.Length)], Random.Range(0.6f, 1f));
            if (state == State.Perched)
                bob = 1f;
        }
        cawsLeft--;
        lastCaw = Time.time;
        nextCaw = Time.time + Random.Range(0.75f, 1.2f);
    }

    Transform FindSafePerch()
    {
        for (int attempt = 0; attempt < 12 && perches != null && perches.childCount > 0; attempt++)
        {
            Transform candidate = perches.GetChild(Random.Range(0, perches.childCount));
            bool safe = player == null || Vector3.Distance(candidate.position, player.position) > fleeDistance * 1.6f;
            if (safe && candidate.gameObject.activeInHierarchy && !taken.Contains(candidate))
                return candidate;
        }
        return null;
    }

    Transform NearestFreePerch(Vector3 position, float maxDistance)
    {
        Transform best = null;
        for (int i = 0; perches != null && i < perches.childCount; i++)
        {
            float distance = Vector3.Distance(perches.GetChild(i).position, position);
            if (distance < maxDistance && !taken.Contains(perches.GetChild(i))) { best = perches.GetChild(i); maxDistance = distance; }
        }
        return best;
    }
}
