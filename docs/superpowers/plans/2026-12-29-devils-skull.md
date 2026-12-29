# The devil's skull: implementation plan

**Goal:** Everything from the hidden room opening to the main gate, playable, as in the spec.
**Spec:** [2026-12-29-devils-skull-design.md](../specs/2026-12-29-devils-skull-design.md)
**How:** Six agents make parts at the same time, each in files of its own. One person (the lead) alone touches the Unity editor, scenes, prefabs, materials, `.meta` files and `docs/`.

## Rules for everyone

- **Never** use the Unity editor or any unity-mcp tool, and never edit a scene, prefab, material, `.meta` or doc. Never run git commands that change anything. Don't start other agents.
- Only touch the files your task lists. Report anything you need elsewhere.
- Unity 6000.6.8f1, URP 17.6, new Input System, C# 9. No new packages. The game is called **Unholy Grave**.
- Match the code around you: short, plain comments that say why, `/// <summary>` on every class and public member, `[Tooltip]` on what isn't obvious, settings as `[SerializeField]`, no singletons beyond the pattern already used.
- The devil's face is never shown, modelled or drawn. He never speaks, thanks or explains.
- One unit is one metre. Compile scripts with `$S/check.sh NAME`; it prints `OK`. An error in a file that isn't yours belongs to somebody still typing: ignore it.
- `$S` is `/private/tmp/claude-501/s/367839705895/scratchpad`. Finished models, pictures and sounds go to `$S/out/<task>/`, not to `Assets`.

## Where things are, in Unity's world space

| Place | Position |
|---|---|
| Church origin | (-10, 0, -55.3), not turned. A Blender point (x, y, z) of a church model lands at (-10 - x, z, -55.3 - y) |
| Nave floor, church front door | y 0.5; door at z -45.5, facing +z |
| Hidden panel | in the back wall, z -64.5, behind the altar |
| Caretaker's room | x -14.5 to -5.5, z -71.74 (door, arched, from the stairs) to -77.74; floor y -4.4, ceiling y -1.0 |
| Its middle, where the skull goes | (-10, -4.4, -74.6) |
| The false wall | z -77.74 to -78.04, all across |
| The hall behind it | x -15.5 to -4.5, z -78.04 to -91; floor y -6.0, ceiling y -0.7. The statue stands at (-10, -5.4, -87.5), facing +z |
| Grave origin | (-49.2, 0, -28.8), turned 180. A Blender point (x, y, z) of a grave or basement model lands at (-49.2 + x, z, -28.8 + y) |
| The pit | x -49.85 to -48.55, z -28.8 (south end, first step) to -25.3; steps go down 0.233 per 0.28 m towards +z. Headstone at z -24.7, its words facing south |
| Where the player digs from | (-49.2, 0, -29.6), facing +z |
| Ritual room | x -44 to -38.8, z -13.9 to -8.7, floor y -4.2, ceiling -1.45. Its door is in the z -13.9 side, x -42.1 to -40.8. Altar top at (-41.4, -3.25, -9.32) |
| The bars and the cell | bars at x -38.6, z -11.9 to -10.5, floor to y -2.05; the cell behind, x -38.4 to -36.2, z -12.6 to -9.8. He kneels at (-37.15, -4.2, -11.2), facing -x |
| Main gate | (0, 0, 26). The escape takes over inside x -3.2 to 2.6, z 20.5 to 25.7 |

## What the story remembers (`Story.Has`)

| Words | Set by |
|---|---|
| `Offered: All Five` | Later, the cups. For now the editor menu. Sets off the church opening in chapter 5 |
| chapter 6 | `ChurchOpens`, as the panel starts to move |
| `Unlocked: Grave Map` | `PinMap`, on an object called `Grave Map` |
| `Taken: Page - The Devil's Grave` | the note in the drawer, a `TornPage`; its On Interact starts chapter 7 |
| `Taken: Shovel` | `Shovel` |
| `Dug: The Devil's Grave` | `DigSite` |
| `Taken: Devil's Skull` | a `PickUp` |
| `Placed: Devil's Skull` | `Release`, as it starts |
| chapter 8 | `Release`, as control comes back |

## Shared hooks, already in the code

`PlayerFear.Tremor` (0-1, set every frame while the ground shakes) · `SecretDoor.Open()`, `.OpenAtOnce()`, `.Duration`, `.Sunk` · `Story.Retry()` (then load the scene again) · `StoryKeeper.Hold` (true: no saving) · `Escape.HasStarted`

## Tasks

