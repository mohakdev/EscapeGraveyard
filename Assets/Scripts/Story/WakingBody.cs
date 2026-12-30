using System;
using UnityEngine;

/// <summary>The player's own body, seen while they lie on the slab, sit up and get to their feet. WakeUpScene moves it along with the eyes.
/// The legs come as stiff models; this gives them knees and ankles when the scene starts.</summary>
public class WakingBody : MonoBehaviour
{
    [Serializable]
    public struct Pose
    {
        [Tooltip("Where the hips are. Forward (z) is the front of the body and up (y) runs along the spine. Empty means standing where the player stands.")]
        public Transform hips;
        [Tooltip("How far each thigh is raised, in degrees: 0 in line with the spine, 90 sitting. X is the left one.")]
        public Vector2 thighs;
        [Tooltip("How far each knee is bent, in degrees. X is the left one.")]
        public Vector2 knees;
        [Tooltip("How far the toes point down, in degrees.")]
        public float toes;
    }

    [Tooltip("One for each of the scene's looks, in the same order.")]
    [SerializeField] Pose[] poses;
    [Tooltip("Everything hangs on this. Its pivot is between the hips.")]
    [SerializeField] Transform hips;
    [Tooltip("Need Read/Write on in the model's import settings.")]
    [SerializeField] MeshFilter leftLeg, rightLeg;
    [Tooltip("Chest and arms. Only shown lying down: sitting up they are too close under the eyes.")]
    [SerializeField] GameObject upperBody;
    [Tooltip("How many of the poses, from the first, are lying down.")]
    [SerializeField] int lyingPoses = 3;
    [Tooltip("How far each leg turns outwards, in degrees.")]
    [SerializeField] float splay = 4f;

    // Of the model, in metres below the hip.
    const float KneeHeight = 0.45f, AnkleHeight = 0.86f, HipHeight = 0.93f;

    Transform leftKnee, rightKnee, leftAnkle, rightAnkle;

    void Awake()
    {
        (leftKnee, leftAnkle) = AddJoints(leftLeg);
        (rightKnee, rightAnkle) = AddJoints(rightLeg);
    }

    /// <summary>Puts the body part of the way from one pose to the next.</summary>
    /// <param name="k">0 to 1.</param>
    public void Move(int from, int to, float k, Transform player)
    {
        Pose a = poses[from], b = poses[to];
        Place(a, player, out Vector3 fromPosition, out Quaternion fromRotation);
        Place(b, player, out Vector3 toPosition, out Quaternion toRotation);
        hips.SetPositionAndRotation(Vector3.Lerp(fromPosition, toPosition, k), Quaternion.Slerp(fromRotation, toRotation, k));
        upperBody.SetActive(to < lyingPoses);
        // The knees follow late, so that the feet clear the edge before they drop.
        float late = Mathf.SmoothStep(0f, 1f, (k - 0.3f) / 0.7f);
        Vector2 thighs = Vector2.Lerp(a.thighs, b.thighs, k), knees = Vector2.Lerp(a.knees, b.knees, late);
        float toes = Mathf.Lerp(a.toes, b.toes, k);
        Bend(leftLeg.transform, leftKnee, leftAnkle, thighs.x, knees.x, toes, -splay);
        Bend(rightLeg.transform, rightKnee, rightAnkle, thighs.y, knees.y, toes, splay);
    }

    static void Bend(Transform leg, Transform knee, Transform ankle, float thigh, float bend, float toes, float outwards)
    {
        leg.localRotation = Quaternion.Euler(-thigh, 0f, 0f) * Quaternion.Euler(0f, outwards, 0f);
        knee.localRotation = Quaternion.Euler(bend, 0f, 0f);
        ankle.localRotation = Quaternion.Euler(toes, 0f, 0f);
    }

    static void Place(Pose pose, Transform player, out Vector3 position, out Quaternion rotation)
    {
        if (pose.hips != null)
        {
            pose.hips.GetPositionAndRotation(out position, out rotation);
            return;
        }
        rotation = player.rotation;
        position = player.position + rotation * new Vector3(0f, HipHeight, -0.08f);
    }

    // The leg object itself is the hip joint. Around the knee and the ankle the skin follows both sides a little, so it bends instead of breaking.
    static (Transform knee, Transform ankle) AddJoints(MeshFilter leg)
    {
        Transform hip = leg.transform;
        Transform knee = Joint("Knee", hip, KneeHeight), ankle = Joint("Ankle", knee, AnkleHeight - KneeHeight);
        Mesh mesh = Instantiate(leg.sharedMesh);
        Vector3[] points = mesh.vertices;
        var weights = new BoneWeight[points.Length];
        for (int i = 0; i < points.Length; i++)
        {
            float down = -points[i].y;
            float below = Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(KneeHeight - 0.08f, KneeHeight + 0.08f, down));
            float foot = Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(AnkleHeight - 0.03f, AnkleHeight + 0.02f, down));
            weights[i] = new BoneWeight { boneIndex0 = 0, weight0 = 1f - below, boneIndex1 = 1, weight1 = below - foot, boneIndex2 = 2, weight2 = foot };
        }
        mesh.boneWeights = weights;
        mesh.bindposes = new[] { Matrix4x4.identity, knee.worldToLocalMatrix * hip.localToWorldMatrix, ankle.worldToLocalMatrix * hip.localToWorldMatrix };
        // An object has one renderer, so the new one takes the old one's place.
        Material[] materials = leg.GetComponent<MeshRenderer>().sharedMaterials;
        var skin = leg.gameObject.AddComponent<SkinnedMeshRenderer>();
        skin.sharedMaterials = materials;
        skin.sharedMesh = mesh;
        skin.bones = new[] { hip, knee, ankle };
        skin.updateWhenOffscreen = true;
        return (knee, ankle);
    }

    static Transform Joint(string name, Transform parent, float below)
    {
        Transform joint = new GameObject(name).transform;
        joint.SetParent(parent, false);
        joint.localPosition = Vector3.down * below;
        return joint;
    }

    void OnDestroy()
    {
        foreach (MeshFilter leg in new[] { leftLeg, rightLeg })
            if (leg != null && leg.TryGetComponent(out SkinnedMeshRenderer skin))
                Destroy(skin.sharedMesh);
    }
}
