using UnityEditor;
using UnityEngine;

/// <summary>A slider that shows any moment of a timed scene without playing it.</summary>
[CustomEditor(typeof(TimedScene), true)]
public class TimedSceneEditor : Editor
{
    float moment;

    public override void OnInspectorGUI()
    {
        var scene = (TimedScene)target;
        using (new EditorGUI.DisabledScope(scene.IsPlaying))
        {
            EditorGUI.BeginChangeCheck();
            moment = EditorGUILayout.Slider(new GUIContent("Show moment", "Drag to see any moment, in seconds. It moves things in the scene, but they are all set again when it plays."), moment, 0f, scene.Length);
            if (EditorGUI.EndChangeCheck())
            {
                scene.Show(moment);
                SceneView.RepaintAll();
            }
        }
        EditorGUILayout.Space();
        DrawDefaultInspector();
    }
}
