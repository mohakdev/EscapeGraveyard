using System.Collections;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.InputSystem;
using UnityEngine.SceneManagement;
using UnityEngine.UI;

/// <summary>He has caught the player. Black, two lines that soak in like ink, and then: try again, or the main menu. Goes on a full-screen canvas
/// of its own, above the pause menu. The game isn't paused, but nobody is left in it to do anything.</summary>
public class DeathScreen : MonoBehaviour
{
    [Tooltip("Everything on this screen. Off until it is needed.")]
    [SerializeField] GameObject screen;
    [Tooltip("Covers the whole screen, behind the rest.")]
    [SerializeField] Graphic black;

    [Header("Words")]
    [Tooltip("YOU DIED")]
    [SerializeField] Text title;
    [Tooltip("One man, no papers. Drawer 4.")]
    [SerializeField] Text line;
    [Tooltip("Uses the shader Graveyard/Ink.")]
    [SerializeField] Material ink;
    [Tooltip("On the parent of both, so that they can fade together.")]
    [SerializeField] CanvasGroup words;
    [Tooltip("Seconds of black before the title, and from then until the line below it.")]
    [SerializeField] float titleAt = 0.9f, lineAfter = 1.7f;
    [Tooltip("Seconds until each has soaked in.")]
    [SerializeField] float soakTime = 2.2f;

    [Header("Buttons")]
    [Tooltip("On the parent of both.")]
    [SerializeField] CanvasGroup buttons;
    [SerializeField] Button tryAgain;
    [SerializeField] Button toMenu;
    [Tooltip("Seconds until they appear. A key brings them sooner.")]
    [SerializeField] float buttonsAt = 4f;
    [SerializeField] float fadeTime = 0.7f;

    [Header("Where to")]
    [Tooltip("Both must be in the build's scene list.")]
    [SerializeField] string gameScene = "Graveyard";
    [SerializeField] string menuScene = "SampleScene";
    [Tooltip("Seconds from black after trying again.")]
    [SerializeField] float wakeTime = 1.4f;

    [Header("Sound")]
    [SerializeField] AudioSource sounds;
    [SerializeField] AudioClip tone;
    [SerializeField, Range(0f, 1f)] float volume = 0.8f;
    [Tooltip("Seconds until everything else has faded out.")]
    [SerializeField] float quietTime = 1.2f;

    static readonly int SoakId = Shader.PropertyToID("_Soak");
    static DeathScreen current;
    static bool wasDead;

    InputActionMap controls;
    Material titleInk, lineInk;
    GameObject lastSelected;
    float shown;
    bool open, choosing, leaving;

    /// <summary>True from the player's death until the scene is loaded again. Nothing else may open then.</summary>
    public static bool IsOpen => current != null && current.open;

    // The editor keeps static values between runs, so clear them.
    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
    static void Clear()
    {
        current = null;
        wasDead = false;
    }

    void Awake()
    {
        current = this;
        controls = InputSystem.actions.FindActionMap("Player", throwIfNotFound: true);
        tryAgain.onClick.AddListener(TryAgain);
        toMenu.onClick.AddListener(() => Leave(menuScene));
        titleInk = Soaking(title);
        lineInk = Soaking(line);
        words.alpha = 0f;
        ShowButtons(0f);
        Darken(0f);
        if (!wasDead)
            return;
        // Tried again: out of the same black.
        wasDead = false;
        StartCoroutine(Wake());
    }

    Material Soaking(Text text)
    {
        var copy = new Material(ink);
        copy.SetFloat(SoakId, 0f);
        text.material = copy;
        return copy;
    }

    void OnDestroy()
    {
        if (current == this)
            current = null;
        Destroy(titleInk);
        Destroy(lineInk);
        if (!open)
            return;
        // These outlast the scene.
        controls.Enable();
        GameSettings.Volume = GameSettings.Volume;
    }

    IEnumerator Wake()
    {
        Darken(1f);
        yield return null; // the first frame of a scene takes long
        for (float t = 0f; t < wakeTime && !open; t += Time.deltaTime)
        {
            Darken(1f - Mathf.SmoothStep(0f, 1f, t / wakeTime));
            yield return null;
        }
        if (!open)
            Darken(0f);
    }

    void Darken(float amount)
    {
        screen.SetActive(amount > 0f);
        Color colour = black.color;
        colour.a = Mathf.Clamp01(amount);
        black.color = colour;
    }

