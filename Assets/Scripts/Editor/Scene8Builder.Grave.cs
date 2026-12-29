// TEMPORARY, see Scene8Builder.cs. The grave, the digging, the cell, and what the player carries.
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using Object = UnityEngine.Object;

public static partial class Scene8Builder
{
    // A copy of one part of a model, as an object of its own with its pivot at the given parent.
    static GameObject Loose(string model, string part, Transform parent, string name)
    {
        var asset = Asset<GameObject>(Models + model + ".fbx");
        Transform from = asset.GetComponentsInChildren<Transform>(true).First(t => t.name.StartsWith(part) && t.GetComponent<Renderer>() != null);
        var g = new GameObject(name);
        g.transform.SetParent(parent, false);
        if (from.TryGetComponent(out SkinnedMeshRenderer skin))
        {
            var copy = g.AddComponent<SkinnedMeshRenderer>();
            copy.sharedMesh = skin.sharedMesh; copy.sharedMaterials = skin.sharedMaterials; copy.localBounds = skin.localBounds;
        }
        else
        {
            g.AddComponent<MeshFilter>().sharedMesh = from.GetComponent<MeshFilter>().sharedMesh;
            g.AddComponent<MeshRenderer>().sharedMaterials = from.GetComponent<MeshRenderer>().sharedMaterials;
        }
        return g;
    }
    static void NoShadow(GameObject g) { foreach (Renderer r in g.GetComponentsInChildren<Renderer>(true)) r.shadowCastingMode = ShadowCastingMode.Off; }

    static HoodedFigure Hooded(string name, Transform parent, Vector3 at, float yaw)
    {
        GameObject g = Place("Devil_Hooded", parent, at, yaw);
        g.name = name;
        if (g.TryGetComponent(out Animator animator)) Object.DestroyImmediate(animator);
        Transform P(string part) => Part(g, "Devil_" + part);
        var eyes = P("Eyes").GetComponent<Renderer>();
        foreach (Renderer r in g.GetComponentsInChildren<Renderer>(true))
            if (r is SkinnedMeshRenderer skin) skin.updateWhenOffscreen = true;
        eyes.shadowCastingMode = ShadowCastingMode.Off;
        var figure = g.AddComponent<HoodedFigure>();
        object Arm(string side) => new { upper = P("Upper_" + side), fore = P("Fore_" + side), hand = P("Hand_" + side).GetComponent<SkinnedMeshRenderer>(), chain = P("Chain_" + side) };
        Light glow = Lamp("Eye Light", P("Hood"), P("Hood").position + g.transform.rotation * new Vector3(0f, 0.2f, 0.2f), Red, 0f, 0.8f, false);
        Set(figure, new { robe = P("Robe").GetComponent<SkinnedMeshRenderer>(), hood = P("Hood"), eyes, arms = new[] { Arm("L"), Arm("R") }, eyeLight = glow });
        figure.TakeRest();
        EditorUtility.SetDirty(figure);
        var so = new SerializedObject(figure);
        Log($"{name}: kneels by {so.FindProperty("kneelShift").vector3Value:F2}, fingers {so.FindProperty("arms").GetArrayElementAtIndex(0).FindPropertyRelative("fingers").vector3Value}, back {so.FindProperty("arms").GetArrayElementAtIndex(0).FindPropertyRelative("back").vector3Value} / {so.FindProperty("arms").GetArrayElementAtIndex(1).FindPropertyRelative("back").vector3Value}");
        return figure;
    }

