using System;
using System.Collections;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.SceneManagement;
using UnityEngine.Serialization;
using UnityEngine.UI;

/// <summary>Scene 0, before the graveyard: a man watches the late news at home, somebody knocks, and he opens the door. Runs the whole scene
/// from the first black to the last, and then loads the mortuary he wakes up in.</summary>
public class Prelude : MonoBehaviour
{
    [Tooltip("Loaded at the end. It must be in the build's scene list.")]
    [SerializeField] string nextScene = "Graveyard";
    [Tooltip("Seconds of holding Interact that skip the scene. 0 turns skipping off.")]
    [SerializeField] float holdToSkip = 1.5f;

    [Header("Player")]
    [SerializeField] FirstPersonController player;
    [SerializeField] PlayerInteractor interactor;
    [SerializeField] PlayerHands hands;
    [SerializeField] Dialogue dialogue;
    [Tooltip("Where his eyes are on the sofa, and which way he faces.")]
    [SerializeField] Transform seat;
    [Tooltip("Where he stands once he has got up, on the floor.")]
    [SerializeField] Transform stand;
    [Tooltip("Degrees he can turn to each side while he sits. 180 lets him look all the way round.")]
    [SerializeField] float seatRange = 180f;
    [Tooltip("His own legs. Only there while he sits.")]
    [SerializeField] GameObject legs;
    [Tooltip("In his hand. Off until he uses it.")]
    [SerializeField] GameObject remote;
    [Tooltip("Where the hand with the remote control goes, seen from the eyes.")]
    [SerializeField] Transform remotePose;
    [Tooltip("Field of view while he watches the television.")]
    [SerializeField] float watching = 44f;

    [Header("Screen")]
    [SerializeField] Graphic black;
    [SerializeField] Text hint;
    [SerializeField] Text objective;
    [SerializeField] string turnOnHint = "Press E to turn on the TV";
    [SerializeField] string openDoorObjective = "Open the door";
    [Tooltip("Off for the seconds of black at the end.")]
    [SerializeField] PauseMenu pauseMenu;

    [Header("House")]
    [SerializeField] Television television;
    [SerializeField] LitFromBehind curtain;
    [SerializeField] LitFromBehind doorGlass;
    [SerializeField] FlickerLight[] lamps = {};
    [Tooltip("Goes out as the front door opens, so that whoever comes has the light behind him.")]
    [SerializeField] FlickerLight hallLamp;
    [SerializeField] AudioClip lampFails;
    [Tooltip("The wall clock's second hand. Stops at the first knock.")]
    [SerializeField] Transform secondHand;
    [Tooltip("Always there from the start: rain, clock, fridge, dread.")]
    [SerializeField] AudioSource[] background = {};
    [Tooltip("Of those, the ones that fall silent at the first knock.")]
    [SerializeField] AudioSource[] stopsAtKnock = {};
    [Tooltip("Rises with the knocking.")]
    [SerializeField] AudioSource dread;
    [Tooltip("Lightning, off between flashes.")]
    [SerializeField] Light lightning;
    [SerializeField] AudioClip[] thunder = {};

    [Header("Outside")]
    [SerializeField] AudioSource street;
    [SerializeField] AudioClip vanArrives;
    [SerializeField] AudioClip steps;
    [Tooltip("Out on the porch.")]
    [SerializeField] AudioSource porch;
    [Tooltip("Heard through the open door.")]
    [SerializeField] AudioSource rainOutside;

    [Header("Door")]
    [SerializeField] DoorKnocks knocks;
    [SerializeField] HandDoor door;
    [Tooltip("How near he has to be for the knocking to stop, in metres.")]
    [SerializeField] float near = 1.8f;
    [Tooltip("Where he stands while the door swings open, on the floor.")]
    [SerializeField] Transform doorstep;
    [Tooltip("Seconds from the door's first movement until the man, who stands right in front of it, comes in. The door has to be nearly open by then.")]
    [FormerlySerializedAs("nobody")]
    [SerializeField] float stares = 0.85f;
    [SerializeField] Attacker attacker;

    [Header("Sounds")]
    [Tooltip("In his ears, not in the room.")]
    [SerializeField] AudioSource inside;
    [SerializeField] AudioClip click, rise, swing, blow, fall, taken;

