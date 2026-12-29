using System;
using UnityEngine;

/// <summary>The devil as he is seen until the car: a robe, a hood with nothing in it but two red points, two grey hands, and the torn ends of
/// his chains. He has no skeleton and no animations. Others say where he stands, how far he kneels, what he looks at and what he reaches
/// for, and this puts every part in its place. He breathes and sways by himself.</summary>
[DefaultExecutionOrder(5)] // after whatever moves him
public class HoodedFigure : MonoBehaviour
{
    public enum Side { Left, Right }

    [Serializable]
    class Arm
    {
        [Tooltip("Pivot at the shoulder.")]
        public Transform upper;
        [Tooltip("Pivot at the elbow. Its blend shape Hang, if it has one, lets the sleeve fall from a level arm.")]
        public Transform fore;
        [Tooltip("Pivot at the wrist. Blend shapes Grip and Spread.")]
        public SkinnedMeshRenderer hand;
        [Tooltip("Optional. The torn end of his chain, which hangs from the wrist.")]
        public Transform chain;
        [Tooltip("Only in the cell: where his chains hold this wrist while he kneels. Blue arrow along the fingers, green one out of the back of the hand.")]
        public Transform heldAt;
        [Tooltip("Only in the cell: where that chain is fastened. The end on his wrist points there while it is taut.")]
        public Transform fastened;
        [Tooltip("The way the fingers point and the way the back of the hand faces, in the hand's own space. Measured from the model.")]
        public Vector3 fingers = Vector3.down, back = Vector3.left;

        [HideInInspector] public Pose upperRest, foreRest, handRest, chainRest;

        // What is asked of it now.
        [NonSerialized] public Pose target;
        [NonSerialized] public float reach, held, grip, spread;
        [NonSerialized] public Vector3 swing;
        // The end of the chain, as it swings.
        [NonSerialized] public Vector3 end, endSpeed;
        [NonSerialized] public bool swinging;
        [NonSerialized] public SkinnedMeshRenderer sleeve;
        [NonSerialized] public int gripShape, spreadShape, hangShape;
        [NonSerialized] public bool named;
    }

    [Header("Parts")]
    [Tooltip("Blend shapes Kneel, Stream, Sway_L, Sway_R and Breathe.")]
    [SerializeField] SkinnedMeshRenderer robe;
    [Tooltip("Pivot at the neck.")]
    [SerializeField] Transform hood;
    [Tooltip("The two points of light in it.")]
    [SerializeField] Renderer eyes;
    [Tooltip("Left, then right.")]
    [SerializeField] Arm[] arms = { new Arm(), new Arm { back = Vector3.right } };

    [Header("Body")]
    [Tooltip("How far the neck and shoulders move as he kneels, in metres. Measured from the robe's shape.")]
    [SerializeField] Vector3 kneelShift = new Vector3(0f, -0.95f, 0f);
    [Tooltip("And as he breathes in.")]
    [SerializeField] Vector3 breatheShift;
    [Tooltip("How far he can turn his head to either side, and up and down, in degrees.")]
    [SerializeField] Vector2 neckLimit = new Vector2(78f, 48f);
    [Tooltip("Length of the chain that hangs from each wrist, in metres.")]
    [SerializeField] float chainLength = 0.6f;

    [Header("Eyes")]
    [SerializeField, ColorUsage(false, true)] Color burning = new Color(9f, 0.35f, 0.08f);
    [Tooltip("Optional. A very small light in the hood, which only just finds its edge.")]
    [SerializeField] Light eyeLight;
    [SerializeField] float eyeLightStrength = 0.04f;

    [SerializeField, HideInInspector] Pose hoodRest, eyesRest;
    [SerializeField, HideInInspector] bool rested;

    static readonly int EmissionId = Shader.PropertyToID("_EmissionColor");
    static readonly string[] Shapes = { "Kneel", "Stream", "Sway_L", "Sway_R", "Breathe" };

    // Where an elbow goes when he reaches for something: outwards and down.
    static readonly Vector3 elbowOut = new Vector3(0.42f, -0.88f, -0.2f);

