# Doors and gates opened by hand

Approved 2026-12-28.

**Why.** Leaving the mortuary should feel like something the player does, not a cutscene. The key moved by itself and the doors
swung open on their own, with no hands in view. Gates and the other building doors were scenery.

**What was agreed**

- Press E, like every other interactable.
- Using the key: the left hand brings it to the lock, pushes it in and turns it. The doors stay shut.
- A second E puts the hand on a leaf, and it moves only once touched. E again shuts it. Leaves work separately.
- Pushed with a palm when it swings away, gripped and pulled when it swings towards the player.
- Both gates, the church door and the guard room door work the same way, starting as ajar as they were.
- The player is held still only while using the key.
- Drawers, cupboards and morgue trays are unchanged. The main gate has no lock for now.

**Approaches**

- *Press E with a reaching hand* (chosen): matches the rest of the game.
- *Hold E and drag with the mouse*: allows peeking, but works unlike everything else and needs more tuning.

**How**

- `FirstPerson_Reach.fbx`: the left hand in three poses and a separate sleeve, because the arm model has no finger joints.
- `ReachingHand` shows a pose, takes it to a moving spot and back. `HandDoor` extends `Openable`. `KeyDoor` only does the lock.
- Doors are placed shut in the scene; `Openable` gets Starts Ajar.

**Checks, in Play mode:** locked, unlock, push and pull each leaf from both sides; reverse a door halfway; stand in its way;
walk off while reaching; nothing solid in the path of each swing.
