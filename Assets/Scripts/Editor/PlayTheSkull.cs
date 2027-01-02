using System;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

/// <summary>The Unholy Grave menu: plays the scene of the devil's skull from any of its parts, without playing the whole game first.
/// The player's save is never touched.</summary>
public static class PlayTheSkull
{
    const string Menu = "Unholy Grave/Play the devil's skull from ";
    const string Church = Menu + "the church", Room = Menu + "the hidden room", Passage = Menu + "the storage room's door", Store = Menu + "the shovel", Grave = Menu + "the grave",
        Basement = Menu + "the way down", Skull = Menu + "the skull", Hunted = Menu + "the hunt";

    // Remembers the choice while Unity goes into Play mode, which can clear everything else.
    const string Choice = "PlayTheSkull";

    struct Start
    {
        public string name;
        public Chapter chapter;
        public Vector3 position;
        public float turn;
        public int done; // how many of the things in PlayTheEnding.InTheRoom have happened
    }

    static readonly Start[] starts =
    {
        new Start { name = Church, chapter = Chapter.FiveItems, position = new Vector3(-10f, 0.55f, -57f), turn = 180f, done = 1 },
        new Start { name = Room, chapter = Chapter.Offering, position = new Vector3(-10f, -4.35f, -72.6f), turn = 180f, done = 1 },
        new Start { name = Passage, chapter = Chapter.DevilsGrave, position = new Vector3(-28f, 0.1f, -49.2f), turn = 180f, done = 4 },
        new Start { name = Store, chapter = Chapter.DevilsGrave, position = new Vector3(-28f, 0.15f, -53.5f), turn = 180f, done = 5 },
        new Start { name = Grave, chapter = Chapter.DevilsGrave, position = new Vector3(-48.6f, 0.1f, -31.7f), turn = -8f, done = 6 },
        new Start { name = Basement, chapter = Chapter.DevilsGrave, position = new Vector3(-49.2f, 0.1f, -30.2f), turn = 0f, done = 7 },
        new Start { name = Skull, chapter = Chapter.DevilsGrave, position = new Vector3(-10f, -4.35f, -72.6f), turn = 180f, done = 8 },
        new Start { name = Hunted, chapter = Chapter.Release, position = new Vector3(-10f, -4.35f, -73.2f), turn = 0f, done = 9 },
    };

    [MenuItem(Church, priority = 20)] static void FromChurch() => Play(Church);
    [MenuItem(Room, priority = 21)] static void FromRoom() => Play(Room);
    [MenuItem(Passage, priority = 22)] static void FromPassage() => Play(Passage);
    [MenuItem(Store, priority = 23)] static void FromStore() => Play(Store);
    [MenuItem(Grave, priority = 24)] static void FromGrave() => Play(Grave);
    [MenuItem(Basement, priority = 25)] static void FromBasement() => Play(Basement);
    [MenuItem(Skull, priority = 26)] static void FromSkull() => Play(Skull);
    [MenuItem(Hunted, priority = 27)] static void FromHunt() => Play(Hunted);

    [MenuItem(Church, validate = true), MenuItem(Room, validate = true), MenuItem(Passage, validate = true), MenuItem(Store, validate = true), MenuItem(Grave, validate = true),
     MenuItem(Basement, validate = true), MenuItem(Skull, validate = true), MenuItem(Hunted, validate = true)]
    static bool CanPlay() => !EditorApplication.isPlayingOrWillChangePlaymode;

    static void Play(string choice)
    {
        // False if the player pressed Cancel.
        if (!EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo())
            return;
        EditorSceneManager.OpenScene("Assets/Scenes/Graveyard.unity");
        SessionState.SetString(Choice, choice);
        EditorApplication.EnterPlaymode();
    }

    // After the story has been cleared for a new run, and before anything in the scene looks at it.
    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
    static void Begin()
    {
        string choice = SessionState.GetString(Choice, "");
        SessionState.EraseString(Choice);
        int index = Array.FindIndex(starts, start => start.name == choice);
        if (index < 0)
            return;
        Start chosen = starts[index];
        var done = new string[PlayTheEnding.BeforeTheRoom.Length + chosen.done];
        PlayTheEnding.BeforeTheRoom.CopyTo(done, 0);
        Array.Copy(PlayTheEnding.InTheRoom, 0, done, PlayTheEnding.BeforeTheRoom.Length, chosen.done);
        Story.Try(chosen.chapter, chosen.position, chosen.turn, done);
    }
}
