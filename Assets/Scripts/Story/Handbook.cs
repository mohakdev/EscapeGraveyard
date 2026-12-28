using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.InputSystem;

/// <summary>The Undertaker's Handbook. Once taken, the player carries it and can open it anywhere. Its later parts appear as the
/// story moves on.</summary>
public class Handbook : MonoBehaviour
{
    [Serializable]
    public struct Part
    {
        [Tooltip("The chapter that makes these pages appear.")]
        public Chapter from;
        public BookText text;
        [Tooltip("On for pages the player finds. Off for pages that write themselves.")]
        public bool found;
    }

    [Tooltip("The book lying in the world.")]
    [SerializeField] PickUp book;
    [SerializeField] string title = "Undertaker's Handbook";
    [Tooltip("In order. They read as one book.")]
    [SerializeField] Part[] parts = {};
    [SerializeField] FirstPersonController player;
    [SerializeField] Dialogue dialogue;
    [Tooltip("The number of the line the player says when they close it for the first time.")]
    [SerializeField] int firstReadLine = 2;

    [Header("Messages")]
    [Tooltip("Shown when the player closes it for the first time.")]
    [SerializeField] string carryMessage = "Press Tab to read the Handbook again";
    [Tooltip("Shown when new pages appear.")]
    [SerializeField] string newMessage = "Something is being written in the Handbook";
    [Tooltip("Seconds after the chapter starts.")]
    [SerializeField] float newDelay = 1.5f;

    [Header("Sound")]
    [SerializeField] AudioSource sounds;
    [SerializeField] AudioClip openSound;
    [SerializeField] AudioClip newSound;

    readonly List<string> pages = new List<string>();
    InputAction open;
    bool opened;

    /// <summary>True once the player has it.</summary>
    public bool IsHeld => book.Taken;

    /// <summary>True while the player is reading it.</summary>
    public bool IsReading => opened && BookReader.IsOpen;

    /// <summary>True while the player carries it and it has pages they haven't seen.</summary>
    public bool HasUnread
    {
        get
        {
            if (!IsHeld)
                return false;
            foreach (Part part in parts)
                if (IsThere(part) && !Story.Has(ReadId(part)))
                    return true;
            return false;
        }
    }

    static bool IsThere(Part part) => Story.Chapter >= part.from;
    static string ReadId(Part part) => "Read: " + part.text.name;

    void Awake() => open = InputSystem.actions.FindAction("Player/Handbook", throwIfNotFound: true);

    void OnEnable()
    {
        book.OnInteract.AddListener(Taken);
        Story.ChapterStarted += OnChapter;
    }

    void OnDisable()
    {
        book.OnInteract.RemoveListener(Taken);
        Story.ChapterStarted -= OnChapter;
    }

    void Update()
    {
        if (!BookReader.IsOpen)
            opened = false;
        if (!open.WasPressedThisFrame() || !IsHeld)
            return;
        if (IsReading)
            BookReader.Close();
        else if (!BookReader.IsOpen && !player.InputBlocked)
            Open(false);
    }

    void Taken()
    {
        Open(true);
        StartCoroutine(TellAfterClosing());
    }

    /// <summary>For events in the Inspector, such as picking up a torn page: opens the Handbook if the player carries it.</summary>
    public void Read()
    {
        if (IsHeld && !BookReader.IsOpen)
            Open(false);
    }

    /// <summary>Opens at the first unread page, or where the newest part starts.</summary>
    void Open(bool fromStart)
    {
        pages.Clear();
        int start = 0;
        bool foundUnread = false;
        foreach (Part part in parts)
        {
            if (!IsThere(part))
                continue;
            if (!foundUnread)
                start = pages.Count;
            foundUnread |= !Story.Has(ReadId(part));
            pages.AddRange(part.text.pages);
            Story.Set(ReadId(part));
        }
        BookReader.Open(title, pages, false, fromStart ? 0 : start);
        opened = true;
        Play(openSound);
    }

    IEnumerator TellAfterClosing()
    {
        while (BookReader.IsOpen)
            yield return null;
        // They don't believe a word of it, unless they came back for it after finding the gate locked.
        if (Story.Chapter < Chapter.MissingPage)
            dialogue.Say(firstReadLine);
        while (Dialogue.IsTalking)
            yield return null;
        ScreenMessage.Show(carryMessage);
    }

    void OnChapter(Chapter chapter)
    {
        foreach (Part part in parts)
            if (part.from == chapter && !part.found && IsHeld)
            {
                StartCoroutine(TellNew());
                return;
            }
    }

    IEnumerator TellNew()
    {
        yield return new WaitForSeconds(newDelay);
        while (Dialogue.IsTalking)
            yield return null;
        // The player may have opened it already.
        if (!HasUnread)
            yield break;
        Play(newSound);
        ScreenMessage.Show(newMessage);
    }

    void Play(AudioClip clip)
    {
        if (clip != null)
            sounds.PlayOneShot(clip, 0.6f);
    }
}
