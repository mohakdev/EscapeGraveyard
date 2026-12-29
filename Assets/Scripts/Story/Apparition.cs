using System;
using System.Collections;
using UnityEngine;
using UnityEngine.UI;

/// <summary>Somebody stands far off among the graves with their back to the player. The player looks, the night goes silent, they blink:
/// it is much nearer and facing them. They blink again, and nobody is there. It only ever moves behind closed eyes. Happens once.
/// Goes on an empty object in the middle of the area the player has to be in.</summary>
public class Apparition : MonoBehaviour
{
    [Header("When")]
    [Tooltip("The figure stands there only during this chapter, and only until it has been seen.")]
    [SerializeField] Chapter chapter = Chapter.LockedGate;
    [Tooltip("The area the player has to be in, in metres, with this object in the middle.")]
    [SerializeField] Vector3 area = new Vector3(6f, 4f, 6f);
    [Tooltip("How near the middle of their view it has to be, in degrees to either side.")]
    [SerializeField] float viewAngle = 22f;
    [Tooltip("How far away it has to be, in metres: at least, and at most. Nearer than the first, it isn't there.")]
    [SerializeField] Vector2 farRange = new Vector2(8f, 13.5f);

    [Header("The figure")]
    [Tooltip("Where this stands is where it is first seen.")]
    [SerializeField] Transform figure;
    [SerializeField] Transform head;
    [Tooltip("How its head hangs while its back is turned, in degrees.")]
    [SerializeField] Vector3 farHead = new Vector3(20f, 0f, 0f);
    [Tooltip("How its head hangs once it faces them, in degrees.")]
    [SerializeField] Vector3 nearHead = new Vector3(10f, 0f, 12f);
    [Tooltip("How near it comes, in metres: never nearer than the first, and no further than the second if something is in the way.")]
    [SerializeField] Vector2 nearRange = new Vector2(4.5f, 6.5f);

    [Header("Timing, in seconds")]
    [Tooltip("How long they see its back.")]
    [SerializeField] float farTime = 0.9f;
    [Tooltip("How long they see its face. Too long, and it can be studied.")]
    [SerializeField] float nearTime = 0.55f;
    [SerializeField] float blinkTime = 0.26f;
    [Tooltip("From the last blink until they speak.")]
    [SerializeField] float shockTime = 1f;

    [Header("The player")]
    [SerializeField] FirstPersonController player;
    [SerializeField] PlayerInteractor interactor;
    [SerializeField] PlayerFear fear;
    [Tooltip("How frightened it leaves them, 0 to 1.")]
    [SerializeField, Range(0f, 1f)] float fright = 0.85f;
    [Tooltip("Full-screen image with the Eyelids material.")]
    [SerializeField] Graphic eyelids;

    [Header("Sound and words")]
    [Tooltip("Played as their eyes open and it is near. Until then there is only silence.")]
    [SerializeField] AudioClip sound;
    [SerializeField, Range(0f, 1f)] float volume = 0.8f;
    [SerializeField] Dialogue dialogue;
    [Tooltip("The number of the line they say.")]
    [SerializeField] int line = 3;
    [SerializeField] ObjectiveLine objective;

    // The room its body needs, in metres.
    const float BodyRadius = 0.35f, BodyTop = 2.2f;

    static readonly int OpenId = Shader.PropertyToID("_Open");

    Transform eyes;
    Material lidsBefore, lids;
    float hush;
    bool started, holding, hushing;

    string DoneId => "Scared: " + name;

    void Awake()
    {
        eyes = interactor.transform;
        figure.gameObject.SetActive(false);
    }

    void Update()
    {
        if (started)
            return;
        float distance = Flat(figure.position - eyes.position).magnitude;
        bool here = Story.Chapter == chapter && !Story.Has(DoneId) && distance >= farRange.x;
        if (figure.gameObject.activeSelf != here)
        {
            figure.gameObject.SetActive(here);
            head.localRotation = Quaternion.Euler(farHead);
        }
        if (!here)
            return;
        // Its back is always to them, wherever they come from.
        figure.rotation = Quaternion.LookRotation(Flat(figure.position - eyes.position));
        if (player.InputBlocked || Dialogue.IsTalking || distance > farRange.y || !IsInArea() || !IsLooking()
            || !FindNearSpot(eyes.position, out Vector3 near))
            return;
        Story.Set(DoneId);
        StartCoroutine(Run(near));
    }

    static Vector3 Flat(Vector3 v) => new Vector3(v.x, 0f, v.z);

    bool IsInArea() => new Bounds(transform.position, area).Contains(player.transform.position);

    bool IsLooking() => Vector3.Angle(Flat(eyes.forward), Flat(head.position - eyes.position)) < viewAngle
        && IsClear(eyes.position, head.position);

    static bool IsClear(Vector3 from, Vector3 to) => !Physics.Linecast(from, to, ~0, QueryTriggerInteraction.Ignore);

