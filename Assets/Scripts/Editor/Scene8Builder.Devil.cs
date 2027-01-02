// TEMPORARY, see Scene8Builder.cs. The release, the hunt, the death screen, and what the player is told to do.
using System.Collections.Generic;
using System.Linq;
using UnityEditor;
using UnityEditor.Events;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using UnityEngine.UI;
using Object = UnityEngine.Object;

public static partial class Scene8Builder
{
    static (Transform pose, float at, float lens) Shot_(Transform parent, string name, float at, Vector3 from, Vector3 to, float lens = 0f, float roll = 0f) => (Looking($"{name} {at}", parent, from, to, roll), at, lens);
    static object Steps(params (Transform pose, float at, float lens)[] steps) => steps.Select(s => (object)new { s.pose, s.at, s.lens }).ToArray();

    // A full-screen canvas of its own.
    static RectTransform Canvas_(string name, Transform parent, int order, bool clicks = false)
    {
        var g = new GameObject(name, typeof(RectTransform), typeof(Canvas), typeof(CanvasScaler));
        g.transform.SetParent(parent, false);
        var canvas = g.GetComponent<Canvas>();
        canvas.renderMode = RenderMode.ScreenSpaceOverlay;
        canvas.sortingOrder = order;
        var scaler = g.GetComponent<CanvasScaler>();
        scaler.uiScaleMode = CanvasScaler.ScaleMode.ScaleWithScreenSize;
        scaler.referenceResolution = new Vector2(1920f, 1080f);
        scaler.matchWidthOrHeight = 1f;
        if (clicks) g.AddComponent<GraphicRaycaster>();
        return (RectTransform)g.transform;
    }
    static RectTransform Panel(string name, Transform parent, Vector2 least, Vector2 most)
    {
        var r = (RectTransform)new GameObject(name, typeof(RectTransform)).transform;
        r.SetParent(parent, false);
        r.anchorMin = least; r.anchorMax = most;
        r.offsetMin = r.offsetMax = Vector2.zero;
        return r;
    }
    static Image Black(string name, Transform parent, Vector2 least, Vector2 most, bool on = true)
    {
        var image = Panel(name, parent, least, most).gameObject.AddComponent<Image>();
        image.color = Color.black;
        image.raycastTarget = false;
        image.enabled = on;
        return image;
    }

    public static string BuildDevil()
    {
        BuildRelease();
        BuildHunt();
        BuildDeath();
        BuildStory();
        EditorSceneManager.MarkSceneDirty(EditorSceneManager.GetActiveScene());
        return Flush();
    }

