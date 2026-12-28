using System.Collections;
using UnityEngine;
using UnityEngine.UI;

/// <summary>Somebody is far off among the graves, facing the player. The moment they look, the night goes silent and they strain to see;
/// its neck breaks sideways in a few jerks, they blink, and nobody is there. Happens once. Goes on an empty object in the middle of the area the player has to be in.</summary>
public class Apparition : MonoBehaviour
{
    [Header("When")]
    [Tooltip("The figure stands there only during this chapter, and only until it has been seen.")]
    [SerializeField] Chapter chapter = Chapter.LockedGate;
    [Tooltip("The area the player has to be in, in metres, with this object in the middle.")]
    [SerializeField] Vector3 area = new Vector3(6f, 4f, 6f);
    [Tooltip("How near the middle of their view it has to be, in degrees to either side.")]
    [SerializeField] float viewAngle = 22f;

    [Header("The figure")]
    [SerializeField] Transform figure;
    [SerializeField] Transform head;
    [Tooltip("How its head hangs at first, in degrees.")]
    [SerializeField] Vector3 headRest = new Vector3(14f, 0f, 7f);
    [Tooltip("Its neck breaks in these jerks. The times match the cracks in the sound.")]
    [SerializeField] Jerk[] jerks =
    {
        new Jerk { at = 0f, head = new Vector3(9f, 5f, -30f) },
        new Jerk { at = 0.28f, head = new Vector3(5f, 8f, -52f) },
        new Jerk { at = 0.46f, head = new Vector3(0f, 10f, -92f) },
    };

    [Header("Timing, in seconds")]
    [Tooltip("How long they see it. Too long, and it can be studied.")]
    [SerializeField] float seenTime = 1.3f;
    [Tooltip("From being seen until the first jerk.")]
    [SerializeField] float jerkAt = 0.45f;
    [SerializeField] float blinkTime = 0.26f;
    [Tooltip("From the blink until they speak.")]
    [SerializeField] float shockTime = 1f;

    [Header("The player")]
    [SerializeField] FirstPersonController player;
    [SerializeField] PlayerInteractor interactor;
    [SerializeField] PlayerFear fear;
    [Tooltip("How frightened it leaves them, 0 to 1.")]
    [SerializeField, Range(0f, 1f)] float fright = 0.85f;
    [Tooltip("How far their view narrows as they strain to see it, in degrees. It is far away and has no light of its own.")]
    [SerializeField] float strain = 26f;
    [Tooltip("Full-screen image with the Eyelids material.")]
    [SerializeField] Graphic eyelids;

    [Header("Sound and words")]
    [Tooltip("Played the moment they see it.")]
    [SerializeField] AudioClip sound;
    [SerializeField, Range(0f, 1f)] float volume = 0.8f;
    [Tooltip("Its neck breaking, played at the first jerk. Close to the ear, however far off it is.")]
    [SerializeField] AudioClip jerkSound;
    [SerializeField, Range(0f, 1f)] float jerkVolume = 1f;
    [SerializeField] Dialogue dialogue;
    [Tooltip("The number of the line they say.")]
    [SerializeField] int line = 3;
    [SerializeField] ObjectiveLine objective;

    [System.Serializable]
    struct Jerk
    {
        [Tooltip("Seconds after the first jerk.")]
        public float at;
        [Tooltip("How its head hangs from then on, in degrees.")]
        public Vector3 head;
    }

    const float JerkTime = 0.045f;

    static readonly int OpenId = Shader.PropertyToID("_Open");

    Transform eyes;
    Camera view;
    float normalView;
    Material lidsBefore, lids;
    bool started, holding;

    string DoneId => "Scared: " + name;

    void Awake()
    {
        eyes = interactor.transform;
        view = eyes.GetComponent<Camera>();
        normalView = view.fieldOfView;
        figure.gameObject.SetActive(false);
    }

