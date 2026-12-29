// TEMPORARY, see Scene8Builder.cs. Takes pictures of the scene without changing it.
using System.IO;
using System.Linq;
using UnityEngine;
using UnityEngine.Rendering.Universal;
using Object = UnityEngine.Object;

public static partial class Scene8Builder
{
    public const string Pictures = "/private/tmp/claude-501/s/367839705895/scratchpad/shots/";

    public static void Shoot(string name, Vector3 at, Vector3 to, float lens = 70f, int width = 960, int height = 540)
    {
        var g = new GameObject("Picture") { hideFlags = HideFlags.HideAndDontSave };
        var eye = g.AddComponent<Camera>();
        eye.transform.position = at;
        eye.transform.rotation = Quaternion.LookRotation(to - at);
        eye.fieldOfView = lens;
        Snap(eye, name, width, height);
        Object.DestroyImmediate(g);
    }

    public static void ShootRoom()
    {
        Shoot("room_door", new Vector3(-10f, -2.75f, -72.2f), new Vector3(-10f, -2.9f, -77.7f), 75f);
        Shoot("room_desk", new Vector3(-10.6f, -2.75f, -74.6f), new Vector3(-6f, -3.4f, -76f), 65f);
        Shoot("room_back", new Vector3(-10f, -2.75f, -77.3f), new Vector3(-10f, -3.1f, -72f), 80f);
        Shoot("map", new Vector3(-10f, -2.75f, -76.2f), new Vector3(-10f, -2.85f, -77.72f), 75f);
    }

    /// <summary>The wall down and every candle lit, only for the pictures.</summary>
    public static void ShootHall()
    {
        Transform hall = Path(RootName + "/In The Church/The Hall Behind");
        var wall = The<WallBurst>();
        var room = Path(RootName + "/In The Church/Caretaker's Room").GetComponentsInChildren<Light>(true).Where(l => l.enabled).ToArray();
        void Lit(bool on)
        {
            foreach (Light l in hall.GetComponentsInChildren<Light>(true)) l.enabled = on;
            foreach (Transform t in hall.GetComponentsInChildren<Transform>(true).Where(t => t.name.StartsWith("Shrine_Flames_"))) t.gameObject.SetActive(on);
            foreach (Light l in room) l.enabled = !on;
        }
        Lit(true);
        wall.Show(60f);
        Shoot("hall_far", new Vector3(-10f, -3.72f, -72.3f), new Vector3(-10f, -4.2f, -84f), 64f);
        Shoot("hall_face", new Vector3(-10f, -3.5f, -72.9f), new Vector3(-10f, -1.5f, -87.3f), 40f);
        Shoot("hall_near", new Vector3(-10f, -4.0f, -82.5f), new Vector3(-10f, -2.9f, -87.3f), 75f);
        wall.Show(0.35f);
        Shoot("burst_035", new Vector3(-10f, -3.7f, -72.2f), new Vector3(-10f, -2.7f, -77.9f), 76f);
        wall.Show(-1f);
        Lit(false);
    }

    /// <summary>Moments of a scene side by side, three in a row, through the camera it uses.</summary>
    public static void ShootRelease(string sheet, params float[] times)
    {
        var release = The<Release>();
        var names = times.Select(t => "rel_" + t.ToString("00.00").Replace('.', '_')).ToArray();
        // Otherwise every picture taken in one frame shows the first one's shapes.
        foreach (SkinnedMeshRenderer skin in Object.FindObjectsByType<SkinnedMeshRenderer>(FindObjectsInactive.Include)) skin.forceMatrixRecalculationPerRender = true;
        for (int i = 0; i < times.Length; i++)
        {
            release.Show(times[i]);
            foreach (ParticleSystem p in release.GetComponentsInChildren<ParticleSystem>()) if (p.main.prewarm && !p.isPlaying) p.Simulate(8f, true, true);
            ShootPlayer(names[i], 640, 360);
        }
        release.Show(0f);
        foreach (SkinnedMeshRenderer skin in Object.FindObjectsByType<SkinnedMeshRenderer>(FindObjectsInactive.Include)) skin.forceMatrixRecalculationPerRender = false;
        Sheet(sheet, names);
    }

    public static void Sheet(string sheet, params string[] names)
    {
        const int Columns = 3, Gap = 6;
        var pictures = names.Select(n => { var t = new Texture2D(2, 2); t.LoadImage(File.ReadAllBytes(Pictures + n + ".png")); return t; }).ToArray();
        int w = pictures[0].width, h = pictures[0].height, rows = (names.Length + Columns - 1) / Columns;
        var all = new Texture2D(Columns * (w + Gap), rows * (h + Gap), TextureFormat.RGB24, false);
        all.SetPixels(Enumerable.Repeat(new Color(0.5f, 0.5f, 0.6f), all.width * all.height).ToArray());
        for (int i = 0; i < pictures.Length; i++)
            all.SetPixels(i % Columns * (w + Gap), (rows - 1 - i / Columns) * (h + Gap), w, h, pictures[i].GetPixels());
        File.WriteAllBytes(Pictures + sheet + ".png", all.EncodeToPNG());
        foreach (Texture2D t in pictures) Object.DestroyImmediate(t);
        Object.DestroyImmediate(all);
    }

    // As the player's own camera sees it now, with whatever is on it.
    public static void ShootPlayer(string name, int width = 960, int height = 540) => Snap(Eyes.GetComponent<Camera>(), name, width, height);

    static void Snap(Camera eye, string name, int width, int height)
    {
        Directory.CreateDirectory(Pictures);
        eye.GetUniversalAdditionalCameraData().renderPostProcessing = true;
        RenderTexture before = eye.targetTexture, active = RenderTexture.active;
        float near = eye.nearClipPlane;
        if (eye.gameObject.hideFlags != HideFlags.None) eye.nearClipPlane = 0.03f;
        var target = new RenderTexture(width, height, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB);
        eye.targetTexture = target;
        eye.Render();
        RenderTexture.active = target;
        var picture = new Texture2D(width, height, TextureFormat.RGB24, false);
        picture.ReadPixels(new Rect(0, 0, width, height), 0, 0);
        picture.Apply();
        File.WriteAllBytes(Pictures + name + ".png", picture.EncodeToPNG());
        eye.targetTexture = before;
        eye.nearClipPlane = near;
        RenderTexture.active = active;
        Object.DestroyImmediate(picture);
        target.Release();
        Object.DestroyImmediate(target);
    }
}
