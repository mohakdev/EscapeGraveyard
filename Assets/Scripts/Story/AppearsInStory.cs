using UnityEngine;

/// <summary>Objects that are not in the world until a chapter starts, such as a page that wasn't there before. Goes on an object
/// that stays on, not on one of those it shows.</summary>
public class AppearsInStory : MonoBehaviour
{
    [SerializeField] Chapter from = Chapter.MissingPage;
    [SerializeField] GameObject[] objects = {};

    void Awake() => Show();

    void OnEnable() => Story.ChapterStarted += OnChapter;

    void OnDisable() => Story.ChapterStarted -= OnChapter;

    void OnChapter(Chapter chapter) => Show();

    void Show()
    {
        foreach (GameObject thing in objects)
            thing.SetActive(Story.Chapter >= from);
    }
}
