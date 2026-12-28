using System;
using UnityEngine;

/// <summary>The player's options, remembered between runs. Applied before the first scene loads, whichever scene that is.
/// Resolution isn't stored here: Unity remembers the window size of a build by itself.</summary>
public static class GameSettings
{
    public const float MinSensitivity = 0.2f, MaxSensitivity = 2.2f;

    /// <summary>The levels offered, as named in Project Settings > Quality.</summary>
    public static readonly string[] QualityLevels = { "Low", "Medium", "High" };

    const string VolumeKey = "Settings.Volume", SensitivityKey = "Settings.Sensitivity", QualityKey = "Settings.Quality";

    static float volume = 1f, sensitivity = 1f;
    static int quality = 2;

    /// <summary>0 to 1, for every sound in the game.</summary>
    public static float Volume
    {
        get => volume;
        set
        {
            volume = Mathf.Clamp01(value);
            // Squared, because half the power sounds much louder than half as loud.
            AudioListener.volume = volume * volume;
            PlayerPrefs.SetFloat(VolumeKey, volume);
        }
    }

    /// <summary>Multiplies the player's own mouse sensitivity. 1 leaves it as set in the scene.</summary>
    public static float Sensitivity
    {
        get => sensitivity;
        set
        {
            sensitivity = Mathf.Clamp(value, MinSensitivity, MaxSensitivity);
            PlayerPrefs.SetFloat(SensitivityKey, sensitivity);
        }
    }

    /// <summary>Index into <see cref="QualityLevels"/>.</summary>
    public static int Quality
    {
        get => quality;
        set
        {
            quality = Mathf.Clamp(value, 0, QualityLevels.Length - 1);
            PlayerPrefs.SetInt(QualityKey, quality);
            // By name, because a build leaves out the levels of other platforms and so numbers them differently.
            int level = Array.IndexOf(QualitySettings.names, QualityLevels[quality]);
            if (level >= 0 && level != QualitySettings.GetQualityLevel())
                QualitySettings.SetQualityLevel(level, true);
        }
    }

    public static void Save() => PlayerPrefs.Save();

    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
    static void Load()
    {
#if UNITY_EDITOR
        // In the editor these outlive Play mode, so put them back.
        int editorLevel = QualitySettings.GetQualityLevel();
        void Restore()
        {
            Application.quitting -= Restore;
            QualitySettings.SetQualityLevel(editorLevel, true);
            AudioListener.volume = 1f;
        }
        Application.quitting += Restore;
#endif
        Volume = PlayerPrefs.GetFloat(VolumeKey, 1f);
        Sensitivity = PlayerPrefs.GetFloat(SensitivityKey, 1f);
        Quality = PlayerPrefs.GetInt(QualityKey, QualityLevels.Length - 1);
    }
}
