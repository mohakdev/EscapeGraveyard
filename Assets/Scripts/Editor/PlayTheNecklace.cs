using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

/// <summary>The Unholy Grave menu: plays scene 3 from the necklace or from the church door, without playing the whole game first.
/// The player's save is never touched.</summary>
public static class PlayTheNecklace
{
    const string Grave = "Unholy Grave/Play the necklace from the grave";
    const string Church = "Unholy Grave/Play the necklace from the church door";

    // Remembers the choice while Unity goes into Play mode, which can clear everything else.
    const string Choice = "PlayTheNecklace";

    [MenuItem(Grave, priority = 10)] static void FromGrave() => Play(Grave);
    [MenuItem(Church, priority = 11)] static void FromChurch() => Play(Church);

    [MenuItem(Grave, validate = true), MenuItem(Church, validate = true)]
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
        if (choice == Grave)
            Story.Try(Chapter.FiveItems, new Vector3(-3.2f, 0.1f, 11.9f), 0f, PlayTheEnding.BeforeTheNecklace);
        else if (choice == Church)
            Story.Try(Chapter.FiveItems, new Vector3(-10f, 0.1f, -40.5f), 180f, PlayTheEnding.BeforeTheNecklace.Concat(new[] { "Taken: Necklace", "Scared: Behind You", "Taken: Lenora's Letter", "Read: Lenora's Letter" }).ToArray());
    }
}
