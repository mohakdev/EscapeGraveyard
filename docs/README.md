# Unholy Grave: documentation

A first-person night-time graveyard in Unity 6 (6000.6.8f1) with URP 17.6 and the new Input System.

**The game is called Unholy Grave** (decided 2026-12-28). "Escape Graveyard" was the working title. Use Unholy Grave for anything players
see, marketing included. The project folder and repository are still called `EscapeGraveyard`.

| Page | What it covers |
|---|---|
| [scripts.md](scripts.md) | Every C# script: what it does, its settings, how it works |
| [interaction.md](interaction.md) | Using things: drawers, cupboards, books, and how to add more or hook in the story |
| [story.md](story.md) | The story and cutscenes, scene by scene, with what is built and what is still to decide |
| [game-plan.md](game-plan.md) | What is left to build for the story, in order, and what can be reused |
| [shaders.md](shaders.md) | The wind grass, fog, ground mist, ink, eyelid, television and backlit shaders |
| [scene.md](scene.md) | How `Graveyard.unity` is organised, the buildings, lights and crow perches; the house, the ending and the main menu |
| [asset-pipeline.md](asset-pipeline.md) | The Python scripts that generate the models and textures |

`superpowers/` holds the original design notes and plans. They record what was decided at the time and are not kept
up to date; the pages above are.

## Running the game

1. Open the project in Unity 6000.6.8f1.
2. Open `Assets/Scenes/SampleScene.unity`, the main menu, and press Play. A new game starts in the house, `Assets/Scenes/Scene0.unity`; hold E there
   to skip to the mortuary. To skip the menu, open
   `Assets/Scenes/Graveyard.unity` instead. That starts a new game and replaces the save.
3. To see the ending, use the **Unholy Grave** menu at the top of the editor: from the gate, the drive or the credits. It leaves the save alone. The story
   [doesn't lead there yet](game-plan.md).

| Input | Action |
|---|---|
| Move / Jump / Sprint | `Player/Move`, `Player/Jump`, `Player/Sprint` in `Assets/InputSystem_Actions.inputactions` |
| Mouse | Look around |
| F | Flashlight on or off, once the player has found it |
| E | Interact (`Player/Interact`): open and close things, read books, push the hidden panel in the church, hotwire the car |
| Tab, or Select on a gamepad | The Undertaker's Handbook with the current objective above it, once the player carries it (`Player/Handbook`). Before that, only the objective |
| A / D, E or Esc | While reading: turn the page, close |
| Esc, or Start on a gamepad | Pause: resume, options, main menu |
| In the menus | Mouse, arrow keys and Enter, or a gamepad. Esc goes back |

## Where things are

| Folder | Contents |
|---|---|
| `Assets/Scripts` | Player controller, hands and fear; `Environment/` has the crows, crickets, wind, grass and lights |
| `Assets/Scripts/Interaction`, `Assets/Prefabs/Interactables` | Everything the player can use |
| `Assets/Scripts/Story` | Story progress, saving, the Handbook, objectives and cutscenes |
| `Assets/Scripts/Story/Home` | The house at the start: the television, the knocking and the man at the door |
| `Assets/Scripts/Story/Ending`, `Assets/Prefabs/Ending` | The escape, the drive and the credits; the car and the sets |
| `Assets/Scripts/Editor` | The Unholy Grave menu, and the slider for timed scenes. Editor only |
| `Assets/Text` | `Credits.txt`, for the main menu's credits page and the ending's roll |
| `Assets/Scripts/Menu`, `Assets/Menu` | The main menu's scripts, and its background picture |
| `Assets/Story/Books` | The words of every book and note |
| `Assets/Shaders` | Custom URP shaders |
| `Assets/Models/Graveyard` | Generated models, with their `Textures` and `Materials` |
| `Assets/Audio` | Sounds; sources and licences are in `CREDITS.txt` |
| `Assets/Settings` | URP assets, post-processing profiles, sky |
| `Tools/GraveyardAssets` | Python source for the models and textures |

`Assets/TutorialInfo` and `Assets/Readme.asset` come from Unity's project template, and `Assets/Day-Night Skyboxes` is
a set of ready-made skies. None of them is documented here.

## Keeping these docs current

Update the matching page in the same change as the code:

- new or changed script, or a new Inspector setting: `scripts.md`
- interactable, book or story hook: `interaction.md`
- story or cutscene: `story.md`; tick off or change what is left in `game-plan.md`
- shader property or global: `shaders.md`
- scene layout, light or building change: `scene.md`
- new model, texture or generator helper: `asset-pipeline.md`
