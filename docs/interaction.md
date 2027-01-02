# Interaction

The player faces something, a hint appears, and E (`Player/Interact`) uses it. Scripts are in `Assets/Scripts/Interaction`.

```
PlayerInteractor (camera) --looks for--> Interactable
                                           |-- Openable    drawers, cupboard doors, morgue trays
                                           |     '-- HandDoor  doors and gates --> ReachingHand (the player's hand)
                                           |-- Readable    books and notes --> BookReader (the reading screen)
                                           |-- SecretDoor  the church panel
                                           |-- LightSwitch a switch on the wall --> FlickerLight
                                           |-- DeskBell    the bell at reception --> ReachingHand
                                           |-- PickUp      something to take and carry
                                           |     |-- Handbook, TornPage  the book the player carries, its pages, and letters kept in it
                                           |     '-- KeyItem  a key --> KeyDoor or a locked Openable, turned in a Keyhole
                                           |-- KeyDoor     the lock on a door, until that key is used
                                           |-- CodeLock    a padlock with number wheels --> Knocking
InteractablePart: an extra object that counts as part of an Interactable (the front door leaves, while locked)
```

## Adding things

**A drawer, cupboard or book.** Drag a prefab from `Assets/Prefabs/Interactables` into the scene:

| Prefab | What it is |
|---|---|
| `Furn_Cupboard` | Tall cupboard: two doors, two drawers |
| `Furn_Chest` | Chest of four drawers |
| `Furn_Bedside` | Small cabinet: one drawer, one door |
| `Book_Leather`, `Book_Red`, `Book_Blue` | Closed books |
| `Book_Open`, `Note` | Open book, single page |

**Something to read.** Create > Graveyard > Book Text makes a text asset. Type the title and pages, then drag it into the
Text box of a book's `Readable`. All texts are in `Assets/Story/Books`. **The current ones are placeholders** until the
real story is written: edit them there and every book using them changes.

**Something inside a drawer.** Make it a child of the drawer object, so it moves with it.

**What a piece of furniture holds.** Each drawer, and the body of a cupboard, has a child `Inside` that only shows a mesh from `Furn_Insides.fbx`. It has no
collider and can't be used. To fill a piece differently, change the mesh and materials of its `Inside` objects to another set's, in the scene. Without a change a cupboard has the
`Undertaker` set, a chest `Home` and a bedside cabinet `Guard`.

| Set | Where | What it is |
|---|---|---|
| `Dead` | Chest in the storage room's boiling room | What was taken off the dead: clothes and shoes with tags, a child's among them, letters, spectacles, wedding rings, stopped watches, cut-off hair with names |
| `Undertaker` | Cupboard with the coffins | Bottles and jars, linen, lining cloth, coffin handles, plates and screws, thread, scissors |
| `Digger` | Cupboard with the tools | Rope, tins, nails, chisels, boots, candles |
| `Church` | Cupboard in the church | Chalices, wine, candles, hymn books, rosaries. The Hymn Book lies on its pile of cloth, whose top has to stay 1.10 m up |
| `Vestry` | Chest in the church | Altar cloths, a stole, cassocks, letters |
| `Guard` | Bedside cabinet in the guard room | Blankets, empty bottles, papers, keys |
| `Home` | Chest in the player's home (Scene 0) | Ordinary clothes and small things |

**A door or gate.** Place it shut, add a `HandDoor` and a `MeshCollider`, and set Turn, Handle, Push Area and Half Thickness. The
pivot must be on the hinge line. Copy the settings from a similar door.

**Something new to use.** Write a class based on `Interactable`, with a `Prompt` and a `Use()` method. The object needs a
collider.

**Story events and cutscenes.** Every interactable has an On Interact event in the Inspector that runs each time it is used.
From code: `OnInteract`, `Openable.SetOpen()`, `Openable.Locked`, `Readable.HasBeenRead`. To freeze the player during a
cutscene, set `FirstPersonController.InputBlocked` to true and `PlayerInteractor.Allowed` to false.

## Interactable

The shared base. `Prompt` is the hint, `CanInteract` says whether it can be used now, `Interact()` uses it.

## PlayerInteractor

On `Player Camera`.

| Setting | Default | Meaning |
|---|---|---|
| Reach | 2.6 | Metres from the eyes. A `Readable` can have a shorter one of its own |
| Forgiveness | 1 | Scales the room for error round everything usable. 0 means the crosshair must be exactly on it |
| Prompt Text, Dot | | In `Interaction UI` |

