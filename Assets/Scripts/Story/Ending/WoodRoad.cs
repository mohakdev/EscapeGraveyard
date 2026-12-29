using UnityEngine;

/// <summary>The middle line of a road laid out of 20 m pieces. Each piece runs straight or bends evenly, and starts where the last one ended.</summary>
public class WoodRoad : MonoBehaviour
{
    /// <summary>Length of a piece, in metres.</summary>
    public const float Piece = 20f;

    [Tooltip("How far each piece turns, in degrees, in the order they are driven. Right is positive.")]
    [SerializeField] float[] turns = {};

    Pose[] starts;

    /// <summary>Length of the whole road, in metres.</summary>
    public float Length => turns.Length * Piece;

    void OnValidate() => starts = null;

    /// <summary>A spot on the road, facing along it: metres from the start, and metres to the right of the middle.</summary>
    public Pose At(float along, float right = 0f)
    {
        if (starts == null || starts.Length != turns.Length)
            Measure();
        int i = Mathf.Clamp(Mathf.FloorToInt(along / Piece), 0, turns.Length - 1);
        Pose bit = Bend(turns[i], along - i * Piece);
        Quaternion heading = starts[i].rotation * bit.rotation;
        Vector3 local = starts[i].position + starts[i].rotation * bit.position + heading * Vector3.right * right;
        return new Pose(transform.TransformPoint(local), transform.rotation * heading);
    }

    /// <summary>How sharply the road bends here, in degrees for each metre, evened out over a few metres.</summary>
    public float Bending(float along)
    {
        const float Reach = 7f;
        return Mathf.DeltaAngle(At(along - Reach).rotation.eulerAngles.y, At(along + Reach).rotation.eulerAngles.y) / (2f * Reach);
    }

    void Measure()
    {
        starts = new Pose[turns.Length];
        Pose at = Pose.identity;
        for (int i = 0; i < turns.Length; i++)
        {
            starts[i] = at;
            Pose bit = Bend(turns[i], Piece);
            at = new Pose(at.position + at.rotation * bit.position, at.rotation * bit.rotation);
        }
    }

    // How far along an even bend, seen from where it begins.
    static Pose Bend(float turn, float metres)
    {
        float perMetre = turn * Mathf.Deg2Rad / Piece, angle = perMetre * metres;
        Vector3 position = Mathf.Approximately(turn, 0f)
            ? new Vector3(0f, 0f, metres)
            : new Vector3((1f - Mathf.Cos(angle)) / perMetre, 0f, Mathf.Sin(angle) / perMetre);
        return new Pose(position, Quaternion.Euler(0f, angle * Mathf.Rad2Deg, 0f));
    }
}
