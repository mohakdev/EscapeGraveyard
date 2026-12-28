using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

/// <summary>Lights up a menu entry while it is selected. Pointing at it selects it, so mouse, keyboard and gamepad share one highlight.</summary>
public class MenuHighlight : MonoBehaviour, IPointerEnterHandler, ISelectHandler, IDeselectHandler
{
    [Tooltip("Text and lines that change colour.")]
    [SerializeField] Graphic[] graphics = {};
    [Tooltip("Shown only while selected.")]
    [SerializeField] Graphic marker;
    [SerializeField] Color normal = new Color(0.72f, 0.68f, 0.6f);
    [SerializeField] Color selected = new Color(0.98f, 0.72f, 0.42f);
    [SerializeField] float fadeTime = 0.12f;

    Selectable selectable;

    void Awake() => selectable = GetComponent<Selectable>();

    void OnEnable() => Show(EventSystem.current != null && EventSystem.current.currentSelectedGameObject == gameObject, 0f);

    public void OnPointerEnter(PointerEventData eventData)
    {
        if (selectable.IsInteractable())
            selectable.Select();
    }

    public void OnSelect(BaseEventData eventData) => Show(true, fadeTime);

    public void OnDeselect(BaseEventData eventData) => Show(false, fadeTime);

    void Show(bool on, float time)
    {
        foreach (Graphic graphic in graphics)
            graphic.CrossFadeColor(on ? selected : normal, time, true, false);
        if (marker != null)
            marker.CrossFadeAlpha(on ? 1f : 0f, time, true);
    }
}