    InputAction interact;
    PlayerFear fear;
    Camera view;
    float held, normalView, clockTime, dreadVolume;
    float[] volumes;
    bool clockRuns = true, answered, opening, leaving, holding;

    void Awake()
    {
        black.gameObject.SetActive(true);
        SetAlpha(black, 1f);
        SetAlpha(hint, 0f);
        SetAlpha(objective, 0f);
        remote.SetActive(false);
        attacker.gameObject.SetActive(false);
        lightning.enabled = false;
        // It stays shut to the player until the knocking has stopped.
        door.enabled = false;
        volumes = Array.ConvertAll(background, source => source.volume);
        dreadVolume = dread.volume;
        foreach (AudioSource source in background)
            source.volume = 0f;
    }

    void Start() => StartCoroutine(Run());

    void OnEnable() => door.OnInteract.AddListener(OnOpen);

    void OnDisable() => door.OnInteract.RemoveListener(OnOpen);

    IEnumerator Run()
    {
        interact = InputSystem.actions.FindAction("Player/Interact", throwIfNotFound: true);
        fear = interactor.GetComponent<PlayerFear>();
        view = interactor.GetComponent<Camera>();
        normalView = view.fieldOfView;
        SitDown();
        StartCoroutine(FadeBackground(4f));
        StartCoroutine(Storm());

        yield return new WaitForSeconds(1.6f);
        yield return Fade(black, 0f, 3.2f);
        black.gameObject.SetActive(false);
        hint.text = turnOnHint;
        StartCoroutine(Fade(hint, 1f, 0.6f));
        while (!interact.WasPressedThisFrame())
            yield return null;
        StartCoroutine(Fade(hint, 0f, 0.3f));

        yield return UseRemote();
        yield return television.SwitchOn();

        // The news. Each time, something happens outside that has to do with it.
        StartCoroutine(After(1.4f, () =>
        {
            street.PlayOneShot(vanArrives);
            StartCoroutine(After(1.0f, () => StartCoroutine(curtain.Headlights(2.0f, 2.5f))));
        }));
        yield return television.Read(0);
        yield return new WaitForSeconds(0.25f);
        yield return television.Read(1);
        yield return new WaitForSeconds(0.25f);
        StartCoroutine(After(1.9f, () => StartCoroutine(curtain.Pass(-0.35f, 1.35f, 3.1f, 0.5f))));
        yield return television.Read(2);
        yield return new WaitForSeconds(0.25f);
        StartCoroutine(After(4.1f, () => porch.PlayOneShot(steps)));
        yield return television.Read(3);

        yield return FirstKnock();
        yield return GetUp();
        yield return AnswerTheDoor();
    }

    // ---- on the sofa

    void SitDown()
    {
        interactor.Allowed = false;
        hands.Lowered = 1f;
        player.GetComponent<CharacterController>().enabled = false;
        player.transform.SetPositionAndRotation(seat.position - Vector3.up * interactor.transform.localPosition.y, Quaternion.Euler(0f, seat.eulerAngles.y, 0f));
        player.Sit(seatRange);
        legs.SetActive(true);
    }

    IEnumerator UseRemote()
    {
        ReachingHand hand = ReachingHand.Current;
        remote.SetActive(true);
        hand.Take(ReachingHand.Shape.Grip, () => new Pose(remotePose.position, remotePose.rotation), 0.45f);
        while (!hand.IsTouching)
            yield return null;
        yield return new WaitForSeconds(0.12f);
        inside.PlayOneShot(click);
        StartCoroutine(After(0.7f, () =>
        {
            hand.Release();
            StartCoroutine(After(0.6f, () => remote.SetActive(false)));
        }));
        yield return new WaitForSeconds(0.08f);
    }

    IEnumerator FirstKnock()
    {
        // He is already standing there, for anyone who looks.
        doorGlass.Stand(0.5f);
        float length = knocks.Knock(0);
        clockRuns = false;
        foreach (AudioSource source in stopsAtKnock)
            source.Stop();
        fear.Fear = 0.3f;
        television.Volume = 0.55f;
        StartCoroutine(Stutter(0.35f));
        yield return new WaitForSeconds(length + 0.15f);
        yield return Say(1);

        StartCoroutine(LastReport());
        yield return new WaitForSeconds(1.3f);
        length = knocks.Knock(1);
        fear.Fear = 0.45f;
        StartCoroutine(Stutter(0.2f));
        yield return new WaitForSeconds(length + 0.1f);
        yield return Say(2);
    }

