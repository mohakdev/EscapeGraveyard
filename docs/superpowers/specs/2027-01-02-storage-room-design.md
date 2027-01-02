# The storage room (was: burial store)

Agreed with Mohak on 2027-01-02.

**Why:** the burial store is the only building made from a supplied model. Next to the mortuary and the church it looks wrong: bare boxes and cylinders, one stain
repeated on every wall, far too dark, and skeletons made of sticks that look funny instead of frightening.

**Goal:** it looks as if the same people built it as the mortuary and the church, and being inside it is unpleasant.

## Decided by Mohak
- Rebuild all of it.
- Realistic skeletons. **No covered bodies.**
- It is called the **Storage Room** from now on, wherever the player can read it.
- Everything else as proposed (below).

## The building
- Same footprint, rooms, doorways and position, so that the shovel, the two cupboards, the chest, the Burial Book and the fog box keep working.
- Brick, with rotten plaster inside; sagging beams; barred windows; worn floors; a sign; doors; oil lamps with pools of light.

| Room | What is in it |
|---|---|
| Passage | At its far end, where the old skeleton was: one hung up by the wrists in chains |
| Tool store | Worn spades, picks, ropes, lowering straps, one empty hook. Somebody sat down in the corner and never got up |
| Earth store | Heaped grave soil, a real wheelbarrow, rotten sacks. A hand of bone reaches out of one heap |
| Coffin store | Coffins stacked and leaning, a child's among them. One is open: who lies in it was alive when it was shut, and the lid is clawed from inside |
| Preparation room | ~~A stained slab with a skeleton strapped to it, embalming tools, jars, a drain, candles~~ Changed, see below |

## The preparation room, second version
Mohak, after seeing the first: it looks way too much like the mortuary; change it, but don't make it look like the other rooms of the storage room either. Agreed the same day:

- It is a **boiling room**, from before there was a mortuary. That also explains why everybody here is a skeleton.
- Black tarred boards, a worn brick floor, and firelight instead of a lamp.
- A brick hearth with a copper cauldron and a chimney on the roof. The same skeleton, strapped to a blood-dark timber table.
- White plaster death masks on the back wall, eyes shut. Mohak sees them before they go into the game.
- Irons, ladles and knives over a rough bench; dried herbs hang from the beams. The chest, the Burial Book and the doorway stay.
- "HE IS BELOW" was to move to the passage, but couldn't be read on any plaster there. It is in white lime on the black boards by the door instead.

## Limits
- No new jumpscare: those follow the story plan.
- No loose skulls lying about to be mistaken for the devil's: every skull here belongs to a skeleton.
- Thorne's coffin and dagger (scene 5) are only an idea, so nothing here decides them; the coffin store leaves room for it.

## Approaches
| | | |
|---|---|---|
| **Rebuild with the project's own generator** | Most work, and it matches, because it uses the same helpers, textures and sculpting as the other buildings | **Picked** |
| New textures on the supplied model | Quick, but the shapes stay boxes | |
| Bought or generated models | Detailed, but in yet another style | |

## How
1. `skeleton.py`: one anatomically right skeleton, sculpted bone by bone, painted, and baked into one picture as the ghost is. Posed five times.
2. `storage_room.py`: the building and its things.
3. Scene: swap the model, doors that open, lamps, marks. Rename what the player reads: sign, caretaker's register, torn page, objective, map.
4. Check in play: walk every room, open everything, take the shovel, frame time against before.
5. Docs.
