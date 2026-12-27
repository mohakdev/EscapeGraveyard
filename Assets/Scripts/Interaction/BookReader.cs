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
    BookText book;
    int page, openedFrame;
    bool releasePlayer, stickHeld;

    /// <summary>True while the player is reading.</summary>
    public static bool IsOpen => current != null && current.book != null;

    int PagesShown => book.singleSheet ? 1 : 2;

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

    public static void Open(BookText text)
    {
        if (current == null)
        {
            Debug.LogWarning("There is no BookReader in the scene, so the book can't be shown.");
            return;
        }
        current.Show(text);
    }

    void Show(BookText text)
    {
        book = text;
        page = 0;
        openedFrame = Time.frameCount;
        releasePlayer = false;
        stickHeld = true; // ignore a walking key that is already down
        player.InputBlocked = true;
        screen.gameObject.SetActive(true);
        Refresh();
    }

    public void Close()
    {
        book = null;
        releasePlayer = true;
    }

    // Runs after the player controller, so the key that closes a book isn't also read as "let go of the mouse".
    void LateUpdate()
    {
        if (book != null)
            ReadKeys();
        else if (releasePlayer)
        {
            releasePlayer = false;
            player.InputBlocked = false;
        }

        float target = book != null ? 1f : 0f;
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
            Close();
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
        if (next < 0 || next >= book.pages.Length)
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
        bookPages.SetActive(!book.singleSheet);
        sheetPage.SetActive(book.singleSheet);
        title.text = book.title;
        if (book.singleSheet)
            sheetText.text = PageAt(page);
        else
        {
            leftText.text = PageAt(page);
            rightText.text = PageAt(page + 1);
        }
        bool more = book.pages.Length > PagesShown;
        footer.text = more ? "A / D  turn the page          E  close" : "E  close";
    }

    string PageAt(int index) => index < book.pages.Length ? book.pages[index] : "";
}
