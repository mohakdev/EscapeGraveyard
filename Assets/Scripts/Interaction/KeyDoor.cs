using System.Collections;
using UnityEngine;
using UnityEngine.Events;

/// <summary>A door that needs a key, then opens for good. Each leaf has an Openable that does the moving and an Interactable Part
/// that points here.</summary>
public class KeyDoor : Interactable
{
    [Tooltip("The key that fits. The player must have taken it.")]
    [SerializeField] KeyItem key;
    [SerializeField] Openable[] leaves;
    [Tooltip("Middle of the keyhole, with forward (z) pointing into the door. Make it a child of the leaf that has the lock.")]
    [SerializeField] Transform keyhole;
    [Tooltip("Distance from the key's pivot to the tip of its shank, in metres.")]
    [SerializeField] float keyLength = 0.0825f;
    [Tooltip("How far the tip goes into the lock, in metres.")]
    [SerializeField] float keyDepth = 0.055f;
    [SerializeField] string lockedPrompt = "It's locked. I need a key";
    [SerializeField] string keyPrompt = "Press E to use the key";

    [Header("Sound")]
    [SerializeField] AudioClip lockedSound;
    [SerializeField] AudioClip unlockSound;
    [Tooltip("Seconds the key takes from the player's hand to the lock.")]
    [SerializeField] float reachTime = 0.55f;
    [Tooltip("Seconds from the key going in until the door starts to move. Key_Turn's bolt goes over at 1.1.")]
    [SerializeField] float unlockTime = 1.6f;
    [SerializeField, Range(0f, 1f)] float volume = 0.9f;

    [Tooltip("Runs once, as the door starts to open. Hook the next story scene in here.")]
    [SerializeField] UnityEvent onOpened = new UnityEvent();

    bool tried;

    /// <summary>True from the moment the key is used.</summary>
    public bool IsUnlocked { get; private set; }

    bool HasKey => key != null && key.Taken;

    // The player only learns it is locked by trying it.
    public override string Prompt => HasKey ? keyPrompt : tried ? lockedPrompt : "Press E to open";
    public override bool CanInteract => !IsUnlocked;

    protected override void Use()
    {
        if (HasKey)
        {
            IsUnlocked = true;
            StartCoroutine(Open());
            return;
        }
        tried = true;
        Play(lockedSound);
    }

    IEnumerator Open()
    {
        if (keyhole != null)
        {
            key.transform.SetParent(null, true);
            key.SetVisible(true);
            // The key's shank points along its own -z and its teeth along -x: teeth down.
            Vector3 outward = -keyhole.forward;
            Quaternion upright = Quaternion.LookRotation(outward, Vector3.Cross(outward, Vector3.up));
            Vector3 home = keyhole.position + outward * (keyLength - keyDepth);
            Vector3 ready = home + outward * (keyDepth + 0.03f);
            Transform eyes = Camera.main.transform;
            // The player watches their own hand.
            var player = eyes.GetComponentInParent<FirstPersonController>();
            player.InputBlocked = true;
            for (float t = 0f; t < reachTime; t += Time.deltaTime)
            {
                float k = Mathf.SmoothStep(0f, 1f, t / reachTime);
                key.transform.SetPositionAndRotation(Vector3.Lerp(eyes.TransformPoint(0.16f, -0.2f, 0.4f), ready, k),
                    Quaternion.Slerp(eyes.rotation * Quaternion.Euler(-30f, 200f, 60f), upright, k));
                player.TurnTowards(home, 110f * Time.deltaTime);
                yield return null;
            }
            Play(unlockSound);
            for (float t = 0f; t < unlockTime; t += Time.deltaTime)
            {
                float push = Mathf.SmoothStep(0f, 1f, t / 0.35f);
                float twist = Mathf.SmoothStep(0f, 1f, (t - 0.72f) / 0.4f);
                key.transform.SetPositionAndRotation(Vector3.Lerp(ready, home, push), Quaternion.AngleAxis(90f * twist, outward) * upright);
                player.TurnTowards(home, 110f * Time.deltaTime);
                yield return null;
            }
            // It stays in the lock and swings with the door.
            key.transform.SetParent(keyhole, true);
            player.InputBlocked = false;
        }
        else
        {
            Play(unlockSound);
            yield return new WaitForSeconds(unlockTime);
        }
        foreach (Openable leaf in leaves)
            leaf.SetOpen(true);
        onOpened.Invoke();
    }

    void Play(AudioClip clip)
    {
        if (clip != null)
            AudioSource.PlayClipAtPoint(clip, transform.position, volume);
    }
}