    // Nobody listens to it any more.
    IEnumerator LastReport()
    {
        yield return television.Read(4);
        yield return television.BreakUp(3f);
    }

    IEnumerator GetUp()
    {
        const float time = 1.9f;
        inside.PlayOneShot(rise, 0.8f);
        player.InputBlocked = true;
        legs.SetActive(false);
        Transform body = player.transform;
        Vector3 from = body.position;
        for (float t = 0f; t < 1f; t += Time.deltaTime / time)
        {
            // Forward first, then up, the way anybody gets out of a deep sofa.
            Vector3 place = Vector3.Lerp(from, stand.position, Mathf.SmoothStep(0f, 1f, t * 1.25f));
            place.y = Mathf.Lerp(from.y, stand.position.y, Mathf.SmoothStep(0f, 1f, (t - 0.18f) / 0.82f)) - Mathf.Sin(Mathf.Clamp01(t * 2.4f) * Mathf.PI) * 0.05f;
            body.position = place;
            player.TurnTowards(door.transform.position + Vector3.up * 1.35f, Mathf.Lerp(20f, 95f, t) * Time.deltaTime);
            hands.Lowered = 1f - Mathf.SmoothStep(0f, 1f, (t - 0.55f) / 0.45f);
            yield return null;
        }
        body.position = stand.position;
        hands.Lowered = 0f;
        player.GetComponent<CharacterController>().enabled = true;
        player.Stand();
        player.InputBlocked = false;
        interactor.Allowed = true;
    }

    // ---- to the door

    IEnumerator AnswerTheDoor()
    {
        objective.text = openDoorObjective;
        StartCoroutine(Fade(objective, 1f, 0.8f));
        StartCoroutine(After(8f, () => StartCoroutine(Fade(objective, 0f, 0.8f))));
        Coroutine knocking = StartCoroutine(KnockHarder());
        while (!answered || Away() > near)
            yield return null;

        // He asks who it is, and everything stops.
        StopCoroutine(knocking);
        knocks.Stop();
        television.SwitchOff();
        dread.volume = 0f;
        fear.Fear = 0.5f;
        yield return new WaitForSeconds(0.55f);
        // No answer, and the shadow in the glass doesn't move any more. He is still there.
        doorGlass.Stand(0.5f);
        yield return Say(4);
        yield return new WaitForSeconds(1.9f);
        door.enabled = true;

        // Whoever waits hears it again: three polite knocks.
        float again = Time.time + 9f;
        while (!opening)
        {
            if (Time.time > again)
            {
                again = Time.time + knocks.Knock(0) + 11f;
                fear.Fear = Mathf.Max(fear.Fear, 0.4f);
            }
            yield return null;
        }
    }

    float Away()
    {
        Vector3 to = doorstep.position - player.transform.position;
        to.y = 0f;
        return to.magnitude;
    }

    IEnumerator KnockHarder()
    {
        yield return new WaitForSeconds(0.9f);
        yield return Pound(2, 0.5f);
        yield return new WaitForSeconds(0.55f);
        yield return Pound(3, 0.62f);
        yield return Say(3);
        float pause = 0.8f;
        for (int i = 0; ; i++)
        {
            yield return new WaitForSeconds(pause);
            yield return Pound(i % 2 == 0 ? 4 : 3, Mathf.Min(0.66f + i * 0.05f, 0.9f));
            // Only after the hardest blows of all does it stop, however near the door he already is.
            answered = true;
            pause = Mathf.Max(pause * 0.78f, 0.2f);
        }
    }

    IEnumerator Pound(int number, float frightened)
    {
        float length = knocks.Knock(number);
        fear.Fear = Mathf.Max(fear.Fear, frightened);
        dread.volume = Mathf.Max(dread.volume, dreadVolume * (1f + 1.6f * frightened));
        if (number > 2)
            StartCoroutine(Stutter(0.5f));
        for (float t = 0f; t < length - 0.35f; t += Time.deltaTime)
        {
            // His shadow jumps with the blows.
            doorGlass.Stand(0.5f + 0.05f * knocks.Hit, 1f);
            if (Away() < 4f)
                fear.Tremor = knocks.Hit * 0.35f * Mathf.InverseLerp(4f, 1.2f, Away());
            yield return null;
        }
    }

