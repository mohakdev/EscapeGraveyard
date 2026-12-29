// TEMPORARY: puts scene 8 together. Can be run again and again; deleted when the scene is done.
using System;
using System.Collections;
using System.Collections.Generic;
using System.Linq;
using System.Reflection;
using System.Text;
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
    const string Models = "Assets/Models/Graveyard/", Mats = Models + "Materials/", Tex = Models + "Textures/", Audio_ = "Assets/Audio/";
    const string RootName = "Scene 8 - The Devil's Skull";
    static readonly StringBuilder log = new StringBuilder();
    static Transform root;

    // ---- small helpers

    static void Log(string s) => log.AppendLine(s);
    static string Flush() { string s = log.ToString(); log.Clear(); return s; }

    static IEnumerable<Transform> Everything() => Object.FindObjectsByType<Transform>(FindObjectsInactive.Include).Where(t => t.gameObject.scene.IsValid());
    static Transform Top(string name) => EditorSceneManager.GetActiveScene().GetRootGameObjects().FirstOrDefault(g => g.name == name)?.transform;
    static Transform Path(string path)
    {
        string[] parts = path.Split('/');
        Transform t = Top(parts[0]);
        for (int i = 1; i < parts.Length && t != null; i++)
            t = t.Cast<Transform>().FirstOrDefault(c => c.name == parts[i]);
        if (t == null) throw new Exception("Not in the scene: " + path);
        return t;
    }
    static T The<T>() where T : Component => Object.FindAnyObjectByType<T>(FindObjectsInactive.Include);

    static Transform Fresh(string name, Transform parent)
    {
        Transform old = parent == null ? Top(name) : parent.Cast<Transform>().FirstOrDefault(c => c.name == name);
        if (old != null) Object.DestroyImmediate(old.gameObject);
        return Child(name, parent);
    }
    static Transform Child(string name, Transform parent, Vector3? at = null, Vector3? angles = null, Vector3? size = null)
    {
        var t = new GameObject(name).transform;
        if (parent != null) t.SetParent(parent, false);
        if (at.HasValue) t.position = at.Value;
        if (angles.HasValue) t.eulerAngles = angles.Value;
        if (size.HasValue) t.localScale = size.Value;
        return t;
    }
    static Transform Looking(string name, Transform parent, Vector3 at, Vector3 to, float roll = 0f)
    {
        Transform t = Child(name, parent, at);
        t.rotation = Quaternion.LookRotation(to - at) * Quaternion.Euler(0f, 0f, roll);
        return t;
    }

    static T Asset<T>(string path) where T : Object
    {
        var a = AssetDatabase.LoadAssetAtPath<T>(path);
        if (a == null) throw new Exception("No asset: " + path);
        return a;
    }
    static AudioClip Clip(string name) => Asset<AudioClip>(Audio_ + name + ".wav");
    static Material Mat(string name) => Asset<Material>(Mats + name + ".mat");

    /// <summary>Sets serialized fields by name. Structs are written as anonymous objects, arrays as arrays.</summary>
    static void Set(Object on, object values)
    {
        var so = new SerializedObject(on);
        foreach (PropertyInfo info in values.GetType().GetProperties())
        {
            SerializedProperty p = so.FindProperty(info.Name) ?? throw new Exception(on.GetType().Name + " has no field " + info.Name);
            Put(p, info.GetValue(values));
        }
        so.ApplyModifiedPropertiesWithoutUndo();
        EditorUtility.SetDirty(on);
    }
    static void Put(SerializedProperty p, object v)
    {
        switch (v)
        {
            case null: p.objectReferenceValue = null; return;
            case Object o:
                // A component is asked for where a game object or another component is given.
                p.objectReferenceValue = o;
                if (p.objectReferenceValue == null && o is Component c)
                    p.objectReferenceValue = c.gameObject;
                if (p.objectReferenceValue == null)
                    throw new Exception("Wrong type for " + p.propertyPath + ": " + o.GetType().Name + " " + o.name);
                return;
            case float f: if (p.propertyType == SerializedPropertyType.Integer) p.intValue = (int)f; else p.floatValue = f; return;
            case int i: if (p.propertyType == SerializedPropertyType.Float) p.floatValue = i; else if (p.propertyType == SerializedPropertyType.Enum) p.enumValueFlag = i; else p.intValue = i; return;
            case bool b: p.boolValue = b; return;
            case string s: p.stringValue = s; return;
            case Chapter ch: p.enumValueFlag = (int)ch; return;
            case Vector2 v2: p.vector2Value = v2; return;
            case Vector3 v3: p.vector3Value = v3; return;
            case Color col: p.colorValue = col; return;
            case AnimationCurve curve: p.animationCurveValue = curve; return;
            case IEnumerable list:
                object[] all = list.Cast<object>().ToArray();
                p.arraySize = all.Length;
                for (int i = 0; i < all.Length; i++) Put(p.GetArrayElementAtIndex(i), all[i]);
                return;
            default:
                foreach (PropertyInfo info in v.GetType().GetProperties())
                    Put(p.FindPropertyRelative(info.Name) ?? throw new Exception(p.propertyPath + " has no " + info.Name), info.GetValue(v));
                return;
        }
    }

    static AudioSource Sound(string name, Transform parent, Vector3? at = null, string clip = null, float volume = 1f, bool loop = false, float near = 0f, float far = 0f)
    {
        Transform t = Child(name, parent, at);
        var a = t.gameObject.AddComponent<AudioSource>();
        a.playOnAwake = false;
        a.loop = loop;
        a.volume = volume;
        a.dopplerLevel = 0f;
        a.spatialBlend = far > 0f ? 1f : 0f;
        if (far > 0f) { a.minDistance = near; a.maxDistance = far; a.rolloffMode = AudioRolloffMode.Linear; }
        if (clip != null) a.clip = Clip(clip);
        return a;
    }

    static readonly Color Candle = new Color(1f, 0.55f, 0.22f), Red = new Color(1f, 0.16f, 0.07f), Oil = new Color(1f, 0.7f, 0.4f);
    static Light Lamp(string name, Transform parent, Vector3 at, Color colour, float strength, float range, bool shadows, float shimmer = -1f)
    {
        Transform t = Child(name, parent, at);
        var l = t.gameObject.AddComponent<Light>();
        l.type = LightType.Point;
        l.color = colour;
        l.intensity = strength;
        l.range = range;
        l.shadows = shadows ? LightShadows.Soft : LightShadows.None;
        l.gameObject.AddComponent<UniversalAdditionalLightData>();
        if (shimmer >= 0f)
            Set(t.gameObject.AddComponent<FlickerLight>(), new { shimmer });
        return l;
    }

    static GameObject Place(string model, Transform parent, Vector3 at, float yaw = 0f)
    {
        var asset = Asset<GameObject>(Models + model + ".fbx");
        var g = (GameObject)PrefabUtility.InstantiatePrefab(asset, parent);
        g.transform.SetPositionAndRotation(at, Quaternion.Euler(0f, yaw, 0f) * asset.transform.rotation);
        return g;
    }
    static Transform Part(GameObject of, string name)
    {
        Transform t = of.GetComponentsInChildren<Transform>(true).FirstOrDefault(x => x.name == name);
        return t != null ? t : throw new Exception(of.name + " has no part " + name + ". It has: " + string.Join(", ", of.GetComponentsInChildren<Transform>(true).Take(40).Select(x => x.name)));
    }
    static Bounds Box(GameObject g)
    {
        Renderer[] all = g.GetComponentsInChildren<Renderer>(true);
        Bounds b = all[0].bounds;
        foreach (Renderer r in all) b.Encapsulate(r.bounds);
        return b;
    }
    static void Solid(GameObject g) { foreach (MeshFilter f in g.GetComponentsInChildren<MeshFilter>(true)) if (f.GetComponent<Collider>() == null) f.gameObject.AddComponent<MeshCollider>().sharedMesh = f.sharedMesh; }

    // ---- pictures and materials

    public static string ImportLook()
    {
        void Picture(string name, bool srgb, bool normal = false, bool clamp = false, bool exact = false, TextureImporterNPOTScale npot = TextureImporterNPOTScale.ToNearest, int aniso = 4)
        {
            string path = Tex + name + ".png";
            var i = (TextureImporter)AssetImporter.GetAtPath(path) ?? throw new Exception("Not imported: " + path);
            i.textureType = normal ? TextureImporterType.NormalMap : TextureImporterType.Default;
            i.sRGBTexture = srgb && !normal;
            i.mipmapEnabled = true;
            i.maxTextureSize = 2048;
            i.anisoLevel = aniso;
            i.npotScale = npot;
            i.wrapMode = clamp ? TextureWrapMode.Clamp : TextureWrapMode.Repeat;
            if (name.StartsWith("Map_") && !normal) i.textureCompression = TextureImporterCompression.CompressedHQ;
            if (exact)
            {
                i.filterMode = FilterMode.Trilinear;
                i.textureCompression = TextureImporterCompression.Uncompressed;
            }
            i.SaveAndReimport();
        }
        foreach (string n in new[] { "RobeBlack", "StatueStone", "BoneBurnt", "ShovelSteel", "ShovelWood", "PlasterRoom" }) { Picture(n + "_BaseColor", true); Picture(n + "_Normal", false, normal: true); }
        Picture("Map_Graveyard", true, clamp: true, aniso: 8);
        Picture("Map_Graveyard_Normal", false, normal: true, clamp: true);
        foreach (string n in new[] { "Sigil_Floor", "Sigil_Wall", "Sigil_Small" }) Picture(n, false, clamp: true, exact: true);
        Picture("Sigil_Stream", false, clamp: true, exact: true, npot: TextureImporterNPOTScale.None);

        Surface("RobeBlack", 0.05f, 0f);
        Surface("StatueStone", 0.32f, 0f);
        Surface("BoneBurnt", 0.14f, 0f);
        Surface("PlasterRoom", 0.1f, 0f);
        Surface("ShovelSteel", 0.42f, 0.45f);
        Surface("ShovelWood", 0.16f, 0f);
        Surface("Map_Graveyard", 0.06f, 0f, "Map_Graveyard", "Map_Graveyard_Normal");
        Material thread = Surface("Thread_Red", 0.1f, 0f, null, null);
        thread.SetColor("_BaseColor", new Color(0.72f, 0.02f, 0.02f));
        Material eye = Surface("DevilEye", 0f, 0f, null, null);
        eye.SetColor("_BaseColor", Color.black);
        eye.SetColor("_EmissionColor", Color.black);
        eye.EnableKeyword("_EMISSION");
        eye.globalIlluminationFlags = MaterialGlobalIlluminationFlags.BakedEmissive;
        foreach (string n in new[] { "Floor", "Wall", "Small", "Stream" })
        {
            Material m = Own("Sigil_" + n, "Graveyard/Blood Sigil");
            m.SetTexture("_OrderMap", Asset<Texture2D>(Tex + "Sigil_" + n + ".png"));
        }
        AssetDatabase.DeleteAsset(Mats + "Dust_Falling.mat");
        Material dust = Own("Dust_Falling", "Universal Render Pipeline/Particles/Simple Lit");
        dust.SetTexture("_BaseMap", Mat("Rain").GetTexture("_BaseMap"));
        dust.SetColor("_BaseColor", Color.white);
        dust.SetFloat("_Surface", 1f); dust.SetFloat("_Blend", 0f); dust.SetFloat("_ZWrite", 0f);
        dust.SetFloat("_SrcBlend", (float)BlendMode.SrcAlpha); dust.SetFloat("_DstBlend", (float)BlendMode.OneMinusSrcAlpha);
        dust.SetFloat("_SrcBlendAlpha", (float)BlendMode.One); dust.SetFloat("_DstBlendAlpha", (float)BlendMode.OneMinusSrcAlpha);
        dust.SetFloat("_SpecularHighlights", 0f); dust.EnableKeyword("_SPECULARHIGHLIGHTS_OFF");
        dust.EnableKeyword("_SURFACE_TYPE_TRANSPARENT");
        dust.SetOverrideTag("RenderType", "Transparent");
        dust.SetShaderPassEnabled("DepthOnly", false); dust.SetShaderPassEnabled("ShadowCaster", false);
        dust.renderQueue = (int)RenderQueue.Transparent;
        AssetDatabase.SaveAssets();
        var sig = Asset<Texture2D>(Tex + "Sigil_Floor.png");
        Log("Sigil_Floor " + sig.format + " " + sig.width + ", map " + Asset<Texture2D>(Tex + "Map_Graveyard.png").format);
        return Flush();
    }
    static Material Own(string name, string shader)
    {
        string path = Mats + name + ".mat";
        var m = AssetDatabase.LoadAssetAtPath<Material>(path);
        if (m != null) return m;
        m = new Material(Shader.Find(shader));
        AssetDatabase.CreateAsset(m, path);
        return m;
    }
    static Material Surface(string name, float smooth, float metal, string colour = "", string normal = "")
    {
        Material m = Own(name, "Universal Render Pipeline/Lit");
        if (colour != null) m.SetTexture("_BaseMap", Asset<Texture2D>(Tex + (colour == "" ? name + "_BaseColor" : colour) + ".png"));
        if (normal != null) { m.SetTexture("_BumpMap", Asset<Texture2D>(Tex + (normal == "" ? name + "_Normal" : normal) + ".png")); m.EnableKeyword("_NORMALMAP"); }
        m.SetFloat("_Smoothness", smooth);
        m.SetFloat("_Metallic", metal);
        EditorUtility.SetDirty(m);
        return m;
    }

    // ---- models

    public static string ImportModels(params string[] names)
    {
        foreach (string name in names)
        {
            string path = Models + name + ".fbx";
            var i = AssetImporter.GetAtPath(path) as ModelImporter ?? throw new Exception("Not imported: " + path);
            // Without a rig Unity makes plain renderers, which have no blend shapes.
            bool moves = name == "Devil_Hooded" || name == "Devil_Palm";
            i.animationType = moves ? ModelImporterAnimationType.Generic : ModelImporterAnimationType.None;
            if (moves) i.avatarSetup = ModelImporterAvatarSetup.NoAvatar;
            i.importAnimation = i.importCameras = i.importLights = false;
            i.importBlendShapes = true;
            i.importBlendShapeNormals = ModelImporterNormals.Calculate;
            i.isReadable = moves;
            // Those that still are in the model, and those that were given one of ours before.
            foreach (string inside in AssetDatabase.LoadAllAssetsAtPath(path).OfType<Material>().Select(m => m.name).Concat(i.GetExternalObjectMap().Keys.Where(k => k.type == typeof(Material)).Select(k => k.name)).Distinct().ToArray())
            {
                string use = inside == "LampGlass" ? "LampGlass_Lit" : inside == "PlasterCream" && (name == "Church_Crypt" || name == "Study_FalseWall") ? "PlasterRoom" : inside;
                var m = AssetDatabase.LoadAssetAtPath<Material>(Mats + use + ".mat");
                if (m == null) { Log(name + ": no material " + use); continue; }
                i.AddRemap(new AssetImporter.SourceAssetIdentifier(typeof(Material), inside), m);
            }
            i.SaveAndReimport();
            var g = Asset<GameObject>(path);
            Renderer[] rs = g.GetComponentsInChildren<Renderer>(true);
            bool ok = rs.All(r => r.sharedMaterials.All(m => m != null && AssetDatabase.GetAssetPath(m).EndsWith(".mat")));
            int tris = g.GetComponentsInChildren<MeshFilter>(true).Sum(f => f.sharedMesh.triangles.Length / 3) + g.GetComponentsInChildren<SkinnedMeshRenderer>(true).Sum(f => f.sharedMesh.triangles.Length / 3);
            Log($"{name}: {rs.Length} parts, {tris} triangles, root turn {g.transform.eulerAngles}, scale {g.transform.localScale}, materials {(ok ? "ok" : "MISSING: " + string.Join(",", rs.SelectMany(r => r.sharedMaterials).Where(m => m == null || !AssetDatabase.GetAssetPath(m).EndsWith(".mat")).Select(m => m ? m.name : "null").Distinct()))}");
        }
        return Flush();
    }

    // A smooth way over a flight of steps. The steps are less deep than the player is thick, and on a slow computer the controller gets caught on them.
    static void Ramp(string name, Transform parent, MeshCollider stairs, Vector3 foot, Vector3 way, float length)
    {
        Physics.SyncTransforms();
        float Floor(Vector3 at, float d) => stairs.Raycast(new Ray(at + Vector3.up * (1.3f + d * 0.83f), Vector3.down), out RaycastHit h, 6f) ? h.point.y : float.NaN;
        var edges = new List<Vector3>();
        float last = float.NaN, since = 0f;
        for (float d = 0f; d < length && since < 0.6f; d += 0.01f, since += edges.Count > 0 ? 0.01f : 0f)
        {
            Vector3 at = foot + way * d;
            float y = Floor(at, d);
            if (y - last > 0.1f && y - last < 0.35f) { edges.Add(new Vector3(at.x, y, at.z)); since = 0f; }
            last = y;
        }
        Vector3 first = edges[0], top = edges[edges.Count - 1], up = (top - first).normalized, across = Vector3.Cross(Vector3.up, way);
        // How wide the flight is, seen on its middle step.
        int middle = edges.Count / 2;
        float Side(float sign)
        {
            float wide = 0f;
            while (wide < 3f && Mathf.Abs(Floor(edges[middle] - Vector3.up * edges[middle].y + Vector3.up * foot.y + way * 0.05f + across * (sign * (wide + 0.02f)), Vector3.Dot(edges[middle] - foot, way)) - edges[middle].y) < 0.05f) wide += 0.02f;
            return wide;
        }
        float left = Side(-1f), right = Side(1f);
        float rise = up.y / Vector3.Dot(up, way), before = (first.y - foot.y) / rise;
        Vector3 start = first - way * before - Vector3.up * (before * rise), normal = Vector3.Cross(up, across);
        if (normal.y < 0f) normal = -normal;
        Transform ramp = Child(name, parent);
        var box = ramp.gameObject.AddComponent<BoxCollider>();
        box.size = new Vector3(left + right, 0.1f, Vector3.Distance(start, top));
        ramp.SetPositionAndRotation((start + top) * 0.5f + across * ((right - left) * 0.5f) - normal * 0.05f, Quaternion.LookRotation(up, normal));
        Log($"{name}: {edges.Count} steps, {Vector3.Angle(normal, Vector3.up):F1} degrees, {left + right:F2} m wide, from {start:F2} to {top:F2}");
    }

    // Light spilling back from the torch on something in the other hand.
    static Light Spill(Transform content, Vector3 at, float strength, float range)
    {
        Light spill = Child("Spill", content).gameObject.AddComponent<Light>();
        spill.transform.localPosition = at;
        spill.type = LightType.Point; spill.color = new Color(1f, 0.93f, 0.8f); spill.intensity = strength; spill.range = range; spill.shadows = LightShadows.None;
        spill.gameObject.AddComponent<UnityEngine.Rendering.Universal.UniversalAdditionalLightData>();
        return spill;
    }
}