    void Update()
    {
        if (started)
            return;
        bool here = Story.Chapter == chapter && !Story.Has(DoneId);
        if (figure.gameObject.activeSelf != here)
        {
            figure.gameObject.SetActive(here);
            head.localRotation = Quaternion.Euler(headRest);
        }
        if (!here)
            return;
        // It is always facing them, wherever they come from.
        figure.rotation = Quaternion.LookRotation(Vector3.ProjectOnPlane(eyes.position - figure.position, Vector3.up));
        if (player.InputBlocked || Dialogue.IsTalking || !IsInArea() || !IsLooking())
            return;
        Story.Set(DoneId);
        StartCoroutine(Run());
    }

    bool IsInArea() => new Bounds(transform.position, area).Contains(player.transform.position);

    bool IsLooking()
    {
        Vector3 there = head.position - eyes.position;
        return Vector3.Angle(Vector3.ProjectOnPlane(eyes.forward, Vector3.up), Vector3.ProjectOnPlane(there, Vector3.up)) < viewAngle
            && !Physics.Raycast(eyes.position, there, there.magnitude - 0.5f, ~0, QueryTriggerInteraction.Ignore);
    }

    IEnumerator Run()
    {
        started = holding = true;
        // They freeze, so a quick turn can't carry the view past it.
        player.InputBlocked = true;
        interactor.Allowed = false;
        WindController.Hush = 1f;
        if (sound != null)
            AudioSource.PlayClipAtPoint(sound, eyes.position, volume);
        fear.Fear = Mathf.Max(fear.Fear, fright);
        bool jerked = false;
        for (float t = 0f; t < seenTime; t += Time.deltaTime)
        {
            if (!jerked && t >= jerkAt)
            {
                jerked = true;
                if (jerkSound != null)
                    AudioSource.PlayClipAtPoint(jerkSound, eyes.position + (head.position - eyes.position).normalized, jerkVolume);
            }
            head.localRotation = HeadAt(t - jerkAt);
            view.fieldOfView = normalView - strain * Mathf.SmoothStep(0f, 1f, t / (jerkAt * 0.9f));
            player.TurnTowards(head.position + Vector3.down * 0.4f, 160f * Time.deltaTime);
            yield return null;
        }

        lidsBefore = eyelids.material;
        lids = new Material(lidsBefore);
        eyelids.material = lids;
        eyelids.gameObject.SetActive(true);
        for (float t = 0f; t < blinkTime; t += Time.deltaTime)
        {
            float k = t / blinkTime;
            lids.SetFloat(OpenId, Mathf.Clamp01(Mathf.Abs(k - 0.45f) * 3f - 0.35f));
            if (k >= 0.4f)
            {
                figure.gameObject.SetActive(false);
                view.fieldOfView = normalView;
            }
            yield return null;
        }
        // They can move again at once: the way to be sure nobody is there is to look.
        Release();
        fear.Gasp();
        yield return new WaitForSeconds(shockTime);
        dialogue.Say(line);
        while (Dialogue.IsTalking)
            yield return null;
        objective.ShowAgain();
        // The night stays silent for a while, and then the crickets dare to start again.
        yield return new WaitForSeconds(3f);
        for (float t = 0f; t < 6f; t += Time.deltaTime)
        {
            WindController.Hush = 1f - t / 6f;
            yield return null;
        }
        WindController.Hush = 0f;
        enabled = false;
    }

    // Each jerk is over in a moment, and in between it holds dead still.
    Quaternion HeadAt(float t)
    {
        Quaternion pose = Quaternion.Euler(headRest);
        foreach (Jerk jerk in jerks)
            pose = Quaternion.Slerp(pose, Quaternion.Euler(jerk.head), (t - jerk.at) / JerkTime);
        return pose;
    }

    // Puts everything back, also if the scene stops halfway.
    void OnDisable()
    {
        Release();
        WindController.Hush = 0f;
    }

    void Release()
    {
        if (!holding)
            return;
        holding = false;
        if (figure != null)
            figure.gameObject.SetActive(false);
        if (view != null)
            view.fieldOfView = normalView;
        if (lids != null)
        {
            if (eyelids != null)
            {
                eyelids.gameObject.SetActive(false);
                eyelids.material = lidsBefore;
            }
            Destroy(lids);
        }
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
