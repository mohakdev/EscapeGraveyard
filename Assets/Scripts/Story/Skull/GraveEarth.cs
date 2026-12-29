using System;
using System.Runtime.InteropServices;
using UnityEngine;
using UnityEngine.Rendering;

/// <summary>The earth in and over the grave: a low mound that can really be dug. A height for every few centimetres, made into a mesh here,
/// also in the editor. Bites only ever take earth out of the pit, so its walls stay steep. In the end the floor falls away and bares the steps.
/// Its origin is on the ground at the middle of the pit's south end, z towards the headstone. It needs no collider.</summary>
[ExecuteAlways, RequireComponent(typeof(MeshFilter), typeof(MeshRenderer))]
public class GraveEarth : MonoBehaviour
{
    [Header("The mound, in metres")]
    [Tooltip("Width and length of the mesh. Its rim lies just under the grass.")]
    [SerializeField] Vector2 size = new Vector2(2.6f, 4.9f);
    [Tooltip("Where its south edge is. The pit begins at 0.")]
    [SerializeField] float southEdge = -0.75f;
    [Tooltip("Size of one square of the mesh.")]
    [SerializeField, Range(0.03f, 0.12f)] float cell = 0.045f;
    [Tooltip("Half its width, half its length, and how high it is. It falls to the ground there in a soft, uneven line.")]
    [SerializeField] Vector3 mound = new Vector3(1.12f, 2.3f, 0.24f);
    [SerializeField, Range(0f, 0.15f)] float unevenness = 0.06f;
    [SerializeField] int seed = 13;

    [Header("The pit, in metres")]
    [SerializeField] float pitHalfWidth = 0.63f;
    [Tooltip("Where it begins and ends.")]
    [SerializeField] Vector2 pitEnds = new Vector2(0f, 3.45f);
    [Tooltip("The steps of the basement model under the earth: how high and how deep each is. The first lies one rise below the ground.")]
    [SerializeField] float stepRise = 0.2333f, stepRun = 0.28f;

    [Header("Digging")]
    [Tooltip("Seconds until a bite is out, and until the earth round it has slid after.")]
    [SerializeField] float biteTime = 0.25f, slumpTime = 0.45f;
    [Tooltip("The steepest the loose earth inside the pit stands, in degrees.")]
    [SerializeField, Range(20f, 80f)] float repose = 52f;
    [Tooltip("How far it slides after each bite. More makes softer hollows.")]
    [SerializeField, Range(0, 30)] int slumpPasses = 7;

    [Header("Look")]
    [Tooltip("Metres of earth one repeat of the texture covers.")]
    [SerializeField] float metresPerRepeat = 2f;
    [Tooltip("0 is smooth, 1 is all flat faces, like the other models.")]
    [SerializeField, Range(0f, 1f)] float facets = 0.65f;

    [StructLayout(LayoutKind.Sequential)]
    struct Vertex
    {
        public Vector3 position, normal;
        public Vector4 tangent;
        public Vector2 uv;
    }

    const float Skirt = -0.3f; // how far the walls of the mound reach down once the floor has gone
    const float Tear = 0.17f; // falling earth breaks apart where it is stretched further than this
    const MeshUpdateFlags Quiet = MeshUpdateFlags.DontRecalculateBounds | MeshUpdateFlags.DontValidateIndices | MeshUpdateFlags.DontResetBoneBounds;

    // One for each corner of the squares.
    float[] xs, zs, whole, height, from, target, late, lean;
    bool[] inPit, onRim;
    Vector3[] normals;
    // One for each square. Each has four corners of its own, because its texture may lie another way than its neighbour's.
    bool[] gone;
    Vertex[] vertices;
    ushort[] indices;

    Mesh mesh;
    int columns, rows, pitCount, bites;
    int firstRow, lastRow; // what is moving
    float stepX, stepZ, moved, fallTime;
    bool moving, falling;
    Vector2 lastBite;

    /// <summary>How deep the pit is on average, in metres below the undisturbed mound.</summary>
    public float Depth { get; private set; }

    /// <summary>True once the floor of the pit has gone, or is on its way.</summary>
    public bool IsOpen { get; private set; }

    /// <summary>True while earth is moving.</summary>
    public bool IsMoving => moving;

    void OnEnable() => Ready();

