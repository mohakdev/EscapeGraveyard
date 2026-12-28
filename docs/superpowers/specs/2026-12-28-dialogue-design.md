# Spoken lines and the figure outside the mortuary

Approved 2026-12-28.

**Why.** The player's voice carries the first two scenes. The third line also has a job: a player who steps out of the mortuary and
drifts left should be frightened back onto the path to the main gate.

**What was agreed**

| Clip | When | What waits for it |
|---|---|---|
| 1 WhereAmI | The player gets control after waking | The first objective |
| 2 NoBelief | They first close the Handbook | "Press Tab to read the Handbook again" |
| 3 SeeingThings | They look left just outside the mortuary: a tall, faceless hooded figure glides between the graves, stops, and is gone | The view swings back to the path, and the objective shows again |
| 4 LockedGate | After the main gate rattles | The writing in the Handbook, and the new objective |

- Each clip plays once per save. Breathing is quieter under the voice. No subtitles.
- The figure only appears just outside the doors, because the right way to the gate also turns left, 16 m further on.
- Nothing blocks a player who wanders off anyway. One who never looks left misses the figure and clip 3.

**Approaches**

- *Hooded figure* (chosen): matches the devil in the story, hides his face until the mirror, and later scenes need it too.
- *Zombie*: needs a new body and a walk animation, and the story has none.

**How**

- `Dialogue` plays a line by number and says whether someone is talking. `ObjectiveLine` and `Handbook` wait for it, `PlayerFear` breathes quieter.
- `Apparition` runs the scare. It vanishes while the player blinks, using scene 1's eyelids.
- `Hooded_Figure.fbx` and `Shade_Pass.wav` come from the generator scripts. The robe is pale: a dark one could not be seen at night.

## Changed later the same day: the scare

Built and turned down, in order: the gliding figure (frightened nobody), a ghost screaming in the player's face (doesn't fit "Am I seeing
things?", and is kept for the church), and a 12 second scene in which a gravestone turned its head (too long). Chosen by Mohak: **look left, see a
figure, blink, it is gone.** The hooded robe wasn't frightening enough either, so the figure became a ghost with a face, lit only by the moon. How it works now: [Apparition](../../scripts.md#apparition).
