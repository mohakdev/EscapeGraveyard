using UnityEditor;
using UnityEngine;

/// <summary>The Unholy Grave menu: makes the game's time scale 1.</summary>
public static class GameTimeScale
{
    [MenuItem("Unholy Grave/Set game time scale to 1", priority = 100)]
    static void SetToOne() => Time.timeScale = 1f;
}