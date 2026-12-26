# Open grave and lost map: implementation plan

**Goal:** add the open grave and basement, extend and tangle the map, put names on graves.
**Spec:** `docs/superpowers/specs/2026-12-26-open-grave-and-lost-map-design.md`. Run natively in one session.

1. [x] **Models** (`Tools/GraveyardAssets/make_models.py`): `hedges()` (`Hedge_A`, `Hedge_B`, `Hedge_Short`), `ruins()`
   (`Wall_Ruined_A/B`, `Mausoleum`), `basement()` (`Cult_Basement`, `Grave_Open`, `Ground_OpenGrave`, one shared pivot),
   `names()` (`Grave_Names`). Export only the new FBX files. Check: previews; existing FBX files unchanged.
2. [x] **Grave and basement in the scene:** pivot (-10.8, 0, -11.2); move the graves in the way with their keepsakes;
   lights, marks, belongings. Check: a real `CharacterController` walks path -> ritual room -> back out.
3. [x] **Map:** ground, outer fence, gaps in the old fence, paths, hedges, walls, tombs, wood, graves; then `Boundary`,
   `Wind Grass`, `Ground Mist`, pines, crow perches. Check: flood fill with the player capsule reaches every lane, the
   gate, church, mortuary and grave; nothing overlaps; no way out past the fence.
4. [x] **Names** on headstones. Check: each sits on its stone's face and is readable by flashlight.
5. [x] **Finish:** captures from player height, frame cost before and after, clean console, `docs/` updated.

**Review focus:** head hitting the grave lintel; getting stuck in a hedge corner; a pocket nobody can leave; falling
through a ground seam; moonlight leaking into the basement.
