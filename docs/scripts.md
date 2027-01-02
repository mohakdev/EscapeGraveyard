# Scripts

All scripts are in `Assets/Scripts`. "Default" is the value in code; the value saved in the scene wins, and is shown where it differs.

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
| [BloodMoon](#bloodmoon) | `Lighting/Moon` | The moon in the sky, which turns to blood as the devil comes |
| [TodaysDate](#todaysdate) | `Date`, on the last missing poster | Writes today's real date |
| [FlickerLight](#flickerlight) | Lamps, lanterns, candles, furnace | Shimmer and blackouts |
| [SecretDoor](#secretdoor) | `Church_SecretDoor` | The panel behind the altar that hides the caretaker's room |
| [Story](#story) | Nothing (static) | How far the player has got, and the save file |
| [StoryKeeper](#storykeeper) | `Story` | Puts the player back where they saved, saves, knows the current objective |
| [Handbook](#handbook) | `Undertaker's Handbook` | The book the player carries and opens with Tab |
| [TornPage](#handbook) | `Page By The Gate`, `Page In The Locker`, `Lenora's Letter` | A page or a letter that goes into the Handbook |
| [AppearsInStory](#appearsinstory) | `Scene 2 - The Page By The Gate`, `Scene 3 - Lenora Vane`, `Scene 4 - The Page On The Altar`, `The Chain` in the last tomb, `Scene 9 - The Escape` | Keeps things out of the world until a chapter starts or something has happened, or takes them away then |
| [OpensByItself](#opensbyitself) | `Scene 2 - The Door Opens` | The cutscene in which the guard room's door creaks open |
| [DoorInStory](#doorinstory) | `Church_Door`, the last tomb's gate, `Storage_SideDoor` | Locked until the story needs it, open by itself later |
| [Offering, Vessel](#offering-and-vessel) | `Five Vessels` | Laying the necklace and the mirror in vessels |
| [ObjectiveLine](#objectiveline) | `Interaction UI/Objective` | Shows what to do next |
| [Dialogue](#dialogue) | `Story` | The player's spoken lines |
| [Prelude](#prelude) | `Scene 0 - The Knock` in `Scene0` | The evening before the graveyard, from the first black to the blow |
| [Television](#television), [LitFromBehind](#litfrombehind), [DoorKnocks](#doorknocks), [Attacker](#attacker) | `Scene0` | The news, the curtain and the door's glass, the knocking, the man at the door |
| [WakeUpScene](#wakeupscene), [WakingBody](#wakingbody) | `Scene 1 - Waking Up`, and its `Own Body` | The opening cutscene, and the player's own body in it |
| [Apparition](#apparition) | `Scene 2 - Something Moving` | The ghost outside the mortuary |
| [BendingNeck](#bendingneck) | `Ghost_Head` and `Ghost_Hair` of all four ghosts | Bends the neck, and lets the hair hang |
| [WanderingOff](#wanderingoff) | `Scene 2 - Wandering Off` | A spoken line for a player who doesn't head for the main gate |
| [ChurchOpens](#churchopens) | `The Church Opens` | The cutscene in which the church shakes and the panel sinks |
| [PinMap](#pinmap) | `Grave Map` | The puzzle in the caretaker's room |
| [Shovel, HeldThing](#shovel-and-heldthing) | `Shovel`; `Held Necklace`, `Held Mirror`, `Held Shovel` and `Held Skull` under the camera | Taking the shovel, and what the player carries in their left hand |
| [DigSite, GraveEarth](#digsite-and-graveearth) | `Digging`, over the grave | Digging it up, stroke by stroke |
| [HoodedFigure](#hoodedfigure) | `The Figure In The Cell`, `The Figure That Hunts` | The devil until the car, with nothing in his hood |
| [CellScare](#cellscare) | The ritual room | He is at the bars as the skull is taken |
| [BloodSigil](#bloodsigil) | Every star of blood | Draws it, stroke by stroke |
| [SkullPlace, WallBurst](#skullplace-wallburst) | The caretaker's room | Where the skull goes, and the wall that breaks |
| [Release](#release) | `The Release` | The big cutscene: the statue, the cell, the grave |
| [Hunt](#hunt) | `The Hunt` | He comes after the player, and can catch them |
| [DeathScreen](#deathscreen) | `Death Screen` | YOU DIED, and trying again |
| [BeenHere](#beenhere) | A box in the caretaker's room | Remembers that the player has been there |
| [Escape](#escape), [Hotwire](#hotwire) | `Scene 9 - The Escape`, and its `Hotwiring` | From the main gate until the car is gone |
| [GetawayCar](#getawaycar), [RearMirror](#rearmirror), [DriverHands](#driverhands) | `Getaway Car` prefab | The car's moving parts, its mirror, and the hands at the wheel |
| [TimedScene](#timedscene) | | Base of Release, Drive and Ending: cutscenes that run by the clock |
| [Drive](#drive) | `Drive` in `Ending` | The road, both looks in the mirror, the crash |
| [Ending](#ending), [CreditShot](#creditshot) | `Credits` in `Ending`, and the pictures under it | The credits |
| [CreditTitle, CreditRoll](#credittitle-and-creditroll) | `Screen` in `Ending` | The names, and the list of everything borrowed |
| [WoodRoad, CrashSite](#woodroad-and-crashsite), [Daylight](#daylight), [CinemaScreen](#cinemascreen) | `Ending` | The way, the hour and weather, the black bars |
| [GameSettings](#gamesettings) | Nothing (static) | The player's options, saved between runs |
| [The Unholy Grave menu](#the-unholy-grave-menu) | Editor only | Plays the necklace, the mirror, the devil's skull or the ending without playing the whole game first, and works out where the devil can go |
| [Menu scripts](#menu-scripts) | `Main Menu` in `SampleScene`, `Pause Menu` | The title screen, options, credits and pause menu |
| [Interaction scripts](interaction.md) | Drawers, doors, books, camera, spider, rat, cot | Facing things and using them; the spider, rat and hand jumpscares |

How they connect:

```
Flashlight.IsLighting() <---- Crow (caws when lit)
WindController ---- global shader values ----> WindGrass.shader (bends the blades)
WindController.Gust, .Openness ----> CricketChorus (quieter in gusts, silent indoors)
PlayerInteractor ----> Interactable (Openable, HandDoor, Readable, SecretDoor, LightSwitch, DeskBell)
LightSwitch ----> RatScare ----> PlayerFear (Fear, Jolt, Gasp), PlayerHands (lowered)
LightSwitch, WakeUpScene, SpiderScare, RatScare, GrabScare, CeilingScare, Offering, OpensByItself ----> FlickerLight
KeyDoor, locked Openable ----> Keyhole (turns the key)
HandDoor, Keyhole, LightSwitch, DeskBell ----> ReachingHand ----> PlayerHands (the everyday left arm makes way)
Openable ----> SpiderScare (jumpscare on first opening) ----> PlayerFear.Scare()
Readable ----> BookReader ----> FirstPersonController.InputBlocked
TornPage by the gate ----> OpensByItself ----> Openable.OpenAlong()
Readable's On Interact ----> StoryKeeper.Remember() ----> the next objective
TornPage ----> Handbook ----> BookReader ----> HandbookScreen (torn pages, letters, objective)
Flashlight's Light ----> PlayerHands (arms trail with the beam; hand light on and off)
PickUp, KeyDoor, locked Openable, OpensByItself, SpiderScare, RatScare, GrabScare, BehindScare, CeilingScare, Offering ----> Story.Set() ----> StoryKeeper (saves)
Story.ChapterStarted, Story.Happened ----> AppearsInStory, DoorInStory
ChurchOpens ----> SecretDoor.Open(), FlickerLight, PlayerFear ----> StoryKeeper.StartChapter(6)
PinMap ----> Openable.Locked, .SetOpen() ----> TornPage ----> StoryKeeper.StartChapter(7)
Story words ----> HeldThing (what is in the left hand) ----> PlayerHands (the everyday left arm makes way)
DigSite ----> GraveEarth (each bite), Flashlight (laid in the grass), PlayerFear
PickUp of the skull ----> CellScare ----> HoodedFigure, FlickerLight, PlayerFear
SkullPlace ----> Release ----> BloodSigil, WallBurst, HoodedFigure, Dialogue-like line ----> StoryKeeper.StartChapter(8)
Story.ChapterStarted ----> Hunt ----> HoodedFigure, FlickerLight, Crow, StoryKeeper.Hold (no saving) ----> DeathScreen or Escape
Escape ----> Hotwire, Openable.OpenAlong(), FlickerLight.Out, WindController.Hush, PlayerFear, ReachingHand
Escape, Hotwire, Drive ----> GetawayCar, DriverHands (set every frame)
Escape, Drive ----> RearMirror.Viewer
Escape ----> NextScene (loads Ending, cuts to it) ----> Ending ----> Drive, then CreditShot, CreditRoll ----> SampleScene
Drive, CreditShot ----> Daylight ----> GraveyardFog.Set()
Hunt.HasShownHimself, Escape.HasStarted ----> BloodMoon ----> GraveyardFog.Set(), the moon's light, global shader values for NightSky.shader and GroundMist.shader
StoryKeeper.Objective ----> ObjectiveLine, HandbookScreen
Prelude ----> Television, LitFromBehind, DoorKnocks, HandDoor, Attacker, Dialogue, ReachingHand, PlayerFear ----> Graveyard (WakeUpScene)
WakeUpScene ----> WakingBody.Move() (set every frame)
WakeUpScene, Handbook, Apparition, WanderingOff, main gate's KeyDoor ----> Dialogue.Say()
Dialogue.IsTalking ----> ObjectiveLine (waits), PlayerFear (breathes quieter)
Apparition ----> WindController.Hush (silences wind and crickets), PlayerFear (Fear, Gasp)
BehindScare ----> PickUp (the letter), Flashlight.Aside, WindController.Hush, PlayerFear, PlayerHands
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
| Walk Speed | 4 | 3 in `Graveyard`, 2 in `Scene0` | Metres per second |
| Sprint Speed | 7 | 6 in `Graveyard`, 3 in `Scene0` | Metres per second |
| Jump Height | 1.2 | 1 | Metres |
| Gravity | -20 | | Stronger than real gravity, for a snappier jump |
| Camera Transform | | Player Camera | Tilted for looking up and down; the body turns left and right |
| Mouse Sensitivity | 0.1 | 0.5 | Degrees per pixel of mouse movement, multiplied by the player's [sensitivity option](#gamesettings) |
| Max Look Angle | 85 | | Limit up and down, in degrees |

- **The speeds differ between the two scenes on purpose.** Each scene has its own `Player`, so set them there, and don't copy one scene's speeds to the other.
  In `Graveyard` the [hunt](#hunt) and [Running Speed](#playerfear) depend on them.
- Mouse movement is already per frame, so it is not multiplied by `deltaTime`.
- While grounded, a small downward speed holds the player to slopes so `isGrounded` stays reliable.
- The pointer locks when the script is enabled. If switching windows frees it, a click takes it back. The player can walk
  while it is free, but not look. Esc opens the [pause menu](#menu-scripts).
- `InputBlocked`: while true the player can't walk, jump or look, but still falls. The reading screen uses it; cutscenes can too.
- `Sit(range)`: the player stays where they are and can only look, up to `range` degrees to each side, until `Stand()`. A cutscene that carries the player switches the
  `CharacterController` off, and they don't walk or fall until it is on again.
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

`Story/Story.cs`. Not on any object. Its chapters are steps with an objective each, **not** the scenes of the story: chapters 2 to 4 are all scene 2. [story.md](story.md) has the list. It holds the chapter and a list of things that have happened, such as `Taken: Mortuary Key`. That list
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
- `Story.Try(chapter, position, turn, done)` starts a part of the game as if it had been saved there, without ever saving. Editor only; the [Unholy Grave menu](#the-unholy-grave-menu) uses it.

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
| `Taken: Necklace` | Nothing, while she stands [behind them](interaction.md#behindscare) |
| and `Scared: Behind You` | Read the letter |
| `Taken: Necklace`, `Read: Lenora's Letter` | Take the necklace where it belongs |
| `Placed: Necklace` | Read the page on the altar |
| and `Taken: Page - The Looking-Glass` | Find the broken looking-glass |
| and `Taken: Broken Mirror` | Read the letter on the lid |
| and `Read: Doctor Marsh's Letter` | Take the mirror to the church |
| `Placed: Broken Mirror` | Nothing, until scene 5 is decided |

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

- **Letters** go in too: turn on Is Letter on the `TornPage`. The sheet then has [letter paper and writing of its own](interaction.md#the-handbook-on-the-reading-screen),
  so nobody takes it for one of the devil's pages. `Lenora's Letter` is one. Its On Interact still calls `StoryKeeper.Remember("Read: Lenora's Letter")`, which the objective waits for.
- **Without the Handbook**, pages are kept as loose sheets and Tab shows those. They go in when it is taken. With nothing at all, Tab only shows the objective.
- What the player has is remembered by the objects' names, like every `PickUp`.

## AppearsInStory

`Story/AppearsInStory.cs`. Keeps its Objects switched off until the chapter in From, and until everything in After has happened, then on for good. After uses the same words as [StoryKeeper](#storykeeper)'s steps. Until is the opposite: things that are there
until then, and gone from then on. Put it on their parent, not on one of them. With Behind Their Back ticked, both wait until the player is looking elsewhere.

## DoorInStory

`Story/DoorInStory.cs`, on the church's front door. Locked before the chapter in Unlocks (5), so that the [scare](interaction.md#ceilingscare) behind it isn't used up early.
Also on the storage room's side door: locked until the [ghost in the passage](interaction.md#passagescare) has been seen (After), so that everybody comes in by the front.
From the chapter in Opens (8) it stands open by itself: the player is running for their life then.

Also on both leaves of the [last tomb](scene.md#the-last-tomb)'s gate. After keeps them locked until the page on the altar has been read, and Opens is 9, a chapter that never starts.

## Offering and Vessel

`Story/Offering.cs`, on `Scene 3 - The Church/Five Vessels`, and `Story/Vessel.cs` on each of the five. There is one Offering for each thing: the necklace, and the broken mirror. Carrying one of them, the player can point at any empty vessel and lay it in there. It makes no difference which.
They step up to it, their hand comes up with the chain hanging from it, and lets it run down into the bowl. The altar's lamp goes out for a moment. Remembers `Placed: Necklace`, `Filled: Vessel_2` or whichever it was, and `Laid: Necklace in Vessel_2`. Games saved before there was a mirror don't have the last one; then the first full vessel holds the necklace. Until 2026-12-31 they were five chalices: `Story` turns `Chalice_` into `Vessel_` as it reads a save, so older games keep what was laid.

| Offering setting | Meaning |
|---|---|
| Item | The `PickUp`'s name |
| Hanging, Hangs, Laid | The necklace as it hangs from the hand, its length in metres, and as it lies in a vessel. Both are off in the scene |
| Stiff | Off for the chain, which gathers at the bottom. On for the mirror, which the hand holds by the handle and lays in the bowl as it is. Hanging then shares the hand's axes (z out of the fist, y up from the palm), and the first child of Hanging and of Laid must be the thing itself: the hand goes where that puts it, so that nothing jumps |
| Look Beside | Where the player looks meanwhile, from the vessel's rim: metres to the left, and up. Looking straight at it, their own arm covers it |
| Reach Time, Hesitate, Lower Time | Seconds. `Necklace_Laid` and `Mirror_Laid` are mixed to Lower Time |
| Lamps, Dark For | What goes out as it is let go, and for how long |

`Flashlight.Aside` keeps the torch off the hand meanwhile, or it would be a white blur.

## OpensByItself

`Story/OpensByItself.cs`, on `Scene 2 - The Door Opens`. A cutscene of about 7 seconds: the player has put the page by the gate away, and the guard room's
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

## The house's scripts

In `Story/Home`. What happens is in [story.md](story.md#scene-0-the-knock), where things stand in [scene.md](scene.md#the-house-scene).

### Prelude

`Prelude.cs` runs the scene as one long coroutine, `Run`, with a method for each part: the remote, the first knock, getting up, the door, the attack, the black.

| Setting | In scene | Meaning |
|---|---|---|
| Next Scene | `Graveyard` | Loaded during the black. Must be in the build's scene list |
| Hold To Skip | 1.5 | Seconds of holding E. 0 turns it off. It stops working once the door opens. The press has to begin in this scene |
| Seat, Stand, Doorstep | `Places` | Where his eyes are on the sofa, where he stands afterwards, and where he steps back to while the door swings |
| Seat Range | 180 | Degrees he can look to each side while he sits. 180 is all the way round; less feels as if the mouse were stuck |
| Watching | 44 | Field of view while he looks at the television. It goes back when he looks away |
| Near | 1.8 | Metres from Doorstep at which the knocking stops. Not before he has called out that he is coming and the hardest blows, `Pound_2`, have answered him |
| Stares | 0.85 | Seconds from the door's first movement until the man, who stands right in front of it, comes in. Any less and the door is still in his way |
| Background, Stops At Knock | | Sounds that are always there, and which of them the first knock silences |
| Hall Lamp, Lamp Fails | | Goes out as the door opens, so that the man has the light behind him |

- The hint for the television is its own text, not the [PlayerInteractor](interaction.md)'s: the player needn't aim at anything.
- The front door is a [HandDoor](interaction.md) that stays disabled until the knocking has stopped.
- It uses [Dialogue](#dialogue) for his four lines, but no [StoryKeeper](#storykeeper): nothing is saved here.
- Lightning comes every 17 to 27 seconds, thunder a second or two after it.

### Television

`Television.cs`, on `House_TV`. `SwitchOn()` runs for as long as the clip Glitch, 2 seconds. `Read(number)` runs until that report's voice ends. `BreakUp(seconds)` loses the station in snow, `SwitchOff()` cuts it off.

| Setting | Meaning |
|---|---|
| Reports | Voice, picture, caption, and the colour the picture throws into the room. Without a picture the newsreader is shown |
| Mouths, Eyes Shut | The newsreader with her mouth shut and wider and wider open, and blinking |
| Speaker, Tone | Her voice, and the filter on it that closes as the player walks away |

Her mouth follows how loud the voice is, measured by `Loudness` when the scene starts. The voice clips' Load Type must be Decompress On Load.

### LitFromBehind

`LitFromBehind.cs`, on the left curtain (for both) and on the door's glass. `Stand(across)` puts a shadow on it, `Pass(from, to, seconds, stops)` walks one past, `Headlights(turning, standing)` sweeps a car's lights
across, and `SetGlow(strength)` is for lightning. Shape Size and Shape Height place the shadow's picture, in parts of the surface.

### DoorKnocks

`DoorKnocks.cs`, on `House_Door`. `Knock(number)` plays one of five sounds, from polite to furious, and the door jumps as loud as the sound is at that moment, times its Force. `Stop()` silences it at once.
It lets go of the door between knocks, so that the door can open.

### Attacker

`Attacker.cs`, on `The Man At The Door`. `Show(time, eyes)` puts him where he is that many seconds after his first movement: from Waiting to Striking within Lunge (0.4), and the arm comes down at Hit At (0.62). At 0 he stands and waits, the crowbar across his body (Ready 135, Hand Down 50).
He is as wide as the door, so the line from Waiting (6, -2.17) to Striking (4.38, -2.06), Tuck (28, his elbow kept in) and Lift (0.4, he lifts the crowbar only once he is through) belong together: with these he touches neither the frame nor the door, open or closed. Any nearer than x 5.95 and the crowbar comes through the closed door.
He ducks by Duck on the way in, his free hand comes up by Grab, and his body pitches forward by Lean (4) with the blow. Come Over (80) and Across (30) bring the crowbar through the middle of the player's view on the last frame.
Keep Lean small: any closer and his face leaves the shadow of the hood.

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
| Looks | | 7 | Where the eyes go, in order: Pose, Move Time, Hold Time, Sound. The last has no Pose, which means standing |
| Body | | `Own Body` | Optional: the [player's own body](#wakingbody). Give it one pose for each look |
| Player, Interactor, Hands, Flashlight | | | Held back during the scene |
| Fear | 0.4 | | Starting [fear](#playerfear), for the breathing |
| Ringing | | `Wake_Ringing` | Played while the eyes are shut |
| Steady Lamps | | `Cold Storage Lamp` | Lamps that must not black out during the scene |
| Failing Lamp, Fail Sound | | none | Optional: a lamp that is on for the scene even if it starts switched off, then fails as the player gets control. `Lamp_Fail` is a sound for it |
| On Started, On Finished | | | Events, for voices and what comes next |

- It doesn't play when a saved game is continued.
- `Player` must be placed where the scene ends, standing beside the slab. The camera moves; the player's body doesn't.
- The blur is a post-processing volume made when the scene starts and removed when it ends.
- `6 Feet on the floor` is low on purpose (1.50 m, against 1.93 m standing): it is what makes the player feel themselves rise to their height.

## WakingBody

`Story/WakingBody.cs`, on `Scene 1 - Waking Up/Own Body`. The player's jacket, arms and legs, so that they see themselves on the slab. The object is switched off in
the scene; [WakeUpScene](#wakeupscene) switches it on, moves it in step with the eyes, and switches it off as the player gets control.

| Setting | In scene | Meaning |
|---|---|---|
| Poses | 7 | One for each look: Hips, Thighs, Knees (X left, Y right) and Toes, in degrees. The last has no Hips, which means standing |
| Hips | `Hips` | What everything hangs on |
| Left Leg, Right Leg | `Waking_Leg_L`, `_R` | Stiff models. They get a knee and an ankle when the scene starts, so `Waking_Body.fbx` must keep Read/Write on |
| Upper Body | `Chest And Arms` | Only shown lying down |
| Lying Poses | 3 | How many poses, from the first, count as lying |
| Splay | 4 | How far each leg turns outwards, in degrees |

- Each numbered look has a `Hips` child that says where the hips are for it. Moving a look in the scene moves its hips along.
- Thighs are measured from the spine, so a body that leans forward needs more: to have the thighs level, 90 plus the lean.
- The knees follow late, so that the feet clear the slab before they drop.

## Apparition

`Story/Apparition.cs`, on `Scene 2 - Something Moving`. During the Locked Gate chapter a ghost stands far off among the graves with its back to the
player. Once per game, when they look at it from the area with nothing in the way:

1. They freeze, and the wind and crickets stop dead. There is no other sound.
2. After Far Time they blink. It is now about 4.5 m away, facing them, its head on one side. One low hit sounds as their eyes open.
3. After Near Time they blink again, and nobody is there. They have control again at once, about 2 seconds after seeing it.
4. They gasp, and after Shock Time they say their line. Then the objective shows again.
5. The night stays silent until the next chapter, so the main gate's rattle is loud. The crickets start again some seconds later.

**It never moves while the player can see it.** It only changes place behind closed eyes, so it needs no animation.

| Setting | In scene | Meaning |
|---|---|---|
| Chapter | Locked Gate | When the figure stands there |
| Area | (12, 4, 20.8) | Where the player must be, in metres round this object |
| View Angle | 20 | How near the middle of their view it has to be, in degrees to either side. A glance shouldn't set it off |
| Far Range | 8 to 13.5 | How far away it has to be, in metres. Nearer than 8, it isn't there. Beyond about 12 m the fog swallows it |
| Figure, Head | `Ghost`, `Ghost_Head` | Move `Ghost` to change where it is first seen. It stands on clear ground at (10, -7), in moonlight, and the mortuary's walls hide it from everywhere indoors even with the doors open: check that again after moving it. It has no light of its own on purpose: a lit ghost looks staged |
| Far Head, Near Head | (20, 0, 0), (10, 0, 12) | How its head hangs with its back turned, and facing them |
| Near Range | 4.5 to 6.5 | How near it comes, in metres. **Never nearer than the first**: the ghost in their face is kept for the church |
| Far Time, Near Time | 0.9, 0.55 | Seconds they see its back, then its face. Too long, and it can be studied |
| Blink Time | 0.26 | |
| Shock Time | 1 | Seconds from the last blink until they speak |
| Fright | 0.85 | [Fear](#playerfear) it leaves behind, for the heartbeat. A little of it comes at first sight |
| Eyelids | scene 1's `Lids` | For the blinks |
| Sound, Volume | `Shade_Snuff`, 0.8 | The low hit when it is near |
| Line, Objective | 3 | What they say, and the reminder at the end |

- The near spot is worked out as it happens, from where the player stands: clear ground on the way to the figure, with its face in plain view. If there is
  none, the scare waits until there is. On 2026-12-29 there was one from every place it can be seen from.
- It is remembered by this object's name, like the spider.
- Keep it short: the player has to be able to doubt it.

## BendingNeck

`Environment/BendingNeck.cs`, on `Ghost_Head` and `Ghost_Hair` of every ghost. The head, hair and body are separate, and the scares turn the head. This keeps them
together: the top of the mesh goes with the head, the low end with something else, and what is in between bends. It works each mesh out once, as the scene loads.

| Setting | On the hair | On the head | Meaning |
|---|---|---|---|
| Head | `Ghost_Head` | `Ghost_Head` | What the top goes with |
| Low | Empty: the hair itself, so it hangs | `Ghost`, so the neck stays in the collar | What the low end goes with |
| Bend | 0.02, -0.26 | 0.02, -0.085 | Metres from the neck: above the first all head, below the second all low end |

A new ghost needs it on both. Without it her neck ends in the air as soon as her head turns.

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
| Running Speed | 5 | Faster than this tires the player. In `Graveyard` they walk at 3 and sprint at 6. In `Scene0` they sprint at 3, so running never tires them there |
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

**`static float Failure`** darkens it from 0 to 1 while something stops it from working, such as the [ghost in the storage room](interaction.md#passagescare). It still counts as on, for `IsLighting` and the F key.
`Aside` does the same for a hand or a sheet of paper right in front of it.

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

- Crows never share a perch, never pick one that is switched off, and only pick one well away from the player (1.6 x Flee Distance).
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
- `Set(colour, density)` changes it from a script. [Daylight](#daylight) and [BloodMoon](#bloodmoon) do.

## BloodMoon

`Environment/BloodMoon.cs`, on `Lighting/Moon` in `Graveyard.unity`. It puts a moon in the sky where the moon's light comes from, drawn by the [sky shader](shaders.md#graveyardnight-sky).
In the editor it shows the pale moon. The red only comes in Play mode: use **Unholy Grave > Play the devil's skull from the hunt** and walk out of the church.

It turns from the moment the devil stands outside the church (`Hunt.HasShownHimself`), not when chapter 8 starts, so the player is outdoors to see it. Blood creeps across the moon, it swells a little,
and the moonlight, the light from all round, the clouds, the fog and the mist go red with it. It stays red to the end of the scene. Somebody who is caught starts again under a pale moon and sees it turn again.
If the [escape](#escape) starts before he has shown himself, it is red at once.

| Setting | In the scene | Meaning |
|---|---|---|
| Width | 6 | Degrees across. The real moon is half a degree |
| Lowered | 9 | Degrees it stands below where its light comes from, so that it can be seen from the church door without looking up. The shadows don't change |
| Hunt, Escape | | What it waits for |
| Turn Time | 8 | Seconds until it is all red |
| Swells | 1.35 | How many times wider it is by then |
| Light Colour, Light Intensity | red, 0.9 | The moon's light on a red night. The pale one is whatever its `Light` is set to (0.55) |
| Fog, Fog Colour | dark red | The [fog](#graveyardfog), and its colour on a red night. Its density stays as it is |
| Above, Around, Below | dark reds | Light from the sky, the sides and the ground |

The colours of the moon and the clouds are on the material, `Assets/Settings/GraveyardSky.mat`.

## TodaysDate

`Environment/TodaysDate.cs`, on `Mortuary/Missing Posters/Poster_Unknown/Date`, and in `Ending.unity` on the newspaper, the toe tag and the headstone. Needs a `TextMesh`. Writes the date from the player's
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

## The devil's skull: its scripts

Scene 8, which is chapters 6 to 8: from the church opening until the main gate takes over. All in `Scripts/Story/Skull/` except [BeenHere](#beenhere). Everything they need in
the scene is under `Scene 8 - The Devil's Skull`, apart from the things in the player's hands (under `Player Camera`), `Death Screen`, and the key hints of the map (in `Interaction UI`).

What the story remembers, in order. Every script below waits for one of these and sets the next, so a saved game can start anywhere in between:

| Words | Set by | Starts |
|---|---|---|
| `Offered: All Five` | Not built yet: whatever takes the five items in chapter 5 | The church opens |
| Chapter 6 | [ChurchOpens](#churchopens) | "Look behind the altar" |
| `Been in: Caretaker's Room` | [BeenHere](#beenhere) | "Search the room" |
| `Unlocked: Grave Map`, `Unlocked: Drawer_Study_1` | [PinMap](#pinmap) | "See what is in the drawer" |
| `Taken: Page - The Devil's Grave`, chapter 7 | The torn page in the drawer | "Find something to dig with" |
| `Taken: Shovel` | [Shovel](#shovel-and-heldthing) | "Dig up the grave of no one" |
| `Dug: The Devil's Grave` | [DigSite](#digsite-and-graveearth) | "Go down and find the skull" |
| `Taken: Devil's Skull` | The `PickUp` on the altar, which also sets off [CellScare](#cellscare) | "Bring the skull to the church" |
| `Placed: Devil's Skull`, chapter 8 | [Release](#release) | "Escape the graveyard", [Hunt](#hunt), and the [car outside the gate](#escape) |

**To lead the story here:** call `StoryKeeper.Remember("Offered: All Five")` once the fifth item is in place, with the player in the church. Nothing else is needed.

### ChurchOpens

On `The Church Opens`. A second of silence, the ground shakes, and the panel behind the altar grinds down with lamplight behind it. The player has no control for about 8 seconds; holding E for a second skips it.

| Setting | Meaning |
|---|---|
| After | What has to have happened, in the story's words |
| Area | Box round the inside of the church. It waits until the player is in there |
| Door | The [SecretDoor](#secretdoor). Its Open From is chapter 6, so it can't be used before |
| Glow | Lamps behind the panel, which come up as it sinks |
| Dust, Dust Gap | Dust from the roof, one after another from the door to the altar |
| Lamps | Candles that gutter |
| Strength, Strain, Stagger | How hard it shakes, how far their view narrows, how far their knees give |
| Silence, Turn Delay, Opens At, Linger | The timing, in seconds. Opens At has to fit the grinding in `Church_Open` |

### PinMap

On `Grave Map`, the caretaker's map in the hidden room. The player leans in and pins five name tags where they were laid, as the register on the desk says. A wrong one drops out. With the
fifth, red thread makes a star and the drawer slides open. Move chooses a hole, E pushes the pin in, Esc or C steps back; pins already in stay in until the room is left by loading a save.

| Setting | Meaning |
|---|---|
| Size, Holes | The picture in metres, and each hole from 0 to 1 across and up. They belong to the picture `Map_Graveyard`, so change both |
| Pins | In the order the player takes them: the model on the rail, what its tag says, and the hole it belongs in, counted from 0 |
| Star | The way the thread runs, as holes |
| View Distance, Close Distance, Star Distance | From the eyes to the map. Keep 1.5 m in front of it clear |
| Fear Per Try | How uneasy a wrong place leaves them. It adds up |
| Drawer, Drawer Delay | A locked `Openable`. The page lies in it |

### Shovel and HeldThing

`Shovel` is a [PickUp](interaction.md#pickup) that refuses until chapter 7. It leans in the storage room's tool store.

`HeldThing` shows what the player carries in their left hand, from one story word (After) until another (Until): `Held Necklace`, `Held Mirror`, `Held Shovel` and `Held Skull` under the camera. Something new to carry needs one of its own, or it is only in the player's pocket. It sways with the step, trails behind quick
turns, drops out of sight whenever the hand is needed, and is drawn back from walls. Where Content stands in the scene is how it is carried; after moving it, choose **Aim the sleeve** in the component's menu.
Dangling is for what hangs from the fingers, such as the necklace's chain: it hangs straight down whichever way the player looks, and swings when they start, stop or turn.

### DigSite and GraveEarth

`DigSite` is on `Digging`, over the grave. With the shovel, E lays the torch in the grass and brings the shovel up in both hands. Every further press is one stroke: thrust, a push with the boot, levered out, thrown on the heap. The fourth scrapes on wood, the ninth
knocks on something hollow, and after the last the floor falls in. Every moment is worked out from the time alone, so Preview Bite and Preview Stroke show any of them in the editor. **Put Preview Stroke back to 0 before saving.**

| Setting | Meaning |
|---|---|
| From, Needs | Chapter 7, and `Taken: Shovel`. Before that the player only reads the stone |
| Back At to Ready At | The parts of a stroke, in seconds from the press |
| Ready, Back, Lifted, Thrown, Hanging | How the shovel is held: metres from the eyes, and degrees |
| Bites | One for each stroke: across, along, how deep. The last one goes through |
| Heap | Grows to the size it has in the scene |
| Blocker | Colliders that keep the player out until it is dug |
| When Dug, Until Dug | What comes and goes, such as the shovel left lying |
| Thrust Sounds, Throw Sounds | One each time, never the same twice running |

`GraveEarth` is the earth itself: a mesh with a height for every 4.5 cm, made in the script. Each bite takes earth out, the loose earth round it slides after, and in the end it falls away and bares the basement's steps. It has to fit
those steps: Step Rise and Step Run are the ones of `Cult_Basement`. **Show it dug** and **Show it whole** in its menu switch it in the editor.

### HoodedFigure

The devil as he is seen until the car: a robe, a hood with nothing in it but two red points, two grey hands, and the torn ends of his chains. **His face must never show before the mirror**, so there is nothing in the hood to see. There are two of them, `The Figure In The Cell` and
`The Figure That Hunts`. He has no skeleton and no animations: other scripts say where he stands, how far he kneels, what he looks at and what he reaches for. His robe's shapes are Kneel, Stream, Sway_L, Sway_R and Breathe. Use Kneel or Stream, not both.

If his model is made again, choose **Measure him again as he stands now** while he is in his imported pose.

### CellScare

On an object at the ritual room. He kneels in his cell. The player takes the skull, the candles go out, and he is at the bars, both arms out through them, reaching for it. After Strain seconds he never moves again; only the hood turns after them. The player keeps control all the time.

| Setting | Meaning |
|---|---|
| Room | It only happens with the player in this box, and he only watches them there |
| Kneels At, Stands At, Left Out, Right Out | Where he is and where his wrists are. The bars have to be at his elbows |
| Silence, Strain, Dark For | Its timing |
| Come Back, Weaker | How many candles burn again, and how brightly |

### BloodSigil

A star of blood that draws itself, on a quad with [Graveyard/Blood Sigil](shaders.md). The cutscene draws the ones in the hidden room. The small ones in `Stars On The Way Out` have Draws Itself on: from chapter 8 each starts as the player comes within Range.

### SkullPlace, WallBurst

`SkullPlace` is the middle of the hidden room's floor. It can only be pointed at with the skull in hand, and starts the [Release](#release).
Its Cross is the white chalk X that shows the spot. It appears once the player has taken the skull, so it is there when they come back to the room. The blood is drawn over it.

`WallBurst` breaks the false wall in front of the hall, and a second `Burst` the bars. The way of every piece is worked out beforehand, without physics, so it goes the same way every time and any moment can be shown. Pieces keep clear of the player's eyes and of the way out.

### Release

A [TimedScene](#timedscene), so it has the slider: **drag it back to 0 when you are done.** 45.5 seconds, in the table under [cutscene 4](story.md#cutscenes). Holding E for a second skips to the end.

| Setting | Meaning |
|---|---|
| Room, Cell, Close Up, Rising, Outside, Waking | The shots. Each is a list of camera places with what it looks at, the time, and the lens |
| Wakes At | Where the player stands afterwards |
| Floor Star, Stream, Wall Star | The [stars](#bloodsigil), and the stream that carries the blood from the floor to the wall |
| Lamps | The room's lamps. They die one after another |
| Fallers | Books and other things that fall as it shakes |
| Flares | Lights behind the wall and before it, as it goes |
| Rows | The candles in the hall, the nearest first |
| Statue Eyes, Statue Glow | They come last |
| Figure, Walk, Footfalls | Him: standing up in the cell, and his way out of the grave. The footfalls match his steps in the sound |
| Bars, Bent Frame, Bar Pieces | Before, once he has touched them, and as they burst |
| Church Lights, From Now On | Red light in and over the church. It stays |
| Dazed | A volume with a blur, `Settings/Dazed.asset` |

### Hunt

On `The Hunt`. From the release until the [escape](#escape) he comes for the player. He waits outside the church, dead still, until they have looked at him, come near, or hesitated; then he glides after them, always nearer than he should be.
Somebody who runs the right way just gets there. Anybody else is caught, and sees the [death screen](#deathscreen).

| Setting | Meaning |
|---|---|
| Ways | Where he can go: `Story/Hunt Ways.asset`. **After moving anything solid, choose Unholy Grave > Work out the devil's ways**, and look at the console: it says whether he can still get from the grave to the church and from the church to the gate |
| Gone By Then | Solid things that won't be there any more, such as the earth in the grave |
| Waits At, Wait Range, Wait Time, Wait Distance | Where he may stand first, and what makes him come |
| Patience, Enters At | If the player stays in the church he comes in after them |
| Speed | Metres a second over the metres between them. The player walks at 3 and sprints at 6 in `Graveyard`. **This is the difficulty.** 4.6 close behind them, 5.4 at 10 m, 6.4 from 18 m: a sprint gets away from him, a short stop is forgiven, a walk is not |
| Impatience | After this many seconds (46.7) he gets faster, by this much every second (0.0294), so nobody can lead him round a tomb for ever |
| Unseen For, Leap, Leap Nearest, Leap From | While nobody looks, he may be further on than he should be: by 3 m at most, only from 15 m away or more, and never nearer than 12 m. It counts as speed too, so change it together with Speed |
| Reading Distance | He waits at this distance while the player reads |
| Catch Distance, Catch Height | How near he has to be |
| Lamp, Torch, Crow Distance | What he does to lamps, the torch and crows as he goes by |

He passes through doors, and takes no notice of the invisible walls round the graveyard. His hand comes over the player's eyes before his hood could be looked into.

**His settings are matched to the player's sprint.** They were tuned for a sprint of 7. When it became 6, everything was scaled so that the hunt stayed as hard:
the values and slopes of Speed times 6/7, Impatience's rate times 6/7 twice, and every time (Wait Time, Patience, Impatience's seconds, Unseen For) times 7/6. Distances stay as they are.
If the [sprint](#firstpersoncontroller) in `Graveyard` changes again, do the same with new / old. These values are in the scene; the defaults in `Hunt.cs` are still the ones for 7.

### DeathScreen

On `Death Screen`, a canvas above the pause menu. YOU DIED, and one line: "One man, no papers. Drawer 4." Then **Try again**, or the main menu. Trying again loads the last save, which is always in the hidden room just after the release: nothing is
saved while he hunts.

### BeenHere

`Story/BeenHere.cs`. Remembers in the story that the player has set foot in a place, for a step in [StoryKeeper](#storykeeper) to wait for. Goes on an empty object that is a box, sized by its scale. `What` is the words, `From` the chapter it starts counting.

## The ending's scripts

In `Scripts/Story/Ending`. [story.md](story.md#scene-9-the-escape-and-the-drive) tells what happens, [scene.md](scene.md#the-ending-scene) how `Ending.unity` is laid out.

- **Two ways of running.** The escape is a coroutine in `Graveyard.unity`, because it starts wherever the player stands and waits for them to press E. The drive and the
  credits are [timed scenes](#timedscene): each moment is worked out from the time alone, so any of them can be looked at in the editor.
- **Nothing is saved** in either.
- The parts of the car, the mirror and the hands do nothing by themselves. The scene that uses them sets them every frame.

### Escape

`Escape.cs`, on `Scene 9 - The Escape` in `Graveyard.unity`. The gate, the run, getting in, and the way back until the cut. The hotwiring between them is [Hotwire](#hotwire).

It starts in chapter 8, as soon as the player is inside Area with the controls in their hands: not while reading, and not while a line is spoken. The car's lights flicker from the
moment it appears. The player loses control and doesn't get it back.

| Setting | In scene | Meaning |
|---|---|---|
| Chapter | Release | |
| Area | `Starts Here` | A box in front of the gate, sized by its scale |
| Leaves | the two leaves of the main gate | Door, and how far open it is over time. 3.2 and 3.5 seconds, one a little behind the other |
| Pieces | 5, under `Broken Lock` | What flies out of the lock: bolt, plate, spring and two screws |
| Watch, Run, Get In | 3, 7 and 6 places in `Eyes` | Where the eyes go; see below. They last 3.7, 4.45 and 3.5 seconds |
| Snap At, Creak At | 0.55, 1.35 | Seconds until the lock breaks, and until the gate moves |
| Lamps | 12 | They go out in this order, the furthest first, faster as they come nearer |
| First Lamp, Lamps Time | 1.7, 2 | Seconds into the run until the first goes out, and from then until the last |
| Steps, Steps Time | 8, 2.5 | Steps in one round of `Run_Steps`, and its length in seconds, so that the view bobs in step with the sound |
| Door | | How far open the car door is over time |
| Roof Strength, From Inside | 1.1, 2.2 | The lamp in the roof, and how much stronger the headlights are for someone sitting behind them |
| Full Beam | 6, 32 | The same once the engine runs: at the start, and with the gate far away |
| Road Beam, Road Strength | `Beams On The Road`, 480 | A light for the road ahead while reversing. The headlights alone only graze it |
| Driven, Turned, Steering | | Metres backwards, degrees of the car and degrees of the wheel, over the seconds since it went into reverse |
| Kerb | 47.6 | Z of the kerb the car jolts over |
| Cut At | 4.8 | Seconds of reversing until the cut |
| Next Scene | `Ending` | |
| Outside Cutoff | 380, 9000 | The gust loses everything above this many Hz with the car door shut, and open |

- **`EyePath`** is a way for the eyes: places, each with the second they are passed. The eyes run smoothly through all of them without stopping, from wherever they were, and never
  swing past a place where they turn round. The player's body stays under them until they are in the car.
- At the end of the first part `SitDown` puts the player in the seat: torch off, arms down, door shut, the outside dulled.
- **`NextScene.Prepare(scene)`** loads the next scene beside this one, switched off, while the player hotwires. `Cut(sound)` goes black, swaps the two, and lets one sound
  carry on across the cut: the engine. Between the two scenes it has a black camera and a listener of its own, so that the editor never shows "No cameras rendering" and the
  sound doesn't drop out.

### Hotwire

`Hotwire.cs`, on `Scene 9 - The Escape/Hotwiring`. The hands tear off the cover and pull out two wires, then touch them together each time the player presses E.

| Tries | Prompt | Turning | Turns | Dark | Gets In |
|---|---|---|---|---|---|
| 1 | Press E to hotwire the car | 1.5 | 3 | 0.6 | |
| 2 | Press E to try again | 0.7 | 2 | | |

- **Turning** is the seconds until the starter gives up, or until the engine catches on the last try. **Turns** is how often the lights dip in that time: match the sound in Starter.
  **Dark** is how long the lights stay out, and **Gets In** when, in that dark, the car sinks and the seat creaks. It is empty, so neither happens.
- Other settings: To Touch (0.32 seconds from the press until the wires meet), Field Of View (62 at the gate, 42 at the wires), Spark Strength (0.035), and where the wires and hands go.
  The spark is a light, a few particles and a flash with the material `Spark_Flash`.
- **To change the wait before "Press E to try again"**, change Dark on the first try (0.6). Leave Turning alone, as it is matched to the starter's sound. Gets In, if used, must
  stay well inside Dark. The last 1.1 seconds of the wait are the lamps flickering back, set in `Attempt` in the code.
- `View`, `Power`, `Shudder` and `Sunk` tell `Escape` where the driver looks, and what the lights and the springs do.

### TimedScene

`TimedScene.cs`. The base of `Drive` and `Ending`, for a cutscene that runs by the clock.

- `Show(time)` puts the whole picture where it belongs at one moment, whatever was shown before. `Length` is how long it lasts. A new timed scene has to supply these two.
- `Play()`, `Stop()`, `Now`, `IsPlaying`, and the event `Ended`.
- **Sounds** is a list of clips that start at a set second: At, Clip, Volume, and From, the source to play through (empty: from everywhere).
- **Show Moment**, a slider above the settings, shows any second in the editor, without sound. It moves the real objects, so undo or don't save afterwards if you only wanted to look.

### GetawayCar

`GetawayCar.cs`, on the prefab `Prefabs/Ending/Getaway Car`, in both scenes. Its Inspector only holds the car's parts.

| Set | Range | |
|---|---|---|
| `Headlights`, `Dials`, `Tails`, `Blinkers`, `Warnings`, `Radio` | 0 to 1 | Lamps. Tails above 0.5 is braking. The caller does the blinking. The headlights take more than 1 for full beam |
| `SpeedShown`, `RevsShown` | 0 to 110, 0 to 7 | Needles: miles an hour, thousands of turns a minute |
| `Door`, `RearDoor` | 0 to 1 | The two on the right: 66 and 72 degrees |
| `Steer(degrees)`, `Roll(metres)` | | Steering wheel and front tyres; how far the tyres have turned |
| `Sway(up, noseDown, left)` | metres, degrees | The body on its springs |

`Eye` is where the driver's eyes are, `Wheel` the steering wheel, for the hands.

**The headlights cast no shadows**, in either scene. In `Graveyard.unity` they lit almost nothing in Play mode with shadows on; why isn't known. Their full strength is 190 there and 520 in the drive, where
a third lamp of 2600, `Road Light`, lights the road.

### RearMirror

`RearMirror.cs`, on the same prefab. A true reflection: a second camera behind the glass, which only draws while the glass is in view.

| Setting | Default | Meaning |
|---|---|---|
| Half | 0.12, 0.034 | Half the width and height of the glass, in metres |
| Flatness | 1 (0.86 in `Ending.unity`) | 1 is a flat glass. Below 1 it is curved and shows more |
| Resolution | 420 | Height of the picture in pixels |
| Far Plane | 60 | How far it sees, in metres |

`Viewer` must be set to the camera that looks at it. `Position` is for a camera that turns towards it.

### DriverHands

`DriverHands.cs`, on the same prefab. The player's two hands at the wheel, with the shapes of [`ReachingHand`](interaction.md#handdoor-and-reachinghand): Key, Palm and Grip. The right hand is the left one mirrored.

`Put(side, shape, spot)` puts a hand on a spot, and `Put(side, shape, from, to, part)` part of the way between two; it lifts off by Lift (0.05 m) on the way. The sleeve follows from the shoulder. `Hide(side)`
takes it out of sight. A spot's blue arrow points into what the hand touches, its green one along the back of the hand.

### Drive

`Drive.cs`, on `Drive` in `Ending.unity`. From the cut to the crash, seen from the driver's seat.

| Setting | In scene | Meaning |
|---|---|---|
| Loosens | 7.6 | The hands loosen on the wheel |
| Radio On, Hymn In | 10.4, 11.8 | He switches it on, and the station comes in |
| Radio Fails | 20.5 | Static. The stranger is on the back seat from now on |
| Silent, Silent For | 21.9, 1.05 | Every sound is off. The gasp in Sounds comes right after it |
| Wheel Goes, Crash, End | 23.2, 25.2, 25.95 | The black starts at Crash |
| Starts At, Site At | 60, 479.26 | Metres along the road where the drive begins, and where the car leaves it |
| Lane, Site Right | -1.6, -4.6 | Metres to the right of the middle of the road: the car, and the crash |
| Speed | 24.5 falling to about 13 | Metres a second, over time. Changing it moves the crash: Site At has to follow |
| Looks | 10 | Where the eyes go: At, Time to get there, On (road, mirror, radio, sky), Beside and Lean to frame it, and Lens, the field of view |
| Crossings | 2.9 to 4.65, 22.68 to 24.4 | When a street lamp's light goes over the back seat, how strongly, and which way |
| Sweep Distance, Sweep Height, Fill Part | 4.5, 6.5, 0.06 | The light that plays the street lamp, and the weak one from the other side |
| Shine | | What glints in his eyes before the light finds him |
| Night, First Light, Hour | | Two [looks](#daylight), and which one it is over time: 0 night, 1 first light, 2 the look of the [crash site](#woodroad-and-crashsite) |
| Close Focus | | A volume that blurs the wood while the eyes are on the mirror |
| Engine, Breath and Hymn Volume | 0.5, 0.5, 0.6 | |

The real street lamps stand too high to shine onto the back seat, so `Seat Light` does it in step with them. Moving a crossing means moving its lamp under `Road/Street Lamps`.

### WoodRoad and CrashSite

`WoodRoad.cs`, on `Road`. The middle line of a road laid out of 20 m pieces. Turns has one entry for each piece: how far it bends, in degrees, right positive. `At(along, right)` is a spot on it. The pieces themselves are
placed in the scene, so **changing Turns doesn't move them**.

`CrashSite.cs`, on `Crash Site`. It stands where the wreck stands and faces the same way, and holds the sky as the car hits the tree.

### Daylight

`Daylight.cs`, on `Daylight` in `Ending.unity`. The hour and the weather. `Set(look)` applies a `Look`: colour and brightness of the sky, light from above, around and below, [fog](#graveyardfog), and the sun or moon with its
angles. `Look.Between(a, b, part)` mixes two. It uses copies, so the sky's material stays as it is.

### CinemaScreen

`CinemaScreen.cs`, on `Screen` in `Ending.unity`. `Black` (0 to 1) covers the picture. `Bars` (0 or 1) are the black bars that make it 2.39 times as wide as high (Width). A screen that is wider still gets none.

### Ending

`Ending.cs`, on `Credits` in `Ending.unity`. Plays the drive, then the credits, then loads the main menu.

| Setting | In scene | Meaning |
|---|---|---|
| Shots | 6 | The [pictures](#creditshot), in order |
| Black | 0.5 | Seconds of black after the crash. Every set is drawn once under it, so that no cut stutters |
| Roll Bars | 11 | How long the roll takes |
| Last Card, Last Card Time | , 7.5 | The name of the game, and its seconds |
| Menu Scene | `SampleScene` | |

- **The music is the clock.** Lengths are in bars of `Hymn_Credits` (`Ending.Bar`, 3.478 seconds), and the time is nudged towards what is being heard. 21 bars of pictures and 11 of roll bring the last card onto the
  last chord, at 111.3 seconds. Change a length, and another has to make up for it.
- `Ending.StartWithCredits` leaves out the drive, once. The [Unholy Grave menu](#the-unholy-grave-menu) uses it.

### CreditShot

`CreditShot.cs`, on `10 The Wreck` to `15 The Gate` under `Credits`. One picture of the credits.

| Setting | Default | Meaning |
|---|---|---|
| Bars | 3 | How long it stays. In order: 4, 3, 4, 3, 4, 3 |
| Sets | | Switched on for this picture only. Pictures can share one |
| Look, Fog | | The [hour and weather](#daylight), and how much thicker the fog gets over the seconds |
| Path | | Where the camera goes: Pose, At (seconds), Lens (field of view from top to bottom) and Focus (metres to what is sharp) |
| Aperture | 4 | A small number blurs everything else |
| Handheld | 0.12 | How much the camera breathes, in degrees. 0.05 to 0.22 in the scene |
| Title, Title Time | , 1 to 8 | Its lettering, and the seconds between which it shows |
| Parts | | What moves in it |

Things that move are **shot parts**, set from the second the picture is at:

| Script | Does |
|---|---|
| `ShotMove` | Moves an object through a list of places. Way: Ease, Even, Fall, Land or Jump |
| `ShotSwitch` | Shows objects between From and Until. With Until below 0 they stay off for the whole picture |
| `ShotLamp` | A lamp: Indicator blinks on the beat of the hymn, Failing cuts out, Shimmer only wavers |
| `ShotSound` | The sound of the place, with Volume and fades |
| `ShotParticles` | Steam, rain, fog. Before is how many seconds it has been going already |

### CreditTitle and CreditRoll

`CreditTitle.cs`, on each object in `Screen/Titles`. Lettering that soaks in like ink (Soak Time 1.7), stays, and dries out (Dry Time 1.3). Each line can have a Delay. Its material must use
[Graveyard/Ink](shaders.md#graveyardink).

`CreditRoll.cs` reads `Assets/Text/Credits.txt` and moves it up at an even speed, headings on the left and their lines on the right. Skipped (3) leaves out the first headings, whose people have had a picture of their own.
Gap (58) is the space between headings. More than Most Rows (5) lines under one heading are set side by side, with a dot in between.

### The Unholy Grave menu

The **Unholy Grave** menu at the top of the Unity editor plays a late part of the game without playing the rest first. It asks to save open scenes first, and is greyed out in Play mode. The save is never touched.

| Entry | Starts | Script |
|---|---|---|
| Play the necklace from the grave, the church door | Chapter 5, with scene 2 done. From the church door also with the necklace and the letter | `Scripts/Editor/PlayTheNecklace.cs` |
| Play the mirror from the page on the altar, the last tomb, the church door | Chapter 5, with scene 3 done. From the tomb also with the page read, and from the church door with the mirror in hand, before [the ghost from above](interaction.md#ceilingscare) | `Scripts/Editor/PlayTheMirror.cs` |
| Play the devil's skull from the church, the hidden room, the storage room's door, the shovel, the grave, the way down, the skull, the hunt | Chapters 6 to 8, with everything done that comes before | `Scripts/Editor/PlayTheSkull.cs` |
| Play the ending from the gate, the drive, the credits | Chapter 8 on | `Scripts/Editor/PlayTheEnding.cs` |
| Work out the devil's ways | Nothing. It works out where he can go, for the [Hunt](#hunt) | `Scripts/Story/Skull/Editor/HuntWays.cs` |

From the gate, the player stands inside it in chapter 8 with the torch and everything they would have done by then. The start spot has to be inside
the [escape](#escape)'s Area: then it begins by itself. Outside it the player has to walk, and the devil comes for them if they don't.

`TimedSceneEditor.cs`, in the same folder, is the slider of [TimedScene](#timedscene). Neither goes into a build.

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
| Game Scene | `Graveyard` | Loaded by Continue with `SceneManager`. Must be in the build's scene list |
| New Game Scene | `Scene0` | Loaded by Play and New game. It leads to the graveyard by itself |
| Play Sound | `Door_Creak` | Played on Play |
| Fade In Time | 2.5 | Seconds from black at the start. The wind fades with it |
| Drift, Drift Time | 0.012, 50 | How far the background sways, as a fraction of its size, and the seconds per sway |
| Wind Volume | 0.4 | Loudness of the wind behind the menu |

**`CreditsPage`** fills the main menu's credits page from `Assets/Text/Credits.txt`, which the [ending's roll](#credittitle-and-creditroll) reads too. A line that starts with `# ` is a heading, an empty line a gap. It scrolls with
the mouse wheel, the bar, the up and down keys or a gamepad. Settings: Gap (18, height of an empty line) and Key Speed (800, how far a held key scrolls in a second).

**`PauseMenu`**, on the prefab `Prefabs/Menu/Pause Menu`, opens on Esc or a gamepad's Start. It works in any scene, with or without a player, and brings its own `EventSystem`: a scene must not have a second one.
In `Ending.unity` it asks "Leave before the end?", and in `Scene0.unity` it says that this part isn't saved.

- While paused, `Time.timeScale` is 0, all sound except the menu's is paused, and the `Player` input actions are off.
- Scripts that read the mouse or keyboard directly must check `PauseMenu.IsPaused`. Scripts that use the input actions and
  `Time.deltaTime` need nothing.
- While reading, Esc closes the book instead.
- Menu Scene (`SampleScene`) is loaded by Main menu, after saying where the player will carry on from.

**`OptionsMenu`** connects the options page to `GameSettings`. Resolution and display change only on Apply, then go back
after Confirm Seconds (10) unless the player chooses Keep. The editor ignores resolution changes: test them in a build.

**`MenuStepper`** is an option picked from a list with left and right. **`MenuHighlight`** colours the selected entry;
pointing at an entry selects it, so mouse, keyboard and gamepad share one highlight.
