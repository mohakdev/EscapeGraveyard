using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

/// <summary>What BookReader needs to show the Undertaker's Handbook: its own pages, then the torn ones the player has found.</summary>
public class HandbookPages
{
    public IReadOnlyList<string> pages;
    /// <summary>Which of them are letters that somebody else wrote.</summary>
    public HashSet<int> letters;
    /// <summary>How many of them were never torn out.</summary>
    public int own;
    /// <summary>How many are in the book. Those after them are loose, and are shown one at a time.</summary>
    public int inBook;
    /// <summary>The first loose page to show, for a player who already keeps others.</summary>
    public int firstLoose;
    /// <summary>The page to open at.</summary>
    public int page;
    /// <summary>The loose pages have only just been found.</summary>
    public bool fresh;
    /// <summary>The loose pages go into the book: when the player closes them if they are fresh, or else at once.</summary>
    public bool putIn;
    /// <summary>As in BookText.</summary>
    public int largestText;

    public bool HasLoose => inBook < pages.Count;
}

/// <summary>The parts of the reading screen that only the Undertaker's Handbook uses: the bare back cover where pages were ripped out,
/// the torn pages put back into it, how one goes in, and the player's objective above it.</summary>
public class HandbookScreen : MonoBehaviour
{
    struct Pose
    {
        public Vector2 at;
        public float turn, shadow;

        public Pose(float x, float y, float turn, float shadow)
        {
            at = new Vector2(x, y);
            this.turn = turn;
            this.shadow = shadow;
        }

        public static Pose Between(Pose a, Pose b, float t) => new Pose
        {
            at = Vector2.LerpUnclamped(a.at, b.at, t),
            turn = Mathf.LerpUnclamped(a.turn, b.turn, t),
            shadow = Mathf.LerpUnclamped(a.shadow, b.shadow, t),
        };
    }

    [SerializeField] StoryKeeper story;
    [Header("The book")]
    [SerializeField] RectTransform book;
    [SerializeField] RawImage leftPage;
    [SerializeField] RawImage rightPage;
    [Tooltip("The inside of the back cover, with the stubs of the missing pages.")]
    [SerializeField] GameObject bareCover;
    [Tooltip("The empty back of the page before, under a torn page on the left.")]
    [SerializeField] GameObject blankPage;
    [SerializeField] Texture wholePaper;
    [Tooltip("Ragged on its left. Mirrored for a page on the left.")]
    [SerializeField] Texture tornPaper;
    [Tooltip("For letters. Whole on every side, so it is never mirrored.")]
    [SerializeField] Texture letterPaper;
    [Tooltip("The writing in letters. Pages have the font of Loose Text.")]
    [SerializeField] Font letterFont;
    [Header("A loose page")]
    [SerializeField] CanvasGroup loose;
    [SerializeField] RawImage loosePage;
    [SerializeField] Text looseText;
    [Header("Putting a page in")]
    [Tooltip("Seconds for the book to come up, for the page to slide in, and to settle.")]
    [SerializeField] float riseTime = 0.6f;
    [SerializeField] float slideTime = 0.65f;
    [SerializeField] float settleTime = 0.2f;
    [SerializeField] AudioSource sounds;
    [SerializeField] AudioClip riseSound;
    [SerializeField, Range(0f, 1f)] float riseVolume = 0.35f;
    [Tooltip("Starts as the page starts to slide.")]
    [SerializeField] AudioClip slideSound;
    [SerializeField, Range(0f, 1f)] float slideVolume = 0.8f;
    [Header("Objective")]
    [SerializeField] Text objective;
    [SerializeField] Text detail;

    const float Slot = 309f;     // from the spine to the middle of a page
    const float BookHeight = -8f;
    const float Margin = 13f;    // the writing keeps this much further from the spine than from the outer edge

    static readonly Pose Reading = new Pose(0f, BookHeight, -1.2f, 12f);

    Font pageFont;
    bool skip;

    void Awake() => pageFont = looseText.font;

    /// <summary>The size of the writing on a loose page. The same as in the book, so nothing changes as it goes in.</summary>
    public int TextSize { set => looseText.fontSize = value; }

    static float Side(int index) => index % 2 == 0 ? -1f : 1f;

    static bool IsOwn(HandbookPages handbook, int index) => handbook == null || index < handbook.own;

    static bool IsLetter(HandbookPages handbook, int index) => handbook != null && handbook.letters.Contains(index);

    /// <summary>The font of that page. BookReader needs it to find the size that fits.</summary>
    public Font FontOf(HandbookPages handbook, int index) => IsLetter(handbook, index) ? letterFont : pageFont;

    /// <summary>Where a page lies in the book. Those put back never lie quite straight, and a letter is only tucked in.</summary>
    static Pose InBook(HandbookPages handbook, int index) => IsOwn(handbook, index)
        ? new Pose(Side(index) * Slot, 0f, 0f, 0f)
        : IsLetter(handbook, index)
        ? new Pose(Side(index) * (Slot + 13f), (index * 7 % 5 - 2) * 1.5f, index * 3 % 4 < 2 ? 1.1f : -1.1f, 7f)
        : new Pose(Side(index) * (Slot + 8f), (index * 7 % 5 - 2) * 1.5f, (index * 3 % 5 - 2) * 0.4f, 3f);

