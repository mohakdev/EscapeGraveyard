/// <summary>A key the player can take. The KeyDoor or locked Openable it belongs to points at it.</summary>
public class KeyItem : PickUp
{
    /// <summary>From its pivot forward to the tip, and back to the middle of the bow where the fingers hold it, in metres.</summary>
    public float TipDistance => 0.066f * transform.lossyScale.x;
    public float BowDistance => 0.0496f * transform.lossyScale.x;
}