    void OnDisable()
    {
        if (mesh == null)
            return;
        if (Application.isPlaying)
            Destroy(mesh);
        else
            DestroyImmediate(mesh);
        mesh = null;
    }

    void OnValidate() => height = null;

    void Update()
    {
        Ready();
        if (!moving)
            return;
        moved += Time.deltaTime;
        moving = falling ? Fall() : Slide();
        Refresh(firstRow, lastRow);
    }

    /// <summary>Takes out a shovel's bite: steep where the blade went in, sloping up towards the digger, and ragged. The earth round it slides after.</summary>
    /// <param name="worldPoint">The middle of it.</param>
    /// <param name="direction">Away from the digger, along world x and z.</param>
    public void Bite(Vector3 worldPoint, Vector2 direction, float width, float length, float depth)
    {
        Ready();
        if (IsOpen)
            return;
        Vector3 middle = transform.InverseTransformPoint(worldPoint);
        Vector3 along = transform.InverseTransformDirection(new Vector3(direction.x, 0f, direction.y));
        along.y = 0f;
        along = along.sqrMagnitude > 1e-6f ? along.normalized : Vector3.forward;
        lastBite = new Vector2(middle.x, middle.z);
        bites++;

        float reach = (width + length) * 0.6f;
        int first = Mathf.Clamp(Mathf.FloorToInt((middle.z - reach - southEdge) / stepZ), 0, rows - 1);
        int last = Mathf.Clamp(Mathf.CeilToInt((middle.z + reach - southEdge) / stepZ), 0, rows - 1);
        int slideFirst = Mathf.Max(first - slumpPasses, 0), slideLast = Mathf.Min(last + slumpPasses, rows - 1);
        Array.Copy(height, from, height.Length);
        for (int i = slideFirst * columns; i < (slideLast + 1) * columns; i++)
            late[i] = 0.35f + 0.65f * Hash(i, bites);

        for (int i = first * columns; i < (last + 1) * columns; i++)
        {
            if (!inPit[i])
                continue;
            float x = xs[i] - middle.x, z = zs[i] - middle.z;
            float ragged = (Mathf.PerlinNoise(xs[i] * 7f + bites * 3.1f, zs[i] * 7f) - 0.5f) * 0.28f;
            float across = Mathf.Abs(x * along.z - z * along.x) / (width * 0.5f) + ragged;
            float forward = (x * along.x + z * along.z) / length + 0.5f + ragged * 0.6f;
            if (across >= 1f || forward <= 0f || forward >= 1f)
                continue;
            across *= across;
            float shape = (1f - across * across) * Mathf.SmoothStep(0f, 1f, forward / 0.5f) * Mathf.SmoothStep(0f, 1f, (1f - forward) / 0.13f);
            target[i] -= depth * shape * (0.86f + 0.28f * Mathf.PerlinNoise(xs[i] * 13f, zs[i] * 13f + bites * 5.7f)) + 0.012f * shape * Hash(i, bites + 50);
            late[i] = 0f;
        }
        Slump(slideFirst, slideLast);

        float sum = 0f;
        for (int i = 0; i < target.Length; i++)
            if (inPit[i])
                sum += whole[i] - target[i];
        Depth = sum / Mathf.Max(pitCount, 1);
        firstRow = moving ? Mathf.Min(firstRow, slideFirst) : slideFirst;
        lastRow = moving ? Mathf.Max(lastRow, slideLast) : slideLast;
        moved = 0f;
        moving = true;
    }

