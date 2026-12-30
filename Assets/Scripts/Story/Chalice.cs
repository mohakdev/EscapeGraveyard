using UnityEngine;

/// <summary>One of the five chalices on the altar. The player can only use it with something to lay in it: see Offering, on their parent.</summary>
public class Chalice : Interactable
{
    [SerializeField] Offering offering;
    [Tooltip("Height of its rim above its foot, in metres.")]
    [SerializeField] float rim = 0.285f;

    public override string Prompt => offering.Prompt;
    public override bool CanInteract => offering.CanLay;
    public override float AimPadding => 0.06f;
    public override float Reach => 1.9f;

    /// <summary>The middle of its opening.</summary>
    public Vector3 Rim => transform.position + Vector3.up * rim;

    /// <summary>What the story remembers once something lies in this one.</summary>
    public string FilledId => "Filled: " + name;

    protected override void Use() => offering.Lay(this);
}
