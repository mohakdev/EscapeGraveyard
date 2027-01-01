// TEMPORARY, see Scene8Builder.cs. The church: what opens, the caretaker's room, and what is behind its wall.
using System.Linq;
using UnityEditor;
using UnityEditor.Events;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.UI;
using Object = UnityEngine.Object;

public static partial class Scene8Builder
{
    static readonly Vector3 ChurchAt = new Vector3(-10f, 0f, -55.3f), GraveAt = new Vector3(-49.2f, 0f, -28.8f);

    static FirstPersonController Player => The<FirstPersonController>();
    static PlayerInteractor Eyes => The<PlayerInteractor>();
    static PlayerHands Arms => The<PlayerHands>();
    static PlayerFear Fear => The<PlayerFear>();
    static Flashlight Torch => The<Flashlight>();
    static Transform Root => Top(RootName) != null ? Top(RootName) : new GameObject(RootName).transform;

    // Fine dust that sinks and spreads, with a few crumbs that drop straight down. It lies in a flat box: width, height, depth.
    static ParticleSystem Dust(string name, Transform parent, Vector3 at, Vector3 box, int puffs, float size, float life, float fall, Vector3 drift, int crumbs, string crumb = "Limestone")
    {
        Transform t = Child(name, parent, at);
        var p = t.gameObject.AddComponent<ParticleSystem>();
        p.Stop(true, ParticleSystemStopBehavior.StopEmittingAndClear);
        ParticleSystem.MainModule m = p.main;
        m.playOnAwake = false; m.loop = false; m.duration = 1f;
        m.startLifetime = new ParticleSystem.MinMaxCurve(life * 0.6f, life);
        m.startSize = new ParticleSystem.MinMaxCurve(size * 0.5f, size);
        m.startSpeed = 0f;
        m.startRotation = new ParticleSystem.MinMaxCurve(0f, Mathf.PI * 2f);
        m.startColor = new ParticleSystem.MinMaxGradient(new Color(0.50f, 0.45f, 0.38f, 0.42f), new Color(0.36f, 0.32f, 0.27f, 0.62f));
        m.gravityModifier = fall;
        m.simulationSpace = ParticleSystemSimulationSpace.World;
        m.maxParticles = puffs + 10;
        Emit(p, puffs, 0.5f);
        ParticleSystem.ShapeModule s = p.shape;
        s.shapeType = ParticleSystemShapeType.Box; s.scale = box;
        ParticleSystem.VelocityOverLifetimeModule v = p.velocityOverLifetime;
        v.enabled = true; v.space = ParticleSystemSimulationSpace.World;
        v.x = new ParticleSystem.MinMaxCurve(drift.x - 0.12f, drift.x + 0.12f); v.y = new ParticleSystem.MinMaxCurve(drift.y - 0.05f, drift.y + 0.05f); v.z = new ParticleSystem.MinMaxCurve(drift.z - 0.12f, drift.z + 0.12f);
        ParticleSystem.LimitVelocityOverLifetimeModule l = p.limitVelocityOverLifetime;
        l.enabled = true; l.drag = 1.6f; l.limit = 6f;
        ParticleSystem.SizeOverLifetimeModule z = p.sizeOverLifetime;
        z.enabled = true; z.size = new ParticleSystem.MinMaxCurve(1f, AnimationCurve.EaseInOut(0f, 0.45f, 1f, 1.9f));
        ParticleSystem.RotationOverLifetimeModule r = p.rotationOverLifetime;
        r.enabled = true; r.z = new ParticleSystem.MinMaxCurve(-0.35f, 0.35f);
        ParticleSystem.ColorOverLifetimeModule c = p.colorOverLifetime;
        c.enabled = true;
        var fade = new Gradient();
        fade.SetKeys(new[] { new GradientColorKey(Color.white, 0f), new GradientColorKey(Color.white, 1f) }, new[] { new GradientAlphaKey(0f, 0f), new GradientAlphaKey(1f, 0.10f), new GradientAlphaKey(0.55f, 0.45f), new GradientAlphaKey(0f, 1f) });
        c.color = fade;
        var look = t.GetComponent<ParticleSystemRenderer>();
        look.sharedMaterial = Mat("Dust_Falling"); look.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; look.maxParticleSize = 3f;
        if (crumbs > 0)
            Crumbs("Crumbs", t, at, box, crumbs, crumb, 0.012f, 0.045f, 0f);
        return p;
    }

