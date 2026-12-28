using System.Collections;
using UnityEngine;
using UnityEngine.InputSystem;

/// <summary>Cutscene: the player has just finished with a page, and a shut door beside them creaks open by itself. They turn to it, back
/// away and watch. Happens once. Goes on an empty object.</summary>
public class OpensByItself : MonoBehaviour
{
    [Header("When")]
    [Tooltip("Using this sets it off, as soon as the player has finished reading.")]
    [SerializeField] Interactable page;
    [Tooltip("Only if the story has got exactly this far by then.")]
    [SerializeField] Chapter chapter = Chapter.GuardRoom;

    [Header("The door")]
    [SerializeField] Openable door;
    [Tooltip("How far open it is over time, in seconds: 0 shut, 1 wide open. Follows the creaks in the sound.")]
    [SerializeField] AnimationCurve opening = new AnimationCurve(new Keyframe(0f, 0f), new Keyframe(5f, 1f));
    [SerializeField] AudioClip sound;
    [Tooltip("Lamps that gutter as the latch lifts.")]
    [SerializeField] FlickerLight[] lamps = {};

    [Header("The player")]
    [SerializeField] FirstPersonController player;
    [SerializeField] PlayerInteractor interactor;
    [SerializeField] PlayerHands hands;
    [SerializeField] PlayerFear fear;
    [Tooltip("Where they look: in the doorway, at eye height.")]
    [SerializeField] Transform lookAt;
    [Tooltip("They back away until they are this far from it, in metres.")]
    [SerializeField] float watchFrom = 2.6f;
    [SerializeField] float stepSpeed = 0.9f;
    [Tooltip("How fast they turn to it, in degrees per second.")]
    [SerializeField] float turnSpeed = 150f;
    [Tooltip("How far their view narrows on the dark inside, in degrees.")]
    [SerializeField] float strain = 10f;
    [SerializeField, Range(0f, 1f)] float fright = 0.5f;

    [Header("Timing, in seconds")]
    [Tooltip("Of nothing at all, before the latch lifts.")]
    [SerializeField] float silence = 0.6f;
    [Tooltip("From the latch until they turn. They hear it first.")]
    [SerializeField] float turnDelay = 0.5f;
    [Tooltip("They go on looking this long after it has opened.")]
    [SerializeField] float linger = 0.7f;
    [Tooltip("Of holding Interact that give control back early. 0 turns skipping off.")]
    [SerializeField] float holdToSkip = 1f;

    CharacterController body;
    Camera view;
    float normalView;
    bool waiting, holding;

    string DoneId => "Seen: " + name;

    void Awake()
    {
        body = player.GetComponent<CharacterController>();
        view = interactor.GetComponent<Camera>();
        normalView = view.fieldOfView;
    }

    void OnEnable() => page.OnInteract.AddListener(OnUsed);

    void OnDisable()
    {
        page.OnInteract.RemoveListener(OnUsed);
        Release();
        WindController.Hush = 0f;
        waiting = false;
    }

    void OnUsed()
    {
        if (waiting || Story.Has(DoneId) || Story.Chapter > chapter)
            return;
        waiting = true;
        StartCoroutine(Run());
    }

    IEnumerator Run()
    {
        // They left it open earlier. It falls shut while they are reading.
        door.SetOpen(false);
        yield return null;
        while (BookReader.IsOpen || player.InputBlocked || Dialogue.IsTalking || door.IsMoving)
            yield return null;
        waiting = false;
        if (Story.Chapter != chapter || door.IsOpen)
            yield break;

        Story.Set(DoneId);
        holding = true;
        player.InputBlocked = true;
        interactor.Allowed = false;
        WindController.Hush = 1f;
        InputAction interact = InputSystem.actions.FindAction("Player/Interact", throwIfNotFound: true);
        float held = 0f;
        yield return new WaitForSeconds(silence);

        door.OpenAlong(opening, sound);
        float end = opening[opening.length - 1].time;
        for (float t = 0f; t < end + linger && (holdToSkip <= 0f || held < holdToSkip); t += Time.deltaTime)
        {
            foreach (FlickerLight lamp in lamps)
                lamp.Out = t < 0.09f || (t > 0.16f && t < 0.34f);
            // The heart starts as the door does.
            fear.Fear = Mathf.Max(fear.Fear, fright * Mathf.Clamp01(t / 1.5f));
            float turned = Mathf.SmoothStep(0f, 1f, (t - turnDelay) / 0.5f);
            player.TurnTowards(lookAt.position, turnSpeed * turned * Time.deltaTime);
            hands.Lowered = Mathf.MoveTowards(hands.Lowered, 1f, Time.deltaTime * 1.5f);
            Vector3 away = Vector3.ProjectOnPlane(player.transform.position - lookAt.position, Vector3.up);
            if (away.magnitude < watchFrom)
                body.Move(away.normalized * (stepSpeed * Mathf.SmoothStep(0f, 1f, (t - turnDelay - 0.6f) / 0.8f) * Time.deltaTime));
            view.fieldOfView = normalView - strain * Mathf.SmoothStep(0f, 1f, t / end);
            held = interact.IsPressed() ? held + Time.deltaTime : 0f;
            yield return null;
        }

        // Control comes back at once, and the rest eases off behind it.
        float low = hands.Lowered, narrow = normalView - view.fieldOfView;
        Release();
        for (float t = 0f; t < 5f; t += Time.deltaTime)
        {
            hands.Lowered = low * Mathf.SmoothStep(1f, 0f, t / 0.6f);
            view.fieldOfView = normalView - narrow * Mathf.SmoothStep(1f, 0f, t / 0.8f);
            WindController.Hush = 1f - t / 5f;
            yield return null;
        }
        hands.Lowered = 0f;
        view.fieldOfView = normalView;
        WindController.Hush = 0f;
    }

    // Puts everything back, also if the scene stops halfway.
    void Release()
    {
        if (!holding)
            return;
        holding = false;
        foreach (FlickerLight lamp in lamps)
            if (lamp != null)
                lamp.Out = false;
        if (hands != null)
            hands.Lowered = 0f;
        if (view != null)
            view.fieldOfView = normalView;
        if (interactor != null)
            interactor.Allowed = true;
        if (player != null)
            player.InputBlocked = false;
    }

    void OnDrawGizmosSelected()
    {
        if (lookAt == null)
            return;
        Gizmos.color = new Color(1f, 0.5f, 0.2f);
        Gizmos.DrawWireSphere(lookAt.position, watchFrom);
    }
}
