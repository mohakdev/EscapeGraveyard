using System.Collections;
using UnityEngine;

/// <summary>He kneels in his cell with nothing in his hood. The player takes the skull, the candles go out, and he is at the bars, both arms out
/// through them, reaching for it. Then he doesn't move again; only the hood turns after them. They keep control all the time. Goes on an
/// empty object in the ritual room.</summary>
public class CellScare : MonoBehaviour
{
    [Header("When")]
    [Tooltip("Taking it sets this off.")]
    [SerializeField] PickUp skull;
    [Tooltip("A box round the room in front of the bars, sized by its scale. It only happens with the player inside, and he only watches them there.")]
    [SerializeField] Transform room;

    [Header("Him")]
    [SerializeField] HoodedFigure figure;
    [Tooltip("Where he kneels, and where he stands at the bars.")]
    [SerializeField] Transform kneelsAt, standsAt;
    [Tooltip("His wrists out in the room, with the bars at his elbows. Blue arrow along the fingers, green one out of the back of the hand.")]
    [SerializeField] Transform leftOut, rightOut;
    [Tooltip("How far his head hangs while he kneels, in degrees.")]
    [SerializeField] float bow = 40f;
    [Tooltip("How far his hands turn towards the player, in degrees.")]
    [SerializeField] float aims = 26f;

    [Header("Timing, in seconds")]
    [Tooltip("Of nothing at all, once the candles are out.")]
    [SerializeField] float silence = 0.35f;
    [Tooltip("How long he strains for it. Then he is perfectly still.")]
    [SerializeField] float strain = 1.5f;
    [Tooltip("From the crash until some of the candles come back.")]
    [SerializeField] float darkFor = 3f;

    [Header("Light and sound")]
    [Tooltip("Those that come back afterwards are the first in the list.")]
    [SerializeField] FlickerLight[] candles = {};
    [SerializeField] int comeBack = 3;
    [Tooltip("How bright they are then, as a part of what they were.")]
    [SerializeField, Range(0f, 1f)] float weaker = 0.45f;
    [Tooltip("The drone in this room. Silent until the candles come back.")]
    [SerializeField] AudioSource drone;
    [Tooltip("At the bars.")]
    [SerializeField] AudioSource atBars;
    [SerializeField] AudioClip slam;
    [SerializeField, Range(0f, 1f)] float volume = 1f;
    [Tooltip("Falls from the lintel. Play On Awake off.")]
    [SerializeField] ParticleSystem[] dust = {};
    [Tooltip("Optional. Rattles as he hits it.")]
    [SerializeField] Transform bars;

    [Header("The player")]
    [SerializeField] PlayerFear fear;
    [SerializeField, Range(0f, 1f)] float fright = 0.9f;

    enum State { Kneeling, Coming, Standing }

    State state;
    Transform eyes;
    Light[] flames;
    AudioSource[] voices = {};
    Vector3 watched, barsAt;
    float glow, droneVolume, hush;
    bool hushing;

    void Awake()
    {
        eyes = fear.transform;
        flames = System.Array.ConvertAll(candles, candle => candle.GetComponent<Light>());
        if (bars != null)
            barsAt = bars.localPosition;
        if (drone != null)
            droneVolume = drone.volume;
    }

    void OnEnable() => skull.OnInteract.AddListener(OnTaken);

    void Start()
    {
        voices = fear.GetComponents<AudioSource>(); // it has made them by now
        if (IsOver())
        {
            enabled = false;
            return;
        }
        watched = standsAt.position + standsAt.forward * 4f + Vector3.up * 1.4f;
        if (Story.Has(SkullPlace.TakenId))
            Stand();
        else
            Kneel();
    }

    // From the release on, he is somebody else's.
    static bool IsOver() => Story.Has(SkullPlace.PlacedId) || Story.Chapter >= Chapter.Release;

    // Puts everything back, also if it stops halfway.
    void OnDisable()
    {
        skull.OnInteract.RemoveListener(OnTaken);
        // Nothing has been touched yet, or it is all over and somebody else's.
        if (state == State.Kneeling)
            return;
        EndHush();
        Mute(false);
        foreach (FlickerLight candle in candles)
            if (candle != null)
                candle.Out = false;
        if (bars != null)
            bars.localPosition = barsAt;
        if (drone != null)
        {
            drone.mute = false;
            drone.volume = droneVolume;
        }
        if (state == State.Coming)
            state = State.Standing;
    }