    static void BuildRelease()
    {
        Transform root8 = Root, area = Fresh("The Release", root8), church = root8.Find("In The Church"), hall = church.Find("The Hall Behind"), blood = church.Find("Blood"), room = church.Find("Caretaker's Room");
        Transform shots = Child("Shots", area);
        Vector3 skullAt = new Vector3(-10f, -4.4f, -74.6f);

        // ---- the skull on the floor and the hands that set it down
        Transform placed = Child("Skull On The Floor", area, skullAt, new Vector3(0f, 180f, 0f));
        GameObject bone = Loose("Devil_Skull", "Devil_Skull", placed, "Skull");
        Transform Hand(string name, float side)
        {
            Transform hand = Child(name, area, skullAt, new Vector3(0f, 180f, 0f), new Vector3(side, 1f, 1f));
            Loose("FirstPerson_Skull", "F", hand, "Hand");
            GameObject sleeve = Loose("FirstPerson_Shovel", "FP_Sleeve", hand, "Sleeve");
            sleeve.transform.localPosition = SkullWrist;
            sleeve.transform.localRotation = Quaternion.LookRotation(new Vector3(0.25f, -0.55f, 0.8f), Vector3.up);
            NoShadow(hand.gameObject);
            hand.gameObject.SetActive(false);
            return hand;
        }
        Transform right = Hand("Right Hand", -1f), left = Hand("Left Hand", 1f);

        Transform place = Child("Where The Skull Goes", area, skullAt);
        var flat = place.gameObject.AddComponent<BoxCollider>();
        flat.size = new Vector3(1.3f, 0.03f, 1.3f);
        flat.center = new Vector3(0f, 0.005f, 0f);

        // ---- the shots
        Vector3 up = new Vector3(-10f, -1.05f, -74.4f), statue = new Vector3(-10f, -1.5f, -87.3f);
        object roomSteps = Steps(
            Shot_(shots, "Room", 0.6f, new Vector3(-10f, -3.35f, -73.75f), skullAt + Vector3.up * 0.1f), Shot_(shots, "Room", 2.3f, new Vector3(-10f, -3.35f, -73.75f), skullAt + Vector3.up * 0.1f, 62f),
            Shot_(shots, "Room", 6.6f, new Vector3(-9.9f, -2.95f, -72.9f), new Vector3(-10f, -4.4f, -74.9f)), Shot_(shots, "Room", 9.5f, new Vector3(-10f, -2.75f, -72.45f), new Vector3(-10f, -4.1f, -75.6f), 70f),
            Shot_(shots, "Room", 10.6f, new Vector3(-10f, -2.75f, -72.45f), new Vector3(-10f, -3f, -77.7f), 70f),
            Shot_(shots, "Room", 12.9f, new Vector3(-10f, -2.8f, -72.7f), new Vector3(-10f, -2.75f, -77.7f), 60f), Shot_(shots, "Room", 13.8f, new Vector3(-10f, -2.8f, -72.7f), new Vector3(-10f, -2.75f, -77.7f), 60f),
            Shot_(shots, "Room", 14.05f, new Vector3(-10f, -2.86f, -72.45f), new Vector3(-10f, -2.6f, -77.7f), 68f, 2f),
            Shot_(shots, "Room", 14.4f, new Vector3(-10f, -3.6f, -72.2f), up, 76f, 8f), Shot_(shots, "Room", 14.75f, new Vector3(-10f, -4.12f, -72.15f), up, 76f, 4f),
            Shot_(shots, "Room", 16.6f, new Vector3(-10f, -3.6f, -72.3f), new Vector3(-10f, -4.0f, -84f), 64f), Shot_(shots, "Room", 19.6f, new Vector3(-10f, -3.1f, -72.45f), new Vector3(-10f, -3.2f, -87.3f), 58f),
            Shot_(shots, "Room", 20.6f, new Vector3(-10f, -2.95f, -72.6f), statue, 50f), Shot_(shots, "Room", 21.6f, new Vector3(-10f, -2.95f, -72.6f), statue, 46f),
            Shot_(shots, "Room", 23.2f, new Vector3(-10f, -2.65f, -73.1f), new Vector3(-10.2f, -4.6f, -85.8f), 24f), Shot_(shots, "Room", 25f, new Vector3(-10f, -2.6f, -73.2f), new Vector3(-10.9f, -4.85f, -85.7f), 10f));
        Vector3 hood = new Vector3(-37.35f, -2.9f, -11.2f), bars = new Vector3(-38.5f, -2.6f, -11.2f);
        object cellSteps = Steps(Shot_(shots, "Cell", 25.6f, new Vector3(-42.9f, -2.9f, -13.1f), new Vector3(-37.3f, -3.2f, -11.2f), 50f), Shot_(shots, "Cell", 30f, new Vector3(-40.9f, -3f, -11.9f), new Vector3(-37.3f, -3.2f, -11.2f), 50f));
        object closeSteps = Steps(Shot_(shots, "Close", 30f, new Vector3(-39.3f, -2.95f, -11.35f), hood, 30f), Shot_(shots, "Close", 33f, new Vector3(-39.05f, -2.93f, -11.3f), hood, 26f));
        object risingSteps = Steps(Shot_(shots, "Rising", 33f, new Vector3(-41.4f, -3.8f, -12.3f), bars, 50f), Shot_(shots, "Rising", 37.3f, new Vector3(-41f, -3.8f, -12.2f), bars, 50f), Shot_(shots, "Rising", 37.6f, new Vector3(-41.5f, -3.85f, -12.2f), bars, 50f), Shot_(shots, "Rising", 38.3f, new Vector3(-41.5f, -3.85f, -12.2f), bars, 50f));
        Vector3 low = new Vector3(-50.15f, 0.42f, -31.75f);
        object outsideSteps = Steps(Shot_(shots, "Outside", 38.5f, low, new Vector3(-49.2f, 0.35f, -26.8f), 46f), Shot_(shots, "Outside", 40.4f, low, new Vector3(-49.2f, 1.25f, -27.4f), 52f), Shot_(shots, "Outside", 41.3f, low, new Vector3(-48.3f, 1.75f, -31.2f), 56f), Shot_(shots, "Outside", 42.4f, low, low + Quaternion.Euler(-8f, 115f, 0f) * Vector3.forward * 5f, 50f));
        object wakingSteps = Steps(Shot_(shots, "Waking", 43f, new Vector3(-10f, -4.1f, -73f), new Vector3(-10f, -2.5f, -78f)), Shot_(shots, "Waking", 44.3f, new Vector3(-10f, -3.8f, -73.1f), new Vector3(-10f, -2.6f, -78f)), Shot_(shots, "Waking", 44.9f, new Vector3(-9.8f, -3.1f, -73.2f), new Vector3(-5f, -3f, -73.2f)));
        (Transform, float, float) Foot(float at, Vector3 where, float yaw) => (Child("Walks " + at, shots, where, new Vector3(0f, yaw, 0f)), at, 0f);
        object walkSteps = Steps(Foot(38.5f, new Vector3(-49.2f, -2.33f, -26f), 180f), Foot(40.5f, new Vector3(-49.2f, 0f, -28.8f), 180f), Foot(41.4f, new Vector3(-48.4f, 0f, -31f), 150f), Foot(42.4f, new Vector3(-46.3f, 0f, -33.3f), 112f));
        Transform wakesAt = Child("Wakes Up Here", shots, new Vector3(-10f, -4.4f, -73.2f));
        Transform leftOnBar = Child("Left Wrist On The Bar", shots, new Vector3(-38.585f, -2.75f, -11.51f)), rightOnBar = Child("Right Wrist On The Bar", shots, new Vector3(-38.585f, -2.75f, -10.888f));
        leftOnBar.rotation = Quaternion.LookRotation(Vector3.left, Vector3.back);
        rightOnBar.rotation = Quaternion.LookRotation(Vector3.left, Vector3.forward);

        // ---- things that fall off the shelves
        Transform study = room.Find("Study_Furniture");
        var fallers = new List<object>();
        float[] when = { 5.1f, 9.8f, 7.0f, 10.9f, 4.3f, 8.4f };
        for (int i = 0; i < 6; i++)
        {
            Transform book = study.Find("Study_Book_" + (i + 1));
            float thin = book.GetComponent<Renderer>().bounds.size.z;
            Transform lands = Child("Book Lands " + (i + 1), shots, new Vector3(-13.35f + 0.23f * (i % 3), -4.4f + thin * 0.5f + 0.004f, book.position.z + 0.12f * (i % 2 == 0 ? 1f : -1f)));
            lands.rotation = Quaternion.Euler(0f, 35f + 67f * i, 0f) * Quaternion.Euler(90f, 0f, 0f) * book.rotation;
            fallers.Add(new { thing = book, lands, at = when[i] });
        }

        // ---- light for the shots elsewhere
        Transform extra = Child("Only For The Shots", area);
        Light rim = Lamp("Rim On Him", extra, new Vector3(-36.4f, -2.25f, -10.5f), new Color(0.72f, 0.68f, 0.66f), 0.9f, 2.6f, false), front = Lamp("Edge Of The Hood", extra, new Vector3(-40.1f, -3.85f, -11.9f), Candle, 1.5f, 3.6f, true);
        rim.gameObject.SetActive(false); front.gameObject.SetActive(false);
        Light moon = Lamp("Moon On The Grave", extra, new Vector3(-46.9f, 5.2f, -22.6f), new Color(0.55f, 0.66f, 0.9f), 70f, 14f, true), path = Lamp("Moon On His Back", extra, new Vector3(-49.6f, 4.4f, -30f), new Color(0.55f, 0.66f, 0.9f), 15f, 8f, false);
        moon.gameObject.SetActive(false); path.gameObject.SetActive(false);

        // ---- the church turns red
        Transform redChurch = Child("The Church Burns Red", area);
        Light[] windows =
        {
            Lamp("West Windows, North", redChurch, new Vector3(-17.2f, 4.2f, -54.2f), Red, 130f, 17f, false), Lamp("West Windows, South", redChurch, new Vector3(-17.2f, 4.2f, -60.4f), Red, 130f, 17f, false),
            Lamp("In The Nave", redChurch, new Vector3(-10f, 4.4f, -58f), Red, 60f, 15f, true), Lamp("Over The Door", redChurch, new Vector3(-10f, 5.2f, -42.6f), Red, 60f, 13f, false),
        };
        foreach (Light l in windows) l.enabled = false;

        // Haze that glows through the fog, wherever they are.
        Material haze = Own("Red_Haze", "Graveyard/Ground Mist");
        haze.SetColor("_Color", new Color(0.62f, 0.05f, 0.02f, 1f));
        Transform hazeAt = Child("Red Haze", area, new Vector3(-10f, 5.5f, -57f));
        var mist = hazeAt.gameObject.AddComponent<ParticleSystem>();
        mist.Stop(true, ParticleSystemStopBehavior.StopEmittingAndClear);
        ParticleSystem.MainModule m = mist.main;
        m.loop = true; m.prewarm = true; m.playOnAwake = true; m.duration = 12f;
        m.startLifetime = new ParticleSystem.MinMaxCurve(12f, 18f); m.startSize = new ParticleSystem.MinMaxCurve(11f, 17f); m.startSpeed = 0f; m.startRotation = 0f;
        m.startColor = new Color(1f, 1f, 1f, 0.11f); m.maxParticles = 60; m.simulationSpace = ParticleSystemSimulationSpace.World;
        ParticleSystem.EmissionModule emits = mist.emission; emits.rateOverTime = 2.4f;
        ParticleSystem.ShapeModule shape = mist.shape; shape.shapeType = ParticleSystemShapeType.Box; shape.scale = new Vector3(20f, 7f, 32f);
        ParticleSystem.VelocityOverLifetimeModule drift = mist.velocityOverLifetime; drift.enabled = true; drift.y = new ParticleSystem.MinMaxCurve(0.1f, 0.35f); drift.x = drift.z = new ParticleSystem.MinMaxCurve(-0.15f, 0.15f);
        ParticleSystem.ColorOverLifetimeModule fades = mist.colorOverLifetime; fades.enabled = true;
        var come = new Gradient(); come.SetKeys(new[] { new GradientColorKey(Color.white, 0f), new GradientColorKey(Color.white, 1f) }, new[] { new GradientAlphaKey(0f, 0f), new GradientAlphaKey(1f, 0.25f), new GradientAlphaKey(1f, 0.7f), new GradientAlphaKey(0f, 1f) });
        fades.color = come;
        var seen = hazeAt.GetComponent<ParticleSystemRenderer>(); seen.sharedMaterial = haze; seen.maxParticleSize = 10f; seen.shadowCastingMode = ShadowCastingMode.Off;
        hazeAt.gameObject.SetActive(false);

        // ---- the picture
        RectTransform frame = Canvas_("Film", area, 19);
        Image black = Black("Black", frame, Vector2.zero, Vector2.one, false), topBar = Black("Top Bar", frame, new Vector2(0f, 1f), Vector2.one), bottomBar = Black("Bottom Bar", frame, Vector2.zero, new Vector2(1f, 0f));
        topBar.rectTransform.pivot = new Vector2(0.5f, 1f); bottomBar.rectTransform.pivot = new Vector2(0.5f, 0f);
        topBar.rectTransform.sizeDelta = bottomBar.rectTransform.sizeDelta = Vector2.zero;
        topBar.rectTransform.anchoredPosition = bottomBar.rectTransform.anchoredPosition = Vector2.zero;
        var screen = frame.gameObject.AddComponent<CinemaScreen>();
        Set(screen, new { black, topBar = topBar.rectTransform, bottomBar = bottomBar.rectTransform });
        GameObject lidsCanvas = Object.Instantiate(Path("Scene 1 - Waking Up/Eyelids").gameObject, area);
        lidsCanvas.name = "Eyelids";
        lidsCanvas.SetActive(true);
        var lids = lidsCanvas.transform.Find("Lids").GetComponent<Graphic>();
        lids.gameObject.SetActive(false);

        const string Profile = "Assets/Settings/Dazed.asset";
        AssetDatabase.DeleteAsset(Profile);
        var profile = ScriptableObject.CreateInstance<VolumeProfile>();
        AssetDatabase.CreateAsset(profile, Profile);
        var blur = profile.Add<DepthOfField>(true);
        blur.mode.Override(DepthOfFieldMode.Gaussian); blur.gaussianStart.Override(0f); blur.gaussianEnd.Override(4f); blur.gaussianMaxRadius.Override(1.5f); blur.highQualitySampling.Override(true);
        var split = profile.Add<ChromaticAberration>(true); split.intensity.Override(0.8f);
        var edge = profile.Add<Vignette>(true); edge.intensity.Override(0.5f); edge.smoothness.Override(0.6f);
        foreach (VolumeComponent part in profile.components) { part.name = part.GetType().Name; AssetDatabase.AddObjectToAsset(part, profile); }
        EditorUtility.SetDirty(profile);
        Transform daze = Child("Dazed", area);
        var dazed = daze.gameObject.AddComponent<Volume>();
        dazed.isGlobal = true; dazed.priority = 20f; dazed.weight = 0f; dazed.sharedProfile = profile;

        // ---- sound
        AudioSource effects = Sound("Sounds", area), atHim = Sound("At Him", area, new Vector3(-37.2f, -2.8f, -11.2f), near: 5f, far: 45f), quake = Sound("Ground", area, clip: "Quake_Loop", loop: true);
        object S(string clip, float at, float volume, AudioSource from) => new { clip = Clip(clip), at, volume, from };
        float[] steps = { 38.95f, 39.55f, 40.15f, 40.7f, 41.25f, 41.8f, 42.3f };
        var sounds = new List<object>
        {
            S("Skull_Set", 1.3f, 0.6f, effects), S("Bell_Toll", 2.2f, 0.6f, effects), S("Bell_Toll", 4.2f, 0.65f, effects), S("Bell_Toll", 6.2f, 0.7f, effects), S("Bell_Toll", 8.2f, 0.8f, effects), S("Blood_Draw", 2.2f, 0.7f, effects),
            S("Plaster_Crack", 9.5f, 0.8f, effects), S("Lamp_Snuff", 12f, 0.5f, effects), S("Wall_Burst", 13.8f, 1f, effects), S("Fire_Row", 15.9f, 0.45f, effects), S("Statue_Choir", 15.3f, 0.7f, effects), S("Drip", 25.7f, 0.5f, effects), S("Devil_Wake", 30f, 0.8f, effects),
            S("Chains_Tear", 33.9f, 0.9f, effects), S("Devil_Rise", 34f, 0.7f, effects), S("Bars_Strain", 34.4f, 0.7f, effects), S("Bars_Burst", 37.4f, 1f, effects),
        };
        for (int i = 0; i < 6; i++) sounds.Add(S("Book_Fall", when[i] + 0.75f, 0.4f, effects));
        for (int i = 0; i < steps.Length; i++) sounds.Add(S("Devil_Step_" + (i % 3 + 1), steps[i], 0.8f, atHim));

        ParticleSystem[] barDust = { Dust("Dust Of The Bars", area, new Vector3(-38.7f, -2.4f, -11.2f), new Vector3(0.4f, 1.6f, 1.8f), 50, 0.9f, 4f, 0.03f, new Vector3(-0.8f, 0f, 0f), 50, "ChurchBrick") };
        Transform blow = Child("Blow On The Bars", shots, new Vector3(-38.6f, -2.9f, -11.2f), new Vector3(0f, 270f, 0f));
        FlickerLight F(string path) => room.Find(path).GetComponent<FlickerLight>();

        var release = area.gameObject.AddComponent<Release>();
        Set(release, new
        {
            sounds = sounds.OrderBy(s => (float)s.GetType().GetProperty("at").GetValue(s)).ToArray(),
            player = Player, interactor = Eyes, arms = Arms, fear = Fear, flashlight = Torch, wakesAt,
            room = new { steps = roomSteps }, waking = new { steps = wakingSteps }, cell = new { steps = cellSteps }, closeUp = new { steps = closeSteps }, rising = new { steps = risingSteps }, outside = new { steps = outsideSteps }, walk = new { steps = walkSteps },
            skull = placed, skullHands = new[] { right, left },
            floorStar = blood.Find("Star On The Floor").GetComponent<BloodSigil>(), stream = blood.Find("Stream To The Wall").GetComponent<BloodSigil>(), wallStar = blood.Find("Star On The Wall").GetComponent<BloodSigil>(),
            lamps = new[] { F("Stove Glow"), F("Bedside Candle"), F("Room Fill"), F("Desk Lamp") }, fallers, clockHands = new[] { study.Find("Study_Clock_Hand_H"), study.Find("Study_Clock_Hand_M") },
            wall = church.Find("False Wall").GetComponent<WallBurst>(),
            rows = Enumerable.Range(1, 5).Select(i => (object)new { lights = hall.Find("Candles " + i).GetComponentsInChildren<Light>(true), flames = new[] { Part(hall.gameObject, "Shrine_Flames_" + i).gameObject } }).ToArray(),
            climbing = hall.Find("Light On The Statue").GetComponent<Light>(), climbsFrom = hall.Find("Climbs From"), climbsTo = hall.Find("Climbs To"), statueEyes = Part(hall.gameObject, "Shrine_Statue_Eyes").GetComponent<Renderer>(),
            cellParts.figure, kneelsAt = cellParts.kneels, standsAt = cellParts.stands, leftOnBar, rightOnBar, tornChains = cellParts.chains, cellParts.bars, cellParts.bentFrame, cellParts.candles, flares = new[] { hall.Find("Flare Behind The Wall").GetComponent<Light>(), hall.Find("Flare Before The Wall").GetComponent<Light>() },
            barPieces = new { cellParts.pieces, blow, speed = new Vector2(3f, 7f), floorAhead = -4.2f, floorBehind = -4.2f, room = new Vector2(2.2f, 4.8f), eyes = shots.Find("Rising 38.3"), feelFloor = false },
            barDust, belowOnly = new[] { rim.gameObject, front.gameObject }, outsideOnly = new[] { moon.gameObject, path.gameObject }, churchLights = windows, fromNowOn = new[] { hazeAt.gameObject },
            screen, eyelids = lids, dazed, effects, atHim, quake, quakeVolume = 0.6f, drone = Path("Cult Basement/Drone").GetComponent<AudioSource>(),
        });
        Set(place.gameObject.AddComponent<SkullPlace>(), new { release });
        BuildCross();
        placed.gameObject.SetActive(false);
        cellParts.bentFrame.SetActive(false);
        Clear("Veg_Fern", new Vector3(-50.07f, 0.37f, -32.84f), new Vector3(-3.6f, 0f, -1.2f));
    }

