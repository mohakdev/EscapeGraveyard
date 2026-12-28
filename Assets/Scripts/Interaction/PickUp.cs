using UnityEngine;

/// <summary>Something the player can take and carry. What they have is remembered by the object's name, so each needs its own.</summary>
public class PickUp : Interactable
{
    [SerializeField] string prompt = "Press E to take it";
    [Tooltip("Shown on screen when the player takes it. Empty shows nothing.")]
    [SerializeField] string message = "";
    [SerializeField] AudioClip sound;
    [SerializeField, Range(0f, 1f)] float volume = 0.8f;

    /// <summary>True once the player has it.</summary>
    public bool Taken => Story.Has(Id);

    /// <summary>What the player took first has the lowest number. -1 if they don't have it.</summary>
    public int Order => Story.Order(Id);

    string Id => "Taken: " + name;

    public override float AimPadding => 0.05f;
    public override string Prompt => prompt;
    public override bool CanInteract => !Taken;

    void Start()
    {
        if (Taken)
            Hide();
    }

    protected override void Use()
    {
        Story.Set(Id);
        if (sound != null)
            AudioSource.PlayClipAtPoint(sound, transform.position, volume);
        ScreenMessage.Show(message);
        Hide();
    }

    void Hide()
    {
        SetVisible(false);
        foreach (Collider part in GetComponentsInChildren<Collider>())
            part.enabled = false;
    }

    /// <summary>Shows it again, for example while it is in the player's hand. It can't be taken a second time.</summary>
    public void SetVisible(bool visible)
    {
        foreach (Renderer part in GetComponentsInChildren<Renderer>())
            part.enabled = visible;
    }
}
