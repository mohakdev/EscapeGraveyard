using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

/// <summary>The roll: everything the game borrowed, read from a text file and moved up at an even speed. A line that starts with "# " is
/// a heading and goes in the left column. Lines under it go in the right one; when there are many, they run on in rows.</summary>
public class CreditRoll : MonoBehaviour
{
    [SerializeField] TextAsset list;
    [Tooltip("How many headings to leave out at the top of the file. Those people have had a picture of their own.")]
    [SerializeField] int skipped = 3;
    [Tooltip("Copied for each heading. Top right corner at the end of the left column.")]
    [SerializeField] Text heading;
    [Tooltip("Copied for the lines under each heading. Top left corner at the start of the right column.")]
    [SerializeField] Text lines;
    [Tooltip("With more lines than this under one heading, they are set side by side with a dot in between.")]
    [SerializeField] int mostRows = 5;
    [Tooltip("Space between two headings.")]
    [SerializeField] float gap = 58f;
    [Tooltip("Everything that moves.")]
    [SerializeField] RectTransform column;

    float height;

    /// <summary>Shows it at this moment. At 0 the first line is just below the screen, at the end the last one has just left it.</summary>
    public void Show(float time, float length)
    {
        bool on = time >= 0f && time < length;
        if (gameObject.activeSelf != on)
            gameObject.SetActive(on);
        if (!on)
            return;
        if (height == 0f)
            Build();
        float screen = ((RectTransform)transform).rect.height;
        column.anchoredPosition = new Vector2(column.anchoredPosition.x, -screen + (screen + height) * (time / length));
    }

    void Build()
    {
        for (int i = column.childCount - 1; i >= 0; i--)
        {
            GameObject old = column.GetChild(i).gameObject;
            if (old == heading.gameObject || old == lines.gameObject)
                continue;
            if (Application.isPlaying)
                Destroy(old);
            else
                DestroyImmediate(old);
        }
        float y = 0f;
        foreach ((string title, string text) in Sections())
        {
            float left = Put(heading, title, y), right = Put(lines, text, y);
            y -= Mathf.Max(left, right) + gap;
        }
        height = -y - gap;
        heading.gameObject.SetActive(false);
        lines.gameObject.SetActive(false);
    }

    // Returns how high it is.
    float Put(Text model, string words, float y)
    {
        Text copy = Instantiate(model, column);
        copy.gameObject.SetActive(true);
        copy.name = words.Length > 24 ? words.Substring(0, 24) : words;
        copy.text = words;
        RectTransform place = copy.rectTransform;
        place.anchoredPosition = new Vector2(place.anchoredPosition.x, y);
        place.sizeDelta = new Vector2(place.sizeDelta.x, copy.preferredHeight);
        return copy.preferredHeight;
    }

    // Hard spaces keep a name, and the dot after it, on one row.
    static string InRows(List<string> names)
    {
        const char Hard = '\u00A0';
        return string.Join($"{Hard}\u00B7 ", names.ConvertAll(name => name.Replace(' ', Hard)));
    }

    List<(string, string)> Sections()
    {
        var sections = new List<(string, string)>();
        string title = "";
        var names = new List<string>();
        int headings = 0;
        void Close()
        {
            if (names.Count > 0 && headings > skipped)
                sections.Add((title, names.Count > mostRows ? InRows(names) : string.Join("\n", names)));
            names.Clear();
        }
        foreach (string raw in list.text.Split('\n'))
        {
            string line = raw.Trim();
            if (line.StartsWith("# "))
            {
                Close();
                title = line.Substring(2);
                headings++;
            }
            else if (line.Length > 0)
                names.Add(line);
        }
        Close();
        return sections;
    }
}
