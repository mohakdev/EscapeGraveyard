using UnityEngine;

/// <summary>Remembers in the story that the player has set foot in a place, so that they are told what to do there. Goes on an empty object that is
/// a box, sized by its scale.</summary>
public class BeenHere : MonoBehaviour
{
    [Tooltip("What the story remembers, such as Been in: Caretaker's Room.")]
    [SerializeField] string what = "Been in: ";
    [Tooltip("Only from this chapter on.")]
    [SerializeField] Chapter from = Chapter.WakingUp;
    [SerializeField] FirstPersonController player;

    void Start() => enabled = !Story.Has(what);

    void Update()
    {
        if (Story.Chapter < from || player.InputBlocked)
            return;
        Vector3 at = transform.InverseTransformPoint(player.transform.position + Vector3.up);
        if (Mathf.Abs(at.x) > 0.5f || Mathf.Abs(at.y) > 0.5f || Mathf.Abs(at.z) > 0.5f)
            return;
        Story.Set(what);
        enabled = false;
    }

    void OnDrawGizmosSelected()
    {
        Gizmos.matrix = transform.localToWorldMatrix;
        Gizmos.color = new Color(1f, 0.5f, 0.2f);
        Gizmos.DrawWireCube(Vector3.zero, Vector3.one);
    }
}
