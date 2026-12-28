using UnityEngine;

/// <summary>A page torn from the Undertaker's Handbook. The player takes it down, reads it, and puts it in the Handbook. Pages go in
/// in the order they are found, so a new one needs nothing but this.</summary>
public class TornPage : PickUp
{
    [SerializeField] BookText text;

    public BookText Text => text;

    protected override void Use()
    {
        base.Use();
        Handbook.Keep(this);
    }
}
