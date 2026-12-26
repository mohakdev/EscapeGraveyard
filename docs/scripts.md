# Scripts

All scripts are in `Assets/Scripts`. "Default" is the value in code; the value saved in `Graveyard.unity` wins, and is
shown where it differs.

| Script | Goes on | Job |
|---|---|---|
| [FirstPersonController](#firstpersoncontroller) | `Player` | Walking, sprinting, jumping, looking |
| [Flashlight](#flashlight) | `Player Camera/Flashlight` | The torch, and "is this point lit?" checks |
| [Crow](#crow) | Each `Crows/Crow_n` | Perching, flying and cawing |
| [WindController](#windcontroller) | `Atmosphere/Wind` | One wind for the grass and the sound |
| [WindGrass](#windgrass) | `Atmosphere/Wind Grass` | Scatters and draws the grass |
| [FlickerLight](#flickerlight) | Lamps, lanterns, candles, furnace | Shimmer and blackouts |
| [SecretDoor](#secretdoor) | `Church_SecretDoor` | The wall panel that hides the crypt |

How they connect:

```
Flashlight.IsLighting() <---- Crow (caws when lit)
WindController ---- global shader values ----> WindGrass.shader (bends the blades)
WindGrass ---- draws with ----> WindGrass.shader
```

## FirstPersonController

`FirstPersonController.cs`. Needs a `CharacterController`.

| Setting | Default | In scene | Meaning |
|---|---|---|---|
| Walk Speed | 4 | | Metres per second |
| Sprint Speed | 7 | | Metres per second |
| Jump Height | 1.2 | 1 | Metres |
| Gravity | -20 | | Stronger than real gravity, for a snappier jump |
| Camera Transform | | Player Camera | Tilted for looking up and down; the body turns left and right |
| Mouse Sensitivity | 0.1 | 0.5 | Degrees per pixel of mouse movement |
| Max Look Angle | 85 | | Limit up and down, in degrees |

- Mouse movement is already per frame, so it is not multiplied by `deltaTime`.
- While grounded, a small downward speed holds the player to slopes so `isGrounded` stays reliable.
- The pointer locks when the script is enabled. The player can still walk while it is unlocked, but not look.
- It throws an error at startup if the `Move`, `Jump` or `Sprint` action is missing from the `Player` map.

## Flashlight

`Environment/Flashlight.cs`. Needs a `Light`, and must be a child of the camera because it follows its parent.

| Setting | Default | Meaning |
|---|---|---|
| Toggle Key | F | Turns the light on or off |
| Follow Speed | 12 | How quickly the beam catches up with the camera |
| Full Power Distance | 7 | Closer surfaces get less light, so they don't wash out |
| Minimum Power | 0.05 | Lowest brightness, as a fraction of full |

**`static bool IsLighting(Vector3 point, float maxDistance)`** is true when all of these hold:

- the light is on
- the point is within `maxDistance` and the light's own range
- the point is inside the bright part of the cone (80% of the way out from the centre)
- nothing solid is in between

Railings and gates have solid colliders, so colliders whose names start with `Fence_Panel` or `Gate` are ignored.
Keep those names if you replace the models. The check covers one flashlight, the most recently enabled one.

## Crow

`Environment/Crow.cs`. Needs an `AudioSource`, and a player tagged `Player`.

| Setting | Default | Meaning |
|---|---|---|
| Left Wing, Right Wing, Folded Wings | | Model parts, swapped between flying and perched |
| Perches | | Parent whose children are the landing spots |
| Flee Distance | 6 | Takes off when the player is closer than this |
| Fly Speed | 8 | Metres per second |
| Circle Time | 5 to 12 | Seconds spent circling before landing |
| Caws, Wing Flap | | Sound clips |
| Flock Caw Gap | 35 to 90 | Seconds between random caws, **shared by the whole flock** |
| Light React Distance | 22 | Furthest distance at which a crow reacts to the flashlight |
| Light Caw Cooldown | 8 | Seconds before the same crow reacts again |

Give every crow the same Flock Caw Gap: whichever crow happens to trigger the shared timer uses its own value.

**Movement**

```
Perched --player too close--> Circling --time up, free perch found--> Landing --arrived--> Perched
```

- Crows never share a perch, and only pick one well away from the player (1.6 x Flee Distance).
- A landing crow stays high until it is close, which keeps it clear of fences and headstones.

**When a crow caws**

1. *At random:* when the flock timer runs out, one random crow caws once or twice.
2. *When lit:* a crow newly caught by the flashlight caws one to three times. The light must leave it, and the cooldown
   pass, before it reacts again. At least 1.2 seconds separate two crows, so a sweeping beam doesn't start a chorus.

Taking off plays only the wing flap. The shared state is static and is reset when Play starts, because this project
enters Play mode without reloading scripts.

## WindController

`Environment/WindController.cs`. Also runs in the editor, so the grass moves in the Scene view.

| Setting | Default | In scene | Meaning |
|---|---|---|---|
| Base Strength | 0.35 | | Wind between gusts |
| Gust Strength | 0.75 | | Added at the peak of a gust |
| Gust Frequency | 0.13 | | How often gusts come and go |
| Wind Audio | | Wind | Looping wind sound |
| Min Volume | 0.12 | 0.05 | Volume between gusts |
| Max Volume | 0.5 | 0.2 | Volume at the peak of a gust |

- The wind blows along the object's blue (forward) axis.
- It sets the audio source's volume every frame, so change Min and Max Volume here, not on the audio source.
- It sends `_GraveyardWind` and `_GraveyardWindTime` to the shaders; see [shaders.md](shaders.md).

## WindGrass

`Environment/WindGrass.cs`. Also runs in the editor. The grass has no GameObjects; it is drawn straight to the GPU.

| Setting | Default | In scene | Meaning |
|---|---|---|---|
| Material | | WindGrass | Must use the `Graveyard/Wind Grass` shader |
| Area | 70 x 70 | 104 x 162 | Metres covered, centred on the object |
| Density | 5 | 9 | Clumps tried per square metre |
| Height Range | 0.18 to 0.55 | 0.28 to 0.72 | Blade height in metres |
| Draw Distance | 38 | | Metres, in the Game view only |
| Seed | 7 | | Change it for a different layout |

- It drops a ray from 20 m up at each spot and plants grass only if the first thing hit has a name starting with
  `Ground`. Roofs, paths and graves therefore stay clear with no extra setup.
- Grass is placed once. After moving something in the editor, call `Rebuild()` or change any setting to refresh it.
- Clumps are grouped into 8 m cells, and cells that are out of view or too far away are skipped.

## FlickerLight

`Environment/FlickerLight.cs`. Needs a `Light`.

| Setting | Default | Meaning |
|---|---|---|
| Shimmer | 0.25 | How far the light dips, from 0 to 1 |
| Shimmer Speed | 6 | How fast it wavers |
| Blackouts Per Minute | 0 | Average number of cut-outs; 0 means never |
| Glow Renderer | | Optional: a glowing object to dim along with the light |
| Glow Material Index | 0 | Which of its materials glows |

- The light's Intensity in the Inspector is its full brightness.
- A blackout lasts 0.15 to 1.6 seconds, with a few flashes.
- Glow Material Index depends on the model's material order, so check it after regenerating a model. The mortuary bulbs
  are separate objects with one material each, which avoids the problem.
- The glow only shows if the material's emission is on. See "Glowing materials" in
  [asset-pipeline.md](asset-pipeline.md#glowing-materials).

## SecretDoor

`Environment/SecretDoor.cs`. Needs a `Collider`. The panel sinks into the floor when the player looks at it from close
by and presses `Player/Interact` (E). It opens once and stays open.

| Setting | Default | Meaning |
|---|---|---|
| Reach | 2.5 | How close the player's eyes must be, in metres |
| Drop | 2.28 | How far it sinks. The panel is 2.25 m tall, so it ends just under the floor |
| Duration | 5 | Seconds the slide takes |
| Shake | 0.004 | Sideways judder while moving, in metres |
| Grind Sound | | `Stone_Grind`, on the same object |
| Prompt | Press E to push the stones | Shown while the panel can be opened. Leave empty for no hint |

- `IsOpen` is true from the moment it starts to move. Call `Open()` to trigger it from another script.
- The thud in `Stone_Grind.wav` lands at 5 seconds. If you change Duration, change the sound in `make_sounds.py` too.
- It is only opened by looking straight at it, so a player can walk past without seeing the prompt.