    // Moves a plant that stands in the way. Once: it is only looked for where it grew.
    static void Clear(string plant, Vector3 from, Vector3 by)
    {
        foreach (Renderer r in Object.FindObjectsByType<Renderer>(FindObjectsInactive.Include).Where(r => r.name == plant && Vector3.Distance(r.bounds.center, from) < 0.6f))
        {
            r.transform.position += by;
            Log(plant + " moved to " + r.transform.position);
        }
    }

    static void BuildHunt()
    {
        Transform area = Fresh("The Hunt", Root), eyes = Eyes.transform;
        HoodedFigure figure = Hooded("The Figure That Hunts", area, new Vector3(-36f, 0f, -43f), 0f);
        figure.gameObject.SetActive(false);
        Transform over = Fresh("Palm Over The Eyes", eyes), under = Fresh("Palm Out Of View", eyes);
        over.localPosition = new Vector3(-0.005f, -0.085f, 0.15f);
        under.localPosition = new Vector3(0.08f, -0.62f, 0.24f);
        under.localRotation = Quaternion.Euler(38f, 0f, -8f);
        Transform old = eyes.Find("Devil's Palm");
        if (old != null) Object.DestroyImmediate(old.gameObject);
        GameObject palm = Loose("Devil_Palm", "Devil_Palm", eyes, "Devil's Palm");
        palm.transform.localPosition = under.localPosition; palm.transform.localRotation = under.localRotation;
        NoShadow(palm);
        palm.SetActive(false);

        Transform waits = Child("Where He May Wait", area);
        var spots = new[] { new Vector3(-36f, 0f, -43f), new Vector3(-33f, 0f, -31f), new Vector3(14f, 0f, -46f), new Vector3(15f, 0f, -35f), new Vector3(-34f, 0f, -57f) };
        var church = Child("Church And What Is Under It", area, new Vector3(-10f, 0f, -68f), size: new Vector3(14f, 16f, 46f));
        FlickerLight[] lamps = Object.FindObjectsByType<FlickerLight>(FindObjectsInactive.Include).Where(f => f.gameObject.scene.IsValid() && f.transform.position.y > -1f && !f.transform.root.name.StartsWith("Scene ") && f.transform.root.name != "Mortuary").ToArray();
        Log("lamps that gutter: " + lamps.Length);
        Set(area.gameObject.AddComponent<Hunt>(), new
        {
            figure, goneByThen = new[] { Path(RootName + "/At The Grave/Digging").gameObject }, escape = The<Escape>(), gate = Path("Scene 9 - The Escape/Starts Here"),
            player = Player, interactor = Eyes, arms = Arms, fear = Fear, torch = Torch.GetComponent<Light>(),
            church, waitsAt = spots.Select((p, i) => Child("Waits " + (i + 1), waits, p)).ToArray(), entersAt = Child("Comes In Here", area, new Vector3(-10f, 0f, -43.5f)),
            lamps, palm = palm.GetComponent<SkinnedMeshRenderer>(), palmBelow = under, palmOver = over, grab = Clip("Catch_Grab"),
            drone = Sound("Drone", area, clip: "Devil_Drone", loop: true, near: 5f, far: 45f), chains = Sound("Chains", area, clip: "Chains_Drag", loop: true, near: 3f, far: 26f), near = Sound("Near", area, clip: "Devil_Near", loop: true), effects = Sound("Effects", area),
            droneVolume = 0.6f, chainsVolume = 0.45f, nearVolume = 0.5f,
        });
    }