    /// <summary>The floor of the pit falls away in pieces, first where the last bite went in, until the steps lie bare.</summary>
    /// <param name="seconds">Until the last of it has gone.</param>
    public void Collapse(float seconds)
    {
        Ready();
        if (IsOpen)
            return;
        IsOpen = falling = moving = true;
        moved = 0f;
        const float drop = 0.85f; // about as long as a piece takes to fall out of sight
        float spread = Mathf.Max(seconds - drop, 0.1f);
        fallTime = spread + drop;
        float sum = 0f;
        Array.Copy(height, from, height.Length);
        Vector2 start = bites > 0 ? lastBite : new Vector2(0f, (pitEnds.x + pitEnds.y) * 0.5f);
        float furthest = Mathf.Max(Vector2.Distance(start, new Vector2(pitHalfWidth, pitEnds.x)), Vector2.Distance(start, new Vector2(pitHalfWidth, pitEnds.y)));
        for (int i = 0; i < height.Length; i++)
        {
            if (!inPit[i])
                continue;
            target[i] = onRim[i] ? Mathf.Max(Skirt, StepUnder(zs[i]) - 0.03f) + 0.05f * (Hash(i, 3) - 0.5f) : StepUnder(zs[i]) - 0.16f;
            sum += whole[i] - target[i];
            // Each piece goes at its own moment and tips as it falls.
            Vector2 piece = Piece(xs[i], zs[i], out int id);
            late[i] = spread * Mathf.Clamp01(0.86f * Mathf.Pow(Vector2.Distance(piece, start) / furthest, 0.8f) + 0.14f * Hash(id, 1));
            lean[i] = ((xs[i] - piece.x) * (Hash(id, 5) - 0.5f) + (zs[i] - piece.y) * (Hash(id, 7) - 0.5f)) * 5f;
        }
        firstRow = 0;
        lastRow = rows - 1;
        Depth = sum / Mathf.Max(pitCount, 1);
    }

    /// <summary>For loading: at once as it was before anybody dug, or with the steps bare.</summary>
    public void Restore(bool dug)
    {
        Ready();
        Array.Copy(whole, target, whole.Length);
        Array.Clear(gone, 0, gone.Length);
        IsOpen = moving = falling = false;
        bites = 0;
        Depth = 0f;
        if (dug)
        {
            Collapse(0f);
            moved = fallTime;
            falling = moving = false;
        }
        Array.Copy(target, height, height.Length);
        if (dug)
            Break(0, rows - 1);
        Refresh(0, rows - 1);
    }

    /// <summary>The height of the earth there, in world space, once it has stopped sliding.</summary>
    public float Height(Vector3 worldPoint)
    {
        Ready();
        Vector3 spot = transform.InverseTransformPoint(worldPoint);
        float x = Mathf.Clamp((spot.x + size.x * 0.5f) / stepX, 0f, columns - 1.001f), z = Mathf.Clamp((spot.z - southEdge) / stepZ, 0f, rows - 1.001f);
        int i = (int)z * columns + (int)x;
        float u = x - (int)x, v = z - (int)z;
        spot.y = Mathf.Lerp(Mathf.Lerp(target[i], target[i + 1], u), Mathf.Lerp(target[i + columns], target[i + columns + 1], u), v);
        return transform.TransformPoint(spot).y;
    }

    /// <summary>The height of the step that lies under the earth there, in world space.</summary>
    public float StepHeight(Vector3 worldPoint)
    {
        Vector3 spot = transform.InverseTransformPoint(worldPoint);
        spot.y = StepUnder(spot.z);
        return transform.TransformPoint(spot).y;
    }

    [ContextMenu("Show it dug")]
    public void ShowDug() => Restore(true);

    [ContextMenu("Show it whole")]
    public void ShowWhole() => Restore(false);

    float StepUnder(float z) => -(Mathf.Floor(Mathf.Clamp(z, pitEnds.x, pitEnds.y) / stepRun) + 1f) * stepRise;

    // ---- moving

    // The bite comes out first, and what stood beside it follows.
    bool Slide()
    {
        for (int i = firstRow * columns; i < (lastRow + 1) * columns; i++)
        {
            if (!inPit[i])
                continue;
            float part = Mathf.Clamp01(late[i] <= 0f ? moved / biteTime : (moved - biteTime * late[i]) / slumpTime);
            height[i] = Mathf.Lerp(from[i], target[i], part * (2f - part));
        }
        return moved < biteTime + slumpTime;
    }

    bool Fall()
    {
        for (int i = firstRow * columns; i < (lastRow + 1) * columns; i++)
        {
            if (!inPit[i])
                continue;
            float since = moved - late[i];
            // It sags a little before it goes.
            float drop = since < 0f ? 0.05f * Mathf.Pow(moved / Mathf.Max(late[i], 0.01f), 3f) : 0.05f + since * (4.4f * since + lean[i]);
            height[i] = Mathf.Max(from[i] - drop, target[i]);
        }
        if (moved >= fallTime)
        {
            falling = false;
            Array.Copy(target, height, height.Length);
        }
        Break(firstRow, lastRow);
        return falling;
    }