    void Kneel()
    {
        state = State.Kneeling;
        figure.gameObject.SetActive(true);
        figure.transform.SetPositionAndRotation(kneelsAt.position, kneelsAt.rotation);
        figure.Relax();
        figure.Kneel = 1f;
        figure.Bow = bow;
        figure.Hold(HoodedFigure.Side.Left, 1f);
        figure.Hold(HoodedFigure.Side.Right, 1f);
        figure.Grip(HoodedFigure.Side.Left, 0.5f);
        figure.Grip(HoodedFigure.Side.Right, 0.35f);
    }

    // As he is once it is over: also how a saved game finds him.
    void Stand()
    {
        state = State.Standing;
        figure.gameObject.SetActive(true);
        figure.Relax();
        figure.transform.SetPositionAndRotation(standsAt.position, standsAt.rotation);
        PutArms(1f, 0f);
        Freeze();
        for (int i = 0; i < candles.Length; i++)
            candles[i].Out = i >= comeBack;
        glow = 1f;
        if (drone != null)
            drone.volume = droneVolume * 0.6f;
    }

    void Freeze()
    {
        figure.Still = 1f;
        figure.Grip(HoodedFigure.Side.Left, 0.3f);
        figure.Spread(HoodedFigure.Side.Left, 0.35f);
        figure.Grip(HoodedFigure.Side.Right, 0.12f);
        figure.Spread(HoodedFigure.Side.Right, 0.6f);
    }

    void OnTaken()
    {
        if (state == State.Kneeling && !IsOver())
            StartCoroutine(Run());
    }

    IEnumerator Run()
    {
        state = State.Coming;
        foreach (FlickerLight candle in candles)
            candle.Out = true;
        hushing = true;
        WindController.Hush = hush = 1f;
        if (drone != null)
            drone.mute = true;
        Mute(true);
        for (float t = 0f; t < silence; t += Time.deltaTime)
            yield return null;
        Mute(false);

        // Nobody there to see it: he simply stands there when they look.
        if (!IsInRoom())
        {
            Stand();
            if (drone != null)
                drone.mute = false;
            EndHush();
            yield break;
        }

        figure.Relax();
        if (slam != null)
            atBars.PlayOneShot(slam, volume);
        foreach (ParticleSystem puff in dust)
            puff.Play();
        fear.Scare(fright);
        watched = eyes.position;
        Vector3 back = standsAt.position - standsAt.forward * 0.4f;
        for (float t = 0f; t < strain + 0.15f; t += Time.deltaTime)
        {
            // There in a tenth of a second. The bars throw him back a hand's breadth, and he is on them again.
            float hit = Mathf.Clamp01(t / 0.09f), after = Mathf.Max(0f, t - 0.09f);
            float recoil = 0.09f * Mathf.Exp(-after * 7f) * Mathf.Sin(Mathf.Min(after * 14f, Mathf.PI));
            float effort = 1f - Mathf.Clamp01((t - strain) / 0.15f);
            float push = (0.5f + 0.5f * Mathf.Sin(t * 10.5f)) * 0.035f * effort * Mathf.Clamp01(after * 3f);
            var shudder = new Vector3(0f, 0f, Mathf.PerlinNoise(t * 24f, 3.3f) - 0.5f) * (0.018f * effort);
            figure.transform.SetPositionAndRotation(Vector3.Lerp(back, standsAt.position, hit * hit) + standsAt.forward * (push - recoil) + standsAt.rotation * shudder,
                standsAt.rotation * Quaternion.Euler(7f * effort, 0f, 4f * effort * Mathf.Sin(t * 6.3f)));
            // The arms come through a moment before he stops.
            PutArms(Mathf.Clamp01(t / 0.07f), effort);
            // Hands closing on air, one after the other.
            Clutch(HoodedFigure.Side.Left, t, 0f, effort);
            Clutch(HoodedFigure.Side.Right, t, 0.21f, effort);
            figure.Still = 1f - effort;
            watched = eyes.position;
            figure.LookAt(watched, Mathf.Clamp01(t / 0.2f));
            if (bars != null)
                bars.localPosition = barsAt + new Vector3(Mathf.Sin(t * 97f), 0.4f * Mathf.Sin(t * 83f + 1f), Mathf.Sin(t * 71f + 2f)) * (0.012f * Mathf.Exp(-t * 6f) + 0.0012f * effort);
            yield return null;
        }
        if (bars != null)
            bars.localPosition = barsAt;
        figure.transform.SetPositionAndRotation(standsAt.position, standsAt.rotation);
        Freeze();
        state = State.Standing;

        // Some of the light comes back, and shows that he is still there.
        yield return new WaitForSeconds(Mathf.Max(0f, darkFor - strain - 0.15f));
        for (int i = 0; i < Mathf.Min(comeBack, candles.Length); i++)
        {
            candles[i].Out = false;
            for (float t = 0f; t < 0.5f; t += Time.deltaTime)
            {
                glow = Mathf.Max(glow, t);
                yield return null;
            }
        }
        if (drone != null)
            drone.mute = false;
        for (float t = 0f; t < 4f; t += Time.deltaTime)
        {
            glow = Mathf.MoveTowards(glow, 1f, Time.deltaTime);
            if (drone != null)
                drone.volume = droneVolume * 0.6f * t / 4f;
            // Another scene may have taken over the silence by now. Then it is theirs to end.
            if (hushing && Mathf.Approximately(WindController.Hush, hush))
                WindController.Hush = hush = 1f - t / 4f;
            else
                hushing = false;
            yield return null;
        }
        EndHush();
    }

