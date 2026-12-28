using UnityEngine;
using UnityEngine.Events;

/// <summary>Anything the player can look at and use with the Interact key. Needs a collider on itself or a child.</summary>
public abstract class Interactable : MonoBehaviour
{
    [Tooltip("Runs every time the player uses this. Hook story events and cutscenes in here.")]
    [SerializeField] UnityEvent onInteract = new UnityEvent();

    /// <summary>The hint shown while the player looks at this, for example "Press E to open". Empty shows no hint.</summary>
    public abstract string Prompt { get; }

    /// <summary>False while this can't be used; the player gets no hint and no response.</summary>
    public virtual bool CanInteract => true;

    /// <summary>How far beside it the player may point and still use it, in metres. Small things lying near others need less.</summary>
    public virtual float AimPadding => 0.14f;

    /// <summary>How close the player's eyes must be, in metres, if that is less than they can normally reach.</summary>
    public virtual float Reach => float.MaxValue;

    /// <summary>For scripts that want to react when the player uses this.</summary>
    public UnityEvent OnInteract => onInteract;

    public void Interact()
    {
        if (!CanInteract)
            return;
        Use();
        onInteract.Invoke();
    }

    protected abstract void Use();
}
