// TEMPORARY: plays scene 8 by itself with a virtual gamepad, takes pictures of the screen and writes down what happens. Deleted when the scene is done.
using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text;
using UnityEditor;
using UnityEngine;
using UnityEngine.AI;
using UnityEngine.InputSystem;
using UnityEngine.InputSystem.LowLevel;
using UnityEngine.UI;
using Object = UnityEngine.Object;

[InitializeOnLoad]
public static class Scene8Driver
{
    const string Key_ = "Scene8Driver", Queue_ = "Scene8DriverQueue", Played_ = "Scene8DriverPlayed", Folder = "/private/tmp/claude-501/s/367839705895/scratchpad/play/";
    static readonly Stack<IEnumerator> running = new Stack<IEnumerator>();
    static StringBuilder log;
    static string part;
    static Gamepad pad;
    static GamepadState state;
    static InputSettings.BackgroundBehavior behaviour;
    static NavMeshDataInstance ways;
    static int lastFrame, errors;
    static double began;

    static FirstPersonController player;
    static PlayerInteractor interactor;
    static StoryKeeper keeper;

    static Scene8Driver()
    {
        EditorApplication.playModeStateChanged += Changed;
        EditorApplication.update += Step;
    }

    /// <summary>Plays these parts one after another. queue.done is written when all are over.</summary>
    public static void RunAll(params string[] parts)
    {
        File.Delete(Folder + "queue.done");
        SessionState.SetString(Queue_, string.Join(",", parts.Skip(1)));
        Run(parts[0]);
    }

    static void Next()
    {
        string[] left = SessionState.GetString(Queue_, "").Split(new[] { ',' }, StringSplitOptions.RemoveEmptyEntries);
        if (left.Length == 0)
        {
            if (Directory.Exists(Folder)) File.WriteAllText(Folder + "queue.done", "all over");
            return;
        }
        SessionState.SetString(Queue_, string.Join(",", left.Skip(1)));
        Run(left[0]);
    }

    public static void Run(string which)
    {
        SessionState.SetString(Key_, which);
        string start = which.Split('-')[0];
        EditorApplication.ExecuteMenuItem("Unholy Grave/Play the devil's skull from " + (start switch { "church" => "the church", "room" => "the hidden room", "store" => "the shovel", "grave" => "the grave", "down" => "the way down", "skull" => "the skull", _ => "the hunt" }));
    }

    static void Changed(PlayModeStateChange change)
    {
        if (change == PlayModeStateChange.EnteredPlayMode && SessionState.GetString(Key_, "") != "")
            Begin();
        else if (change == PlayModeStateChange.ExitingPlayMode && log != null)
            End("play mode ended");
    }

    static bool ownPictures;

    // ---- macOS slows down programs in the background, down to ten pictures a second. Not while this plays.
    [System.Runtime.InteropServices.DllImport("/usr/lib/libobjc.dylib")] static extern IntPtr objc_getClass(string name);
    [System.Runtime.InteropServices.DllImport("/usr/lib/libobjc.dylib")] static extern IntPtr sel_registerName(string name);
    [System.Runtime.InteropServices.DllImport("/usr/lib/libobjc.dylib", EntryPoint = "objc_msgSend")] static extern IntPtr Ask(IntPtr who, IntPtr what);
    [System.Runtime.InteropServices.DllImport("/usr/lib/libobjc.dylib", EntryPoint = "objc_msgSend")] static extern IntPtr Ask(IntPtr who, IntPtr what, string text);
    [System.Runtime.InteropServices.DllImport("/usr/lib/libobjc.dylib", EntryPoint = "objc_msgSend")] static extern IntPtr Ask(IntPtr who, IntPtr what, IntPtr thing);
    [System.Runtime.InteropServices.DllImport("/usr/lib/libobjc.dylib", EntryPoint = "objc_msgSend")] static extern IntPtr Ask(IntPtr who, IntPtr what, ulong options, IntPtr reason);
    static IntPtr activity;
    static int framesAt; static double fpsAt; static float slowest;

