using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

/// <summary>The Unholy Grave menu: plays scene 4 from the page on the altar, from the last tomb or from the church with the mirror, without playing the whole game first.
/// The player's save is never touched.</summary>
public static class PlayTheMirror
{
    const string Page = "Unholy Grave/Play the mirror from the page on the altar";
    const string Tomb = "Unholy Grave/Play the mirror from the last tomb";
    const string Church = "Unholy Grave/Play the mirror from the church";

    // Remembers the choice while Unity goes into Play mode, which can clear everything else.
    const string Choice = "PlayTheMirror";

    [MenuItem(Page, priority = 12)] static void FromPage() => Play(Page);
    [MenuItem(Tomb, priority = 13)] static void FromTomb() => Play(Tomb);
    [MenuItem(Church, priority = 14)] static void FromChurch() => Play(Church);

    [MenuItem(Page, validate = true), MenuItem(Tomb, validate = true), MenuItem(Church, validate = true)]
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
        if (choice == Page)
            Story.Try(Chapter.FiveItems, new Vector3(-10f, 0.75f, -60.9f), 180f, PlayTheEnding.BeforeTheMirror);
        else if (choice == Tomb)
            Story.Try(Chapter.FiveItems, new Vector3(3.2f, 0.1f, -70f), 90f, PlayTheEnding.BeforeTheMirror.Append("Taken: Page - The Looking-Glass").ToArray());
        else if (choice == Church)
            Story.Try(Chapter.FiveItems, new Vector3(-10f, 0.75f, -60.9f), 180f, PlayTheEnding.BeforeTheMirror.Concat(new[]
            {
                "Taken: Page - The Looking-Glass", "Taken: Broken Mirror", "Scared: Doctor Marsh", "Taken: Doctor Marsh's Letter", "Read: Doctor Marsh's Letter",
            }).ToArray());
    }
}
