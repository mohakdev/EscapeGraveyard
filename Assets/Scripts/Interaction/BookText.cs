using UnityEngine;

/// <summary>The words of one book or note. Create more with Create > Graveyard > Book Text.</summary>
[CreateAssetMenu(menuName = "Graveyard/Book Text", fileName = "New Book")]
public class BookText : ScriptableObject
{
    public string title;
    [Tooltip("On: one loose page at a time. Off: an open book showing two pages.")]
    public bool singleSheet;
    [Tooltip("Text shrinks to fit, but about 450 characters a page reads best.")]
    [TextArea(8, 24)] public string[] pages = { "" };
}