    static void Emit(ParticleSystem p, int count, float over)
    {
        ParticleSystem.EmissionModule e = p.emission;
        e.rateOverTime = 0f;
        e.SetBursts(new[] { new ParticleSystem.Burst(0f, (short)(count * 0.6f)), new ParticleSystem.Burst(over * 0.4f, (short)(count * 0.25f)), new ParticleSystem.Burst(over, (short)(count * 0.15f)) });
    }

    // Small solid pieces that fall for good.
    static ParticleSystem Crumbs(string name, Transform parent, Vector3 at, Vector3 box, int count, string material, float least, float most, float speed)
    {
        Transform t = Child(name, parent, at);
        var p = t.gameObject.AddComponent<ParticleSystem>();
        p.Stop(true, ParticleSystemStopBehavior.StopEmittingAndClear);
        ParticleSystem.MainModule m = p.main;
        m.playOnAwake = false; m.loop = false; m.duration = 1f;
        m.startLifetime = new ParticleSystem.MinMaxCurve(0.8f, 1.5f);
        m.startSize = new ParticleSystem.MinMaxCurve(least, most);
        m.startSpeed = speed > 0f ? new ParticleSystem.MinMaxCurve(speed * 0.5f, speed) : 0f;
        m.startRotation3D = true;
        m.startRotationX = m.startRotationY = m.startRotationZ = new ParticleSystem.MinMaxCurve(0f, Mathf.PI * 2f);
        m.gravityModifier = 1f;
        m.simulationSpace = ParticleSystemSimulationSpace.World;
        m.maxParticles = count + 10;
        Emit(p, count, speed > 0f ? 0.05f : 0.6f);
        ParticleSystem.ShapeModule s = p.shape;
        if (speed > 0f) { s.shapeType = ParticleSystemShapeType.Cone; s.angle = 20f; s.radius = box.x; }
        else { s.shapeType = ParticleSystemShapeType.Box; s.scale = box; }
        ParticleSystem.RotationOverLifetimeModule r = p.rotationOverLifetime;
        r.enabled = true; r.separateAxes = true;
        r.x = r.y = r.z = new ParticleSystem.MinMaxCurve(-5f, 5f);
        var look = t.GetComponent<ParticleSystemRenderer>();
        look.renderMode = ParticleSystemRenderMode.Mesh;
        look.mesh = Resources.GetBuiltinResource<Mesh>("Cube.fbx");
        look.sharedMaterial = Mat(material);
        look.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
        return p;
    }

    static GameObject Quad(string name, Transform parent, Vector3 at, Quaternion turn, Vector2 size, string material)
    {
        GameObject g = GameObject.CreatePrimitive(PrimitiveType.Quad);
        Object.DestroyImmediate(g.GetComponent<Collider>());
        g.name = name;
        g.transform.SetParent(parent, false);
        g.transform.SetPositionAndRotation(at, turn);
        g.transform.localScale = new Vector3(size.x, size.y, 1f);
        var look = g.GetComponent<MeshRenderer>();
        look.sharedMaterial = Mat(material);
        look.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
        return g;
    }

    static Mesh Saved(Mesh mesh, string name)
    {
        string path = Models + name + ".asset";
        var old = AssetDatabase.LoadAssetAtPath<Mesh>(path);
        if (old == null) { AssetDatabase.CreateAsset(mesh, path); return mesh; }
        old.Clear();
        EditorUtility.CopySerialized(mesh, old);
        old.name = name;
        return old;
    }