    // Squares that are torn between two pieces, or have sunk below the steps, are left out. Those at the walls stay.
    void Break(int first, int last)
    {
        for (int row = Mathf.Max(first - 1, 0); row < Mathf.Min(last + 1, rows - 1); row++)
        {
            for (int column = 0; column < columns - 1; column++)
            {
                int square = row * (columns - 1) + column, a = row * columns + column, b = a + 1, c = a + columns + 1, d = a + columns;
                if (gone[square] || !inPit[a] || !inPit[b] || !inPit[c] || !inPit[d])
                    continue;
                float high = Mathf.Max(Mathf.Max(height[a], height[b]), Mathf.Max(height[c], height[d]));
                float low = Mathf.Min(Mathf.Min(height[a], height[b]), Mathf.Min(height[c], height[d]));
                gone[square] = high - low > Tear || high < StepUnder(zs[a]) - 0.02f || !falling;
            }
        }
    }

    // Earth steeper than it can stand moves down to its neighbour, a little in each pass. Never through the walls.
    void Slump(int first, int last)
    {
        float steepest = Mathf.Tan(repose * Mathf.Deg2Rad), limitX = steepest * stepX, limitZ = steepest * stepZ;
        for (int pass = 0; pass < slumpPasses; pass++)
        {
            for (int row = first; row < last; row++)
            {
                for (int i = row * columns; i < (row + 1) * columns - 1; i++)
                {
                    if (!inPit[i])
                        continue;
                    Level(i, i + 1, limitX);
                    Level(i, i + columns, limitZ);
                }
            }
        }
    }

    void Level(int a, int b, float limit)
    {
        if (!inPit[b])
            return;
        float step = target[a] - target[b], over = Mathf.Abs(step) - limit;
        if (over <= 0f)
            return;
        over *= step > 0f ? 0.25f : -0.25f;
        target[a] -= over;
        target[b] += over;
    }

    // ---- making the mesh

    void Ready()
    {
        if (height == null)
            Shape();
        if (mesh == null)
            MakeMesh();
    }

    // The undisturbed mound.
    void Shape()
    {
        // A mesh with short indices has room for 16000 squares.
        float side = Mathf.Max(cell, Mathf.Sqrt(size.x * size.y / 16000f));
        columns = Mathf.Max(Mathf.RoundToInt(size.x / side), 4) + 1;
        rows = Mathf.Max(Mathf.RoundToInt(size.y / side), 4) + 1;
        stepX = size.x / (columns - 1);
        stepZ = size.y / (rows - 1);
        int count = columns * rows, squares = (columns - 1) * (rows - 1);
        xs = new float[count];
        zs = new float[count];
        whole = new float[count];
        from = new float[count];
        target = new float[count];
        late = new float[count];
        lean = new float[count];
        inPit = new bool[count];
        onRim = new bool[count];
        normals = new Vector3[count];
        gone = new bool[squares];
        vertices = new Vertex[squares * 4];
        indices = new ushort[squares * 6];
        pitCount = 0;
        for (int row = 0, i = 0; row < rows; row++)
        {
            for (int column = 0; column < columns; column++, i++)
            {
                float x = column * stepX - size.x * 0.5f, z = southEdge + row * stepZ;
                inPit[i] = Mathf.Abs(x) <= pitHalfWidth && z >= pitEnds.x && z <= pitEnds.y;
                if (inPit[i])
                    pitCount++;
                bool edge = row == 0 || column == 0 || row == rows - 1 || column == columns - 1;
                // Not quite in rows, or it would look like cloth.
                xs[i] = x + (edge ? 0f : (Hash(i, seed) - 0.5f) * 0.5f * stepX);
                zs[i] = z + (edge ? 0f : (Hash(i, seed + 1) - 0.5f) * 0.5f * stepZ);
                whole[i] = Mound(xs[i], zs[i], edge) + (edge ? 0f : (Hash(i, seed + 2) - 0.5f) * unevenness * 0.22f);
            }
        }
        for (int i = columns; i < count - columns; i++)
            onRim[i] = inPit[i] && !(inPit[i - 1] && inPit[i + 1] && inPit[i - columns] && inPit[i + columns]
                && inPit[i - columns - 1] && inPit[i - columns + 1] && inPit[i + columns - 1] && inPit[i + columns + 1]);
        height = (float[])whole.Clone();
        Array.Copy(whole, target, count);
        moving = falling = IsOpen = false;
        Depth = 0f;
        bites = 0;
        if (mesh != null)
            MakeMesh();
    }

