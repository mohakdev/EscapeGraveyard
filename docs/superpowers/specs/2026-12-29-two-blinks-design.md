# Two blinks instead of the breaking neck

Approved 2026-12-29. Replaces the breaking neck in `Scene 2 - Something Moving`.

**Why.** The head turned as one stiff block, tipping it hid the face in the hair, and it was a show to watch from 11 m away: no threat.

**What was agreed**

- The figure stands among the graves with its back to the player. They blink: it is about 4.5 m away, facing them, dead still. They blink again: nobody.
- It never moves on screen. It never screams or comes into the player's face: that is kept for the church.
- The neck crack and the zoom go. One low hit, when it is near.
- The night stays silent until the main gate has been tried.
- "Am I seeing things?" stays as the line.

**Approaches**

- *Two blinks* (chosen): needs no animation, so nothing can look stiff.
- *Peeking round a gravestone*: quieter, and the hands would have to be modelled again.
- *Bending the neck properly*: the most work, and still something far away.

**The builder's calls**

- The near spot is worked out when it happens, from where the player stands: clear ground, face in plain view, never nearer than 4.5 m.
  If there is no such spot, the scare waits until there is.
- The far figure stands on the ground instead of hanging in the air.
- `Shade_Crack` stays in the project for the bone snap that scene 7 still needs.

**Plan**

1. Rewrite `Apparition.cs`.
2. Scene: move `Ghost`, new settings.
3. Check the near spot from everywhere it can start, and play it through with the save put aside.
4. Update `scripts.md`, `story.md`, `scene.md`, `asset-pipeline.md`, `game-plan.md`.
