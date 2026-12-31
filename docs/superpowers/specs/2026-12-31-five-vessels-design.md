# Five vessels instead of five chalices

Approved 2026-12-31. Replaces the five gold cups on the church altar.

**Why.** They should look like containers for offerings, not drinking cups, and have room for whatever the last three items turn out to be.

**What was agreed**

- Five heavy, hand-beaten bowls on low feet, about 28 cm wide and 14 cm high, in the game's own tarnished gold and dark iron, with a dried stain at the bottom. Rim, bands and foot differ.
- The same five spots. The page on the altar moves back.
- The necklace lies heaped in the bowl with its red drop over the rim. The mirror leans against the inside.
- The hand's movement fits the lower rim. Any empty vessel still takes any item.
- Lenora's letter: "each from a vessel of our own".
- Chalice becomes vessel in code, scene and docs. Saved games keep working.

**Approaches**

- *Wide, low bowls* (chosen): the player sees each item lying in there, and almost anything fits. Less grand from the door.
- *Tall urns*: creepier, but the items disappear inside.
- *Pots on three feet*: in between, but more witchcraft than church.

**The builder's calls**

- The row stands 2.5 cm further back, or the bowls would touch the altar's front edge.
- The hand leans the mirror against the rim as it lets go, so that it doesn't jump into place.
- Old saves are translated as they are read, in `Story.Read`.

**Plan**

1. `scene3_things.py`: `vessels()`, and the necklace for them.
2. `Vessel.cs`, `Offering.cs`, `Story.cs`, the editor menus.
3. Scene: `Five Vessels`, both items, the page. Remove the old model.
4. Play both offerings, and load a save from before.
5. Docs and `GUIDE.md`.
