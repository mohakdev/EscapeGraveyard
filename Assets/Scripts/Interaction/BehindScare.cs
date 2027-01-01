using System.Collections;
using UnityEngine;

/// <summary>The player has taken something from a grave, and its owner stands right behind them. She waits there, unseen, until they turn round:
/// then she is face to face with them, dead still. The torch dies, and when it comes back there is only her letter, falling. Happens once.</summary>
public class BehindScare : MonoBehaviour
{
    [Header("When")]
    [Tooltip("Only during this chapter.")]
    [SerializeField] Chapter chapter = Chapter.FiveItems;
    [Tooltip("What must have happened, in the words the story remembers it by. From then on she is behind them.")]
    [SerializeField] string[] after = { "Taken: Necklace" };
    [Tooltip("How far they have to turn from the way they faced then, in degrees.")]
    [SerializeField] float turnAngle = 105f;

    [Header("Timing, in seconds")]
    [Tooltip("From then until she breathes.")]
    [SerializeField] float breathAt = 1.1f;
    [Tooltip("How long they see her. The sound is cut off as it ends. Too long, and she can be studied.")]
    [SerializeField] float stareTime = 0.55f;
    [Tooltip("How long it is dark afterwards.")]
    [SerializeField] float darkTime = 0.5f;
    [Tooltip("From the light coming back until they can move. Until then they stare at the letter.")]
    [SerializeField] float shockTime = 1.3f;

    [Header("The ghost")]
    [Tooltip("The whole Ghost model. Hidden until it is needed.")]
    [SerializeField] Transform ghost;
    [SerializeField] Transform head;
    [Tooltip("How her head hangs, in degrees.")]
    [SerializeField] Vector3 headTilt = new Vector3(4f, 0f, 13f);
    [Tooltip("From their eyes to her face, in metres: as near as this, and no further than the second if something is in the way.")]
    [SerializeField] Vector2 distance = new Vector2(0.5f, 0.8f);
    [Tooltip("How far above their eyes her face is, in metres. She is tall, so her feet are in the ground, where they can't see them.")]
    [SerializeField] float above = 0.05f;
    [Tooltip("How fast their view is carried on to her, in degrees per second.")]
    [SerializeField] float snapSpeed = 750f;
    [Tooltip("Small cold light between them, on only while she is there.")]
    [SerializeField] Light glow;

    [Header("The letter")]
    [Tooltip("Hidden until she has gone. Where it lies in the scene is where it is after a saved game is loaded.")]
    [SerializeField] PickUp letter;
    [Tooltip("How fast it falls once the air carries it, in metres per second.")]
    [SerializeField] float fallSpeed = 0.8f;
    [Tooltip("How far it sways to either side, in metres, how far it tips, in degrees, and the seconds from side to side and back.")]
    [SerializeField] float sway = 0.16f, tip = 38f, swayTime = 1.15f;
    [Tooltip("How much of the torch is held back while the paper is so near, or it would be a white blur.")]
    [SerializeField, Range(0f, 1f)] float shade = 0.985f;

    [Header("The player")]
    [SerializeField] FirstPersonController player;
    [SerializeField] PlayerInteractor interactor;
    [SerializeField] PlayerHands hands;
    [SerializeField] PlayerFear fear;
    [SerializeField, Range(0f, 1f)] float fright = 0.9f;
    [Tooltip("How hard it throws their view, 0 to 1. Too hard, and they can't see her.")]
    [SerializeField, Range(0f, 1f)] float jolt = 0.4f;
    [SerializeField] Flashlight torch;

    [Header("Sound")]
    [SerializeField] AudioClip breath;
    [SerializeField, Range(0f, 1f)] float breathVolume = 0.9f;
    [SerializeField] AudioClip hit;
    [SerializeField, Range(0f, 1f)] float hitVolume = 1f;
    [Tooltip("As the letter turns over in the air, and as it lands.")]
    [SerializeField] AudioClip paper;
    [SerializeField, Range(0f, 1f)] float paperVolume = 0.35f;

