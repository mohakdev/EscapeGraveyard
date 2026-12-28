using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

/// <summary>The options screen. Volume, sensitivity and quality change at once. Resolution and fullscreen wait for Apply, and go
/// back by themselves unless the player confirms, in case the screen can't show them.</summary>
public class OptionsMenu : MonoBehaviour
{
    [SerializeField] Slider volume;
    [SerializeField] Text volumeValue;
    [SerializeField] Slider sensitivity;
    [SerializeField] Text sensitivityValue;
    [SerializeField] MenuStepper quality;
    [SerializeField] MenuStepper resolution;
    [SerializeField] MenuStepper display;
    [SerializeField] Button apply;
    [SerializeField] Button back;

    [Header("Keep this resolution?")]
    [SerializeField] GameObject confirmation;
    [SerializeField] Text confirmationText;
    [SerializeField] Button keep;
    [SerializeField] Button revert;
    [SerializeField] float confirmSeconds = 10f;

    static readonly string[] displayModes = { "Fullscreen", "Windowed" };

    readonly List<Vector2Int> sizes = new List<Vector2Int>();
    Vector2Int size, oldSize;
    bool fullscreen, oldFullscreen;
    float revertAt;

    /// <summary>True while asking whether to keep a new resolution.</summary>
    public bool IsConfirming => confirmation.activeSelf;

    void Awake()
    {
        volume.onValueChanged.AddListener(v => { GameSettings.Volume = v; ShowNumbers(); });
        sensitivity.minValue = GameSettings.MinSensitivity;
        sensitivity.maxValue = GameSettings.MaxSensitivity;
        sensitivity.onValueChanged.AddListener(v => { GameSettings.Sensitivity = v; ShowNumbers(); });
        quality.Changed += i => GameSettings.Quality = i;
        resolution.Changed += _ => ShowApply();
        display.Changed += _ => ShowApply();
        apply.onClick.AddListener(Apply);
        keep.onClick.AddListener(Keep);
        revert.onClick.AddListener(Revert);
        confirmation.SetActive(false);
    }

    void OnEnable()
    {
        volume.SetValueWithoutNotify(GameSettings.Volume);
        sensitivity.SetValueWithoutNotify(GameSettings.Sensitivity);
        quality.Set(GameSettings.QualityLevels, GameSettings.Quality);
        size = new Vector2Int(Screen.width, Screen.height);
        fullscreen = Screen.fullScreen;
        ShowNumbers();
        ShowDisplay();
    }

    void OnDisable()
    {
        if (IsConfirming)
            Revert();
        GameSettings.Save();
    }

    void Update()
    {
        if (!IsConfirming)
            return;
        float left = revertAt - Time.unscaledTime;
        if (left <= 0f)
            Revert();
        else
            confirmationText.text = $"Keep this resolution?\nGoing back in {Mathf.CeilToInt(left)}";
    }

    void ShowNumbers()
    {
        volumeValue.text = Mathf.RoundToInt(volume.value * 100f) + "%";
        sensitivityValue.text = sensitivity.value.ToString("0.0");
    }

    void ShowDisplay()
    {
        // The same size is listed once per refresh rate, so keep one of each.
        sizes.Clear();
        foreach (Resolution r in Screen.resolutions)
        {
            var s = new Vector2Int(r.width, r.height);
            if (!sizes.Contains(s))
                sizes.Add(s);
        }
        if (!sizes.Contains(size))
            sizes.Add(size);
        sizes.Sort((a, b) => a.x != b.x ? a.x.CompareTo(b.x) : a.y.CompareTo(b.y));

        resolution.Set(sizes.ConvertAll(s => $"{s.x} × {s.y}").ToArray(), sizes.IndexOf(size));
        display.Set(displayModes, fullscreen ? 0 : 1);
        ShowApply();
    }

    void ShowApply()
    {
        bool changed = sizes[resolution.Index] != size || (display.Index == 0) != fullscreen;
        apply.gameObject.SetActive(changed);
        if (changed)
            LinkRows(volume, sensitivity, quality, resolution, display, apply, back);
        else
            LinkRows(volume, sensitivity, quality, resolution, display, back);
    }

    // Up and down in order. Left to itself, Unity goes by position and skips rows, because the sliders and lists aren't lined up.
    static void LinkRows(params Selectable[] rows)
    {
        for (int i = 0; i < rows.Length; i++)
            rows[i].navigation = new Navigation
            {
                mode = Navigation.Mode.Explicit,
                selectOnUp = i > 0 ? rows[i - 1] : null,
                selectOnDown = i < rows.Length - 1 ? rows[i + 1] : null
            };
    }

    void Apply()
    {
        oldSize = size;
        oldFullscreen = fullscreen;
        SetScreen(sizes[resolution.Index], display.Index == 0);
        revertAt = Time.unscaledTime + confirmSeconds;
        confirmation.SetActive(true);
        keep.Select();
    }

    void Keep()
    {
        confirmation.SetActive(false);
        resolution.Select();
    }

    /// <summary>Goes back to the resolution from before Apply.</summary>
    public void Revert()
    {
        confirmation.SetActive(false);
        SetScreen(oldSize, oldFullscreen);
        if (isActiveAndEnabled)
            resolution.Select();
    }

    // Remembers what was asked for, because the screen only changes at the end of the frame.
    void SetScreen(Vector2Int newSize, bool full)
    {
        size = newSize;
        fullscreen = full;
        Screen.SetResolution(size.x, size.y, full ? FullScreenMode.FullScreenWindow : FullScreenMode.Windowed);
        ShowDisplay();
    }
}
