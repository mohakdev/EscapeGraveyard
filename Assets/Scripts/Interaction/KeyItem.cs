using UnityEngine;

/// <summary>A key the player can take. The KeyDoor it belongs to points at it.</summary>
public class KeyItem : Interactable
{
    [SerializeField] string prompt = "Press E to take the key";
    [Tooltip("Shown on screen when the player takes it. Empty shows nothing.")]
    [SerializeField] string message = "You found a key";
    [SerializeField] AudioClip sound;
    [SerializeField, Range(0f, 1f)] float volume = 0.8f;

    /// <summary>True once the player has it.</summary>
    public bool Taken { get; private set; }

    public override float AimPadding => 0.05f;
    public override string Prompt => prompt;
    public override bool CanInteract => !Taken;

    protected override void Use()
    {
        Taken = true;
        if (sound != null)
            AudioSource.PlayClipAtPoint(sound, transform.position, volume);
        ScreenMessage.Show(message);
        SetVisible(false);
        foreach (Collider part in GetComponentsInChildren<Collider>())
            part.enabled = false;
    }

    /// <summary>Shows it again, for example while it is in a lock. It can't be taken a second time.</summary>
    public void SetVisible(bool visible)
    {
        foreach (Renderer part in GetComponentsInChildren<Renderer>())
            part.enabled = visible;
    }
}