    static void StayAwake(bool on)
    {
        IntPtr process = Ask(objc_getClass("NSProcessInfo"), sel_registerName("processInfo"));
        if (on && activity == IntPtr.Zero)
        {
            IntPtr reason = Ask(objc_getClass("NSString"), sel_registerName("stringWithUTF8String:"), "Playing a test");
            activity = Ask(Ask(process, sel_registerName("beginActivityWithOptions:reason:"), 0xFF00EFFFFFUL, reason), sel_registerName("retain"));
        }
        else if (!on && activity != IntPtr.Zero)
        {
            Ask(process, sel_registerName("endActivity:"), activity);
            Ask(activity, sel_registerName("release"));
            activity = IntPtr.Zero;
        }
    }

    static void Begin()
    {
        part = SessionState.GetString(Key_, "");
        SessionState.EraseString(Key_);
        SessionState.SetBool(Played_, true);
        ownPictures = false;
        EditorApplication.ExecuteMenuItem("Window/General/Game"); // behind another tab it draws nothing
        Directory.CreateDirectory(Folder);
        foreach (string old in Directory.GetFiles(Folder, part + "_*")) File.Delete(old);
        File.Delete(Folder + part + ".done");
        log = new StringBuilder();
        errors = 0;
        began = EditorApplication.timeSinceStartup;
        Application.runInBackground = true;
        StayAwake(true);
        framesAt = Time.frameCount; fpsAt = began; slowest = 0f;
        behaviour = InputSystem.settings.backgroundBehavior;
        InputSystem.settings.backgroundBehavior = InputSettings.BackgroundBehavior.IgnoreFocus;
        pad = InputSystem.AddDevice<Gamepad>("Driver");
        state = new GamepadState();
        Application.logMessageReceived += Hear;
        Find();
        var data = AssetDatabase.LoadAssetAtPath<NavMeshData>("Assets/Story/Hunt Ways.asset");
        if (data != null) ways = NavMesh.AddNavMeshData(data);
        running.Clear();
        running.Push(Play(part));
    }

    static void Find()
    {
        player = Object.FindAnyObjectByType<FirstPersonController>();
        interactor = Object.FindAnyObjectByType<PlayerInteractor>();
        keeper = Object.FindAnyObjectByType<StoryKeeper>();
    }

    static void Hear(string message, string stack, LogType type)
    {
        if (type == LogType.Log) return;
        if (type != LogType.Warning) errors++;
        Say(type + ": " + message + (type == LogType.Warning ? "" : "\n" + string.Join("\n", stack.Split('\n').Take(5))));
    }

    static void End(string why)
    {
        Say($"END ({why}), {errors} errors, {EditorApplication.timeSinceStartup - began:F0} s, {(Time.frameCount - framesAt) / (EditorApplication.timeSinceStartup - fpsAt):F0} pictures a second, slowest {slowest:F3} s");
        StayAwake(false);
        File.WriteAllText(Folder + part + ".done", log.ToString());
        log = null;
        running.Clear();
        Application.logMessageReceived -= Hear;
        Time.timeScale = 1f;
        InputSystem.settings.backgroundBehavior = behaviour;
        if (pad != null) InputSystem.RemoveDevice(pad);
        pad = null;
        if (ways.valid) ways.Remove();
    }

    static void Step()
    {
        if (!EditorApplication.isPlayingOrWillChangePlaymode && !EditorApplication.isCompiling && SessionState.GetBool(Played_, false))
        {
            SessionState.SetBool(Played_, false);
            Next();
            return;
        }
        if (log == null || !Application.isPlaying || Time.frameCount == lastFrame) return;
        lastFrame = Time.frameCount;
        if (Time.frameCount - framesAt > 20) slowest = Mathf.Max(slowest, Time.unscaledDeltaTime);
        if (EditorApplication.timeSinceStartup - began > 170) { End("too long"); EditorApplication.ExitPlaymode(); return; }
        try
        {
            while (running.Count > 0)
            {
                IEnumerator now = running.Peek();
                if (!now.MoveNext()) { running.Pop(); continue; }
                if (now.Current is IEnumerator inner) { running.Push(inner); continue; }
                return;
            }
        }
        catch (Exception e) { Say("DRIVER " + e); }
        End("done");
        EditorApplication.ExitPlaymode();
    }