    public static string BuildChurch()
    {
        Transform church = Top("Church"), root8 = Root;
        Transform area = Fresh("In The Church", root8);

        Ramp("Way Over The Steps", area, church.Find("Church_Crypt").GetComponent<MeshCollider>(), new Vector3(-10.25f, -4.4f, -72.2f), Vector3.forward, 9f);

        // The old crypt's own lights and marks: nothing in this room may be odd any more.
        foreach (string gone in new[] { "Crypt Candles", "Idol Glow" })
        {
            Transform t = church.Find(gone);
            if (t != null) Object.DestroyImmediate(t.gameObject);
        }
        foreach (Transform mark in church.Find("Marks").Cast<Transform>().Where(m => m.position.z < -65f).ToArray())
        {
            Log("mark removed: " + mark.name + " " + mark.position);
            Object.DestroyImmediate(mark.gameObject);
        }
        Transform fog = The<GraveyardFog>().transform.Find("Crypt");
        fog.position = new Vector3(-10f, -2.95f, -81.7f);
        fog.localScale = new Vector3(12.6f, 7.2f, 33.6f);

        // ---- the room
        Transform room = Child("Caretaker's Room", area);
        GameObject study = Place("Study_Furniture", room, ChurchAt);
        Solid(study);
        foreach (Transform part in study.transform.Cast<Transform>().Where(p => p.name.StartsWith("Study_Book_") || p.name.StartsWith("Study_Clock_Hand") || p.name == "Study_Lamp_Glass" || p.name == "Study_Lamp"))
            Object.DestroyImmediate(part.GetComponent<Collider>());
        // The clock stands at 3:40. Both hands point straight up in the model.
        Part(study, "Study_Clock_Hand_H").localRotation *= Quaternion.Euler(0f, 0f, 110f);
        Part(study, "Study_Clock_Hand_M").localRotation *= Quaternion.Euler(0f, 0f, 240f);
        Transform drawer = Part(study, "Drawer_Study_1"), lampModel = Part(study, "Study_Lamp"), glass = Part(study, "Study_Lamp_Glass");
        Light deskLight = Lamp("Desk Lamp", room, new Vector3(-6.05f, -3.12f, -76.155f), Oil, 9f, 11f, true, 0.1f);
        Set(deskLight.GetComponent<FlickerLight>(), new { glowRenderer = glass.GetComponent<Renderer>() });
        Lamp("Stove Glow", room, StoveAt(study), new Color(1f, 0.46f, 0.18f), 2.2f, 3.6f, false, 0.35f);
        Lamp("Bedside Candle", room, new Vector3(-12.5f, -3.2f, -72.6f), Oil, 4f, 6f, false, 0.18f);
        Lamp("Room Fill", room, new Vector3(-10.6f, -1.7f, -75.3f), Oil, 4.5f, 8f, false, 0.05f);

        Transform inRoom = Child("Been Here", room, new Vector3(-10f, -3.2f, -74.75f), size: new Vector3(8.8f, 2.4f, 5.4f));
        Set(inRoom.gameObject.AddComponent<BeenHere>(), new { what = Been, from = Chapter.Offering, player = Player });

        // ---- the drawer and what is in it
        var openable = drawer.gameObject.AddComponent<Openable>();
        Set(openable, new { slide = new Vector3(0f, 0f, 0.3f), duration = 0.9f, locked = true, aimPadding = 0.1f, openSound = Clip("Drawer_Wood"), closeSound = Clip("Drawer_Wood"), lockedSound = Clip("Locked_Rattle") });
        Transform page = Child("Page - The Devil's Grave", drawer);
        CopyPage(page);
        Bounds inside = drawer.GetComponent<Renderer>().bounds;
        page.position = new Vector3(inside.center.x + 0.02f, inside.min.y + 0.035f, inside.center.z);
        page.rotation = Quaternion.Euler(0f, 262f, 0f) * page.rotation;
        var note = page.gameObject.AddComponent<TornPage>();
        Set(note, new { text = Asset<BookText>("Assets/Story/Books/Torn Page - The Devil's Grave.asset"), prompt = "Press E to take the page", sound = Clip("Page_Turn"), volume = 0.8f });
        // Taking it starts the next chapter.
        Set(note, new { onInteract = new { m_PersistentCalls = new { m_Calls = new object[] { new { m_Target = The<StoryKeeper>(), m_TargetAssemblyTypeName = "StoryKeeper, Assembly-CSharp", m_MethodName = "StartChapter", m_Mode = 3, m_Arguments = new { m_IntArgument = (int)Chapter.DevilsGrave }, m_CallState = 2 } } } } });

        // ---- the register on the desk
        var register = Place("Book_Open", room, new Vector3(-6.015f, -3.6f, -76.845f), 90f);
        register.name = "Caretaker's Register";
        Fit(register, new Vector3(-6.015f, -3.605f, -76.845f), 0.42f);
        if (register.GetComponent<Collider>() == null) register.AddComponent<BoxCollider>();
        Set(register.AddComponent<Readable>(), new { text = Asset<BookText>("Assets/Story/Books/Caretaker's Register.asset"), openSound = Clip("Page_Turn") });

        // ---- the false wall
        Transform wall = Child("False Wall", area);
        GameObject wallModel = Place("Study_FalseWall", wall, ChurchAt);
        GameObject whole = Part(wallModel, "FalseWall_Whole").gameObject, frame = Part(wallModel, "FalseWall_Frame").gameObject, rubble = Part(wallModel, "FalseWall_Rubble").gameObject;
        foreach (GameObject g in new[] { whole, frame, rubble }) Solid(g);
        Transform pieces = Child("Pieces", wall);
        foreach (Transform piece in wallModel.transform.Cast<Transform>().Where(p => p.name.StartsWith("FalseWall_Piece_")).OrderBy(p => p.name).ToArray())
        {
            // A part of a model can only be moved to another parent once the model is unpacked.
            if (PrefabUtility.IsPartOfPrefabInstance(wallModel)) PrefabUtility.UnpackPrefabInstance(wallModel, PrefabUnpackMode.Completely, InteractionMode.AutomatedAction);
            piece.SetParent(pieces, true);
            piece.GetComponent<Renderer>().shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.On;
        }
        Log("pieces " + pieces.childCount);

        // ---- the hall behind it
        Transform hall = Child("The Hall Behind", area);
        GameObject shrine = Place("Shrine", hall, ChurchAt);
        Solid(Part(shrine, "Shrine").gameObject);
        Solid(Part(shrine, "Shrine_Statue").gameObject);
        var rows = new object[5];
        float[] rowZ = { -79.5f, -81.7f, -83.5f, -85.1f, -87.0f }, strength = { 9f, 9f, 10f, 11f, 12f };
        for (int i = 0; i < 5; i++)
        {
            Transform row = Child("Candles " + (i + 1), hall);
            float y = i == 0 ? -3.5f : -3.9f;
            Light a = Lamp("Left", row, new Vector3(-13.4f, y, rowZ[i]), Candle, strength[i], 9f, i == 1, 0.22f), b = Lamp("Right", row, new Vector3(-6.6f, y, rowZ[i]), Candle, strength[i], 9f, i == 1, 0.22f);
            Light[] burning = i < 4 ? new[] { a, b } : new[] { a, b, Lamp("Behind The Statue", row, new Vector3(-10f, -3.2f, -90.2f), Red, 26f, 8f, false, 0.12f) };
            rows[i] = new { lights = burning, flames = new[] { Part(shrine, "Shrine_Flames_" + (i + 1)).gameObject } };
        }
        Light climb = Lamp("Light On The Statue", hall, new Vector3(-10f, -4.9f, -84.9f), new Color(1f, 0.34f, 0.12f), 22f, 8f, true);
        Lamp("Flare Behind The Wall", hall, new Vector3(-10f, -3f, -79.6f), new Color(1f, 0.52f, 0.24f), 620f, 16f, true);
        Lamp("Flare Before The Wall", hall, new Vector3(-10f, -3.9f, -75.4f), new Color(1f, 0.3f, 0.1f), 34f, 8f, false);
        Transform climbFrom = Child("Climbs From", hall, new Vector3(-10f, -5.2f, -84.9f)), climbTo = Child("Climbs To", hall, new Vector3(-10f, -2.6f, -85.0f));

        // ---- blood
        Transform blood = Child("Blood", area);
        GameObject floorStar = Quad("Star On The Floor", blood, new Vector3(-10f, -4.388f, -74.6f), Quaternion.LookRotation(Vector3.down, Vector3.back), new Vector2(4.6f, 4.6f), "Sigil_Floor");
        GameObject wallStar = Quad("Star On The Wall", blood, new Vector3(-10f, -2.72f, -77.70f), Quaternion.LookRotation(Vector3.back, Vector3.up), new Vector2(3.2f, 3.2f), "Sigil_Wall");
        var stream = new GameObject("Stream To The Wall");
        stream.transform.SetParent(blood, false);
        stream.transform.position = new Vector3(-10f, -4.388f, -76.9f);
        stream.AddComponent<MeshFilter>().sharedMesh = Saved(StreamMesh(), "Blood_Stream");
        stream.AddComponent<MeshRenderer>().sharedMaterial = Mat("Sigil_Stream");
        stream.GetComponent<MeshRenderer>().shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
        foreach (GameObject g in new[] { floorStar, wallStar, stream })
        {
            g.AddComponent<BloodSigil>();
            g.GetComponent<Renderer>().sharedMaterial.SetColor("_GlowColor", new Color(1.3f, 0.03f, 0.008f));
        }

        // ---- the map
        BuildMap(area, openable);

        // ---- how the wall goes
        var burst = wall.gameObject.AddComponent<WallBurst>();
        Transform blow = Child("Blow", wall, new Vector3(-10f, -2.7f, -77.9f)), wayFrom = Child("Way From", wall, new Vector3(-10f, -4.4f, -74.6f)), wayTo = Child("Way To", wall, new Vector3(-10f, -4.4f, -71.74f)), at = Child("Eyes", wall, new Vector3(-10f, -3.5f, -72.4f));
        ParticleSystem[] dust =
        {
            Dust("Dust Middle", wall, new Vector3(-10f, -2.7f, -77.5f), new Vector3(5f, 2.8f, 0.4f), 70, 1.5f, 4.5f, 0.02f, new Vector3(0f, 0f, 1.1f), 90, "BrickRed"),
            Dust("Dust Low", wall, new Vector3(-10f, -4.0f, -77f), new Vector3(7f, 0.6f, 1f), 50, 1.8f, 6f, 0f, new Vector3(0f, 0.08f, 0.7f), 0),
        };
        Set(burst, new
        {
            whole, frame, rubble, dust,
            goesWithIt = new Object[] { area.Find("Grave Map").gameObject, wallStar },
            burst = new { pieces, blow, eyes = at, wayFrom, wayTo },
        });

        burst.Show(-1f);
        foreach (Light light in hall.GetComponentsInChildren<Light>(true)) light.enabled = false;
        for (int i = 1; i <= 5; i++) Part(shrine, "Shrine_Flames_" + i).gameObject.SetActive(false);

        // ---- the panel behind the altar
        Transform opens = Child("The Church Opens", area);
        var opening = opens.gameObject.AddComponent<ChurchOpens>();
        var door = The<SecretDoor>();
        Set(door, new { openFrom = (int)Chapter.Offering });
        Transform nave = Child("Nave", opens, new Vector3(-10f, 2.5f, -57.6f), size: new Vector3(9f, 5f, 13f));
        Transform look = Child("Look Here", opens, new Vector3(-10f, 1.62f, -64.45f));
        Light glow = Lamp("Light From Below", opens, new Vector3(-10f, 1.3f, -66.1f), Oil, 14f, 8f, true, 0.12f);
        ParticleSystem[] falling =
        {
            Dust("Dust By The Door", opens, new Vector3(-10f, 7.5f, -52f), new Vector3(7f, 0.2f, 3f), 26, 0.9f, 3.6f, 0.14f, Vector3.zero, 30),
            Dust("Dust Over The Pews", opens, new Vector3(-10f, 7.5f, -56.5f), new Vector3(7f, 0.2f, 3f), 26, 0.9f, 3.6f, 0.14f, Vector3.zero, 30),
            Dust("Dust By The Altar", opens, new Vector3(-10f, 7.2f, -60.5f), new Vector3(6f, 0.2f, 2.5f), 26, 0.9f, 3.6f, 0.14f, Vector3.zero, 30),
            Dust("Dust From The Panel", opens, new Vector3(-10f, 2.75f, -64.4f), new Vector3(1.6f, 0.1f, 0.25f), 34, 0.5f, 3f, 0.09f, new Vector3(0f, 0f, 0.18f), 60),
        };
        Set(opening, new
        {
            area = nave, door, glow = new[] { glow }, dust = falling,
            lamps = new[] { "Lighting/Nave_Candlelight", "Lighting/Doorway_Glow", "Church/Altar Glow" }.Select(p => Path(p).GetComponent<FlickerLight>()).ToArray(),
            player = Player, interactor = Eyes, hands = Arms, fear = Fear, lookAt = look,
            rumble = Sound("Rumble", opens, clip: "Quake_Loop", volume: 0.45f, loop: true),
            sounds = Sound("Sounds", opens, look.position, near: 6f, far: 60f),
            opening = Clip("Church_Open"), volume = 0.8f,
        });
        EditorSceneManager.MarkSceneDirty(EditorSceneManager.GetActiveScene());
        return Flush();
    }

