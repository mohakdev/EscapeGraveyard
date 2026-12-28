# Scripts

All scripts are in `Assets/Scripts`. "Default" is the value in code; the value saved in `Graveyard.unity` wins, and is
shown where it differs.

| Script | Goes on | Job |
|---|---|---|
| [FirstPersonController](#firstpersoncontroller) | `Player` | Walking, sprinting, jumping, looking |
| [PlayerHands](#playerhands) | `Player Camera/Hands` | Sways the first-person arms |
| [PlayerFear](#playerfear) | `Player Camera` | Breathing, panting, heartbeat, and the jolt of a jumpscare |
| [Flashlight](#flashlight) | `Player Camera/Flashlight` | The torch, and "is this point lit?" checks |
| [Crow](#crow) | Each `Crows/Crow_n` | Perching, flying and cawing |
| [WindController](#windcontroller) | `Atmosphere/Wind` | One wind for the grass and the sound; knows when the player is under a roof |
| [CricketChorus](#cricketchorus) | `Atmosphere/Crickets` | Crickets in the grass around the player |
| [WindGrass](#windgrass) | `Atmosphere/Wind Grass` | Scatters and draws the grass |
| [GraveyardFog](#graveyardfog) | `Atmosphere/Fog` | Fog outdoors, none in the buildings |
| [TodaysDate](#todaysdate) | `Date`, on the last missing poster | Writes today's real date |
| [FlickerLight](#flickerlight) | Lamps, lanterns, candles, furnace | Shimmer and blackouts |
| [SecretDoor](#secretdoor) | `Church_SecretDoor` | The wall panel that hides the crypt |
| [Story](#story) | Nothing (static) | How far the player has got, and the save file |
| [StoryKeeper](#storykeeper) | `Story` | Puts the player back where they saved, saves, knows the current objective |
| [Handbook](#handbook) | `Undertaker's Handbook` | The book the player carries and opens with Tab |
| [TornPage](#handbook) | `Page By The Gate`, `Page In The Locker` | A page that goes into the Handbook |
| [AppearsInStory](#appearsinstory) | `Scene 3 - The Page By The Gate`, `Scene 5 - Lenora Vane` | Keeps things out of the world until a chapter starts |
| [OpensByItself](#opensbyitself) | `Scene 4 - The Door Opens` | The cutscene in which the guard room's door creaks open |
| [ObjectiveLine](#objectiveline) | `Interaction UI/Objective` | Shows what to do next |
| [Dialogue](#dialogue) | `Story` | The player's spoken lines |
| [WakeUpScene](#wakeupscene) | `Scene 1 - Waking Up` | The opening cutscene |
| [Apparition](#apparition) | `Scene 2 - Something Moving` | The ghost outside the mortuary |
| [WanderingOff](#wanderingoff) | `Scene 2 - Wandering Off` | A spoken line for a player who doesn't head for the main gate |
| [GameSettings](#gamesettings) | Nothing (static) | The player's options, saved between runs |
| [Menu scripts](#menu-scripts) | `Main Menu` in `SampleScene`, `Pause Menu` | The title screen, options, credits and pause menu |
| [Interaction scripts](interaction.md) | Drawers, doors, books, camera, spider, rat, cot | Facing things and using them; the spider, rat and hand jumpscares |

How they connect:

```
Flashlight.IsLighting() <---- Crow (caws when lit)
WindController ---- global shader values ----> WindGrass.shader (bends the blades)
WindController.Gust, .Openness ----> CricketChorus (quieter in gusts, silent indoors)
PlayerInteractor ----> Interactable (Openable, HandDoor, Readable, SecretDoor, LightSwitch)
LightSwitch ----> RatScare ----> PlayerFear (Fear, Jolt, Gasp), PlayerHands (lowered)
LightSwitch, WakeUpScene, SpiderScare, RatScare, GrabScare, OpensByItself ----> FlickerLight
KeyDoor, locked Openable ----> Keyhole (turns the key)
HandDoor, Keyhole, LightSwitch ----> ReachingHand ----> PlayerHands (the everyday left arm makes way)
Openable ----> SpiderScare (jumpscare on first opening) ----> PlayerFear.Scare()
Readable ----> BookReader ----> FirstPersonController.InputBlocked
TornPage by the gate ----> OpensByItself ----> Openable.OpenAlong()
Readable's On Interact ----> StoryKeeper.Remember() ----> the next objective
TornPage ----> Handbook ----> BookReader ----> HandbookScreen (torn pages, objective)
Flashlight's Light ----> PlayerHands (arms trail with the beam; hand light on and off)
PickUp, KeyDoor, locked Openable, OpensByItself, SpiderScare, RatScare, GrabScare ----> Story.Set() ----> StoryKeeper (saves)
Story.ChapterStarted ----> AppearsInStory
StoryKeeper.Objective ----> ObjectiveLine, HandbookScreen
WakeUpScene, Handbook, Apparition, WanderingOff, main gate's KeyDoor ----> Dialogue.Say()
Dialogue.IsTalking ----> ObjectiveLine (waits), PlayerFear (breathes quieter)
Apparition ----> WindController.Hush (silences wind and crickets), PlayerFear (Fear, Gasp)
MainMenu ----> Story.NewGame(), Story.Continue()
WindGrass ---- draws with ----> WindGrass.shader
GraveyardFog ---- global shader values ----> GraveyardFog.shader, GroundMist.shader
PauseMenu.IsPaused ----> FirstPersonController, Flashlight (ignore the mouse and F)
OptionsMenu ----> GameSettings ----> FirstPersonController (sensitivity), AudioListener, QualitySettings
```

## FirstPersonController

`FirstPersonController.cs`. Needs a `CharacterController`.

| Setting | Default | In scene | Meaning |
|---|---|---|---|
| Walk Speed | 4 | | Metres per second |
| Sprint Speed | 7 | | Metres per second |
| Jump Height | 1.2 | 1 | Metres |
| Gravity | -20 | | Stronger than real gravity, for a snappier jump |
| Camera Transform | | Player Camera | Tilted for looking up and down; the body turns left and right |
| Mouse Sensitivity | 0.1 | 0.5 | Degrees per pixel of mouse movement, multiplied by the player's [sensitivity option](#gamesettings) |
| Max Look Angle | 85 | | Limit up and down, in degrees |

- Mouse movement is already per frame, so it is not multiplied by `deltaTime`.
- While grounded, a small downward speed holds the player to slopes so `isGrounded` stays reliable.
- The pointer locks when the script is enabled. If switching windows frees it, a click takes it back. The player can walk
  while it is free, but not look. Esc opens the [pause menu](#menu-scripts).
- `InputBlocked`: while true the player can't walk, jump or look, but still falls. The reading screen uses it; cutscenes can too.
- `TurnTowards(point, maxDegrees)` turns the view towards something while input is blocked. The front door's lock uses it.
- It throws an error at startup if the `Move`, `Jump` or `Sprint` action is missing from the `Player` map.

## PlayerHands

`PlayerHands.cs`, on the `Hands` object (`FirstPerson_Arms`) under the camera. The right hand is empty until the player has
the torch, then holds it.

| Setting | Default | Meaning |
|---|---|---|
| Controller | | The player's `CharacterController`, read for speed and falling |
| Flashlight | | The arms trail quick turns by half as much as the beam does |
| With Flashlight | `Arm_R`, `Torch` | Shown once the player has the torch |
| Empty Right Hand | `Arm_R_Empty` | Shown until then. A mirrored copy of `Arm_L` |
| Spill | | `Hand Light`, a small light that shows the hands. On only while the flashlight is on |
| Free Hand | | `Arm_L`, which also swings forward and back |
| Stride Length | 2.6 | Metres per full left-right step |
| Step Sway | 0.006 | Size of the swing, in metres |
| Breathing | 0.0012 | Size of the idle movement, in metres |
| Max Lag | 6 | Most the arms trail behind the view, in degrees |

- The model is real size but the object is scaled to 0.5 around the eye. It looks the same on screen, and the hands stay
  inside the player's collider so they can't poke through walls. Keep its local position at zero.
- The arms cast no shadows.
- `Lowered` drops them out of view, 0 to 1, for cutscenes. `FreeHandLowered` does the same for the empty hand alone, while
  [`ReachingHand`](interaction.md#handdoor-and-reachinghand) shows it doing something.

## Story

`Story/Story.cs`. Not on any object. It holds the chapter and a list of things that have happened, such as `Taken: Mortuary Key`. That list
is all that is saved: when the scene loads, each object looks there and sets itself up to match.

| Call | Does |
|---|---|
| `Story.Set("...")`, `Story.Has("...")` | Remembers something for good, and asks about it |
| `Story.Order("...")` | What happened first has the lowest number. The Handbook sorts its pages by it |
| `Story.StartChapter(Chapter.X)` | Moves the story on. Never goes back, so calling it twice is harmless |
| `Story.ChapterStarted` | Event for scripts. Doesn't run when a saved game is loaded: check `Story.Chapter` in `Start` for that |
| `Story.NewGame()`, `Story.Continue()`, `Story.HasSave` | Used by the main menu |

- **What is remembered:** things taken, locks opened with a key, the spider, lines spoken, the chapter, and where the player stood.
  Doors, drawers and light switches go back to how the scene starts.
- **Names matter.** Things are remembered by their object's name, so every `PickUp`, `KeyItem`, `KeyDoor` and locked `Openable` needs its
  own. Renaming one makes old saves forget it.
- There is one save, `save.json` in Unity's `Application.persistentDataPath`. Delete it to start clean.
- Pressing Play on `Graveyard.unity` in the editor always starts a new game, and its first save replaces the old one. To test Continue, start from `SampleScene.unity`.

## StoryKeeper

`Story/StoryKeeper.cs`, on `Story`.

| Setting | Meaning |
|---|---|
| Objectives | One line per chapter, in order. Empty shows nothing |
| Details | More about each objective, in the same order, such as where to look. Only above the Handbook |
| Steps | Objectives for getting further **within** a chapter. Each has a Chapter, what must have happened (After), an Objective and a Detail. The last one that fits is used instead of the chapter's own |

After uses the words the story remembers things by: `Taken: Necklace` for a `PickUp`, or anything passed to `Remember`. In the scene, chapter 5 has:

| After | Objective |
|---|---|
| (the chapter's own) | Find the necklace |
| `Taken: Necklace` | Read the letter on the grave |
| `Taken: Necklace`, `Read: Lenora's Letter` | Find the dagger |

To add the next item: a `PickUp` with its own name, a letter whose On Interact calls `StoryKeeper.Remember`, and two more steps.


- It saves as soon as something new has happened **and** the player has control and is standing on the ground, never halfway through a cutscene.
- `StartChapter(number)` is for events in the Inspector. `Mortuary/Front Doors` starts chapter 2, and `Fences/Main Gate Lock` starts 3.
- `Remember(what)` is too: it remembers that something has happened, for a step to wait for.

## Handbook

`Story/Handbook.cs`, on `Mortuary/Undertaker's Handbook`. A [`PickUp`](interaction.md#pickup): once taken, the player carries it and opens
it with Tab (`Player/Handbook`), at the newest page. Tab, E or Esc closes it. The objective and its details stand above it.

`Story/TornPage.cs` is a page torn out of it, also a `PickUp`. E takes it off the wall and shows it; closing it puts it in the
Handbook, [with an animation](interaction.md#the-handbook-on-the-reading-screen). Pages go in at the end, in the order they are found.

**To add a page:** give a `Note` a `TornPage` instead of its `Readable`, a name of its own, and a Book Text with **one page**. Nothing else: the Handbook
finds it by itself, and it survives a reload. To move the story on, call `StoryKeeper.StartChapter` from its On Interact. That runs as the
player starts to read; for something that must happen after the page is in the book, wait until `BookReader.IsOpen` is false.

| Handbook setting | In scene | Meaning |
|---|---|---|
| Text | `Undertaker's Handbook` | The part that was never torn out. Its Largest Text (26) sets the size of the writing on **every** page. A page that is too long for it makes the whole book smaller |
| First Read Line | 2 | What the player says after closing it for the first time, unless the main gate has already been tried |
| Carry Message, Loose Message | | Shown when they first close it, and when they find a page without having it |

- **Without the Handbook**, pages are kept as loose sheets and Tab shows those. They go in when it is taken. With nothing at all, Tab only shows the objective.
- What the player has is remembered by the objects' names, like every `PickUp`.

## AppearsInStory

`Story/AppearsInStory.cs`. Keeps its Objects switched off until the chapter in From, then on for good. Put it on their parent, not on one
of them. With Behind Their Back ticked they wait until the player is looking elsewhere.

## OpensByItself

`Story/OpensByItself.cs`, on `Scene 4 - The Door Opens`. A cutscene of about 7 seconds: the player has put the page by the gate away, and the guard room's
door opens by itself. Once per game, and only if the story has got exactly as far as Chapter (4) by then.

1. If the player had left the door open, it shuts while they read. Then 0.6 seconds of nothing: wind and crickets stop.
2. The latch lifts and the lanterns gutter. The player turns to the door and backs away from it while it creaks open a little, stops, and then opens wide.
3. Control comes back at once. Holding E for a second gives it back early, and the door goes on by itself.

| Setting | In scene | Meaning |
|---|---|---|
| Page, Chapter | `Page By The Gate`, Guard Room | What sets it off, once the player has finished with it |
| Door | `Guardroom_Door` | |
| Opening, Sound | , `Door_Invite` | How far open the door is over time, drawn to match the creaks in the sound. Change both together |
| Lamps | the three guard room lights | |
| Look At, Watch From | child `Look Here`, 2.6 | Where they look, and how far from it they back away, in metres |
| Step Speed, Turn Speed, Strain, Fright | 0.9, 150, 10, 0.5 | Metres and degrees per second, degrees the view narrows, and the [fear](#playerfear) it leaves |
| Silence, Turn Delay, Linger, Hold To Skip | 0.6, 0.5, 0.7, 1 | Seconds |

## ObjectiveLine

`Story/ObjectiveLine.cs`, on `Interaction UI/Objective`. Shows `StoryKeeper.Objective` for Show Time (7 seconds) when it changes.
After that, Tab shows it above the [Handbook](#handbook). It is out of the way while the player reads, and doesn't show what they
have just read there. It waits until the player has control and has [finished speaking](#dialogue), so it is never missed.
`ShowAgain()` shows the same objective once more, as a reminder.

## Dialogue

`Story/Dialogue.cs`, on `Story`, with its own `AudioSource`. The clips are in `Assets/Audio/Dialogues`, numbered in the order they are heard.
[story.md](story.md#spoken-lines) lists when each one plays.

| Setting | In scene | Meaning |
|---|---|---|
| Lines | 5 | Clip, and Delay: seconds of quiet before it, so that the gate finishes rattling first |
| Voice | | The source it plays through. 2D, as it is the player's own voice |
| Pause | 0.4 | Seconds of quiet after a line before anything else happens |

- **`Say(number)`** says a line, counted from 1. Events in the Inspector can call it. A line asked for while another is being said waits its turn.
- Each line is heard once per game, remembered as `Said: ` and the clip's name. Renaming a clip makes old saves forget it.
- `Dialogue.IsTalking` is true from the call until just after the line. New objectives wait for it.
- **To add a line:** put the clip in the folder, add it to the end of Lines, and call `Say` with its number.

## WakeUpScene

`Story/WakeUpScene.cs`, on `Scene 1 - Waking Up`. Plays the opening described in [story.md](story.md#scene-1-waking-up), then hands
over to the player.

| Setting | Default | In scene | Meaning |
|---|---|---|---|
| Play On Start | on | | Off starts with the player standing |
| Hold To Skip | 1 | | Seconds of holding E that skip it. 0 turns skipping off |
| Eyelids | | `Lids` | Full-screen image with the `Eyelids` material |
| Open | | | Curve of how open the eyes are, over seconds. Dips are blinks |
| Blur Time | 8 | | Seconds until the blur has cleared |
| Looks | | 6 | Where the eyes go, in order: Pose, Move Time, Hold Time, Sound. The last has no Pose, which means standing |
| Player, Interactor, Hands, Flashlight | | | Held back during the scene |
| Fear | 0.4 | | Starting [fear](#playerfear), for the breathing |
| Ringing | | `Wake_Ringing` | Played while the eyes are shut |
| Steady Lamps | | `Cold Storage Lamp` | Lamps that must not black out during the scene |
| Failing Lamp, Fail Sound | | none | Optional: a lamp that is on for the scene even if it starts switched off, then fails as the player gets control. `Lamp_Fail` is a sound for it |
| On Started, On Finished | | | Events, for voices and what comes next |

- It doesn't play when a saved game is continued.
- `Player` must be placed where the scene ends, standing beside the slab. The camera moves; the player's body doesn't.
- The blur is a post-processing volume made when the scene starts and removed when it ends.

## Apparition

`Story/Apparition.cs`, on `Scene 2 - Something Moving`. During the Locked Gate chapter a ghost hangs in the air far off among the graves, always facing the
player. Once per game, when they look at it from the area with nothing in the way:

1. They freeze, the wind and crickets stop dead, and one low hit sounds. Their view narrows, as if straining to see.
2. Its neck breaks sideways in three jerks, the last one the loudest. After Seen Time they blink, and nobody is there. They have control again at once, about 1.6 seconds after seeing it.
3. They gasp, and after Shock Time they say their line. Then the objective shows again. The crickets start some seconds later.

| Setting | In scene | Meaning |
|---|---|---|
| Chapter | Locked Gate | When the figure stands there |
| Area | (12, 4, 20.8) | Where the player must be, in metres round this object |
| View Angle | 20 | How near the middle of their view it has to be, in degrees to either side. A glance shouldn't set it off |
| Figure, Head | `Ghost`, `Ghost_Head` | Move `Ghost` to change where it is. It is 11 m from the path, 1.5 m up, in moonlight, and the mortuary's wall hides it from everywhere indoors even with the doors open: check that again after moving it. Beyond about 12 m the fog swallows it. It has no light of its own on purpose: the moon is enough, and a lit ghost looks staged |
| Head Rest | (14, 0, 7) | How its head hangs at first, in degrees |
| Jerks | 0, 0.28, 0.46 s; tilted 30, 52, 92 | When its neck breaks, counted from the first jerk, and how its head hangs after each. The times match the cracks in `Shade_Crack` (`mix_sounds.py`): change both. Past about 95 degrees the hair comes apart from the head |
| Seen Time | 1.3 | Seconds they see it. Too long, and it can be studied |
| Jerk At | 0.45 | Seconds from being seen until the first jerk |
| Blink Time | 0.26 | |
| Shock Time | 1 | Seconds from the blink until they speak |
| Fright | 0.85 | [Fear](#playerfear) it leaves behind, for the heartbeat |
| Strain | 26 | Degrees their view narrows by. It is back to normal behind the blink |
| Eyelids | scene 1's `Lids` | For the blink |
| Sound, Volume | `Shade_Snuff`, 0.35 | The low hit. Quiet, so that the neck is the loudest thing |
| Jerk Sound, Jerk Volume | `Shade_Crack`, 1 | Played a metre from the player's ear, however far off the ghost is |
| Line, Objective | 3 | What they say, and the reminder at the end |

It is remembered by this object's name, like the spider. Keep it short and at a distance: the player has to be able to doubt it, and the ghost
in their face is kept for the church.

## PlayerFear

`PlayerFear.cs`, on `Player Camera`. Breath follows whichever is higher: `Fear` (0 to 1) or tiredness from running.

| Breathlessness | What is heard |
|---|---|
| 0 | Quiet breathing (Calm Volume) |
| Up to 0.4 | Heavy breathing, getting louder |
| 0.4 to 0.75 | Changes over to panting |

Fear also brings in the heartbeat, faster the more frightened the player is.

**`Scare(float strength)`** is the jolt for any jumpscare: call it the moment it lands. The view shakes and snaps inwards, its
edges go dark red and warped, then the player gasps, pants and slowly calms down. `SpiderScare` uses it. For unease without a jolt, set `Fear`.
`Jolt(strength)` is the blow to the view alone, for each hit after the first. `Gasp()` is only a sharp breath in.

| Setting | Default | Meaning |
|---|---|---|
| Running Speed | 5 | Faster than this tires the player. Walking is 4, sprinting 7 |
| Tire Time, Recover Time | 6, 9 | Seconds of running until fully out of breath, and to recover |
| Calm Time | 16 | Seconds for a full scare to wear off |
| Heavy Breath, Panting, Heartbeat, Gasp | | Sound clips, the first three loop |
| Calm, Breath and Heart Volume | 0.1, 0.5, 0.6 | Set Calm Volume to 0 for silence at rest |
| Speaking Breath | 0.25 | How much of the breathing is left while the player [speaks](#dialogue) |
| Gasp Delay | 1.9 | Seconds after the scare lands until the gasp, so the scare's own sound doesn't cover it |
| Shake Angle, Shake Distance, Shake Time | 9, 0.035, 1.1 | Degrees, metres, seconds |
| Knock Angle | 13 | Degrees the head is knocked back |
| Zoom Kick | 14 | Degrees the field of view snaps inwards |
| Vision Time | 3 | Seconds the red edges take to clear |

- The shake is added just before the frame is drawn and taken off before the next `Update`, so it never moves the aim.
- The sound sources and the `Fear Vision` post-processing volume are made when the game starts.

## Flashlight

`Environment/Flashlight.cs`. Needs a `Light`, and must be a child of the camera because it follows its parent.

**The player starts without it.** Taking a [`PickUp`](interaction.md#pickup) named exactly `Flashlight` gives it to them, switched on, and it is
saved like anything else they take. `Flashlight.IsHeld` tells other scripts. To try the game with the torch before that pick-up is placed, call
`Story.Set("Taken: Flashlight")`.

| Setting | Default | Meaning |
|---|---|---|
| Toggle Key | F | Turns the light on or off |
| Follow Speed | 12 | How quickly the beam catches up with the camera |
| Full Power Distance | 7 | Closer surfaces get less light, so they don't wash out |
| Minimum Power | 0.0005 | Lowest brightness, as a fraction of full |

The light sits at the front of the torch model, just ahead of the hands, so the beam never lights them from behind. If you
move it back, the hands will glare white. Distance is measured from the light itself.

**`static bool IsLighting(Vector3 point, float maxDistance)`** is true when all of these hold:

- the light is on
- the point is within `maxDistance` and the light's own range
- the point is inside the bright part of the cone (80% of the way out from the centre)
- nothing solid is in between

Railings and gates have solid colliders, so colliders whose names start with `Fence_Panel` or `Gate` are ignored.
Keep those names if you replace the models. The check covers one flashlight, the most recently enabled one.

## Crow

`Environment/Crow.cs`. Needs an `AudioSource`, and a player tagged `Player`.

| Setting | Default | Meaning |
|---|---|---|
| Left Wing, Right Wing, Folded Wings | | Model parts, swapped between flying and perched |
| Perches | | Parent whose children are the landing spots |
| Flee Distance | 6 | Takes off when the player is closer than this |
| Fly Speed | 8 | Metres per second |
| Circle Time | 5 to 12 | Seconds spent circling before landing |
| Caws, Wing Flap | | Sound clips |
| Flock Caw Gap | 35 to 90 | Seconds between random caws, **shared by the whole flock** |
| Light React Distance | 22 | Furthest distance at which a crow reacts to the flashlight |
| Light Caw Cooldown | 8 | Seconds before the same crow reacts again |

Give every crow the same Flock Caw Gap: whichever crow happens to trigger the shared timer uses its own value.

**Movement**

```
Perched --player too close--> Circling --time up, free perch found--> Landing --arrived--> Perched
```

- Crows never share a perch, and only pick one well away from the player (1.6 x Flee Distance).
- A landing crow stays high until it is close, which keeps it clear of fences and headstones.

**When a crow caws**

1. *At random:* when the flock timer runs out, one random crow caws once or twice.
2. *When lit:* a crow newly caught by the flashlight caws one to three times. The light must leave it, and the cooldown
   pass, before it reacts again. At least 1.2 seconds separate two crows, so a sweeping beam doesn't start a chorus.

Taking off plays only the wing flap. The shared state is static and is reset when Play starts, because this project
enters Play mode without reloading scripts.

## WindController

`Environment/WindController.cs`. Also runs in the editor, so the grass moves in the Scene view.

| Setting | Default | In scene | Meaning |
|---|---|---|---|
| Base Strength | 0.35 | | Wind between gusts |
| Gust Strength | 0.75 | | Added at the peak of a gust |
| Gust Frequency | 0.13 | | How often gusts come and go |
| Wind Audio | | `Wind_Bed` | Steady wind that never stops |
| Min Volume | 0.12 | 0.16 | Its volume between gusts |
| Max Volume | 0.5 | 0.34 | Its volume at the peak of a gust |
| Gust Audio | | `Wind_Gust` | Howling layer that swells with each gust |
| Gust Volume | 0.35 | 0.5 | Its volume at the peak of a gust |
| Indoor Volume | 0.4 | | Loudness under a roof, as a fraction of outdoors |
| Indoor Cutoff | 450 | | Under a roof, sound above this many Hz is cut |

- The wind blows along the object's blue (forward) axis.
- It sets both audio sources' volumes every frame, so change the volumes here, not on the audio sources.
- The two loops last 41 and 35 seconds, so the mix takes about 24 minutes to repeat.
- **Under a roof:** a ray goes straight up from the camera. If it hits anything other than a tree, the wind fades down and is
  muffled by the `AudioLowPassFilter` on the same object, over about a second.
- Other scripts can read `WindController.Gust` (0 to 1) and `WindController.Openness` (1 outdoors, 0 under a roof).
- Story scripts can set `WindController.Hush`: 1 silences the wind and the crickets, 0 is normal. [Apparition](#apparition) does.
- It sends `_GraveyardWind` and `_GraveyardWindTime` to the shaders; see [shaders.md](shaders.md).

## CricketChorus

`Environment/CricketChorus.cs`. Creates its own 3D audio sources when the game starts. Needs a player tagged `Player`.

| Setting | Default | Meaning |
|---|---|---|
| Songs | | `Cricket_A`, `_B`, `_C`, shared out between the crickets |
| Crickets | 6 | How many there are |
| Volume | 0.22 | Loudest a cricket gets |
| Distance | 7 to 20 | How far from the player one settles, in metres |
| Hush Distance | 4.5 | It goes quiet when the player is closer than this |
| Sing Time | 14 to 40 | Seconds of song |
| Rest Time | 4 to 16 | Seconds of silence between songs, and after being disturbed |

- Crickets only settle on objects whose names start with `Ground`, like the grass.
- One left more than 30 m behind moves to a new spot near the player.
- They get quieter in strong gusts and can't be heard under a roof.

## WindGrass

`Environment/WindGrass.cs`. Also runs in the editor. The grass has no GameObjects; it is drawn straight to the GPU.

| Setting | Default | In scene | Meaning |
|---|---|---|---|
| Material | | WindGrass | Must use the `Graveyard/Wind Grass` shader |
| Area | 70 x 70 | 104 x 162 | Metres covered, centred on the object |
| Density | 5 | 9 | Clumps tried per square metre |
| Height Range | 0.18 to 0.55 | 0.28 to 0.72 | Blade height in metres |
| Draw Distance | 38 | | Metres, in the Game view only |
| Seed | 7 | | Change it for a different layout |

- It drops a ray from 20 m up at each spot and plants grass only if the first thing hit has a name starting with
  `Ground`. Roofs, paths and graves therefore stay clear with no extra setup.
- Grass is placed once. After moving something in the editor, call `Rebuild()` or change any setting to refresh it.
- Clumps are grouped into 8 m cells, and cells that are out of view or too far away are skipped.

## GraveyardFog

`Environment/GraveyardFog.cs`, on `Atmosphere/Fog`. Also runs in the editor. Tells the [fog shader](shaders.md#graveyardfog) how thick
the fog is and where the buildings are. See [scene.md](scene.md#fog) for the boxes.

| Setting | Default | Meaning |
|---|---|---|
| Colour | dark blue-grey | Colour of the fog |
| Density | 0.045 | The same scale as Unity's exponential squared fog |

- Every child is one fog-free box: its position is the middle and its scale is the size. 16 at most, the limit in `FogFree.hlsl`.
- A scene without this component has no fog.

## TodaysDate

`Environment/TodaysDate.cs`, on `Mortuary/Missing Posters/Poster_Unknown/Date`. Needs a `TextMesh`. Writes the date from the player's
computer, and changes it at midnight.

| Setting | Default | Meaning |
|---|---|---|
| Format | `d MMMM yyyy` | As in 28 December 2026. Month names are always English |

The text saved in the scene is only a stand-in. Its material, `Poster_Ink`, uses the font's own texture.

## FlickerLight

`Environment/FlickerLight.cs`. Needs a `Light`.

| Setting | Default | Meaning |
|---|---|---|
| Starts On | on | Off for lamps the player has to switch on |
| Shimmer | 0.25 | How far the light dips, from 0 to 1 |
| Shimmer Speed | 6 | How fast it wavers |
| Blackouts Per Minute | 0 | Average number of cut-outs; 0 means never |
| Glow Renderer | | Optional: a glowing object to dim along with the light |
| Glow Material Index | 0 | Which of its materials glows |

- The light's Intensity in the Inspector is its full brightness.
- A blackout lasts 0.15 to 1.6 seconds, with a few flashes.
- Glow Material Index depends on the model's material order, so check it after regenerating a model. The mortuary bulbs
  are separate objects with one material each, which avoids the problem.
- The glow only shows if the material's emission is on. See "Glowing materials" in
  [asset-pipeline.md](asset-pipeline.md#glowing-materials).

From scripts: `On` switches it, as a [`LightSwitch`](interaction.md#lightswitch) does. `Fail()` makes it stutter and go out. `Steady`
stops the blackouts but not the shimmer. `Out` puts the lamp out until it is set back, and leaves `On` alone, so a scare never
turns on a lamp the player had off. While it is dark the `Light` is disabled, which saves its shadows.

## SecretDoor

`Environment/SecretDoor.cs`. An [Interactable](interaction.md). The panel sinks into the floor when the player uses it. It
opens once and stays open.

| Setting | Default | Meaning |
|---|---|---|
| Drop | 2.28 | How far it sinks. The panel is 2.25 m tall, so it ends just under the floor |
| Duration | 5 | Seconds the slide takes |
| Shake | 0.004 | Sideways judder while moving, in metres |
| Grind Sound | | `Stone_Grind`, on the same object |
| Prompt | Press E to push the stones | Leave empty for no hint |

- `IsOpen` is true from the moment it starts to move. Call `Open()` to trigger it from another script.
- The thud in `Stone_Grind.wav` lands at 5 seconds. If you change Duration, change the sound in `make_sounds.py` too.

## WanderingOff

`Story/WanderingOff.cs`, on `Scene 2 - Wandering Off`. While the player should be on their way somewhere, they say a line if they aren't: when they are
Too Far, or when Patience runs out. Once per game, as with every [spoken line](#dialogue).

| Setting | In scene | Meaning |
|---|---|---|
| Chapter | Locked Gate | Only during this one |
| Goal | `Fences/Main Gate Lock` | Where they should be going |
| Too Far | 12 | Metres further from the goal than the nearest they have been, in a straight line |
| Patience | 75 | Seconds without getting nearer by a metre |
| Building | `Atmosphere/Fog/Mortuary` | A box. Nothing counts while they are inside it, so they can go back for something they missed |
| Line | 5 | |

## GameSettings

`GameSettings.cs`. A static class, so it is on no object. It loads the saved options before the first scene, so they also
apply when `Graveyard.unity` is played directly.

| Option | Range | Default | What it does |
|---|---|---|---|
| `Volume` | 0 to 1 | 1 | Sets `AudioListener.volume`, squared so the slider sounds even. Covers every sound |
| `Sensitivity` | 0.2 to 2.2 | 1 | Multiplies the player's Mouse Sensitivity |
| `Quality` | Low, Medium, High | High | Picks the level of that name in Project Settings > Quality |

- Setting an option applies it at once. `Save()` writes them to disk (`PlayerPrefs`).
- Resolution and fullscreen are not here: Unity remembers them for a build by itself.
- In the editor, quality and volume go back to normal when Play mode ends.

Each quality level has its own URP asset in `Assets/Settings`:

| Level | URP asset | Render scale | Main light / other shadow maps | Shadow distance | Soft shadows |
|---|---|---|---|---|---|
| Low | `Low_RPAsset` | 0.7 | 1024 / 1024 | 25 m | Low |
| Medium | `Medium_RPAsset` | 0.85 | 2048 / 2048 | 35 m | Medium |
| High | `PC_RPAsset` | 1 | 2048 / 2048 | 50 m | High |

The `Mobile` level is only for phones and web, where the quality option does nothing. Renaming a level breaks the option
unless `QualityLevels` is changed too.

## Menu scripts

In `Scripts/Menu`. [scene.md](scene.md#the-main-menu-scene) describes the scene.

**`MenuScreen`** is the base of the two menus. It switches pages, keeps something selected, handles Esc, and fades to black
to load another scene. It runs on real time, so it works while the game is paused.

| Setting | Default | Meaning |
|---|---|---|
| Options Page, Options, Close Options, First Option | | The `Options Page` prefab and its parts |
| Fade Out Time | 1.8 | Seconds to black before the next scene |
| Page Fade Time | 0.2 | Seconds for a page to appear |
| Page Sound | `Page_Turn` | Played on changing page |

**`MainMenu`** is the title screen.

| Setting | Default | Meaning |
|---|---|---|
| Continue Game | | Hidden unless there is a save. Play is then called New game, and asks before starting over |
| Game Scene | `Graveyard` | Loaded by Play and Continue with `SceneManager`. Must be in the build's scene list |
| Play Sound | `Door_Creak` | Played on Play |
| Fade In Time | 2.5 | Seconds from black at the start. The wind fades with it |
| Drift, Drift Time | 0.012, 50 | How far the background sways, as a fraction of its size, and the seconds per sway |
| Wind Volume | 0.4 | Loudness of the wind behind the menu |

**`PauseMenu`**, on `Pause Menu` in `Graveyard.unity`, opens on Esc or a gamepad's Start.

- While paused, `Time.timeScale` is 0, all sound except the menu's is paused, and the `Player` input actions are off.
- Scripts that read the mouse or keyboard directly must check `PauseMenu.IsPaused`. Scripts that use the input actions and
  `Time.deltaTime` need nothing.
- While reading, Esc closes the book instead.
- Menu Scene (`SampleScene`) is loaded by Main menu, after saying where the player will carry on from.

**`OptionsMenu`** connects the options page to `GameSettings`. Resolution and display change only on Apply, then go back
after Confirm Seconds (10) unless the player chooses Keep. The editor ignores resolution changes: test them in a build.

**`MenuStepper`** is an option picked from a list with left and right. **`MenuHighlight`** colours the selected entry;
pointing at an entry selects it, so mouse, keyboard and gamepad share one highlight.
