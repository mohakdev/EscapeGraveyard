using UnityEngine;

/// <summary>One of the five chalices on the altar. The player can only use it while it is empty and they carry something to lay in it: see
/// Offering, on their parent.</summary>
public class Chalice : Interactable
{
    [Tooltip("Everything that can be laid in it.")]
    [SerializeField] Offering[] offerings = {};
    [Tooltip("Height of its rim above its foot, in metres.")]
    [SerializeField] float rim = 0.285f;

    // Also asked for just after it has been used, when they have nothing left to lay in it.
    public override string Prompt => Carried is Offering offering ? offering.Prompt : "";
    public override bool CanInteract => !Story.Has(FilledId) && Carried != null;
    public override float AimPadding => 0.06f;
    public override float Reach => 1.9f;

    /// <summary>The middle of its opening.</summary>
    public Vector3 Rim => transform.position + Vector3.up * rim;

    /// <summary>What the story remembers once something lies in this one.</summary>
    public string FilledId => "Filled: " + name;

    // What the player has with them that isn't in a chalice yet.
    Offering Carried => System.Array.Find(offerings, offering => offering.CanLay);

    protected override void Use() => Carried.Lay(this);
}