    MaterialPropertyBlock block;
    int[] shapes;
    Vector3 lookAt, lastPlace;
    float look, hemLag, lastTurn;
    int shownIn = -1;
    bool moved;

    /// <summary>0 standing, 1 on his knees.</summary>
    public float Kneel { get; set; }

    /// <summary>The two points in the hood: 0 dark, 1 burning. More than 1 carries further through the fog.</summary>
    public float Eyes { get; set; }

    /// <summary>How far his head hangs while he isn't looking at anything, in degrees.</summary>
    public float Bow { get; set; }

    /// <summary>1 stops every breath and every movement of the cloth. Nothing alive stands like that.</summary>
    public float Still { get; set; }

    /// <summary>How much the robe trails behind him, 0 to 1.</summary>
    public float Stream { get; set; }

    /// <summary>Swings the hem to his left (-1) or his right (1). Turning does the same by itself.</summary>
    public float Sway { get; set; }

    /// <summary>The middle of the two points, where a face would be.</summary>
    public Vector3 Face => eyes != null ? eyes.transform.TransformPoint(EyesMiddle()) : hood.position + transform.forward * 0.12f + Vector3.up * 0.1f;

    /// <summary>Where his neck is.</summary>
    public Vector3 Neck => hood.position;

    /// <summary>Where his chains hold a wrist while he kneels. False if he has no chains here.</summary>
    public bool HeldAt(Side side, out Vector3 wrist)
    {
        Transform at = arms[(int)side].heldAt;
        wrist = at != null ? at.position : Vector3.zero;
        return at != null;
    }

    /// <summary>Turns his head to a point in the world. Weight 0 lets it hang.</summary>
    public void LookAt(Vector3 point, float weight)
    {
        lookAt = point;
        look = Mathf.Clamp01(weight);
    }

    /// <summary>Puts a wrist somewhere, with the elbow outwards and down. The target's z points along the fingers, its y out of the back of the
    /// hand. Weight 0 lets the arm hang.</summary>
    public void Reach(Side side, Pose target, float weight)
    {
        arms[(int)side].target = target;
        arms[(int)side].reach = Mathf.Clamp01(weight);
    }

    /// <summary>How firmly his chains hold a wrist, 0 to 1. Only in the cell.</summary>
    public void Hold(Side side, float weight) => arms[(int)side].held = Mathf.Clamp01(weight);

    /// <summary>Closes a hand: 0 open, 1 round something.</summary>
    public void Grip(Side side, float amount) => arms[(int)side].grip = Mathf.Clamp01(amount);

    /// <summary>Spreads the fingers, 0 to 1.</summary>
    public void Spread(Side side, float amount) => arms[(int)side].spread = Mathf.Clamp01(amount);

    /// <summary>Which way a chain is swinging just now, for scenes that run by the clock. Otherwise it swings by itself.</summary>
    public void Swing(Side side, Vector3 push) => arms[(int)side].swing = push;

    /// <summary>Lets everything go: standing, arms down, hood level, eyes dark.</summary>
    public void Relax()
    {
        Kneel = Eyes = Bow = Still = Stream = Sway = look = 0f;
        foreach (Arm arm in arms)
        {
            arm.reach = arm.held = arm.grip = arm.spread = 0f;
            arm.swing = Vector3.zero;
        }
    }

    /// <summary>Places everything for this moment, whatever came before it. For timed scenes, and the editor. He doesn't move by himself in the same frame.</summary>
    public void Show(float time)
    {
        shownIn = Time.frameCount;
        moved = false;
        Place(time, 0f);
    }

    void OnEnable() => moved = false;

