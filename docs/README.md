# Escape Graveyard: documentation

A first-person night-time graveyard in Unity 6 (6000.6.8f1) with URP 17.6 and the new Input System.

| Page | What it covers |
|---|---|
| [scripts.md](scripts.md) | Every C# script: what it does, its settings, how it works |
| [interaction.md](interaction.md) | Using things: drawers, cupboards, books, and how to add more or hook in the story |
| [story.md](story.md) | The story and cutscenes, scene by scene, with what is built and what is still to decide |
| [shaders.md](shaders.md) | The wind grass, ground mist and eyelid shaders |
| [scene.md](scene.md) | How `Graveyard.unity` is organised, the buildings, lights and crow perches |
| [asset-pipeline.md](asset-pipeline.md) | The Python scripts that generate the models and textures |

`superpowers/` holds the original design notes and plans. They record what was decided at the time and are not kept
up to date; the pages above are.

## Running the game

1. Open the project in Unity 6000.6.8f1.
2. Open `Assets/Scenes/Graveyard.unity` and press Play.

| Input | Action |
|---|---|
| Move / Jump / Sprint | `Player/Move`, `Player/Jump`, `Player/Sprint` in `Assets/InputSystem_Actions.inputactions` |
| Mouse | Look around |
| F | Flashlight on or off |
| E | Interact (`Player/Interact`): open and close things, read books, push the hidden panel in the church |
| A / D, E or Esc | While reading: turn the page, close |
| Esc / left click | Release or recapture the mouse pointer |

## Where things are

| Folder | Contents |
|---|---|
| `Assets/Scripts` | Player controller, hands and fear; `Environment/` has the crows, crickets, wind, grass and lights |
| `Assets/Scripts/Interaction`, `Assets/Prefabs/Interactables` | Everything the player can use |
| `Assets/Scripts/Story` | Cutscenes |
| `Assets/Story/Books` | The words of every book and note |
| `Assets/Shaders` | Custom URP shaders |
| `Assets/Models/Graveyard` | Generated models, with their `Textures` and `Materials` |
| `Assets/Audio` | Sounds; sources and licences are in `CREDITS.txt` |
| `Assets/Settings` | URP assets, post-processing profiles, sky |
| `Tools/GraveyardAssets` | Python source for the models and textures |

`Assets/TutorialInfo` and `Assets/Readme.asset` come from Unity's project template, and `Assets/Day-Night Skyboxes` is
a set of ready-made skies. None of them is documented here.

## Known issues

- **Build Settings lists only `SampleScene`.** Add `Graveyard.unity` before making a build, or the build opens the
  wrong scene.

## Keeping these docs current

Update the matching page in the same change as the code:

- new or changed script, or a new Inspector setting: `scripts.md`
- interactable, book or story hook: `interaction.md`
- story or cutscene: `story.md`
- shader property or global: `shaders.md`
- scene layout, light or building change: `scene.md`
- new model, texture or generator helper: `asset-pipeline.md`
