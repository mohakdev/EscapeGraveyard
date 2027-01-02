# Story and cutscenes

The story as told by Mohak, scene by scene. This is the working document: change it here first, then build it. It will change
many times. What has to be built, and in what order, is in [game-plan.md](game-plan.md).

**A scene here is a part of the story, not a Unity scene.** Scenes 1 to 8 all happen
in `Graveyard.unity`, so there is no loading and the player can always walk back. The drive and the credits have a Unity scene of their own, `Ending.unity`, and so does scene 0, `Scene0.unity`.

**Scenes are not chapters.** The code counts smaller steps, one for each new objective: the `Chapter` list in `Story.cs`. Those numbers are saved, so they stay as they are when scenes are renumbered.

| Scene | Chapters in the code |
|---|---|
| 0 | None: nothing is saved there |
| 1 | 1 |
| 2 | 2 (the locked gate), 3 (the page by the gate), 4 (the guard room) |
| 3 and 4 | 5 |
| 5 to 7 | None yet |
| 8 | 6 (the hidden room), 7 (the grave), 8 (the hunt) |
| 9 | Still 8: nothing starts chapter 9 |

**How to read it:** under each scene, **Story** is what Mohak has decided. **Suggested** is an idea nobody has agreed to yet:
move it into Story to keep it, or delete it.