    /// <summary>Lets the picture go dark, 0 to 1, while a hand closes over the eyes. Show has to follow.</summary>
    public static void Cover(float amount)
    {
        if (current != null && !current.open)
            current.Darken(amount);
    }

    /// <summary>The player is dead.</summary>
    public static void Show()
    {
        if (current != null)
        {
            current.Open();
            return;
        }
        Debug.LogWarning("There is no DeathScreen in the scene, so the player starts again at once.");
        Story.Retry();
        SceneManager.LoadScene(SceneManager.GetActiveScene().name);
    }

    void Open()
    {
        if (open)
            return;
        open = true;
        Darken(1f);
        words.alpha = 1f;
        controls.Disable();
        if (tone == null)
            return;
        // Everything else is turned down through the listener, so this has to go round it.
        sounds.ignoreListenerVolume = true;
        sounds.PlayOneShot(tone, volume * GameSettings.Volume * GameSettings.Volume);
    }

    void Update()
    {
        if (!open)
            return;
        shown += Time.deltaTime;
        float loud = GameSettings.Volume * GameSettings.Volume;
        AudioListener.volume = loud * (1f - Mathf.Clamp01(shown / Mathf.Max(quietTime, 0.01f)));
        titleInk.SetFloat(SoakId, Mathf.Clamp01((shown - titleAt) / soakTime));
        lineInk.SetFloat(SoakId, Mathf.Clamp01((shown - titleAt - lineAfter) / soakTime));
        if (leaving)
            return;
        // Those who have read it before needn't wait.
        if (!choosing && (shown >= buttonsAt || (shown > titleAt && AnyKey())))
        {
            choosing = true;
            shown = Mathf.Max(shown, titleAt + lineAfter);
            Cursor.lockState = CursorLockMode.None;
            Cursor.visible = true;
            ShowButtons(0.01f);
            buttons.interactable = false; // not with the key that brought them
        }
        else if (choosing)
        {
            ShowButtons(Mathf.MoveTowards(buttons.alpha, 1f, Time.deltaTime / fadeTime));
            buttons.interactable = buttons.alpha > 0.35f;
            if (buttons.interactable)
                KeepSelection();
        }
    }

    void ShowButtons(float amount)
    {
        buttons.gameObject.SetActive(amount > 0f);
        buttons.alpha = amount;
        buttons.blocksRaycasts = amount > 0.35f;
    }

    static bool AnyKey() => (Keyboard.current != null && Keyboard.current.anyKey.wasPressedThisFrame)
        || (Mouse.current != null && Mouse.current.leftButton.wasPressedThisFrame)
        || (Gamepad.current != null && (Gamepad.current.buttonSouth.wasPressedThisFrame || Gamepad.current.startButton.wasPressedThisFrame));

    // Something must stay selected, or the keyboard and gamepad have nowhere to move from.
    void KeepSelection()
    {
        EventSystem system = EventSystem.current;
        if (system == null)
            return;
        GameObject now = system.currentSelectedGameObject;
        if (now != null && now.activeInHierarchy)
            lastSelected = now;
        else
            system.SetSelectedGameObject(lastSelected != null ? lastSelected : tryAgain.gameObject);
    }

    void TryAgain()
    {
        if (leaving)
            return;
        Story.Retry();
        wasDead = true;
        Leave(gameScene);
    }

    void Leave(string scene)
    {
        if (leaving)
            return;
        leaving = true;
        StartCoroutine(Load(scene));
    }

    IEnumerator Load(string scene)
    {
        // Loads behind the fade, and switches once the words are gone.
        AsyncOperation load = SceneManager.LoadSceneAsync(scene);
        if (load != null)
            load.allowSceneActivation = false;
        buttons.interactable = false;
        for (float t = 0f; t < fadeTime; t += Time.deltaTime)
        {
            words.alpha = buttons.alpha = 1f - t / fadeTime;
            yield return null;
        }
        words.alpha = buttons.alpha = 0f;
        if (load != null)
        {
            load.allowSceneActivation = true;
            yield break;
        }
        // Unity has already logged why it couldn't load. Don't leave the player on a black screen.
        wasDead = false;
        leaving = false;
        words.alpha = 1f;
        ShowButtons(1f);
        buttons.interactable = true;
    }
}
