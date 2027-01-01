using System.Collections;
using UnityEngine;

/// <summary>The player lays something they carry in one of the vessels on the altar, whichever empty one they like. Goes on the vessels' parent,
/// once for each thing.</summary>
public class Offering : MonoBehaviour
{
    [Tooltip("The name of the PickUp they have to have.")]
    [SerializeField] string item = "Necklace";
    [SerializeField] string prompt = "Press E to lay the necklace in it";
    [SerializeField] Vessel[] vessels = {};

    [Header("What they lay in it")]
    [Tooltip("How it hangs from the hand. Pivot between the fingers. Something stiff shares the hand's axes: z points out of the fist, y up from the palm. Off in the scene.")]
    [SerializeField] Transform hanging;
    [Tooltip("How far it hangs down, in metres.")]
    [SerializeField] float hangs = 0.27f;
    [Tooltip("On for something stiff, which the hand lays in the bowl as it is: the first child of Hanging and of Laid is then the thing itself. Off for a chain, which gathers at the bottom.")]
    [SerializeField] bool stiff;
    [Tooltip("How it lies in a vessel. Shares the vessel's pivot, and its front (z) is turned to the player. Off in the scene.")]
    [SerializeField] Transform laid;

    [Tooltip("Where they look meanwhile: how far to the left of the vessel's rim and above it, in metres. Keeps their arm out of the way.")]
    [SerializeField] Vector2 lookBeside = new Vector2(0.03f, 0.24f);

    [Header("Timing, in seconds")]
    [SerializeField] float reachTime = 0.9f;
    [Tooltip("How long it hangs over the vessel before they let it down.")]
    [SerializeField] float hesitate = 0.45f;
    [Tooltip("How long it goes down for. The chain runs into the bowl for as long as this in its sound.")]
    [SerializeField] float lowerTime = 0.8f;

    [Header("Light and sound")]
    [Tooltip("They go out for a moment as it is let go.")]
    [SerializeField] FlickerLight[] lamps = {};
    [SerializeField] float darkFor = 0.7f;
    [SerializeField] AudioClip sound;
    [SerializeField, Range(0f, 1f)] float volume = 0.8f;

    // The player steps up to the altar until their eyes are this far from the vessel, measured along the floor.
    const float StandDistance = 0.62f;
    // How deep the bowl is, in metres.
    const float Bowl = 0.10f;

    // Something stiff is held this far above where it will lie, in metres, with its far end raised by so many degrees.
    const float Above = 0.17f, Raised = 14f;

    // How much of the torch's light is kept off the hand in front of it.
    const float Shaded = 0.985f;

    FirstPersonController player;
    bool laying;

    string PlacedId => "Placed: " + item;

    // Which vessel has it, for a saved game.
    string LaidId(Vessel vessel) => "Laid: " + item + " in " + vessel.name;

    public string Prompt => prompt;

    /// <summary>True while the player carries it and hasn't laid it down yet.</summary>
    public bool CanLay => !laying && Story.Has("Taken: " + item) && !Story.Has(PlacedId);

    void Start()
    {
        hanging.gameObject.SetActive(false);
        laid.gameObject.SetActive(false);
        if (!Story.Has(PlacedId))
            return;
        // Games saved while there was only the necklace know which vessel is full, but not of what.
        Vessel holder = System.Array.Find(vessels, vessel => Story.Has(LaidId(vessel))) ?? System.Array.Find(vessels, vessel => Story.Has(vessel.FilledId));
        if (holder != null)
            Show(holder, transform.forward);
    }

    /// <summary>The player lets it down into this vessel. They can't move meanwhile.</summary>
    public void Lay(Vessel vessel)
    {
        if (CanLay)
            StartCoroutine(LayIt(vessel));
    }

