using System.Collections;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.InputSystem.UI;
using UnityEngine.SceneManagement;
using UnityEngine.UI;

/// <summary>What the main menu and the pause menu share: pages, keeping something selected, and fading to another scene.
/// Runs on real time, so it works while the game is paused.</summary>
public abstract class MenuScreen : MonoBehaviour
{
    [Header("Options page")]
    [SerializeField] CanvasGroup optionsPage;
    [SerializeField] OptionsMenu options;
    [SerializeField] Button closeOptions;
    [Tooltip("Selected when the options open.")]
    [SerializeField] Selectable firstOption;

    [Header("Fades")]
    [Tooltip("Black image over everything.")]
    [SerializeField] CanvasGroup blackout;
    [SerializeField] float fadeOutTime = 1.8f;
    [SerializeField] float pageFadeTime = 0.2f;

    [Header("Sounds")]
    [SerializeField] AudioSource sounds;
    [SerializeField] AudioClip pageSound;

    CanvasGroup page;
    GameObject lastSelected;
    Coroutine fade;

    /// <summary>True from choosing to leave until the next scene takes over.</summary>
    protected bool Leaving { get; private set; }

    /// <summary>The page that is showing, or null.</summary>
    protected CanvasGroup Page => page;

    protected virtual void Awake()
    {
        sounds.ignoreListenerPause = true;
        closeOptions.onClick.AddListener(Back);
        optionsPage.gameObject.SetActive(false);
    }

    /// <summary>Goes back one page.</summary>
    protected abstract void Back();

    protected void OpenOptions() => Open(optionsPage, firstOption);

    /// <summary>Shows a page in place of the current one.</summary>
    protected void Open(CanvasGroup next, Selectable first, bool sound = true)
    {
        if (page != null)
            page.gameObject.SetActive(false);
        page = next;
        page.alpha = 0f;
        page.gameObject.SetActive(true);
        first.Select();
        if (sound)
            PlaySound(pageSound);
    }

    protected void ClosePage()
    {
        page.gameObject.SetActive(false);
        page = null;
        lastSelected = null;
        EventSystem.current.SetSelectedGameObject(null);
    }

    /// <summary>Call every frame while a page is showing.</summary>
    protected void UpdatePage()
    {
        if (page.alpha < 1f)
            page.alpha = Mathf.MoveTowards(page.alpha, 1f, Time.unscaledDeltaTime / pageFadeTime);
        if (Leaving)
            return;
        KeepSelection();
        var input = EventSystem.current.currentInputModule as InputSystemUIInputModule;
        if (input == null || !input.cancel.action.WasPressedThisFrame())
            return;
        if (options.IsConfirming)
            options.Revert();
        else
            Back();
    }

    // Something must stay selected, or the keyboard and gamepad have nowhere to move from.
    void KeepSelection()
    {
        GameObject current = EventSystem.current.currentSelectedGameObject;
        if (current != null && current.activeInHierarchy)
            lastSelected = current;
        else if (lastSelected != null && lastSelected.activeInHierarchy)
            EventSystem.current.SetSelectedGameObject(lastSelected);
        else
            page.GetComponentInChildren<Selectable>().Select();
    }

    /// <summary>Fades to black and switches to another scene.</summary>
    protected void Leave(string scene, AudioClip sound = null)
    {
        if (Leaving)
            return;
        Leaving = true;
        PlaySound(sound);
        StartCoroutine(Load(scene));
    }

    IEnumerator Load(string scene)
    {
        // Loads behind the fade, and switches once the screen is black.
        AsyncOperation load = SceneManager.LoadSceneAsync(scene);
        if (load != null)
            load.allowSceneActivation = false;
        yield return StartFade(1f, fadeOutTime);
        if (load != null)
        {
            load.allowSceneActivation = true;
            yield break;
        }
        // Unity has already logged why it couldn't load. Don't leave the player on a black screen.
        Leaving = false;
        yield return StartFade(0f, pageFadeTime);
    }

    /// <summary>Fades the black image to this strength, in place of any fade already running.</summary>
    protected Coroutine StartFade(float to, float time)
    {
        if (fade != null)
            StopCoroutine(fade);
        return fade = StartCoroutine(Fade(to, time));
    }

    IEnumerator Fade(float to, float time)
    {
        float from = blackout.alpha;
        blackout.blocksRaycasts = to > 0f;
        for (float t = 0f; t < 1f; t += Time.unscaledDeltaTime / time)
        {
            SetBlackout(Mathf.Lerp(from, to, t));
            yield return null;
        }
        SetBlackout(to);
    }

    protected virtual void SetBlackout(float amount) => blackout.alpha = amount;

    void PlaySound(AudioClip clip)
    {
        if (clip != null)
            sounds.PlayOneShot(clip);
    }
}