    static Vector3 StoveAt(GameObject study) => new Vector3(-6.5f, -4.0f, -72.8f);

    // The page looks like the one that is already in the game.
    static void CopyPage(Transform page)
    {
        TornPage old = Object.FindObjectsByType<TornPage>(FindObjectsInactive.Include).First(p => p.name != page.name && p.GetComponentInChildren<MeshFilter>(true) != null);
        var from = old.GetComponentInChildren<MeshFilter>(true);
        page.gameObject.AddComponent<MeshFilter>().sharedMesh = from.sharedMesh;
        page.gameObject.AddComponent<MeshRenderer>().sharedMaterials = from.GetComponent<MeshRenderer>().sharedMaterials;
        Bounds b = from.sharedMesh.bounds;
        // Flat on its back, whatever way the model stands.
        Vector3 thin = b.size.x < b.size.y && b.size.x < b.size.z ? Vector3.right : b.size.y < b.size.z ? Vector3.up : Vector3.forward;
        page.rotation = Quaternion.FromToRotation(thin, Vector3.up);
        page.localScale = Vector3.one * Mathf.Min(1f, 0.24f / Mathf.Max(b.size.x, b.size.y, b.size.z));
        page.gameObject.AddComponent<BoxCollider>();
        Log("page from " + old.name + ", " + b.size.ToString("F3"));
    }

