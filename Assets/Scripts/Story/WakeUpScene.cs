using System;
using System.Collections;
using UnityEngine;
using UnityEngine.Events;
using UnityEngine.InputSystem;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using UnityEngine.UI;

/// <summary>Scene 1: the player's eyes open, they look round from where they lie, sit up and stand, and then have control.
/// The Player object must stand where the scene ends.</summary>
public class WakeUpScene : MonoBehaviour
{
    [Serializable]
    public struct Look
    {
        [Tooltip("Where the eyes are and which way they look. Empty means standing up, ready to play.")]
        public Transform pose;
        [Tooltip("Seconds to get there.")]
        public float moveTime;
        [Tooltip("Seconds to stay.")]
        public float holdTime;
        [Tooltip("Played as the move starts.")]
        public AudioClip sound;
    }

    [Tooltip("Off starts the game with the player already standing. Handy while working on other things.")]
    [SerializeField] bool playOnStart = true;
    [Tooltip("Seconds of holding Interact that skip the scene. 0 turns skipping off.")]
    [SerializeField] float holdToSkip = 1f;

    [Header("Eyes")]
    [Tooltip("Full-screen image with the Eyelids material.")]
    [SerializeField] Graphic eyelids;
    [Tooltip("How far the eyes are open over time, in seconds: 0 shut, 1 wide open. Dips are blinks.")]
    [SerializeField] AnimationCurve open = new AnimationCurve(new Keyframe(0f, 0f), new Keyframe(6f, 1f));
    [Tooltip("Seconds until the first blur has cleared.")]
    [SerializeField] float blurTime = 8f;

    [Header("Movement")]
    [Tooltip("In order. The first is where the player wakes, the last should have no pose.")]
    [SerializeField] Look[] looks;
    [Tooltip("Optional: the player's own body, seen while they lie and sit. It has one pose for each look.")]
    [SerializeField] WakingBody body;

    [Header("Player")]
    [SerializeField] FirstPersonController player;
    [SerializeField] PlayerInteractor interactor;
    [SerializeField] PlayerHands hands;
    [SerializeField] Flashlight flashlight;
    [Tooltip("How frightened the player wakes, 0 to 1. Gives them heavy breathing.")]
    [SerializeField, Range(0f, 1f)] float fear = 0.4f;
    [Tooltip("Ringing ears, played while the eyes are shut.")]
    [SerializeField] AudioClip ringing;

    [Tooltip("Lamps that must not black out during the scene.")]
    [SerializeField] FlickerLight[] steadyLamps = {};
    [Tooltip("The lamp they wake up under. On for the scene even if it starts switched off, then it fails as the player gets control.")]
    [SerializeField] FlickerLight failingLamp;
    [SerializeField] AudioClip failSound;

    [Tooltip("Hook the waking voice lines in here.")]
    [SerializeField] UnityEvent onStarted = new UnityEvent();
    [Tooltip("Runs when the player gets control.")]
    [SerializeField] UnityEvent onFinished = new UnityEvent();

    static readonly int OpenId = Shader.PropertyToID("_Open");

    Transform eyes;
    Light torch;
    Material lids;
    Volume blur;
    VolumeProfile profile;
    AudioSource sounds;
    InputAction interact;
    Vector3 standing;
    float started, held;

    /// <summary>True while the scene is running.</summary>
    public bool IsPlaying { get; private set; }

    void Awake()
    {
        // A saved game carries on from where the player was.
        playOnStart &= !Story.IsContinued;
        eyelids.gameObject.SetActive(playOnStart);
        if (body != null)
            body.gameObject.SetActive(playOnStart);
        if (!playOnStart)
            return;
        lids = new Material(eyelids.material);
        lids.SetFloat(OpenId, 0f);
        eyelids.material = lids;
    }

    void Start()
    {
        if (playOnStart)
            StartCoroutine(Run());
    }

    void OnDestroy()
    {
        if (lids != null)
            Destroy(lids);
        ClearBlur();
    }

