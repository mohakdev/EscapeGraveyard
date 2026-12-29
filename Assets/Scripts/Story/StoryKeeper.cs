using System;
using UnityEngine;

/// <summary>Connects the story to the scene: puts the player back where they saved, saves when something happens, and knows what
/// the player should do next.</summary>
[DefaultExecutionOrder(-100)] // the player must be in place before anything looks for them
public class StoryKeeper : MonoBehaviour
{
    [Serializable]
    struct Step
    {
        public Chapter chapter;
        [Tooltip("Everything that must have happened, in the words the story remembers it by, such as Taken: Necklace.")]
        public string[] after;
        public string objective;
        [Tooltip("More about it. Only above the Handbook. Empty shows nothing.")]
        public string detail;
    }

    [SerializeField] FirstPersonController player;
    [Tooltip("What the player is told to do in each chapter, in order. Empty shows nothing.")]
    [SerializeField] string[] objectives = {};
    [Tooltip("More about each objective, in the same order. Only above the Handbook. Empty shows nothing.")]
    [SerializeField] string[] details = {};

    [Tooltip("What the player is told to do as they get further within a chapter, in order. The last one that fits is used instead of the chapter's own.")]
    [SerializeField] Step[] steps = {};

    CharacterController body;

    /// <summary>What the player should do now.</summary>
    public string Objective => FindStep(out Step step) ? step.objective : ForChapter(objectives);

    /// <summary>More about it, such as a list of things to find.</summary>
    public string Detail => FindStep(out Step step) ? step.detail : ForChapter(details);

    bool FindStep(out Step found)
    {
        found = default;
        for (int i = steps.Length - 1; i >= 0; i--)
        {
            if (steps[i].chapter != Story.Chapter || !Array.TrueForAll(steps[i].after, Story.Has))
                continue;
            found = steps[i];
            return true;
        }
        return false;
    }

    static string ForChapter(string[] lines)
    {
        int index = (int)Story.Chapter - 1;
        return index < lines.Length ? lines[index] : "";
    }

    void Awake()
    {
        body = player.GetComponent<CharacterController>();
        if (!Story.IsContinued)
            return;
        Story.GetPlace(out Vector3 position, out float turn);
        // A CharacterController puts itself back unless it is off while it is moved.
        body.enabled = false;
        player.transform.SetPositionAndRotation(position, Quaternion.Euler(0f, turn, 0f));
        body.enabled = true;
    }

    /// <summary>True stops the game from saving. While the player is hunted they must start again from before it began, not from a step ahead of him.</summary>
    public static bool Hold { get; set; }

    // Not halfway through a cutscene, a key turning or a jump: the player has to be able to start again from here.
    void LateUpdate()
    {
        if (Story.Unsaved && !Hold && !player.InputBlocked && body.isGrounded)
            Story.Save(player.transform.position, player.transform.eulerAngles.y);
    }

    // It outlasts the scene, so never leave it set.
    void OnDestroy() => Hold = false;

    /// <summary>For events in the Inspector: the number of the chapter to start.</summary>
    public void StartChapter(int number) => Story.StartChapter((Chapter)number);

    /// <summary>For events in the Inspector: remembers that something has happened, for a step above to wait for.</summary>
    public void Remember(string what) => Story.Set(what);
}
