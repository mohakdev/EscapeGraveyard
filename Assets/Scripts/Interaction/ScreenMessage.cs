using UnityEngine;
using UnityEngine.UI;

/// <summary>A line of text that fades in, stays a moment and fades out. Goes on a Text in Interaction UI.</summary>
[RequireComponent(typeof(Text))]
public class ScreenMessage : MonoBehaviour
{
    [SerializeField] float showTime = 3f;
    [SerializeField] float fadeTime = 0.5f;

    static ScreenMessage current;

    Text text;
    float hideAt = float.MinValue;

    void Awake()
    {
        current = this;
        text = GetComponent<Text>();
        text.text = "";
        SetAlpha(0f);
    }

    void OnDestroy()
    {
        if (current == this)
            current = null;
    }

    public static void Show(string message)
    {
        if (current == null || string.IsNullOrEmpty(message))
            return;
        current.text.text = message;
        current.hideAt = Time.time + current.showTime;
    }

    void Update()
    {
        // Waits while the player reads, so nothing is missed behind a book.
        bool reading = BookReader.IsOpen;
        if (reading)
            hideAt += Time.deltaTime;
        float target = !reading && Time.time < hideAt ? 1f : 0f;
        if (!Mathf.Approximately(text.color.a, target))
            SetAlpha(Mathf.MoveTowards(text.color.a, target, Time.deltaTime / Mathf.Max(fadeTime, 0.01f)));
    }

    void SetAlpha(float alpha)
    {
        Color color = text.color;
        color.a = alpha;
        text.color = color;
    }
}