| Task | Makes | Files of its own |
|---|---|---|
| 1. Rooms | The caretaker's room, false wall and its pieces, the hall with the statue, bars, split-up grave | `make_models.py` (only `crypt`, `basement` and the lines that load files), new `scene8_rooms.py` |
| 2. Figures | The hooded devil kneeling and standing, his hand, the skull, the shovel, the hands that hold it | new `scene8_figures.py` |
| 3. Look | Map picture, blood star shader and pictures, textures for the new surfaces | `make_textures.py` (additions), new `make_scene8_pictures.py`, `Assets/Shaders/BloodSigil.shader` |
| 4. Sounds | All new sounds | `make_sounds.py`, `mix_sounds.py` (additions), new lines for `CREDITS.txt` in the report |
| 5. Player's part | Church opening, map puzzle, carrying, shovel, digging | `Assets/Scripts/Story/Skull/`: `ChurchOpens`, `PinMap`, `HeldThing`, `Shovel`, `DigSite`, `GraveEarth` |
| 6. Devil's part | Release, cell scare, blood marks, hunt, death | `Assets/Scripts/Story/Skull/`: `Release`, `WallBurst`, `HoodedFigure`, `CellScare`, `BloodSigil`, `Hunt`, `DeathScreen`, `Editor/HuntWays.cs`; one line in `PauseMenu.cs` |
| 7. Putting it together (lead) | Import, materials, scene, menu entries, tuning, playing it through, docs | everything else |

Exact names of model parts, clips and script settings are in each agent's brief, and copied into the docs at the end.

## Review focus

1. Loading a save in the middle: after the note, with the shovel, after digging, with the skull, during the hunt. The world must match each time.
2. Dying several times in a row, and dying while a page is open or as the gate takes over.
3. Going to the grave, the shovel or the room out of order.
4. Pausing in every cutscene, while digging and while hunted.
5. Hiding: in the church, behind a shut door, on top of something. He must still arrive, and never get stuck.

## Contracts between the tasks

**The map.** 1.50 m wide and 1.86 m high, middle at (-10, -2.68, -77.72), facing +z. It shows x -62 to 30 from its left edge to its right and z -82 to 32 from bottom to top, so u = (x + 62) / 92 and
v = (z + 82) / 114. The five right places, as (u, v): Vane (0.639, 0.832), the nameless fifth (0.891, 0.456), Marsh (0.783, 0.105), Thorne (0.370, 0.193), Pike (0.109, 0.561). The star joins every
second one: Vane, Marsh, Pike, fifth, Thorne, Vane. Nine wrong places: guard room (0.745, 0.917), sealed tomb (0.674, 0.588), church (0.565, 0.225), corner plot (0.804, 0.842), crossing (0.370, 0.785),
north-west lanes (0.185, 0.851), wood path (0.304, 0.474), "no one" (0.139, 0.467), west lanes (0.109, 0.193).

**Blood.** Shader `Graveyard/Blood Sigil`, on a quad. `_OrderMap`: red = shape, green = when that spot is reached (0 first, 1 last), blue = how thick it lies. Properties `_OrderMap`, `_Color`,
`_Drawn` (0-1), `_Wet` (0-1), `_Glow` (0 and up). Pictures: `Sigil_Floor` (4.6 m square, middle (-10, -4.388, -74.7), its top towards -z), `Sigil_Wall` (3.2 m square, middle (-10, -2.72, -77.70)),
`Sigil_Small` (1.6 m, for the graveyard).

**The devil.** `Devil_Hooded.fbx`, separate objects, each with its pivot at its joint: `Devil_Robe` (blend shapes `Kneel`, `Stream`, `Sway_L`, `Sway_R`, `Breathe`), `Devil_Hood` (neck),
`Devil_Eyes`, `Devil_Upper_L`/`_R` (shoulder), `Devil_Fore_L`/`_R` (elbow), `Devil_Hand_L`/`_R` (wrist; blend shapes `Grip`, `Spread`), `Devil_Chain_L`/`_R` (wrist, hangs 0.6 m). `Devil_Palm.fbx`:
one hand, for the player's eyes.

**First person.** `Shovel.fbx`: `Shovel`, pivot where the lower hand holds it, blade towards +z, its hollow side up. `FirstPerson_Shovel.fbx`: `FP_Grip_Low`, `FP_Grip_Top` in the shovel's space, `FP_Sleeve` (pivot
at the wrist, arm along -z). `Devil_Skull.fbx`: `Devil_Skull` (pivot under it, face +z), `Devil_Skull_Sack`. `FirstPerson_Skull.fbx`: `FP_Skull_Hand` in the skull's space.

## Where it stands (2026-12-29, evening: paused)

| Task | State |
|---|---|
| 1. Rooms | Every model has been exported once; not handed over or checked by the lead |
| 2. Figures | Devil, skull and shovel exported; the palm, the skull in the hand and the checks were still open |
| 3. Look | Pictures drawn and the shader written (it compiles in Unity); not handed over |
| 4. Sounds | Done, in `Assets/Audio`, credits written. Nobody has listened to them yet |
| 5. Player's part | Done. Compiles in Unity, never run there |
| 6. Devil's part | Done. Compiles in Unity, never run there |
| 7. Putting it together | Done so far: the pages in `Assets/Story/Books`, the editor menu `PlayTheSkull.cs`, the shared hooks. **`Graveyard.unity` hasn't been touched** |

**Next, in order:** finish tasks 1 to 3; import models, pictures and materials; build the scene from the wiring notes; work out the devil's ways; look at every shot; play it from each start in the menu; go through the review focus; docs.

The models, pictures, wiring notes and a copy of both scenes from before are kept outside the project, in Claude's own folder for it, under `skull-state`.