    // ---- what it can do

    static void Say(string what) => log?.AppendLine($"[{Time.time,6:F2}] {what}");
    static void Send() => InputSystem.QueueStateEvent(pad, state);
    static IEnumerator Seconds(float s) { float until = Time.time + s; while (Time.time < until) yield return null; }
    static IEnumerator Until(string what, Func<bool> yes, float most)
    {
        float from = Time.time;
        while (!yes() && Time.time - from < most) yield return null;
        Say(yes() ? $"{what}: after {Time.time - from:F2} s" : $"FAILED {what}: not after {most} s");
    }
    static IEnumerator Press(GamepadButton button, float hold = 0.08f)
    {
        state = state.WithButton(button); Send();
        yield return Seconds(hold);
        yield return null;
        state = state.WithButton(button, false); Send();
        yield return null; yield return null;
    }
    static IEnumerator Push(Vector2 way)
    {
        state.leftStick = way; Send();
        yield return Seconds(0.07f);
        yield return null;
        state.leftStick = Vector2.zero; Send();
        yield return Seconds(0.05f);
        yield return null;
    }
    static IEnumerator Shot(string name)
    {
        string file = Folder + part + "_" + name + ".png";
        if (!ownPictures)
        {
            ScreenCapture.CaptureScreenshot(file);
            for (int i = 0; i < 12 && !File.Exists(file); i++) yield return null;
            if (File.Exists(file)) yield break;
            ownPictures = true;
            Say("the Game view gives no pictures; taking my own");
        }
        Own(file);
        yield return null;
    }

    // What the camera on top sees, with the interface laid over it.
    static void Own(string file)
    {
        Camera eye = Camera.allCameras.Where(c => c.targetTexture == null).OrderBy(c => c.depth).LastOrDefault();
        if (eye == null) { Say("no camera for " + file); return; }
        var canvases = Object.FindObjectsByType<Canvas>().Where(c => c.isRootCanvas && c.renderMode == RenderMode.ScreenSpaceOverlay && c.isActiveAndEnabled).ToArray();
        var target = new RenderTexture(960, 540, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB);
        RenderTexture active = RenderTexture.active;
        eye.targetTexture = target;
        foreach (Canvas c in canvases) { c.renderMode = RenderMode.ScreenSpaceCamera; c.worldCamera = eye; c.planeDistance = eye.nearClipPlane + 0.01f; }
        Canvas.ForceUpdateCanvases();
        eye.Render();
        foreach (Canvas c in canvases) { c.renderMode = RenderMode.ScreenSpaceOverlay; c.worldCamera = null; }
        eye.targetTexture = null;
        RenderTexture.active = target;
        var picture = new Texture2D(target.width, target.height, TextureFormat.RGB24, false);
        picture.ReadPixels(new Rect(0, 0, target.width, target.height), 0, 0);
        RenderTexture.active = active;
        File.WriteAllBytes(file, picture.EncodeToPNG());
        Object.Destroy(picture);
        target.Release();
        Object.Destroy(target);
    }
    static void Where(string what) => Say($"{what}: {Story.Chapter}, at {player.transform.position:F2} facing {player.transform.eulerAngles.y:F0}, blocked {player.InputBlocked}, told \"{keeper.Objective}\" / \"{keeper.Detail}\", target {(interactor.Target ? interactor.Target.name + " '" + interactor.Target.Prompt + "'" : "none")}");

