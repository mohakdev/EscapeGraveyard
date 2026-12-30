using System;
using System.Collections;
using UnityEngine;

/// <summary>An old television with the late news on it: it comes on through a storm of snow, the newsreader's mouth follows her voice,
/// and its light flickers in the room.</summary>
public class Television : MonoBehaviour
{
    [Serializable]
    struct Report
    {
        public AudioClip voice;
        [Tooltip("Empty shows the newsreader.")]
        public Texture2D picture;
        public Texture2D caption;
        [Tooltip("What the picture's light looks like in the room.")]
        public Color light;
    }

    [SerializeField] Report[] reports = {};
    [Tooltip("The newsreader with her mouth shut, and then wider and wider open.")]
    [SerializeField] Texture2D[] mouths = {};
    [SerializeField] Texture2D eyesShut;
    [SerializeField] Texture2D ticker;

    [Header("Set")]
    [Tooltip("Has the TV Screen material.")]
    [SerializeField] Renderer screen;
    [SerializeField] Light glow;
    [Tooltip("The newsreader's voice.")]
    [SerializeField] AudioSource speaker;
    [Tooltip("Everything else the set makes: clicks, snow.")]
    [SerializeField] AudioSource hiss;
    [Tooltip("On the speaker. Closes as the player walks away.")]
    [SerializeField] AudioLowPassFilter tone;

    [Header("Sounds")]
    [SerializeField] AudioClip switchOn;
    [Tooltip("The snow storm before the picture comes. The news begins as it ends.")]
    [SerializeField] AudioClip glitch;
    [SerializeField] AudioClip snow;
    [SerializeField] AudioClip switchOff;

    static readonly int PictureId = Shader.PropertyToID("_MainTex"), CaptionId = Shader.PropertyToID("_Caption"), TickerId = Shader.PropertyToID("_Ticker"),
        PowerId = Shader.PropertyToID("_Power"), SnowId = Shader.PropertyToID("_Snow"), RollId = Shader.PropertyToID("_Roll"), TearId = Shader.PropertyToID("_Tear");

    Material picture;
    Loudness[] lips;
    int showing = -1, mouth;
    float power, trouble, jump, roll, blinkAt, mouthAt, glowStrength, speakerVolume;
    Color light = Color.white;

    public bool IsOn { get; private set; }

    /// <summary>Middle of the picture.</summary>
    public Vector3 Middle => screen.bounds.center;

    /// <summary>How loud the news is, 0 to 1.</summary>
    public float Volume { get; set; } = 1f;

    /// <summary>0 a good picture, 1 nothing but snow.</summary>
    public float Trouble
    {
        get => trouble;
        set => trouble = Mathf.Clamp01(value);
    }

    void Awake()
    {
        picture = screen.material;
        picture.SetFloat(PowerId, 0f);
        glowStrength = glow.intensity;
        speakerVolume = speaker.volume;
        glow.enabled = false;
        lips = new Loudness[reports.Length];
        for (int i = 0; i < reports.Length; i++)
            lips[i] = new Loudness(reports[i].voice);
    }

    void OnDestroy() => Destroy(picture);

    /// <summary>Switches it on. Runs until the picture is there and the news can begin.</summary>
    public IEnumerator SwitchOn()
    {
        IsOn = true;
        glow.enabled = true;
        picture.SetTexture(TickerId, ticker);
        picture.SetTexture(CaptionId, Texture2D.blackTexture);
        hiss.PlayOneShot(switchOn);
        hiss.PlayOneShot(glitch);
        float next = 0f;
        for (float t = 0f; t < glitch.length; t += Time.deltaTime)
        {
            power = Mathf.Clamp01(t / 0.55f);
            if (t >= next)
            {
                // Scraps of pictures come through and are lost again, longer towards the end.
                float near = t / glitch.length;
                next = t + UnityEngine.Random.Range(0.05f, 0.16f + 0.1f * near);
                trouble = UnityEngine.Random.value < 0.25f + 0.5f * near ? UnityEngine.Random.Range(0.25f, 0.6f) : 1f;
                jump = UnityEngine.Random.Range(-0.5f, 0.5f) * (1f - 0.6f * near);
                Report scrap = reports[UnityEngine.Random.Range(0, reports.Length)];
                picture.SetTexture(PictureId, scrap.picture != null ? scrap.picture : mouths[0]);
            }
            yield return null;
        }
        power = 1f;
        trouble = 0f;
        jump = 0f;
        roll = 0f;
    }

