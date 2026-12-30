using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.InputSystem;

/// <summary>The Undertaker's Handbook, with all but its beginning torn out. Once taken, the player carries it and opens it with Tab,
/// where they also see their objective. The torn pages and letters they find go into it. Lies in the world until it is taken.</summary>
public class Handbook : PickUp
{
    [Tooltip("What is left in it. Largest Text is also used for every page put back.")]
    [SerializeField] BookText text;
    [SerializeField] FirstPersonController player;
    [SerializeField] ObjectiveLine objective;
    [SerializeField] Dialogue dialogue;
    [Tooltip("The number of the line the player says when they close it for the first time.")]
    [SerializeField] int firstReadLine = 2;
    [Tooltip("Shown when the player closes it for the first time.")]
    [SerializeField] string carryMessage = "Press Tab to read the Handbook";
    [Tooltip("Shown when the player finds a page but doesn't have the Handbook.")]
    [SerializeField] string looseMessage = "Press Tab to read it again";
    [SerializeField] AudioSource sounds;
    [SerializeField] AudioClip openSound;

    static Handbook current;

    readonly List<TornPage> found = new List<TornPage>();
    InputAction open;

    void Awake()
    {
        current = this;
        open = InputSystem.actions.FindAction("Player/Handbook", throwIfNotFound: true);
        foreach (TornPage page in FindObjectsByType<TornPage>(FindObjectsInactive.Include))
            if (page.Taken)
                found.Add(page);
        found.Sort((a, b) => a.Order.CompareTo(b.Order));
    }

    void OnDestroy()
    {
        if (current == this)
            current = null;
    }

    void Update()
    {
        if (!open.WasPressedThisFrame() || BookReader.IsOpen || player.InputBlocked)
            return;
        // Without anything to read, Tab still tells them what to do.
        if (!Taken && found.Count == 0)
        {
            objective.ShowAgain();
            return;
        }
        HandbookPages pages = Gather();
        pages.page = pages.pages.Count - 1; // the newest
        Open(pages);
    }

    protected override void Use()
    {
        base.Use();
        HandbookPages pages = Gather();
        pages.inBook = pages.firstLoose = pages.own; // any page they already found goes in now
        pages.putIn = pages.HasLoose;
        Open(pages);
        StartCoroutine(SpeakAfterClosing());
    }

    /// <summary>The player has just found this page: they read it, then put it in the Handbook if they have it.</summary>
    public static void Keep(TornPage page) => current.Add(page);

    void Add(TornPage page)
    {
        found.Add(page);
        HandbookPages pages = Gather();
        pages.page = pages.firstLoose = pages.pages.Count - page.Text.pages.Length;
        pages.fresh = true;
        pages.putIn = Taken;
        if (Taken)
            pages.inBook = pages.firstLoose;
        else
            ScreenMessage.Show(looseMessage);
        Open(pages);
    }

    /// <summary>Everything the player has: in the book if they carry it, or else as loose pages.</summary>
    HandbookPages Gather()
    {
        var all = new List<string>();
        if (Taken)
            all.AddRange(text.pages);
        int own = all.Count;
        var letters = new HashSet<int>();
        foreach (TornPage page in found)
        {
            foreach (string words in page.Text.pages)
            {
                if (page.IsLetter)
                    letters.Add(all.Count);
                all.Add(words);
            }
        }
        return new HandbookPages { pages = all, letters = letters, own = own, inBook = Taken ? all.Count : 0, largestText = text.largestText };
    }

    void Open(HandbookPages pages)
    {
        BookReader.Open(pages);
        if (openSound != null)
            sounds.PlayOneShot(openSound, 0.6f);
    }

    IEnumerator SpeakAfterClosing()
    {
        while (BookReader.IsOpen)
            yield return null;
        // They don't believe a word of it, unless they have already found the gate locked.
        if (Story.Chapter < Chapter.MissingPage)
            dialogue.Say(firstReadLine);
        while (Dialogue.IsTalking)
            yield return null;
        ScreenMessage.Show(carryMessage);
    }
}
