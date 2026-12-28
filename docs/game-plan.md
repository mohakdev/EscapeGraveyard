# Game plan

What has to be built to play the [story](story.md) from start to finish, and in what order. Details marked "suggested" in the story
aren't agreed yet, so check there before building one.

## What the story clashes with today

Things already in the game that have to change:

| In the game now | The story needs |
|---|---|
| Church and secret panel open at any time | Church locked until all five items are held; the panel opens by itself (suggested) |
| Open grave can be walked into at once | Filled in until it is dug out in scene 7 |
| Pentagrams were taken out | Back for scene 8. The image, material and old positions are kept in [scene.md](scene.md#the-pentagram-removed-kept-for-later) |

## Build order

Each step ends in something that can be played.

| Step | Build | Done when |
|---|---|---|
| **1. Groundwork** (done 2026-12-28) | [Story progress and saving](scripts.md#story), [items to pick up](interaction.md#pickup), a line showing the current objective, and the locked main gate | Trying the gate moves the story on, and it is still there after a reload |
| **2. Scenes 2 to 4** (done 2026-12-28) | Torn page beside the gate, [padlock puzzle](interaction.md#codelock-and-knocking), and the torch as its reward | From the slab to reading the five items, without help |
| **3. Scene 5** (started 2026-12-28) | Five items, each with a letter that leads to the next, the hatch key, the spade. Done: the [necklace](story.md#1-the-necklace) | All five can be found, one after another |
| **4. Scenes 6 and 7** | Church lock, offering, crypt note, digging, skeleton, skull | The skull can be carried into the church |
| **5. Scenes 8 and 9** | Pentagrams, release, the run, the drive, credits | The credits roll |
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
| Cutscenes | `WakeUpScene`: camera poses with times and sounds, eyelids, hold to skip. The Timeline package isn't installed, and five short scenes don't need it |
| Jumpscares | `PlayerFear.Scare()` for the jolt, `SpiderScare` as the pattern. `Apparition` for something seen from afar |
| Hands laying things down, the wrist grab | `ReachingHand` |
| Lamps dying in a row | `FlickerLight` |
| Crows going up at once | `Crow` |
| Church figures | The kneeling hooded figures in the crypt, exported on their own |
| The ghost screaming in the church | `Ghost`: its face has teeth and holds up close, and the head and arms are separate parts |
| Things that turn up later | `AppearsInStory` |
| Another number lock | `Padlock` model with `CodeLock` |
| Bottle, doll | `Keepsake_OldBottles`, `Keepsake_PorcelainDoll` |

## What has to be made

| Kind | List |
|---|---|
| Models | Dagger, hair, dead raven, spade, skeleton with a separate skull, the guard, the devil, one standing hooded figure, car interior with a rear-view mirror (the parked cars have none), filled-in grave, a length of road |
| Sounds | Church bell, chain snapping, digging, footsteps, car engine and road, radio hymn, church scare, bone snap, pentagram burning |
| Code | Altar, digging, the scares, two or three cutscenes, credits after the ending |
| Writing | The devil's last page, church note, four more [letters](story.md#2-to-5-not-built-yet) (drafted), player's lines |

The devil and the car interior are the biggest pieces, and both are only seen up close in the last minute. A dark road, fog
and headlights hide most of what is outside the car.
