using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

/// <summary>The Unholy Grave menu: plays the ending from its gate, its drive or its credits, without playing the whole game first.
/// The player's save is never touched.</summary>
public static class PlayTheEnding
{
    const string Gate = "Unholy Grave/Play the ending from the gate";
    const string Drive = "Unholy Grave/Play the ending from the drive";
    const string Credits = "Unholy Grave/Play the ending from the credits";

    // Remembers the choice while Unity goes into Play mode, which can clear everything else.
    const string Choice = "PlayTheEnding";

    // Just inside the main gate, facing it, and inside the box that starts the escape (from z = 20.5). Outside it the devil comes instead.
    static readonly Vector3 start = new Vector3(0f, 0.1f, 21f);

    /// <summary>What the player has done by the end of scene 2, as far as it shows.</summary>
    internal static readonly string[] BeforeTheNecklace =
    {
        "Said: 1.WhereAmI", "Said: 2.NoBelief", "Said: 3.SeeingThings", "Said: 4.LockedGate",
        "Taken: Undertaker's Handbook", "Taken: Handbook Page", "Taken: Handbook Pages", "Taken: Flashlight",
        "Taken: Mortuary Key", "Unlocked: Front Doors", "Taken: Guard Room Key", "Unlocked: Guard Room Lock", "Unlocked: Locker Lock",
    };

    /// <summary>What they have done by the end of scene 3.</summary>
    internal static readonly string[] BeforeTheMirror = BeforeTheNecklace.Concat(new[]
    {
        "Taken: Necklace", "Scared: Behind You", "Taken: Lenora's Letter", "Read: Lenora's Letter", "Laid: Necklace in Vessel_3", "Filled: Vessel_3", "Placed: Necklace",
    }).ToArray();

    /// <summary>What they have done before the hidden room in the church opens.</summary>
    internal static readonly string[] BeforeTheRoom = BeforeTheMirror.Concat(new[]
    {
        "Taken: Page - The Looking-Glass", "Taken: Broken Mirror", "Taken: Doctor Marsh's Letter", "Read: Doctor Marsh's Letter",
        "Scared: Ghost From Above", "Laid: Broken Mirror in Vessel_2", "Filled: Vessel_2", "Placed: Broken Mirror",
    }).ToArray();

    /// <summary>What they have done from then until the devil is free.</summary>
    internal static readonly string[] InTheRoom =
    {
        "Offered: All Five", "Unlocked: Grave Map", "Unlocked: Drawer_Study_1", "Taken: Page - The Devil's Grave", "Scared: Somebody In The Passage", "Taken: Shovel",
        "Dug: The Devil's Grave", "Taken: Devil's Skull", "Placed: Devil's Skull",
    };

    [MenuItem(Gate, priority = 1)]
    static void FromGate() => Play(Gate, "Assets/Scenes/Graveyard.unity");

    [MenuItem(Drive, priority = 2)]
    static void FromDrive() => Play(Drive, "Assets/Scenes/Ending.unity");

    [MenuItem(Credits, priority = 3)]
    static void FromCredits() => Play(Credits, "Assets/Scenes/Ending.unity");

    [MenuItem(Gate, validate = true), MenuItem(Drive, validate = true), MenuItem(Credits, validate = true)]
    static bool CanPlay() => !EditorApplication.isPlayingOrWillChangePlaymode;

    static void Play(string choice, string scene)
    {
        // False if the player pressed Cancel.
        if (!EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo())
            return;
        EditorSceneManager.OpenScene(scene);
        SessionState.SetString(Choice, choice);
        EditorApplication.EnterPlaymode();
    }

    // After the story has been cleared for a new run, and before anything in the scene looks at it.
    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
    static void Begin()
    {
        string choice = SessionState.GetString(Choice, "");
        SessionState.EraseString(Choice);
        if (choice == Gate)
            Story.Try(Chapter.Release, start, 0f, BeforeTheRoom.Concat(InTheRoom).ToArray());
        else if (choice == Credits)
            Ending.StartWithCredits = true;
    }
}