    static IEnumerator Walk(Vector3 to, float near = 0.6f, bool sprint = false, float most = 60f, Action each = null)
    {
        float from = Time.time;
        var path = new NavMeshPath();
        Vector3 feet = player.transform.position;
        if (NavMesh.SamplePosition(feet, out NavMeshHit a, 2f, NavMesh.AllAreas) && NavMesh.SamplePosition(to, out NavMeshHit b, 2f, NavMesh.AllAreas))
            NavMesh.CalculatePath(a.position, b.position, NavMesh.AllAreas, path);
        Vector3[] corners = path.corners.Length > 1 ? path.corners.Concat(new[] { to }).ToArray() : new[] { feet, to };
        int next = 1;
        Vector3 stuckAt = feet; float stuckSince = Time.time;
        while (next < corners.Length && Time.time - from < most)
        {
            feet = player.transform.position;
            Vector3 way = Vector3.ProjectOnPlane(corners[next] - feet, Vector3.up);
            if (way.magnitude < (next == corners.Length - 1 ? near : 0.35f)) { next++; continue; }
            Vector3 eyes = interactor.transform.position;
            player.TurnTowards(new Vector3(corners[next].x, eyes.y - 0.15f, corners[next].z), 540f * Time.deltaTime);
            float off = Vector3.Angle(player.transform.forward, way);
            state.leftStick = off < 50f ? Vector2.up : Vector2.zero;
            state = state.WithButton(GamepadButton.LeftStick, sprint); Send();
            if (Vector3.Distance(feet, stuckAt) > 0.4f) { stuckAt = feet; stuckSince = Time.time; }
            else if (Time.time - stuckSince > 0.5f && Time.time - stuckSince < 0.56f)
            {
                var body = player.GetComponent<CharacterController>();
                Say($"   slow: feet {feet:F3}, way {way:F2}, off {off:F1}, stick {InputSystem.actions.FindAction("Player/Move").ReadValue<Vector2>()}, sprint {InputSystem.actions.FindAction("Player/Sprint").IsPressed()}, speed {body.velocity:F2}, hits {body.collisionFlags}, grounded {body.isGrounded}, dt {Time.deltaTime:F4}, scale {Time.timeScale}, on {player.enabled} {body.enabled}, blocked {player.InputBlocked}");
                Say("   corners " + string.Join(" ", corners.Select(c => c.ToString("F2"))));
            }
            else if (Time.time - stuckSince > 3f && !player.InputBlocked) { Say($"STUCK at {feet:F2} on the way to {corners[next]:F2}"); break; }
            each?.Invoke();
            yield return null;
        }
        state = new GamepadState(); Send();
        yield return null;
        Say($"walked to {player.transform.position:F2} in {Time.time - from:F1} s");
    }

    static IEnumerator Use(Interactable thing, Vector3? aim = null, float most = 4f)
    {
        float from = Time.time;
        while (interactor.Target != thing && Time.time - from < most)
        {
            var solid = thing.GetComponentInChildren<Collider>();
            player.TurnTowards(aim ?? (solid != null ? solid.bounds.center : thing.transform.position), 360f * Time.deltaTime);
            yield return null;
        }
        yield return Seconds(0.25f);
        Say(interactor.Target == thing ? $"points at {thing.name}: '{thing.Prompt}'" : $"FAILED to point at {thing.name}; target {(interactor.Target ? interactor.Target.name : "none")}, {Vector3.Distance(interactor.transform.position, thing.transform.position):F2} m away");
        yield return Shot("points_" + thing.name.Replace(' ', '_').Replace("'", ""));
        yield return Press(GamepadButton.North);
    }

    // ---- the parts

    static IEnumerator Play(string which)
    {
        yield return null; yield return null;
        Where("start");
        switch (which)
        {
            case "church": yield return Church(); break;
            case "room": yield return Room(); break;
            case "store": yield return Store(); break;
            case "grave": yield return Grave(); break;
            case "down": yield return Down(); break;
            case "skull": yield return Skull(); break;
            case "hunt-run": yield return HuntRun(); break;
            case "hunt-caught": yield return HuntCaught(); break;
        }
        Where("end");
    }