    static void BuildDeath()
    {
        Transform canvas = Fresh("Death Screen", null);
        if (canvas != null) Object.DestroyImmediate(canvas.gameObject);
        RectTransform root = Canvas_("Death Screen", null, 110, true), screen = Panel("Screen", root, Vector2.zero, Vector2.one);
        Image black = Black("Black", screen, Vector2.zero, Vector2.one);
        black.raycastTarget = true; // nothing behind it can be clicked
        RectTransform wordsAt = Panel("Words", screen, Vector2.zero, Vector2.one), buttonsAt = Panel("Buttons", screen, Vector2.zero, Vector2.one);
        var words = wordsAt.gameObject.AddComponent<CanvasGroup>();
        words.blocksRaycasts = false;
        var buttons = buttonsAt.gameObject.AddComponent<CanvasGroup>();
        Transform menu = Path("Pause Menu/Screen/Pause Page");
        Text Line(string name, string says, float y, int size, string from, Color colour)
        {
            RectTransform r = Panel(name, wordsAt, new Vector2(0.5f, 0.5f), new Vector2(0.5f, 0.5f));
            r.sizeDelta = new Vector2(1500f, size * 1.6f);
            r.anchoredPosition = new Vector2(0f, y);
            var text = r.gameObject.AddComponent<Text>();
            text.text = says; text.font = menu.Find(from).GetComponent<Text>().font; text.fontSize = size; text.color = colour;
            text.alignment = TextAnchor.MiddleCenter; text.raycastTarget = false;
            return text;
        }
        Text title = Line("Title", "You died", 130f, 150, "Heading", new Color(0.56f, 0.07f, 0.05f)), line = Line("Line", "One man, no papers. Drawer 4.", -10f, 44, "Resume/Label", new Color(0.87f, 0.82f, 0.72f));
        Button Copy(string name, string says, float y)
        {
            GameObject g = Object.Instantiate(menu.Find("Resume").gameObject, buttonsAt);
            g.name = name;
            var r = (RectTransform)g.transform;
            r.anchorMin = r.anchorMax = new Vector2(0.5f, 0.5f); r.pivot = new Vector2(0.5f, 0.5f);
            r.anchoredPosition = new Vector2(0f, y);
            var label = g.transform.Find("Label").GetComponent<Text>();
            label.text = says; label.alignment = TextAnchor.MiddleCenter;
            var button = g.GetComponent<Button>();
            button.onClick = new Button.ButtonClickedEvent();
            return button;
        }
        Button again = Copy("Try again", "Try again", -220f), leave = Copy("Main menu", "Main menu", -306f);
        AudioSource sounds = Sound("Sounds", root);
        Set(root.gameObject.AddComponent<DeathScreen>(), new { screen = screen.gameObject, black, title, line, ink = Asset<Material>("Assets/UI/Ink.mat"), words, buttons, tryAgain = again, toMenu = leave, sounds, tone = Clip("Death_Tone"), volume = 0.6f });
        screen.gameObject.SetActive(false);
    }

