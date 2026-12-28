using System;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

/// <summary>An option chosen from a list with left and right, or with the arrow buttons.</summary>
public class MenuStepper : Selectable
{
    [SerializeField] Text value;
    [SerializeField] Button previous;
    [SerializeField] Button next;

    string[] options = {};

    public int Index { get; private set; }

    /// <summary>Raised with the new index when the player changes the option.</summary>
    public event Action<int> Changed;

    protected override void Awake()
    {
        base.Awake();
        if (!Application.isPlaying)
            return;
        previous.onClick.AddListener(() => Step(-1));
        next.onClick.AddListener(() => Step(1));
    }

    /// <summary>Fills the list without raising <see cref="Changed"/>.</summary>
    public void Set(string[] newOptions, int index)
    {
        options = newOptions;
        Index = Mathf.Clamp(index, 0, options.Length - 1);
        Refresh();
    }

    public override void OnMove(AxisEventData eventData)
    {
        if (eventData.moveDir == MoveDirection.Left)
            Step(-1);
        else if (eventData.moveDir == MoveDirection.Right)
            Step(1);
        else
            base.OnMove(eventData);
    }

    void Step(int direction)
    {
        Select();
        int index = Index + direction;
        if (index < 0 || index >= options.Length)
            return;
        Index = index;
        Refresh();
        Changed?.Invoke(index);
    }

    void Refresh()
    {
        value.text = options[Index];
        previous.interactable = Index > 0;
        next.interactable = Index < options.Length - 1;
    }
}