    // Puts the middle of its underside at this point, no wider than this.
    static void Fit(GameObject g, Vector3 at, float width)
    {
        Bounds b = Box(g);
        g.transform.localScale *= Mathf.Min(1f, width / Mathf.Max(b.size.x, b.size.z));
        b = Box(g);
        g.transform.position += at - new Vector3(b.center.x, b.min.y, b.center.z);
    }

    // Along the floor and a little way up the wall. The picture runs along it.
    static Mesh StreamMesh()
    {
        const float Half = 0.25f;
        (float y, float z, float v)[] line = { (0f, 0f, 0f), (0f, -0.8f, 0.9f), (0.068f, -0.8f, 1f) };
        var points = new Vector3[6]; var uv = new Vector2[6]; var normals = new Vector3[6]; var tangents = new Vector4[6];
        for (int i = 0; i < 3; i++)
            for (int side = 0; side < 2; side++)
            {
                int k = i * 2 + side;
                points[k] = new Vector3(side == 0 ? Half : -Half, line[i].y, line[i].z);
                uv[k] = new Vector2(side, line[i].v);
                normals[k] = Vector3.up;
                tangents[k] = new Vector4(-1f, 0f, 0f, 1f);
            }
        var mesh = new Mesh { name = "Blood_Stream", vertices = points, uv = uv, normals = normals, tangents = tangents, triangles = new[] { 0, 1, 2, 1, 3, 2, 2, 3, 4, 3, 5, 4 } };
        mesh.RecalculateBounds();
        return mesh;
    }

