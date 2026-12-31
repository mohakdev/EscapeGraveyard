using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.SceneManagement;
using UnityEngine.UI;

/// <summary>Gets the next scene ready while this one still plays, so that the cut to it takes no time. It is loaded beside this one and
/// switched off until it is wanted. (Holding the load itself back would hold up the main menu too, if the player left for it.)</summary>
public class NextScene : MonoBehaviour
{
    readonly List<GameObject> asleep = new List<GameObject>();
    string wanted;
    Scene next;

    /// <summary>Starts loading a scene. It must be in the build's scene list.</summary>
    public static NextScene Prepare(string scene)
    {
        var loader = new GameObject("Next Scene").AddComponent<NextScene>();
        loader.wanted = scene;
        SceneManager.sceneLoaded += loader.OnLoaded;
        SceneManager.LoadSceneAsync(scene, LoadSceneMode.Additive);
        return loader;
    }

    void OnDestroy() => SceneManager.sceneLoaded -= OnLoaded;

    // Runs before anything in it has started, so nothing is seen or heard of it.
    void OnLoaded(Scene scene, LoadSceneMode mode)
    {
        if (scene.name != wanted)
            return;
        SceneManager.sceneLoaded -= OnLoaded;
        next = scene;
        foreach (GameObject thing in scene.GetRootGameObjects())
        {
            if (!thing.activeSelf)
                continue;
            thing.SetActive(false);
            asleep.Add(thing);
        }
    }

    /// <summary>Black at once. This scene goes, and the next one starts from its beginning.</summary>
    /// <param name="sound">Goes on across the cut, then fades behind the new scene. May be null.</param>
    public void Cut(AudioSource sound)
    {
        var screen = gameObject.AddComponent<Canvas>();
        screen.renderMode = RenderMode.ScreenSpaceOverlay;
        screen.sortingOrder = 30000;
        gameObject.AddComponent<Image>().color = Color.black;
        DontDestroyOnLoad(gameObject);
        if (sound != null)
        {
            sound.transform.SetParent(null);
            sound.spatialBlend = 0f;
            DontDestroyOnLoad(sound.gameObject);
        }
        StartCoroutine(Swap(sound));
    }

    IEnumerator Swap(AudioSource sound)
    {
        yield return null; // now the black is on the screen
        while (!next.isLoaded)
            yield return null;
        Scene old = SceneManager.GetActiveScene();
        foreach (GameObject thing in old.GetRootGameObjects())
            thing.SetActive(false);
        // Someone has to listen between the two scenes, or the sound that goes on would drop out. And something has to draw, or the
        // editor writes "No cameras rendering" over the black.
        var ears = gameObject.AddComponent<AudioListener>();
        var eyes = gameObject.AddComponent<Camera>();
        eyes.clearFlags = CameraClearFlags.SolidColor;
        eyes.backgroundColor = Color.black;
        eyes.cullingMask = 0;
        SceneManager.SetActiveScene(next);
        yield return SceneManager.UnloadSceneAsync(old);
        // The player's controls let go of the pointer when they went.
        Cursor.lockState = CursorLockMode.Locked;
        Cursor.visible = false;
        ears.enabled = false;
        eyes.enabled = false;
        foreach (GameObject thing in asleep)
            thing.SetActive(true);
        yield return null;
        GetComponent<Canvas>().enabled = false;
        float loud = sound != null ? sound.volume : 0f;
        for (float t = 0f; t < 0.7f && sound != null; t += Time.deltaTime)
        {
            sound.volume = loud * (1f - t / 0.7f);
            yield return null;
        }
        if (sound != null)
            Destroy(sound.gameObject);
        Destroy(gameObject);
    }
}
