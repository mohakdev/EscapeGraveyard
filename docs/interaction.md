# Interaction

The player faces something, a hint appears, and E (`Player/Interact`) uses it. Scripts are in `Assets/Scripts/Interaction`.

```
PlayerInteractor (camera) --looks for--> Interactable
                                           |-- Openable    drawers, cupboard doors, morgue trays
                                           |-- Readable    books and notes --> BookReader (the reading screen)
                                           |-- SecretDoor  the church panel
                                           |-- KeyItem     a key to take --> KeyDoor
                                           |-- KeyDoor     a door that needs that key
InteractablePart: an extra object that counts as part of an Interactable (the front door leaves)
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

The ray ignores the player's own body. The eyes sit at the top of the player's capsule, so without that, looking down at a table
would find the player and nothing else. **Test aiming in Play mode with the real player**, not only by calling `Find()` in the editor.

A closed door hides what is behind it. The collider's own object is checked first, then its parents: a note in a drawer is
read, and the drawer round it is closed. `Find()` answers "what would a player standing here use?", which is handy for testing.

## Openable

| Setting | Default | Meaning |
|---|---|---|
| Slide | | Metres it moves when open, along its own axes. Forward is out of the furniture |
| Turn | | Degrees it turns when open |
| Duration | 0.6 | Seconds |
| Starts Open | off | |
| Blocks Player | off | On for morgue hatches and trays and the front doors: they push the player back as they move, and are solid once still. Small drawers never block, so nobody gets stuck |
| Open Prompt, Close Prompt | "Press E to open", "Press E to close" | The trays say "pull out" and "push in" |
| Aim Padding | 0.14 | How far beside it the player may point, in metres. 0.3 on the trays, which are thin |
| Inside | none | For doors: something behind it, such as a morgue tray. It can only be used while the door is open, and slides back in before the door shuts |
| Locked, Locked Prompt | off | The player only finds out by trying it |
| Open, Close and Locked Sound, Volume | | |

- Place the object in its **closed** position. `Starts Open` opens it when the game starts.
- A tray pushes the player away from itself; a door pushes them straight back from its frame. If there is no room behind them, it
  waits until they step aside.

- Each morgue cabinet is two of these: the `Hatch_`, whose Inside is the `Tray_`. The first E swings the hatch open, the next pulls
  the tray out. Using the hatch again puts both away.

## KeyItem and KeyDoor

`KeyItem` is a key lying in the world. Using it hides it, sets `Taken` and shows its Message. There is no inventory: each
`KeyDoor` points at the one key that fits.

`KeyDoor` sits on an empty object by the door (`Mortuary/Front Doors`). Each leaf has an `Openable` that does the moving and an
`InteractablePart` whose Whole is the `KeyDoor`. Place the leaves shut.

| KeyDoor setting | Default | Meaning |
|---|---|---|
| Key, Leaves | | The key that fits, and the `Openable` on each leaf |
| Locked Prompt, Key Prompt | | Hints without the key (after trying the door) and with it |
| Locked Sound, Unlock Sound, Volume | , , 0.9 | |
| Keyhole | `Keyhole` | Empty object in the middle of the hole, a child of the leaf, z pointing into the door. Leave empty for a door with no visible lock |
| Key Length, Key Depth | 0.0825, 0.055 | Metres from the key's pivot to its tip, and how much of that goes in |
| Reach Time | 0.55 | Seconds from the player's hand to the lock |
| Unlock Time | 1.6 | Seconds from the key going in until the leaves move. It is timed to the bolt in `Key_Turn` |
| On Opened | | Runs once as they move. Hook the next story scene in here |

The player's view is turned to the lock while the key goes in and turns, then control returns. The key stays in the lock and
swings with the door. The doors stay open. `IsUnlocked` tells story scripts whether the key has been used.

## ScreenMessage

On `Interaction UI/Message`. `ScreenMessage.Show("...")` fades a line in below the hint, holds it for Show Time (3 seconds) and fades it out.

## SpiderScare

On `Mortuary/Spider`. Set off by opening `Hatch_3_2` (middle of the cabinet wall). Once per game, and with no warning on purpose:
nothing flickers, sounds or shows beforehand.

1. The hatch swings open as usual. The moment it is out of the player's view the spider leaps out onto their face, with the sound.
2. It bites three times, with the lamps out and the torch flashing. The player can't move.
3. Black, and it is gone. The gasp, panting and heartbeat follow.

| Setting | Default | Meaning |
|---|---|---|
| Trigger | `Hatch_3_2` | The `Openable` that sets it off. Pick another to move the scare, and move the spider behind it |
| Delay | 0.5 | Seconds from opening to the leap. Less, and it comes through the hatch; more, and the player sees an empty cabinet first |
| Leap Time, Cling Time, Bites | 0.16, 1.7, (0.34, 0.69, 1.09) | Seconds; bites count from landing. `Spider_Scare` is mixed to these, so change both together |
| Face Position, Lunge | (0, -0.07, 0.27), 0.09 | Where it holds on, in metres from the eyes, and how much closer each bite comes |
| Fright | 1 | How hard it hits, passed to [`PlayerFear`](scripts.md#playerfear) |
| Torch, Lamps | , cold storage and corridor | What goes out or flashes |
| Glow | `Spider Glow` | Small light on the spider, on only while it attacks |
| Attack Sound, Volume | `Spider_Scare`, 1 | |

The spider is invisible until it is set off. `Scare()` starts it from a story script.

## Readable and BookReader

`Readable` holds a `BookText` and a sound. `BookReader`, on `Interaction UI`, shows it: A and D turn pages, E or Esc closes.
The player can't move while reading, but the game doesn't pause.

`BookText`: a title, the pages, and Single Sheet (one loose page instead of an open book). Text shrinks to fit; about 450
characters a page reads best. The font is IM Fell English, free to use under the licence beside it in `Assets/Fonts`.

## What opens now

| Place | What |
|---|---|
| Mortuary | Front doors (with the key), 15 morgue hatches with trays, 9 filing drawers, 6 desk drawers, 3 drawers and 3 doors at reception, 4 doors under the sink |
| Guard room | 3 desk drawers, 2 lockers, bedside cabinet |
| Burial store | 2 cupboards, 1 chest |
| Church | 1 cupboard, 1 chest, the secret panel |

`Hatch_5_3` and the bottom right desk drawer (`Drawer_Desk_R1`) are locked, ready for the story. Nothing unlocks them yet.
The front door key is in `Drawer_Files_32`, the middle drawer of the filing cabinet nearest the office door.

| To read | Where |
|---|---|
| Mortuary Register, Torn Page | Reception desk: on top, and in the middle drawer |
| Unsent Letter | Mortuary office desk |
| Post-Mortem Notes | Autopsy counter |
| Undertaker's Handbook (blank until the hint is written) | Coffin store workbench |
| Guard's Log, Folded Note | Guard room desk and bedside cabinet |
| Pulpit Bible, Hymn Book | Church altar, and inside the cupboard |
| Burial Book | Chest in the burial store's preparation room |
| Diary Under the Grave | Shelves in the cult basement |
| Damp Book of Prayers | Two graves (the old book piles) |
