using System.Collections;
using UnityEngine;

/// <summary>Objects that are not in the world until a chapter starts, such as a page that wasn't there before. Goes on an object
/// that stays on, not on one of those it shows.</summary>
public class AppearsInStory : MonoBehaviour
{
    [SerializeField] Chapter from = Chapter.MissingPage;
    [SerializeField] GameObject[] objects = {};
    [Tooltip("Waits until the player isn't looking that way, so they never see it appear.")]
    [SerializeField] bool behindTheirBack;

    void Awake() => Show();

    void OnEnable() => Story.ChapterStarted += OnChapter;

    void OnDisable() => Story.ChapterStarted -= OnChapter;

    void OnChapter(Chapter chapter)
    {
        if (behindTheirBack && chapter >= from)
            StartCoroutine(ShowUnseen());
        else
            Show();
    }

    IEnumerator ShowUnseen()
    {
        while (InView())
            yield return null;
        Show();
    }

    bool InView()
    {
        const float edge = 0.1f; // a little beyond the screen, as things have a size
        Camera eyes = Camera.main;
        foreach (GameObject thing in objects)
        {
            Vector3 spot = eyes.WorldToViewportPoint(thing.transform.position);
            if (spot.z > 0f && spot.x > -edge && spot.x < 1f + edge && spot.y > -edge && spot.y < 1f + edge)
                return true;
        }
        return false;
    }

    void Show()
    {
        foreach (GameObject thing in objects)
            thing.SetActive(Story.Chapter >= from);
    }
}
