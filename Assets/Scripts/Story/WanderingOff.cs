using UnityEngine;

/// <summary>During one chapter, the player says a line if they wander off instead of going where they should: when they have turned
/// back a long way, or have been about for a while without getting any nearer.</summary>
public class WanderingOff : MonoBehaviour
{
    [SerializeField] Chapter chapter = Chapter.LockedGate;
    [Tooltip("Where they should be going.")]
    [SerializeField] Transform goal;
    [Tooltip("Metres further from the goal than the nearest they have been.")]
    [SerializeField] float tooFar = 12f;
    [Tooltip("Seconds without getting any nearer.")]
    [SerializeField] float patience = 75f;
    [Tooltip("A box round the building they have left, such as its fog box. Nothing counts while they are inside.")]
    [SerializeField] Transform building;
    [SerializeField] FirstPersonController player;
    [SerializeField] Dialogue dialogue;
    [Tooltip("The number of the line they say.")]
    [SerializeField] int line = 5;

    float nearest = float.MaxValue, waited;

    void Update()
    {
        if (Story.Chapter > chapter)
            enabled = false;
        if (Story.Chapter != chapter || player.InputBlocked || Dialogue.IsTalking || IsInside())
            return;

        float distance = Vector3.ProjectOnPlane(goal.position - player.transform.position, Vector3.up).magnitude;
        waited += Time.deltaTime;
        if (distance < nearest - 1f)
        {
            nearest = distance;
            waited = 0f;
        }
        if (distance <= nearest + tooFar && waited < patience)
            return;
        dialogue.Say(line);
        enabled = false;
    }

    bool IsInside()
    {
        Vector3 spot = building.InverseTransformPoint(player.transform.position + Vector3.up);
        return Mathf.Abs(spot.x) < 0.5f && Mathf.Abs(spot.y) < 0.5f && Mathf.Abs(spot.z) < 0.5f;
    }
}
