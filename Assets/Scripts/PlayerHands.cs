using UnityEngine;

/// <summary>Moves the first-person arms: they sway with the step, breathe while standing still and lag behind quick turns
/// together with the flashlight beam. Must sit under the camera.</summary>
[DefaultExecutionOrder(10)] // after Flashlight has turned the beam
public class PlayerHands : MonoBehaviour
{
    [SerializeField] CharacterController controller;
    [Tooltip("The flashlight. The arms trail behind the view with it.")]
    [SerializeField] Light flashlight;
    [Tooltip("Small light that shows the hands while the flashlight is on, like light spilling back from the torch.")]
    [SerializeField] Light spill;
    [Tooltip("The empty hand, which swings a little more than the one holding the torch.")]
    [SerializeField] Transform freeHand;
    [Tooltip("Shown once the player has the flashlight: the hand that holds it, and the flashlight itself.")]
    [SerializeField] GameObject[] withFlashlight = {};
    [Tooltip("The right hand until then, empty.")]
    [SerializeField] Transform emptyRightHand;

    [Header("Movement")]
    [Tooltip("Metres walked per full left-right step cycle.")]
    [SerializeField] float strideLength = 2.6f;
    [SerializeField] float stepSway = 0.006f;
    [SerializeField] float breathing = 0.0012f;
    [Tooltip("Most the arms may trail behind the view, in degrees.")]
    [SerializeField] float maxLag = 6f;

    // Far enough down to be out of view.
    const float LoweredDistance = 0.3f;

    Vector3 restPosition, freeRestPosition, emptyRestPosition;
    float stride, effort, fall;

    /// <summary>0 held up as normal, 1 out of sight below the view. For cutscenes.</summary>
    public float Lowered { get; set; }

    /// <summary>The same for the empty hand alone, while <see cref="ReachingHand"/> uses it for something.</summary>
    public float FreeHandLowered { get; set; }

    void Awake()
    {
        restPosition = transform.localPosition;
        freeRestPosition = freeHand.localPosition;
        emptyRestPosition = emptyRightHand.localPosition;
        ShowRightHand();
    }

    void ShowRightHand()
    {
        bool held = Flashlight.IsHeld;
        if (emptyRightHand.gameObject.activeSelf != held)
            return;
        emptyRightHand.gameObject.SetActive(!held);
        foreach (GameObject part in withFlashlight)
            part.SetActive(held);
    }

    void LateUpdate()
    {
        ShowRightHand();
        Vector3 velocity = controller.velocity;
        float speed = new Vector2(velocity.x, velocity.z).magnitude;
        float blend = 1f - Mathf.Exp(-8f * Time.deltaTime);
        // About 1 when walking and 1.75 when sprinting.
        effort = Mathf.Lerp(effort, controller.isGrounded ? speed / 4f : 0f, blend);
        fall = Mathf.Lerp(fall, controller.isGrounded ? 0f : Mathf.Clamp(-velocity.y, -5f, 5f) * 0.002f, blend);
        stride = Mathf.Repeat(stride + speed * Time.deltaTime / strideLength, 1f);

        float phase = stride * Mathf.PI * 2f;
        // The hands swing side to side once per cycle and dip twice, once for each foot.
        var step = new Vector3(Mathf.Sin(phase), -Mathf.Abs(Mathf.Cos(phase)), 0f) * (stepSway * effort);
        float breath = Mathf.Sin(Time.time * 1.6f) * breathing;
        transform.localPosition = restPosition + step + Vector3.up * (breath + fall - Lowered * LoweredDistance);
        freeHand.localPosition = freeRestPosition + new Vector3(0f, breath - FreeHandLowered * LoweredDistance / transform.localScale.y, Mathf.Sin(phase) * stepSway * effort * 2f);
        // Arms swing opposite ways.
        emptyRightHand.localPosition = emptyRestPosition + new Vector3(0f, breath, -Mathf.Sin(phase) * stepSway * effort * 2f);

        Quaternion beam = flashlight.transform.localRotation;
        transform.localRotation = Quaternion.RotateTowards(Quaternion.identity, beam, Mathf.Min(maxLag, Quaternion.Angle(Quaternion.identity, beam) * 0.5f));

        if (spill != null)
            spill.enabled = flashlight.enabled;
    }
}
