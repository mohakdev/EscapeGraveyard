# Interaction

The player faces something, a hint appears, and E (`Player/Interact`) uses it. Scripts are in `Assets/Scripts/Interaction`.

```
PlayerInteractor (camera) --looks for--> Interactable
                                           |-- Openable    drawers, cupboard doors, morgue trays
                                           |     '-- HandDoor  doors and gates --> ReachingHand (the player's hand)
                                           |-- Readable    books and notes --> BookReader (the reading screen)
                                           |-- SecretDoor  the church panel
                                           |-- LightSwitch a switch on the wall --> FlickerLight
                                           |-- PickUp      something to take and carry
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
| Reach | 2.6 | Metres from the eyes |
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
| Locked, Locked Prompt | off | The player only finds out by trying it |
| Key, Key Prompt, Keyhole | none | The key that unlocks it, the hint once the player has that key, and where it goes. See [KeyItem](#keyitem-and-keydoor) |
| Open, Close and Locked Sound, Volume | | Something already partway skips that much of the sound, so it still ends as the movement does |

- Place the object in its **closed** position. `Starts Open` opens it when the game starts.
- `IsOpen` changes as soon as it starts to move; `IsMoving` is true until it stops.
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

## ScreenMessage

On `Interaction UI/Message`. `ScreenMessage.Show("...")` fades a line in below the hint, holds it for Show Time (3 seconds) and fades it out. It waits
while a book is open.

## SpiderScare

On `Mortuary/Spider`. Set off by opening `Hatch_3_2` (middle of the cabinet wall). Once per game, and with no warning on purpose:
nothing flickers, sounds or shows beforehand.

1. The hatch swings open as usual. The moment it is out of the player's view the spider leaps out onto their face, with the sound.
2. It bites twice, with the lamps out, lit by its own glow. If the player has the torch, it flashes too. The player can't move.
3. Black, and it is gone. The gasp, panting and heartbeat follow.

| Setting | Default | Meaning |
|---|---|---|
| Trigger | `Hatch_3_2` | The `Openable` that sets it off. Pick another to move the scare, and move the spider behind it |
| Delay | 0.5 | Seconds from opening to the leap. Less, and it comes through the hatch; more, and the player sees an empty cabinet first |
| Leap Time, Cling Time, Bites | 0.16, 1, (0.34, 0.69) | Seconds; bites count from landing. `Spider_Scare` is mixed to these, so change both together |
| Face Position, Lunge | (0, -0.07, 0.27), 0.09 | Where it holds on, in metres from the eyes, and how much closer each bite comes |
| Fright | 1 | How hard it hits, passed to [`PlayerFear`](scripts.md#playerfear) |
| Torch, Lamps | , cold storage and corridor | What goes out or flashes |
| Glow | `Spider Glow` | Small light on the spider, on only while it attacks |
| Attack Sound, Volume | `Spider_Scare`, 1 | |

The spider is invisible until it is set off. `Scare()` starts it from a story script.

## Readable and BookReader

`Readable` holds a `BookText` and a sound. `BookReader`, on `Interaction UI`, shows it: A and D turn pages, E or Esc closes.
The player can't move while reading, but the game doesn't pause.

From code: `BookReader.Open(text)`, or a title and list of pages. The [Handbook](scripts.md#handbook) uses the second.

`BookText`: a title, the pages, and Single Sheet (one loose page instead of an open book). Text shrinks to fit; about 450
characters a page reads best. The font is IM Fell English, free to use under the licence beside it in `Assets/Fonts`.

## What opens now

| Place | What |
|---|---|
| Outdoors | Inner gate, two leaves. The main gate is locked: `Fences/Main Gate Lock`, a `KeyDoor` with no key |
| Mortuary | Front doors (with the key), 15 morgue hatches with trays, 9 filing drawers, 6 desk drawers, 3 drawers and 3 doors at reception, 4 doors under the sink. 5 light switches: office, chapel, autopsy, coffin store, crematorium |
| Guard room | Front door (with the key), 3 desk drawers, bedside cabinet, 2 lockers: one with a [number lock](#codelock-and-knocking) |
| Burial store | 2 cupboards, 1 chest |
| Church | Front door, 1 cupboard, 1 chest, the secret panel |

`Hatch_5_3` and the bottom right desk drawer (`Drawer_Desk_R1`) are locked, ready for the story. Nothing unlocks them yet.

| Key | Where it is | What it opens |
|---|---|---|
| `Desk Key` (small) | `Drawer_Files_32`: office, filing cabinet nearest the door, middle drawer | `Drawer_Reception_1` |
| `Mortuary Key` | `Drawer_Reception_1`: reception desk, top left drawer from the staff side | Front doors |
| `Guard Room Key` | Under the page on the grave, from chapter 3 on. Taking `Handbook Page` takes it too | Guard room |

| To read | Where |
|---|---|
| Mortuary Register, Torn Page | Reception desk: on top, and in the middle drawer |
| Unsent Letter | Mortuary office desk |
| Post-Mortem Notes | Autopsy counter |
| Undertaker's Handbook (the player takes it along) | Reception desk, on top |
| Guard's Log, Folded Note | Guard room desk and bedside cabinet |
| Pulpit Bible, Hymn Book | Church altar, and inside the cupboard |
| Burial Book | Chest in the burial store's preparation room |
| Diary Under the Grave | Shelves in the cult basement |
| Damp Book of Prayers | Two graves (the old book piles) |