    float Mound(float x, float z, bool edge)
    {
        const float under = -0.05f; // where it ends, out of sight below the grass
        if (edge)
            return under;
        float beside = Mathf.Abs(x) / mound.x, along = Mathf.Abs(z - (pitEnds.x + pitEnds.y) * 0.5f) / mound.y;
        float away = Mathf.Pow(beside * beside * beside + along * along * along, 1f / 3f);
        away += (Noise(x, z, 2.3f, 0f) + 0.5f * Noise(x, z, 6f, 9f)) * 0.14f;
        float up = Mathf.SmoothStep(0f, 1f, (1f - away) / 0.62f);
        // Lumps where the earth is high, none at the rim.
        float lumps = (Noise(x, z, 1.7f, 20f) + 0.6f * Noise(x, z, 5.1f, 31f) + 0.35f * Noise(x, z, 12.7f, 47f)) * unevenness;
        return Mathf.Lerp(under, mound.z, up) + lumps * Mathf.Clamp01(up * 3f);
    }

    void MakeMesh()
    {
        if (mesh == null)
            mesh = new Mesh { name = "Grave Earth", hideFlags = HideFlags.DontSave };
        mesh.Clear();
        mesh.MarkDynamic();
        mesh.SetVertexBufferParams(vertices.Length,
            new VertexAttributeDescriptor(VertexAttribute.Position),
            new VertexAttributeDescriptor(VertexAttribute.Normal),
            new VertexAttributeDescriptor(VertexAttribute.Tangent, VertexAttributeFormat.Float32, 4),
            new VertexAttributeDescriptor(VertexAttribute.TexCoord0, VertexAttributeFormat.Float32, 2));
        mesh.SetIndexBufferParams(indices.Length, IndexFormat.UInt16);
        Refresh(0, rows - 1);
        const float deepest = -5f, highest = 0.8f;
        var bounds = new Bounds(new Vector3(0f, (deepest + highest) * 0.5f, southEdge + size.y * 0.5f), new Vector3(size.x, highest - deepest, size.y));
        mesh.subMeshCount = 1;
        mesh.SetSubMesh(0, new SubMeshDescriptor(0, indices.Length) { vertexCount = vertices.Length, bounds = bounds }, Quiet);
        mesh.bounds = bounds;
        GetComponent<MeshFilter>().sharedMesh = mesh;
    }

    /// <summary>Works out the squares between these rows of corners again, and sends only those to the graphics card.</summary>
    void Refresh(int first, int last)
    {
        int low = Mathf.Max(first - 1, 0), high = Mathf.Min(last + 1, rows - 1);
        for (int row = low; row <= high; row++)
        {
            for (int column = 0; column < columns; column++)
            {
                int i = row * columns + column;
                float left = height[column > 0 ? i - 1 : i], right = height[column < columns - 1 ? i + 1 : i];
                float south = height[row > 0 ? i - columns : i], north = height[row < rows - 1 ? i + columns : i];
                normals[i] = new Vector3((left - right) / (2f * stepX), 1f, (south - north) / (2f * stepZ)).normalized;
            }
        }
        int begin = Mathf.Max(low - 1, 0), end = Mathf.Min(high, rows - 2), wide = columns - 1;
        for (int row = begin; row <= end; row++)
            for (int column = 0; column < wide; column++)
                Square(row * wide + column, row * columns + column);
        int from4 = begin * wide * 4, count4 = (end - begin + 1) * wide * 4;
        mesh.SetVertexBufferData(vertices, from4, from4, count4, 0, Quiet);
        mesh.SetIndexBufferData(indices, from4 / 4 * 6, from4 / 4 * 6, count4 / 4 * 6, Quiet);
    }

