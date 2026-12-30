using UnityEngine;

/// <summary>A door that is locked until the story needs it, and can stand open by itself later on. Goes on the door.</summary>
[RequireComponent(typeof(Openable))]
public class DoorInStory : MonoBehaviour
{
    [Tooltip("Locked before this chapter.")]
    [SerializeField] Chapter unlocks = Chapter.FiveItems;
    [Tooltip("Also locked until all of this has happened, in the words the story remembers it by, such as Placed: Necklace.")]
    [SerializeField] string[] after = {};
    [Tooltip("Stands open from this chapter on, so that nothing is in the player's way.")]
    [SerializeField] Chapter opens = Chapter.Release;

    Openable door;

    void Awake() => door = GetComponent<Openable>();

    void Start() => Match();

    void OnEnable()
    {
        Story.ChapterStarted += OnChapter;
        Story.Happened += OnHappened;
    }

    void OnDisable()
    {
        Story.ChapterStarted -= OnChapter;
        Story.Happened -= OnHappened;
    }

    void OnChapter(Chapter chapter) => Match();

    void OnHappened(string what)
    {
        if (System.Array.IndexOf(after, what) >= 0)
            Match();
    }

    void Match()
    {
        door.Locked = Story.Chapter < unlocks || !Story.HasAll(after);
        if (Story.Chapter >= opens)
            door.SetOpen(true);
    }
}