    // The middle of her face, measured from the neck.
    static readonly Vector3 Face = new Vector3(0f, 0.124f, 0.13f);
    // The room her body needs, and half of what the letter does, in metres.
    const float BodyRadius = 0.24f;
    static readonly Vector2 Paper = new Vector2(0.09f, 0.12f);

    static readonly Collider[] inTheWay = new Collider[16];

    CharacterController body;
    Transform eyes;
    Camera view;
    Light beam;
    float hush, waited, turned, heading, side = 1f;
    bool waiting, breathed, started, holding, hushing, shading, torchWasOn;

    string DoneId => "Scared: " + name;

    void Awake()
    {
        body = player.GetComponent<CharacterController>();
        eyes = interactor.transform;
        view = eyes.GetComponent<Camera>();
        beam = torch.GetComponent<Light>();
        ghost.gameObject.SetActive(false);
        glow.enabled = false;
        // Nobody may miss the letter: it is also there if the story has moved on without her.
        letter.gameObject.SetActive(Story.Has(DoneId) || letter.Taken || Story.Chapter > chapter);
    }

    void Update()
    {
        if (started || Story.Chapter != chapter || letter.gameObject.activeSelf || !Story.HasAll(after))
            return;
        float now = player.transform.eulerAngles.y;
        if (!waiting)
        {
            waiting = hushing = true;
            heading = now;
            WindController.Hush = hush = 1f;
        }
        waited += Time.deltaTime;
        float step = Mathf.DeltaAngle(heading, now);
        heading = now;
        turned += step;
        if (Mathf.Abs(step) > 0.01f)
            side = Mathf.Sign(step);

        if (!breathed && waited >= breathAt)
        {
            breathed = true;
            fear.Fear = Mathf.Max(fear.Fear, 0.3f);
            if (breath != null)
                AudioSource.PlayClipAtPoint(breath, eyes.position - Flat(eyes.forward).normalized * 0.45f, breathVolume);
        }
        if (Mathf.Abs(turned) < turnAngle || player.InputBlocked || BookReader.IsOpen || Dialogue.IsTalking || !body.isGrounded
            || (ReachingHand.Current != null && ReachingHand.Current.IsBusy))
            return;
        // If there is no room for her here, she is still behind them a step further on.
        if (FindSpot(out Vector3 face, out Vector3 landing, out Vector3 normal))
            StartCoroutine(Run(face, landing, normal));
    }

    static Vector3 Flat(Vector3 v) => new Vector3(v.x, 0f, v.z);

    /// <summary>Somewhere just outside their view, on the side they are turning to, with room for her and clear ground for the letter.</summary>
    bool FindSpot(out Vector3 face, out Vector3 landing, out Vector3 normal)
    {
        float edge = Mathf.Atan(Mathf.Tan(view.fieldOfView * 0.5f * Mathf.Deg2Rad) * view.aspect) * Mathf.Rad2Deg + 20f;
        Vector3 ahead = Flat(player.transform.forward).normalized;
        for (float away = distance.x; away <= distance.y + 0.01f; away += 0.1f)
        {
            for (float angle = edge; angle <= 150f; angle += 7f)
            {
                Vector3 way = Quaternion.Euler(0f, angle * side, 0f) * ahead;
                face = eyes.position + way * away + Vector3.up * above;
                if (HasRoom(face + way * Face.z * 2f) && !Physics.Linecast(eyes.position, face, ~0, QueryTriggerInteraction.Ignore)
                    && FindLanding(way, out landing, out normal))
                    return true;
            }
        }
        face = landing = normal = default;
        return false;
    }

    bool HasRoom(Vector3 middle)
    {
        int count = Physics.OverlapCapsuleNonAlloc(middle + Vector3.down * 1f, middle + Vector3.up * 0.1f, BodyRadius, inTheWay, ~0, QueryTriggerInteraction.Ignore);
        for (int i = 0; i < count; i++)
            if (!inTheWay[i].transform.IsChildOf(player.transform))
                return false;
        return true;
    }