    const string Been = "Been in: Caretaker's Room";

    static void BuildStory()
    {
        StoryKeeper keeper = The<StoryKeeper>();
        var so = new SerializedObject(keeper);
        SerializedProperty objectives = so.FindProperty("objectives"), details = so.FindProperty("details"), steps = so.FindProperty("steps");
        objectives.GetArrayElementAtIndex((int)Chapter.Offering - 1).stringValue = "Look behind the altar";
        objectives.GetArrayElementAtIndex((int)Chapter.DevilsGrave - 1).stringValue = "Find something to dig with";
        objectives.GetArrayElementAtIndex((int)Chapter.Release - 1).stringValue = "Escape the graveyard";
        while (details.arraySize < (int)Chapter.DevilsGrave) { details.arraySize++; details.GetArrayElementAtIndex(details.arraySize - 1).stringValue = ""; }
        details.GetArrayElementAtIndex((int)Chapter.DevilsGrave - 1).stringValue = "The storage room beside the church keeps its tools near the front";
        void Step(Chapter chapter, string objective, string detail, params string[] after)
        {
            int i = steps.arraySize++;
            SerializedProperty step = steps.GetArrayElementAtIndex(i);
            step.FindPropertyRelative("chapter").enumValueFlag = (int)chapter;
            Put(step.FindPropertyRelative("after"), after);
            step.FindPropertyRelative("objective").stringValue = objective;
            step.FindPropertyRelative("detail").stringValue = detail;
        }
        // Those of these chapters are written again; the others stay as they are.
        for (int i = steps.arraySize - 1; i >= 0; i--)
            if (steps.GetArrayElementAtIndex(i).FindPropertyRelative("chapter").enumValueFlag >= (int)Chapter.Offering)
                steps.DeleteArrayElementAtIndex(i);
        Step(Chapter.Offering, "Search the room", "", Been);
        Step(Chapter.Offering, "See what is in the drawer", "", Been, "Unlocked: Grave Map");
        Step(Chapter.DevilsGrave, "Dig up the grave of no one", "In the wood to the west, under the dead tree", "Taken: Shovel");
        Step(Chapter.DevilsGrave, "Go down and find the skull", "", "Taken: Shovel", "Dug: The Devil's Grave");
        Step(Chapter.DevilsGrave, "Bring the skull to the church", "To the middle of the caretaker's room", "Taken: Shovel", "Dug: The Devil's Grave", "Taken: Devil's Skull");
        so.ApplyModifiedPropertiesWithoutUndo();
        EditorUtility.SetDirty(keeper);
    }

