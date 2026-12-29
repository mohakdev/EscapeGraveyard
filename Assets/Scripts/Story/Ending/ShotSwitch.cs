using UnityEngine;

/// <summary>Shows objects only between two moments of a picture.</summary>
public class ShotSwitch : ShotPart
{
    [SerializeField] GameObject[] objects = {};
    [Tooltip("In seconds from the start of the picture.")]
    [SerializeField] float from;
    [SerializeField] float until = 1000f;

    public override void Show(float time)
    {
        foreach (GameObject item in objects)
            item.SetActive(time >= from && time < until);
    }
}