    // Level, near their own feet, and within reach.
    bool FindLanding(Vector3 way, out Vector3 landing, out Vector3 normal)
    {
        float floor = player.transform.position.y;
        for (int i = 0; i < 9; i++)
        {
            Vector3 towards = Quaternion.Euler(0f, (i + 1) / 2 * (i % 2 == 0 ? 14f : -14f), 0f) * way;
            for (float away = 1.1f; away <= 1.5f; away += 0.13f)
            {
                Vector3 over = eyes.position + towards * away;
                if (!Physics.Raycast(over, Vector3.down, out RaycastHit ground, 2.5f, ~0, QueryTriggerInteraction.Ignore)
                    || Mathf.Abs(ground.point.y - floor) > 0.3f || ground.normal.y < 0.93f)
                    continue;
                bool level = true;
                for (int corner = 0; corner < 4 && level; corner++)
                {
                    var aside = new Vector3(corner < 2 ? -Paper.y : Paper.y, 0f, corner % 2 == 0 ? -Paper.y : Paper.y);
                    level = Physics.Raycast(over + aside, Vector3.down, out RaycastHit other, 2.5f, ~0, QueryTriggerInteraction.Ignore)
                        && Mathf.Abs(Vector3.Dot(other.point - ground.point, ground.normal)) < 0.02f;
                }
                if (!level)
                    continue;
                landing = ground.point + ground.normal * 0.004f;
                normal = ground.normal;
                return true;
            }
        }
        landing = normal = default;
        return false;
    }

    IEnumerator Run(Vector3 face, Vector3 landing, Vector3 normal)
    {
        started = holding = true;
        player.InputBlocked = true;
        interactor.Allowed = false;
        torchWasOn = beam.enabled;
        Vector3 way = Flat(face - eyes.position).normalized;

        // Face to face with them, and the rest of her wherever that puts it.
        ghost.rotation = Quaternion.LookRotation(-way);
        head.localRotation = Quaternion.Euler(headTilt);
        ghost.position += face - head.TransformPoint(Face);
        ghost.gameObject.SetActive(true);
        glow.transform.position = eyes.position + way * 0.2f + Vector3.down * 0.17f;
        glow.enabled = true;
        // So close, the torch would only make her a white blur.
        beam.enabled = false;
        fear.Fear = Mathf.Max(fear.Fear, fright);
        fear.Jolt(jolt);
        if (hit != null)
            AudioSource.PlayClipAtPoint(hit, eyes.position, hitVolume);
        for (float t = 0f; t < stareTime; t += Time.deltaTime)
        {
            player.TurnTowards(face, snapSpeed * Time.deltaTime);
            hands.Lowered = Mathf.MoveTowards(hands.Lowered, 1f, Time.deltaTime * 14f); // they flinch
            yield return null;
        }

        // Everything changes in the dark.
        ghost.gameObject.SetActive(false);
        glow.enabled = false;
        Transform sheet = letter.transform;
        Quaternion lying = Quaternion.FromToRotation(Vector3.up, normal) * Quaternion.LookRotation(-way) * Quaternion.Euler(0f, -12f, 0f);
        // Upright, with the writing towards them.
        Quaternion hanging = Quaternion.LookRotation(Vector3.down, -way);
        sheet.SetPositionAndRotation(face, hanging);
        letter.gameObject.SetActive(true);
        SetLetterSolid(false);
        shading = true;
        Flashlight.Aside = shade;
        for (float t = 0f; t < darkTime; t += Time.deltaTime)
            yield return null;

        StartCoroutine(Fall(sheet, face, landing, hanging, lying, Vector3.Cross(Vector3.up, way)));
        fear.Gasp();
        for (float t = 0f; t < shockTime; t += Time.deltaTime)
        {
            // On again even if they had switched it off: nobody would find a letter in the dark.
            beam.enabled = Flashlight.IsHeld && (t > 0.28f || Mathf.PerlinNoise(t * 23f, 3f) > 0.45f);
            player.TurnTowards(sheet.position, 90f * Time.deltaTime);
            hands.Lowered = 1f - Mathf.SmoothStep(0f, 1f, t / shockTime);
            yield return null;
        }
        torchWasOn = beam.enabled;
        // Only now, so that a game can't be saved halfway through.
        Story.Set(DoneId);
        Release();

        // The night dares to come back.
        yield return new WaitForSeconds(2f);
        for (float t = 0f; t < 5f && Mathf.Approximately(WindController.Hush, hush); t += Time.deltaTime)
        {
            WindController.Hush = hush = 1f - t / 5f;
            yield return null;
        }
        EndHush();
    }