    static IEnumerator Church()
    {
        for (int i = 0; i < 7; i++) { yield return Shot("open_" + i); yield return Seconds(1.25f); }
        yield return Until("chapter 6", () => Story.Chapter == Chapter.Offering, 8f);
        yield return Until("control back", () => !player.InputBlocked, 6f);
        Where("open");
        yield return Walk(new Vector3(-10f, -4.3f, -73.4f));
        yield return Seconds(0.5f);
        Where("in the room");
        yield return Shot("room");
    }

    static IEnumerator Room()
    {
        yield return Seconds(0.5f);
        yield return Shot("room");
        var register = Object.FindObjectsByType<Readable>().First(r => r.name == "Caretaker's Register");
        yield return Walk(new Vector3(-7.4f, -4.4f, -76.2f), 0.3f);
        yield return Use(register);
        yield return Seconds(0.7f);
        Say("reading " + BookReader.IsOpen);
        yield return Shot("register");
        BookReader.Close();
        yield return Seconds(0.6f);
        var drawer = Object.FindObjectsByType<Openable>().First(o => o.name == "Drawer_Study_1");
        yield return Use(drawer);
        yield return Seconds(0.5f);
        Say("locked drawer: open " + drawer.IsOpen + ", says " + drawer.Prompt);

        var map = Object.FindAnyObjectByType<PinMap>();
        yield return Walk(new Vector3(-10f, -4.4f, -75.9f), 0.25f);
        yield return Use(map);
        yield return Seconds(2f);
        yield return Shot("map_0");
        var so = new SerializedObject(map);
        SerializedProperty holes = so.FindProperty("holes"), pins = so.FindProperty("pins");
        Vector2 At(int hole) => holes.GetArrayElementAtIndex(hole).FindPropertyRelative("at").vector2Value;
        var size = so.FindProperty("size").vector2Value;
        Light glow = (Light)so.FindProperty("glow").objectReferenceValue;
        int Chosen() { Vector3 p = map.transform.InverseTransformPoint(glow.transform.position); var at = new Vector2(0.5f - p.x / size.x, 0.5f + p.y / size.y); return Enumerable.Range(0, holes.arraySize).OrderBy(h => Vector2.Distance(At(h), at)).First(); }
        for (int pin = 0; pin < 5; pin++)
        {
            int goal = pins.GetArrayElementAtIndex(pin).FindPropertyRelative("hole").intValue;
            if (pin == 0) { yield return Press(GamepadButton.North); yield return Seconds(1.6f); yield return Shot("map_wrong"); }
            var been = new Dictionary<int, int>();
            for (int i = 0; i < 26 && Chosen() != goal; i++)
            {
                int now = Chosen(); been[now] = been.TryGetValue(now, out int n) ? n + 1 : 1;
                Vector2 way = At(goal) - At(now); way.x *= size.x; way.y *= size.y;
                bool across = Mathf.Abs(way.x) > Mathf.Abs(way.y);
                if (been[now] % 2 == 0) across = !across;
                yield return Push(across ? new Vector2(Mathf.Sign(way.x), 0f) : new Vector2(0f, Mathf.Sign(way.y)));
                yield return Seconds(0.3f);
            }
            Say($"pin {pin}: wants hole {goal}, stands at {Chosen()}");
            if (pin == 2) yield return Shot("map_pin");
            yield return Press(GamepadButton.North);
            yield return Seconds(1.5f);
        }
        yield return Seconds(1.2f);
        yield return Shot("map_star");
        yield return Until("map solved", () => Story.Has("Unlocked: Grave Map"), 9f);
        yield return Until("drawer open", () => drawer.IsOpen && !drawer.IsMoving, 4f);
        Where("solved");
        yield return Walk(new Vector3(-7.3f, -4.4f, -75.7f), 0.3f);
        var page = Object.FindObjectsByType<TornPage>().First(p => p.name.Contains("Devil"));
        yield return Use(page);
        yield return Seconds(1f);
        yield return Shot("note");
        Say("reading " + BookReader.IsOpen);
        BookReader.Close();
        yield return Seconds(1f);
        Where("has the note");
    }

