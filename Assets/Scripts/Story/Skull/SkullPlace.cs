using UnityEngine;

/// <summary>The middle of the floor in the hidden room, where the skull goes. Setting it down starts the release. Needs a flat collider on the
/// floor. The player only finds out about it once they carry the skull.</summary>
public class SkullPlace : Interactable
{
    /// <summary>What the story remembers once they have the skull, and once it lies here.</summary>
    public const string TakenId = "Taken: Devil's Skull", PlacedId = "Placed: Devil's Skull";

    [SerializeField] string prompt = "Press E to set the skull down";
    [SerializeField] Release release;
    [Tooltip("How far beside it the player may point and still use it, in metres.")]
    [SerializeField] float aimPadding = 0.35f;

    [Tooltip("The chalk cross that shows where it goes. There once they carry the skull, so that it wasn't there when they left.")]
    [SerializeField] GameObject cross;

    public override string Prompt => prompt;
    public override float AimPadding => aimPadding;
    public override bool CanInteract => Story.Has(TakenId) && Story.Chapter < Chapter.Release && !release.IsPlaying;

    protected override void Use() => release.Play();

    void Start() => ShowCross();

    void Update() => ShowCross();

    void ShowCross()
    {
        bool there = Story.Has(TakenId);
        if (cross != null && cross.activeSelf != there)
            cross.SetActive(there);
    }
}
