using UnityEngine;

/// <summary>Something that moves or changes during one picture of the credits.</summary>
public abstract class ShotPart : MonoBehaviour
{
    /// <summary>Puts it where it belongs at this moment, in seconds since the picture began. Must not depend on what was shown before.</summary>
    public abstract void Show(float time);
}
