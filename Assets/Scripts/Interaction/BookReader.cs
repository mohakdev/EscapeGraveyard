using System.Collections;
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
    [Tooltip("Everything that only the Undertaker's Handbook has.")]
    [SerializeField] HandbookScreen handbookScreen;
    [SerializeField] Text title;
    [SerializeField] Text leftText;
    [SerializeField] Text rightText;
    [SerializeField] Text sheetText;
    [SerializeField] Text footer;
    [SerializeField] FirstPersonController player;
    [SerializeField] AudioSource pageSound;
    [SerializeField] float fadeTime = 0.2f;
    [Tooltip("The writing is as large as fits, between these two sizes. Every page of a book uses the same size.")]
    [SerializeField] int smallestText = 18;
    [SerializeField] int largestText = 56;

    static BookReader current;

    InputAction interact, move, handbookKey;
    IReadOnlyList<string> pages; // null while shut
    HandbookPages handbook; // null while reading anything else
    bool singleSheet, puttingIn;
    int page, openedFrame;
    bool releasePlayer, stickHeld;

    /// <summary>True while the player is reading.</summary>
    public static bool IsOpen => current != null && current.pages != null;

    /// <summary>True while the player can see their objective above the Handbook.</summary>
    public static bool ShowsObjective => IsOpen && current.handbook != null && !current.handbook.fresh;

    bool ShowsLoose => handbook != null && handbook.HasLoose;
    int PagesShown => singleSheet || ShowsLoose ? 1 : 2;
    int FirstPage => ShowsLoose ? handbook.firstLoose : 0;

    void Awake()
    {
        current = this;
        interact = InputSystem.actions.FindAction("Player/Interact", throwIfNotFound: true);
        move = InputSystem.actions.FindAction("Player/Move", throwIfNotFound: true);
        handbookKey = InputSystem.actions.FindAction("Player/Handbook", throwIfNotFound: true);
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
        if (IsReady())
            current.Show(text.title, text.pages, text.singleSheet, text.largestText, null, 0);
    }

    /// <summary>Opens the Handbook, or loose pages from it.</summary>
    public static void Open(HandbookPages handbook)
    {
        if (IsReady())
            current.Show("", handbook.pages, false, handbook.largestText, handbook, handbook.page);
    }

    static bool IsReady()
    {
        if (current == null)
            Debug.LogWarning("There is no BookReader in the scene, so the book can't be shown.");
        return current != null;
    }

    void Show(string heading, IReadOnlyList<string> text, bool sheet, int largest, HandbookPages shownHandbook, int first)
    {
        title.text = heading;
        pages = text;
        singleSheet = sheet;
        handbook = shownHandbook;
        page = first - first % PagesShown;
        openedFrame = Time.frameCount;
        releasePlayer = false;
        stickHeld = true; // ignore a walking key that is already down
        player.InputBlocked = true;
        screen.gameObject.SetActive(true);
        if (largest <= 0 || largest > largestText)
            largest = largestText;
        if (singleSheet)
            sheetText.fontSize = SizeThatFits(sheetText, largest);
        else
            leftText.fontSize = rightText.fontSize = handbookScreen.TextSize = SizeThatFits(leftText, largest);
        if (handbook != null && handbook.putIn && !handbook.fresh)
            StartCoroutine(PutLooseIn(0));
        else
            Refresh();
    }

    /// <summary>The largest size at which the longest page still fits on the paper.</summary>
    int SizeThatFits(Text paper, int largest)
    {
        int fits = smallestText, tooBig = largest + 1;
        while (tooBig - fits > 1)
        {
            int size = (fits + tooBig) / 2;
            if (AllFit(paper, size))
                fits = size;
            else
                tooBig = size;
        }
        return fits;
    }

    bool AllFit(Text paper, int size)
    {
        Vector2 area = paper.rectTransform.rect.size;
        TextGenerationSettings settings = paper.GetGenerationSettings(new Vector2(area.x, 0f));
        settings.fontSize = size;
        settings.resizeTextForBestFit = false;
        for (int i = 0; i < pages.Count; i++)
        {
            if (!singleSheet)
                settings.font = handbookScreen.FontOf(handbook, i);
            if (paper.cachedTextGeneratorForLayout.GetPreferredHeight(pages[i], settings) / paper.pixelsPerUnit > area.y)
                return false;
        }
        return true;
    }

    public static void Close()
    {
        if (IsOpen)
            current.Hide();
    }

    void Hide()
    {
        if (puttingIn)
        {
            StopAllCoroutines();
            puttingIn = false;
        }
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
        bool close = interact.WasPressedThisFrame() || (keyboard != null && keyboard.escapeKey.wasPressedThisFrame)
            || (handbook != null && handbookKey.WasPressedThisFrame());
        if (puttingIn)
        {
            if (close)
                handbookScreen.Skip();
            return;
        }
        if (close)
        {
            if (handbook != null && handbook.putIn)
                StartCoroutine(PutLooseIn(pages.Count - 1));
            else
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
        if (next < FirstPage || next >= pages.Count)
            return;
        page = next;
        PlayPageSound();
        Refresh();
    }

    void PlayPageSound()
    {
        if (pageSound == null)
            return;
        pageSound.pitch = Random.Range(0.92f, 1.1f);
        pageSound.Play();
    }

    /// <summary>The loose pages go into the Handbook one after another, and it stays open at the page given.</summary>
    IEnumerator PutLooseIn(int openAt)
    {
        puttingIn = true;
        handbook.putIn = false;
        footer.text = "";
        sheetPage.SetActive(false);
        bookPages.SetActive(true);
        for (bool first = true; handbook.HasLoose; first = false)
        {
            int spread = handbook.inBook - handbook.inBook % 2;
            if (!first && spread != page)
                PlayPageSound();
            page = spread;
            yield return handbookScreen.PutIn(handbook, first);
        }
        puttingIn = false;
        handbook.fresh = false;
        page = openAt - openAt % PagesShown;
        Refresh();
    }

    void Refresh()
    {
        bookPages.SetActive(!singleSheet && !ShowsLoose);
        sheetPage.SetActive(singleSheet);
        if (singleSheet)
            sheetText.text = PageAt(page);
        else if (handbook == null)
        {
            leftText.text = PageAt(page);
            rightText.text = PageAt(page + 1);
        }
        handbookScreen.Show(handbook, singleSheet ? 0 : page);
        bool more = pages.Count - FirstPage > PagesShown;
        footer.text = (more ? "A / D  turn the page          " : "") + CloseHint();
    }

    string CloseHint()
    {
        if (handbook == null)
            return "E  close";
        if (handbook.putIn)
            return "E  put it in the Handbook";
        return handbook.fresh ? "E  keep it" : "Tab  close";
    }

    string PageAt(int index) => index < pages.Count ? pages[index] : "";
}
