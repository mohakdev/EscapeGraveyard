# Story and cutscenes

The story as told by Mohak, scene by scene. This is the working document: change it here first, then build it. It will change
many times. What has to be built, and in what order, is in [game-plan.md](game-plan.md).

**A scene here is a part of the story, not a Unity scene.** A new one starts whenever the player's goal changes. Scenes 1 to 8 all happen
in `Graveyard.unity`, so there is no loading and the player can always walk back. Only the drive gets a Unity scene of its own, because it
needs a road and the inside of a car. In code they are the `Chapter` list in `Story.cs`, with the same numbers.

**How to read it:** under each scene, **Story** is what Mohak has decided. **Suggested** is an idea nobody has agreed to yet:
move it into Story to keep it, or delete it.

| Scene | Where | Status |
|---|---|---|
| [1. Waking up](#scene-1-waking-up) | Mortuary | Built. Hint text still to come |
| [2. The locked gate](#scene-2-the-locked-gate) | Main gate | Built |
| [3. The missing page](#scene-3-the-missing-page) | Graves near the mortuary | Built |
| [4. The guard room](#scene-4-the-guard-room) | Guard room | Built |
| [5. Five items](#scene-5-five-items) | Whole map, burial store included | Planned. Hiding places not chosen |
| [6. The offering](#scene-6-the-offering) | Church | Planned |
| [7. The devil's grave](#scene-7-the-devils-grave) | Open grave and cult basement | Planned |
| [8. The release](#scene-8-the-release) | Church, then the run to the gate | Planned |
| [9. The drive](#scene-9-the-drive) | Parking lot, road, credits | Planned |

Also here: [the short version](#the-short-version), [open questions](#open-questions), [what is really going
on](#what-is-really-going-on), [characters](#characters-suggested), [cutscenes](#cutscenes), [jumpscares](#jumpscares).

## The short version

The player wakes on a cold storage slab in a locked mortuary, with no idea how they got there. The first page of the Undertaker's
Handbook warns that the graveyard is haunted; they think it is nonsense, find the key and leave. The main gate is locked too. Back
to the Handbook: page 2 admits that didn't work, and the rest is torn out. Page 3, on a grave near the mortuary, sends them to the
guard room for a flashlight and the remaining pages, which they get by solving a puzzle.

Those pages say the graveyard is cursed, and that leaving for good means offering five things to the church: a necklace, a dagger,
a bottle of alcohol, a dead raven and a hair. The player finds them, survives the church, and makes the offering. Nothing happens. A note
asks for one more: the devil's skull, from the devil's grave. They dig it up in the cult basement and set it in the middle of the church.
Pentagrams appear everywhere. They haven't freed themselves, they have freed the devil.

They run. The gate is open. They reach a car and drive away, safe, until they look in the rear-view mirror. He is on the back seat. Credits.

## Open questions

**Decided on 2026-12-28:** the player has no torch until the guard room; the devil writes the Handbook; the player was already listed
among the dead, and isn't the first to wake up here.

Still open. The answers change what gets built, most important first.

| # | Question | Suggested answer |
|---|---|---|
| 1 | **If the devil is alive behind the bars, whose skull is in his grave?** | His own. The skeleton is his body, the thing behind the bars is what was bound to it. Bringing the skull to the church breaks the binding |
| 2 | **Is 4 AM a real countdown?** The Handbook threatens it, then the story drops it | Not a timer: the hour moves on with the story, and church bells mark it. 4 AM strikes as the devil walks free |
| 3 | **Can the player die?** Nothing in the story kills them | No. Scares only, up to the last shot. It keeps the pace |
| 4 | **When do we first see the devil's face?** | In the mirror and never before. The release shows only his hand and an empty cell |
| 5 | **Are the five items found in any order?** | Yes. The map was made for getting lost, and any order means a stuck player can try elsewhere |

## What is really going on

This is behind the scenes. The player should be able to piece it together afterwards, but is never told it outright. It is
built from notes that are already in the game.

**Decided**

- **The devil writes the Handbook**, using a dead undertaker's hand. That is why it lies, and why it knows what the player just did.
- **The player was already listed among the dead, and isn't the first to wake up here.** The Mortuary Register has Drawer 4 found open on three
  mornings, and one more body than it has entries. Subject 11 in the Post-Mortem Notes had been digging *up*. They all followed the
  Handbook, and all ran out of night.

**Suggested**

- Long ago the parish killed the devil's body and shut what was left behind bars under his grave. Five things were used: a **bottle** to drug
  him, a **dagger** to kill him, a **hair** cut from him, a **necklace** from the woman who led him there, and a **raven** buried to
  keep watch. Left where they lie, they are five locks.
- **So the errand is the trap.** Each item the player picks up opens a lock. The offering seems to do nothing because the damage was
  done along the way. The skull is the last lock.
- He can't touch them himself. It takes someone the ground has given back: one of the dead who gets up. The Pulpit Bible says it:
  "the ground shall keep what is given to it, and shall not be asked to return it", and in the margin, "Then who has been calling them?"
- **The guard worked it out.** He tore the pages from the Handbook and locked them away with the flashlight. That is why they are missing,
  and why a puzzle guards them.

**Why it helps:** it explains the slab, the missing pages, the puzzle, the odd list and the "nothing happens", and the player did it all
themselves. The clues are fair, too: every other note in the graveyard argues with the Handbook.

## Characters (suggested)

| Who | What they are like | How the player meets them |
|---|---|---|
| **The player** | Practical and a bit sarcastic; talks to themselves to stay calm. The jokes get shorter and stop after the church. Remembers nothing before the slab | Short lines on screen, later voiced |
| **The Handbook** | Friendly, dry, always one step ahead. Says "we". Grows impatient as 4 AM gets close | Its pages. It seems to know what the player just did |
| **The guard** | Careful, writes everything down, frightened by the end. The only one who tried to help | Guard's Log, his cap on a grave, then in person |
| **The night attendant** | Tired, twice refused the day shift | Unsent Letter, Mortuary Register |
| **The prisoner** | Kept in the cell under the grave by the cult, fed by something that listens | Diary Under the Grave, "HE HEARS YOU" on the wall |
| **The devil** | Patient. Never runs, never speaks. A tall hooded shape, always further off than it should be, always still | Far-off glimpses, the hollow behind the bars, the mirror |

**What the player says**, for example. Scene 1, after page 1: "Haunted. Right." Scene 2, at the gate: "Oh, come on." Scene 5, first
item: "Necklace. This is insane." Scene 6, after the offering: "That's it? That was everything." Scene 8: "What did I do?"
Scene 9 has no lines at all.

**The hour (suggested).** The mortuary's clock is stopped at 2.

| Scene | 1 | 2 | 3-4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|
| Time | 2:00 | 2:15 | 2:40 | 3:00 to 3:35 | 3:40 | 3:50 | 4:00 |

## Scene 1: Waking up

**Story**

- The player opens their eyes and wakes up on the empty slab in cold storage, with no memory of how they got there.
- The mortuary's front door is locked.
- Its key is in a locked top drawer of the reception desk. The drawer's own small key is hidden in a cabinet in the office, the
  room with the bookcase.
- The Undertaker's Handbook warns that walking out of the gates won't work, that the player dies by 4 AM without its
  instructions, and breaks off just as they begin.
- The player uses the key on the front door and leaves, taking the Handbook with them.
- They have no torch until [scene 4](#scene-4-the-guard-room).

**How it plays**

1. Black, ears ringing, heavy breathing. The eyes blink open on a blurred ceiling lamp.
2. The player turns their head to the covered bodies, looks back up, sits up, swings their legs over and stands (17 seconds).
   Holding E for a second skips it.
3. The player's empty hands come up and they have control. Cold storage, the corridor and the reception are lit. Every other
   room is dark, with its own light switch, which glows faintly.
4. Front doors: they rattle, "It's locked. I need a key".
5. The Handbook is on the reception desk, facing the doors. Taking it opens it at page 1. From then on Tab opens it anywhere.
6. Small key: office, filing cabinet nearest the door, middle drawer. It opens the reception desk's top left drawer (seen from
   the staff side), the one with a lock plate.
7. Door key: in that drawer.
8. Using the key: the player's left hand puts it in the keyhole and turns it, and the bolt falls. The doors stay shut.
9. The player pushes a door open by hand and leaves, which starts scene 2. Each leaf can be shut again.

**Still to come**

- **Hints to the keys.** Nothing points to the office cabinet or the desk yet. The other notes could, indirectly.
- **Voices.** The first two [spoken lines](#spoken-lines) are in. For a line during the waking itself, use On Started on `Scene 1 - Waking Up`.

The Handbook's old placeholder text, in case any of it is wanted: "On the care of coffins. Timber must be dry. Handles are to be
tested with the full weight before the day. Lids are fixed with six screws. Never fewer." / "In this parish it has long been the
custom to use twelve. The reason is not recorded."

**Changing it**

| To change | Do this |
|---|---|
| Skip the waking while testing | Untick Play On Start on `Scene 1 - Waking Up` |
| What the player looks at | Move or turn the numbered objects under `Scene 1 - Waking Up` |
| Timing, blinks | Looks and Open on the same object; see [scripts.md](scripts.md#wakeupscene) |
| Where the keys are | Drag `Desk Key` or `Mortuary Key` onto another drawer in the Hierarchy |
| What happens when the player first pushes a door | On Opened on `Mortuary/Front Doors` |

## Scene 2: The locked gate

**Story**

- The player makes their way to the main gate and finds it locked as well.
- With no direct way out they go back to the Undertaker's Handbook and read page 2.
- The rest of the pages are torn out. Finding the next one is the new objective.
- Page 2 isn't there until the gate has been tried. Then it reads "Well, that didn't work did it." The book has been watching.

**How it plays**

1. Leaving the mortuary: "Leave through the main gate".
2. If the player looks left outside the doors, a ghost is hanging in the air far off among the graves, facing them: starved, far too tall, black holes for eyes. It can't be seen from indoors. The
   night goes silent. Its neck breaks sideways in three jerks, they blink, and nobody is there. "Am I seeing things?" Nothing blocks a player who goes that way anyway, and one who never looks left misses it.
3. The gate rattles, "It's locked", and the player says so. That starts scene 3.
4. A page turns by itself: "Something is being written in the Handbook". Tab opens it at the new page.
5. Once it is read, the objective becomes the missing page. A player who left the Handbook behind is sent back for it.

**Suggested**

- While the player rattles the gate, a street lamp in the parking lot flickers. Someone is standing under it. At the next flicker, nobody.

**Handbook, page 2** (written): "Well, that didn't work did it. Now if you really want to get out of here, follow my lead. First things
first we'll need ..."

## Scene 3: The missing page

**Story**

- On a grave near the mortuary the player finds page 3, which carries on from page 2.

**How it plays**

1. As soon as the main gate has been tried, a lantern is burning on a grave between the mortuary and the inner gate. It wasn't before.
2. The guard's cap and a torn page lie on it, as if dropped by someone running. The guard room key sticks out from under the page.
3. E takes the page and the key together, and opens the Handbook with page 3 beside page 2.
4. The objective becomes "Search the guard room". Until then its door is locked.

**Handbook, page 3** (written): "... a flashlight, which you can find in the guard room. There you'll find the rest of the Handbook as well."

## Scene 4: The guard room

**Story**

- The player opens the guard room and has to solve a puzzle there.
- Only then do they get the flashlight and the rest of the Handbook. It should feel earned, so there is no torch anywhere before this.
- The rest says this is a cursed graveyard. To get out for good, offer five items to the church: a necklace, a dagger, a bottle of
  alcohol, a dead raven and a hair.

**How it plays: the locker**

1. A lantern stands by the door. The key opens it.
2. One of the two lockers is shut with a four-number padlock. E leans in; the player turns the wheels and pulls.
3. The Folded Note on the bedside cabinet is the clue: "Changed the lock on my locker. Four numbers. It's the hour the crows knew."
4. The Guard's Log on the desk has the answer: "01:40 Crows all went up at once." The code is **0140**. The other times are the wrong turns.
5. Something knocks under the floor from the first time the player touches the lock, faster and louder with each wrong try. It never locks
   them out, and stepping back doesn't stop it.
6. The right code: the knocking stops at once, and the padlock drops. Two seconds of silence. The locker door swings open by itself.
7. On the shelf are the flashlight, which comes on as it is taken, and the rest of the Handbook. Taking the pages starts scene 5.

**Suggested:** the guard himself is in the locker. See [jumpscare 3](#jumpscares), which would happen as the door opens.

The words are in `Handbook 4 - The Five Offerings` in `Assets/Story/Books`.

**Changing it**

| To change | Do this |
|---|---|
| The code, or what the wheels show at first | Code and Starts At on `Guardroom/Locker Lock`. Change the Guard's Log to match |
| The knocking | `Guardroom/Under The Floor`; see [interaction.md](interaction.md#codelock-and-knocking) |
| What is in the locker | Move or add things on its shelf, under `Guardroom` |

## Scene 5: Five items

**Story**

- The player finds the five items, with much difficulty.
- They explore the burial store during this part.

**Suggested hiding places**, one for each part of the map, so all of it gets used:

| Item | Where | What makes it hard | Clue |
|---|---|---|---|
| Dagger | Burial store: inside a coffin in the coffin store | Working out which coffin | The knocking |
| Hair | Mortuary: `Hatch_5_3`, the locked morgue drawer | Its key is in the crematorium, and the building is dark now | Mortuary Register |
| Dead raven | The wood: nailed to a dead tree near the devil's grave | Finding the way. The low drone from under the grave can be heard here | Crows circling |
| Necklace | North-west lanes: round the porcelain doll's neck | Look-alike junctions. The doll is not where it was last time | A new note |
| Bottle | Back lanes: on the step of a dead-end tomb, among old bottles | Only one still has something in it | A new note |

- **Each pick-up opens a lock:** far away, a chain snaps. After the third, the crickets stop for good.
- **A tool too:** the burial store's tool store has a spade, which scene 7 needs. The player can't take it yet: "I'm not digging anything up."
- **The devil's grave is still filled in.** The player can find it, hear it, and do nothing about it.

## Scene 6: The offering

**Story**

- The player reaches the church and opens the door. Nothing happens.
- As soon as they walk in: a really scary jumpscare.
- They offer the five items. Nothing happens.
- They find a note: one more item is needed, the devil's skull, which can only be found in the devil's grave.

**Suggested**

- The church is locked until the player holds all five, or its scare gets wasted on an early visitor.
- The player lays each item down by hand, and a candle goes out for each. After the fifth, ten seconds of total silence.
- **The note is in the crypt.** The panel behind the altar, beside "HE IS BELOW", grinds open by itself. This uses the crypt, which
  the story doesn't visit otherwise, and turns "nothing happened" into something.
- The note is in the Handbook's handwriting, and the ink is wet.

**The note** (draft): "So close. One more and you may go. His skull, from his own grave, in the wood where the paths give out. You will want a spade. Hurry."

## Scene 7: The devil's grave

**Story**

- The player digs out the devil's grave. This is the cult basement.
- They see a skeleton lying there. A jumpscare happens here.
- They take the skull back to the church.

**Suggested**

- The Burial Book, in the burial store, already points here: "Row 6. Nine feet. Did not dig this. Found it so." Its row should match
  the grave.
- The spade opens the way down: a few strokes, a fade to black with the sound of earth, then the steps (cutscene 3).
- The skeleton lies on the altar in the ritual room, facing the bars. The hooded figure behind them has its back turned.
- After the scare the figure is at the bars, still not moving. The way out is past the cell.
- The Diary Under the Grave tells the player "If you hold your breath he goes away." On the way out it doesn't work.

## Scene 8: The release

**Story**

- The player places the skull in the middle of the church.
- Pentagrams start appearing everywhere. They realise they have freed the devil instead of themselves.
- A cutscene shows the devil, locked behind the bars of the cult basement, being released (cutscene 4).
- They rush to the graveyard's outside gate and find it unlocked.

**Suggested**

- The bell strikes four as the skull goes down.
- The Handbook has one last page now: "Thank you."
- **The run:** lamps go out one after another behind the player, pentagrams glow on the graves they pass, all the crows fly the other way.
  He is seen twice, standing still, each time nearer the gate. Nothing can catch the player; it only has to feel as if it can.

## Scene 9: The drive

**Story**

- The player gets out, opens a car, and a cutscene shows them getting away safely.
- They check the rear-view mirror. The devil is sitting on the back seat.
- Roll the credits.

**Suggested**

- The car is the hearse. It is already parked near the gate, and the player arrived at the graveyard in the back of one.
- See cutscene 5 for the shots.

## Cutscenes

Everything stays in first person, through the player's eyes, except one shot in cutscene 4. All can be skipped by holding E, like the first.
Seconds are starting points.

| # | Cutscene | Scene | Length | Status |
|---|---|---|---|---|
| 1 | Waking up | 1 | 17 s | Built, see [scene 1](#scene-1-waking-up) |
| 2 | The offering | 6 | 20 s | Suggested |
| 3 | Digging | 7 | 12 s | Suggested |
| 4 | The release | 8 | 25 s | Decided, shots suggested |
| 5 | The drive | 9 | 45 s | Decided, shots suggested |

**2. The offering.** Starts when the fifth item is laid down.

| Seconds | See | Hear |
|---|---|---|
| 0-4 | The five things on the altar. The last candle goes out | The wick, then nothing |
| 4-14 | The player looks round the empty nave. Nothing | Only breathing |
| 14-20 | The panel behind the altar opens on darkness | Stone grinding, very loud after the quiet |

**3. Digging.** Starts when the spade is used on the grave.

| Seconds | See | Hear |
|---|---|---|
| 0-4 | Two strokes of the spade | Earth, breathing |
| 4-9 | Black | Strokes, faster; the drone from below growing; a hollow knock |
| 9-12 | The first stone step, clear of soil | The drone stops |

**4. The release.** Starts when the skull is put down.

| Seconds | See | Hear |
|---|---|---|
| 0-3 | The skull on the altar. The player takes their hand away | The bell: one, two, three, four |
| 3-10 | One pentagram burns into the floor beneath it, then the walls, pews and ceiling, faster and faster | Sizzling, a rising drone |
| 10-12 | The player's eyes snap shut, using scene 1's eyelids | Ears ringing, as on waking |
| 12-20 | The eyes open somewhere else: looking *out* through the cell bars, **from his side**. A grey hand comes up. The bars swing open | Iron, slow |
| 20-22 | Black | One step |
| 22-25 | The church again. All the candles lit. The front doors stand open | The gate, far away, unlocking |

**5. The drive.** Starts when the car door is used.

| Seconds | See | Hear |
|---|---|---|
| 0-8 | In the driving seat. The engine fails twice, then catches | Engine, panting |
| 8-18 | Headlights on, the graveyard sliding away. **First look in the mirror:** gates, fog, empty back seat | Gravel, then road |
| 18-30 | Open road. The hands loosen on the wheel. **Second look:** empty | Breathing slows, the radio finds a quiet hymn |
| 30-38 | The sky begins to lighten. The radio goes to static, then off | Engine only |
| 38-42 | **Third look.** He is there, sitting upright, close | Total silence. No sting for a full second |
| 42-45 | He leans forward. Cut to black | The sting, cut off dead. Credits in silence, then the hymn |

## Spoken lines

The clips are in `Assets/Audio/Dialogues`. Each is heard once per game. How they work, and how to add one: [Dialogue](scripts.md#dialogue).

| Clip | When | What waits for it |
|---|---|---|
| `1.WhereAmI` | The player gets control after waking | The first objective |
| `2.NoBelief` | They close the Handbook for the first time | "Press Tab to read the Handbook again" |
| `3.SeeingThings` | They have blinked, and the ghost outside the mortuary is gone | The objective shows again |
| `4.LockedGate` | The main gate has rattled | The writing in the Handbook, and the new objective |

## Jumpscares

| # | Scare | Scene | Size | Status |
|---|---|---|---|---|
| 1 | The spider | 1 | Big | Built, see [SpiderScare](interaction.md#spiderscare) |
| - | The ghost among the graves | 2 | A glimpse | Built, see [Apparition](scripts.md#apparition) |
| 2 | Under the lamp | 2 | Unease | Suggested. Comes soon after the figure outside the mortuary, so perhaps keep only one |
| 3 | The guard | 4 | Big | Suggested |
| 4 | The coffin | 5 | Small | Suggested |
| 5 | The raven | 5 | Medium | Suggested |
| 6 | Hatch 5-3 | 5 | Medium | Suggested |
| 7 | The congregation | 6 | **Biggest** | Decided, details suggested |
| 8 | The hand | 7 | Big | Decided, details suggested |
| 9 | The back seat | 9 | Last | Decided, see cutscene 5 |

**Rules, so they keep working**

- After a big one, leave a few quiet minutes. The next one waits until the player has relaxed.
- Never the same trick twice. The spider leaps at the face, so nothing else does that until the church. Mohak
  is keeping the ghost screaming in the player's face for the church (2026-12-28).
- A scare has to fit the line the player says after it.
- Always leave one normal exit from each room, and don't scare anyone in the middle of a puzzle or a page.
- Each happens once per game.

**In detail**

2. **Under the lamp.** Described in scene 2. No sound at all. Some players will miss it, and that's fine.
3. **The guard.** The code is right and the knocking stops. Two seconds. The locker door is pushed open from inside: the guard, upright and
   grey, falls against the player and slides to the floor. The flashlight is in his hand, the pages are under his coat. It was his
   last hiding place. *Sound:* metal bang, a dead weight, then nothing.
4. **The coffin.** Knocking from one coffin among many. It stops as the lid is lifted: only the dagger inside. When the player turns
   round, every other coffin in the room is open. *Sound:* none. The player finds it by looking.
5. **The raven.** As the hand closes round it, its eye opens and it screams. Every crow on the map goes up at once, like the guard's
   01:40. Then it is just a dead bird again. *Sound:* one caw, far too loud, then wings.
6. **Hatch 5-3.** The player takes a hair from under the sheet. Behind them the corridor lamps go out one by one, coming closer, and the
   torch dies. Three seconds of dark. The torch comes back: the tray is empty and the sheet is on the floor by the door, which is the way out.
   *Sound:* each lamp's click, then bare feet, twice.
7. **The congregation.** The door opens on an empty church, as decided. Two steps in, the doors slam, and torch and candles go out. One breath of
   silence. Every candle flares at once: **every pew is full of kneeling hooded figures, all turned round to face the player**, and one is
   standing right in front of them, screaming. Dark. The torch comes back on empty pews, and one hood left lying on the aisle floor.
   *Sound:* slam, silence, then the loudest sound in the game.
8. **The hand.** The player lifts the skull. The skeleton's hand shuts round their wrist and pulls them down to the empty neck.
   They tear free and look up: the hooded figure has turned round and is standing at the bars. *Sound:* bone snapping shut, the
   player's gasp, then the drone cutting out.