    void LateUpdate()
    {
        // Somebody has posed him by the clock, or the game is paused.
        if (shownIn == Time.frameCount || (moved && Time.deltaTime <= 0f))
            return;
        float step = Time.deltaTime, turn = transform.eulerAngles.y;
        // He has only just appeared, or was moved in one jump.
        if (!moved || (transform.position - lastPlace).sqrMagnitude > 4f)
        {
            hemLag = 0f;
            foreach (Arm arm in arms)
                arm.swinging = false;
        }
        else if (step > 0f)
            // The hem is slower than he is.
            hemLag = Mathf.Lerp(hemLag, Mathf.Clamp(-Mathf.DeltaAngle(lastTurn, turn) / step / 150f, -1f, 1f), 1f - Mathf.Exp(-4f * step));
        moved = true;
        lastPlace = transform.position;
        lastTurn = turn;
        Place(Time.time, step);
    }

    // Step is 0 when it has to follow from the time alone.
    void Place(float time, float step)
    {
        if (!rested)
        {
            if (!IsComplete())
                return;
            TakeRest();
        }
        float alive = 1f - Mathf.Clamp01(Still);
        // One breath takes five and a half seconds.
        float breath = Mathf.Sin(time * 1.14f) * alive;
        Quaternion body = transform.rotation;
        Vector3 shift = kneelShift * Mathf.Clamp01(Kneel) + breatheShift * (0.5f + 0.5f * breath);

        ShapeRobe(time, breath, alive, step);

        Vector3 neck = transform.TransformPoint(hoodRest.position + shift);
        Quaternion turn = Quaternion.Euler(Bow, 0f, 0f);
        if (look > 0f)
        {
            Vector3 to = Quaternion.Inverse(body) * (lookAt - neck);
            float round = Mathf.Clamp(Mathf.Atan2(to.x, to.z) * Mathf.Rad2Deg, -neckLimit.x, neckLimit.x);
            float down = Mathf.Clamp(-Mathf.Atan2(to.y, new Vector2(to.x, to.z).magnitude) * Mathf.Rad2Deg, -neckLimit.y, neckLimit.y);
            turn = Quaternion.Slerp(turn, Quaternion.Euler(down, round, 0f), look);
        }
        turn *= Quaternion.Euler(new Vector3(breath * 1.1f + Mathf.Sin(time * 0.71f) * 0.8f, Mathf.Sin(time * 0.43f + 2f) * 1.5f, Mathf.Sin(time * 0.53f + 1f) * 0.8f) * alive);
        hood.SetPositionAndRotation(neck, body * turn * hoodRest.rotation);
        ShowEyes(time, neck, body * turn);

        for (int i = 0; i < arms.Length; i++)
            PlaceArm(arms[i], i == 0 ? -1f : 1f, body, shift, time, alive, step);
    }

    void ShapeRobe(float time, float breath, float alive, float step)
    {
        if (robe == null || robe.sharedMesh == null)
            return;
        if (shapes == null)
        {
            shapes = new int[Shapes.Length];
            for (int i = 0; i < shapes.Length; i++)
                shapes[i] = Find(robe.sharedMesh, Shapes[i]);
        }
        float sway = Mathf.Clamp(Sway + (step > 0f ? hemLag : 0f) + Mathf.Sin(time * 0.6f) * 0.12f * alive, -1f, 1f);
        Shape(0, Mathf.Clamp01(Kneel));
        Shape(1, Mathf.Clamp01(Stream) * (0.93f + 0.07f * Mathf.Sin(time * 8.3f) * alive));
        Shape(2, Mathf.Max(0f, -sway));
        Shape(3, Mathf.Max(0f, sway));
        Shape(4, 0.5f + 0.5f * breath);

        void Shape(int which, float amount)
        {
            if (shapes[which] >= 0)
                robe.SetBlendShapeWeight(shapes[which], amount * 100f);
        }
    }

    void ShowEyes(float time, Vector3 neck, Quaternion head)
    {
        if (eyes == null)
            return;
        // They stay where they are in the hood, whether they are its children or not.
        eyes.transform.SetPositionAndRotation(neck + head * Vector3.Scale(eyesRest.position - hoodRest.position, transform.lossyScale), head * eyesRest.rotation);
        float level = Mathf.Max(0f, Eyes) * (0.88f + 0.12f * Mathf.PerlinNoise(time * 6f, 2.2f));
        eyes.enabled = level > 0.001f;
        block ??= new MaterialPropertyBlock();
        block.SetColor(EmissionId, burning * level);
        eyes.SetPropertyBlock(block);
        if (eyeLight == null)
            return;
        eyeLight.enabled = level > 0.001f;
        eyeLight.intensity = eyeLightStrength * Mathf.Min(level, 1.5f);
    }

