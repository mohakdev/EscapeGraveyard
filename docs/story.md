# Story and cutscenes

The story as told by Mohak, scene by scene. This is the working document: change it here first, then build it. It will change
many times. What has to be built, and in what order, is in [game-plan.md](game-plan.md).

**A scene here is a part of the story, not a Unity scene.** A new one starts whenever the player's goal changes. Scenes 1 to 8 all happen
in `Graveyard.unity`, so there is no loading and the player can always walk back. The drive and the credits have a Unity scene of their own, `Ending.unity`.
In code they are the `Chapter` list in `Story.cs`, with the same numbers. The game stays in chapter 8 through scene 9: nothing starts chapter 9.

**How to read it:** under each scene, **Story** is what Mohak has decided. **Suggested** is an idea nobody has agreed to yet:
move it into Story to keep it, or delete it.

| Scene | Where | Status |
|---|---|---|
| [1. Waking up](#scene-1-waking-up) | Mortuary | Built. Hint text still to come |
| [2. The locked gate](#scene-2-the-locked-gate) | Main gate | Built |
| [3. The page by the gate](#scene-3-the-page-by-the-gate) | Main gate | Built |
| [4. The guard room](#scene-4-the-guard-room) | Guard room | Built |
| [5. Five items](#scene-5-five-items) | Whole map, burial store included | The necklace and Lenora's letter are built. The other four are planned |
| [6. The offering](#scene-6-the-offering) | Church | Planned |
| [7. The devil's grave](#scene-7-the-devils-grave) | Open grave and cult basement | Planned |
| [8. The release](#scene-8-the-release) | Church, then the run to the gate | Planned |
| [9. The escape and the drive](#scene-9-the-escape-and-the-drive) | Main gate, parking lot, road, credits | Built |

Scenes 6 to 8 and most of 5 aren't there yet, so the ending can't be reached by playing. For now it starts from the editor's [Unholy Grave menu](scripts.md#the-unholy-grave-menu).

Also here: [the short version](#the-short-version), [open questions](#open-questions), [what is really going
on](#what-is-really-going-on), [characters](#characters-suggested), [cutscenes](#cutscenes), [jumpscares](#jumpscares).

## The short version

The player wakes on a cold storage slab in a locked mortuary, with no idea how they got there. The first page of the Undertaker's
Handbook warns that the graveyard is haunted; they think it is nonsense, find the key and leave. The main gate is locked too.
A torn page beside it admits that didn't work, and sends them to the
guard room for a flashlight and the remaining pages, which they get by solving a puzzle.

The page there says the graveyard is cursed, and that leaving for good takes a trade. It asks for one thing: a necklace, from a woman's grave. Her letter
lies with it. She was one of five people who got rid of a stranger in 1874, and she names the next. So the player follows five confessions through
the graveyard, to a dagger, a bottle of alcohol, a dead raven and a hair, and learns what the five were holding down, and whose family the last one came
from. They survive the church and make the offering anyway. Nothing happens. A note
asks for one more: the devil's skull, from the devil's grave. They dig it up in the cult basement and set it in the middle of the church.
Pentagrams appear everywhere. They haven't freed themselves, they have freed the devil.

They run. The gate breaks open by itself. They hotwire a car and drive away, safe, until they look in the rear-view mirror. He is on the back seat. The car hits a tree,
and the credits begin on the wreck.

## Open questions

**Decided on 2026-12-28:** the five items are found one at a time, in order, each leading to the next; the player has no torch until the guard room; the devil writes the Handbook; the player was already listed
among the dead, and isn't the first to wake up here.

**Decided on 2026-12-29:** the devil is the stranger from 1874, and his face is first seen in the car's mirror, never before.

Still open. The answers change what gets built, most important first.

| # | Question | Suggested answer |
|---|---|---|
| 1 | **If the devil is alive behind the bars, whose skull is in his grave?** | His own. The skeleton is his body, the thing behind the bars is what was bound to it. Bringing the skull to the church breaks the binding. It has to fit [the ending](#scene-9-the-escape-and-the-drive), where he has a body and a face |
| 2 | **Is 4 AM a real countdown?** The Handbook threatens it, then the story drops it | Not a timer: the hour moves on with the story, and church bells mark it. 4 AM strikes as the devil walks free |
| 3 | **Can the player die?** Nothing in the story kills them | No. Scares only, up to the last shot. It keeps the pace |

## What is really going on

This is behind the scenes. The player should be able to piece it together afterwards, but is never told it outright. It is
built from notes that are already in the game.

**Decided**

- **The devil writes the Handbook**, using a dead undertaker's hand. That is why it lies, and why it knows what the player just did.
- **The player was already listed among the dead, and isn't the first to wake up here.** The Mortuary Register has Drawer 4 found open on three
  mornings, and one more body than it has entries. Subject 11 in the Post-Mortem Notes had been digging *up*. They all followed the
  Handbook, and all ran out of night.
- **He needs a driver.** The Handbook says "we" because it means it: he can only leave if somebody takes him out of the gate.
- **The player is the next to go missing.** Five [missing posters](scene.md#the-missing-posters) hang in the mortuary's reception. Four have
  a face, a name and an old date. The fifth has a question mark, no name, and today's date. The credits stamp it FOUND.

**The five** (written on 2026-12-28 at Mohak's request; change anything)

- In 1874 a stranger came to the parish: charming, generous, and without a shadow. Five people saw what he was and got rid of him together.
  Each used one thing. He wouldn't stay dead, so they buried each thing in a different place. **While the five lie apart, he sleeps.**
- Each of the five left a letter with their thing, and each letter leads to the next. Together they are a confession.

| | Who | Their part | Their thing |
|---|---|---|---|
| 1 | Lenora Vane | Wore his present and led him into the wood | Necklace |
| 2 | Josiah Thorne, coffin maker | Struck once | Dagger |
| 3 | Doctor Marsh | Drugged his wine | Bottle |
| 4 | Pike, gamekeeper | Set a watch on the grave | Raven |
| 5 | The name is cut away | Bound him with something of their own | Hair |

- **So the errand is the trap.** The Handbook needs somebody to bring the five together. Laying them on the altar undoes them, and the skull is the last lock.
- **He can only use the families of the five.** The [missing posters](scene.md#the-missing-posters) are Clara *Vane*, Caleb *Thorne*, Edith *Marsh* and
  Arthur *Pike*. The fifth poster has a question mark and today's date. **The player is the last of the fifth family**, whose name was cut away to hide them.
- **The Handbook's one real lie** is about the hair: "not one of yours". It is exactly one of theirs.
- He can't touch the five things himself. It takes someone the ground has given back. The Pulpit Bible says it: "the ground shall keep what is given to it,
  and shall not be asked to return it", and in the margin, "Then who has been calling them?"
- **The guard worked it out.** He tore the pages from the Handbook and locked them away with the flashlight. That is why a puzzle guards them.

**Why it helps:** it explains the slab, the missing pages, the puzzle, the odd list and the "nothing happens", and the player did it all
themselves. The clues are fair, too: every other note in the graveyard argues with the Handbook.

## Characters (suggested)

| Who | What they are like | How the player meets them |
|---|---|---|
| **The player** | A man; nobody ever learns his name. Practical and a bit sarcastic; talks to themselves to stay calm. The jokes get shorter and stop after the church. Remembers nothing before the slab | Short lines on screen, later voiced |
| **The Handbook** | Friendly, dry, always one step ahead. Says "we". Grows impatient as 4 AM gets close | Its pages. It seems to know what the player just did |
| **The guard** | Careful, writes everything down, frightened by the end. The only one who tried to help | Guard's Log, then in person |
| **The night attendant** | Tired, twice refused the day shift | Unsent Letter, Mortuary Register |
| **The prisoner** | Kept in the cell under the grave by the cult, fed by something that listens | Diary Under the Grave, "HE HEARS YOU" on the wall |
| **The devil** | The stranger from 1874. Patient. Never runs, never speaks, has lovely manners and casts no shadow. Until the ending only a tall hooded shape, always further off than it should be, always still (suggested). Then as he was buried: black frock coat brown with earth, skin dried onto the bone, a mouth that was sewn shut and has torn into a smile too wide | Far-off glimpses, the hollow behind the bars, the mirror |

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
- The Handbook is in cold storage, where they wake, so that hardly anyone leaves without it.
- The player uses the key on the front door and leaves. They keep the Handbook with them.
- They have no torch until [scene 4](#scene-4-the-guard-room).

**How it plays**

1. Black, ears ringing, heavy breathing. The eyes blink open on a blurred ceiling lamp.
2. The player turns their head to the covered bodies, looks back up, sits up, swings their legs over and stands (17 seconds).
   Holding E for a second skips it.
3. The player's empty hands come up and they have control. Cold storage, the corridor and the reception are lit. Every other
   room is dark, with its own light switch, which glows faintly.
4. Front doors: they rattle, "It's locked. I need a key".
5. The Handbook lies open on the covered body straight ahead of them, in the first thing they see. E takes it. One page is left;
   everything after it has been torn out. From then on Tab opens it, with the objective above.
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
- With no direct way out, they find a torn page beside the gate: "Well, that didn't work did it." Something has been watching.

**How it plays**

1. Leaving the mortuary: "Leave through the main gate".
2. If the player looks left outside the doors, somebody tall, in white, is standing far off among the graves with their back turned. They can't be seen from indoors. The
   night goes silent. The player blinks: it is a few metres away, facing them, dead still, with black holes for eyes. They blink again, and nobody is there. "Am I seeing things?"
   The silence lasts until they try the main gate. Nothing blocks a player who goes that way anyway, and one who never looks left misses it.
   A player who wanders off instead of making for the gate says "I should probably get out of here".
3. The gate rattles, "It's locked", and the player says so. That starts scene 3.
4. The objective becomes "Read the page beside the main gate".

**Suggested**

- While the player rattles the gate, a street lamp in the parking lot flickers. Someone is standing under it. At the next flicker, nobody.

## Scene 3: The page by the gate

**Story**

- A torn page is stuck to the pillar beside the main gate. It wasn't there before.
- It sends the player to the guard room for a flashlight and the rest of the pages.

**How it plays**

1. The page goes up as soon as the main gate has been tried, but only while the player isn't looking that way. The guard room's `Door Lantern` lights it.
2. E takes it down to read. Closing it puts it in the Handbook, on the empty side.
3. Then the guard room's door creaks open by itself: see [cutscene 6](#cutscenes). The objective becomes "Search the guard room".

**The page** (written): "Well, that didn't work did it. Now if you really want to get out of here, follow my lead. First things first we'll need a flashlight,
which you can find in the guard room. There you'll find the rest of the pages as well."

The words are in `Torn Page - Beside The Gate` in `Assets/Story/Books`.

## Scene 4: The guard room

**Story**

- The player opens the guard room and has to solve a puzzle there.
- Only then do they get the flashlight and the rest of the pages. It should feel earned, so there is no torch anywhere before this.
- The page says this is a cursed graveyard, and that it will take a trade. It asks for the necklace only, says where it is, and warns the player not to read
  the letter beside it.

**How it plays: the locker**

1. A lantern stands by the door, which isn't locked. A player who goes in before trying the gate can solve the locker first; the story then skips scene 3.
2. One of the two lockers is shut with a four-number padlock. E leans in; the player turns the wheels and pulls.
3. On the way to the bed, a hand comes out from under it and grabs the player's leg: see [GrabScare](interaction.md#grabscare).
   The Folded Note on the bedside cabinet is the clue: "Changed the lock on my locker. Four numbers. It's the hour the crows knew."
4. The Guard's Log on the desk has the answer: "01:40 Crows all went up at once." The code is **0140**. The other times are the wrong turns.
5. Something knocks under the floor from the first time the player touches the lock, faster and louder with each wrong try. It never locks
   them out, and stepping back doesn't stop it.
6. The right code: the knocking stops at once, and the padlock drops. Two seconds of silence. The locker door swings open by itself.
7. On the shelf are the flashlight, which comes on as it is taken, and another torn page. Reading it starts scene 5, and it goes into the Handbook too.

**Suggested:** the guard himself is in the locker. See [jumpscare 3](#jumpscares), which would happen as the door opens.

The words are in `Torn Page - The Five Offerings` in `Assets/Story/Books`.

**Changing it**

| To change | Do this |
|---|---|
| The code, or what the wheels show at first | Code and Starts At on `Guardroom/Locker Lock`. Change the Guard's Log to match |
| The knocking | `Guardroom/Under The Floor`; see [interaction.md](interaction.md#codelock-and-knocking) |
| What is in the locker | Move or add things on its shelf, under `Guardroom` |

## Scene 5: Five items

**Story**

- The player is told about one item at a time, never all five. The guard room's page asks only for the necklace.
- With each item lies a letter from the person who left it. It tells one part of what happened in 1874 and leads to the next item, so the player is
  uncovering an old crime, not ticking off a list.
- The Handbook tells them not to read the letters.
- They explore the burial store during this part.

**What the player believes, step by step**

| After | They know | They think |
|---|---|---|
| The guard room's page | The Handbook wants a necklace, and calls the dead woman a liar | It's a strange errand |
| 1. Lenora's letter | Five people lured a man into the wood | It was a murder, and these are the murderers |
| 2. Josiah's letter | The man was dead, and then he wasn't | They didn't kill a man |
| 3. The doctor's letter | He is only asleep, as long as the five things lie apart | I'm holding three of them |
| 4. Pike's letter | Others came for them, each with a little book and a helpful friend | It has done this before |
| 5. The last letter | The hair belongs to the player's own family | It's me |

They go to the church anyway: it is nearly four, the gate is shut, and the Handbook is the only one offering a way out.

### 1. The necklace

1. The guard room's page starts this scene. Objective: "Find the necklace".
2. Inside the main gate is a small fenced plot with a gate of its own. Beside the tall stone in the middle is Lenora Vane's grave, under a stone cross.
3. The necklace lies on it like any other keepsake, and her letter is just below it on the same grave. Neither is there before this scene.
4. E takes the necklace. Objectives: "Read the letter on the grave", then "Find the dagger".

**The guard room's page:** "There. Now you can see, and now you can read. / This graveyard is cursed. It does not let go of what it has been given, and it has been given
you. / It will take a trade: a few old things, brought to the church before four o'clock. I would give you the whole list, but the last one I did that to sat down and cried.
So, one at a time. / First, a necklace, that was a gift. Go through the little gate to the graves in the middle, and look on the one beside the tall stone, under the cross. /
If she has left a letter, don't trouble yourself with it. She was always a liar."

**Lenora's letter:** "To whoever takes this. / He gave me the necklace in October. He had lovely manners and no shadow. I should have said so sooner. / Five of us did it. My part
was only to wear his present, and walk ahead of him into the wood. He followed me, smiling. I did not look back. I heard Josiah Thorne do the rest. / We each kept what we had used,
and swore never to say where. But if you have come for mine, somebody has told you. Ask yourself who. / Josiah would not lie near me. He is with his coffins, beside the church, and
so is the knife. / Lenora Vane, 1874"

The words are in `Torn Page - The Five Offerings` and `Letter - Lenora Vane` in `Assets/Story/Books`.

### 2 to 5. Not built yet

The places are suggestions, one for each part of the map. The letters are first drafts.

| Item | Where | What makes it hard | Their letter |
|---|---|---|---|
| 2. Dagger | Burial store: in one of the coffins in the coffin store. Josiah lies in the one he made for himself | Working out which coffin | "One blow. I have buried two hundred men and I know dead. He was dead. I measured him for his box. When I came back with the lid he asked me what wood it was. / The doctor's wine was meant to make it kind. Ask him what was in it. He drinks alone, on the step of the last tomb behind the church." |
| 3. Bottle | Back lanes: on the step of a dead-end tomb, among old bottles | Only one still has something in it | "He drank enough for nine men, and slept. That is all he is doing. He cannot die, but he can be kept asleep, if five things hold him and each lies in a different place. I have left him a mouthful, in case. / Pike nailed up the bird to watch. If it ever comes down, I pity whoever took it." |
| 4. Raven | The wood: nailed to a dead tree near the devil's grave | Finding the way. The low drone from under the grave can be heard here | "Twice now somebody has come for them. Both had a little book with half the pages gone. Both said a friend was helping. / I sent them home. I don't know that they got there. / The fifth of us asked for no stone and no name. Look where they keep the ones nobody has claimed." |
| 5. Hair | Mortuary: `Hatch_5_3`, the locked morgue drawer. The label has today's date | Its key is in the crematorium, and the building is dark now | "It will tell you the hair is not one of yours. It is mine, and so it is yours. It had to be somebody's. / I cut our name off everything I could reach, so that it would never find you. If you are reading this" |

- **Each pick-up opens a lock (suggested):** far away, a chain snaps. After the third, the crickets stop for good.
- **A tool too (suggested):** the burial store's tool store has a spade, which scene 7 needs. The player can't take it yet: "I'm not digging anything up."
- **The devil's grave is still filled in (suggested).** The player can find it, hear it, and do nothing about it.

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
- They rush to the main gate. It opens by itself in front of them, which starts [scene 9](#scene-9-the-escape-and-the-drive).

**Suggested**

- The bell strikes four as the skull goes down.
- **The run:** lamps go out one after another behind the player, pentagrams glow on the graves they pass, all the crows fly the other way.
  He is seen twice, standing still, each time nearer the gate. Nothing can catch the player; it only has to feel as if it can.

## Scene 9: The escape and the drive

From the main gate to the credits it is one cutscene. The only thing the player does is press E to hotwire the car.

**Story**

- The last objective is to escape the graveyard. The main gate opens, and the player runs out to a car nearby, hotwires it and drives away.
- Just when it feels safe, his eyes go to the mirror: the devil is on the back seat. He loses control at once, and the car crashes.
- Straight from the crash the camera pulls back to a cinematic view of the car, and the credits begin on it. Short scenes between the names go on telling the story.
- The devil is **the stranger from 1874**: a rotted burial suit, and a smile that is too wide.
- The player stays unknown, in the paper and on the headstone.
- The music is "Abide with Me", first on the car radio, then over the credits.

**What it says underneath.** The player wanted to get out. So did he. The Handbook has said "we" since the first page, and the back seat is what it meant: he needed
somebody to drive him out of the gate.

**How it plays**

1. The objective is "Escape the graveyard". From chapter 8 on, a car stands right outside the main gate, facing it. Its dying headlights are the light to run towards.
2. Just inside the gate the player loses control: [cutscene 5](#cutscenes), the escape. It stops for the hotwiring and waits for each press of E, however long that takes. Nothing can go wrong.
3. The cut in the middle of the turn leads to [cutscene 7](#cutscenes), the drive, in a Unity scene of its own, and the crash to [cutscene 8](#cutscenes), the credits.
4. After the credits the game goes back to the main menu. Nothing is saved from the gate on, so Continue puts the player back where they last saved and the ending can be seen again.

It can't be skipped (decided on 2026-12-29). The pause menu works throughout.

**He is in the car before we know it.** On the second try the lights stay out longer, the car sinks a little on its springs, and a seat creaks. Everybody is watching the gate.

### The words

| Where | Words |
|---|---|
| Hotwiring, first try | Press E to hotwire the car |
| Hotwiring, after a failure | Press E to try again |
| Main menu in the pause menu, during the drive or the credits | Leave before the end? |
| Toe tag | Name left blank. Drawer 4. Today's date |
| Headstone | R.I.P., as on the others, and today's date where they have a name |
| On the last [missing poster](scene.md#the-missing-posters) | FOUND |

**Nothing from him.** He leaves no word on the grave and no thanks. The player got him out, and he has already forgotten them (decided on 2026-12-29).

**The paper:** *The Parish Evening News*, late edition, with the player's real date.

> **DEAD MAN FOUND AT THE WHEEL**
>
> *Mortuary had already entered him as dead*
>
> An unidentified man was found dead early this morning in a car that had left the cemetery road and struck a tree. The car had been started without a
> key. Police say he was alone, although one of the back doors was open.
>
> Staff at the mortuary say a man answering his description was brought in more than a week ago, without papers, and entered in the register. They could
> not say how he came to be driving.
>
> "We counted them twice," said the night attendant.

Smaller, beside it: "Cemetery gates found open. Lock broken from the inside." It all follows the Mortuary Register: "One man, no papers. Drawer 4" and "I counted
them twice tonight."

The paper, the tag and the stamp are printed in their pictures by [`make_prints.py`](asset-pipeline.md). The dates are written by [TodaysDate](scripts.md#todaysdate).

**The names,** in this order: A Radiant Games Production; Creative Director Prasiddhi Raj; Game Designer Ashutosh Kumar; Lead Programmer Mohak Jain. Then the roll of
everything borrowed, from `Assets/Text/Credits.txt`, which the main menu's credits page shows too.

**Changing it**

| To change | Do this |
|---|---|
| Try it without playing the whole game | The [Unholy Grave menu](scripts.md#the-unholy-grave-menu) in the editor |
| Look at one moment | Drag Show Moment on `Drive` or `Credits` in `Ending.unity`; see [TimedScene](scripts.md#timedscene) |
| The way the eyes go, at the gate and in the run | Move the objects in `Scene 9 - The Escape/Eyes`. Their times are on [Escape](scripts.md#escape) |
| The hints and the starter | Tries on [Hotwire](scripts.md#hotwire) |
| When things happen in the drive | The times at the top of [Drive](scripts.md#drive) |
| A picture in the credits | The numbered objects under `Credits`; see [CreditShot](scripts.md#creditshot) |
| Names in the credits | The objects in `Screen/Titles`, **and** `Assets/Text/Credits.txt` |

## Cutscenes

Everything stays in first person, through the player's eyes, except one shot in cutscene 4, and the credits. Those before the ending can be skipped by holding E, like the first.
Seconds of the ones that aren't built are starting points.

| # | Cutscene | Scene | Length | Status |
|---|---|---|---|---|
| 1 | Waking up | 1 | 17 s | Built, see [scene 1](#scene-1-waking-up) |
| 2 | The offering | 6 | 20 s | Suggested |
| 3 | Digging | 7 | 12 s | Suggested |
| 4 | The release | 8 | 25 s | Decided, shots suggested |
| 5 | The escape | 9 | 32 s, and as long as the player waits to press E | Built, see [Escape](scripts.md#escape) |
| 6 | The door opens | 3 | 7 s | Built, see [OpensByItself](scripts.md#opensbyitself) |
| 7 | The drive | 9 | 26 s | Built, see [Drive](scripts.md#drive) |
| 8 | The credits | 9 | 2 minutes | Built, see [Ending](scripts.md#ending) |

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
| 22-25 | The church again. All the candles lit. The front doors stand open | Nothing. The gate opens only as they reach it |

**5. The escape.** `Graveyard.unity`. Starts when the player is just inside the main gate in chapter 8.

| Seconds | See | Hear |
|---|---|---|
| 0-3.7 | The main gate. Its lock breaks by itself, bolt and screws fly, and both leaves swing open | A snap, long iron creak. Then no wind and no crickets |
| 3.7-8 | He runs for the car. One look back: the lamps in the graveyard are going out one by one, coming this way | Feet, panting, a gust that comes with the dark |
| 8-11.5 | He pulls the door open, drops into the seat and shuts it | The door, and everything outside goes dull |
| 11.5-15 | His hands tear the cover from under the wheel and pull out two wires. Through the windscreen: the open gate in the headlights | Plastic tearing |
| Waits for E | First try: a spark. The headlights die for a second. They come back, and the gateway is empty | The starter groans and gives up |
| Waits for E | Second try: longer, and dark for longer. The car sinks a little. The gateway is still empty | The starter, then a seat creaking behind him |
| Waits for E | Third try: headlights full on | It catches |
| 6 more | Backwards, fast, over the kerb between the parked cars. He spins the wheel. Cut in the middle of the turn | Engine, the jolt, tyres |

**7. The drive.** `Ending.unity`. He drives on the left, from the right-hand seat.

| Seconds | See | Hear |
|---|---|---|
| 0-2.3 | A road through the wood, fog flying through the headlights, both hands tight on the wheel | Engine flat out, panting |
| 2.3-4.8 | **First look in the mirror.** A street lamp goes by, and its light crosses an empty back seat | |
| 4.8-20.5 | The fog thins and the first grey light comes. His hands loosen, he slows down and turns on the radio | Breath settling. Hiss, then the hymn on a thin organ |
| 20.5-21.9 | He looks at the radio. The wood closes in again | The hymn sinks into static |
| 21.9-22.7 | **Second look.** The view narrows on the mirror. A dark seat, and two points of red | Nothing at all, for one full second |
| 22.7-23.9 | The next lamp goes by, its light crosses the seat, and he is sitting there, upright, smiling, his hat on his knees | At 23 a gasp, then the tyres |
| 23.9-25.2 | The wheel has gone. The headlights swing across the trees and stop on a dead one | Tyres |
| 25.2-26 | Black | The crash, cut off dead |

- He is seen for about a second and never moves. Any longer, and he can be studied.
- The first look teaches the player what an empty back seat looks like when a lamp goes by. Without it the second can't frighten.
- No screaming face: that is kept for the church. The fright here is that he is calm.
- A small wooden cross hangs from the mirror and swings with the car. While he is there it hangs dead still.

**8. The credits.** `Ending.unity`. Seen from outside, with black bars above and below. Cuts land on the bars of the hymn: 69 beats a minute, so a bar lasts 3.5 seconds.

| Shot | Bars | See | On screen |
|---|---|---|---|
| 10 | 4 | Half a second of black. Then one move back: from the empty seats, past the man at the wheel, out through the broken windscreen to the whole wreck. The car round the tree, steam, one headlight failing, the indicator still blinking, his arm hanging out, the back door wide open. First light | **A Radiant Games Production** |
| 11 | 3 | Low, behind the open back door. Wet boot prints lead away from it into the fog | Creative Director **Prasiddhi Raj** |
| 12 | 4 | The evening paper lands on the mortuary's reception desk. The camera moves in on the front page, then rises to the last missing poster. FOUND is stamped on it, under the question mark | |
| 13 | 3 | Cold storage: the slab he woke on, a sheet, and a toe tag with a drawer and a date but no name | Game Designer **Ashutosh Kumar** |
| 14 | 4 | A grey, wet morning. A grave like all the others, with a date on it and no name, and a crow on the headstone. The camera draws slowly back until it is one among many, and the crow flies off | |
| 15 | 3 | The main gate from the road, wide open. The stranger stands inside with his back to us and puts on his hat. He never looks at us. The gate swings shut by itself, with him behind it | Lead Programmer **Mohak Jain** |
| 16 | 11 | Black | The roll |
| 17 | 7.5 s | Black | **Unholy Grave** |

The indicator starts first, alone, and the hymn comes in on its beat: organ for the first verse, piano and strings for the second. The indicator stops on the last chord,
as the name of the game appears. Two things in the pictures land on
its beats as well: the crow leaves on bar 17, and the gate clangs shut at 71.3 seconds. The name of the game comes at 111.3 seconds, the main menu at 118.8.

## Spoken lines

The clips are in `Assets/Audio/Dialogues`. Each is heard once per game. The ending has none. How they work, and how to add one: [Dialogue](scripts.md#dialogue).

| Clip | When | What waits for it |
|---|---|---|
| `1.WhereAmI` | The player gets control after waking | The first objective |
| `2.NoBelief` | They close the Handbook for the first time, if the gate hasn't been tried | Nothing |
| `3.SeeingThings` | They have blinked twice, and the ghost outside the mortuary is gone | The objective shows again |
| `4.LockedGate` | The main gate has rattled | The new objective |
| `5.GetOutOfHere` | On the way to the main gate, they turn back a long way or dawdle ([WanderingOff](scripts.md#wanderingoff)). Many players won't hear it | Nothing |

## Jumpscares

| # | Scare | Scene | Size | Status |
|---|---|---|---|---|
| 1 | The spider | 1 | Big | Built, see [SpiderScare](interaction.md#spiderscare) |
| - | The rat in the chapel | 1 | Medium | Built, see [RatScare](interaction.md#ratscare) |
| - | The ghost among the graves | 2 | A glimpse | Built, see [Apparition](scripts.md#apparition) |
| 2 | Under the lamp | 2 | Unease | Suggested. Comes soon after the figure outside the mortuary, so perhaps keep only one |
| - | The hand under the cot | 4 | Big | Built, see [GrabScare](interaction.md#grabscare) |
| 3 | The guard | 4 | Big | Suggested. Comes minutes after the hand under the cot, so perhaps leave it out |
| 4 | The coffin | 5 | Small | Suggested |
| 5 | The raven | 5 | Medium | Suggested |
| 6 | Hatch 5-3 | 5 | Medium | Suggested |
| 7 | The congregation | 6 | **Biggest** | Decided, details suggested |
| 8 | The hand | 7 | Big | Decided, details suggested. Must now differ from the hand under the cot |
| 9 | The back seat | 9 | Last | Built, see cutscene 7 |

**Rules, so they keep working**

- After a big one, leave a few quiet minutes. The next one waits until the player has relaxed.
- Never the same trick twice. The rat only runs past, at their feet. The spider leaps at the face, so nothing else does that until the church. Mohak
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
