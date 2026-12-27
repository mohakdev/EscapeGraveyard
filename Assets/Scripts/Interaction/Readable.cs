using UnityEngine;

/// <summary>A book or note the player can pick up and read.</summary>
public class Readable : Interactable
{
    [SerializeField] BookText text;
    [SerializeField] AudioClip openSound;

    public BookText Text => text;

    /// <summary>True once the player has opened it.</summary>
    public bool HasBeenRead { get; private set; }

    public override bool CanInteract => text != null;
    public override float AimPadding => 0.04f;
    public override string Prompt => "Press E to read";

    protected override void Use()
    {
        HasBeenRead = true;
        BookReader.Open(text);
        if (openSound != null)
            AudioSource.PlayClipAtPoint(openSound, transform.position, 0.6f);
    }
}
