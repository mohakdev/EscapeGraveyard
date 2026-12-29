# The ending: the escape, the drive and the credits

Approved 2026-12-29, to be built in one go. Changed the same day, before building: Ashutosh Kumar is named before Mohak Jain. Status: built. What was made in the end is in
[story.md](../../story.md#scene-9-the-escape-and-the-drive) and [scripts.md](../../scripts.md#the-endings-scripts).

**Why.** The game should finish on a shock, and the credits should go on telling the story. The model is
GTA 6: the crash, the camera pulls back from the car, and the credits start on that same shot, names and short scenes taking turns.

**What it says underneath.** The player wanted to get out. So did he. The Handbook has said "we" since the first page, and the back seat is what it
meant: he needed somebody to drive him out of the gate.

## What Mohak decided

- The last objective is to escape the graveyard. The main gate opens, and from there it is one cutscene. The only thing the player does is press E to
  hotwire the car.
- Run out, get in a car nearby, hotwire it, drive. Just when it feels safe, the eyes go to the mirror: the devil is on the back seat. Control is lost at
  once, and the car crashes.
- Straight from the crash, the camera pulls back to a cinematic view of the car, and the credits begin on it.
- The order: **A Radiant Games Production**, **Creative Director** Prasiddhi Raj, the newspaper with the main character dead, **Game Designer**
  Ashutosh Kumar, his grave, **Lead Programmer** Mohak Jain, then a roll for the borrowed sounds and assets. Nobody else to name for now.
- The devil is **the stranger from 1874**: a rotted burial suit and a smile that is too wide.
- The main character stays **unknown**, in the paper and on the headstone.
- The music is **"Abide with Me"**, first on the car radio and then over the credits.
- The same art style as everything else, but super detailed, and very cinematic.

## Shot by shot

Seconds are starting points. Shots marked * hold something Mohak hasn't asked for; see [Additions](#additions).

### Part 1: the escape. `Graveyard.unity`, about 20 seconds and the hotwiring

First person throughout.

| # | Seconds | See | Hear |
|---|---|---|---|
| 1 | 4 | The player comes up to the main gate. The lock breaks by itself, and both leaves swing open | Chain, long iron creak. Then no wind and no crickets |
| 2* | 5 | He runs. A car stands right outside, facing the gate, its headlights dying. One look back: the lamps in the graveyard are going out one by one, coming this way | Feet, panting |
| 3 | 4 | He pulls the door open, drops into the seat and shuts it | The door, and everything outside goes dull |
| 4* | player | His hands tear the cover from under the wheel and pull out two wires. "Press E to hotwire the car", three times. Through the windscreen: the open gate in the headlights, 13 m away, the church behind it | See below |
| 5 | 5 | Backwards, fast, jolting over the low kerb between the rows of cars. The gate shrinks in the headlights until the fog takes it. He spins the wheel. Cut in the middle of the turn | Engine, tyres, the jolt |

**Shot 4, press by press.** The view goes down to the wires for each try and up to the gate after it.

| E | What happens |
|---|---|
| First | A spark. The starter groans and gives up. The headlights die for a second. They come back: the gateway is empty |
| Second | Longer, and dark for longer. In the dark the car sinks a little on its springs, and a seat creaks behind us. The lights come back: the gateway is still empty |
| Third | It catches. Headlights full on |

Between tries it waits for the player, however long they take. Nothing can go wrong. The hint after a failure is "Press E to try again".

### Part 2: the drive. `Ending.unity`, about 26 seconds

First person, right-hand drive, on the left of the road.

| # | Seconds | See | Hear |
|---|---|---|---|
| 6 | 6 | A forest road, fog flying through the headlights, both hands tight on the wheel. **First look in the mirror:** a street lamp goes by and its light crosses an empty back seat | Engine flat out, panting |
| 7 | 15 | The fog thins. The first grey light shows above the trees. His hands loosen and he slows down. He turns on the radio | Breath settling. Hiss, then the hymn on a thin organ |
| 8 | 2.5 | The radio slides into static and dies. **Second look:** the view narrows on the mirror. A dark seat. The next lamp goes by, its light crosses the seat, and he is sitting there, upright, smiling | Nothing at all for one full second |
| 9 | 2 | The wheel goes. The headlights swing across the trees and stop on a dead one. Black | A gasp, tyres, the crash, cut off dead |

- **He is on screen for about a second and a half,** and never moves. Any longer, and he can be studied.
- The first look teaches the player what an empty back seat looks like when a lamp goes by. Without it the second look can't frighten.
- No screaming face: that is kept for the church. The fright here is that he is calm.

### Part 3: the credits. `Ending.unity`, about 2 minutes

Seen from outside, with black bars above and below. Cuts land on the bars of the hymn (69 beats a minute, so a bar lasts 3.5 seconds).

| # | Bars | See | On screen |
|---|---|---|---|
| 10 | 4 | Half a second of black. Then out through the broken windscreen and up, in one move: the car round the tree, steam, one headlight flickering, the indicator still blinking, his arm hanging from the window, the back door wide open. First light | **A Radiant Games Production** |
| 11* | 3 | Low, behind the open back door. One line of footprints leads from it down the wet road into the fog | Creative Director<br>**Prasiddhi Raj** |
| 12* | 4 | The evening paper lands on the mortuary's reception desk. The camera moves in on the front page, then up to the last missing poster, stamped FOUND | |
| 13* | 3 | Cold storage. The lamp he woke up under, the same slab, a sheet, and a toe tag with no name | Game Designer<br>**Ashutosh Kumar** |
| 14* | 4 | A grey, wet morning. Fresh earth, a plain headstone with a date and no name, a crow. The camera leaves it behind: one grave among all the others | |
| 15* | 3 | The main gate from the road, wide open. The stranger stands inside with his back to us and puts on his hat. The gate swings shut by itself, with him behind it | Lead Programmer<br>**Mohak Jain** |
| 16 | 11 | Black | The roll: everything borrowed |
| 17 | end | Black | **Unholy Grave** |

- **Sound:** the indicator starts first, alone. The hymn comes in on its beat: organ for the first verse, piano and strings joining for the second. The
  indicator stops on the last chord.
- After shot 17 the game goes back to the main menu.

### The words

**The paper.** *The Parish Evening News*, late edition, with the player's real date.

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

Smaller, beside it: *Cemetery gates found open. Lock broken from the inside.* The headline and the line under it must be readable in the time the shot
gives; the rest rewards anyone who pauses. All of it follows the Mortuary Register: "One man, no papers. Drawer 4" and "I counted them twice tonight."

**The toe tag:** Name, left blank. Drawer 4. Today's date. **The headstone:** today's date, nothing else.

## Additions

Not asked for, and each can go without breaking the rest.

| Shot | Addition | Why |
|---|---|---|
| 2 | The car with the dying headlights already stands in the car park. From chapter 8 on it is right outside the gate, facing it | It is the only car there with a battery that works, it is a light to run towards, and somebody has put it there for us |
| 4 | The car sinks and a seat creaks on the second try | That is him getting in. Everybody is watching the gate |
| 11 | Footprints from the back door | He walked away from it |
| 12 | FOUND across the last missing poster | It has hung there with a question mark and today's date since the first scene. This answers it |
| 13 | The slab | The names need a picture behind them. It ends where the game began |
| 15 | The stranger at the gate | A last glimpse. He never looks at us, and shuts us out |

## Look

- **The stranger.** Tall and thin, in the black frock coat, waistcoat and high collar he was buried in, brown with earth. Skin dried onto the bone, hair still
  neatly parted, eyes sunk deep with a point of light in each. The undertaker sewed his mouth shut, and the stitches have torn at the corners of the smile.
  A slit in the waistcoat where the dagger went in. He has lovely manners: in the car his hat is off, on his knees. **He casts no shadow**, as Lenora wrote.
- **The car.** The rusty blue sedan that already has the dying headlights, built again in far more detail and with everything inside: dashboard with lit dials,
  radio, wheel, pedals, wires, seats with split seams, door cards, roof lining, a real mirror. A small wooden cross hangs from the mirror and swings with the
  car. When he is there it hangs dead still. A second, wrecked version for part 3.
- **The hands** are the player's own: same skin, same sleeves.
- **Light carries the time:** night, first light at the crash, lamplight for the paper and the slab, a grey wet morning at the grave, dusk at the gate.
- **Camera:** shallow focus, slow steady moves, one clear subject in each shot, and room left empty for the lettering.
- **Lettering:** IM Fell English in the cream of the Instagram posts. The part is small, the name large under it, in the empty part of the picture. It soaks in like ink
  into paper, holds, and fades.
- **"Super detailed" stays low-poly.** More real shapes, wear and texture, not smoother or more realistic ones, or the ending would look like another game.

## Approaches

1. **Played live by the game's own cutscene code** (chosen). Like `WakeUpScene`: camera places, times and sounds set in the Inspector. It looks exactly like the
   rest of the game, sharp at any resolution, shows the player's own date and reacts to E. Costs a little more code, because there are many shots. A slider in
   the Inspector shows any moment without playing up to it.
2. *Unity's Timeline package.* Made for long cutscenes and good for editing by eye, but it is a new package and a second way of doing what the game already does five
   times. The mirror, the hotwiring and the date would need code anyway.
3. *A video made beforehand.* Could look richer, but it can't show today's date or wait for E, adds hundreds of megabytes, and would look different from the
   game right before it.

Mohak left the how open, so this was the builder's choice, approved with the rest.

## How

**Two Unity scenes.** Part 1 stays in `Graveyard.unity`. Parts 2 and 3 are a new `Ending.unity`, as [story.md](../../story.md) already planned, added to the build after `Graveyard`.
It loads while the player is hotwiring, and takes over in the dark of the cut after shot 5, with the engine carrying on across it.

**Changes in `Graveyard.unity`, all from chapter 8 on.** Until then nothing looks different.

- The sedan with the dying headlights at (6.5, 39.6) makes way for the detailed one at about (1.4, 39.5), facing the gate.
- The sedan parked at (1.3, 45.2) goes, so there is a clear way to reverse. The two wrecks across the way out are on the verge.
- `AppearsInStory` learns the opposite as well: things that are there *until* a chapter.
- Chapter 8's objective "Get out" becomes "Escape the graveyard".

**Code**

| Script | Job |
|---|---|
| `Escape` | Part 1. Starts when chapter 8 has begun and the player is just inside the main gate |
| `GetawayCar` | The car's moving parts for both scenes: doors, wheel, needles, lights, springs, hanging cross |
| `RearMirror` | A true reflection: a second camera, drawn only while the mirror is in view |
| `Drive` | Part 2: the road, the hands, both looks, the crash |
| `Ending` | Part 3: the list of shots, each with its camera move, lens, focus, light, set and title |
| `CreditTitle`, `CreditRoll` | The lettering and the roll |

- `Player/Interact` does everything, so a gamepad works too.
- **The road** is a few 20 m pieces laid out ahead of the car and taken up behind it. The fog hides both ends.
- **Each set** in part 3 is only as big as its shot needs, stands far from the others in `Ending.unity`, and is switched on for its own shot, with its own light and fog.
- **Pausing** works in both scenes. The Pause Menu becomes a prefab, so both use the same one.
- **Saving:** nothing is saved from the gate on. Continue puts the player back where they last saved, so the ending can be seen again.

**Models and textures,** from the scripts in `Tools/GraveyardAssets`, like all the others: `Car_Getaway` and its wreck, `Stranger` (sitting, and standing with his hat), hands on the wheel
and on the wires, road pieces, the split tree, `Newspaper` (made like the missing posters, its photograph taken of the real wreck), `Toe_Tag`, footprints. Reused: pines, street lamp, slab, sheeted
body, reception desk, headstones, grave mound, crow, gate, the loose page.

**Sound.** Engine, glass, metal and indicator are real recordings from the Sonniss bundles already on Mohak's Mac. What is missing (starter motor, tyres) comes from CC0 libraries, as before.

**Music.** "Abide with Me": words by Henry Francis Lyte, tune "Eventide" by William Henry Monk, 1861, both long out of copyright. A new script plays it on real recorded instruments from
VSCO 2 Community Edition (CC0): organ, upright piano, cello, viola and violins. One version for the credits, and one squeezed through a small car speaker.

**The roll** is built from `Assets/Audio/CREDITS.txt`: the sound libraries and Freesound authors, ElevenLabs for the player's voice, the hymn and its instruments, IM Fell English by Igino
Marini, 10 Skyboxes Pack: Day - Night by Wello Soft, and Unity and Blender.

**The main menu** still says "Escape Graveyard" and names only Mohak. Its title becomes "Unholy Grave", and its credits page gets the same three names and the same list.

**To try it without playing the whole game:** an "Unholy Grave" menu in the editor plays the ending from the gate, from the drive, or from the credits.

## Rules it has to keep

- Nothing in scenes 1 to 5 changes, in looks or in play.
- No spoken lines, no gore, no scream in the face.
- Nothing is explained. The words above are all the explaining there is.
- Runs at 60 frames a second at 1080p on High on Mohak's Mac, and works on Low.
- Reads properly at 16:9, 16:10 and ultrawide.

## Not part of this

Scenes 5 to 8, which still have to lead up to it. A chase that can be lost. The name of the built game, which Unity still calls EscapeGraveyard: changing it moves the save file.

## Order of building

1. The stranger and the car, because everything else is built round them.
2. Part 1, to the cut.
3. Part 2, to the black.
4. Part 3, shot by shot.
5. The hymn and the sounds, then every cut set to them.
6. The main menu, the editor menu, the docs, and a full run from the gate to the menu.

**Checks.** Pictures of every shot at its start, middle and end. Full runs in Play mode with E pressed at once, late, and held; paused in every part; at each quality level. No
errors in the Console.

## Left to the builder

Exact times, distances and lens widths. How many triangles. How bright. The parts of the hymn for each instrument, as long as it stays slow and plain.
