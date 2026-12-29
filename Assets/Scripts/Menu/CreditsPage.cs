using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.InputSystem.UI;
using UnityEngine.UI;

/// <summary>Fills the credits page from a text file, where a line that starts with "# " is a heading and an empty line is a gap, and scrolls it.
/// The ScrollRect sees to the wheel, dragging and the bar; this adds the keys and the gamepad, which are free to scroll because Back is
/// the only entry on the page.</summary>
[RequireComponent(typeof(ScrollRect))]
public class CreditsPage : MonoBehaviour
{
    [SerializeField] TextAsset credits;
    [Tooltip("Copied for each heading. Switched off, so that it doesn't show itself.")]
    [SerializeField] Text heading;
    [Tooltip("Copied for each plain line. Switched off too.")]
    [SerializeField] Text line;
    [Tooltip("Height of an empty line.")]
    [SerializeField] float gap = 18f;
    [Tooltip("How far a held key scrolls in a second.")]
    [SerializeField] float keySpeed = 800f;

    ScrollRect scroll;

    void Awake()
    {
        scroll = GetComponent<ScrollRect>();
        foreach (string row in credits.text.Trim().Split('\n'))
        {
            string text = row.Trim();
            if (text.Length == 0)
            {
                var space = new GameObject("Gap", typeof(RectTransform), typeof(LayoutElement));
                space.transform.SetParent(scroll.content, false);
                space.GetComponent<LayoutElement>().minHeight = gap;
                continue;
            }
            bool isHeading = text.StartsWith("# ");
            Text copy = Instantiate(isHeading ? heading : line, scroll.content);
            copy.name = copy.text = isHeading ? text.Substring(2) : text;
            copy.gameObject.SetActive(true);
        }
    }

    // From the top every time the page opens.
    void OnEnable()
    {
        scroll.StopMovement();
        scroll.verticalNormalizedPosition = 1f;
    }

    void Update()
    {
        var input = EventSystem.current.currentInputModule as InputSystemUIInputModule;
        float push = input != null ? input.move.action.ReadValue<Vector2>().y : 0f;
        // As speed rather than position, so that it glides to a stop as it does after the wheel.
        if (push != 0f)
            scroll.velocity = new Vector2(0f, -push * keySpeed);
    }
}