    /// <summary>Small stars on the way from the church to the gate. After the devil's ways have been worked out, as they follow the player's.</summary>
    public static string BuildStars()
    {
        Transform area = Fresh("Stars On The Way Out", Root);
        var hunt = The<Hunt>();
        var ways = new SerializedObject(hunt).FindProperty("ways").objectReferenceValue as UnityEngine.AI.NavMeshData;
        if (ways == null) { Log("no ways yet"); return Flush(); }
        UnityEngine.AI.NavMeshDataInstance there = UnityEngine.AI.NavMesh.AddNavMeshData(ways);
        var path = new UnityEngine.AI.NavMeshPath();
        UnityEngine.AI.NavMesh.CalculatePath(new Vector3(-10f, 0.1f, -42.5f), new Vector3(0f, 0.1f, 22f), UnityEngine.AI.NavMesh.AllAreas, path);
        Vector3[] corners = path.corners; // gone once the ways are
        there.Remove();
        float walked = 0f, next = 5f;
        int count = 0;
        for (int i = 1; i < corners.Length; i++)
        {
            float leg = Vector3.Distance(corners[i - 1], corners[i]);
            for (; walked + leg >= next; next += 9f)
            {
                Vector3 at = Vector3.Lerp(corners[i - 1], corners[i], (next - walked) / leg);
                if (!Physics.Raycast(at + Vector3.up * 1.2f, Vector3.down, out RaycastHit ground, 3f, ~0, QueryTriggerInteraction.Ignore) || ground.normal.y < 0.97f)
                    continue;
                Vector3 ahead = Vector3.ProjectOnPlane(corners[i] - corners[i - 1], ground.normal).normalized;
                GameObject star = Quad("Star " + ++count, area, ground.point + ground.normal * 0.03f, Quaternion.LookRotation(-ground.normal, ahead) * Quaternion.Euler(0f, 0f, 17f * count), new Vector2(1.6f, 1.6f), "Sigil_Small");
                Set(star.AddComponent<BloodSigil>(), new { drawsItself = true, from = Chapter.Release, range = 9f, drawTime = 2.6f, burning = 1.2f });
                Log($"star {count} at {star.transform.position:F2} on {ground.collider.name}");
            }
            walked += leg;
        }
        Mat("Sigil_Small").SetColor("_GlowColor", new Color(1.3f, 0.03f, 0.008f));
        Log($"path {path.status}, {walked:F0} m, {corners.Length} corners");
        EditorSceneManager.MarkSceneDirty(EditorSceneManager.GetActiveScene());
        return Flush();
    }