    void Square(int square, int a)
    {
        int b = a + 1, c = a + columns + 1, d = a + columns, v = square * 4, n = square * 6;
        var pa = new Vector3(xs[a], height[a], zs[a]);
        var pb = new Vector3(xs[b], height[b], zs[b]);
        var pc = new Vector3(xs[c], height[c], zs[c]);
        var pd = new Vector3(xs[d], height[d], zs[d]);
        Vector3 face = Vector3.Cross(pd - pb, pc - pa).normalized;
        Corner(v, pa, normals[a], face);
        Corner(v + 1, pb, normals[b], face);
        Corner(v + 2, pc, normals[c], face);
        Corner(v + 3, pd, normals[d], face);
        if (gone[square])
        {
            for (int i = 0; i < 6; i++)
                indices[n + i] = (ushort)v;
            return;
        }
        // Folded along the shorter way, which keeps edges clean.
        bool other = Mathf.Abs(height[b] - height[d]) < Mathf.Abs(height[a] - height[c]);
        indices[n] = (ushort)v;
        indices[n + 1] = (ushort)(v + 3);
        indices[n + 2] = (ushort)(other ? v + 1 : v + 2);
        indices[n + 3] = (ushort)(other ? v + 1 : v);
        indices[n + 4] = (ushort)(other ? v + 3 : v + 2);
        indices[n + 5] = (ushort)(other ? v + 2 : v + 1);
    }

    // The texture is laid on from above, or from the side a steep square faces, so it is never stretched.
    void Corner(int index, Vector3 position, Vector3 smooth, Vector3 face)
    {
        float scale = 1f / metresPerRepeat;
        ref Vertex vertex = ref vertices[index];
        vertex.position = position;
        vertex.normal = Vector3.Lerp(smooth, face, facets).normalized;
        float x = Mathf.Abs(face.x), z = Mathf.Abs(face.z);
        if (face.y > 0.6f)
        {
            vertex.uv = new Vector2(position.x, position.z) * scale;
            vertex.tangent = new Vector4(1f, 0f, 0f, -1f);
        }
        else if (x > z)
        {
            vertex.uv = new Vector2(position.z, position.y) * scale;
            vertex.tangent = new Vector4(0f, 0f, 1f, face.x > 0f ? -1f : 1f);
        }
        else
        {
            vertex.uv = new Vector2(position.x, position.y) * scale;
            vertex.tangent = new Vector4(1f, 0f, 0f, face.z > 0f ? 1f : -1f);
        }
    }

    // ---- chance that is the same every time

    // The middle of the piece of earth this spot breaks off with, about a foot across.
    static Vector2 Piece(float x, float z, out int id)
    {
        const float wide = 0.34f;
        int cx = Mathf.FloorToInt(x / wide), cz = Mathf.FloorToInt(z / wide);
        Vector2 nearest = default, here = new Vector2(x, z);
        float best = float.MaxValue;
        id = 0;
        for (int i = cx - 1; i <= cx + 1; i++)
        {
            for (int j = cz - 1; j <= cz + 1; j++)
            {
                int number = i * 97 + j;
                var middle = new Vector2((i + 0.1f + 0.8f * Hash(number, 11)) * wide, (j + 0.1f + 0.8f * Hash(number, 12)) * wide);
                float distance = (middle - here).sqrMagnitude;
                if (distance >= best)
                    continue;
                best = distance;
                nearest = middle;
                id = number;
            }
        }
        return nearest;
    }

    float Noise(float x, float z, float scale, float offset) => Mathf.PerlinNoise(x * scale + offset + seed, z * scale + offset * 2f) - 0.5f;

    // 0 to 1.
    static float Hash(int a, int b)
    {
        unchecked
        {
            uint h = (uint)a * 374761393u + (uint)b * 668265263u;
            h = (h ^ (h >> 13)) * 1274126177u;
            return ((h ^ (h >> 16)) & 0xffff) / 65535f;
        }
    }

    void OnDrawGizmosSelected()
    {
        Gizmos.color = new Color(1f, 0.5f, 0.2f);
        Gizmos.matrix = transform.localToWorldMatrix;
        Gizmos.DrawWireCube(new Vector3(0f, 0f, (pitEnds.x + pitEnds.y) * 0.5f), new Vector3(pitHalfWidth * 2f, 0f, pitEnds.y - pitEnds.x));
        Gizmos.DrawWireCube(new Vector3(0f, 0f, southEdge + size.y * 0.5f), new Vector3(size.x, 0f, size.y));
    }
}