    static IEnumerator Store()
    {
        yield return Seconds(0.5f);
        yield return Shot("store");
        var shovel = Object.FindAnyObjectByType<Shovel>();
        yield return Walk(new Vector3(-22.2f, 0.1f, -53.7f), 0.3f);
        yield return Use(shovel);
        yield return Seconds(1.5f);
        yield return Shot("held");
        Where("has the shovel");
        yield return Walk(new Vector3(-28f, 0.1f, -55f), 0.5f);
        yield return Shot("held_walking");
    }

    static IEnumerator Grave()
    {
        yield return Seconds(1f);
        yield return Shot("grave");
        var dig = Object.FindAnyObjectByType<DigSite>();
        yield return Walk(new Vector3(-49.2f, 0f, -29.6f), 0.25f);
        yield return Use(dig, new Vector3(-49.2f, 0.2f, -28f));
        yield return Seconds(1.2f);
        yield return Shot("ready");
        for (int i = 0; i < 16 && !Story.Has("Dug: The Devil's Grave"); i++)
        {
            yield return Press(GamepadButton.North, 0.05f);
            yield return Seconds(0.45f); if (i % 3 == 0) yield return Shot("bite_" + i + "a");
            yield return Seconds(0.45f); if (i % 3 == 0) yield return Shot("bite_" + i + "b");
            yield return Seconds(0.9f);
        }
        yield return Until("dug", () => Story.Has("Dug: The Devil's Grave"), 6f);
        for (int i = 0; i < 4; i++) { yield return Shot("falls_" + i); yield return Seconds(0.8f); }
        yield return Until("control back", () => !player.InputBlocked, 8f);
        yield return Seconds(0.5f);
        yield return Shot("dug");
        Where("dug");
        yield return Walk(new Vector3(-49.2f, -2.3f, -25.9f), 0.3f);
        yield return Shot("down");
    }

    static IEnumerator Down()
    {
        yield return Seconds(0.5f);
        yield return Walk(new Vector3(-41.4f, -4.2f, -11.2f), 0.4f);
        yield return Shot("basement");
        player.TurnTowards(new Vector3(-37.3f, -3f, -11.2f), 360f); yield return Seconds(0.4f);
        yield return Shot("cell");
        var skull = Object.FindObjectsByType<PickUp>().First(p => p.name == "Devil's Skull");
        yield return Walk(new Vector3(-41.4f, -4.2f, -10.7f), 0.2f);
        yield return Use(skull);
        for (int i = 0; i < 9; i++)
        {
            if (i == 1) { for (int k = 0; k < 10; k++) { player.TurnTowards(new Vector3(-38.6f, -2.8f, -11.2f), 40f); yield return null; } }
            yield return Shot("scare_" + i); yield return Seconds(i < 4 ? 0.3f : 0.9f);
        }
        Where("has the skull");
        yield return Walk(new Vector3(-49.2f, 0f, -30.5f), 0.5f);
        Where("up again");
        yield return Shot("up");
    }

    static IEnumerator Skull()
    {
        yield return Seconds(1f);
        yield return Shot("carry");
        var place = Object.FindAnyObjectByType<SkullPlace>();
        yield return Use(place);
        var release = Object.FindAnyObjectByType<Release>();
        yield return Until("release began", () => release.IsPlaying, 2f);
        foreach (float at in new[] { 0.6f, 1.3f, 5f, 9f, 11f, 13.5f, 13.95f, 14.2f, 15.5f, 18f, 21f, 24.7f, 29f, 32.5f, 36.8f, 37.6f, 38.2f, 40.2f, 41.2f, 42.3f, 43.7f, 44.6f })
        {
            while (release.IsPlaying && release.Now < at) yield return null;
            yield return Shot("rel_" + at.ToString("00.0").Replace('.', '_'));
        }
        yield return Until("release over", () => !release.IsPlaying, 6f);
        yield return Seconds(1f);
        yield return Shot("after");
        Where("after");
    }

