using System.Collections;
using UnityEngine;

/// <summary>Objects that are not in the world until a chapter starts, or until something has happened in it, such as a page that wasn't there before, and others that are gone
/// from then on. Goes on an object that stays on, not on one of those it shows.</summary>
public class AppearsInStory : MonoBehaviour
{
    [SerializeField] Chapter from = Chapter.MissingPage;
    [Tooltip("Also not before all of this has happened, in the words the story remembers it by, such as Placed: Necklace.")]
    [SerializeField] string[] after = {};
    [SerializeField] GameObject[] objects = {};
    [Tooltip("The opposite: these are there until then, and gone from then on.")]
    [SerializeField] GameObject[] until = {};
    [Tooltip("Waits until the player isn't looking that way, so they never see it appear.")]
    [SerializeField] bool behindTheirBack;

    void Awake() => Show();

    bool Begun => Story.Chapter >= from && Story.HasAll(after);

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
        if (behindTheirBack && Begun)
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
        return System.Array.Exists(objects, IsSeen) || System.Array.Exists(until, IsSeen);

        bool IsSeen(GameObject thing)
        {
            Vector3 spot = eyes.WorldToViewportPoint(thing.transform.position);
            return spot.z > 0f && spot.x > -edge && spot.x < 1f + edge && spot.y > -edge && spot.y < 1f + edge;
        }
    }

    void Show()
    {
        bool begun = Begun;
        foreach (GameObject thing in objects)
            thing.SetActive(begun);
        foreach (GameObject thing in until)
            thing.SetActive(!begun);
    }
}