    IEnumerator LayIt(Vessel vessel)
    {
        ReachingHand hand = ReachingHand.Current;
        if (hand == null)
        {
            Finish(vessel, transform.forward);
            yield break;
        }
        laying = true;
        player = hand.GetComponentInParent<FirstPersonController>();
        var body = player.GetComponent<CharacterController>();
        player.InputBlocked = true;

        Transform eyes = hand.transform;
        Vector3 rim = vessel.Rim, towards = Flat(rim - eyes.position).normalized;
        // The hand points across, so that the arm stays to the left of what hangs from it.
        Quaternion wrist = Quaternion.LookRotation(Vector3.Cross(Vector3.up, towards) * 0.95f + towards * 0.35f + Vector3.down * 0.3f);
        Vector3 high = rim + Vector3.up * (hangs + 0.01f), low = rim + Vector3.up * 0.05f;
        Quaternion wristHigh = wrist, wristLow = wrist;
        if (stiff)
        {
            Pose lying = HandWhenLaid(vessel, -towards);
            low = lying.position;
            wristLow = lying.rotation;
            high = low + Vector3.up * Above;
            wrist = wristHigh = wristLow * Quaternion.Euler(-Raised, 0f, 0f);
        }
        Vector3 at = high;
        // They look over it and a little to the left. Looking straight at it, their own arm would cover it from below.
        Vector3 watch = rim - Vector3.Cross(Vector3.up, towards) * lookBeside.x + Vector3.up * lookBeside.y;
        Transform holder = hand.Take(ReachingHand.Shape.Key, () => new Pose(at, wrist), reachTime);
        hanging.gameObject.SetActive(true);

        // Swings a little, as a chain does when the hand that holds it isn't steady. Something stiff stays as it is held.
        void Hang(float t, float left, float swing)
        {
            if (stiff)
            {
                hanging.SetPositionAndRotation(holder.position, holder.rotation);
                return;
            }
            hanging.SetPositionAndRotation(holder.position, Quaternion.LookRotation(towards) * Quaternion.Euler(Mathf.Sin(t * 5.2f) * swing, 0f, Mathf.Sin(t * 4.1f) * swing));
            hanging.localScale = new Vector3(1f, left, 1f);
        }

        float time = 0f;
        for (float still = 0f; still < hesitate; time += Time.deltaTime)
        {
            if (hand.IsTouching)
                still += Time.deltaTime;
            Flashlight.Aside = Mathf.MoveTowards(Flashlight.Aside, Shaded, Time.deltaTime * 3f);
            Vector3 gap = Flat(rim - eyes.position);
            body.Move(gap.normalized * Mathf.Clamp(gap.magnitude - StandDistance, 0f, 1.8f * Time.deltaTime) + Vector3.down * 0.005f);
            player.TurnTowards(watch, 110f * Time.deltaTime);
            yield return null;
            Hang(time, 1f, Mathf.Lerp(9f, 2.5f, still / hesitate));
        }
        if (sound != null)
            AudioSource.PlayClipAtPoint(sound, rim, volume);
        for (float t = 0f; t < lowerTime; t += Time.deltaTime, time += Time.deltaTime)
        {
            float k = Mathf.SmoothStep(0f, 1f, t / lowerTime);
            at = Vector3.Lerp(high, low, k);
            wrist = Quaternion.Slerp(wristHigh, wristLow, k);
            player.TurnTowards(watch, 110f * Time.deltaTime);
            yield return null;
            // What has reached the bottom lies there: only the rest still hangs.
            float room = at.y - (rim.y - Bowl);
            Hang(time, Mathf.Clamp(room / hangs, 0.1f, 1f), 2.5f * (1f - k));
            if (!stiff && k > 0.72f && !laid.gameObject.activeSelf)
                Show(vessel, -towards);
        }
        hanging.gameObject.SetActive(false);
        Finish(vessel, -towards);
        hand.Release();
        SetLamps(false);
        yield return new WaitForSeconds(darkFor);
        SetLamps(true);
        player.InputBlocked = false;
        for (; Flashlight.Aside > 0f; Flashlight.Aside = Mathf.Max(0f, Flashlight.Aside - Time.deltaTime * 2f))
            yield return null;
        laying = false;
    }

    // Where the hand has to be for the thing in it to be exactly where it will lie, so that nothing jumps as it is let go.
    Pose HandWhenLaid(Vessel vessel, Vector3 front)
    {
        Transform held = hanging.GetChild(0), lies = laid.GetChild(0);
        Quaternion turn = Quaternion.LookRotation(Flat(front)), rotation = turn * lies.localRotation * Quaternion.Inverse(held.localRotation);
        return new Pose(vessel.transform.position + turn * lies.localPosition - rotation * held.localPosition, rotation);
    }

    void Finish(Vessel vessel, Vector3 front)
    {
        Show(vessel, front);
        Story.Set(LaidId(vessel));
        Story.Set(vessel.FilledId);
        Story.Set(PlacedId);
    }

    void Show(Vessel vessel, Vector3 front)
    {
        laid.gameObject.SetActive(true);
        laid.SetPositionAndRotation(vessel.transform.position, Quaternion.LookRotation(Flat(front)));
    }

    static Vector3 Flat(Vector3 v) => new Vector3(v.x, 0f, v.z);

    void SetLamps(bool on)
    {
        foreach (FlickerLight lamp in lamps)
            if (lamp != null)
                lamp.Out = !on;
    }

    // Puts everything back if the scene stops halfway.
    void OnDisable()
    {
        if (!laying)
            return;
        laying = false;
        Flashlight.Aside = 0f;
        SetLamps(true);
        if (hanging != null)
            hanging.gameObject.SetActive(false);
        if (ReachingHand.Current != null)
            ReachingHand.Current.Release();
        if (player != null)
            player.InputBlocked = false;
    }
}
