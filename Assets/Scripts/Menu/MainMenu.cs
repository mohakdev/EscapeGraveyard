using UnityEngine;
using UnityEngine.UI;

/// <summary>The title screen: starts the game, shows the options and credits, and quits.</summary>
public class MainMenu : MenuScreen
{
    [Header("Main menu")]
    [Tooltip("Scene loaded by Continue. It must be in the build's scene list.")]
    [SerializeField] string gameScene = "Graveyard";
    [Tooltip("Scene loaded by Play and New game: the player's house, which leads to the other one.")]
    [SerializeField] string newGameScene = "Scene0";
    [SerializeField] CanvasGroup mainPage;
    [SerializeField] CanvasGroup creditsPage;
    [Tooltip("Only shown when there is a saved game.")]
    [SerializeField] Button continueGame;
    [SerializeField] Button play;
    [SerializeField] Text playLabel;
    [Tooltip("What Play is called while there is a saved game.")]
    [SerializeField] string playAgainText = "New game";
    [SerializeField] Button openOptions;
    [SerializeField] Button openCredits;
    [SerializeField] Button quit;
    [SerializeField] Button closeCredits;
    [SerializeField] AudioClip playSound;
    [SerializeField] float fadeInTime = 2.5f;

    [Header("Start again?")]
    [SerializeField] CanvasGroup newGamePage;
    [SerializeField] Button startAgain;
    [SerializeField] Button keepSave;

    [Header("Background")]
    [SerializeField] RectTransform background;
    [Tooltip("How far the picture drifts, as a fraction of its size.")]
    [SerializeField, Range(0f, 0.05f)] float drift = 0.012f;
    [Tooltip("Seconds for one slow sway.")]
    [SerializeField] float driftTime = 50f;
    [SerializeField] AudioSource wind;
    [SerializeField, Range(0f, 1f)] float windVolume = 0.4f;

    void Start()
    {
        Cursor.lockState = CursorLockMode.None;
        Cursor.visible = true;

        bool saved = Story.HasSave;
        continueGame.gameObject.SetActive(saved);
        if (saved)
            playLabel.text = playAgainText;

        continueGame.onClick.AddListener(Continue);
        play.onClick.AddListener(() =>
        {
            if (saved)
                Open(newGamePage, keepSave);
            else
                NewGame();
        });
        startAgain.onClick.AddListener(NewGame);
        keepSave.onClick.AddListener(Back);
        openOptions.onClick.AddListener(OpenOptions);
        openCredits.onClick.AddListener(() => Open(creditsPage, closeCredits));
        quit.onClick.AddListener(Quit);
        closeCredits.onClick.AddListener(Back);

        creditsPage.gameObject.SetActive(false);
        newGamePage.gameObject.SetActive(false);
        Open(mainPage, saved ? continueGame : play, sound: false);
        SetBlackout(1f);
        StartFade(0f, fadeInTime);
    }

    void Update()
    {
        float angle = Time.unscaledTime * 2f * Mathf.PI / driftTime;
        Vector2 room = background.rect.size * drift;
        background.anchoredPosition = new Vector2(Mathf.Sin(angle) * room.x, Mathf.Sin(angle * 0.7f) * room.y);
        // Zoomed in just enough that the drift never shows an edge.
        background.localScale = Vector3.one * (1f + 2f * drift + 0.02f * (1f - Mathf.Cos(angle * 0.5f)));
        UpdatePage();
    }

    protected override void Back()
    {
        if (Page != mainPage)
            Open(mainPage, Page == creditsPage ? openCredits : Page == newGamePage ? play : openOptions);
    }

    void NewGame()
    {
        Story.NewGame();
        Leave(newGameScene, playSound);
    }

    void Continue()
    {
        if (Story.Continue())
            Leave(gameScene, playSound);
    }

    protected override void SetBlackout(float amount)
    {
        base.SetBlackout(amount);
        wind.volume = windVolume * (1f - amount);
    }

    void Quit()
    {
        GameSettings.Save();
#if UNITY_EDITOR
        UnityEditor.EditorApplication.isPlaying = false;
#else
        Application.Quit();
#endif
    }
}