    /// <summary>Clear ground between the player and the figure where its face would be in plain view, as near as it may come.</summary>
    bool FindNearSpot(Vector3 from, out Vector3 spot)
    {
        Vector3 ahead = Flat(figure.position - from).normalized;
        float headHeight = head.position.y - figure.position.y;
        for (float distance = nearRange.x; distance <= nearRange.y; distance += 0.25f)
        {
            for (int i = 0; i < 7; i++)
            {
                // Straight ahead first, then further and further to either side.
                float angle = (i + 1) / 2 * (i % 2 == 0 ? 6f : -6f);
                Vector3 above = from + Quaternion.Euler(0f, angle, 0f) * ahead * distance + Vector3.up;
                if (!Physics.Raycast(above, Vector3.down, out RaycastHit ground, 5f, ~0, QueryTriggerInteraction.Ignore))
                    continue;
                spot = ground.point;
                // On the ground, not up on a tomb.
                if (Mathf.Abs(from.y - spot.y - 1.7f) > 0.45f)
                    continue;
                if (Physics.CheckCapsule(spot + Vector3.up * (BodyRadius + 0.25f), spot + Vector3.up * BodyTop, BodyRadius, ~0, QueryTriggerInteraction.Ignore))
                    continue;
                if (IsClear(from, spot + Vector3.up * headHeight))
                    return true;
            }
        }
        spot = default;
        return false;
    }

    IEnumerator Run(Vector3 near)
    {
        started = holding = hushing = true;
        // They freeze, so a quick turn can't carry the view past it.
        player.InputBlocked = true;
        interactor.Allowed = false;
        WindController.Hush = hush = 1f;
        fear.Fear = Mathf.Max(fear.Fear, fright * 0.4f);
        lidsBefore = eyelids.material;
        lids = new Material(lidsBefore);
        eyelids.material = lids;

        yield return Stare(farTime);
        yield return Blink(() =>
        {
            figure.SetPositionAndRotation(near, Quaternion.LookRotation(Flat(eyes.position - near)));
            head.localRotation = Quaternion.Euler(nearHead);
            fear.Fear = Mathf.Max(fear.Fear, fright);
            if (sound != null)
                AudioSource.PlayClipAtPoint(sound, eyes.position, volume);
        });
        yield return Stare(nearTime);
        yield return Blink(() => figure.gameObject.SetActive(false));

        // They can move again at once: the way to be sure nobody is there is to look.
        Release();
        fear.Gasp();
        yield return new WaitForSeconds(shockTime);
        dialogue.Say(line);
        while (Dialogue.IsTalking)
            yield return null;
        objective.ShowAgain();

        // The night stays silent until the story moves on, and then the crickets dare to start again.
        while (Story.Chapter == chapter)
            yield return null;
        yield return new WaitForSeconds(3f);
        // Another scene may have taken over the silence by now. Then it is theirs to end.
        for (float t = 0f; t < 6f && Mathf.Approximately(WindController.Hush, hush); t += Time.deltaTime)
        {
            WindController.Hush = hush = 1f - t / 6f;
            yield return null;
        }
        EndHush();
        enabled = false;
    }

    IEnumerator Stare(float seconds)
    {
        for (float t = 0f; t < seconds; t += Time.deltaTime)
        {
            LookAtIt();
            yield return null;
        }
    }

    // Whatever changes, changes while the eyes are shut.
    IEnumerator Blink(Action whileShut)
    {
        bool shut = false;
        eyelids.gameObject.SetActive(true);
        for (float t = 0f; t < blinkTime || !shut; t += Time.deltaTime)
        {
            float k = t / blinkTime;
            float open = Mathf.Clamp01(Mathf.Abs(k - 0.45f) * 3f - 0.35f);
            if (!shut && k >= 0.4f)
            {
                shut = true;
                open = 0f;
                whileShut();
            }
            lids.SetFloat(OpenId, open);
            LookAtIt();
            yield return null;
        }
        eyelids.gameObject.SetActive(false);
    }

    void LookAtIt()
    {
        if (figure.gameObject.activeSelf)
            player.TurnTowards(head.position + Vector3.down * 0.4f, 160f * Time.deltaTime);
    }

    // Puts everything back, also if the scene stops halfway.
    void OnDisable()
    {
        Release();
        EndHush();
    }

    void EndHush()
    {
        if (hushing && Mathf.Approximately(WindController.Hush, hush))
            WindController.Hush = 0f;
        hushing = false;
    }

    void Release()
    {
        if (!holding)
            return;
        holding = false;
        if (figure != null)
            figure.gameObject.SetActive(false);
        if (eyelids != null)
        {
            eyelids.gameObject.SetActive(false);
            eyelids.material = lidsBefore;
        }
        Destroy(lids);
        if (interactor != null)
            interactor.Allowed = true;
        if (player != null)
            player.InputBlocked = false;
    }

    void OnDrawGizmosSelected()
    {
        Gizmos.color = new Color(1f, 0.5f, 0.2f);
        Gizmos.DrawWireCube(transform.position, area);
    }
}
