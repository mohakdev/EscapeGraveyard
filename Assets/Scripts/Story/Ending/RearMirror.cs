using UnityEngine;

/// <summary>A real reflection in the rear-view mirror. A second camera stands where the driver's eye would be on the other side of the
/// glass and looks out through it. It only draws while the glass is in view.</summary>
[DefaultExecutionOrder(50)] // after the driver's head and the car have moved
public class RearMirror : MonoBehaviour
{
    [Tooltip("Middle of the glass. Z points out of it, Y up.")]
    [SerializeField] Transform glass;
    [Tooltip("Half the width and half the height of the glass, in metres.")]
    [SerializeField] Vector2 half = new Vector2(0.12f, 0.034f);
    [Tooltip("Below 1 the glass is curved, as in many cars, and shows more of what is behind.")]
    [SerializeField, Range(0.4f, 1f)] float flatness = 1f;
    [SerializeField] Renderer picture;
    [SerializeField] Camera reflection;
    [Tooltip("How many dots high the picture is.")]
    [SerializeField] int resolution = 420;
    [SerializeField] float farPlane = 60f;

    static readonly int MapId = Shader.PropertyToID("_BaseMap");

    RenderTexture target;
    MaterialPropertyBlock block;

    /// <summary>The camera that looks at the mirror.</summary>
    public Camera Viewer { get; set; }

    /// <summary>Where the glass is, for a camera that turns towards it.</summary>
    public Vector3 Position => glass.position;

    void OnEnable() => reflection.enabled = false;

    void OnDisable()
    {
        reflection.enabled = false;
        reflection.targetTexture = null;
        if (target != null)
            target.Release();
        target = null;
    }

    void LateUpdate()
    {
        bool seen = Viewer != null && Aim();
        reflection.enabled = seen;
    }

    /// <summary>Draws the reflection right now. For looking at a single moment in the editor.</summary>
    public void Draw()
    {
        if (Viewer != null && Aim())
            reflection.Render();
    }

    // Puts the second camera in place. False if the glass can't be seen from here.
    bool Aim()
    {
        Vector3 from = Quaternion.Inverse(glass.rotation) * (Viewer.transform.position - glass.position);
        Vector3 onScreen = Viewer.WorldToViewportPoint(glass.position);
        if (from.z < 0.02f || onScreen.z < 0f || onScreen.x < -0.5f || onScreen.x > 1.5f || onScreen.y < -0.5f || onScreen.y > 1.5f)
            return false;
        from *= flatness;
        if (target == null)
        {
            target = new RenderTexture(Mathf.RoundToInt(resolution * half.x / half.y), resolution, 24, RenderTextureFormat.DefaultHDR) { name = "Rear Mirror", hideFlags = HideFlags.HideAndDontSave, antiAliasing = 2 };
            block = new MaterialPropertyBlock();
            block.SetTexture(MapId, target);
        }
        picture.SetPropertyBlock(block);
        reflection.targetTexture = target;
        reflection.transform.SetPositionAndRotation(glass.position + glass.rotation * new Vector3(from.x, from.y, -from.z), glass.rotation);
        reflection.nearClipPlane = from.z;
        reflection.farClipPlane = farPlane;
        // The four corners of the glass are the four corners of the picture.
        reflection.projectionMatrix = Matrix4x4.Frustum(-half.x - from.x, half.x - from.x, -half.y - from.y, half.y - from.y, from.z, farPlane);
        return true;
    }
}
