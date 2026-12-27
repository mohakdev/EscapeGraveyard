# Story and cutscenes

The story as told by Mohak, scene by scene. This is the working document: add new scenes here first, then build them.

| Scene | Where | Status |
|---|---|---|
| [1. Waking up](#scene-1-waking-up) | Mortuary | Built. Hint text and voices still to come |

## Scene 1: Waking up

**Story**

- The player opens their eyes and wakes up on the empty slab in cold storage, with no memory of how they got there.
- The mortuary's front door is locked.
- The key is hidden in a cabinet in the office, the room with the bookcase.
- The Undertaker's Handbook gives the hint.
- The player uses the key on the front door and leaves.

**How it plays**

1. Black, ears ringing, heavy breathing. The eyes blink open on a blurred ceiling lamp.
2. The player turns their head to the covered bodies, looks back up, sits up, swings their legs over and stands (17 seconds).
   Holding E for a second skips it.
3. The torch comes up and the player has control.
4. Front doors: they rattle, "It's locked. I need a key".
5. Key: office, filing cabinet nearest the door, middle drawer.
6. Using the key: the player puts it in the keyhole and turns it, the bolt falls, and both doors swing open for good.

**Still to come**

- **Hint text** for the Undertaker's Handbook, on the coffin store workbench. It opens to blank pages for now. Type the hint into
  `Assets/Story/Books/Undertaker's Handbook.asset`.
- **Voices.** Hook the waking lines into On Started on `Scene 1 - Waking Up`; On Finished runs when the player gets control.

The Handbook's old placeholder text, in case any of it is wanted: "On the care of coffins. Timber must be dry. Handles are to be
tested with the full weight before the day. Lids are fixed with six screws. Never fewer." / "In this parish it has long been the
custom to use twelve. The reason is not recorded."

**Changing it**

| To change | Do this |
|---|---|
| Skip the waking while testing | Untick Play On Start on `Scene 1 - Waking Up` |
| What the player looks at | Move or turn the numbered objects under `Scene 1 - Waking Up` |
| Timing, blinks | Looks and Open on the same object; see [scripts.md](scripts.md#wakeupscene) |
| Where the key is | Drag `Mortuary Key` onto another drawer in the Hierarchy |
| What happens as the doors open | On Opened on `Mortuary/Front Doors` |