    static void BuildMap(Transform area, Openable drawer)
    {
        Transform map = Child("Grave Map", area, new Vector3(-10f, -2.75f, -77.72f));
        GameObject sheet = Place("Study_Map", map, map.position);
        sheet.transform.localPosition = Vector3.zero;
        var hit = map.gameObject.AddComponent<BoxCollider>();
        hit.size = new Vector3(1.6f, 2.1f, 0.06f);
        var tags = new[] { "Vane", "Thorne", "Marsh", "Pike", "No name" };
        int[] holes = { 0, 3, 2, 4, 1 };
        Transform rail = Child("Pins", map);
        rail.localPosition = Vector3.zero;
        var pins = new object[5];
        for (int i = 0; i < 5; i++)
        {
            GameObject pin = Place("Map_Pin", rail, map.position);
            pin.name = "Pin - " + tags[i];
            pin.transform.localPosition = new Vector3(0.28f - 0.14f * i, -1.012f, 0.006f);
            pin.transform.localRotation *= Quaternion.Euler(0f, 0f, new[] { 4f, -6f, 2f, -3f, 7f }[i]);
            pins[i] = new { model = pin.transform, tag = tags[i], hole = holes[i] };
        }
        var thread = Child("Thread", map);
        thread.localPosition = Vector3.zero;
        thread.gameObject.AddComponent<MeshFilter>();
        thread.gameObject.AddComponent<MeshRenderer>().sharedMaterial = Mat("Thread_Red");
        thread.GetComponent<MeshRenderer>().shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
        Light glow = Lamp("Glow", map, map.position + Vector3.forward * 0.4f, Oil, 0.5f, 1.4f, false);
        glow.enabled = false;

        // The keys on the screen, like those of the coffin's lock.
        Transform ui = Top("Interaction UI"), old = ui.Find("Lock Keys");
        Transform keys = ui.Find("Map Keys");
        if (keys != null) Object.DestroyImmediate(keys.gameObject);
        keys = Object.Instantiate(old.gameObject, ui).transform;
        keys.name = "Map Keys";
        keys.SetSiblingIndex(old.GetSiblingIndex() + 1);
        keys.GetComponent<Text>().text = "WASD  choose a place          E  pin the tag there          Esc  step back";
        Transform tag = Object.Instantiate(old.gameObject, keys).transform;
        tag.name = "Tag";
        tag.gameObject.SetActive(true);
        var place = (RectTransform)tag;
        place.anchorMin = place.anchorMax = new Vector2(0.5f, 0.5f);
        place.anchoredPosition = new Vector2(0f, 74f);
        place.sizeDelta = new Vector2(900f, 70f);
        var tagText = tag.GetComponent<Text>();
        tagText.text = "";
        tagText.fontSize = 48;
        keys.gameObject.SetActive(false);

        Set(map.gameObject.AddComponent<PinMap>(), new
        {
            pins, thread = thread.GetComponent<MeshFilter>(), player = Player, interactor = Eyes, hands = Arms, keys = keys.gameObject, tagText, glow, drawer,
            pinHead = new Vector3(0f, 0f, 0.0355f), pinDepth = 0.009f,
            moveSound = Clip("Page_Turn"), takeSound = Clip("Pin_Stick"), rightSound = Clip("Pin_Stick"), wrongSound = Clip("Pin_Fall"), dropSound = Clip("Pin_Fall"), threadSound = Clip("Thread_Pull"), volume = 0.5f,
        });
    }
}
