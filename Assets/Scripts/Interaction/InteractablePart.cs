using UnityEngine;

/// <summary>Makes a separate object, such as the door in front of a morgue tray, count as part of an Interactable.
/// Needs a collider on itself or a child.</summary>
public class InteractablePart : MonoBehaviour
{
    [Tooltip("What the player uses when they look at this.")]
    [SerializeField] Interactable whole;

    public Interactable Whole => whole;
}
