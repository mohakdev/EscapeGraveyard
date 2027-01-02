# The Graveyard scene

`Assets/Scenes/Graveyard.unity`. The game's other scenes are at the end: [the house](#the-house-scene), [the ending](#the-ending-scene) and [the main menu](#the-main-menu-scene).

One unit is one metre. The yard spans -58 to 26 on X and -78 to 26 on Z,
with the main gate at +Z and the parking lot beyond it. The original yard is X above -26 and Z above -46; the
rest is the [lost part of the map](#the-lost-part-of-the-map) to the west and back. The church and storage room stand at the
back, and a sealed tomb among graves marks where the church used to be (0, -15).

## Top-level objects

| Object | Contents |
|---|---|
| Player | `CharacterController`, first-person controller, camera, flashlight, `Hands` and their `Hand Light`, `Reaching Hand` |
| Paths, Ground, Fences, Graves, Trees, Pines | Placed models. Ground tile names must start with `Ground` for grass to grow |
| Vegetation | 2,224 bushes, brambles, ferns, weeds, toadstools and climbing ivy |
| Church | The church, its furniture, the crypt, their lights, and `Marks` |
| Storage Room | The storage room beside the church, its skeletons, lamps and `Marks` |
| Cult Basement | The open grave and everything under it |
| Ruined Walls | Broken walls and pillars that block the view, in [three builds](#ruined-walls) |
| Mortuary, Guardroom | Buildings with their props and lights |
| Parking Lot | [Lot](#the-parking-lot), cars, street lamps and failing headlights |
| Keepsakes | Small objects left on graves |
| Crows | 14 crows, and `Perches` with their landing spots |
| Lighting | Moon, main church lights, post-processing |
| Atmosphere | Wind, grass, [fog](#fog), ground mist, crickets |
| Interaction UI | Hint, message line, [objective](scripts.md#objectiveline), aiming dot and the reading screen |
| Story | [Story progress](scripts.md#storykeeper) and the [spoken lines](scripts.md#dialogue) |
| Pause Menu | The [pause menu](scripts.md#menu-scripts), a prefab, with the `EventSystem` that lets it take clicks and keys |
| Scene 1 - Waking Up | The opening cutscene, its camera poses and the eyelids |
| Scene 1 - The Rat | The [rat in the chapel](interaction.md#ratscare), its hole, and where the scratching comes from |
| Scene 2 - Something Moving | The [ghost outside the mortuary](scripts.md#apparition) |
| Scene 2 - Wandering Off | The [spoken line](scripts.md#wanderingoff) for a player who doesn't head for the main gate |
| Scene 2 - The Page By The Gate | The torn page on the pillar beside the main gate, there from chapter 3 on |
| Scene 2 - The Door Opens | The [cutscene](scripts.md#opensbyitself) at the guard room's door |
| Scene 3 - Lenora Vane | The necklace on her grave, there from chapter 5 on, and the [ghost behind the player](interaction.md#behindscare) with the letter |
| Scene 3 - The Church | The [ghost from above](interaction.md#ceilingscare), and the [five vessels](scripts.md#offering-and-vessel) on the altar |
| Scene 4 - The Page On The Altar | The torn page that asks for the mirror, there once the necklace is laid |
| Last Tomb | [The tomb that can be entered](#the-last-tomb), with everything in it |
| Scene 8 - The Devil's Skull | Everything from the church opening to the [hunt](scripts.md#the-devils-skull-its-scripts) |
| Scene 9 - The Escape | The [way out](scripts.md#escape), and everything that is only there from chapter 8 on; see [the parking lot](#the-parking-lot) |
| Boundary | Six invisible walls round the play area |

The sky is the `GraveyardSky` skybox: the clouds of `HorrorSky`, with a [moon](scripts.md#bloodmoon) that turns red when the hunt begins. To move the moon, turn `Lighting/Moon`; its light and shadows move with it.

## Fog

There is fog outdoors and none in the buildings. `Atmosphere/Fog` ([GraveyardFog](scripts.md#graveyardfog)) sets its colour
and density. Each child is a box covering the inside of one building: `Mortuary`, `Guard Room`, `Storage Room`, `Church Nave`,
`Church Tower`, `Crypt Stair House`, `Crypt`, `Cult Basement` and `Last Tomb`. Only the part of a view that lies outside the boxes is fogged,
so the yard still looks foggy through a doorway or window. Ground mist stays out of the boxes too.

- **Moving or adding a building:** move, resize or add its box as well. Select `Fog` to see them all. Boxes must not overlap,
  and turning one has no effect.
- Keep Fog switched **off** in Window > Rendering > Lighting > Environment, or everything is fogged twice.

## Church and crypt

| Object | What it is |
|---|---|
| `Church` | Building, front door and `Church_SecretDoor` |
| `Church_Props` | Pews, altar, candles, upside-down cross. No skulls since 2027-01-02, and none under the open grave either: the only one the player is to look for is the devil's |
| `Church_Crypt` | Stair house behind the church, stairs, and the hidden room |
| `Altar Glow`, `Stair Candles`, `Crypt Candles`, `Idol Glow` | Lights |
| `Marks` | Blood, writing and scratches; see [Marks](#marks) |

**The altar:** `Five Vessels` stand along its front edge, 0.42 m apart, the three in the middle on the cloth. They are 0.285 m wide, so there is no room in front of them. The Pulpit Bible and the page of scene 4 lie behind them; a page further forward can't be aimed at over the bowls. The front door is shut when the game starts.

**Getting in:** the panel is in the back wall, behind the altar. "HE IS BELOW" is painted beside it and a blood smear
runs under it. Look at it and press E.

The crypt is 9 x 11 m, about 4.4 m underground (Z -71.7 to -82.7, reaching past the back fence). It holds a ring of
hooded figures round a ring of candles, walls of skulls, a hanging cage, an altar and a horned idol.

- To move the church, move the top-level `Church` object, which carries the crypt, lights and marks. Move these by the same
  amount: `Nave_Candlelight` and `Doorway_Glow` in `Lighting`, `Ground/Ground_ChurchCrypt`, and `Perch_1` to `Perch_3`.
  Move in steps of 10 m, or the ground tile with the stair hole won't line up with the others.
- The steps are old and worn: uneven stones with broken edges. The player doesn't walk on them but on `Way Over The Steps`, an invisible ramp over their edges, so nothing may stick out above it.
- The clock in the caretaker's room stands at 3:40. In the model both hands point straight up; they are turned in the scene.
- The stairs go through a hole in `Ground_ChurchCrypt`, one 20 x 10 m tile that replaces two normal ones. It must move
  with the church too.
- One crypt aisle is blocked by the cage. The other is the way round, so keep it clear.

## Storage room

Once called the burial store: everything for burying people is kept here, and some of the people. 18.8 x 16.8 m, beside the church on the west side, centred on X -28, Z -60. The front door faces the main gate; a side door
in the tool store faces the church.

```
             back
+-----------+  s  +-----------+
| PREPARATION  k  |  COFFIN   |
| ROOM      |  e  |  STORE    |
+-----------+  l  +-----------+
| EARTH        e     TOOL     |
| STORE     |  t  |  STORE  [side door]  -> church
+-----------+-[door]----------+
```

| Where | What is there |
|---|---|
| Passage | A skeleton hung in chains on the end wall, candles at its feet, a bench by the door. Once, the [ghost](interaction.md#passagescare) stands in front of it |
| Tool store | Spades, picks, a rake and a sledgehammer on the wall, with one hook empty; ropes and lowering straps, a bench with a vice, a grindstone. A skeleton sits in the corner by the side door, its spade beside it. The [shovel](scripts.md#shovel-and-heldthing) leans by the front wall |
| Earth store | Heaps of grave soil, a barrow, sacks, crosses and stones. A skeleton is coming up out of the big heap |
| Coffin store | Coffins on a rack and against the wall, a child's, a workbench. One is open with a skeleton in it, and its lid leans on the back wall, clawed from the inside |
| Preparation room | Where the dead were boiled to their bones before there was a mortuary. A skeleton strapped to a timber table, a brick hearth with a copper cauldron over embers, a bench with irons and knives, firewood, dried herbs, chains from the beams. "HE IS BELOW" in white lime beside the door, for whoever turns round from the Burial Book. Nails and number slips on the back wall for the [death masks](asset-pipeline.md) |

- `StorageRoom` holds the building and `Skeletons` the dead. Everything is under the `Storage Room` object, so move that.
- Every skull belongs to a skeleton. None lies about by itself, so that the devil's is the only one to look for.
- The skeletons cast no shadow themselves: their `_Shadow` copies do, set to Shadows Only.
- The preparation room must look like neither the mortuary nor the other rooms here: black tarred boards, brick floor, firelight. No tiles, green plaster, stone slab, jars or chrome in it.
- Its `Preparation Room Lamp` is the fire: it stands low before the hearth and flickers together with `StorageRoom_Embers`. `Preparation Room Candles` is a weak light
  without shadows, or the skeleton on the table would be lost in the dark from the doorway.
- The other lamps dim their own glass, `StorageRoom_Lamp_1` to `_5`. They and the fire cast shadows; `Entrance Lanterns` doesn't.
  The glass is `LampGlass_Oil`, a warmer `LampGlass_Lit`. The lamps reach 7 m (the fire 8.5): enough for every corner, and further costs time, because they also draw the shadows of the trees outside.
  The iron of the lanterns casts none (`StorageRoom_Lanterns`), or it would shut its own light in.
- The lamps are weak on purpose (2 to 8, the fire 13): most of it is black without the torch, and the one pool of light is at the far end of the passage, where the ghost stands.
- The front doors and the side door are [HandDoors](interaction.md#handdoor-and-reachinghand). The side door is locked until the ghost has been seen.
- After moving a wall or anything big, work out [the devil's ways](scripts.md#the-unholy-grave-menu) again.
- The ground under it must be flat tiles, because the floor is only 7 cm above the grass.
- Its foundation stands 15 mm above the grass. Exactly level with it, the two flicker.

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
                              [ candles, altar ] hooded figure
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
| West (Z -46 to -6) | The wood. Many path pieces are missing on purpose, and [what is left is falling apart](#broken-paths) |
| Back (Z below -46) | Church and storage room in the middle, walled lanes and tombs on both sides |

- **Ways in:** three gaps in the old west fence (Z 4, -24, -44), one in the old back fence (X 12), and one on each side of the
  church tower, which stands in the middle of that fence.
- **Dead ends** outside the wood finish at a `Mausoleum`. There are seven, and all are locked: the player can try the door. The eighth tomb is [the last tomb](#the-last-tomb).
- **Look-alike junctions:** four share the same obelisk, lantern and dead tree, always on the same sides.
- Trees inside the walls are `Pine_Tall`, whose branches start above head height. Don't use `Pine_A` or `Pine_B` there:
  their branches reach the ground and cover the paths.
- The fence has to be closed all the way round: a panel every 4 m. Until 2027-01-02 the one at (26, 0, -46), behind a tomb in the back corner, stood outside instead, and the player could walk out.
- Walls and tombs use box colliders 3 m or taller, so nobody can jump over the low parts of a ruined wall.
- After moving anything, check that a player 0.7 m wide can still get into and out of every lane.

## Broken paths

A path never just stops. It either reaches something (a door, a gate, a tomb or a headstone) and ends in a kerb with `Pavement_End`,
or it falls apart:

| Piece | Use |
|---|---|
| `Pavement_Broken_A`, `_B`, `_C` | The last piece of a path. Its blue arrow points back at the path, like `Pavement_End`, so one can take the other's place |
| `Pavement_Loose_A`, `_B` | Stones in the grass beyond a broken piece, turned the same way. `Pavement_Loose_Both` goes in a gap of one piece with a path on both sides |
| `Pavement_Island` | A piece on its own, broken at both ends |
| `Pavement_Worn_A`, `_B` | A damaged straight piece. It joins at both ends, for a gap where the path should carry on, or before a broken piece |

- Every piece has a `MeshCollider`, which also keeps grass from growing through the stones. The loose stones are low enough to walk over.
- Where loose stones lead to another path, that path needs a junction there, not a kerb across the way.

## Ruined walls

| Build | 4 m, for lanes | 2 m | 4 m, stands alone |
|---|---|---|---|
| Grey blocks | `Wall_Ruined_A`, `_B` | `Wall_Ruined_Short` | `Wall_Ruined_C` |
| Field stones, slumped and mossy | `Wall_Rubble` | `Wall_Rubble_Short` | `Wall_Rubble_Alone` |
| Red brick with piers and a stone coping | `Wall_Brick` | `Wall_Brick_Short` | `Wall_Brick_Alone` |

- Pieces of the same length share one footprint and one box collider, so any can take another's place.
- One side of a lane keeps to one build, and as far as possible differs from the sides it meets.
- Walls beside the look-alike junctions are all grey blocks, or the walls would tell the junctions apart.
- Yellow walls (limestone arches, burial niches and a chapel window) were tried and removed on 2026-12-29: they looked like
  the inside of a house.

## Surfaces that flicker

Two surfaces in exactly the same plane flicker as the camera moves. Inside a model [`flush.py`](asset-pipeline.md#surfaces-that-flicker) prevents that, but not
between two objects placed in a scene. All the scenes were searched for this on 2026-12-30, and what shared a plane was moved 2 to 5 mm apart: fence panels
where they meet in corners, walls that cross, hedges, some furniture in the house, the mark on the drain in cold storage.

- That is why some of them have odd positions such as 0.002. Don't round those.
- Where two pieces of the same kind cross or overlap, give one of them 0.002 more on X, Y and Z.
- Nothing may lie at exactly the height of the ground, 0.

## Names on graves

92 of the 271 headstones carry a name. Each is a child of its headstone called `Name_<headstone>_<number>`, at local
position zero. To move one, drag it under another headstone of the same kind and zero its position. Cross, leaning and
broken stones have no flat face, so they have no names.

**Lenora Vane** lies under the cross at (-3.2, 0, 14), beside the tall obelisk in the fenced plot inside the main gate. `Name_Lenora_Vane` comes from
`Grave_Name_Lenora` and is on the block under the cross, so it only fits crosses. Her [necklace](story.md#scene-3-the-necklace) lies on the grave. Her letter is only there after a saved game is loaded; otherwise it [falls out of the air](interaction.md#behindscare).
The necklace casts no shadow, because the torch turns the shadow of a chain into a black smear.

## Mortuary

9.6 x 29 m, along the east fence, with its front doors facing the main gate. The model's pivot is at X = 20,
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
| Entrance hall | Desk, bench, clock (stopped at 2 o'clock), notice board, books, rug | `Mortuary Lamp`, `Reception Desk Lamp`, `Reception Bell` (it [rings](interaction.md#deskbell)), `Missing Posters` |
| Office | Desk, chair, bookshelf, filing cabinets (all drawers open) | `Office Lamp` |
| Viewing chapel | Bier, candles, upside-down cross, stained glass | 1 coffin, `Chapel Lamp` and its fitting, `Chapel Candlelight` (out), the [rat](interaction.md#ratscare) and its hole |
| Autopsy | Drain table, counter with a sunken sink, jars, instrument tray | 1 body, `Post-Mortem Notes`, `Autopsy Lamp` |
| Coffin store | Rack, workbench, planks | 3 coffins, `Coffin Store Lamp` |
| Corridor | Trolley | 1 body, `Corridor Lamp` |
| Cold storage | 15 numbered cabinets: a hatch that swings sideways, then a tray that rolls out; floor drain | 3 slabs, 2 bodies, 6 more on trays, the `Undertaker's Handbook` on the nearest body, `Spider` ([jumpscare](interaction.md#spiderscare)), `Cold Storage Lamp` |
| Crematorium | Furnace with a bed of coals, loading tray, urns | 1 body, `Crematorium Lamp` and its fitting, `Furnace Glow` |

Two more coffins are stacked outside, and the player starts in cold storage, beside the empty slab they wake on.

- **The Handbook** lies on `Body_Uncovered`, straight ahead of the player as they stand up. That body's box collider is only as high as its sheet; any higher and it
  gets in the way of aiming at the book. Moving the body means moving the book with it.

- **Cold storage, the corridor and the entrance hall (reception) are always lit.** The other five rooms start dark, each with a
  switch just inside its doorway, under `Mortuary/Light Switches`.
- Each lamp's `FlickerLight` dims its own bulb: `Mortuary_Bulb_<room>`, or `Lamp_Bulb` in the chapel's and crematorium's fittings
  (`Lamp_Pendant`). `Mortuary_Embers` glows faintly by itself, and `Furnace Glow`, a weak light without shadows, gives the coals their shape.
- **`Reception Desk Lamp`** hangs over the edge of the desk on the staff side, above the locked drawer, because the player has no torch when they look for the door
  key. Its `Light` is a spot that shines into the open drawer; its `Glow`, without shadows, lets the desk be found from the hall. Moving it means moving it with the drawer.
- **`Corridor Lamp`** hangs between the two pairs of doors (Z = -22.5), so that it lights the frames of the office and the chapel. Its fitting is part of the model:
  `pend('Corridor', ...)` in `make_models.py`. Move both together.
- **The cabinets are numbered** 1 to 15, from the top left along each row, so `Hatch_<column>_<row>` with row 3 at the top: `Hatch_4_3` is drawer 4, `Hatch_2_2` is 7,
  `Hatch_1_1` is 11 and `Hatch_3_2`, the spider's, is 8. That fits the Mortuary Register: 4 is empty and shut, 7 and 11 are taken.
- All the lamps cast shadows, so the building costs most with every room switched on. If the frame rate drops here, turn shadows
  off on the corridor and office lamps first.

### The missing posters

`Mortuary/Missing Posters` holds five copies of `Poster.fbx`, pinned to the notice board beside the clock. Each has its own material.

| Poster | Last seen |
|---|---|
| Arthur Pike | 2 November 1998 |
| Edith Marsh | 17 March 2007 |
| Caleb Thorne | 9 June 2016 |
| Clara Vane | 21 October 2024 |
| A question mark, and a blank for the name | Today's real date, written by [TodaysDate](scripts.md#todaysdate) |

The older the poster, the browner it is; the last is almost new. Names and dates are printed in the pictures: to change them, edit
`PEOPLE` in [`make_posters.py`](asset-pipeline.md).

## Guard room

About 7.7 x 5.5 m, one room, beside the main gate. The model holds the desk, card table, lockers, cot, stove, firewood
and key board, plus three sculpted parts of its own: `Guardroom_Coat_1` on the hooks, `Guardroom_Coat_2` in the locker and
`Guardroom_Pillow`. The two lanterns inside, the `Door Lantern` outside and their lights are separate scene objects, and so are the
[locker puzzle](story.md#the-locker)'s parts: `Locker Lock`, `Under The Floor`, `Flashlight` and `Page In The Locker`. `Under The Cot` is the [hand](interaction.md#grabscare).

It fits tightly between the gate path, the cross path and the fence, so check those before making it any bigger.

## The last tomb

`Last Tomb` at (10, 0, -70), inside the ring of path behind the church, with its door to the west. It is where the caretaker's map in [scene 8](story.md#scene-8-the-devils-skull) has its pin for Marsh.
The only tomb with an inside. Outside it is a `Mausoleum` one size larger: 4.4 x 6.5 m, floor 0.23 m up. What happens in it: [scene 4](story.md#scene-4-the-broken-mirror).

| Child | What it is |
|---|---|
| `Last_Tomb` | Walls, roof, the shelves with the wrapped dead, and the stone chest. Mesh collider |
| `Tomb_Gate_L`, `Tomb_Gate_R` | The two leaves, [HandDoor](interaction.md#handdoor-and-reachinghand) with [DoorInStory](scripts.md#doorinstory). They swing inwards, both at once ([Twin](interaction.md#openable)): one alone leaves too little room to get through |
| `The Chain` | Hanging on the gate until the page on the altar has been read, then in a heap on the step |
| `On The Lid` | `Broken Mirror` and `Doctor Marsh's Letter` |
| `Doctor Marsh` | The dead man under his sheet in the chest. He only lies there: nothing in this tomb moves |

- **No lamp in there, on purpose.** The torch is all there is. The fog has a box for it.
- The ceiling is 2.4 m above the floor, too low for the player to jump onto the shelves or the chest.
- The ring used to have graves and crumbling walls in the middle. They were moved, not deleted: the walls now make a small forecourt, and the graves lie along the back fence.

## The parking lot

Outside the main gate, at Z above 26. The player only gets there in the ending, and until chapter 8 it looks as it always has. Then `Scene 9 - The Escape` changes it, with
[AppearsInStory](scripts.md#appearsinstory):

| From chapter 8 | What |
|---|---|
| There, under `From Chapter 8` | The [getaway car](scripts.md#getawaycar) at (1.4, 39.5), facing the gate. The two wrecks from the way out, now on the verge. Nine lanterns: eight along the path inside the gate, and a `Door Lantern` that can go out. `Night On The Gate`, a light that keeps the gateway readable |
| Gone | The old sedan with the failing headlights at (6.5, 39.6), the one parked where the car has to reverse, the two wrecks in the way, `Crow_10`, `Perch_35`, `Perch_40`, and the guard room's old `Door Lantern` with its light |

The rest of `Scene 9 - The Escape`:

| Object | What it is |
|---|---|
| `Starts Here` | The box just inside the gate that sets it off |
| `Eyes` | Where the player looks: the gate, the run with its look back, getting in |
| `Broken Lock` | What flies out of the lock. Off until then |
| `Sounds`, `Hotwiring` | |

The car in this scene has things of its own inside the prefab: spots for the hands, the spark, the roof lamp, `Beams On The Road`. Don't replace the instance.

The car's headlights cast no shadows; see [GetawayCar](scripts.md#getawaycar). On High, in the editor, 95% of the escape's frames take less than 17.1 ms.

## Walls and floors

| Building | Outside | Inside walls | Floor |
|---|---|---|---|
| Mortuary | `BrickRed` | Hall and coffin store `PlasterCream`; office and chapel `Wallpaper`; corridor, autopsy, cold storage `PlasterGreen` (with `WallTiles` in autopsy); crematorium `BrickRed` | `FloorBoards`, `FloorTiles`, `FloorSlabs` |
| Guard room | `Fieldstone` | `PlasterCream` | `Wood` |
| Storage room | `BrickRed` | Passage, tool store and coffin store `PlasterCream`; earth store `Fieldstone`; preparation room `WoodTar` boards over `BrickRed` | `FloorBoards`; earth store `FloorSlabs`; preparation room `BrickRed` |
| Church and crypt | `ChurchBrick` | `ChurchBrick` | `FloorSlabs` |
| Cult basement | | `Fieldstone`, then `ChurchBrick` | `FloorSlabs` |
| Mausoleums | `Limestone` | | |
| Last tomb | `Limestone` | `StoneBrick` | `FloorSlabs` |

Outdoor paths use `Pavement`, which is darker and stained. Garden walls and fences keep `StoneBrick`.

## Bodies

Every face is covered. `Body_Autopsy` (sewn incision, cloth over the face), `Body_Uncovered` (sheet to the chest, cloth over the
face, toe tag), `Body_Sheeted` (feet and toe tag showing) and
`Body_ArmOut` (one arm out from under the sheet). Those on morgue trays are children of their `Tray_`, head at the back.
`Body_Shrouded`, the old wrapped shape, is still used in the cult basement.

## Marks

Blood, handprints, claw marks, writing, mould and cracks are flat see-through quads laid 12 mm off a wall or floor,
grouped under `Marks` in the church, mortuary, guard room and `Cult Basement`. They have no colliders and cast no shadows.

To add one, duplicate an existing mark, move it onto a flat wall, and pick another `Mark_...` material. Keep it clear of
corners and furniture. Delete any you don't like; nothing depends on them.

Blood marks and painted writing look old: brown, cracked and flaking.

### The pentagram (removed, kept for later)

All five pentagrams were taken out of the scene. The files are still in the project:

| File | Path |
|---|---|
| Image | `Assets/Models/Graveyard/Textures/Mark_Sigil.png` |
| Material | `Assets/Models/Graveyard/Materials/Mark_Sigil.mat` |

To bring one back, duplicate any mark, give it the `Mark_Sigil` material and place it. They used to be here (floor marks lie
flat, facing up):

| Place | Position | Size |
|---|---|---|
| Church crypt, floor | -10, -4.39, -75.74 | 3 m |
| Church | -10, 0.51, -59.75 | 2.3 m |
| Cult basement, ritual room floor | -41.4, -4.19, -11.5 | 2.6 m |
| Storage room, floor | -28, 0.09, -64.5 | 1.65 m |
| Storage room, wall | -19.19, 1.9, -64 | 1.3 m |

## Trees and vegetation

- Trees are stretched to 1.5 times their old height without getting wider, so every branch is higher than it was. Nothing on
  a tree hangs below 1.9 m over a path.
- Trees are dark because the `Bark` and `Needles` materials are tinted (Base Map colour). The firewood in the guard room and
  a few basement props share `Bark`.
- Plants have no colliders, so they never block the player. They were scattered clear of paths, gates, keepsakes, the open
  grave and the fronts of headstones: bushes and brambles against walls and tombs, ferns and toadstools near trees.
- They stand thickest in the wood and within sight of the paths. No tall plant stands between the mortuary's front doors and
  the [ghost](scripts.md#apparition) at (10, -7), and none within 2 m of anything that can be read, picked up or opened.
- Ivy (`Veg_Ivy_A`, `_B` and `_Dead`) grows on the ruined walls. Its pivot is at the foot of the wall and its blue arrow points
  away from it. If you move a wall, move its ivy too.
- Each plant has a `LODGroup` that hides it when it covers less than 5% of the screen's height (2.5% for toadstools). On High
  quality that is about 50 m for a bush, where the fog hides it anyway. With this many plants a smaller number costs frame rate.
- Ferns, weeds, toadstools and ivy cast no shadows; bushes and brambles do.
- Plants are ordinary objects: move, copy or delete them freely.

## Moving or resizing things

- **Map edge:** the fence, the invisible `Boundary` walls, the woods, `Wind Grass` (Area) and `Ground Mist` (shape) are
  sized separately. Change all of them together.

- **Crow perches:** each child of `Crows/Perches` must sit on top of something, in the open air. If you move or delete
  whatever is under one, move the perch too, or crows will hover or fly into walls.
- **Keepsakes:** they are not children of their graves, so move them together.
- **Doors and gates:** they are part of the building and gate models. Each is placed **shut** in the scene and has a
  [`HandDoor`](interaction.md#handdoor-and-reachinghand); Starts Ajar sets how far open it is when the game begins. The
  mortuary's front doors need [a key](interaction.md#keyitem-and-keydoor) first. Keep their swing clear when placing things.
- **Doorways:** the player is 1.8 m tall and 0.7 m wide, and can step up 0.35 m.

## The house scene

`Assets/Scenes/Scene0.unity`, where a new game starts. What happens is in [story.md](story.md#scene-0-the-knock). The house is at (0, 0, 0): the television is on the +Z wall, the hall runs
towards +X, and the front door is at (4.93, 0, -2.15).

| Object | Contents |
|---|---|
| Scene 0 - The Knock | [Prelude](scripts.md#prelude), which runs all of it |
| House | `House.fbx` and `House_Things.fbx`, and under them the groups below. `Doorway Block` is an invisible wall, so that nobody walks out |
| House/Belongings | A chest of drawers and small things from the graveyard's own models |
| House/Lamps | Table lamp, the failing hall lamp, cooker hood, the television's glow, headlights through the curtain, moon, lightning |
| House/Street | Porch lamp, road, van, street lamp, hedges, pines, rain. Only seen for the second in which the door is open |
| House/Sounds | One source for each place a sound comes from. `In His Ears` is what he hears in the black |
| House/Places | Where the player sits, stands up and is attacked, and where the man waits and strikes |
| House/The Man At The Door | [Attacker](scripts.md#attacker). Off until the door is open |
| Player, Interaction UI, Pause Menu | As in the graveyard, without a torch, a Handbook or a [StoryKeeper](scripts.md#storykeeper), so nothing is saved. They walk at 2 and sprint at 3, slower than in the graveyard [on purpose](scripts.md#firstpersoncontroller) |
| Fog | The graveyard's, with a box that keeps it out of the house |

- There is no sky, only a dark colour: the moonlit sky was too bright behind the man.
- The hall's ceiling is at 2.5 m, lower than the rooms `Lamp_Pendant` was made for. Its bulb hangs at 2.29, so that the shade is just under the ceiling and nobody walks into it, and the cable goes on above the ceiling, unseen. `Hall Lamp`, the light, stays 0.08 below the bulb: move both together.
- `Porch Lamp`, the light, is weak (1) and almost without colour: warm light on his coat made the man at the door look bare-chested.
- The curtain and the door's glass are lit by their [shader](shaders.md#graveyardbacklit), not by lamps, so the shadows on them are pictures.

## The ending scene

`Assets/Scenes/Ending.unity`, the third in the build. The drive and the credits; what happens is in [story.md](story.md#scene-9-the-escape-and-the-drive).

| Object | Contents |
|---|---|
| Road | 34 pieces of 20 m, starting at (0, 0, 0) and running roughly along +Z, with trees, posts, two street lamps without shadows, the wood's floor and flying mist. [WoodRoad](scripts.md#woodroad-and-crashsite) knows its line |
| Crash Site | The split tree, and `Wreck`: the wrecked car, the man at the wheel, steam, footprints. Off until the credits |
| Drive | [The drive](scripts.md#drive): the car, the stranger, the light on the back seat, sounds. Switched off when the credits begin |
| Credits | [The credits](scripts.md#ending): six numbered pictures with their camera places, and their sets |
| Screen | The black bars, the black and the [lettering](scripts.md#credittitle-and-creditroll) in `Titles` |
| Daylight | Sun or moon, sky and fog; see [Daylight](scripts.md#daylight) |
| Main Camera, Post Processing | One camera for everything. The mirror has its own |
| Pause Menu | The same prefab as in the graveyard. It holds the only `EventSystem` |

**The sets** are cut out of the graveyard and saved in `Assets/Prefabs/Ending/Sets`. They don't follow changes to `Graveyard.unity`.

| Pictures | Set | What the camera sees |
|---|---|---|
| 10, 11 | `Crash Site/Wreck` | The road itself, where the drive ended |
| 12 | `Set Mortuary` with `Desk` | Newspaper, lamp, and the last missing poster on the wall behind the desk. In the game it hangs on the notice board; here one camera move has to reach both |
| 13 | `Set Mortuary` with `Slab` | Sheeted body, toe tag, and a lamp of its own, as the real one hangs 3 m to the side. The body's own blank tag is hidden with the material `Unseen` |
| 14 | `Set Graves` with `Grave` | The player's grave, crow, rain. It is an ordinary grave: a `Tombstone_Rounded` in `Grave`, behind a `Grave_Plot` of the set. The set's own `Tombstone_Leaning` in that place is switched off, because it has no room for the date |
| 15 | `Set Gate` with `Stranger` | The gate, which swings shut by itself, the stranger behind it, and fog |

- The sets for 12 to 15 stand a kilometre from the road, far from each other, and each is on only for its own picture.
- Nothing here takes the player's controls, because there is no player. Only Esc does something: it pauses.
- `Graveyard` loads this scene while the player is hotwiring, switched off, and cuts to it. It also runs when opened by itself.
- **Cost of the drive:** in the editor, on High at 1920 x 1080, the median frame takes 8.1 ms, 95% less than 13.8 and 99% less than 14.7.
- **Whole ending, tried on 2026-12-29:** from the gate to the main menu on High and on Low, and with six pauses, without errors. Not tried: a build, Medium, and a real chapter 8 save.
- **The game stands still while Unity is in the background,** because Run In Background is off in the Player settings. That isn't a hang: click the Game view.

## The main menu scene

`Assets/Scenes/SampleScene.unity` is the first scene in the build, `Graveyard` the second, `Ending` the third and `Scene0` the fourth. Everything is under the
`Main Menu` canvas: `Main Page`, `Options Page`, `Credits Page`, `New Game Page` (asks before replacing a save) and the `Blackout` used for fades. Scripts are in
[scripts.md](scripts.md#menu-scripts).

- The camera draws nothing, because the picture covers the screen. The gate, ground tile and light left from the original
  sample scene are still there, unseen.
- `Options Page` is the prefab `Assets/Prefabs/Menu/Options Page.prefab`, shared with the pause menu. Edit the prefab.
- The credits come from `Assets/Text/Credits.txt`, through [CreditsPage](scripts.md#menu-scripts). The ending's roll reads the same file. When a sound is added to
  `Assets/Audio/CREDITS.txt`, add its author there too.
- **Background:** `Assets/Menu/MenuBackground.png` is a still of the graveyard, 2560 x 1440, so it does not follow changes to
  the map. It was rendered from (24, 10, -18), aimed 13 degrees left of the church, at a 47 degree field of view, with fog
  density 0.022 (half the game's, or the church would vanish) and brightened 1.8 times. The mortuary, its roof crow, the pines
  in front of the church and two trees were hidden for the picture only.
