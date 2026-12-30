# Game plan

What has to be built to play the [story](story.md) from start to finish, and in what order. Details marked "suggested" in the story
aren't agreed yet, so check there before building one.

**The beginning and the end are built, the middle isn't.** Scenes 0 to 4 can be played through, until the broken mirror stands in its chalice. Scenes 8 and 9 can be played from the church opening to the credits.
Scenes 5 to 7 are [still to be decided](story.md#scenes-5-to-7-to-be-decided), so nothing joins the two halves yet. For now the only way into scenes 8 and 9
is the editor's [Unholy Grave menu](scripts.md#the-unholy-grave-menu).

**What joins them up:** the end of scene 7 has to call `StoryKeeper.Remember("Offered: All Five")` with the player in the church. Scene 8 then starts by itself.

## Build order

The story is built in order, one scene at a time (decided 2026-12-30). Each step ends in something that can be played.

| Step | Build | Done when |
|---|---|---|
| **Groundwork** (done 2026-12-28) | [Story progress and saving](scripts.md#story), [items to pick up](interaction.md#pickup), a line showing the current objective, and the locked main gate | Trying the gate moves the story on, and it is still there after a reload |
| **Scene 0** (built 2026-12-30) | [The house before the graveyard](story.md#scene-0-the-knock) | New game leads from the sofa to the slab |
| **Scene 1** (built) | [Waking up in the mortuary](story.md#scene-1-waking-up). Hints to the keys are still to come | The player gets out of the front doors |
| **Scene 2** (done 2026-12-28) | [The locked gate, the torn page, the guard room](story.md#scene-2-the-guard-room) with its [padlock puzzle](interaction.md#codelock-and-knocking), and the torch as its reward | From the slab to knowing about the necklace, without help |
| **Scene 3** (done 2026-12-30) | [The necklace](story.md#scene-3-the-necklace): finding it, the ghost in the church, five chalices | The necklace lies in a chalice, and the player knows where to go next |
| **Scene 4** (built 2026-12-30) | [The broken mirror](story.md#scene-4-the-broken-mirror): the page on the altar, the last tomb, the doctor, the second chalice. The words are suggestions | The mirror stands in a chalice |
| **Scenes 5 to 7** (next) | To be decided, one at a time | Scene 8 starts without the editor's menu |
| **Scene 8** (built 2026-12-29, ahead of its turn) | [The hidden room, the grave, the skull, the release and the hunt](story.md#scene-8-the-devils-skull). The note's real words are still to come | From the church opening to the main gate |
| **Scene 9** (built 2026-12-29, ahead of its turn) | [The escape, the drive and the credits](story.md#scene-9-the-escape-and-the-drive) | From the gate to the main menu, with one way in |
| **Scares and sound** | The [jumpscares](story.md#jumpscares) that are left, voices, the far-off chains | Someone who hasn't seen the game plays it through and jumps |

Build every scene plain first and scare people last: a jumpscare can only be timed once the walk up to it is final.

**The player has no torch until the locker is solved.** Places from the slab to the guard room were checked without one on 2026-12-28: the moon,
the lamps and the lit windows are enough outside, and the light switches glow. The lost lanes and the wood haven't been checked.

## What can be reused

| For | Use |
|---|---|
| Locked gate, church, hatch 5-3 | `KeyDoor`, and `Openable` with Locked. A `KeyDoor` with no Key stays shut, like the main gate |
| Items to pick up | `PickUp` |
| More torn pages | [`TornPage`](scripts.md#handbook) with a Book Text of one page. It goes into the Handbook by itself. Is Letter makes it a letter instead. On Interact can start a chapter, and `AppearsInStory` can hold it back until one |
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
| Laying the next item in a chalice | Another [`Offering`](scripts.md#offering-and-chalice) on `Five Chalices`, added to Offerings on all five |
| Things that turn up later, or go away | `AppearsInStory`, with Objects or Until, from a chapter or After something |
| Another number lock | `Padlock` model with `CodeLock` |
| Doll, if it becomes an item | `Keepsake_PorcelainDoll` |

## What has to be made

| Kind | List |
|---|---|
| Scenes 5 to 7 | Not listed until they are decided |
| Models | The guard, if [his scare](story.md#jumpscares) is kept. |
| Sounds | A chain snapping far off could be made from `Chain_Snap` |
| Writing | The real words of the note that asks for the skull |
