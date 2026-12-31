using UnityEngine;

/// <summary>The man at the door: he stands in front of it with the crowbar across his body, comes straight in through the opening and strikes. That takes half a second.</summary>
public class Attacker : MonoBehaviour
{
    [SerializeField] Transform head;
    [Tooltip("Holds the crowbar up as modelled. Turns at the shoulder.")]
    [SerializeField] Transform strikingArm;
    [SerializeField] Transform otherArm;
    [Tooltip("Where he is waiting, on the porch in the middle of the opening, and where he stands as the blow lands. The straight line between them has to stay clear of the frame: he is as wide as the door.")]
    [SerializeField] Transform waiting, striking;
    [Tooltip("Seconds until he has got there.")]
    [SerializeField] float lunge = 0.36f;
    [Tooltip("Seconds from his first movement until the blow lands.")]
    [SerializeField] float hitAt = 0.56f;
    [Tooltip("Degrees his arms are turned while he waits: the crowbar low across his body, and the free hand down.")]
    [SerializeField] float ready = 135f, handDown = 50f;
    [Tooltip("Degrees the arm is drawn back first, and how far it comes over. He only lifts it once he is through, or the crowbar would hit the frame.")]
    [SerializeField] float drawBack = -24f, comeOver = 80f;
    [Tooltip("When he starts to lift it, as a part of Lunge.")]
    [SerializeField, Range(0f, 1f)] float lift = 0.3f;
    [Tooltip("Degrees the arm swings inwards on the way, across the player's view.")]
    [SerializeField] float across = 30f;
    [Tooltip("Degrees he keeps that elbow in until he strikes, so that it gets through the door.")]
    [SerializeField] float tuck = 28f;
    [Tooltip("Degrees his whole body pitches forward as he strikes, so that the blow has his weight behind it.")]
    [SerializeField] float lean = 4f;
    [Tooltip("How far he ducks on the way in, in metres.")]
    [SerializeField] float duck = 0.05f;
    [Tooltip("Degrees his free hand comes up, at the player's collar.")]
    [SerializeField] float grab = -20f;

    Quaternion strikingRest, otherRest, headRest;

    /// <summary>Seconds from his first movement until the blow lands.</summary>
    public float HitAt => hitAt;

    public Vector3 Face => head.position;

    void Awake()
    {
        strikingRest = strikingArm.localRotation;
        otherRest = otherArm.localRotation;
        headRest = head.localRotation;
    }

    /// <summary>Puts him where he is at this moment. At 0 he stands and waits.</summary>
    /// <param name="eyes">What he is looking at.</param>
    public void Show(float time, Vector3 eyes)
    {
        float k = 1f - Mathf.Pow(1f - Mathf.Clamp01(time / lunge), 2.2f);
        Vector3 place = Vector3.Lerp(waiting.position, striking.position, k);
        float back = Mathf.SmoothStep(0f, 1f, time / (hitAt * 0.52f));
        float over = Mathf.Clamp01((time - hitAt * 0.55f) / (hitAt * 0.45f));
        float up = Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(lunge * lift, hitAt * 0.55f, time));
        place.y -= Mathf.Sin(k * Mathf.PI) * duck;
        transform.SetPositionAndRotation(place, Quaternion.Slerp(waiting.rotation, striking.rotation, k) * Quaternion.Euler(lean * over * over, 0f, 0f));
        strikingArm.localRotation = strikingRest * Quaternion.Euler(Mathf.Lerp(Mathf.Lerp(ready, drawBack, up), comeOver, over * over), 0f, Mathf.Lerp(tuck, across, over));
        otherArm.localRotation = otherRest * Quaternion.Euler(Mathf.Lerp(handDown, grab, back), 0f, 0f);
        Vector3 to = transform.InverseTransformDirection(eyes - head.position);
        float down = Mathf.Clamp(-Mathf.Atan2(to.y, to.z) * Mathf.Rad2Deg, -25f, 25f), round = Mathf.Clamp(Mathf.Atan2(to.x, to.z) * Mathf.Rad2Deg, -50f, 50f);
        head.localRotation = Quaternion.Euler(down, round, 0f) * headRest;
    }
}
