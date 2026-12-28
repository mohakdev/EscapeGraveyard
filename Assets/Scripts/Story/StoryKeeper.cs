using UnityEngine;

/// <summary>Connects the story to the scene: puts the player back where they saved, saves when something happens, and knows what
/// the player should do next.</summary>
[DefaultExecutionOrder(-100)] // the player must be in place before anything looks for them
public class StoryKeeper : MonoBehaviour
{
    [SerializeField] FirstPersonController player;
    [SerializeField] Handbook handbook;
    [Tooltip("What the player is told to do in each chapter, in order. Empty shows nothing.")]
    [SerializeField] string[] objectives = {};
    [Tooltip("Shown instead while the Handbook has writing the player hasn't seen.")]
    [SerializeField] string readHandbook = "Read the Handbook  (Tab)";
    [Tooltip("Shown instead from the Missing Page chapter on, if the player left the Handbook behind.")]
    [SerializeField] string fetchHandbook = "Go back to the mortuary for the Undertaker's Handbook";

    CharacterController body;

    /// <summary>What the player should do now.</summary>
    public string Objective
    {
        get
        {
            if (!handbook.IsHeld && Story.Chapter >= Chapter.MissingPage)
                return fetchHandbook;
            if (handbook.HasUnread)
                return readHandbook;
            int index = (int)Story.Chapter - 1;
            return index < objectives.Length ? objectives[index] : "";
        }
    }

    void Awake()
    {
        body = player.GetComponent<CharacterController>();
        if (!Story.IsContinued)
            return;
        Story.GetPlace(out Vector3 position, out float turn);
        // A CharacterController puts itself back unless it is off while it is moved.
        body.enabled = false;
        player.transform.SetPositionAndRotation(position, Quaternion.Euler(0f, turn, 0f));
        body.enabled = true;
    }

    // Not halfway through a cutscene, a key turning or a jump: the player has to be able to start again from here.
    void LateUpdate()
    {
        if (Story.Unsaved && !player.InputBlocked && body.isGrounded)
            Story.Save(player.transform.position, player.transform.eulerAngles.y);
    }

    /// <summary>For events in the Inspector: the number of the chapter to start.</summary>
    public void StartChapter(int number) => Story.StartChapter((Chapter)number);
}
