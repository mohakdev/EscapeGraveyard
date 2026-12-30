using UnityEngine;

/// <summary>A page torn from the Undertaker's Handbook, or a letter that is kept in it. The player takes it, reads it, and puts it in the
/// Handbook. Pages go in in the order they are found, so a new one needs nothing but this.</summary>
public class TornPage : PickUp
{
    [SerializeField] BookText text;
    [Tooltip("Somebody else wrote it, so it was never part of the Handbook: folded letter paper, whole on every side, with writing of its own.")]
    [SerializeField] bool isLetter;

    public BookText Text => text;
    public bool IsLetter => isLetter;

    protected override void Use()
    {
        base.Use();
        Handbook.Keep(this);
    }
}
