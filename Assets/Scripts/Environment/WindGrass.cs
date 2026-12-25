using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

/// <summary>Scatters grass on every collider whose name starts with "Ground" and draws it with GPU instancing.</summary>
[ExecuteAlways]
public class WindGrass : MonoBehaviour
{
    const int BatchSize = 400;
    const float CellSize = 8f;

    [SerializeField] Material material;
    [Tooltip("Width and length of the area to cover, centred on this object.")]
    [SerializeField] Vector2 area = new Vector2(70f, 70f);
    [Tooltip("Clumps per square metre.")]
    [SerializeField, Range(0.5f, 12f)] float density = 5f;
    [SerializeField] Vector2 heightRange = new Vector2(0.18f, 0.55f);
    [SerializeField] float drawDistance = 38f;
    [SerializeField] int seed = 7;

    class Cell { public Bounds bounds; public readonly List<Matrix4x4[]> batches = new List<Matrix4x4[]>(); }

    readonly List<Cell> cells = new List<Cell>();
    readonly Plane[] planes = new Plane[6];
    Mesh mesh;
    bool built;

    void OnEnable()
    {
        built = false;
        RenderPipelineManager.beginCameraRendering += Draw;
    }

    void OnDisable()
    {
        RenderPipelineManager.beginCameraRendering -= Draw;
        if (mesh != null)
            DestroyImmediate(mesh);
    }

    void OnValidate() => built = false;

    void Update()
    {
        // Built on the first frame rather than in OnEnable so all ground colliders exist.
        if (!built)
            Rebuild();
    }

    public void Rebuild()
    {
        built = true;
        if (mesh == null)
            mesh = BuildClump();
        cells.Clear();
        Physics.SyncTransforms();

        var random = new System.Random(seed);
        float Range(float a, float b) => a + (float)random.NextDouble() * (b - a);
        var matrices = new List<Matrix4x4>();
        Vector3 origin = transform.position - new Vector3(area.x, 0f, area.y) * 0.5f;

        for (float cx = 0f; cx < area.x; cx += CellSize)
        {
            for (float cz = 0f; cz < area.y; cz += CellSize)
            {
                matrices.Clear();
                int count = Mathf.RoundToInt(CellSize * CellSize * density);
                for (int i = 0; i < count; i++)
                {
                    Vector3 p = origin + new Vector3(cx + Range(0f, CellSize), 20f, cz + Range(0f, CellSize));
                    float patch = Mathf.PerlinNoise(p.x * 0.17f + 50f, p.z * 0.17f + 50f);
                    float spin = Range(0f, 360f), size = Range(0.7f, 1.2f), keep = Range(0f, 1f);
                    if (keep > patch * 1.7f || !Physics.Raycast(p, Vector3.down, out RaycastHit hit, 30f, ~0, QueryTriggerInteraction.Ignore)
                        || !hit.collider.name.StartsWith("Ground"))
                        continue;
                    float height = Mathf.Lerp(heightRange.x, heightRange.y, patch) * size;
                    matrices.Add(Matrix4x4.TRS(hit.point - Vector3.up * 0.02f, Quaternion.Euler(0f, spin, 0f), new Vector3(size, height, size)));
                }
                if (matrices.Count == 0)
                    continue;

                var cell = new Cell { bounds = new Bounds(origin + new Vector3(cx + CellSize * 0.5f, 0.3f, cz + CellSize * 0.5f), new Vector3(CellSize + 1f, 2f, CellSize + 1f)) };
                for (int i = 0; i < matrices.Count; i += BatchSize)
                    cell.batches.Add(matrices.GetRange(i, Mathf.Min(BatchSize, matrices.Count - i)).ToArray());
                cells.Add(cell);
            }
        }
    }

    void Draw(ScriptableRenderContext context, Camera cam)
    {
        if (material == null || mesh == null || cam.cameraType == CameraType.Preview)
            return;
        GeometryUtility.CalculateFrustumPlanes(cam, planes);
        float maxSqr = cam.cameraType == CameraType.Game ? drawDistance * drawDistance : float.MaxValue;
        foreach (Cell cell in cells)
        {
            if (cell.bounds.SqrDistance(cam.transform.position) > maxSqr || !GeometryUtility.TestPlanesAABB(planes, cell.bounds))
                continue;
            var parameters = new RenderParams(material) { camera = cam, worldBounds = cell.bounds, shadowCastingMode = ShadowCastingMode.Off, receiveShadows = true, layer = gameObject.layer };
            foreach (Matrix4x4[] batch in cell.batches)
                Graphics.RenderMeshInstanced(parameters, mesh, 0, batch);
        }
    }

    // Six curved blades, one unit tall; uv.y runs 0 (root) to 1 (tip) so the shader knows how far to bend.
    static Mesh BuildClump()
    {
        var random = new System.Random(3);
        float Range(float a, float b) => a + (float)random.NextDouble() * (b - a);
        var vertices = new List<Vector3>();
        var normals = new List<Vector3>();
        var uvs = new List<Vector2>();
        var triangles = new List<int>();
        for (int blade = 0; blade < 6; blade++)
        {
            float angle = blade * 60f + Range(-25f, 25f);
            Vector3 outward = Quaternion.Euler(0f, angle, 0f) * Vector3.forward;
            Vector3 side = Vector3.Cross(Vector3.up, outward) * Range(0.012f, 0.02f);
            Vector3 root = outward * Range(0.01f, 0.09f);
            float height = Range(0.6f, 1f), lean = Range(0.05f, 0.17f), u = Range(0f, 1f);
            int start = vertices.Count;
            for (int ring = 0; ring < 3; ring++)
            {
                float t = ring / 3f;
                Vector3 centre = root + outward * (lean * t * t) + Vector3.up * (height * t);
                float width = 1f - t * 0.6f;
                vertices.Add(centre - side * width);
                vertices.Add(centre + side * width);
                for (int k = 0; k < 2; k++) { normals.Add(outward); uvs.Add(new Vector2(u, t)); }
            }
            vertices.Add(root + outward * lean + Vector3.up * height);
            normals.Add(outward);
            uvs.Add(new Vector2(u, 1f));
            for (int ring = 0; ring < 2; ring++)
            {
                int a = start + ring * 2;
                triangles.AddRange(new[] { a, a + 2, a + 1, a + 1, a + 2, a + 3 });
            }
            triangles.AddRange(new[] { start + 4, start + 6, start + 5 });
        }
        var result = new Mesh { name = "Grass Clump", hideFlags = HideFlags.HideAndDontSave };
        result.SetVertices(vertices);
        result.SetNormals(normals);
        result.SetUVs(0, uvs);
        result.SetTriangles(triangles, 0);
        result.RecalculateBounds();
        return result;
    }
}
