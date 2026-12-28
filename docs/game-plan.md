# Game plan

What has to be built to play the [story](story.md) from start to finish, and in what order. Details marked "suggested" in the story
aren't agreed yet, so check there before building one.

## What the story clashes with today

Things already in the game that have to change:

| In the game now | The story needs |
|---|---|
| Guard room opens by hand | Shut until page 3 is found (suggested) |
| Church and secret panel open at any time | Church locked until all five items are held; the panel opens by itself (suggested) |
| Open grave can be walked into at once | Filled in until it is dug out in scene 7 |
| Pentagrams were taken out | Back for scene 8. The image, material and old positions are kept in [scene.md](scene.md#the-pentagram-removed-kept-for-later) |

## Build order

Each step ends in something that can be played.

| Step | Build | Done when |
|---|---|---|
| **1. Groundwork** (done 2026-12-28) | [Story progress and saving](scripts.md#story), [Handbook](scripts.md#handbook) that is carried and gains pages, [items to pick up](interaction.md#pickup), a line showing the current objective, and the locked main gate | The Handbook can be opened anywhere and a new page turns up in it |
| **2. Scenes 2 to 4** | Missing page on its grave, guard room lock, puzzle, and the torch as its reward: a `PickUp` named `Flashlight` | From the slab to reading the five items, without help |
| **3. Scene 5** | Five items, their hiding places and clues, the hatch key, the spade | All five can be found in any order |
| **4. Scenes 6 and 7** | Church lock, offering, crypt note, digging, skeleton, skull | The skull can be carried into the church |
| **5. Scenes 8 and 9** | Pentagrams, release, the run, the drive, credits | The credits roll |
| **6. Scares and sound** | Jumpscares 2 to 8, voices, the far-off chains, the bell | Someone who hasn't seen the game plays it through and jumps |

Build every scene plain first and scare people last: a jumpscare can only be timed once the walk up to it is final.

**Until step 2 is built there is no torch in the game.** The walk from the slab to the guard room was checked without one on 2026-12-28: the moon
and the lit windows are enough outside, and the light switches glow. Check the lost lanes and the wood too, in case a player goes there early.

## What can be reused

| For | Use |
|---|---|
| Locked gate, guard room, church, hatch 5-3 | `KeyDoor`, and `Openable` with Locked. A `KeyDoor` with no Key stays shut, like the main gate |
| Items to pick up | `PickUp` |
| More Handbook pages | A Book Text, added to Parts on `Story` with the chapter that makes it appear |
| Starting a scene | `StoryKeeper.StartChapter` from any event in the Inspector |
| Things that must survive a reload | `Story.Set` and `Story.Has` |
| Player's lines | `ScreenMessage` |
| Cutscenes | `WakeUpScene`: camera poses with times and sounds, eyelids, hold to skip. The Timeline package isn't installed, and five short scenes don't need it |
| Jumpscares | `PlayerFear.Scare()` for the jolt, `SpiderScare` as the pattern |
| Hands laying things down, the wrist grab | `ReachingHand` |
| Lamps dying in a row | `FlickerLight` |
| Crows going up at once | `Crow` |
| Church figures | The kneeling hooded figures in the crypt, exported on their own |
| Page 3's grave | `Keepsake_OldHat`, `Keepsake_Lantern`, `Grave_Mound`, `Note` |
| Bottle, doll | `Keepsake_OldBottles`, `Keepsake_PorcelainDoll` |

## What has to be made

| Kind | List |
|---|---|
| Models | Necklace, dagger, hair, dead raven, spade, padlock with dials, skeleton with a separate skull, the guard, the devil, one standing hooded figure, car interior with a rear-view mirror (the parked cars have none), filled-in grave, a length of road |
| Sounds | Church bell, chain snapping, knocking, digging, footsteps, car engine and road, radio hymn, church scare, bone snap, pentagram burning |
| Code | Padlock, altar, digging, the scares, two or three cutscenes, credits after the ending |
| Writing | Handbook from page 4, church note, clues for the necklace and bottle, new Folded Note, player's lines |

The devil and the car interior are the biggest pieces, and both are only seen up close in the last minute. A dark road, fog
and headlights hide most of what is outside the car.