    /// <summary>All of it, in order.</summary>
    public static string BuildAll() => BuildChurch() + BuildGrave() + BuildDevil();

    /// <summary>The chalk cross where the skull goes. Under the blood, which is drawn at 2990.</summary>
    public static string BuildCross()
    {
        const string Folder = "Assets/Models/Graveyard/Materials/", Path_ = Folder + "Mark_ChalkX.mat";
        if (AssetDatabase.LoadAssetAtPath<Material>(Path_) == null) AssetDatabase.CopyAsset(Folder + "Mark_Tally.mat", Path_);
        var chalk = AssetDatabase.LoadAssetAtPath<Material>(Path_);
        var picture = AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/Models/Graveyard/Textures/Mark_ChalkX.png");
        chalk.SetTexture("_BaseMap", picture); chalk.SetTexture("_MainTex", picture); chalk.SetTexture("_BumpMap", null);
        chalk.SetFloat("_QueueOffset", -20f); chalk.renderQueue = 2980;
        EditorUtility.SetDirty(chalk);
        var place = The<SkullPlace>();
        Transform old = place.transform.parent.Find("Chalk Cross");
        if (old != null) Object.DestroyImmediate(old.gameObject);
        GameObject cross = Quad("Chalk Cross", place.transform.parent, new Vector3(-10f, -4.392f, -74.6f), Quaternion.Euler(90f, 171f, 0f), new Vector2(0.72f, 0.72f), "Mark_ChalkX");
        cross.SetActive(false);
        Set(place, new { cross });
        EditorSceneManager.MarkSceneDirty(EditorSceneManager.GetActiveScene());
        return "cross " + cross.transform.position + ", picture " + (picture != null) + ", queue " + chalk.renderQueue;
    }
}
