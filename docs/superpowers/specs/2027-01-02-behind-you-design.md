# The ghost behind you, and the church scare moved

Approved 2027-01-02. Changed later that day, see the end: she no longer only stands there.

**Why.** Taking the necklace should cost something, and Lenora's letter should feel as if it came from her. The church should be safe the first time, so that the second time isn't.

**What was agreed**

- Taking the necklace: the night goes silent, and somebody breathes once, close behind the player.
- She waits behind them wherever they go, and after a reload, until they turn round. She is never seen appearing.
- They turn, and the ghost of scene 2 is right there, dead still, for half a second, with one sharp sound. She doesn't scream or leap: that stays the church's.
- The torch dies. When it comes back she is gone, and Lenora's letter is in the air where her face was. It falls, swaying like paper, and settles on clear ground within reach.
- The letter is no longer on the grave beforehand. The objective is empty until she is gone, then "Read the letter".
- The ghost from above waits until the player carries the broken mirror. The visit with the necklace is quiet. Nothing else about it changes.
- Older saves that have the letter skip the first scare; those that have had the second don't get it again.

**Approaches**

- *She stands still at the grave, and leaps in the church* (chosen): two different frights, and the second tops the first.
- *She leaps both times*: louder, but the church becomes a repeat.
- *A new mode of `Apparition`*: that one is built round being seen far off and blinking. A script of its own is simpler than both in one.

**The builder's calls**

- She doesn't really stand there while she waits. Once the player has turned about 105 degrees she is put just outside the edge of their view, on clear ground, and their turn is carried on to her.
- Her face is 50 cm away, not the 70 first talked about: at 70 it didn't fill the view.
- The torch comes back on even if it was off, or the letter could not be found in the dark.
- Where the letter fell isn't saved. After a reload before it is read, it lies on the grave, where it used to.
- The fall is worked out in code, not by a Rigidbody: paper needs air, and it must always land where it can be reached.

**Plan**

1. `BehindScare.cs`; After on `CeilingScare`.
2. `Grave_Breath` and `Grave_Hit` in `mix_sounds.py`, from sounds already in the game.
3. Scene: `Scene 3 - Lenora Vane/Behind You`, the objectives, After on `Ghost From Above`.
4. The Unholy Grave menu's lists, and the mirror's start at the church door.
5. Play it: turning both ways, walking off first, with the torch off, a reload before and after, and both visits to the church.
6. Docs and `GUIDE.md`.

**Changed on 2027-01-02: she reaches for them**

Seen in the game with the new model, she was too still. Asked for: she should at least try to reach the player before she disappears, without becoming a copy of the church.

- She starts further off (1.25 m, not 0.5), or there would be no room to come nearer and the arm would be out of view.
- The first 0.4 seconds are as before, dead still. Then three jerks, each with a crack, and one hand coming up; then a snatch. 1.26 seconds in all.
- What keeps it apart from the church: her mouth is shut, her face stops at 73 cm, and it ends with a hand and not with a face.
- The letter starts to fall from where her hand was. Everything after that is unchanged.