    // It gathers speed until the air carries it, swings from side to side, and lies still.
    IEnumerator Fall(Transform sheet, Vector3 from, Vector3 to, Quaternion hanging, Quaternion lying, Vector3 across)
    {
        float height = from.y - to.y, gravity = -Physics.gravity.y;
        int swings = 0;
        for (float t = 0f, fallen = 0f; fallen < height; t += Time.deltaTime)
        {
            fallen = fallSpeed * fallSpeed / gravity * Mathf.Log((float)System.Math.Cosh(gravity * t / fallSpeed));
            float done = Mathf.Clamp01(fallen / height);
            float phase = t / swayTime * 2f * Mathf.PI;
            float loose = Mathf.Clamp01(done * 5f) * Mathf.SmoothStep(0f, 1f, (1f - done) / 0.35f);
            Vector3 spot = Vector3.Lerp(from, to, Mathf.SmoothStep(0f, 1f, done)) + across * (Mathf.Sin(phase) * sway * loose);
            spot.y = Mathf.Max(from.y - fallen, to.y);
            Quaternion flat = Quaternion.Slerp(hanging, lying, Mathf.SmoothStep(0f, 1f, done / 0.4f));
            sheet.SetPositionAndRotation(spot, Quaternion.AngleAxis(Mathf.Cos(phase) * tip * loose, Vector3.Cross(across, Vector3.up)) * flat);
            Flashlight.Aside = shade * (1f - Mathf.SmoothStep(0f, 1f, done / 0.8f));
            if (phase >= (swings + 0.5f) * Mathf.PI)
            {
                swings++;
                Rustle(sheet.position, 0.6f);
            }
            yield return null;
        }
        sheet.SetPositionAndRotation(to, lying);
        Rustle(to, 1f);
        EndShade();
        SetLetterSolid(true);
    }

    void Rustle(Vector3 where, float loudness)
    {
        if (paper != null)
            AudioSource.PlayClipAtPoint(paper, where, paperVolume * loudness);
    }

    // In the air it would push the player, or be taken before it has landed.
    void SetLetterSolid(bool solid)
    {
        foreach (Collider part in letter.GetComponentsInChildren<Collider>())
            part.enabled = solid;
    }

    // Puts everything back, also if the scene stops halfway.
    void OnDisable()
    {
        Release();
        EndShade();
        EndHush();
    }

    void EndShade()
    {
        if (shading)
            Flashlight.Aside = 0f;
        shading = false;
    }

    void EndHush()
    {
        if (hushing && Mathf.Approximately(WindController.Hush, hush))
            WindController.Hush = 0f;
        hushing = false;
    }

    void Release()
    {
        if (!holding)
            return;
        holding = false;
        if (ghost != null)
            ghost.gameObject.SetActive(false);
        if (glow != null)
            glow.enabled = false;
        if (beam != null)
            beam.enabled = torchWasOn;
        if (hands != null)
            hands.Lowered = 0f;
        if (interactor != null)
            interactor.Allowed = true;
        if (player != null)
            player.InputBlocked = false;
    }
}