    void OnOpen()
    {
        if (opening)
            return;
        opening = true;
        StartCoroutine(Attack());
    }

    IEnumerator Attack()
    {
        knocks.Stop();
        interactor.Allowed = false;
        player.InputBlocked = true;
        player.GetComponent<CharacterController>().enabled = false;
        StartCoroutine(Fade(objective, 0f, 0.3f));
        // Both move at once: he steps back out of the way of the door, and looks up at whoever is there.
        StartCoroutine(StepBack());
        while (!door.IsMoving)
            yield return null;
        StartCoroutine(Swell(rainOutside, 0.5f));
        StartCoroutine(LeaveTheGlass());
        hallLamp.Fail();
        AudioSource.PlayClipAtPoint(lampFails, hallLamp.transform.position, 0.8f);
        // He is standing there, quite still, as the door uncovers him.
        attacker.gameObject.SetActive(true);
        for (float t = 0f; t < stares; t += Time.deltaTime)
        {
            attacker.Show(0f, view.transform.position);
            player.TurnTowards(attacker.Face, 170f * Time.deltaTime);
            yield return null;
        }

        fear.Gasp();
        fear.Jolt(0.3f);
        bool swung = false;
        for (float t = 0f; t < attacker.HitAt; t += Time.deltaTime)
        {
            attacker.Show(t, view.transform.position);
            player.TurnTowards(attacker.Face, 240f * Time.deltaTime);
            if (!swung && t > attacker.HitAt - 0.23f)
            {
                swung = true;
                inside.PlayOneShot(swing);
            }
            yield return null;
        }
        yield return Dark();
    }

    // The door swings away from him, and takes the glass out of his shadow.
    IEnumerator LeaveTheGlass()
    {
        for (float t = 0f; t < 1f; t += Time.deltaTime / 0.35f)
        {
            doorGlass.Stand(0.5f - 0.45f * t * t, 1f - t * t);
            yield return null;
        }
        doorGlass.Stand(0.5f, 0f);
    }

    IEnumerator StepBack()
    {
        Vector3 from = player.transform.position;
        for (float t = 0f; t < 1f && !leaving; t += Time.deltaTime / 0.7f)
        {
            player.transform.position = Vector3.Lerp(from, doorstep.position, Mathf.SmoothStep(0f, 1f, t));
            yield return null;
        }
    }

    // ---- and out

    // Black on the very frame of the blow. What he still hears comes from further and further away.
    IEnumerator Dark()
    {
        leaving = true;
        black.gameObject.SetActive(true);
        SetAlpha(black, 1f);
        pauseMenu.enabled = false;
        foreach (AudioSource source in FindObjectsByType<AudioSource>())
            if (source != inside)
                source.Stop();
        fear.enabled = false;
        inside.Stop();
        inside.PlayOneShot(blow);
        AsyncOperation load = SceneManager.LoadSceneAsync(nextScene);
        load.allowSceneActivation = false;
        yield return new WaitForSeconds(0.55f);
        inside.PlayOneShot(fall, 0.8f);
        yield return new WaitForSeconds(1.7f);
        inside.PlayOneShot(taken);
        yield return new WaitForSeconds(taken.length);
        load.allowSceneActivation = true;
    }

    IEnumerator Skip()
    {
        leaving = true;
        black.gameObject.SetActive(true);
        AsyncOperation load = SceneManager.LoadSceneAsync(nextScene);
        load.allowSceneActivation = false;
        pauseMenu.enabled = false;
        for (float t = 0f; t < 1f; t += Time.deltaTime / 0.6f)
        {
            SetAlpha(black, Mathf.Max(black.color.a, t));
            foreach (AudioSource source in background)
                source.volume *= 1f - Mathf.Clamp01(Time.deltaTime * 6f);
            yield return null;
        }
        SetAlpha(black, 1f);
        load.allowSceneActivation = true;
    }