    // Both arms out through the bars, the hands turned to wherever the player is.
    void PutArms(float weight, float effort)
    {
        Out(HoodedFigure.Side.Left, leftOut, 1.3f);
        Out(HoodedFigure.Side.Right, rightOut, 4.1f);

        void Out(HoodedFigure.Side side, Transform at, float seed)
        {
            Vector3 way = (eyes.position - at.position).normalized;
            Quaternion turn = Quaternion.RotateTowards(at.rotation, Quaternion.LookRotation(way, at.up), state == State.Coming ? aims : 0f);
            // A finger's length further with every pull.
            float more = 0.05f * effort * Mathf.Sin(Time.time * 9f + seed);
            Vector3 shake = new Vector3(Mathf.PerlinNoise(Time.time * 17f, seed), Mathf.PerlinNoise(Time.time * 19f, seed + 9f), 0f) - new Vector3(0.5f, 0.5f, 0f);
            figure.Reach(side, new Pose(at.position + way * more + shake * (0.03f * effort), turn), weight);
        }
    }

    void Clutch(HoodedFigure.Side side, float t, float late, float effort)
    {
        float shut = Mathf.Pow(Mathf.Max(0f, Mathf.Sin((t - late - 0.14f) * 11.5f)), 0.7f) * effort;
        figure.Grip(side, shut);
        figure.Spread(side, 1f - shut);
    }

    bool IsInRoom()
    {
        Vector3 spot = room.InverseTransformPoint(eyes.position);
        return Mathf.Abs(spot.x) < 0.5f && Mathf.Abs(spot.y) < 0.5f && Mathf.Abs(spot.z) < 0.5f;
    }

    void Update()
    {
        if (state == State.Kneeling)
            return;
        if (IsOver())
        {
            StopAllCoroutines();
            enabled = false;
            return;
        }
        if (state != State.Standing || !IsInRoom())
            return;
        // Nothing of him moves but the hood, and that comes after them slowly.
        watched = Vector3.Lerp(watched, eyes.position, 1f - Mathf.Exp(-1.3f * Time.deltaTime));
        figure.LookAt(watched, 1f);
    }

    // After FlickerLight has set them.
    void LateUpdate()
    {
        if (state == State.Kneeling)
            return;
        for (int i = 0; i < Mathf.Min(comeBack, flames.Length); i++)
            flames[i].intensity *= weaker * glow;
    }

    void Mute(bool mute)
    {
        foreach (AudioSource voice in voices)
            if (voice != null)
                voice.mute = mute;
    }

    void EndHush()
    {
        if (hushing && Mathf.Approximately(WindController.Hush, hush))
            WindController.Hush = 0f;
        hushing = false;
    }

    void OnDrawGizmosSelected()
    {
        Gizmos.color = new Color(1f, 0.5f, 0.2f);
        foreach (Transform at in new[] { leftOut, rightOut })
        {
            if (at == null)
                continue;
            Gizmos.DrawWireSphere(at.position, 0.04f);
            Gizmos.DrawRay(at.position, at.forward * 0.2f);
        }
        if (standsAt != null)
            Gizmos.DrawWireCube(standsAt.position + Vector3.up, new Vector3(0.6f, 2f, 0.6f));
        if (room == null)
            return;
        Gizmos.matrix = room.localToWorldMatrix;
        Gizmos.DrawWireCube(Vector3.zero, Vector3.one);
    }
}