    /// <summary>Reads out one report, counted from 0. Runs until she has finished.</summary>
    public IEnumerator Read(int number)
    {
        Report report = reports[number];
        showing = number;
        light = report.light;
        picture.SetTexture(CaptionId, report.caption);
        if (report.picture != null)
            picture.SetTexture(PictureId, report.picture);
        else
            Face(mouths[0]);
        blinkAt = Time.time + 1.4f;
        roll = 0.06f; // the picture jumps a little at the cut
        speaker.clip = report.voice;
        speaker.Play();
        // Game time, so it waits along with the voice while the game is paused.
        for (float t = 0f; t < report.voice.length && IsOn; t += Time.deltaTime)
            yield return null;
        if (showing == number)
            Face(mouths[0]);
    }

    /// <summary>The station is lost in snow over this many seconds.</summary>
    public IEnumerator BreakUp(float seconds)
    {
        hiss.clip = snow;
        hiss.loop = true;
        hiss.Play();
        float from = trouble;
        for (float t = 0f; t < 1f && IsOn; t += Time.deltaTime / seconds)
        {
            trouble = Mathf.Lerp(from, 1f, t);
            jump = Mathf.Sin(t * 23f) * 0.25f * t;
            yield return null;
        }
    }

    /// <summary>Off at once, in the middle of a word.</summary>
    public void SwitchOff()
    {
        if (!IsOn)
            return;
        IsOn = false;
        speaker.Stop();
        hiss.Stop();
        hiss.loop = false;
        hiss.PlayOneShot(switchOff);
    }

    void Update()
    {
        if (!IsOn)
            power = Mathf.MoveTowards(power, 0f, Time.deltaTime / 0.22f);
        glow.enabled = power > 0.01f;
        if (!glow.enabled && !IsOn)
        {
            picture.SetFloat(PowerId, 0f);
            return;
        }
        if (speaker.isPlaying && reports[showing].picture == null)
            Talk();

        roll = Mathf.MoveTowards(roll, 0f, Time.deltaTime * 0.25f);
        picture.SetFloat(PowerId, power);
        picture.SetFloat(RollId, roll + jump);
        picture.SetFloat(TearId, Mathf.Clamp01(trouble * 1.2f + roll * 3f));
        picture.SetFloat(SnowId, trouble);
        // Snow is colder than the news, and restless.
        float flicker = 0.88f + 0.12f * Mathf.PerlinNoise(Time.time * 9f, 3f) - 0.45f * trouble * Mathf.PerlinNoise(Time.time * 31f, 7f);
        glow.color = Color.Lerp(light, new Color(0.66f, 0.76f, 1f), trouble);
        glow.intensity = glowStrength * power * flicker;

        speaker.volume = speakerVolume * Volume * (1f - 0.85f * trouble);
        hiss.volume = IsOn && hiss.loop ? 0.55f * trouble * Volume : 1f;
        float away = Camera.main != null ? Vector3.Distance(Camera.main.transform.position, transform.position) : 0f;
        tone.cutoffFrequency = Mathf.Lerp(4300f, 1300f, Mathf.InverseLerp(2.6f, 6.5f, away));
    }

    void Talk()
    {
        // About as often as the mouth of somebody filmed for television really changes.
        if (Time.time < mouthAt)
            return;
        mouthAt = Time.time + 0.07f;
        if (Time.time > blinkAt && Time.time < blinkAt + 0.13f)
        {
            Face(eyesShut);
            return;
        }
        if (Time.time >= blinkAt + 0.13f)
            blinkAt = Time.time + UnityEngine.Random.Range(1.6f, 4.2f);
        float loud = lips[showing].At(speaker.time);
        int wide = loud < 0.10f ? 0 : loud < 0.30f ? 1 : loud < 0.58f ? 2 : 3;
        // One step at a time looks like speaking; jumping from shut to wide looks like a puppet.
        mouth = wide > mouth ? mouth + 1 : wide < mouth ? mouth - 1 : mouth;
        Face(mouths[Mathf.Clamp(mouth, 0, mouths.Length - 1)]);
    }

    void Face(Texture2D face)
    {
        if (showing >= 0 && reports[showing].picture == null)
            picture.SetTexture(PictureId, face);
    }
}
