using UnityEngine;

/// <summary>The words of one book or note. Create more with Create > Graveyard > Book Text.</summary>
[CreateAssetMenu(menuName = "Graveyard/Book Text", fileName = "New Book")]
public class BookText : ScriptableObject
{
    public string title;
    [Tooltip("On: one loose page at a time. Off: an open book showing two pages.")]
    public bool singleSheet;
    [Tooltip("0: the writing is as large as fits. Set a size, about 34 to 50, where bigger writing would break lines that belong whole, as in a verse or a list.")]
    [Min(0)] public int largestText;
    [Tooltip("Text shrinks to fit, but about 450 characters a page reads best.")]
    [TextArea(8, 24)] public string[] pages = { "" };
}
