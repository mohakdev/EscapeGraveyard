using System.Collections.Generic;
using System.Diagnostics;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.AI;
using Debug = UnityEngine.Debug;
using NavMeshBuilder = UnityEngine.AI.NavMeshBuilder;

/// <summary>Works out everywhere the devil can go in the graveyard, from its colliders, and saves it for Hunt. Doors don't stop him, so they are
/// left out. Do it again after moving anything solid.</summary>
public static class HuntWays
{
    const string Menu = "Unholy Grave/Work out the devil's ways";
    const string Asset = "Assets/Story/Hunt Ways.asset";

    // The whole graveyard, down to the floor of the hall under the church.
    static readonly Bounds area = Between(new Vector3(-60f, -6.6f, -92f), new Vector3(28f, 4.6f, 27f));

    // He has to be able to get from the first to the second.
    static readonly (string way, Vector3 from, Vector3 to)[] checks =
    {
        ("from the hidden room to the main gate", new Vector3(-10f, -4.4f, -74.7f), new Vector3(0f, 0f, 24f)),
        ("from the grave to the church door", new Vector3(-49.2f, 0f, -30f), new Vector3(-10f, 0.5f, -44f)),
    };

    static Bounds Between(Vector3 least, Vector3 most)
    {
        var box = new Bounds();
        box.SetMinMax(least, most);
        return box;
    }

    [MenuItem(Menu, validate = true)]
    static bool CanWork() => !EditorApplication.isPlayingOrWillChangePlaymode;

    [MenuItem(Menu, priority = 40)]
    static void Work()
    {
        var hunt = Object.FindAnyObjectByType<Hunt>(FindObjectsInactive.Include);
        if (hunt == null)
        {
            Debug.LogError("There is no Hunt in the open scene. Open Graveyard first.");
            return;
        }
        var clock = Stopwatch.StartNew();

        NavMeshBuildSettings size = NavMesh.GetSettingsByID(0);
        size.agentRadius = 0.3f;
        size.agentHeight = 2f;
        size.agentClimb = 0.42f;
        size.agentSlope = 50f;
        size.minRegionArea = 1.5f;
        size.overrideVoxelSize = true;
        size.voxelSize = 0.09f;
        foreach (string problem in size.ValidationReport(area))
            Debug.LogWarning(problem);

        var solids = new List<NavMeshBuildSource>();
        NavMeshBuilder.CollectSources(area, ~0, NavMeshCollectGeometry.PhysicsColliders, 0, LeftOut(hunt), solids);
        int all = solids.Count;
        solids.RemoveAll(solid => solid.component is Collider collider && (collider.isTrigger || collider is CharacterController));

        // The same asset is filled again, so that whatever points at it still does.
        var ways = AssetDatabase.LoadAssetAtPath<NavMeshData>(Asset);
        if (ways != null)
        {
            if (!NavMeshBuilder.UpdateNavMeshData(ways, size, solids, area))
                Debug.LogError("The devil's ways couldn't be worked out.");
            EditorUtility.SetDirty(ways);
        }
        else
        {
            ways = NavMeshBuilder.BuildNavMeshData(size, solids, area, Vector3.zero, Quaternion.identity);
            if (ways == null)
            {
                Debug.LogError("The devil's ways couldn't be worked out: nothing solid was found.");
                return;
            }
            AssetDatabase.CreateAsset(ways, Asset);
        }
        AssetDatabase.SaveAssets();

        var fields = new SerializedObject(hunt);
        SerializedProperty field = fields.FindProperty("ways");
        if (field.objectReferenceValue != ways)
        {
            field.objectReferenceValue = ways;
            fields.ApplyModifiedProperties();
            EditorSceneManager.MarkSceneDirty(hunt.gameObject.scene);
        }
        Report(ways, solids.Count, all - solids.Count, clock);
    }

    // Doors, which he passes through; the player; the invisible walls round the graveyard; and what will be gone by then.
    static List<NavMeshBuildMarkup> LeftOut(Hunt hunt)
    {
        var things = new HashSet<Transform>();
        void Add<T>() where T : Component
        {
            foreach (T part in Object.FindObjectsByType<T>(FindObjectsInactive.Include))
                things.Add(part.transform);
        }
        Add<Openable>(); // and every HandDoor
        Add<KeyDoor>();
        Add<SecretDoor>();
        Add<CharacterController>();
        foreach (GameObject root in hunt.gameObject.scene.GetRootGameObjects())
            foreach (Transform part in root.GetComponentsInChildren<Transform>(true))
                if (part.name == "Boundary")
                    things.Add(part);
        foreach (GameObject thing in hunt.GoneByThen)
            if (thing != null)
                things.Add(thing.transform);
        return things.Select(thing => new NavMeshBuildMarkup { root = thing, overrideIgnore = true, ignoreFromBuild = true, applyToChildren = true }).ToList();
    }

    static void Report(NavMeshData ways, int solids, int leftOut, Stopwatch clock)
    {
        NavMeshDataInstance instance = NavMesh.AddNavMeshData(ways);
        try
        {
            NavMeshTriangulation floor = NavMesh.CalculateTriangulation();
            float metres = 0f;
            for (int i = 0; i + 2 < floor.indices.Length; i += 3)
            {
                Vector3 a = floor.vertices[floor.indices[i]], b = floor.vertices[floor.indices[i + 1]], c = floor.vertices[floor.indices[i + 2]];
                metres += Vector3.Cross(b - a, c - a).magnitude * 0.5f;
            }
            Debug.Log($"The devil's ways: {metres:0} square metres out of {solids} colliders ({leftOut} triggers left out), in {clock.Elapsed.TotalSeconds:0.0} s. Saved in {Asset}.", ways);
            foreach ((string way, Vector3 from, Vector3 to) in checks)
                Check(way, from, to);
        }
        finally
        {
            instance.Remove();
        }
    }

    static void Check(string way, Vector3 from, Vector3 to)
    {
        const float Near = 1.5f;
        if (!NavMesh.SamplePosition(from, out NavMeshHit start, Near, NavMesh.AllAreas) || !NavMesh.SamplePosition(to, out NavMeshHit end, Near, NavMesh.AllAreas))
        {
            Debug.LogError($"He can't stand at one end of the way {way}.");
            return;
        }
        var path = new NavMeshPath();
        NavMesh.CalculatePath(start.position, end.position, NavMesh.AllAreas, path);
        Vector3[] corners = path.corners;
        if (path.status != NavMeshPathStatus.PathComplete)
        {
            string stops = corners.Length > 0 ? $" He gets as far as {corners[corners.Length - 1]}." : "";
            Debug.LogError($"There is no way for him {way}.{stops} Something solid is in between.");
            return;
        }
        float length = 0f;
        for (int i = 1; i < corners.Length; i++)
            length += Vector3.Distance(corners[i - 1], corners[i]);
        Debug.Log($"He can get {way}: {length:0} m, {corners.Length - 2} turns.");
    }
}
