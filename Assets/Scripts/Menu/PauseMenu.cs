using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.UI;

/// <summary>Stops the game on Esc, or Start on a gamepad, and offers to resume, change options or leave for the main menu.
/// While paused, time and sound stand still and the player's controls are off.</summary>
public class PauseMenu : MenuScreen
{
    [Header("Pause menu")]
    [Tooltip("Scene loaded by Main menu. It must be in the build's scene list.")]
    [SerializeField] string menuScene = "SampleScene";
    [Tooltip("Everything that shows only while paused.")]
    [SerializeField] GameObject screen;
    [SerializeField] CanvasGroup pausePage;
    [SerializeField] Button resume;
    [SerializeField] Button openOptions;
    [SerializeField] Button toMenu;

    [Header("Leave the graveyard?")]
    [SerializeField] CanvasGroup leavePage;
    [SerializeField] Button leave;
    [SerializeField] Button stay;

    InputActionMap controls;

    /// <summary>True while the game is paused. Only needed by scripts that read the mouse or keyboard directly.</summary>
    public static bool IsPaused { get; private set; }

    protected override void Awake()
    {
        base.Awake();
        controls = InputSystem.actions.FindActionMap("Player", throwIfNotFound: true);
        resume.onClick.AddListener(Resume);
        openOptions.onClick.AddListener(OpenOptions);
        toMenu.onClick.AddListener(() => Open(leavePage, stay));
        leave.onClick.AddListener(() => Leave(menuScene));
        stay.onClick.AddListener(Back);
        pausePage.gameObject.SetActive(false);
        leavePage.gameObject.SetActive(false);
        screen.SetActive(false);
    }

    // A scene without a player, such as the ending, has nobody else to hide it.
    void Start() => ShowCursor(false);

    // These outlast the scene, so never leave them stopped.
    void OnDestroy()
    {
        if (IsPaused)
            SetPaused(false);
    }

    void Update()
    {
        if (IsPaused)
        {
            if (StartPressed() && !Leaving)
                Resume();
            else
                UpdatePage();
        }
        // While reading, at a number lock or at the map, Esc leaves that instead. The dead can't pause.
        else if (!BookReader.IsOpen && !CodeLock.IsOpen && !PinMap.IsOpen && !DeathScreen.IsOpen && (StartPressed() || (Keyboard.current != null && Keyboard.current.escapeKey.wasPressedThisFrame)))
            Pause();
    }

    static bool StartPressed() => Gamepad.current != null && Gamepad.current.startButton.wasPressedThisFrame;

    void Pause()
    {
        SetPaused(true);
        ShowCursor(true);
        screen.SetActive(true);
        Open(pausePage, resume);
    }

    void Resume()
    {
        ClosePage();
        screen.SetActive(false);
        SetPaused(false);
        ShowCursor(false);
    }

    protected override void Back()
    {
        if (Page == pausePage)
            Resume();
        else
            Open(pausePage, Page == leavePage ? toMenu : openOptions);
    }

    void SetPaused(bool paused)
    {
        IsPaused = paused;
        Time.timeScale = paused ? 0f : 1f;
        AudioListener.pause = paused;
        if (paused)
            controls.Disable();
        else
            controls.Enable();
    }

    static void ShowCursor(bool show)
    {
        Cursor.lockState = show ? CursorLockMode.None : CursorLockMode.Locked;
        Cursor.visible = show;
    }
}
