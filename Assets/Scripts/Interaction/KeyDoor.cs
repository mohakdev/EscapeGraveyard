using System.Collections;
using UnityEngine;
using UnityEngine.Events;

/// <summary>The lock on a door. The player tries it, finds the key, and turns it in the lock by hand; after that each leaf is an
/// ordinary HandDoor to push open and shut. Until then an Interactable Part on each leaf points here.</summary>
public class KeyDoor : Interactable
{
    [Tooltip("The key that fits. The player must have taken it. Empty means it can't be unlocked.")]
    [SerializeField] KeyItem key;
    [SerializeField] Openable[] leaves;
    [Tooltip("Child of the leaf that has the lock. Empty unlocks without turning a key.")]
    [SerializeField] Keyhole keyhole;
    [SerializeField] string lockedPrompt = "It's locked. I need a key";
    [SerializeField] string keyPrompt = "Press E to use the key";

    [Header("Sound")]
    [SerializeField] AudioClip lockedSound;
    [SerializeField, Range(0f, 1f)] float volume = 0.9f;

    [Tooltip("Runs when the player first pushes the unlocked door, and once more after loading a saved game. Hook the next story scene in here.")]
    [SerializeField] UnityEvent onOpened = new UnityEvent();

    bool tried, opened;

    /// <summary>True from the moment the key is used. Remembered by the object's name, so each lock needs its own.</summary>
    public bool IsUnlocked => Story.Has("Unlocked: " + name);

    /// <summary>For scripts that want to react when the player first pushes the unlocked door.</summary>
    public UnityEvent OnOpened => onOpened;

    bool HasKey => key != null && key.Taken;

    // The player only learns it is locked by trying it.
    public override string Prompt => HasKey ? keyPrompt : tried ? lockedPrompt : "Press E to open";
    public override bool CanInteract => !IsUnlocked;
    public override float Reach => HandDoor.ArmReach;

    void Start()
    {
        if (IsUnlocked)
            FreeLeaves();
    }

    protected override void Use()
    {
        if (HasKey)
        {
            Story.Set("Unlocked: " + name);
            StartCoroutine(Unlock());
            return;
        }
        tried = true;
        Play(lockedSound);
    }

    IEnumerator Unlock()
    {
        if (keyhole != null)
            yield return keyhole.Turn(key);
        FreeLeaves();
    }

    // From here on the player uses the leaves themselves.
    void FreeLeaves()
    {
        foreach (Openable leaf in leaves)
        {
            if (leaf.TryGetComponent(out InteractablePart part))
                Destroy(part);
            leaf.OnInteract.AddListener(Opened);
        }
    }

    void Opened()
    {
        if (opened)
            return;
        opened = true;
        onOpened.Invoke();
    }

    void Play(AudioClip clip)
    {
        if (clip != null)
            AudioSource.PlayClipAtPoint(clip, transform.position, volume);
    }
}
