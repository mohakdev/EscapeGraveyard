using System;
using UnityEngine;
using UnityEngine.UI;

/// <summary>Lettering over a picture that soaks in like ink into paper, stays, and dries out. The material must use Graveyard/Ink.</summary>
public class CreditTitle : MonoBehaviour
{
    [Serializable]
    struct Line
    {
        [Tooltip("A Text, or an image such as a rule.")]
        public Graphic ink;
        [Tooltip("Seconds after the first line.")]
        public float delay;
    }

    static readonly int SoakId = Shader.PropertyToID("_Soak");
    static readonly int DryId = Shader.PropertyToID("_Dry");

    [SerializeField] Line[] lines = {};
    [SerializeField] Material ink;
    [Tooltip("Seconds until a line has soaked in.")]
    [SerializeField] float soakTime = 1.7f;
    [Tooltip("Seconds until it has dried out again.")]
    [SerializeField] float dryTime = 1.3f;

    Material[] copies;

    void OnDestroy()
    {
        if (copies == null)
            return;
        foreach (Material copy in copies)
            if (Application.isPlaying)
                Destroy(copy);
            else
                DestroyImmediate(copy);
    }

    /// <summary>Shows it at this moment. Time counts from when the first line starts to soak in; at the end it has dried out.</summary>
    public void Show(float time, float length)
    {
        bool on = time > 0f && time < length;
        if (gameObject.activeSelf != on)
            gameObject.SetActive(on);
        if (!on)
            return;
        if (copies == null || copies.Length != lines.Length)
        {
            copies = new Material[lines.Length];
            for (int i = 0; i < lines.Length; i++)
                copies[i] = new Material(ink) { hideFlags = HideFlags.HideAndDontSave };
        }
        for (int i = 0; i < lines.Length; i++)
        {
            copies[i].SetFloat(SoakId, Mathf.Clamp01((time - lines[i].delay) / soakTime));
            copies[i].SetFloat(DryId, Mathf.Clamp01((time - (length - dryTime)) / dryTime));
            lines[i].ink.material = copies[i];
        }
    }

    public void Hide()
    {
        if (gameObject.activeSelf)
            gameObject.SetActive(false);
    }
}
