using UnityEngine;

/// <summary>Where the car comes to rest: this object stands where the wreck stands and faces the way it faces. The drive ends here and the credits begin here.</summary>
public class CrashSite : MonoBehaviour
{
    [Tooltip("Sky, light and fog as the car hits the tree. The credits start from it.")]
    public Daylight.Look sky;
}