    IEnumerator Run()
    {
        IsPlaying = true;
        eyes = interactor.transform;
        standing = eyes.localPosition;
        interact = InputSystem.actions.FindAction("Player/Interact", throwIfNotFound: true);
        torch = flashlight.GetComponent<Light>();
        player.InputBlocked = true;
        interactor.Allowed = false;
        flashlight.enabled = false;
        torch.enabled = false;
        hands.Lowered = 1f;
        SetSteady(true);
        if (failingLamp != null)
            failingLamp.On = true;
        MakeBlur();
        sounds = gameObject.AddComponent<AudioSource>();
        sounds.spatialBlend = 0f;
        if (ringing != null)
            sounds.PlayOneShot(ringing);
        if (eyes.TryGetComponent(out PlayerFear breath))
            breath.Fear = fear;
        started = Time.time;
        onStarted.Invoke();

        Pose(looks[0], out Vector3 fromPosition, out Quaternion fromRotation);
        for (int i = 0; i < looks.Length && !Skipped(); i++)
        {
            Look look = looks[i];
            if (look.sound != null)
                sounds.PlayOneShot(look.sound);
            float total = look.moveTime + look.holdTime;
            for (float t = 0f; t < total && !Skipped(); t += Time.deltaTime)
            {
                Pose(look, out Vector3 position, out Quaternion rotation);
                float k = look.moveTime <= 0f ? 1f : Mathf.SmoothStep(0f, 1f, t / look.moveTime);
                // A slow, uneven drift keeps the head from feeling like a camera on rails. Gone once standing.
                float loose = look.pose != null ? 1f : 1f - k;
                Quaternion drift = Quaternion.Euler(Mathf.Sin(Time.time * 1.1f) * 0.8f * loose, Mathf.Sin(Time.time * 0.7f) * 1.1f * loose, Mathf.Sin(Time.time * 0.9f) * 0.9f * loose);
                eyes.SetPositionAndRotation(Vector3.Lerp(fromPosition, position, k), Quaternion.Slerp(fromRotation, rotation, k) * drift);
                if (look.pose == null)
                    hands.Lowered = 1f - k;
                if (body != null)
                    body.Move(Mathf.Max(i - 1, 0), i, k, player.transform);
                ShowEyes();
                held = interact.IsPressed() ? held + Time.deltaTime : 0f;
                yield return null;
            }
            Pose(look, out fromPosition, out fromRotation);
        }
        Finish();
    }

    bool Skipped() => holdToSkip > 0f && held >= holdToSkip;

    void Pose(Look look, out Vector3 position, out Quaternion rotation)
    {
        Transform body = player.transform;
        position = look.pose != null ? look.pose.position : body.TransformPoint(standing);
        rotation = look.pose != null ? look.pose.rotation : body.rotation;
    }

    void ShowEyes()
    {
        float t = Time.time - started;
        lids.SetFloat(OpenId, Mathf.Clamp01(open.Evaluate(t)));
        blur.weight = 1f - Mathf.SmoothStep(0f, 1f, t / Mathf.Max(blurTime, 0.01f));
    }

    void Finish()
    {
        eyes.localPosition = standing;
        eyes.localRotation = Quaternion.identity;
        hands.Lowered = 0f;
        if (body != null)
            body.gameObject.SetActive(false);
        flashlight.enabled = true;
        torch.enabled = Flashlight.IsHeld;
        eyelids.gameObject.SetActive(false);
        ClearBlur();
        SetSteady(false);
        interactor.Allowed = true;
        player.InputBlocked = false;
        IsPlaying = false;
        if (failingLamp != null)
        {
            failingLamp.Fail();
            if (failSound != null)
                AudioSource.PlayClipAtPoint(failSound, failingLamp.transform.position);
        }
        onFinished.Invoke();
    }

    void SetSteady(bool steady)
    {
        foreach (FlickerLight lamp in steadyLamps)
            if (lamp != null)
                lamp.Steady = steady;
    }

    void MakeBlur()
    {
        profile = ScriptableObject.CreateInstance<VolumeProfile>();
        var focus = profile.Add<DepthOfField>();
        focus.mode.Override(DepthOfFieldMode.Gaussian);
        focus.gaussianStart.Override(0f);
        focus.gaussianEnd.Override(0.1f);
        focus.gaussianMaxRadius.Override(1.5f);
        focus.highQualitySampling.Override(true);
        profile.Add<ColorAdjustments>().postExposure.Override(1.2f);
        profile.Add<ChromaticAberration>().intensity.Override(1f);
        blur = new GameObject("Waking Blur").AddComponent<Volume>();
        blur.transform.SetParent(transform, false);
        blur.isGlobal = true;
        blur.priority = 90f;
        blur.sharedProfile = profile;
    }

    void ClearBlur()
    {
        if (blur != null)
            Destroy(blur.gameObject);
        if (profile == null)
            return;
        foreach (VolumeComponent part in profile.components)
            Destroy(part);
        Destroy(profile);
    }
}
