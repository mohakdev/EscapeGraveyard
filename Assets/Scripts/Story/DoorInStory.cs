using UnityEngine;

/// <summary>A door that is locked until the story needs it, and stands open by itself later on. Goes on the door.</summary>
[RequireComponent(typeof(Openable))]
public class DoorInStory : MonoBehaviour
{
    [Tooltip("Locked before this chapter.")]
    [SerializeField] Chapter unlocks = Chapter.FiveItems;
    [Tooltip("Stands open from this chapter on, so that nothing is in the player's way.")]
    [SerializeField] Chapter opens = Chapter.Release;

    Openable door;

    void Awake() => door = GetComponent<Openable>();

    void Start() => Match(Story.Chapter);

    void OnEnable() => Story.ChapterStarted += Match;

    void OnDisable() => Story.ChapterStarted -= Match;

    void Match(Chapter chapter)
    {
        door.Locked = chapter < unlocks;
        if (chapter >= opens)
            door.SetOpen(true);
    }
}
