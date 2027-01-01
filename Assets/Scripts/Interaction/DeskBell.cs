using System.Collections;
using UnityEngine;

/// <summary>A bell on a counter. The player's hand comes down on its button and it rings, as often as they like. Nobody comes.</summary>
public class DeskBell : Interactable
{
    [Tooltip("The part that goes down. Its pivot is where it comes out of the dome.")]
    [SerializeField] Transform button;
    [Tooltip("From the button's pivot to its top, where the hand lands, in metres.")]
    [SerializeField] float buttonHeight = 0.016f;
    [Tooltip("How far the button goes down, in metres.")]
    [SerializeField] float travel = 0.007f;
    [Tooltip("How far the middle of the palm stays behind the button, towards the player, so that it is the fingers that press it, in metres.")]
    [SerializeField] float palmBehind = 0.1f;
    [SerializeField] float reachTime = 0.3f;
    [SerializeField] AudioClip sound;
    [SerializeField, Range(0f, 1f)] float volume = 0.8f;

    const float DownTime = 0.05f, UpTime = 0.12f;

    Vector3 up; // where the button rests
    bool reaching, holding;

    public override string Prompt => "Press E to ring the bell";
    public override bool CanInteract => !reaching;
    public override float AimPadding => 0.05f;
    public override float Reach => HandDoor.ArmReach;

    void Awake() => up = button.localPosition;

    protected override void Use() => StartCoroutine(Ring());

    IEnumerator Ring()
    {
        reaching = true;
        ReachingHand hand = ReachingHand.Current;
        if (hand != null)
        {
            // The palm faces down and the fingers point away from the player, from whichever side of the counter they reach over.
            Vector3 away = transform.position - hand.transform.position;
            away.y = 0f;
            away = away.sqrMagnitude > 0.0001f ? away.normalized : transform.forward;
            Quaternion flat = Quaternion.LookRotation(Vector3.down, away);
            Pose Spot() => new Pose(button.position + transform.up * buttonHeight - away * palmBehind, flat);
            holding = true;
            hand.Take(ReachingHand.Shape.Palm, Spot, reachTime);
            while (!hand.IsTouching)
                yield return null;
        }

        yield return Move(travel, DownTime);
        if (sound != null)
            AudioSource.PlayClipAtPoint(sound, transform.position, volume);
        LetGo();
        yield return Move(0f, UpTime);
        reaching = false;
    }

    IEnumerator Move(float depth, float time)
    {
        Vector3 from = button.localPosition, to = up + button.parent.InverseTransformVector(-transform.up * depth);
        for (float t = 0f; t < time; t += Time.deltaTime)
        {
            button.localPosition = Vector3.Lerp(from, to, t / time);
            yield return null;
        }
        button.localPosition = to;
    }

    void LetGo()
    {
        if (holding && ReachingHand.Current != null)
            ReachingHand.Current.Release();
        holding = false;
    }

    void OnDisable()
    {
        // Unity has stopped the coroutine, so nothing else would let go.
        LetGo();
        button.localPosition = up;
        reaching = false;
    }
}