| Scene | Where | Status |
|---|---|---|
| [0. The knock](#scene-0-the-knock) | The player's house | Built |
| [1. Waking up](#scene-1-waking-up) | Mortuary | Built. Hint text still to come |
| [2. The guard room](#scene-2-the-guard-room) | Main gate and guard room | Built |
| [3. The necklace](#scene-3-the-necklace) | Lenora Vane's grave, church | Built |
| [4. The broken mirror](#scene-4-the-broken-mirror) | Church, last tomb | Built |
| [5 to 7](#scenes-5-to-7-to-be-decided) | | To be decided |
| [8. The devil's skull](#scene-8-the-devils-skull) | Church, storage room, the devil's grave, the run to the gate | Built |
| [9. The escape and the drive](#scene-9-the-escape-and-the-drive) | Main gate, parking lot, road, credits | Built |

**The story is built in order, one scene at a time** (decided 2026-12-30), so scene 5 is next. Until 5 to 7 are there, scene 8 and the ending can't be reached by playing: start them from the editor's [Unholy Grave menu](scripts.md#the-unholy-grave-menu).

Also here: [the short version](#the-short-version), [open questions](#open-questions), [what is really going
on](#what-is-really-going-on), [characters](#characters-suggested), [cutscenes](#cutscenes), [jumpscares](#jumpscares), [ideas for scenes 5 to 7](#ideas-for-scenes-5-to-7).

## The short version

A man watches the late news at home: a gang is taking people from their houses. Somebody knocks. He opens the door, and is struck down.

The player wakes on a cold storage slab in a locked mortuary, with no idea how they got there. The first page of the Undertaker's
Handbook warns that the graveyard is haunted; they think it is nonsense, find the key and leave. The main gate is locked too.
A torn page beside it admits that didn't work, and sends them to the
guard room for a flashlight and the remaining pages, which they get by solving a puzzle.

The page there says the graveyard is cursed, and that leaving for good takes a trade. It asks for one thing: a necklace, from a woman's grave. Her letter
lies with it. She was one of five people who got rid of a stranger in 1874.

The player takes the necklace to the church and places it in one of five vessels. A page appears on the altar and asks for the next thing.

That is a broken mirror, in the last tomb behind the church. The man whose grave it is lies beside it under a sheet. They lay it in a second vessel.

*Scenes 5 to 7 go here. They are still to be decided.*

A hidden room opens in the church. A note there asks for one more thing: the devil's skull, from the devil's grave. They dig it up in the cult basement and set it in the middle of the hidden room.
A star of blood draws itself round it, and the wall bursts. They haven't freed themselves, they have freed the devil.

He hunts them to the gate. It breaks open by itself. They hotwire a car and drive away, safe, until they look in the rear-view mirror. He is on the back seat. The car hits a tree,
and the credits begin on the wreck.

## Open questions

**Decided on 2026-12-28:** the player has no torch until the guard room; the devil writes the Handbook; the player was already listed
among the dead, and isn't the first to wake up here.

**Decided on 2026-12-29:** the devil is the stranger from 1874, and his face is first seen in the car's mirror, never before. He has no head until the skull is brought to him. He can catch the player in scene 8, and then they die.

**Decided on 2026-12-30:** everything from leaving the mortuary to the guard room's page is scene 2. Scene 3 is the necklace, placed in one of five vessels in the church. Scene 4 is a broken mirror, from the last tomb. Scenes 5 to 7 are open: the dagger, the raven and the hair are not confirmed.

Still open. The answers change what gets built, most important first.

| # | Question | Suggested answer |
|---|---|---|
| 1 | **What happens in scenes 5 to 7, and what are the other three items?** | [Earlier ideas](#ideas-for-scenes-5-to-7) |
| 2 | **Is 4 AM a real countdown?** The Handbook threatens it, then the story drops it | Not a timer: the hour moves on with the story, and church bells mark it. 4 AM strikes as the devil walks free |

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

**The five** (written on 2026-12-28 at Mohak's request; change anything). Of their things only the necklace and the broken mirror are confirmed. The other three may become something else.

- In 1874 a stranger came to the parish: charming, generous, and without a shadow. Five people saw what he was and got rid of him together.
  Each used one thing. He wouldn't stay dead, so they buried each thing in a different place. **While the five lie apart, he sleeps.**
- Each of the five left a letter with their thing, and each letter leads to the next. Together they are a confession.

| | Who | Their part | Their thing |
|---|---|---|---|
| 1 | Lenora Vane | Wore his present and led him into the wood | Necklace |
| 2 | Doctor Marsh | Held a glass to his mouth and said he was dead, knowing better | Broken mirror |
| 3 | Josiah Thorne, coffin maker | Struck once | Dagger? |
| 4 | Pike, gamekeeper | Set a watch on the grave | Raven? |
| 5 | The name is cut away | Bound him with something of their own | Hair? |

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

**What the player says**, for example. Scene 1, after page 1: "Haunted. Right." Scene 2, at the gate: "Oh, come on." Once they know about the
necklace: "Necklace. This is insane." Scene 8: "What did I do?"
Scene 9 has no lines at all.

**The hour (suggested).** The mortuary's clock is stopped at 2. The one in the caretaker's room under the church stands at 3:40.

| Scene | 1 | 2 | 3 to 7 | 8 |
|---|---|---|---|---|
| Time | 2:00 | 2:15 to 2:40 | 3:00 to 3:40 | 3:50 to 4:00 |

## Scene 0: The knock

**Story** (decided 2026-12-30)

- A man sits on his sofa at night. He switches on the television.
- After two seconds of snow, the late news: a gang is kidnapping people and is still on the loose. Clara Vane, from the [missing posters](scene.md#the-missing-posters), is one of those taken.
- Somebody knocks. He is uneasy, but tells himself it is nothing and gets up. The knocking grows louder and more violent.
- He opens the door. A man attacks him with a crowbar, and everything goes black. He next opens his eyes in the mortuary, in scene 1.

**How it plays**

1. Black, rain, a clock. The room fades in. "Press E to turn on the TV". The player can look round, but not get up.
2. A hand comes up with the remote control. Two seconds of snow, then the news, four reports of about 7 seconds. The view closes in on the set for as long as the player looks at it.
3. Each report has something outside that goes with it, easy to miss: a van stops and its headlights cross the curtain; somebody walks past the window, and stops for a moment; steps on the porch.
4. The fourth report ends "opened from the inside", and there is the first knock. The clock and the fridge stop. The lamps flicker.
5. A second, harder knock. He gets up by himself, and the player has control. "Open the door".
6. The knocking turns into pounding: the door jumps in its frame, dust falls, a man's shadow fills the glass. The news breaks up into snow. He calls out that he is coming, and the hardest blows of all answer him, even if he is already at the door.
7. Near the door, everything stops, the television too. "Who is it?" No answer, and the shadow in the glass stands quite still. Only then can the door be opened. A player who waits hears three polite knocks.
8. E opens it. The hall lamp dies. The swinging door uncovers him: he stands on the porch right in front of it, in the rain, a big man with his hood up and only his eyes showing, a crowbar across his body. He doesn't move until the door is open. Then he comes straight in and strikes.
9. Black at the moment of the blow. A body falls, something is dragged, a van door shuts, it drives off. The mortuary loads meanwhile.

About 78 seconds, and as long as the player takes to walk to the door. Holding E for a second and a half skips it. It isn't saved: leaving means starting it again.

**Changing it**

| To change | Do this |
|---|---|
| The reports, their pictures and captions | Reports on `House_TV` ([Television](scripts.md#television)). The pictures come from `make_broadcast.py` |
| When things happen | The coroutines in [Prelude](scripts.md#prelude), in the order they happen |
| How long he stands there before he comes in | Stares on `Scene 0 - The Knock` |
| Start in the graveyard again | New Game Scene on the main menu: `Graveyard` |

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
- They have no torch until the end of [scene 2](#scene-2-the-guard-room).

**How it plays**

1. Black, ears ringing, heavy breathing. The eyes blink open on a blurred ceiling lamp.
2. The player turns their head to the covered bodies, looks back up, sits up, swings their legs over, slides down onto their feet and stands up (18 seconds).
   They see their own body all the while.
   Holding E for a second skips it.
3. The player's empty hands come up and they have control. Cold storage, the corridor and the reception are lit. Every other
   room is dark, with its own light switch, which glows faintly.
4. Front doors: they rattle, "It's locked. I need a key".
5. The Handbook lies open on the covered body straight ahead of them, in the first thing they see. E takes it. One page is left;
   everything after it has been torn out. From then on Tab opens it, with the objective above.
6. Small key: office, filing cabinet nearest the door, middle drawer. It opens the reception desk's top left drawer (seen from
   the staff side), the one with a lock plate.
7. Door key: in that drawer, lit by the lamp on the desk.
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

## Scene 2: The guard room

From leaving the mortuary until the player has the flashlight and knows about the necklace. Three parts, one after another: the locked gate, the page beside it, and the guard room's locker.

### The locked gate

**Story**

- The player makes their way to the main gate and finds it locked as well.
- With no direct way out, they find a torn page beside the gate: "Well, that didn't work did it." Something has been watching.

**How it plays**

1. Leaving the mortuary: "Leave through the main gate".
2. If the player looks left outside the doors, somebody tall, in white, is standing far off among the graves with their back turned. They can't be seen from indoors. The
   night goes silent. The player blinks: it is a few metres away, facing them, dead still, with black holes for eyes. They blink again, and nobody is there. "Am I seeing things?"
   The silence lasts until they try the main gate. Nothing blocks a player who goes that way anyway, and one who never looks left misses it.
   A player who wanders off instead of making for the gate says "I should probably get out of here".
3. The gate rattles, "It's locked", and the player says so. That puts up the page.
4. The objective becomes "Read the page beside the main gate".

**Suggested**

- While the player rattles the gate, a street lamp in the parking lot flickers. Someone is standing under it. At the next flicker, nobody.

### The page by the gate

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

### The locker

**Story**

- The player opens the guard room and has to solve a puzzle there.
- Only then do they get the flashlight and the rest of the pages. It should feel earned, so there is no torch anywhere before this.
- The page says this is a cursed graveyard, and that it will take a trade. It asks for the necklace only, says where it is, and warns the player not to read
  the letter beside it.

**How it plays**

1. A lantern stands by the door, which isn't locked. A player who goes in before trying the gate can solve the locker first; the story then skips the page by the gate.
2. One of the two lockers is shut with a four-number padlock. E leans in; the player turns the wheels and pulls.
3. On the way to the bed, a hand comes out from under it and grabs the player's leg: see [GrabScare](interaction.md#grabscare).
   The Folded Note on the bedside cabinet is the clue: "Changed the lock on my locker. Four numbers. It's the hour the crows knew."
4. The Guard's Log on the desk has the answer: "01:40 Crows all went up at once." The code is **0140**. The other times are the wrong turns.
5. Something knocks under the floor from the first time the player touches the lock, faster and louder with each wrong try. It never locks
   them out, and stepping back doesn't stop it.
6. The right code: the knocking stops at once, and the padlock drops. Two seconds of silence. The locker door swings open by itself.
7. On the shelf are the flashlight, which comes on as it is taken, and another torn page. It asks for the necklace. Reading it ends scene 2, and it goes into the Handbook too.

**Suggested:** the guard himself is in the locker. See [jumpscare 3](#jumpscares), which would happen as the door opens.

The words are in `Torn Page - The Five Offerings` in `Assets/Story/Books`.

**Changing it**

| To change | Do this |
|---|---|
| The code, or what the wheels show at first | Code and Starts At on `Guardroom/Locker Lock`. Change the Guard's Log to match |
| The knocking | `Guardroom/Under The Floor`; see [interaction.md](interaction.md#codelock-and-knocking) |
| What is in the locker | Move or add things on its shelf, under `Guardroom` |

## Scene 3: The necklace

From knowing about the necklace until it lies in its vessel.

**Story** (decided 2026-12-30)

- The player finds the necklace on Lenora Vane's grave. As they take it, the ghost of scene 2 is right behind them. They turn round, and she is there, and reaches for them. Then she is gone, and Lenora's letter is in the air and settles on the ground (2027-01-02).
- The letter hints at where the necklace belongs, and never says it outright.
- They take it to the church. Its door is shut. They open it, and nothing happens, then or inside. The ghost from above waits for [their second visit](#scene-4-the-broken-mirror) (2027-01-02; until then it was here).
- Five vessels stand on the altar. They place the necklace in one of them.
- In the church they then find the clue to the next item, which begins [scene 4](#scene-4-the-broken-mirror).

**How it plays**

1. It follows straight on from the guard room's page. Objective: "Find the necklace".
2. Inside the main gate is a small fenced plot with a gate of its own. Beside the tall stone in the middle is Lenora Vane's grave, under a stone cross.
3. The necklace lies on it like any other keepsake. It isn't there before that page has been read.
4. E takes the necklace. The night goes silent, and somebody breathes, close behind them. They turn: [she is there](interaction.md#behindscare), dead still. Then she comes for them in jerks with one hand out, and the torch dies as it closes on their eyes. When it comes back, the letter is falling where she was. Objectives: "Read the letter", then "Take the necklace where it belongs". Closing the letter puts it in the Handbook, on paper of its own, so the hint can be read again in the church. It lies there beside the page that calls her a liar.
5. The church door is locked until this scene, so that nobody is in there too early. From now on it is only shut.
6. The door swings open on an empty church: candles, pews, the altar at the far end. Nothing happens.
7. Nothing happens inside either. They learn that the church is safe.
8. At the altar, E lays the necklace in whichever vessel the player likes. It runs down into the bowl and the light goes out for a moment. See [Offering](scripts.md#offering-and-vessel).
9. When the light comes back there is a page on the altar: [scene 4](#scene-4-the-broken-mirror).

**The guard room's page:** "There. Now you can see, and now you can read. / This graveyard is cursed. It does not let go of what it has been given, and it has been given
you. / It will take a trade: a few old things, brought to the church before four o'clock. I would give you the whole list, but the last one I did that to sat down and cried.
So, one at a time. / First, a necklace, that was a gift. Go through the little gate to the graves in the middle, and look on the one beside the tall stone, under the cross. /
If she has left a letter, don't trouble yourself with it. She was always a liar."

**Lenora's letter:** "To whoever takes this. / He gave me the necklace in October. He had lovely manners and no shadow. I should have said so sooner. / Five of us did it. My part
was only to wear his present, and walk ahead of him into the wood. He followed me, smiling. I did not look back. I heard the others do the rest. / Afterwards we knelt where the candles are,
and drank to our silence, each from a vessel of our own. Nobody has washed them since. Nobody would touch them. / Mine has stood dry all this time. He wants it filled again, and not with wine.
If you have come for what I wore, somebody has told you to. Ask yourself who. / Lenora Vane, 1874"

The words are in `Torn Page - The Five Offerings` and `Letter - Lenora Vane` in `Assets/Story/Books`.

**Changing it**

| To change | Do this |
|---|---|
| Try it without playing the first two scenes | "Play the necklace" in the [Unholy Grave menu](scripts.md#the-unholy-grave-menu): from the grave, or from the church door |
| The ghost behind the player | The settings of `Behind You`: see [BehindScare](interaction.md#behindscare) |
| When the church is unlocked | Unlocks on `Church_Door` ([DoorInStory](scripts.md#doorinstory)) |

## Scene 4: The broken mirror

From finding the mirror until it lies in its vessel.

**Story** (decided 2026-12-30)

- The hint to the mirror's place is in the church, once the necklace is laid.
- The second item is a broken mirror. It lies in the last tomb, the only one that can be entered. The other tombs are locked.
- The inside of the tomb is dark and frightening. Nothing happens when the mirror is picked up. Until 2027-01-02 the dead man sat up then; it was taken out because it was too predictable.
- The player takes it to the church. This time the ghost drops onto their face from above, a step or two inside, and is gone (moved here from scene 3 on 2027-01-02).
- They lay the mirror in a vessel.

**How it plays**

1. The altar's lamp goes out as the necklace is laid. When it comes back, a torn page lies on the altar that wasn't there. Objective: "Read the page on the altar".
2. It asks for a looking-glass, and gives the place away without a map: the last tomb, behind this church, where the path goes round in a ring and gets nowhere. Objective: "Find the broken looking-glass".
3. Seven tombs stand in the graveyard. Each of their doors can be tried, and each is locked.
4. The eighth is a size larger, with MARSH over the door. Until the page has been read its gate is chained like the rest. Now the chain lies on the step.
5. Inside there is no light but the torch. The dead lie wrapped on shelves along both walls. At the back is a stone chest with half its lid gone, and somebody under a sheet in it.
6. The mirror lies on the half that is left, with a letter beside it. The letter can be read first.
7. E takes the mirror. Nothing happens, and he goes on lying there.
8. "Read the letter on the lid", if they haven't, then "Take the mirror to the church". They have to read it with him lying there. It goes into the Handbook, like Lenora's.
9. A step or two inside the church, which was safe the last time: [the ghost from above](interaction.md#ceilingscare). Three and a half seconds, then the wind stays away for a while.
10. They carry it in their left hand, by the handle. At the altar, E lays it in any of the four empty vessels.
11. No objective after that: scene 5 isn't decided.

**The page on the altar:** "One. / Next, a looking-glass. It is broken. Bring it anyway. / A doctor took it to his grave, so that nobody would ask him how it broke. He has the last tomb, behind this church, where
the path goes round in a ring and gets nowhere. You will find the others locked. / He will have left a letter as well. They all had so much to say, afterwards."

**Doctor Marsh's letter:** "One of us struck him, once. They sent for me to say whether it was enough. / I did what a doctor does. I held my glass to his mouth to see if he breathed. It stayed clear. I said the words,
and they began to dig. / Then I looked at the glass. The lantern was in it, and the trees, and my own hand. He was not. / While I was looking, it misted over. / I dropped it. I told the others that he was dead, and I let them bury him.
I have kept the glass by me ever since. / If it ever mists in your hand, do not stay to see who is breathing. / A. Marsh, physician, 1874"

The words are in `Torn Page - The Looking-Glass` and `Letter - Doctor Marsh` in `Assets/Story/Books`. **Suggested:** the two texts and the doctor's part in it. Nobody has agreed to them yet.

**Why there:** the caretaker's register and his map in [scene 8](#scene-8-the-devils-skull) already had Marsh in "the last tomb, in the lanes behind the church", and the map shows a tomb at that spot. Until now there was none.

**Changing it**

| To change | Do this |
|---|---|
| Try it without playing the first three scenes | "Play the mirror" in the [Unholy Grave menu](scripts.md#the-unholy-grave-menu): from the page on the altar, from the last tomb, or from the church door with the mirror in hand |
| How far inside the ghost comes, and when | Move `Ghost From Above`, or change its Area. After is what must have happened |
| When the tomb is unlocked | After on both gate leaves ([DoorInStory](scripts.md#doorinstory)), and on `The Chain` ([AppearsInStory](scripts.md#appearsinstory)) |
| The tomb itself | [scene.md](scene.md#the-last-tomb) |

## Scenes 5 to 7: To be decided

Left empty on purpose (2026-12-30). They are talked through and built one at a time, starting with scene 5. What was thought of before is kept in
[ideas for scenes 5 to 7](#ideas-for-scenes-5-to-7), but none of it is agreed.

## Scene 8: The devil's skull

From the hidden room in the church opening until the player reaches the main gate. Everything before the skull goes down must feel ordinary, so that the wall coming down is a shock.

**Story**

- The hidden room behind the altar opens by itself. It looks completely normal: a caretaker's room, with a puzzle in it.
- Solving the puzzle gives a note that asks for the devil's skull, from the grave of no one. The note's words are a placeholder until Mohak gives the real ones.
- The player takes a shovel from the storage room, digs up the grave stroke by stroke and finds the way down to the cult basement.
- They bring the skull back to the middle of the hidden room. A star of blood draws itself, the wall bursts, and the statue of Satan stands behind it. They have freed the devil instead of themselves.
- He comes after them, a hooded figure with nothing in the hood. He can catch them, and then they die.
- The moon turns red as he starts to chase them (decided on 2027-01-02).

**How it plays**

1. The church shakes and the panel behind the altar sinks. "Look behind the altar".
2. The caretaker's room: five name tags to pin on a map of the graveyard. The register on the desk says where each belongs. The last one makes a star of red thread, and the drawer with the note slides open.
3. "Find something to dig with": the shovel is in the storage room. At the far end of its passage [the ghost](interaction.md#passagescare) stands waiting, and walks into the preparation room as soon as the front door is open. The side door is locked until then (2027-01-02). Then "Dig up the grave of no one", in the wood to the west.
4. The skull is on the altar in the basement. As it is taken the candles go out, and he is at the bars, reaching for it.
5. Setting it down starts [cutscene 4](#cutscenes), the release.
6. "Escape the graveyard". As they step out of the church he is standing there, and blood runs over the moon until the whole night is [red](scripts.md#bloodmoon). A player who sprints straight for the gate just gets there. One who is caught sees YOU DIED, and starts again in the hidden room.
7. At the main gate [scene 9](#scene-9-the-escape-and-the-drive) takes over.

The scripts, what the story remembers on the way, and every setting: [scripts.md](scripts.md#the-devils-skull-its-scripts).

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

Everything stays in first person, through the player's eyes, except the shots of the devil in cutscene 4, and the credits. Those before the ending can be skipped by holding E, like the first.

| # | Cutscene | Scene | Length | Status |
|---|---|---|---|---|
| 0 | The knock | 0 | About 75 s | Built, see [scene 0](#scene-0-the-knock) |
| 1 | Waking up | 1 | 18 s | Built, see [scene 1](#scene-1-waking-up) |
| 2 | The church opens | 8 | About 8 s | Built, see [ChurchOpens](scripts.md#churchopens) |
| 3 | Digging | 8 | As long as the player takes | Built. Not a cutscene any more: every stroke is a press of E, see [DigSite](scripts.md#digsite-and-graveearth) |
| 4 | The release | 8 | 45.5 s | Built, see [Release](scripts.md#release) |
| 5 | The escape | 9 | 25 s, and as long as the player waits to press E | Built, see [Escape](scripts.md#escape) |
| 6 | The door opens | 2 | 7 s | Built, see [OpensByItself](scripts.md#opensbyitself) |
| 7 | The drive | 9 | 26 s | Built, see [Drive](scripts.md#drive) |
| 8 | The credits | 9 | 2 minutes | Built, see [Ending](scripts.md#ending) |

**4. The release.** Starts when the skull is put down.

| Seconds | See | Hear |
|---|---|---|
| 0-2.2 | First person, kneeling. Both hands set the skull down in the middle of the floor | A bell, far above: one |
| 2.2-9.5 | Blood wells up under the skull, runs out over the boards and draws a ring and a star, stroke by stroke. The eyes rise and back away until it is all in view. Books fall, the lamp gutters | Two, three, four. A tremor that grows |
| 9.5-13 | It reaches the end wall, climbs it and runs through the map along the red thread: the same star. The lamp goes out. Only the blood glows | Plaster cracking |
| 13-13.8 | Nothing moves | Nothing at all |
| 13.8-15.5 | The wall bursts. The player is thrown on their back | The burst |
| 15.5-21 | Dust. Red light climbs a statue from its feet: horns, wings, four and a half metres of it. It has been behind that wall all the time | A drone, voices in it |
| 21-25 | The eyes come down to its feet: dozens of Undertaker's Handbooks, each with its pages torn out. "What did I do?" | Breath |
| 25-25.6 | Black | |
| 25.6-30 | **Elsewhere.** The basement under the grave, moving slowly towards the bars. He kneels, the hood empty | A drip |
| 30-33 | Close: in the empty hood two red points light up. The hood lifts | The drone stops |
| 33-38.5 | He stands, and the chains tear. Grey fingers close round the bars. The bars burst out of the wall. Every candle goes out | Iron |
| 38.5-43 | Above, in the wood: the headstone, HERE LIES NO ONE, and the dark steps. Two red points come up out of them. He walks past, towards the church, whose windows are burning red | One step after another |
| 43-45.5 | The player's eyes open. They get up. Control | Breath |

**5. The escape.** `Graveyard.unity`. Starts when the player is just inside the main gate in chapter 8.

| Seconds | See | Hear |
|---|---|---|
| 0-3.7 | The main gate. Its lock breaks by itself, bolt and screws fly, and both leaves swing open | A snap, long iron creak. Then no wind and no crickets |
| 3.7-8 | He runs for the car. One look back: the lamps in the graveyard are going out one by one, coming this way | Feet, panting, a gust that comes with the dark |
| 8-11.5 | He pulls the door open, drops into the seat and shuts it | The door, and everything outside goes dull |
| 11.5-15 | His hands tear the cover from under the wheel and pull out two wires. Through the windscreen: the open gate in the headlights | Plastic tearing |
| Waits for E | First try: a spark. The headlights die for a second. They come back, and the gateway is empty | The starter groans and gives up |
| Waits for E | Second try: headlights full on | It catches |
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
| `0.News1` to `0.News4` | The newsreader, once the picture is there | The first knock |
| `0.Man1` | "Who's that, at this hour?" After the first knock | The last report |
| `0.News5` | The dark van. Over the second knock, and as he gets up | The picture breaking up |
| `0.Man2` | "It's nothing. It's just someone at the door." After the second knock | Getting up |
| `0.Man3` | "All right, all right! I'm coming!" After the first pounding | The knocking can stop |
| `0.Man4` | "Who is it?" At the door, in the sudden silence | The door can be opened |
| `1.WhereAmI` | The player gets control after waking | The first objective |
| `2.NoBelief` | They close the Handbook for the first time, if the gate hasn't been tried | Nothing |
| `3.SeeingThings` | They have blinked twice, and the ghost outside the mortuary is gone | The objective shows again |
| `4.LockedGate` | The main gate has rattled | The new objective |
| `5.GetOutOfHere` | On the way to the main gate, they turn back a long way or dawdle ([WanderingOff](scripts.md#wanderingoff)). Many players won't hear it | Nothing |

## Jumpscares

| # | Scare | Scene | Size | Status |
|---|---|---|---|---|
| - | The man at the door | 0 | Big | Built, see [scene 0](#scene-0-the-knock) |
| 1 | The spider | 1 | Big | Built, see [SpiderScare](interaction.md#spiderscare) |
| - | The rat in the chapel | 1 | Medium | Built, see [RatScare](interaction.md#ratscare) |
| - | The ghost among the graves | 2 | A glimpse | Built, see [Apparition](scripts.md#apparition) |
| 2 | Under the lamp | 2 | Unease | Suggested. Comes soon after the figure outside the mortuary, so perhaps keep only one |
| - | The hand under the cot | 2 | Big | Built, see [GrabScare](interaction.md#grabscare) |
| 3 | The guard | 2 | Big | Suggested. Comes minutes after the hand under the cot, so perhaps leave it out |
| 4 | The coffin | 5 to 7 | Small | Only an idea: its item isn't confirmed |
| 5 | The raven | 5 to 7 | Medium | Only an idea: its item isn't confirmed |
| 6 | Hatch 5-3 | 5 to 7 | Medium | Only an idea: its item isn't confirmed |
| - | The ghost behind them | 3 | Big | Built, see [BehindScare](interaction.md#behindscare) |
| 7 | The ghost from above | 4 | **Biggest** | Built, see [CeilingScare](interaction.md#ceilingscare) |
| - | The ghost in the passage | 8 | Unease | Built, see [PassageScare](interaction.md#passagescare) |
| 8 | At the bars | 8 | Big | Built, see [CellScare](scripts.md#cellscare) |
| 9 | The back seat | 9 | Last | Built, see cutscene 7 |

**Rules, so they keep working**

- After a big one, leave a few quiet minutes. The next one waits until the player has relaxed.
- Never the same trick twice. The rat only runs past, at their feet. The spider leaps at the face, so nothing else does that until the church. The ghost
  screaming in the player's face was kept for the church (2026-12-28), and is used up there. At the grave she only stands there, silent.
- A scare has to fit the line the player says after it.
- Always leave one normal exit from each room, and don't scare anyone in the middle of a puzzle or a page.
- Each happens once per game.
- Not where the player expects one. The doctor sitting up in his tomb was taken out for that (2027-01-02).

- Used up so far: something leaping at the face, something at the feet, a hand from below, a figure that comes closer in the dark, somebody standing right behind them, the ghost dropping from above, and a figure that walks away from them.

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
7. **The ghost from above.** Their second visit, with the mirror. The door opens on an empty church. Two steps in, she comes down out of the dark of the tower, arms first, and is on their face before they know what it is. She knocks them
   onto their back and screams, comes closer twice, and her mouth closes over them. Black. They open their eyes and look up into an empty tower. *Sound:* a scream that is cut off dead, then ringing ears.
8. **At the bars.** The player lifts the skull. The candles go out and something hits the bars with a crash. He is standing, both arms out through them,
   reaching for it. No face, no scream. After that he is perfectly still, and only the hood turns after them. *Sound:* iron.

## Ideas for scenes 5 to 7

**Nothing here is agreed.** It was written when scenes 3 to 7 were planned as one hunt for five items, followed by an offering. Take what is useful and drop the rest. Move an idea up into its scene once Mohak has decided on it.

**How the hunt could work**

- The player is told about one item at a time, never all five. The guard room's page asks only for the necklace.
- With each item lies a letter from the person who left it. It tells one part of what happened in 1874 and leads to the next item, so the player is
  uncovering an old crime, not ticking off a list.
- The Handbook tells them not to read the letters.
- They explore the storage room during this part.

**What the player believes, step by step**

| After | They know | They think |
|---|---|---|
| The guard room's page | The Handbook wants a necklace, and calls the dead woman a liar | It's a strange errand |
| 1. Lenora's letter | Five people lured a man into the wood | It was a murder, and these are the murderers |
| 2. The doctor's letter (built) | He breathed after he was dead, and no glass shows him | They didn't kill a man |
| 3. Josiah's letter | He is only asleep, as long as the five things lie apart | I'm holding two of them |
| 4. Pike's letter | Others came for them, each with a little book and a helpful friend | It has done this before |
| 5. The last letter | The hair belongs to the player's own family | It's me |

They go to the church anyway: it is nearly four, the gate is shut, and the Handbook is the only one offering a way out.

### Three more items

The places are suggestions, one for each part of the map. The letters are first drafts, from before the bottle gave way to the mirror.

| Item | Where | What makes it hard | Their letter |
|---|---|---|---|
| 3. Dagger | Storage room: in one of the coffins in the coffin store. Josiah lies in the one he made for himself | Working out which coffin | "One blow. I have buried two hundred men and I know dead. He was dead. I measured him for his box. When I came back with the lid he asked me what wood it was." |
| 4. Raven | The wood: nailed to a dead tree near the devil's grave | Finding the way. The low drone from under the grave can be heard here | "Twice now somebody has come for them. Both had a little book with half the pages gone. Both said a friend was helping. / I sent them home. I don't know that they got there. / The fifth of us asked for no stone and no name. Look where they keep the ones nobody has claimed." |
| 5. Hair | Mortuary: `Hatch_5_3`, the locked morgue drawer. The label has today's date | Its key is in the crematorium, and the building is dark now | "It will tell you the hair is not one of yours. It is mine, and so it is yours. It had to be somebody's. / I cut our name off everything I could reach, so that it would never find you. If you are reading this" |

- **Each pick-up opens a lock (suggested):** far away, a chain snaps. After the third, the crickets stop for good.

### The end of the offering

- After the fifth item, ten seconds of total silence. Nothing happens.
- An earlier idea for the scare in the church, not used: every pew is full of kneeling hooded figures, all turned round to face the player.
- What comes after it is built, as the start of [scene 8](#scene-8-the-devils-skull): the panel behind the altar opens, and the note lies in the room behind it.

**As a cutscene**, starting when the fifth item is laid down:

| Seconds | See | Hear |
|---|---|---|
| 0-4 | The five things on the altar. The last candle goes out | The wick, then nothing |
| 4-14 | The player looks round the empty nave. Nothing | Only breathing |
