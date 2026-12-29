using UnityEngine;
using UnityEngine.UI;

/// <summary>The black over the picture, and the two bars that make it as wide as a cinema film.</summary>
public class CinemaScreen : MonoBehaviour
{
    [Tooltip("Covers the whole screen.")]
    [SerializeField] Graphic black;
    [Tooltip("Stretched across the top edge.")]
    [SerializeField] RectTransform topBar;
    [Tooltip("Stretched across the bottom edge.")]
    [SerializeField] RectTransform bottomBar;
    [Tooltip("Width of the picture between the bars for a height of 1.")]
    [SerializeField] float width = 2.39f;

    /// <summary>0 shows the picture, 1 is black.</summary>
    public float Black
    {
        set
        {
            Color colour = black.color;
            colour.a = Mathf.Clamp01(value);
            black.color = colour;
            black.enabled = value > 0f;
        }
    }

    /// <summary>0 without bars, 1 with. Screens that are wider than the film get none.</summary>
    public float Bars
    {
        set
        {
            var screen = (RectTransform)topBar.parent;
            Rect area = screen.rect;
            float bar = Mathf.Max(0f, (area.height - area.width / width) * 0.5f) * Mathf.Clamp01(value);
            topBar.sizeDelta = bottomBar.sizeDelta = new Vector2(0f, bar);
        }
    }
}
