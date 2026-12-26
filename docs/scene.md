# The Graveyard scene

`Assets/Scenes/Graveyard.unity`. One unit is one metre. The yard spans -58 to 26 on X and -78 to 26 on Z,
with the main gate at +Z and the parking lot beyond it. The church stands in the original yard (X above -26, Z above
-46); the rest is the [lost part of the map](#the-lost-part-of-the-map) to the west and back.

## Top-level objects

| Object | Contents |
|---|---|
| Player | `CharacterController`, first-person controller, camera, flashlight |
| Paths, Ground, Fences, Graves, Trees, Pines | Placed models. Ground tile names must start with `Ground` for grass to grow |
| Church | The church, its furniture, the crypt, their lights, and `Marks` |
| Cult Basement | The open grave and everything under it |
| Ruined Walls | Broken walls and pillars that block the view |
| Mortuary, Guardroom | Buildings with their props and lights |
| Parking Lot | Lot, cars, street lamps and failing headlights |
| Keepsakes | Small objects left on graves |
| Crows | 14 crows, and `Perches` with their landing spots |
| Lighting | Moon, main church lights, post-processing |
| Atmosphere | Wind, grass, ground mist |
| Boundary | Six invisible walls round the play area |

The scene uses exponential squared fog (density 0.045) and the `HorrorSky` skybox.

## Church and crypt

| Object | What it is |
|---|---|
| `Church` | Building, front door and `Church_SecretDoor` |
| `Church_Props` | Pews, altar, candles, skulls, upside-down cross |
| `Church_Crypt` | Stair house behind the church, stairs, and the hidden room |
| `Altar Glow`, `Stair Candles`, `Crypt Candles`, `Idol Glow` | Lights |
| `Marks` | Blood, writing and scratches; see [Marks](#marks) |

**Getting in:** the panel is in the back wall, behind the altar. "HE IS BELOW" is painted beside it and a blood smear
runs under it. Look at it and press E.

The crypt is 9 x 11 m, about 4.4 m under the back yard (Z -31.7 to -42.7). It holds a ring of hooded figures round a
floor sigil, walls of skulls, a hanging cage, an altar and a horned idol.

- `Church`, `Church_Props` and `Church_Crypt` share one position, (0, 0, -15.3). Move them together.
- The stairs go through a hole in `Ground_ChurchCrypt`, one 20 x 10 m tile that replaces two normal ones. It must move
  with the church too.
- One crypt aisle is blocked by the cage. The other is the way round, so keep it clear.

## Open grave and cult basement

In the middle of the wood, at X -49.2, Z -28.8, far from the other buildings. You walk in from the south, and the back of
its headstone faces the path to the north. No key or prompt: walk down the steps.

```
 steps down (this plan has south at the top)
   |
   +--"HE HEARS YOU"--+ lantern
                      |
             [cell]===|    === iron bars
                      |--shelves
                      +--papers, red thread--+
                                             |
                              [ ritual room  ]===[hollow]
                              [ sigil, altar ]   hooded figure
```

- To move it, move the `Cult Basement` object, which carries the lights, marks, belongings and sound, and give
  `Ground/Ground_OpenGrave` the same position and rotation. That tile is the 10 x 10 m ground with the hole in it, so it
  must land exactly on the 10 m ground grid, in place of a `Ground_Flat` tile.
- The floor is 4.2 m down. Passages are 1.3 m wide and 2.15 m high, so keep anything solid out of them.
- It is not joined to the church crypt.
- Lights: `Passage Lantern`, `Shelf Candles`, `Ritual Candles`, and `Hollow Glow`, which sits behind the figure so it
  stays a silhouette. All but the shelf candles cast shadows.
- `Drone` loops `Cult_Drone` and fades out at 17 m. That is far enough to hear it faintly on the grass above.

## The lost part of the map

The new ground is laid out in 8 m lanes. Pavement sits on a 2 m grid.

| Area | What is there |
|---|---|
| North-west (Z above -6) | Walled lanes |
| West (Z -46 to -6) | The wood. Many path pieces are missing on purpose |
| Back (Z below -46) | Walled lanes and most of the family tombs |

- **Ways in:** three gaps in the old west fence (Z 4, -24, -44) and two in the old back fence (X -12, 12).
- **Dead ends** outside the wood finish at a `Mausoleum`, which can't be opened.
- **Look-alike junctions:** six share the same obelisk, lantern and dead tree, always on the same sides.
- Trees inside the walls are `Pine_Tall`, whose branches start above head height. Don't use `Pine_A` or `Pine_B` there:
  their branches reach the ground and cover the paths.
- Walls and tombs use box colliders 3 m or taller, so nobody can jump over the low parts of a ruined wall.
- After moving anything, check that a player 0.7 m wide can still get into and out of every lane.

## Names on graves

92 of the 287 headstones carry a name. Each is a child of its headstone called `Name_<headstone>_<number>`, at local
position zero. To move one, drag it under another headstone of the same kind and zero its position. Cross, leaning and
broken stones have no flat face, so they have no names.

## Mortuary

9.6 x 29 m, on the left as you face the church, running back from its front doors. The model's pivot is at X = 20,
Z = -21.4.

```
          back fence
+---------------------------+
|       CREMATORIUM         |
+----------   --------------+
|       COLD STORAGE        |
+----------   --------------+
|  COFFIN  |   |  AUTOPSY   |
|  STORE       c            |
+----------| o |------------+
|  VIEWING   r    OFFICE    |
|  CHAPEL  |   |            |
+----------   --------------+
|       ENTRANCE HALL       |
+---------[doors]-----------+
            path
```

(Left in the plan is the church side.)

| Room | Built into the model | Separate scene objects |
|---|---|---|
| Entrance hall | Desk, bench, clock, notice board, rug | `Mortuary Lamp` |
| Office | Desk, chair, bookshelf, filing cabinets | `Office Lamp` |
| Viewing chapel | Pews, bier, candles, upside-down cross, stained glass | 1 coffin, `Chapel Candlelight` |
| Autopsy | Drain table, sink counter, jars, instrument tray | 1 body, `Autopsy Lamp` |
| Coffin store | Rack, workbench, planks | 3 coffins, `Coffin Store Lamp` |
| Corridor | Trolley | 1 body, `Corridor Lamp` |
| Cold storage | 15 drawers with one open, floor drain | 3 slabs, 3 bodies, `Cold Storage Lamp` |
| Crematorium | Furnace, loading tray, urns, ash heap with skulls | 1 body, `Furnace Glow` |

Two more coffins are stacked outside, and the player starts in the corridor.

- Each lamp's `FlickerLight` dims its own bulb object, `Mortuary_Bulb_<room>`. `Furnace Glow` dims `Mortuary_Embers`.
  The chapel light has no bulb.
- All eight lights cast shadows. If the frame rate drops here, turn shadows off on the corridor and office lamps first.

## Guard room

About 7.7 x 5.5 m, one room, beside the main gate. The model holds the desk, card table, lockers, cot, stove, firewood
and key board. The two lanterns and their lights are separate scene objects.

It fits tightly between the gate path, the cross path and the fence, so check those before making it any bigger.

## Marks

Blood, handprints, claw marks, writing, mould and cracks are flat see-through quads laid 12 mm off a wall or floor,
grouped under `Marks` in the church, mortuary, guard room and `Cult Basement`. They have no colliders and cast no shadows.

To add one, duplicate an existing mark, move it onto a flat wall, and pick another `Mark_...` material. Keep it clear of
corners and furniture. Delete any you don't like; nothing depends on them.

## Moving or resizing things

- **Map edge:** the fence, the invisible `Boundary` walls, the woods, `Wind Grass` (Area) and `Ground Mist` (shape) are
  sized separately. Change all of them together.

- **Crow perches:** each child of `Crows/Perches` must sit on top of something, in the open air. If you move or delete
  whatever is under one, move the perch too, or crows will hover or fly into walls.
- **Keepsakes:** they are not children of their graves, so move them together.
- **Doors:** they are part of the building models, set ajar by rotating them. No script opens them.
- **Doorways:** the player is 1.8 m tall and 0.7 m wide, and can step up 0.35 m.
