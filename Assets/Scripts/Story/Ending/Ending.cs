using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using UnityEngine.SceneManagement;

/// <summary>The last scene. It plays the drive, and then the credits: pictures that are cut on the bars of the hymn, the roll and the
/// name of the game. After that it goes back to the main menu.</summary>
public class Ending : TimedScene
{
    /// <summary>One bar of the hymn, in seconds: four beats, 69 a minute.</summary>
    public const float Bar = 240f / 69f;

    [Tooltip("Played first. The credits begin when it ends.")]
    [SerializeField] Drive drive;
    [SerializeField] string menuScene = "SampleScene";

    [Header("Picture")]
    [SerializeField] Camera view;
    [Tooltip("Blurs what is out of focus. Its profile must have Depth Of Field. Only on during the pictures.")]
    [SerializeField] Volume lens;
    [SerializeField] CinemaScreen screen;
    [SerializeField] Daylight daylight;
    [Tooltip("In order.")]
    [SerializeField] CreditShot[] shots = {};
    [Tooltip("Seconds of black after the crash.")]
    [SerializeField] float black = 0.5f;
    [SerializeField] CreditRoll roll;
    [Tooltip("How long the roll takes, in bars.")]
    [SerializeField] int rollBars = 11;
    [Tooltip("The name of the game, on the last chord.")]
    [SerializeField] CreditTitle lastCard;
    [SerializeField] float lastCardTime = 7.5f;

    [Header("Sound")]
    [SerializeField] AudioSource music;

    DepthOfField focus;

    /// <summary>True goes straight to the credits. For trying them out.</summary>
    public static bool StartWithCredits { get; set; }

    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
    static void ResetStatics() => StartWithCredits = false;

    public override float Length => ShotsLength() + rollBars * Bar + lastCardTime;

    float ShotsLength()
    {
        float length = 0f;
        foreach (CreditShot shot in shots)
            length += shot.Length;
        return length;
    }

    void Start()
    {
        Cursor.lockState = CursorLockMode.Locked;
        Cursor.visible = false;
        Ended += () => SceneManager.LoadScene(menuScene);
        if (StartWithCredits || drive == null)
        {
            Begin();
            return;
        }
        Undress();
        drive.Ended += Begin;
        drive.Play();
    }

    void Begin()
    {
        if (drive != null)
        {
            drive.Ended -= Begin;
            drive.Stop();
            drive.gameObject.SetActive(false);
        }
        music.Play();
        Play();
    }

    // The music is the clock. Its position moves in small jumps, so time runs by itself and is only nudged towards it.
    protected override float Next(float now)
    {
        now += Time.deltaTime;
        if (!music.isPlaying)
            return now;
        float heard = music.timeSamples / (float)music.clip.frequency, off = heard - now;
        return Mathf.Abs(off) > 0.12f ? heard : now + off * (1f - Mathf.Exp(-3f * Time.deltaTime));
    }

    public override void Show(float time)
    {
        if (Application.isPlaying && time < black && shots.Length > 0)
        {
            WarmUp(time);
            return;
        }
        float start = 0f;
        CreditShot current = null;
        foreach (CreditShot shot in shots)
        {
            if (time < start + shot.Length)
            {
                current = shot;
                break;
            }
            start += shot.Length;
        }
        foreach (CreditShot shot in shots)
            if (shot != current)
            {
                shot.Dress(false);
                if (shot.Title != null)
                    shot.Title.Hide();
            }
        lens.enabled = current != null;
        if (current != null)
        {
            current.Dress(true);
            current.Show(time - start, daylight);
            Aim(current.At(time - start));
        }
        float rollLength = rollBars * Bar;
        roll.Show(current != null ? -1f : time - start, rollLength);
        lastCard.Show(current != null ? -1f : time - start - rollLength, lastCardTime);
        screen.Bars = 1f;
        screen.Black = current == null || time < black ? 1f : 0f;
    }

    // Under the first black every set is drawn once, so that no cut has to wait for the graphics card later.
    void WarmUp(float time)
    {
        Undress();
        CreditShot shot = shots[Mathf.Clamp((int)(time / black * shots.Length), 0, shots.Length - 1)];
        shot.Dress(true);
        Aim(shot.At(shot.Length * 0.5f));
        screen.Black = 1f;
    }

    void Undress()
    {
        foreach (CreditShot shot in shots)
        {
            shot.Dress(false);
            if (shot.Title != null)
                shot.Title.Hide();
        }
        roll.Show(-1f, 1f);
        lastCard.Show(-1f, 1f);
        lens.enabled = false;
    }

    void Aim(CreditShot.Frame frame)
    {
        view.transform.SetPositionAndRotation(frame.position, frame.rotation);
        view.fieldOfView = frame.lens;
        // In the game a copy, so that the asset stays as it is.
        if (focus == null)
            (Application.isPlaying ? lens.profile : lens.sharedProfile).TryGet(out focus);
        focus.focusDistance.Override(frame.focus);
        focus.aperture.Override(frame.aperture);
        // The same lens as the picture, on film 24 mm high.
        focus.focalLength.Override(Mathf.Clamp(12f / Mathf.Tan(frame.lens * 0.5f * Mathf.Deg2Rad), 1f, 300f));
    }
}
