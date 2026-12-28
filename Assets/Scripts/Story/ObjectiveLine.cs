using UnityEngine;
using UnityEngine.UI;

/// <summary>Tells the player what to do next: for a few seconds when it changes. After that, Tab shows it above the Handbook.</summary>
[RequireComponent(typeof(Text))]
public class ObjectiveLine : MonoBehaviour
{
    [SerializeField] StoryKeeper story;
    [SerializeField] FirstPersonController player;
    [Tooltip("Seconds it stays when it changes.")]
    [SerializeField] float showTime = 7f;
    [SerializeField] float fadeTime = 0.8f;

    Text text;
    float hideAt;

    void Awake()
    {
        text = GetComponent<Text>();
        text.text = "";
        SetAlpha(0f);
    }

    void Update()
    {
        if (BookReader.ShowsObjective)
        {
            text.text = story.Objective;
            hideAt = 0f; // they are reading it now
        }
        // Waits for cutscenes, books and the player's own voice to finish, so it is never missed.
        else if (!player.InputBlocked && !Dialogue.IsTalking && text.text != story.Objective)
        {
            text.text = story.Objective;
            hideAt = Time.time + showTime;
            SetAlpha(0f);
        }
        // Out of the way while the player reads, and back for the rest of its time afterwards.
        if (BookReader.IsOpen)
            hideAt += Time.deltaTime;
        float target = Time.time < hideAt && !BookReader.IsOpen ? 1f : 0f;
        if (!Mathf.Approximately(text.color.a, target))
            SetAlpha(Mathf.MoveTowards(text.color.a, target, Time.deltaTime / Mathf.Max(fadeTime, 0.01f)));
    }

    /// <summary>Reminds the player of it, as if it had just changed.</summary>
    public void ShowAgain() => hideAt = Time.time + showTime;

    void SetAlpha(float alpha)
    {
        Color color = text.color;
        color.a = alpha;
        text.color = color;
    }
}