    void Update()
    {
        if (PauseMenu.IsPaused || leaving)
            return;
        // Only a press that began in this scene counts, not a key still down from the menu.
        holding = interact != null && interact.IsPressed() && (holding || interact.WasPressedThisFrame());
        held = holding ? held + Time.deltaTime : 0f;
        if (holdToSkip > 0f && held >= holdToSkip && !opening)
        {
            StopAllCoroutines();
            StartCoroutine(Skip());
            return;
        }
        if (clockRuns)
        {
            // It jumps from second to second, with the tick.
            clockTime += Time.deltaTime;
            secondHand.localRotation = Quaternion.Euler(0f, 0f, Mathf.Floor(clockTime) * -6f);
        }
        Focus();
    }

    // The room falls away while he watches, and comes back when he looks somewhere else.
    void Focus()
    {
        if (view == null)
            return;
        Transform eyes = view.transform;
        bool looks = player.Seated && television.IsOn && !player.InputBlocked && Vector3.Angle(eyes.forward, television.Middle - eyes.position) < 17f;
        view.fieldOfView = Mathf.Lerp(view.fieldOfView, looks ? watching : normalView, 1f - Mathf.Exp(-(looks ? 0.9f : 2.6f) * Time.deltaTime));
    }

    // ---- weather and lamps

    IEnumerator Storm()
    {
        yield return new WaitForSeconds(9f);
        for (int i = 0; ; i++)
        {
            StartCoroutine(Flash());
            AudioClip roar = thunder[i % thunder.Length];
            StartCoroutine(After(UnityEngine.Random.Range(1.1f, 2.4f), () => street.PlayOneShot(roar, 0.8f)));
            yield return new WaitForSeconds(UnityEngine.Random.Range(17f, 27f));
        }
    }

    IEnumerator Flash()
    {
        float strength = lightning.intensity;
        lightning.enabled = true;
        for (float t = 0f; t < 0.55f; t += Time.deltaTime)
        {
            // Two strokes, the second weaker.
            float k = Mathf.Exp(-t * 16f) + (t > 0.17f ? 0.6f * Mathf.Exp(-(t - 0.17f) * 9f) : 0f);
            lightning.intensity = strength * k;
            curtain.SetGlow(1f + 5f * k);
            doorGlass.SetGlow(1f + 1.5f * k);
            yield return null;
        }
        lightning.enabled = false;
        lightning.intensity = strength;
        curtain.SetGlow(1f);
        doorGlass.SetGlow(1f);
    }

    IEnumerator Stutter(float seconds)
    {
        for (float t = 0f; t < seconds;)
        {
            foreach (FlickerLight lamp in lamps)
                lamp.Out = !lamp.Out;
            float wait = UnityEngine.Random.Range(0.03f, 0.10f);
            t += wait;
            yield return new WaitForSeconds(wait);
        }
        foreach (FlickerLight lamp in lamps)
            lamp.Out = false;
    }

    IEnumerator FadeBackground(float time)
    {
        for (float t = 0f; t < 1f; t += Time.deltaTime / time)
        {
            for (int i = 0; i < background.Length; i++)
                background[i].volume = volumes[i] * t;
            yield return null;
        }
    }

    static IEnumerator Swell(AudioSource source, float time)
    {
        float to = source.volume;
        source.volume = 0f;
        source.Play();
        for (float t = 0f; t < 1f; t += Time.deltaTime / time)
        {
            source.volume = to * t;
            yield return null;
        }
    }

    // ---- small things

    IEnumerator Say(int number)
    {
        dialogue.Say(number);
        while (Dialogue.IsTalking)
            yield return null;
    }

    static IEnumerator After(float seconds, Action what)
    {
        yield return new WaitForSeconds(seconds);
        what();
    }

    static IEnumerator Fade(Graphic what, float to, float time)
    {
        float from = what.color.a;
        for (float t = 0f; t < 1f; t += Time.deltaTime / time)
        {
            SetAlpha(what, Mathf.Lerp(from, to, Mathf.SmoothStep(0f, 1f, t)));
            yield return null;
        }
        SetAlpha(what, to);
    }

    static void SetAlpha(Graphic what, float alpha)
    {
        Color colour = what.color;
        colour.a = alpha;
        what.color = colour;
    }
}