    static Transform Devil() => Object.FindObjectsByType<HoodedFigure>(FindObjectsInactive.Include).First(f => f.name.Contains("Hunts")).transform;

    // What goes on in him.
    static string Mind()
    {
        var hunt = Object.FindAnyObjectByType<Hunt>();
        string all = "";
        foreach (string name in new[] { "state", "at", "shown", "pace", "found", "whole", "cornerCount", "nextCorner", "trailUntil", "noNearerFor", "since", "spares" })
            all += name + " " + typeof(Hunt).GetField(name, System.Reflection.BindingFlags.Instance | System.Reflection.BindingFlags.NonPublic).GetValue(hunt) + ", ";
        return "   " + all;
    }

    static IEnumerator HuntRun()
    {
        Transform devil = Devil();
        var escape = Object.FindAnyObjectByType<Escape>();
        float next = Time.time; int shots = 0;
        yield return Shot("start");
        yield return Walk(new Vector3(-0.3f, 0.1f, 23f), 1.5f, true, 60f, () =>
        {
            if (Time.time < next) return;
            next = Time.time + 1f;
            bool on = devil.gameObject.activeInHierarchy;
            Say($"player {player.transform.position:F1}, devil {(on ? devil.position.ToString("F1") + " " + Vector3.Distance(devil.position, player.transform.position).ToString("F1") + " m" : "not there")}, hold {StoryKeeper.Hold}");
            string file = Folder + part + "_run_" + (shots++).ToString("00") + ".png";
            if (ownPictures) Own(file); else ScreenCapture.CaptureScreenshot(file);
        });
        yield return Until("escape began", () => escape.HasStarted, 4f);
        yield return Seconds(3f);
        Say("devil still there: " + devil.gameObject.activeInHierarchy);
        yield return Shot("gate");
    }

    static IEnumerator HuntCaught()
    {
        Transform devil = Devil();
        yield return Walk(new Vector3(-10f, 0.1f, -41f), 0.5f, true, 30f);
        yield return Until("he shows himself", () => devil.gameObject.activeInHierarchy, 6f);
        Say($"devil at {devil.position:F1}, {Vector3.Distance(devil.position, player.transform.position):F1} m");
        float from = Time.time;
        while (!DeathScreen.IsOpen && Time.time - from < 40f)
        {
            if (!player.InputBlocked) player.TurnTowards(devil.position + Vector3.up * 1.9f, 200f * Time.deltaTime);
            float often = devil.gameObject.activeInHierarchy && Vector3.Distance(devil.position, player.transform.position) < 12f ? 3f : 0.4f;
            if ((int)((Time.time - from) * often) != (int)((Time.time - from - Time.deltaTime) * often)) { Say(Mind()); Say($"devil {Vector3.Distance(devil.position, player.transform.position):F1} m, blocked {player.InputBlocked}"); yield return Shot("come_" + (Time.time - from).ToString("00.0").Replace('.', '_')); }
            yield return null;
        }
        Say("dead: " + DeathScreen.IsOpen + " after " + (Time.time - from).ToString("F1"));
        yield return Seconds(5.2f);
        yield return Shot("death");
        Say("saved chapter " + Story.Chapter + " cursor " + Cursor.lockState);
        var again = Object.FindObjectsByType<Button>().First(b => b.name == "Try again");
        Say("button can be used: " + again.IsInteractable());
        again.onClick.Invoke();
        float asked = Time.realtimeSinceStartup;
        while (Time.realtimeSinceStartup - asked < 4f) yield return null;
        Find();
        yield return Seconds(1.5f);
        Say("time scale " + Time.timeScale + ", sound " + AudioListener.volume + ", death screen " + DeathScreen.IsOpen);
        Where("again");
        yield return Shot("again");
    }
}
