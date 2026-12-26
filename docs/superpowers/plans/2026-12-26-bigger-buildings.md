# Bigger mortuary and guard room: plan

**Goal:** rebuild both buildings at 2-3x floor area, mortuary with six rooms and a corridor.
**Spec:** `docs/superpowers/specs/2026-12-26-bigger-buildings-design.md`

1. **Models** (`Tools/GraveyardAssets/make_models.py`: `mortuary()`, `guardroom()`). Object names stay `Mortuary_Body`,
   `Mortuary_Door_L/R`, `Guardroom_Body`, `Guardroom_Door`. Mortuary pivot stays on the door line, back wall unchanged.
   Export only `Mortuary.fbx` and `Guardroom.fbx`. Check: preview renders of outside, plan and rooms.
2. **Scene** (`Graveyard.unity`): remove 8 graves + tree + 3 path pieces, move 5 keepsakes, reposition props, one
   flickering light per room, clear grass from the new floors.
3. **Checks:** player-sized capsule passes from path to every room; no overlaps with paths, graves, fence or church;
   in-engine captures; clean console.
