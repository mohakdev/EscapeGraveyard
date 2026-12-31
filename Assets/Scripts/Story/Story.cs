using System;
using System.Collections.Generic;
using System.IO;
using UnityEngine;

/// <summary>The steps of the story, in order. The numbers are saved, so don't change them. They are not the scene numbers of docs/story.md:
/// scene 2 is LockedGate to GuardRoom, and scene 8 is Offering to Release.</summary>
public enum Chapter
{
    WakingUp = 1,
    LockedGate = 2,
    MissingPage = 3,
    GuardRoom = 4,
    FiveItems = 5,
    Offering = 6,
    DevilsGrave = 7,
    Release = 8,
    Drive = 9,
}

/// <summary>How far the player has got: the chapter, and a list of things that have happened, such as a key taken or a door unlocked.
/// This is all that is saved; objects look here when the scene loads and set themselves up to match.</summary>
public static class Story
{
    [Serializable]
    class Record
    {
        public int chapter = (int)Chapter.WakingUp;
        public List<string> done = new List<string>();
        public Vector3 position;
        public float turn;
#if UNITY_EDITOR
        // Being tried out from the editor's Unholy Grave menu, so never saved.
        [NonSerialized] public bool isTrial;
#endif
    }

    static Record record = new Record();

    /// <summary>Runs when a chapter starts, but not when a saved game is loaded.</summary>
    public static event Action<Chapter> ChapterStarted;

    /// <summary>Runs when something has happened for the first time, with the words it is remembered by. Not when a saved game is loaded.</summary>
    public static event Action<string> Happened;

    public static Chapter Chapter => (Chapter)record.chapter;

    /// <summary>True if this game was loaded from the save, so the opening shouldn't play.</summary>
    public static bool IsContinued { get; private set; }

    /// <summary>True when something has happened since the last save. StoryKeeper saves as soon as it can.</summary>
    public static bool Unsaved { get; private set; }

    public static bool HasSave => Read() != null;

    static string SavePath => Path.Combine(Application.persistentDataPath, "save.json");

    /// <summary>True if this has happened.</summary>
    public static bool Has(string what) => record.done.Contains(what);

    /// <summary>True if all of these have happened.</summary>
    public static bool HasAll(string[] what) => Array.TrueForAll(what, Has);

    /// <summary>What happened first has the lowest number. -1 if it hasn't happened.</summary>
    public static int Order(string what) => record.done.IndexOf(what);

    /// <summary>Remembers that something has happened, for good.</summary>
    public static void Set(string what)
    {
        if (Has(what))
            return;
        record.done.Add(what);
        Unsaved = true;
        Happened?.Invoke(what);
    }

    /// <summary>Moves the story on. It never goes back, so starting a chapter that has already been reached does nothing.</summary>
    public static void StartChapter(Chapter chapter)
    {
        if (chapter <= Chapter)
            return;
        record.chapter = (int)chapter;
        Unsaved = true;
        ChapterStarted?.Invoke(chapter);
    }

    /// <summary>Starts from the beginning. The old save stays until the new game first saves.</summary>
    public static void NewGame()
    {
        record = new Record();
        IsContinued = false;
        Unsaved = false;
    }

    /// <summary>Picks up the saved game. False if there is none, or it can't be read.</summary>
    public static bool Continue()
    {
        Record saved = Read();
        if (saved == null)
            return false;
        record = saved;
        IsContinued = true;
        Unsaved = false;
        return true;
    }

    /// <summary>After the player has died: back to where the game last saved. What they have done since the last save is kept, as it is saved within a moment.</summary>
    public static void Retry()
    {
        IsContinued = true;
        Unsaved = false;
    }

    /// <summary>Where the player stood when the game was saved, and which way they faced, in degrees.</summary>
    public static void GetPlace(out Vector3 position, out float turn)
    {
        position = record.position;
        turn = record.turn;
    }

#if UNITY_EDITOR
    /// <summary>For trying out a part of the game: starts it as if it had been saved in this chapter and at this place, with these things done.
    /// The real save is left alone until New game or Continue is chosen.</summary>
    public static void Try(Chapter chapter, Vector3 position, float turn, params string[] done)
    {
        record = new Record { chapter = (int)chapter, done = new List<string>(done), position = position, turn = turn, isTrial = true };
        IsContinued = true;
        Unsaved = false;
    }
#endif

    public static void Save(Vector3 position, float turn)
    {
        record.position = position;
        record.turn = turn;
#if UNITY_EDITOR
        if (record.isTrial)
        {
            Unsaved = false;
            return;
        }
#endif
        // Cleared even if writing fails, or it would try again every frame. The next thing that happens tries again.
        Unsaved = false;
        try
        {
            // Written beside the old one and then swapped, so a crash halfway can't lose both.
            string fresh = SavePath + ".new";
            File.WriteAllText(fresh, JsonUtility.ToJson(record, true));
            if (File.Exists(SavePath))
                File.Replace(fresh, SavePath, null);
            else
                File.Move(fresh, SavePath);
        }
        catch (Exception problem) when (problem is IOException || problem is UnauthorizedAccessException)
        {
            Debug.LogWarning("The game couldn't be saved: " + problem.Message);
        }
    }

    static Record Read()
    {
        try
        {
            if (!File.Exists(SavePath))
                return null;
            var saved = JsonUtility.FromJson<Record>(File.ReadAllText(SavePath));
            if (saved == null || saved.done == null || !Enum.IsDefined(typeof(Chapter), saved.chapter))
                return null;
            // Games saved before 2026-12-31 call the five vessels chalices.
            saved.done = saved.done.ConvertAll(what => what.Replace("Chalice_", "Vessel_"));
            return saved;
        }
        catch (Exception problem) when (problem is IOException || problem is UnauthorizedAccessException || problem is ArgumentException)
        {
            Debug.LogWarning("The saved game can't be read: " + problem.Message);
            return null;
        }
    }

    // The editor keeps static values between runs, so clear them.
    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
    static void Reset()
    {
        ChapterStarted = null;
        NewGame();
    }
}