    // Shoulder, elbow, wrist: two bones that bend where the elbow has room.
    void PlaceArm(Arm arm, float side, Quaternion body, Vector3 shift, float time, float alive, float step)
    {
        Vector3 shoulder = transform.TransformPoint(arm.upperRest.position + shift);
        Vector3 elbowRest = transform.TransformPoint(arm.foreRest.position + shift), wristRest = transform.TransformPoint(arm.handRest.position + shift);
        float upper = Vector3.Distance(shoulder, elbowRest), fore = Vector3.Distance(elbowRest, wristRest);
        Vector3 outwards = body * new Vector3(elbowOut.x * side, elbowOut.y, elbowOut.z);
        Vector3 poleRest = Vector3.ProjectOnPlane(elbowRest - shoulder, wristRest - shoulder);
        // Straight arms bend backwards.
        poleRest = poleRest.magnitude > 0.005f ? poleRest.normalized : Vector3.ProjectOnPlane(-transform.forward, wristRest - shoulder).normalized;

        // Hanging, held by the chain, or reaching.
        Vector3 wrist = wristRest + body * new Vector3(Mathf.Sin(time * 0.9f + side) * 0.006f, 0f, Mathf.Sin(time * 0.7f + side * 2f) * 0.01f) * alive;
        Quaternion hand = body * arm.handRest.rotation, toHand = Quaternion.Inverse(Quaternion.LookRotation(arm.fingers, arm.back));
        float held = arm.heldAt != null ? arm.held : 0f;
        if (held > 0f)
        {
            wrist = Vector3.Lerp(wrist, arm.heldAt.position, held);
            hand = Quaternion.Slerp(hand, arm.heldAt.rotation * toHand, held);
        }
        if (arm.reach > 0f)
        {
            wrist = Vector3.Lerp(wrist, arm.target.position, arm.reach);
            hand = Quaternion.Slerp(hand, arm.target.rotation * toHand, arm.reach);
        }

        Vector3 way = wrist - shoulder;
        float far = way.magnitude, most = (upper + fore) * 0.998f;
        if (far > most)
        {
            // The shoulder gives a little, and then the hand falls short.
            shoulder += way / far * Mathf.Min(far - most, 0.1f);
            way = wrist - shoulder;
            way *= Mathf.Min(1f, most / way.magnitude);
            wrist = shoulder + way;
        }
        far = Mathf.Max(way.magnitude, Mathf.Abs(upper - fore) + 0.01f);
        Vector3 along = way.sqrMagnitude > 1e-6f ? way.normalized : -transform.up;
        Vector3 pole = Vector3.ProjectOnPlane(Vector3.Slerp(poleRest, outwards, Mathf.Max(held, arm.reach)), along);
        pole = pole.sqrMagnitude > 1e-6f ? pole.normalized : Vector3.ProjectOnPlane(-transform.forward, along).normalized;
        float bend = Mathf.Clamp((upper * upper + far * far - fore * fore) / (2f * upper * far), -1f, 1f);
        Vector3 elbow = shoulder + along * (upper * bend) + pole * (upper * Mathf.Sqrt(1f - bend * bend));

        Vector3 hingeRest = Vector3.Cross(wristRest - transform.TransformPoint(arm.upperRest.position + shift), poleRest), hinge = Vector3.Cross(along, pole);
        arm.upper.SetPositionAndRotation(shoulder, Turned(elbowRest - transform.TransformPoint(arm.upperRest.position + shift), hingeRest, elbow - shoulder, hinge) * body * arm.upperRest.rotation);
        arm.fore.SetPositionAndRotation(elbow, Turned(wristRest - elbowRest, hingeRest, wrist - elbow, hinge) * body * arm.foreRest.rotation);
        arm.hand.transform.SetPositionAndRotation(wrist, hand);
        ShapeArm(arm, (wrist - elbow).normalized);
        if (arm.chain != null)
            PlaceChain(arm, wrist, held, body, time, alive, step);
    }