    /// <param name="handbook">Null for any other book, which then gets two ordinary pages.</param>
    /// <param name="page">The left page, or the loose one that is being read.</param>
    public void Show(HandbookPages handbook, int page)
    {
        bool readsLoose = handbook != null && handbook.HasLoose;
        loose.gameObject.SetActive(readsLoose);
        if (readsLoose)
        {
            loose.alpha = 1f;
            Dress(loosePage, handbook, page);
            looseText.text = handbook.pages[page];
            Move(loosePage, Reading);
        }
        else
            ShowBook(handbook, page);

        bool tellObjective = handbook != null && !handbook.fresh;
        objective.text = tellObjective && story.Objective != "" ? "Objective:  " + story.Objective : "";
        detail.text = tellObjective ? story.Detail : "";
    }

    void ShowBook(HandbookPages handbook, int page)
    {
        PlacePage(leftPage, handbook, page);
        PlacePage(rightPage, handbook, page + 1);
        bareCover.SetActive(handbook != null);
        blankPage.SetActive(handbook != null && page > 0);
        PlaceBook(0f);
    }

    void PlacePage(RawImage paper, HandbookPages handbook, int index)
    {
        bool isThere = handbook == null || index < handbook.inBook;
        paper.gameObject.SetActive(isThere);
        if (!isThere)
            return;
        Dress(paper, handbook, index);
        Move(paper, InBook(handbook, index));
        if (handbook != null)
            paper.GetComponentInChildren<Text>(true).text = handbook.pages[index];
    }

    /// <summary>Makes a sheet look like that page: whole or torn, with the spine on the right side of it, or a letter.</summary>
    void Dress(RawImage paper, HandbookPages handbook, int index)
    {
        bool isLeft = index % 2 == 0, own = IsOwn(handbook, index), letter = IsLetter(handbook, index);
        paper.texture = letter ? letterPaper : own ? wholePaper : tornPaper;
        paper.uvRect = letter || isLeft == own ? new Rect(0f, 0f, 1f, 1f) : new Rect(1f, 0f, -1f, 1f);
        Text writing = paper.GetComponentInChildren<Text>(true);
        writing.font = FontOf(handbook, index);
        RectTransform area = writing.rectTransform;
        area.anchoredPosition = new Vector2(letter ? 0f : Side(index) * Margin, area.anchoredPosition.y);
    }

    static void Move(RawImage paper, Pose pose)
    {
        paper.rectTransform.anchoredPosition = pose.at;
        paper.rectTransform.localEulerAngles = new Vector3(0f, 0f, pose.turn);
        var shade = paper.GetComponent<Shadow>();
        shade.enabled = pose.shadow > 0f;
        shade.effectDistance = new Vector2(pose.shadow, -pose.shadow * 1.3f);
    }

    /// <param name="below">0: in place. 1: below the screen.</param>
    void PlaceBook(float below)
    {
        book.anchoredPosition = new Vector2(0f, BookHeight - 1080f * below);
        book.localEulerAngles = new Vector3(0f, 0f, 6f * below);
    }

    /// <summary>Puts the next loose page into the book.</summary>
    /// <param name="bookComesUp">The book isn't on the screen yet.</param>
    public IEnumerator PutIn(HandbookPages handbook, bool bookComesUp)
    {
        skip = false;
        int index = handbook.inBook;
        float side = Side(index);
        ShowBook(handbook, index - index % 2);
        objective.text = detail.text = "";
        loose.gameObject.SetActive(true);
        loose.alpha = 1f;
        Dress(loosePage, handbook, index);
        looseText.text = handbook.pages[index];

        // The page the player was reading moves aside. Others come in from the edge of the screen.
        Pose start = handbook.fresh && index == handbook.firstLoose ? Reading : new Pose(side * 1350f, 180f, side * -16f, 20f);
        var held = new Pose(side * 520f, 70f, side * -7f, 20f);
        Pose slot = InBook(handbook, index);
        slot.at.y += BookHeight;
        Pose pushed = slot;
        pushed.at.x -= side * 14f;

        if (bookComesUp)
            Play(riseSound, riseVolume);
        for (float t = 0f; t < 1f && !skip; t += Time.deltaTime / riseTime)
        {
            float eased = 1f - Mathf.Pow(1f - t, 3f);
            if (bookComesUp)
                PlaceBook(1f - eased);
            Move(loosePage, Pose.Between(start, held, eased));
            yield return null;
        }
        PlaceBook(0f);

        if (!skip)
            Play(slideSound, slideVolume);
        for (float t = 0f; t < 1f && !skip; t += Time.deltaTime / slideTime)
        {
            Move(loosePage, Pose.Between(held, pushed, Mathf.SmoothStep(0f, 1f, t)));
            yield return null;
        }

        // The page in the book takes over from the loose one, which fades as it settles.
        handbook.inBook++;
        ShowBook(handbook, index - index % 2);
        for (float t = 0f; t < 1f && !skip; t += Time.deltaTime / settleTime)
        {
            Move(loosePage, Pose.Between(pushed, slot, Mathf.SmoothStep(0f, 1f, t)));
            RawImage landed = side < 0f ? leftPage : rightPage;
            landed.rectTransform.anchoredPosition = loosePage.rectTransform.anchoredPosition - new Vector2(0f, BookHeight);
            loose.alpha = 1f - t;
            yield return null;
        }
        ShowBook(handbook, index - index % 2);
        loose.gameObject.SetActive(false);
    }

    /// <summary>Puts the page in at once.</summary>
    public void Skip() => skip = true;

    void Play(AudioClip clip, float volume)
    {
        if (clip != null)
            sounds.PlayOneShot(clip, volume);
    }
}