    public static string BuildGrave()
    {
        Transform old = Top("Cult Basement"), area = Fresh("At The Grave", Root), eyes = Eyes.transform;

        // ---- the shovel in the tool store
        var store = Fresh("In The Tool Store", Root);
        GameObject shovel = Place("Shovel", store, Vector3.zero);
        shovel.name = "Shovel";
        // Standing on its blade, leaning on the wall beside the cupboard.
        shovel.transform.rotation = Quaternion.Euler(0f, 0f, 0f) * Quaternion.LookRotation(new Vector3(0.03f, -1f, -0.2f), Vector3.back);
        Bounds stands = Box(shovel);
        shovel.transform.position += new Vector3(-22.1f - stands.center.x, 0.075f - stands.min.y, -52.22f - stands.max.z);
        shovel.AddComponent<BoxCollider>();
        Set(shovel.AddComponent<Shovel>(), new { prompt = "Press E to take the shovel", sound = Clip("Shovel_Take"), volume = 0.5f });
        Lamp("Lamp On The Shovel", store, new Vector3(-22.2f, 1.9f, -53.4f), Oil, 1.6f, 3f, false, 0.1f);

        // ---- the grave
        GameObject stone = Place("Grave_Headstone", area, GraveAt, 180f);
        Solid(stone);
        GameObject heap = Place("Grave_Heap", area, new Vector3(-51.05f, 0f, -27.05f), 180f);
        foreach (Renderer r in Object.FindObjectsByType<Renderer>(FindObjectsInactive.Include).Where(r => r.name == "Veg_Bramble" && Vector3.Distance(r.bounds.center, new Vector3(-51.53f, 0.31f, -25.6f)) < 0.6f))
        {
            r.transform.position += new Vector3(-2.2f, 0f, 0.4f);
            Log("bramble moved out of the heap");
        }
        Transform earth = Child("Earth In The Grave", area, GraveAt);
        var filled = earth.gameObject.AddComponent<GraveEarth>();
        Set(filled, new { facets = 0.35f });
        Ramp("Way Over The Steps", area, old.Find("Cult_Basement").GetComponent<MeshCollider>(), new Vector3(-49.2f, -4.2f, -23.2f), Vector3.back, 7f);
        earth.GetComponent<MeshRenderer>().sharedMaterial = Mat("Dirt");

        // One solid box: what they point at, and what keeps them off it until it is dug.
        Transform dig = Child("Digging", area, new Vector3(-49.2f, 0f, -26.95f));
        var block = dig.gameObject.AddComponent<BoxCollider>();
        block.center = new Vector3(0f, 0.3f, 0f);
        block.size = new Vector3(1.9f, 0.8f, 3.9f);
        Transform standAt = Child("Stands Here", area, new Vector3(-49.2f, 0f, -29.6f)), down = Child("Looks Down Here", area, new Vector3(-49.2f, -1.7f, -26.3f));

        Transform torch = Child("Torch On The Ground", area, new Vector3(-48.25f, 0.045f, -29.35f), new Vector3(0f, -30f, 0f));
        GameObject torchModel = Loose("FirstPerson_Arms", "Torch", torch, "Model");
        Bounds lamp = torchModel.GetComponent<MeshFilter>().sharedMesh.bounds;
        torchModel.transform.localScale = Vector3.one * 0.75f;
        torchModel.transform.localPosition = -lamp.center * 0.75f;
        Transform beam = Child("Beam", torch);
        beam.localPosition = new Vector3(0f, 0.09f, 0.16f);
        var spot = beam.gameObject.AddComponent<Light>();
        spot.type = LightType.Spot; spot.color = new Color(1f, 0.93f, 0.8f); spot.intensity = 45f; spot.range = 14f; spot.spotAngle = 82f; spot.innerSpotAngle = 30f; spot.shadows = LightShadows.Soft;
        beam.gameObject.AddComponent<UnityEngine.Rendering.Universal.UniversalAdditionalLightData>();

        torch.gameObject.SetActive(false);

        GameObject left = Place("Shovel", area, new Vector3(-48.05f, 0.05f, -30.1f), 0f);
        left.name = "Shovel Left Lying";
        left.transform.rotation = Quaternion.Euler(2f, 63f, 0f) * left.transform.rotation;
        left.SetActive(false);

        // ---- what digs: two hands on the shovel
        Transform rig = Fresh("Digging Shovel", eyes);
        GameObject model = Loose("Shovel", "Shovel", rig, "Shovel");
        GameObject low = Loose("FirstPerson_Shovel", "FP_Grip_Low", rig, "Lower Hand"), top = Loose("FirstPerson_Shovel", "FP_Grip_Top", rig, "Upper Hand");
        GameObject lowSleeve = Loose("FirstPerson_Shovel", "FP_Sleeve", rig, "Lower Sleeve"), topSleeve = Loose("FirstPerson_Shovel", "FP_Sleeve", rig, "Upper Sleeve");
        GameObject load = Loose("Grave_Heap", "Grave_Heap", rig, "Earth On It");
        load.transform.localScale = new Vector3(0.115f, 0.09f, 0.085f);
        load.transform.localPosition = new Vector3(0f, 0.012f, 0.45f);
        load.transform.localRotation = Quaternion.Euler(0f, 90f, 0f);
        NoShadow(rig.gameObject);
        Spill(rig, new Vector3(-0.1f, 0.42f, 0.12f), 0.22f, 1.5f);
        rig.localPosition = new Vector3(0.1f, -0.64f, 0.44f);
        rig.gameObject.SetActive(false);

        ParticleSystem spray = Crumbs("Earth Flying", area, GraveAt, new Vector3(0.06f, 0f, 0f), 60, "Dirt", 0.01f, 0.06f, 3.2f);
        ParticleSystem[] dust =
        {
            Dust("Dust From The Pit", area, new Vector3(-49.2f, -0.2f, -26.9f), new Vector3(1.1f, 0.4f, 3f), 46, 1.1f, 4.5f, -0.01f, new Vector3(0f, 0.22f, 0f), 60, "Dirt"),
        };
        Light below = Lamp("Light From The Steps", area, new Vector3(-49.2f, -2.5f, -23.8f), new Color(0.62f, 0.72f, 0.9f), 7f, 6f, true);
        below.enabled = false;
        AudioSource drone = Path("Cult Basement/Drone").GetComponent<AudioSource>();
        Set(dig.gameObject.AddComponent<DigSite>(), new
        {
            player = Player, interactor = Eyes, arms = Arms, fear = Fear, flashlight = Torch,
            prompt = Path("Interaction UI/Prompt").GetComponent<UnityEngine.UI.Text>(),
            standAt, torchOnGround = torch, shovel = rig, load = load.transform, bladeLength = 0.6f,
            sleeves = new object[]
            {
                new { sleeve = lowSleeve.transform, wrist = new Vector3(-0.0671f, -0.0345f, -0.0357f), shoulder = new Vector3(-0.3f, -0.42f, -0.12f) },
                new { sleeve = topSleeve.transform, wrist = new Vector3(-0.0005f, -0.0186f, -0.5852f), shoulder = new Vector3(0.32f, -0.42f, -0.12f) },
            },
            earth = filled, heap = heap.transform, spray, lookDown = down, dust, below, drone, blocker = new[] { block }, whenDug = new[] { left },
            sounds = Sound("Sounds Of Digging", area, new Vector3(-49.2f, 0f, -28f), volume: 0.8f, near: 3f, far: 40f),
            thrustSounds = new[] { Clip("Dig_Thrust_1"), Clip("Dig_Thrust_2"), Clip("Dig_Thrust_3") }, throwSounds = new[] { Clip("Dig_Throw_1"), Clip("Dig_Throw_2"), Clip("Dig_Throw_3") },
            liftSound = Clip("Dig_Lift"), woodSound = Clip("Dig_Wood"), hollowSound = Clip("Dig_Hollow"), collapseSound = Clip("Earth_Collapse"), torchSound = Clip("Switch_Click"), shovelSound = Clip("Shovel_Take"),
        });

        // ---- what they carry
        Transform carried = Fresh("Held Shovel", eyes);
        carried.localScale = Vector3.one * 0.5f;
        Transform content = Child("Carried", carried);
        Loose("Shovel", "Shovel", content, "Shovel");
        Loose("FirstPerson_Shovel", "FP_Grip_Low", content, "Hand");
        GameObject sleeve = Loose("FirstPerson_Shovel", "FP_Sleeve", carried, "Sleeve");
        content.localPosition = new Vector3(-0.31f, -0.36f, 0.52f);
        content.localRotation = Quaternion.Euler(-10f, 13f, -28f);
        NoShadow(carried.gameObject);
        Light shine = Spill(content, new Vector3(0.05f, 0.42f, 0.25f), 0.07f, 0.6f);
        Set(carried.gameObject.AddComponent<HeldThing>(), new { spill = shine, torch = Torch.GetComponent<Light>(), after = "Taken: Shovel", until = "Dug: The Devil's Grave", content = content.gameObject, sleeve = sleeve.transform, wrist = new Vector3(-0.0671f, -0.0345f, -0.0357f), controller = Player.GetComponent<CharacterController>(), arms = Arms, length = 0.62f });
        content.gameObject.SetActive(false); sleeve.SetActive(false);

        Transform skullHeld = Fresh("Held Skull", eyes);
        skullHeld.localScale = Vector3.one * 0.5f;
        content = Child("Carried", skullHeld);
        Loose("Devil_Skull", "Devil_Skull", content, "Skull");
        Loose("FirstPerson_Skull", "F", content, "Hand");
        sleeve = Loose("FirstPerson_Shovel", "FP_Sleeve", skullHeld, "Sleeve");
        content.localPosition = new Vector3(-0.21f, -0.33f, 0.62f);
        content.localRotation = Quaternion.Euler(-6f, 24f, 6f);
        NoShadow(skullHeld.gameObject);
        shine = Spill(content, new Vector3(0.12f, 0.3f, -0.3f), 0.05f, 0.5f);
        Set(skullHeld.gameObject.AddComponent<HeldThing>(), new { spill = shine, torch = Torch.GetComponent<Light>(), after = "Taken: Devil's Skull", until = "Placed: Devil's Skull", content = content.gameObject, sleeve = sleeve.transform, wrist = SkullWrist, controller = Player.GetComponent<CharacterController>(), arms = Arms, length = 0f });
        content.gameObject.SetActive(false); sleeve.SetActive(false);

        // ---- the skull on its altar
        Vector3 altar = new Vector3(-41.4f, -3.238f, -9.52f);
        GameObject sack = Loose("Devil_Skull", "Devil_Skull_Sack", area, "Sack");
        sack.transform.SetPositionAndRotation(altar, Quaternion.Euler(0f, 180f, 0f));
        GameObject skull = Loose("Devil_Skull", "Devil_Skull", area, "Devil's Skull");
        skull.transform.SetPositionAndRotation(altar + Vector3.up * 0.012f, Quaternion.Euler(0f, 168f, 0f));
        skull.AddComponent<BoxCollider>();
        var take = skull.AddComponent<PickUp>();
        Set(take, new { prompt = "Press E to take the skull", sound = Clip("Skull_Take"), volume = 0.5f });

        BuildCell(old, area, take, drone);
        EditorSceneManager.MarkSceneDirty(EditorSceneManager.GetActiveScene());
        return Flush();
    }

