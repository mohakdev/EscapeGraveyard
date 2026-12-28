using System.Collections;
using UnityEngine;

/// <summary>A lock the player turns a key in by hand. Goes on an empty object in the middle of the hole, with forward (z) pointing
/// in, as a child of whatever it locks. A KeyDoor or a locked Openable decides which key fits.</summary>
public class Keyhole : MonoBehaviour
{
    [Tooltip("How far the tip of the key goes into the lock, in metres.")]
    [SerializeField] float keyDepth = 0.055f;
    [Tooltip("Seconds the hand takes to bring the key up to the lock.")]
    [SerializeField] float reachTime = 0.7f;
    [Tooltip("Seconds from the key going in until the hand lets go of it. Key_Turn's bolt goes over at 1.1.")]
    [SerializeField] float unlockTime = 1.6f;
    [SerializeField] AudioClip sound;
    [SerializeField, Range(0f, 1f)] float volume = 0.9f;

    // The player steps up to the lock until their eyes are this far from it, measured along the floor.
    const float StandDistance = 0.75f;

    /// <summary>The player puts the key in and turns it, then it stays in the lock. They can't move meanwhile.</summary>
    public IEnumerator Turn(KeyItem key)
    {
        ReachingHand hand = ReachingHand.Current;
        if (hand == null)
        {
            Play();
            yield return new WaitForSeconds(unlockTime);
            yield break;
        }
        // Hand and key both point into the lock. The key's shank points along its own -z and its teeth along -x: teeth down.
        Vector3 inward = transform.forward;
        Vector3 home = transform.position - inward * (key.TipDistance - keyDepth + key.BowDistance);
        Vector3 ready = home - inward * (keyDepth + 0.03f);
        Quaternion upright = Quaternion.LookRotation(inward, Vector3.up);
        var held = new Pose(ready, upright);
        // The player watches their own hand.
        var player = hand.GetComponentInParent<FirstPersonController>();
        var body = player.GetComponent<CharacterController>();
        player.InputBlocked = true;
        float bow = key.BowDistance;
        key.transform.SetParent(hand.Take(ReachingHand.Shape.Key, () => held, reachTime), false);
        key.transform.SetLocalPositionAndRotation(Vector3.forward * bow, Quaternion.LookRotation(Vector3.back, Vector3.right));
        key.SetVisible(true);
        Vector3 away = home - hand.transform.position;
        away.y = 0f;
        // Fast enough to be there when the hand is, however far off they were.
        float pace = Mathf.Max(1.6f, (away.magnitude - StandDistance) / reachTime);
        while (!hand.IsTouching)
        {
            Vector3 gap = home - hand.transform.position;
            gap.y = 0f;
            body.Move(gap.normalized * Mathf.Clamp(gap.magnitude - StandDistance, 0f, pace * Time.deltaTime) + Vector3.down * 0.005f);
            player.TurnTowards(home, 110f * Time.deltaTime);
            yield return null;
        }
        Play();
        for (float t = 0f; t < unlockTime; t += Time.deltaTime)
        {
            float push = Mathf.SmoothStep(0f, 1f, t / 0.35f);
            float twist = Mathf.SmoothStep(0f, 1f, (t - 0.72f) / 0.4f);
            held = new Pose(Vector3.Lerp(ready, home, push), Quaternion.AngleAxis(-90f * twist, inward) * upright);
            player.TurnTowards(home, 110f * Time.deltaTime);
            yield return null;
        }
        // It stays in the lock and moves with the door or drawer.
        key.transform.SetParent(transform, true);
        hand.Release();
        player.InputBlocked = false;
    }

    void Play()
    {
        if (sound != null)
            AudioSource.PlayClipAtPoint(sound, transform.position, volume);
    }
}
