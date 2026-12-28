using System.Collections.Generic;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.UI;

/// <summary>The reading screen. Holds the player still while a book is open, but the game doesn't pause.</summary>
public class BookReader : MonoBehaviour
{
    [SerializeField] CanvasGroup screen;
    [Tooltip("Shown for books, hidden for single sheets.")]
    [SerializeField] GameObject bookPages;
    [SerializeField] GameObject sheetPage;
    [SerializeField] Text title;
    [SerializeField] Text leftText;
    [SerializeField] Text rightText;
    [SerializeField] Text sheetText;
    [SerializeField] Text footer;
    [SerializeField] FirstPersonController player;
    [SerializeField] AudioSource pageSound;
    [SerializeField] float fadeTime = 0.2f;

    static BookReader current;

    InputAction interact, move;
    IReadOnlyList<string> pages; // null while shut
    bool singleSheet;
    int page, openedFrame;
    bool releasePlayer, stickHeld;

    /// <summary>True while the player is reading.</summary>
    public static bool IsOpen => current != null && current.pages != null;

    int PagesShown => singleSheet ? 1 : 2;

    void Awake()
    {
        current = this;
        interact = InputSystem.actions.FindAction("Player/Interact", throwIfNotFound: true);
        move = InputSystem.actions.FindAction("Player/Move", throwIfNotFound: true);
        screen.alpha = 0f;
        screen.gameObject.SetActive(false);
    }

    void OnDestroy()
    {
        if (current == this)
            current = null;
    }

    public static void Open(BookText text) => Open(text.title, text.pages, text.singleSheet);

    /// <param name="page">The page to open at, counted from 0. A book opens at the pair that page is in.</param>
    public static void Open(string title, IReadOnlyList<string> pages, bool singleSheet, int page = 0)
    {
        if (current == null)
        {
            Debug.LogWarning("There is no BookReader in the scene, so the book can't be shown.");
            return;
        }
        current.Show(title, pages, singleSheet, page);
    }

    void Show(string heading, IReadOnlyList<string> text, bool sheet, int first)
    {
        title.text = heading;
        pages = text;
        singleSheet = sheet;
        page = first - first % PagesShown;
        openedFrame = Time.frameCount;
        releasePlayer = false;
        stickHeld = true; // ignore a walking key that is already down
        player.InputBlocked = true;
        screen.gameObject.SetActive(true);
        Refresh();
    }

    public static void Close()
    {
        if (IsOpen)
            current.Hide();
    }

    void Hide()
    {
        pages = null;
        releasePlayer = true;
    }

    // Runs after the player controller, so the key that closes a book isn't also read as "let go of the mouse".
    void LateUpdate()
    {
        if (pages != null)
            ReadKeys();
        else if (releasePlayer)
        {
            releasePlayer = false;
            player.InputBlocked = false;
        }

        float target = pages != null ? 1f : 0f;
        if (!Mathf.Approximately(screen.alpha, target))
            screen.alpha = Mathf.MoveTowards(screen.alpha, target, Time.deltaTime / fadeTime);
        else if (target == 0f && screen.gameObject.activeSelf)
            screen.gameObject.SetActive(false);
    }

    void ReadKeys()
    {
        if (Time.frameCount == openedFrame)
            return;
        Keyboard keyboard = Keyboard.current;
        if (interact.WasPressedThisFrame() || (keyboard != null && keyboard.escapeKey.wasPressedThisFrame))
        {
            Hide();
            return;
        }

        float sideways = move.ReadValue<Vector2>().x;
        bool held = Mathf.Abs(sideways) > 0.5f;
        if (held && !stickHeld)
            Turn(sideways > 0f ? 1 : -1);
        stickHeld = held;
    }

    void Turn(int direction)
    {
        int next = page + direction * PagesShown;
        if (next < 0 || next >= pages.Count)
            return;
        page = next;
        if (pageSound != null)
        {
            pageSound.pitch = Random.Range(0.92f, 1.1f);
            pageSound.Play();
        }
        Refresh();
    }

    void Refresh()
    {
        bookPages.SetActive(!singleSheet);
        sheetPage.SetActive(singleSheet);
        if (singleSheet)
            sheetText.text = PageAt(page);
        else
        {
            leftText.text = PageAt(page);
            rightText.text = PageAt(page + 1);
        }
        bool more = pages.Count > PagesShown;
        footer.text = more ? "A / D  turn the page          E  close" : "E  close";
    }

    string PageAt(int index) => index < pages.Count ? pages[index] : "";
}
