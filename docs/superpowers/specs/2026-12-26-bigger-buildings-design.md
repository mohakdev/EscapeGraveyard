# Bigger mortuary and guard room: design (approved 2026-12-26)

**Intent:** both buildings felt too small; make them places to explore. Mortuary gets several rooms.

**Approaches:** rebuild the models in `make_models.py` (picked: doors, bricks and furniture stay life-size)
vs scaling the existing meshes (stretches everything, adds no rooms).

**Mortuary:** 9.6 x 8 m -> about 18 x 13 m. Gabled front and double doors stay on the path line (x = 20); a long wing
runs towards the church. Entrance hall, office/records and viewing chapel in front; corridor; cold storage, autopsy and
coffin store behind. Each room has its own furniture and flickering light; doorways are open and easy to walk through.

**Guard room:** 4.6 x 4.6 m -> about 7.8 x 5.8 m, one room. Clear of gate path, cross path, fence and graves.

**Scene:** remove the 8 graves and 1 dead tree under the mortuary, move their keepsakes to nearby graves, shorten the path.
**Non-goals:** gameplay code, moving other graves, opening-door logic.
**Checks:** preview renders, player-sized clearance through every doorway, no overlaps with paths/graves/fence, clean console.