    // The turn that takes a bone from how it lay to how it lies, without twisting it.
    static Quaternion Turned(Vector3 from, Vector3 hingeFrom, Vector3 to, Vector3 hingeTo) =>
        Quaternion.LookRotation(to, hingeTo) * Quaternion.Inverse(Quaternion.LookRotation(from, hingeFrom));

    static void ShapeArm(Arm arm, Vector3 forearm)
    {
        if (!arm.named)
        {
            Mesh mesh = arm.hand.sharedMesh;
            if (mesh == null)
                return;
            arm.named = true;
            arm.gripShape = Find(mesh, "Grip");
            arm.spreadShape = Find(mesh, "Spread");
            arm.hangShape = arm.fore.TryGetComponent(out arm.sleeve) && arm.sleeve.sharedMesh != null ? Find(arm.sleeve.sharedMesh, "Hang") : -1;
        }
        if (arm.hangShape >= 0)
            arm.sleeve.SetBlendShapeWeight(arm.hangShape, 100f * Mathf.Clamp01(1f - Vector3.Dot(forearm, Vector3.down)));
        if (arm.gripShape >= 0)
            arm.hand.SetBlendShapeWeight(arm.gripShape, arm.grip * 100f);
        if (arm.spreadShape >= 0)
            arm.hand.SetBlendShapeWeight(arm.spreadShape, arm.spread * 100f);
    }

    void PlaceChain(Arm arm, Vector3 wrist, float held, Quaternion body, float time, float alive, float step)
    {
        Vector3 hangs;
        if (step > 0f)
        {
            // A weight on a string, in small steps so that it stays calm when the game stutters.
            if (!arm.swinging)
            {
                arm.swinging = true;
                arm.end = wrist + Vector3.down * chainLength;
                arm.endSpeed = Vector3.zero;
            }
            int parts = Mathf.Clamp(Mathf.CeilToInt(step / 0.008f), 1, 12);
            float part = Mathf.Min(step, 0.1f) / parts;
            for (int i = 0; i < parts; i++)
            {
                Vector3 before = arm.end;
                arm.endSpeed += Vector3.down * (9.81f * part);
                arm.endSpeed *= Mathf.Exp(-1.6f * part);
                arm.end += arm.endSpeed * part;
                arm.end = wrist + (arm.end - wrist).normalized * chainLength;
                arm.endSpeed = Vector3.ClampMagnitude((arm.end - before) / part, 9f);
            }
            hangs = (arm.end - wrist).normalized;
        }
        else
        {
            arm.swinging = false;
            hangs = (Vector3.down + arm.swing + body * new Vector3(Mathf.Sin(time * 1.7f), 0f, Mathf.Sin(time * 1.3f + 1f)) * (0.03f * alive)).normalized;
        }
        if (held > 0f && arm.fastened != null)
            hangs = Vector3.Slerp(hangs, (arm.fastened.position - wrist).normalized, held);
        arm.chain.SetPositionAndRotation(wrist, Quaternion.FromToRotation(-transform.up, hangs) * body * arm.chainRest.rotation);
    }

    // ---- measuring him

    bool IsComplete() => hood != null && arms.Length == 2 && Array.TrueForAll(arms, arm => arm.upper != null && arm.fore != null && arm.hand != null);

    // As soon as all his parts are known, how they stand is remembered. From then on he can be left in any pose, also in a saved scene.
    void OnValidate()
    {
        shapes = null;
        foreach (Arm arm in arms)
            arm.named = false;
        if (!rested && IsComplete())
            TakeRest();
    }

