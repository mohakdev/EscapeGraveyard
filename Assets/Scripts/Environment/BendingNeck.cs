using System.Collections.Generic;
using UnityEngine;

/// <summary>Bends a mesh at the neck: the top goes with the head, the low end with something else, and what is in between bends. On long hair, the
/// ends hang from this object while the top turns with the head. On the head itself, the end of the neck stays in the collar.
/// The pivot of the mesh has to be the head's.</summary>
public class BendingNeck : MonoBehaviour
{
    [SerializeField] Transform head;
    [Tooltip("What the low end goes with. Leave it empty for this object itself.")]
    [SerializeField] Transform low;
    [Tooltip("Above the first height it goes with the head, below the second with the low end, in metres from the neck.")]
    [SerializeField] Vector2 bend = new Vector2(0.02f, -0.26f);

    // Every ghost has the same hair and the same neck, so each is worked out only once.
    static readonly Dictionary<Mesh, Mesh> bending = new Dictionary<Mesh, Mesh>();

    void Awake()
    {
        Transform end = low != null ? low : transform;
        var skin = GetComponent<SkinnedMeshRenderer>();
        Mesh shape = skin != null ? skin.sharedMesh : GetComponent<MeshFilter>().sharedMesh;
        if (skin == null)
        {
            var still = GetComponent<MeshRenderer>();
            skin = new GameObject("Bending").AddComponent<SkinnedMeshRenderer>();
            skin.transform.SetParent(transform, false);
            skin.sharedMaterials = still.sharedMaterials;
            skin.shadowCastingMode = still.shadowCastingMode;
            still.enabled = false;
        }
        skin.bones = new[] { head, end };
        skin.rootBone = transform;
        // Where the head sits on the low end when neither is turned.
        skin.sharedMesh = Bend(shape, end == transform ? Vector3.zero : head.localPosition);
        // Wherever the head goes, it is never cut off at the edge of the view.
        Bounds room = shape.bounds;
        room.Expand(1f);
        skin.localBounds = room;
    }

    Mesh Bend(Mesh shape, Vector3 place)
    {
        if (bending.TryGetValue(shape, out Mesh done) && done != null)
            return done;
        done = Instantiate(shape);
        Vector3[] points = shape.vertices;
        var weights = new BoneWeight[points.Length];
        for (int i = 0; i < points.Length; i++)
        {
            float up = Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(bend.y, bend.x, points[i].y));
            weights[i] = new BoneWeight { boneIndex0 = 0, weight0 = up, boneIndex1 = 1, weight1 = 1f - up };
        }
        done.boneWeights = weights;
        done.bindposes = new[] { Matrix4x4.identity, Matrix4x4.Translate(place) };
        bending[shape] = done;
        return done;
    }

    // The editor keeps static values between runs, so clear them.
    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
    static void Clear() => bending.Clear();
}
