# Game plan

What has to be built to play the [story](story.md) from start to finish, and in what order. Details marked "suggested" in the story
aren't agreed yet, so check there before building one.

**The ending is built, but the story doesn't lead to it yet.** Chapters 6 to 8 aren't there, and chapter 5 has only its first item. So the ending can't be reached by playing. For now
the only way in is the editor's [Unholy Grave menu](scripts.md#the-unholy-grave-menu), which starts it at the main gate, in the car or at the credits.

**What joins them up:** scene 8 has to call `StoryKeeper.StartChapter(8)` once the devil is free, with the player back in the church. That puts the car outside the gate and shows "Escape the
graveyard". Everything from the gate on then happens by itself, as soon as the player gets there.

## What the story clashes with today

Things already in the game that have to change:

| In the game now | The story needs |
|---|---|
| Church and secret panel open at any time | Church locked until all five items are held; the panel opens by itself (suggested) |
| Open grave can be walked into at once | Filled in until it is dug out in scene 7 |
| From chapter 8 to the gate, the graveyard is as quiet as before | Something to run from: see [the run](story.md#scene-8-the-release) (suggested) |
| Pentagrams were taken out | Back for scene 8. The image, material and old positions are kept in [scene.md](scene.md#the-pentagram-removed-kept-for-later) |

## Build order

Each step ends in something that can be played.

| Step | Build | Done when |
|---|---|---|
| **1. Groundwork** (done 2026-12-28) | [Story progress and saving](scripts.md#story), [items to pick up](interaction.md#pickup), a line showing the current objective, and the locked main gate | Trying the gate moves the story on, and it is still there after a reload |
| **2. Scenes 2 to 4** (done 2026-12-28) | Torn page beside the gate, [padlock puzzle](interaction.md#codelock-and-knocking), and the torch as its reward | From the slab to reading the five items, without help |
| **3. Scene 5** (started 2026-12-28) | Five items, each with a letter that leads to the next, the hatch key, the spade. Done: the [necklace](story.md#1-the-necklace) | All five can be found, one after another |
| **4. Scenes 6 and 7** | Church lock, offering, crypt note, digging, skeleton, skull | The skull can be carried into the church |
| **5. Scene 8** | Pentagrams, the release, the run to the gate, starting chapter 8 | Someone can play from the slab to the credits |
| **Scene 9** (built 2026-12-29, ahead of its turn) | [The escape, the drive and the credits](story.md#scene-9-the-escape-and-the-drive) | From the gate to the main menu, with one way in |
| **6. Scares and sound** | Jumpscares 2 to 8, voices, the far-off chains, the bell | Someone who hasn't seen the game plays it through and jumps |

Build every scene plain first and scare people last: a jumpscare can only be timed once the walk up to it is final.

**The player has no torch until the locker is solved.** Places from the slab to the guard room were checked without one on 2026-12-28: the moon,
the lamps and the lit windows are enough outside, and the light switches glow. The lost lanes and the wood haven't been checked.

## What can be reused

| For | Use |
|---|---|
| Locked gate, church, hatch 5-3 | `KeyDoor`, and `Openable` with Locked. A `KeyDoor` with no Key stays shut, like the main gate |
| Items to pick up | `PickUp` |
| More torn pages | [`TornPage`](scripts.md#handbook) with a Book Text of one page. It goes into the Handbook by itself. On Interact can start a chapter, and `AppearsInStory` can hold it back until one |
| Starting a scene | `StoryKeeper.StartChapter` from any event in the Inspector |
| Things that must survive a reload | `Story.Set` and `Story.Has` |
| Player's lines | `Dialogue` for spoken ones, `ScreenMessage` for text |
| Cutscenes | `WakeUpScene`: camera poses with times and sounds, eyelids, hold to skip. The Timeline package isn't installed, and isn't needed. For a long one that runs by the clock, [`TimedScene`](scripts.md#timedscene), with its slider in the Inspector |
| Eyes that move without stopping | `EyePath`, from the [escape](scripts.md#escape) |
| Lettering over a picture | [`CreditTitle`](scripts.md#credittitle-and-creditroll) |
| The devil, up close | `Stranger`, sitting. `Stranger_Standing` only from behind: that one has no eyes or teeth |
| Jumpscares | `PlayerFear.Scare()` for the jolt, `SpiderScare` as the pattern. `Apparition` for something that moves only while the player blinks |
| Hands laying things down, the wrist grab | `ReachingHand` |
| Lamps dying in a row | `FlickerLight` |
| Crows going up at once | `Crow` |
| Church figures | The kneeling hooded figures in the crypt, exported on their own |
| The ghost screaming in the church | `Ghost`: its face has teeth and holds up close, and the head and arms are separate parts |
| Things that turn up later, or go away | `AppearsInStory`, with Objects or Until |
| Another number lock | `Padlock` model with `CodeLock` |
| Bottle, doll | `Keepsake_OldBottles`, `Keepsake_PorcelainDoll` |

## What has to be made

| Kind | List |
|---|---|
| Models | Dagger, hair, dead raven, spade, skeleton with a separate skull, the guard, one standing hooded figure, filled-in grave |
| Sounds | Church bell, digging, footsteps, church scare, pentagram burning. For the bone snap there is `Shade_Crack`, which nothing uses now. A chain snapping far off could be made from `Chain_Snap` |
| Code | Altar, digging, the scares, two or three cutscenes |
| Writing | Church note, four more [letters](story.md#2-to-5-not-built-yet) (drafted), player's lines |