    [ContextMenu("Measure him again as he stands now")]
    public void TakeRest()
    {
        hoodRest = Seen(hood);
        if (eyes != null)
            eyesRest = Seen(eyes.transform);
        for (int i = 0; i < arms.Length; i++)
        {
            Arm arm = arms[i];
            arm.upperRest = Seen(arm.upper);
            arm.foreRest = Seen(arm.fore);
            arm.handRest = Seen(arm.hand.transform);
            if (arm.chain != null)
                arm.chainRest = Seen(arm.chain);
            Measure(arm, i == 0 ? Vector3.left : Vector3.right);
        }
        if (robe != null && robe.sharedMesh != null)
        {
            if (TopMoves(robe.sharedMesh, "Kneel", out Vector3 move))
                kneelShift = move;
            if (TopMoves(robe.sharedMesh, "Breathe", out move))
                breatheShift = move;
        }
        rested = true;
    }

    static bool CanRead(Mesh mesh) => mesh.isReadable || !Application.isPlaying;

    // The hood and the arms aren't part of the robe, so they have to go where a shape takes the top of it.
    static bool TopMoves(Mesh mesh, string shape, out Vector3 move)
    {
        move = Vector3.zero;
        int index = Find(mesh, shape);
        if (index < 0 || !CanRead(mesh))
            return false;
        Vector3[] points = mesh.vertices, moves = new Vector3[mesh.vertexCount];
        mesh.GetBlendShapeFrameVertices(index, mesh.GetBlendShapeFrameCount(index) - 1, moves, null, null);
        int count = 0;
        float top = float.MinValue;
        foreach (Vector3 point in points)
            top = Mathf.Max(top, point.y);
        for (int i = 0; i < points.Length; i++)
        {
            if (points[i].y < top - 0.05f)
                continue;
            move += moves[i];
            count++;
        }
        if (count == 0)
            return false;
        move /= count;
        return true;
    }

    // The model's hands lie along its axes, but a thumb pulls the middle of them a little to one side.
    static Vector3 Straightened(Vector3 way)
    {
        way.Normalize();
        for (int i = 0; i < 3; i++)
        {
            if (Mathf.Abs(way[i]) < 0.86f)
                continue;
            float sign = Mathf.Sign(way[i]);
            way = Vector3.zero;
            way[i] = sign;
            break;
        }
        return way;
    }

    Pose Seen(Transform part) => new Pose(transform.InverseTransformPoint(part.position), Quaternion.Inverse(transform.rotation) * part.rotation);

    // The wrist is the hand's pivot, so its fingers lie where most of it is. His arms hang in the model, with the backs of the hands outwards.
    void Measure(Arm arm, Vector3 outwards)
    {
        Mesh mesh = arm.hand.sharedMesh;
        if (mesh == null)
            return;
        arm.fingers = mesh.bounds.center.sqrMagnitude > 1e-6f ? Straightened(mesh.bounds.center) : Vector3.down;
        arm.back = Straightened(Vector3.ProjectOnPlane(Quaternion.Inverse(arm.handRest.rotation) * outwards, arm.fingers));
    }

    Vector3 EyesMiddle()
    {
        if (eyes is SkinnedMeshRenderer skinned && skinned.sharedMesh != null)
            return skinned.sharedMesh.bounds.center;
        return eyes.TryGetComponent(out MeshFilter filter) && filter.sharedMesh != null ? filter.sharedMesh.bounds.center : Vector3.zero;
    }

    /// <summary>The number of a blend shape. Some programs put the object's name in front of it. -1 if the model has none like it.</summary>
    public static int Find(Mesh mesh, string shape)
    {
        for (int i = 0; i < mesh.blendShapeCount; i++)
        {
            string name = mesh.GetBlendShapeName(i);
            if (name == shape || name.EndsWith("." + shape, StringComparison.Ordinal))
                return i;
        }
        return -1;
    }

    void OnDrawGizmosSelected()
    {
        foreach (Arm arm in arms)
        {
            if (arm.heldAt == null)
                continue;
            Gizmos.color = new Color(1f, 0.5f, 0.2f);
            Gizmos.DrawWireSphere(arm.heldAt.position, 0.05f);
            Gizmos.DrawRay(arm.heldAt.position, arm.heldAt.forward * 0.2f);
            if (arm.fastened != null)
                Gizmos.DrawLine(arm.heldAt.position, arm.fastened.position);
        }
    }
}