1. Whatever the crosshair is on is used, and nothing else beside it. The one exception is a small thing kept inside it, such as
   a note in an open drawer, when the crosshair passes within that thing's own padding.
2. If the crosshair is on nothing usable, it takes the thing it passes closest to, within that thing's `AimPadding`: 14 cm for
   furniture and doors, 30 cm for morgue trays, 5 cm for keys, 4 cm for books. A new type can override `AimPadding`.
3. Doors and gates also need the player within arm's reach, 1.5 m. A new type can override `Reach`.

The ray ignores the player's own body. The eyes sit at the top of the player's capsule, so without that, looking down at a table
would find the player and nothing else. **Test aiming in Play mode with the real player**, not only by calling `Find()` in the editor.

A closed door hides what is behind it. Gaps between bars don't matter: looking through a gate still
picks the gate. The collider's own object is checked first, then its parents: a note in a drawer is
read, and the drawer round it is closed. `Find()` answers "what would a player standing here use?", which is handy for testing.

## Openable

| Setting | Default | Meaning |
|---|---|---|
| Slide | | Metres it moves when open, along its own axes. Forward is out of the furniture |
| Turn | | Degrees it turns when open |
| Duration | 0.6 | Seconds |
| Starts Open | off | |
| Starts Ajar | 0 | Partly open when the game starts, 0 to 1. From 0.5 it counts as open, so the first E shuts it |
| Blocks Player | off | On for morgue hatches and trays and the front doors: they push the player back as they move, and are solid once still. Small drawers never block, so nobody gets stuck |
| Open Prompt, Close Prompt | "Press E to open", "Press E to close" | The trays say "pull out" and "push in" |
| Aim Padding | 0.14 | How far beside it the player may point, in metres. 0.3 on the trays, which are thin |
| Inside | none | For doors: something behind it, such as a morgue tray. It can only be used while the door is open, and slides back in before the door shuts |
| Twin | none | The other half of a double door too narrow to pass one leaf at a time: both open and shut together. Set it on both |
| Locked, Locked Prompt | off | The player only finds out by trying it |
| Key, Key Prompt, Keyhole | none | The key that unlocks it, the hint once the player has that key, and where it goes. See [KeyItem](#keyitem-and-keydoor) |
| Open, Close and Locked Sound, Volume | | Something already partway skips that much of the sound, so it still ends as the movement does |

- Place the object in its **closed** position. `Starts Open` opens it when the game starts.
- `IsOpen` changes as soon as it starts to move; `IsMoving` is true until it stops.
- `OpenAlong(curve, sound)` opens it by itself along a curve of its own, for cutscenes such as [OpensByItself](scripts.md#opensbyitself) and
  [Escape](scripts.md#escape).
- A tray pushes the player away from itself; a door pushes them straight back from its frame. If there is no room behind them, it
  waits until they step aside.

- Each morgue cabinet is two of these: the `Hatch_`, whose Inside is the `Tray_`. The first E swings the hatch open, the next pulls
  the tray out. Using the hatch again puts both away.

## HandDoor and ReachingHand

`HandDoor` is an `Openable` for hinged doors and gates. E brings the player's left hand up; the door moves once the hand is on it.

- **Swings away from the player:** a flat palm pushes it, just below where they look and as near to straight ahead
  as Push Area allows.
- **Swings towards the player:** the hand closes round the Handle and pulls.
- The hand follows the door for its first 50 degrees, or until it is 1.6 m from the eyes, then lets go. E reverses a door that is
  still moving.

| HandDoor setting | Default | Meaning |
|---|---|---|
| (all of [Openable](#openable)) | | Turn is about Y only |
| Handle | (0.95, 1.2, 0.05) | What the hand grips, along the door's own axes. Z is the distance out from the middle of the door, and works on both sides |
| Push Area | (0.6, 0.9) | Nearest and furthest from the hinge that a palm may push, in metres |
| Half Thickness | 0.05 | Middle of the door to its face, in metres |
| Reach Time | 0.4 | Seconds until the hand touches it |

`ReachingHand` is on `Player Camera/Reaching Hand`. It holds the left hand in three poses (`Reach_Key`, `Reach_Palm`,
`Reach_Grip`) and one sleeve, which always points back to the shoulder. The everyday left arm drops out of view meanwhile.

| ReachingHand setting | Default | Meaning |
|---|---|---|
| Hands | | Key, Palm, Grip, in that order, each with the middle of its wrist. The wrists are fixed by `reach()` in `make_models.py`. Palm and Grip are scaled to 1.2 in the scene to read better at arm's length; leave Key at 1, as it carries the key |
| Shoulder, Rest | (-0.34, -0.5, -0.05), (-0.26, -0.5, 0.3) | Where the arm comes from, and where the hand waits out of view. Metres from the eyes |
| Return Time | 0.4 | Seconds to drop back out of view |

To use the hand for something new: `ReachingHand.Current.Take(shape, spot, time)`, wait for `IsTouching`, then `Release()`. The
spot's z points into the thing being touched.

## PickUp

Something the player takes and keeps. E hides it, plays its Sound and shows its Message. `Taken` tells other scripts, and is still
true after loading a saved game. **Give each one its own name**, because that is how [it is remembered](scripts.md#story).

| Setting | Default | Meaning |
|---|---|---|
| Prompt | "Press E to take it" | |
| Message | empty | Shown once taken |
| Sound, Volume | , 0.8 | |

There is no inventory screen. The object needs a collider.

## KeyItem and KeyDoor

`KeyItem` is a `PickUp` that fits a lock. Each lock points at the one key that fits. A lock is either a `KeyDoor` or a locked `Openable`, and both turn the key in a `Keyhole`.

**A locked drawer or cupboard.** On its `Openable`, tick Locked, drag the key into Key, and give it a child with a `Keyhole`.
`Lock_Plate` is the metal plate to put round the hole. E uses the key, and a second E opens it.

**A locked door.** `KeyDoor` is only the lock, and sits on an empty object by the door (`Mortuary/Front Doors`). Each leaf has a
`HandDoor` that does the moving and an `InteractablePart` whose Whole is the `KeyDoor`. Using the key removes those parts, so from
then on the player uses the leaves themselves. Place the leaves shut. `IsUnlocked` tells story scripts whether the key has been used.

| KeyDoor setting | Default | Meaning |
|---|---|---|
| Key, Leaves | | The key that fits (none: it can't be opened, like the main gate), and the `HandDoor` on each leaf |
| Keyhole | | The `Keyhole` on the leaf that has the lock |
| Locked Prompt, Key Prompt | | Hints without the key (after trying the door) and with it |
| Locked Sound, Volume | , 0.9 | |
| On Opened | | Runs when the player first pushes an unlocked leaf, and once more after loading a saved game. Hook the next story scene in here |

## Keyhole

On an empty object in the middle of the hole, z pointing in, as a child of the drawer or leaf it locks. The player steps up to
it and is held there while the left hand puts the key in and turns it. The key stays in the lock and moves with it.

| Setting | Default | Meaning |
|---|---|---|
| Key Depth | 0.055 | Metres the tip goes in. 0.036 on the reception drawer, whose key is smaller |
| Reach Time | 0.7 | Seconds the hand takes to bring the key to the lock |
| Unlock Time | 1.6 | Seconds from the key going in until the hand lets go. It is timed to the bolt in `Key_Turn` |
| Sound, Volume | `Key_Turn`, 0.9 | |

## CodeLock and Knocking

`CodeLock` is a padlock with number wheels, on `Guardroom/Locker Lock`. E leans in. A and D choose a wheel, W and S turn it (hold to keep
turning), E pulls, Esc steps back. With the right code it drops off, there is a silence, and the door opens by itself. From then
on the door is an ordinary `Openable`. An `InteractablePart` on the door points here until then.

| CodeLock setting | Default | Meaning |
|---|---|---|
| Code, Starts At | 0140, 5829 | What opens it, and what the wheels show first. As many digits as there are wheels |
| Door | `DoorL_Locker_1` | |
| Wheels, Shackle | | Parts of the `Padlock` model, wheels from left to right |
| Keys | `Interaction UI/Lock Keys` | Text shown while at the lock |
| View Distance, Lean Time | 0.2, 0.5 | Metres from the eyes, and seconds to get there |
| Glow | | Small light on the lock while the player is at it |
| Knocking | `Under The Floor` | Optional |
| Fear Per Try | 0.12 | [Fear](scripts.md#playerfear) added by each wrong try, up to 0.7 |
| Silence | 2 | Seconds from the padlock landing until the door opens |
| On Opened | | Runs as the door starts to open. Hook the guard's jumpscare in here |

- `CodeLock.IsOpen` is true while the player is at a lock, and Esc doesn't pause the game then. `IsSolved` is [remembered](scripts.md#story).
- `Knocking` knocks in threes from wherever its `AudioSource` is. `Begin()`, `Faster()` and `Stop()`. Pause (3.2) and Gap (0.42) are
  the seconds between groups and between knocks at first, and Quicken (0.72) is what each Faster multiplies them by.

## LightSwitch

The player's hand flips the lever and the lamps go on or off. On a `Light_Switch` model with a `BoxCollider`, against the wall with
z pointing out of it. The lever always shows whether the first lamp is on, whatever switched it.

| Setting | Default | Meaning |
|---|---|---|
| Lamps | | The `FlickerLight`s it works. Untick Starts On on each, or the room is lit from the start |
| Lever, Tilt, Lever Length | `Light_Switch_Lever`, 28, 0.034 | The moving part, how far it tilts each way, and where the fingers go |
| Reach Time | 0.3 | Seconds until the hand touches it |
| Pilot | child `Pilot` | Faint light that shows where the switch is, on while the lamps are off. The player has no torch in the mortuary |
| Sound, Volume | `Switch_Click`, 0.7 | |

`IsOn` tells story scripts whether the light is on.

## DeskBell

The bell on the mortuary's reception desk (`Mortuary/Reception Bell`). The player's hand comes down on the button, and it rings. They can ring it as often as
they like. Nothing comes of it: it is only a detail. To make something answer, use its On Interact, which runs as the hand sets off.

| Setting | Default | Meaning |
|---|---|---|
| Button, Button Height, Travel | `Desk_Bell_Button`, 0.016, 0.007 | The moving part, from its pivot to its top, and how far it goes down. Metres |
| Palm Behind | 0.1 | How far the palm stays back from the button, so that the fingers press it. Metres |
| Reach Time | 0.3 | Seconds until the hand touches it |
| Sound, Volume | `Desk_Bell`, 0.8 | Starts when the button is all the way down |

## ScreenMessage

On `Interaction UI/Message`. `ScreenMessage.Show("...")` fades a line in below the hint, holds it for Show Time (3 seconds) and fades it out. It waits
while a book is open.

## SpiderScare

On `Mortuary/Spider`. Set off by opening `Hatch_3_2` (middle of the cabinet wall). Once per game, and with no warning on purpose:
nothing flickers, sounds or shows beforehand.

1. The hatch swings open as usual. The moment it is out of the player's view the spider leaps out onto their face, with the sound.
   If the player stands to the side, with the hatch between them, the spider waits for it to stop, climbs out over or round it while their eyes snap towards it, and leaps from there.
   It never passes through anything solid: it looks for the shortest free way each time, so other open hatches and trays count too.
2. It bites twice, with the lamps out, lit by its own glow. If the player has the torch, it flashes too. The player can't move.
3. Black, and it is gone. The gasp, panting and heartbeat follow.

| Setting | Default | Meaning |
|---|---|---|
| Trigger | `Hatch_3_2` | The `Openable` that sets it off. Pick another to move the scare, and move the spider behind it |
| Delay | 0.5 | Seconds from opening to the leap. Less, and it comes through the hatch; more, and the player sees an empty cabinet first |
| Leap Time, Cling Time, Bites | 0.16, 1, (0.34, 0.69) | Seconds; bites count from landing. `Spider_Scare` is mixed to these, so change both together |
| Door Wait, Corner Time | 0.8, 0.2 | Only from the side: the longest it waits for the hatch, and the seconds it takes to come round. The sound starts after that, so the bites still fit |
| Face Position, Lunge | (0, -0.07, 0.27), 0.09 | Where it holds on, in metres from the eyes, and how much closer each bite comes |
| Fright | 1 | How hard it hits, passed to [`PlayerFear`](scripts.md#playerfear) |
| Torch, Lamps | , cold storage and corridor | What goes out or flashes |
| Glow | `Spider Glow` | Small light on the spider, on only while it attacks |
| Attack Sound, Volume | `Spider_Scare`, 1 | |

The spider is invisible until it is set off. `Scare()` starts it from a story script.

## RatScare

On `Scene 1 - The Rat`, in the middle of the mortuary's viewing chapel. Once per game.

1. Set off by the chapel's light switch, or by standing in the room for Wait seconds without using it. The lamp stutters and something
   scratches in the wall, then stops.
2. Silence. It waits here until the player is in the room, free to move, looking roughly towards the coffin and not too close to it.
3. A shriek at their feet. The view is pulled down, and a rat runs out from between them, stops, looks back as the lamp goes out, and
   bolts into the gnawed hole under the coffin. The player can't move for about 2 seconds.
4. They gasp. Last Delay seconds later comes one slow scratch from inside the coffin.

| Setting | Default | In scene | Meaning |
|---|---|---|---|
| Trigger, Wait | , 1.5 | `Light Switch Chapel` | What sets it off, and the seconds in the room that do so too |
| Area | (2.6, 4, 5) | | Where the player has to be, in metres round this object. Drawn as a box when it is selected |
| Rat, Glow, Hole | | children | The model, a small light so it can be made out in the dark, and where it goes. The hole's z points out of the wood |
| Glow In Dark | 0.25 | | How much of that light is left while the lamp is off |
| Run Speed, Dash Speed | 1.9, 2.8 | | Metres per second, before and after it stops |
| Stop Before, Look Time | 0.7, 0.8 | | Metres from the hole, and seconds it looks back |
| Fright | 0.75 | | [Fear](scripts.md#playerfear) it leaves them with |
| Turn Speed, Strain | 420, 28 | | How fast the view is pulled down, in degrees per second, and how far it narrows on the rat |
| Lamp | | `Chapel Lamp` | |
| Wall, Last Place | | children | Where the first and last scratching come from |
| Silence, Last Delay | 1.1, 2.6 | | Seconds |
| Wall Sound, Shriek, Run Sound, Dash Sound, Last Sound | | `Rat_Scratch`, `Rat_Shriek`, `Rat_Run`, `Rat_Dash`, `Coffin_Scratch` | |

The rat is moved by code, with no animation clips: `Gallop` bends the back and swings the legs and tail, `Freeze` holds it still. The room is
only 3 m across, so without the pull on the view the player would never see the floor at their feet. `Scare()` starts it from a story script.

## GrabScare

On `Guardroom/Under The Cot`, on the floor at the middle of the cot's edge, z pointing into the room. Once per game, with no warning on purpose.

1. Set off by walking up to the Folded Note beside the bed: near it, facing it, and close enough to the cot for the arm.
2. A hand shoots out from under the cot and takes the player's ankle. The view is pulled down to it, the lanterns stutter, and the leg is pulled twice.
3. It lets go in the middle of the second pull, one finger after another, and slides back into the dark. The player stumbles back, looking at the bed.
   About 2.4 seconds in all. The heartbeat and panting follow, and the note can be read as usual.

| Setting | In scene | Meaning |
|---|---|---|
| Bait, Bait Distance | `Folded Note`, 1.35 | What they are on their way to, and how near they must be, in metres. The note's own Reach is 1.45, so it can't be read from anywhere the hand wouldn't come |
| Arm Reach, Width | 1.3, 2.1 | The strip along the bed where it can happen, in metres. Drawn as a box when it is selected |
| Strike Time, Second Pull, Let Go At, Gone At, End At | 0.12, 0.58, 1.1, 1.65, 2.4 | Seconds. `Cot_Grab` is mixed to these, so change both together |
| Hand, Grip Height, Glow | `Grab_Hand`, 0.17, `Glow` | The hand's five blend shapes open the fingers. The glow is a small light, on only while it is out |
| Legs, Held Leg, Other Leg | `Player_Legs` | The player's own legs, seen only now |
| Pull Angle, Stand Back | 42, 0.8 | How far the leg is pulled, in degrees, and how far from the bed the player starts back to. Any nearer and they would look straight down |
| Sag, Lean, Stumble | 0.3, 0.08, 0.5 | Metres their eyes drop and go back, and that they stumble |
| Turn Speed, Strain, Fright | 620, 18, 1 | Degrees per second, degrees the view narrows, and the jolt passed to [`PlayerFear`](scripts.md#playerfear) |
| Lamps, Sound | the two lanterns inside, `Cot_Grab` | |

`Scare()` starts it from a story script, if the player is beside the bed.

## BehindScare

`Interaction/BehindScare.cs`, on `Scene 3 - Lenora Vane/Behind You`. Once per game, from the moment the necklace is taken. She reaches for them, and only her hand gets there: her mouth stays shut and her face keeps its distance, because the scream and the face in theirs are [the church's](#ceilingscare).

1. The necklace is taken. The wind and the crickets stop dead, and after Breath At somebody breathes out, close behind the player. There is no objective.
2. She isn't really there yet. The script only adds up how far they have turned, so wherever they walk she is still behind them, and nobody can see her appear.
3. Once that is Turn Angle, she is put just outside the edge of their view on the side they are turning to, and their view is carried on to her. One sharp sound, the torch is out, and she is lit only by Glow. She is dead still, and for a moment that seems to be all.
4. Then something in her gives, three times, with a crack: her head snaps over to the other side, she is nearer, and one hand comes up. At Grab At she snatches, and her fingers close over their view. That is Stare Time: the sound is cut off and she is gone. It is dark, and Lenora's letter is in the air where her hand was.
5. The torch flickers back, also if it was off: nobody would find a letter in the dark. They stare at the letter as it starts to fall, and can move again when it is about halfway down. The objective becomes "Read the letter".
6. It sways down and lies still on level ground in front of them, always within reach. Only then can it be taken. The wind comes back some seconds later.

| Setting | In scene | Meaning |
|---|---|---|
| Chapter, After | Five Items, `Taken: Necklace` | From when on she is behind them |
| Turn Angle | 105 | Degrees they have to turn from the way they faced then. Below about 90 a glance to the side is enough |
| Breath At | 1.1 | Seconds |
| Jerks, Grab At, Stare Time | (0.42, 0.68, 0.9), 1.08, 1.26 | Seconds: when her joints give, when she snatches, and when it goes dark. `Grave_Hit` is made to these times, so change both together |
| Dark Time, Shock Time | 0.5, 1.3 | Seconds of dark, and from the light coming back until they can move |
| Reaching, Hanging | `Ghost_Arm_R`, `Ghost_Arm_L` | The arm she reaches out, and the one that only twitches |
| Head Tilt | (4, 0, 13) | Degrees, while she is still. Each jerk throws it over to the other side |
| Palm | 60 | Degrees she turns the hand over as it comes up: 0 as if to shake theirs, 90 with the palm down |
| Distance, Nearest, Above | 0.8 to 1.25, 0.73, 0.05 | Metres from their eyes to her face: while she is still (1.25, or less where there is no room), and at the end. Much nearer, and her hand goes through the view instead of over it. Above is how far above their eyes her face is. She is much taller than they are, so her feet are in the ground, out of their sight |
| Snap Speed | 750 | Degrees per second their view is carried on to her |
| Letter | `Lenora's Letter` | Hidden until she has gone. **Where it lies in the scene, on the grave, is where it is after a saved game is loaded**: where it fell isn't saved |
| Fall Speed, Sway, Tip, Sway Time | 0.8, 0.16, 38, 1.15 | How the paper falls. Lower Fall Speed makes it float |
| Shade | 0.985 | How much of the torch is held back while the paper is close. Less, and it is a white blur |
| Fright, Jolt | 0.9, 0.4 | [Fear](scripts.md#playerfear) it leaves, and how hard the view is thrown. Too hard, and they can't see her |
| Breath, Hit, Paper | `Grave_Breath`, `Grave_Hit`, `Page_Turn` | |

- If a headstone or a wall leaves no room for her, or there is no level ground for the letter, it waits until the player has turned or walked a little further.
- `Pose(t, eye, way, away)` puts her where she is at one moment, for trying things out. It also moves Glow and keeps her face as bright however near she is, so Glow's Intensity is only the brightness from 37 cm.
- It is remembered by this object's name, `Scared: Behind You`, which the [objective](scripts.md#storykeeper) waits for too. A save that already has the letter skips it.

## PassageScare

`Interaction/PassageScare.cs`, on `Scene 8 - The Devil's Skull/Somebody In The Passage`. Once per game, in the [storage room](scene.md#storage-room), from the church scare on. It is quiet on purpose: no bang, no scream, and the player can move all the time.

1. She stands at the far end of the passage, in front of the skeleton in chains, under the lantern there. She doesn't move; only her face follows the player.
2. Whenever the torch is on her it stutters and goes out. It comes back Dead Time after it was last on her. The F key still works.
3. The player opens the front door. As soon as it is open far enough to see her, the wind stops, and after Wait Time she walks into the preparation room, and only then is the skeleton behind her seen.
4. Inside she turns the corner behind the wall. She is gone in the first moment in which nothing of her can be seen from the player's eyes, whichever way they look, and her footsteps stop with her.

| Setting | In scene | Meaning |
|---|---|---|
| After, Until | `Scared: Ghost From Above`, Release | From when on she stands there, and the chapter that ends it |
| Area | 4.4 x 3 x 15 | Where the player can set her off from, with this object in the middle: the passage, and 4.5 m in front of its door. They must also have her in view, more of her than shows through the crack between the two leaves |
| View Angle, Too Near | 36, 9 | Degrees from the middle of their view. Nearer than Too Near, in metres, they needn't be looking |
| Way | 4 points | Her way. The last has to be out of sight from outside the room |
| Doorway, Inside | 1, 2 | Numbers of the points in the doorway and just inside it, counted from 0 |
| Wait Time | 0.7 | Seconds. Less if they have come 2.5 m nearer |
| Speed, Lead | 1.8 to 9.5, 3 | Metres per second. She walks, or goes just fast enough to be out of sight while they are still Lead metres from the doorway |
| Stride | 0.72 | Metres from step to step |
| Lean, Bow | 14, 17 | Degrees: at her fastest, and under the top of the doorway, which is lower than she is |
| Ghost | `Ghost` | **Where it stands in the scene is where she stands** |
| Dying Time, Dead Time | 0.45, 1.1 | Seconds the torch stutters, and stays out after it was last on her |
| Lamps | The passage's and the preparation room's | They don't fail while she is there. They go out for a third of a second only if the player can still see her at the end of her way, for example because they stand in the room already |
| Dies, Footsteps | `Lamp_Fail`, `Bare_Foot_1` to `_4` | |
| Footstep Reach | 6 | Metres within which they are at their loudest, so that they are heard from the front door |

- To try it: **Unholy Grave > Play the devil's skull from the storage room's door**.
- The side door is locked until then ([DoorInStory](scripts.md#doorinstory)). It opens next to the shovel, and whoever came in there would never look down the passage.
- It is remembered as `Scared: Somebody In The Passage`, by this object's name.

## CeilingScare

On `Scene 3 - The Church/Ghost From Above`, in the church's porch. Once per game, only in chapter 5 and only once the player carries the broken mirror, and with no warning on purpose: opening the door does nothing. On their first visit, with the necklace, nothing happens at all, so that they trust the place.

1. Set off a step or two inside the door, once the player's hand is off it.
2. The ghost drops out of the tower, arms first, and her mouth tears open on the way down. The view is thrown up to it, and 0.22 seconds later it is on their face. They are knocked back and down.
3. It screams into their face, its head shaking, and comes closer twice. The church's lamp and the torch are out; a small light shines on it from below.
4. Its mouth closes over the view. Black, and only ringing ears.
5. They open their eyes and stare up into the empty tower, then get to their feet. The torch flickers back on if it was on before. 3.5 seconds in all.

| Setting | In scene | Meaning |
|---|---|---|
| Chapter, After, Area | Five Items, `Taken: Broken Mirror`, (3.5, 3, 6) | When, and where the player has to be, in metres round this object. Drawn as a box when it is selected |
| Lands At, Lunges, Gone At | 0.22, (0.66, 1.08), 1.42 | Seconds. `Church_Scare` is mixed to these, so change both together |
| Opens At, End At | 2, 3.5 | When their eyes open, and when they can move |
| Scream Shape | `Scream` | The head's blend shape that tears its mouth open. Only here: everywhere else her mouth is shut |
| Height | 6.5 | Metres above them it starts |
| Distances | 0.36, 0.29, 0.21, 0.09 | Metres from their eyes to its face: as it lands, after each lunge, and at the end |
| Look Up, Fall, Driven Back | 46, 0.85, 0.5 | Degrees the view is thrown up, and metres they go down and back |
| Glow | `Glow`, intensity 0.22 | Brighter, and its white face loses all its detail |
| Lamps, Sound | `Altar Glow`, `Church_Scare` | |

The model is the same [`Ghost`](asset-pipeline.md#the-ghost) as [outside the mortuary](scripts.md#apparition), moved by code. `Face` in the script is the middle of its face, measured from the neck: measure it again, here and in BehindScare, if the head changes. `Pose(t, eye, view)` puts it where it is at one moment, for trying things out. `Scare()` starts it from a story script.

## Readable and BookReader

`Readable` holds a `BookText`, a sound, and a Reach in metres (0: as far as the player can normally reach). `BookReader`, on `Interaction UI`, shows it: A and D turn pages, E or Esc closes.
The player can't move while reading, but the game doesn't pause.

From code: `BookReader.Open(text)`. `IsOpen` is true until the player has control again.

`BookText` holds the words of one book or note:

| Setting | Meaning |
|---|---|
| Title, Pages | About 450 characters a page reads best |
| Single Sheet | One loose page instead of an open book |
| Largest Text | 0: as large as fits. Set a size where bigger writing would break lines that belong whole, such as a verse, a log or a list |

The writing fills the paper: `BookReader` uses the largest size, from Smallest Text (18) to Largest Text (56), at which the longest page
still fits, and keeps that size for the whole book. The margins are those of each page's `Text` under `Interaction UI/Reading Screen`;
the inner ones leave room for the torn edges.

### The Handbook on the reading screen

`HandbookScreen`, also on `Interaction UI`, adds what only the [Undertaker's Handbook](scripts.md#handbook) has:

- **Its end is torn out.** The right side has no page: only the inside of the cover and the stubs (`Bare Cover`), until a found page lies there.
- **Pages put back** have a ragged inner edge (`PageTorn`), lie a little crooked, and let the stubs show beside them.
- **Letters** (Is Letter on the [`TornPage`](scripts.md#handbook)) were never part of the book. They have pale folded paper that is whole on every side (`PageLetter`) and
  italic writing, and are only tucked in: more crooked, and further from the spine. The size of the writing is still the book's.
- **Putting one in:** the page the player was reading moves aside, the book comes up from below, and the page slides in to the spine. About 1.5 seconds;
  E, Tab or Esc skips it. The book then stays open, with the new objective above it.

| Setting | In scene | Meaning |
|---|---|---|
| Rise Time, Slide Time, Settle Time | 0.6, 0.65, 0.2 | Seconds. `Page_Tuck` is cut so that the page comes to rest with the slide: change both together |
| Rise Sound, Slide Sound | `Cloth_Rustle`, `Page_Tuck` | And how loud |
| Letter Paper, Letter Font | `PageLetter`, `IMFeENit28P` | For every letter. Pages have the font of Loose Text |
| Loose | `Loose Page` | The sheet that is read on its own and then moves. The same size as a page in the book, so nothing jumps as it lands |

The font is IM Fell English, free to use under the licence beside it in `Assets/Fonts`.

## What opens now

| Place | What |
|---|---|
| Outdoors | Inner gate, two leaves. The main gate is locked: `Fences/Main Gate Lock`, a `KeyDoor` with no key |
| Mortuary | Front doors (with the key), 15 morgue hatches with trays, 9 filing drawers, 6 desk drawers, 3 drawers and 3 doors at reception, 4 doors under the sink. 5 light switches: office, chapel, autopsy, coffin store, crematorium. The [bell](#deskbell) at reception |
| Guard room | Front door, 3 desk drawers, bedside cabinet, 2 lockers: one with a [number lock](#codelock-and-knocking) |
| Storage room | Front doors (the two leaves open together), side door, 2 cupboards, 1 chest |
| Church | Front door (locked until chapter 5, see [DoorInStory](scripts.md#doorinstory)), 1 cupboard, 1 chest, the secret panel. Five [vessels](scripts.md#offering-and-vessel), with the necklace and the mirror |
| Tombs | Seven locked doors that can be tried: `Tomb Door` under each `Mausoleum`, a `KeyDoor` with no key. The [last tomb](scene.md#the-last-tomb)'s two gate leaves, locked until the page on the altar has been read |

`Hatch_5_3` and the bottom right desk drawer (`Drawer_Desk_R1`) are locked, ready for the story. Nothing unlocks them yet.

| Key | Where it is | What it opens |
|---|---|---|
| `Desk Key` (small, golden: the iron one couldn't be made out on the brown folders) | `Drawer_Files_32`: office, filing cabinet nearest the door, middle drawer | `Drawer_Reception_1` |
| `Mortuary Key` | `Drawer_Reception_1`: reception desk, top left drawer from the staff side | Front doors |

| To read | Where |
|---|---|
| Mortuary Register, Torn Page | Reception desk: on top, and in the middle drawer. This Torn Page is the mortuary's own, and isn't part of the Handbook |
| Unsent Letter | Mortuary office desk |
| Post-Mortem Notes | Autopsy counter. A single note |
| Undertaker's Handbook | Cold storage, open on the body nearest to where the player wakes. The player [takes it along](scripts.md#handbook) |
| Page By The Gate | Pillar beside the main gate, once the gate has been tried. Goes into the Handbook. Starts chapter 4 |
| Page In The Locker | In the guard room's locker. Goes into the Handbook. Starts chapter 5 |
| Guard's Log, Folded Note | Guard room desk and bedside cabinet |
| Lenora's Letter | Falls in front of the player after [the ghost behind them](#behindscare), once they have the necklace. Goes into the Handbook, as a letter |
| Page - The Looking-Glass | Church altar, once the necklace is laid. Goes into the Handbook. Unlocks the last tomb |
| Doctor Marsh's Letter | [Last tomb](scene.md#the-last-tomb), on the lid beside the mirror. Goes into the Handbook, like Lenora's |
| Pulpit Bible, Hymn Book | Church altar, and inside the cupboard |
| Burial Book | Chest in the storage room's preparation room |
| Diary Under the Grave | Shelves in the cult basement |
| Damp Book of Prayers | Two graves (the old book piles) |