    static readonly Vector3 SkullWrist = new Vector3(-0.0464f, 0.0825f, -0.1272f);

    static void BuildCell(Transform old, Transform area, PickUp skull, AudioSource drone)
    {
        Transform glow = old.Find("Hollow Glow");
        if (glow != null) Object.DestroyImmediate(glow.gameObject);
        Transform cell = Child("The Cell", area);

        // The candles, each with its flames.
        var ritual = old.Find("Ritual Candles").GetComponent<FlickerLight>();
        var basement = old.Find("Cult_Basement").GetComponent<Renderer>();
        Set(ritual, new { glowRenderer = basement, glowMaterialIndex = System.Array.FindIndex(basement.sharedMaterials, m => m.name == "LampGlass_Lit") });
        FlickerLight More(string name, Vector3 at, float strength, float range) => Lamp(name, cell, at, Candle, strength, range, false, 0.28f).GetComponent<FlickerLight>();
        FlickerLight altar = More("Candles On The Altar", new Vector3(-41.4f, -2.75f, -9.7f), 1.8f, 3.5f), ringNorth = More("Candles On The Floor, North", new Vector3(-39.7f, -3.8f, -10.2f), 1.4f, 3.2f), ringSouth = More("Candles On The Floor, South", new Vector3(-39.7f, -3.8f, -12.2f), 1.4f, 3.2f);

        // Barely there: so that he is a shape against the wall behind him, and not only black on black.
        Lamp("Cold Light In The Cell", cell, new Vector3(-36.35f, -2.15f, -11.2f), new Color(0.6f, 0.7f, 0.92f), 0.55f, 2.6f, false);

        // ---- the bars
        GameObject bars = Place("Cell_Bars", cell, GraveAt, 180f);
        GameObject whole = Part(bars, "Bars_Whole").gameObject;
        PrefabUtility.UnpackPrefabInstance(bars, PrefabUnpackMode.Completely, InteractionMode.AutomatedAction);
        Transform pieces = Child("Bar Pieces", cell);
        foreach (Transform piece in bars.transform.Cast<Transform>().Where(p => p.name.StartsWith("Bars_Piece_")).OrderBy(p => p.name).ToArray())
        {
            piece.SetParent(pieces, true);
            Log($"{piece.name} {piece.position:F3} {piece.GetComponent<Renderer>().bounds.size:F2}");
        }
        pieces.gameObject.SetActive(false);
        var wall = whole.AddComponent<BoxCollider>();
        wall.size = Vector3.Max(wall.size, new Vector3(0.2f, 0.2f, 0.2f));
        GameObject bentFrame = Part(bars, "Bars_Frame").gameObject;

        // ---- the one behind them
        Vector3 kneels = new Vector3(-37.15f, -4.2f, -11.2f), stands = new Vector3(-38.2f, -4.2f, -11.2f);
        HoodedFigure figure = Hooded("The Figure In The Cell", cell, stands, 270f);
        Transform poses = Child("Poses", cell);
        Transform kneelsAt = Child("Kneels", poses, kneels, new Vector3(0f, 270f, 0f)), standsAt = Child("Stands", poses, stands, new Vector3(0f, 270f, 0f));
        // Arms drawn back and out by the chains, hands drooping.
        Transform Held(string name, float side)
        {
            Transform t = Child(name, poses, new Vector3(-36.75f, -2.95f, -11.2f + 0.8f * side));
            t.rotation = Quaternion.LookRotation(new Vector3(0.25f, -0.75f, 0.6f * side), new Vector3(-0.1f, 0.6f, 0.75f * side));
            return t;
        }
        Transform heldL = Held("Left Wrist In Chains", -1f), heldR = Held("Right Wrist In Chains", 1f);
        Transform fixedL = Child("Left Chain Fastened", poses, new Vector3(-36.25f, -2.6f, -12.5f)), fixedR = Child("Right Chain Fastened", poses, new Vector3(-36.25f, -2.6f, -9.9f));
        var so = new SerializedObject(figure);
        SerializedProperty arms = so.FindProperty("arms");
        for (int i = 0; i < 2; i++)
        {
            arms.GetArrayElementAtIndex(i).FindPropertyRelative("heldAt").objectReferenceValue = i == 0 ? heldL : heldR;
            arms.GetArrayElementAtIndex(i).FindPropertyRelative("fastened").objectReferenceValue = i == 0 ? fixedL : fixedR;
        }
        so.ApplyModifiedPropertiesWithoutUndo();
        Transform Chain(string name, Transform from, Transform to)
        {
            GameObject g = Loose("Devil_Hooded", "Devil_Chain_L", cell, name);
            g.transform.SetPositionAndRotation(from.position, Quaternion.FromToRotation(Vector3.down, to.position - from.position));
            return g.transform;
        }
        Transform chainL = Chain("Left Chain In The Wall", fixedL, heldL), chainR = Chain("Right Chain In The Wall", fixedR, heldR);
        Transform leftOut = Child("Left Wrist Through The Bars", poses, new Vector3(-39.08f, -2.8f, -11.34f), new Vector3(0f, 270f, 0f)), rightOut = Child("Right Wrist Through The Bars", poses, new Vector3(-39.08f, -2.8f, -11.06f), new Vector3(0f, 270f, 0f));

        ParticleSystem[] dust = { Dust("Dust From The Lintel", cell, new Vector3(-38.75f, -2.0f, -11.2f), new Vector3(0.3f, 0.05f, 1.7f), 26, 0.5f, 2.6f, 0.1f, new Vector3(-0.1f, 0f, 0f), 40, "ChurchBrick") };
        Transform room = Child("The Room", cell, new Vector3(-41.4f, -2.9f, -11.4f), size: new Vector3(5.4f, 2.8f, 6.2f));
        Set(cell.gameObject.AddComponent<CellScare>(), new
        {
            skull, room, figure, kneelsAt, standsAt, leftOut, rightOut,
            candles = new[] { ritual, altar, ringNorth, ringSouth, old.Find("Shelf Candles").GetComponent<FlickerLight>() },
            drone, atBars = Sound("At The Bars", cell, new Vector3(-38.7f, -2.9f, -11.2f), near: 4f, far: 40f), slam = Clip("Bars_Slam"), dust, bars = whole.transform, fear = Fear,
        });
        cellParts = (figure, kneelsAt, standsAt, whole, bentFrame, pieces, new[] { chainL, chainR }, new[] { ringNorth, ringSouth, ritual, altar, old.Find("Shelf Candles").GetComponent<FlickerLight>(), old.Find("Passage Lantern").GetComponent<FlickerLight>() }, poses);
    }

    static (HoodedFigure figure, Transform kneels, Transform stands, GameObject bars, GameObject bentFrame, Transform pieces, Transform[] chains, FlickerLight[] candles, Transform poses) cellParts;
}
