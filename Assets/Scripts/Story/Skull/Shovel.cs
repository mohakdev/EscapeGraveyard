using UnityEngine;

/// <summary>The shovel in the burial store. The player has no use for it until they have read whose grave to dig up; from then on it is an
/// ordinary PickUp. Goes on an object named Shovel.</summary>
public class Shovel : PickUp
{
    [Header("Too early")]
    [Tooltip("It can be taken from this chapter on.")]
    [SerializeField] Chapter from = Chapter.DevilsGrave;
    [Tooltip("Shown on screen when the player tries it before.")]
    [SerializeField] string tooSoon = "I'm not digging anything up";

    protected override void Use()
    {
        if (Story.Chapter < from)
            ScreenMessage.Show(tooSoon);
        else
            base.Use();
    }
}
