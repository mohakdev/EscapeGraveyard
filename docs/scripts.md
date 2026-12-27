# Scripts

All scripts are in `Assets/Scripts`. "Default" is the value in code; the value saved in `Graveyard.unity` wins, and is
shown where it differs.

| Script | Goes on | Job |
|---|---|---|
| [FirstPersonController](#firstpersoncontroller) | `Player` | Walking, sprinting, jumping, looking |
| [PlayerHands](#playerhands) | `Player Camera/Hands` | Sways the first-person arms |
| [PlayerFear](#playerfear) | `Player Camera` | Breathing, panting, heartbeat, and the jolt of a jumpscare |
| [Flashlight](#flashlight) | `Player Camera/Flashlight` | The torch, and "is this point lit?" checks |
| [Crow](#crow) | Each `Crows/Crow_n` | Perching, flying and cawing |
| [WindController](#windcontroller) | `Atmosphere/Wind` | One wind for the grass and the sound; knows when the player is under a roof |
| [CricketChorus](#cricketchorus) | `Atmosphere/Crickets` | Crickets in the grass around the player |
| [WindGrass](#windgrass) | `Atmosphere/Wind Grass` | Scatters and draws the grass |
| [FlickerLight](#flickerlight) | Lamps, lanterns, candles, furnace | Shimmer and blackouts |
| [SecretDoor](#secretdoor) | `Church_SecretDoor` | The wall panel that hides the crypt |
| [WakeUpScene](#wakeupscene) | `Scene 1 - Waking Up` | The opening cutscene |
| [Interaction scripts](interaction.md) | Drawers, doors, books, camera, spider | Facing things and using them; the spider jumpscare |

How they connect:

```
Flashlight.IsLighting() <---- Crow (caws when lit)
WindController ---- global shader values ----> WindGrass.shader (bends the blades)
WindController.Gust, .Openness ----> CricketChorus (quieter in gusts, silent indoors)
PlayerInteractor ----> Interactable (Openable, Readable, SecretDoor)
Openable ----> SpiderScare (jumpscare on first opening) ----> PlayerFear.Scare()
Readable ----> BookReader ----> FirstPersonController.InputBlocked
Flashlight's Light ----> PlayerHands (arms trail with the beam; hand light on and off)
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
- `InputBlocked`: while true the player can't walk, jump or look, but still falls. The reading screen uses it; cutscenes can too.
- `TurnTowards(point, maxDegrees)` turns the view towards something while input is blocked. The front door uses it.
- It throws an error at startup if the `Move`, `Jump` or `Sprint` action is missing from the `Player` map.

## PlayerHands

`PlayerHands.cs`, on the `Hands` object (`FirstPerson_Arms`) under the camera. The right hand holds the torch.

| Setting | Default | Meaning |
|---|---|---|
| Controller | | The player's `CharacterController`, read for speed and falling |
| Flashlight | | The arms trail quick turns by half as much as the beam does |
| Spill | | `Hand Light`, a small light that shows the hands. On only while the flashlight is on |
| Free Hand | | `Arm_L`, which also swings forward and back |
| Stride Length | 2.6 | Metres per full left-right step |
| Step Sway | 0.006 | Size of the swing, in metres |
| Breathing | 0.0012 | Size of the idle movement, in metres |
| Max Lag | 6 | Most the arms trail behind the view, in degrees |

- The model is real size but the object is scaled to 0.5 around the eye. It looks the same on screen, and the hands stay
  inside the player's collider so they can't poke through walls. Keep its local position at zero.
- The arms cast no shadows.
- `Lowered` drops them out of view, 0 to 1, for cutscenes.

## WakeUpScene

`Story/WakeUpScene.cs`, on `Scene 1 - Waking Up`. Plays the opening described in [story.md](story.md#scene-1-waking-up), then hands
over to the player.

| Setting | Default | In scene | Meaning |
|---|---|---|---|
| Play On Start | on | | Off starts with the player standing |
| Hold To Skip | 1 | | Seconds of holding E that skip it. 0 turns skipping off |
| Eyelids | | `Lids` | Full-screen image with the `Eyelids` material |
| Open | | | Curve of how open the eyes are, over seconds. Dips are blinks |
| Blur Time | 8 | | Seconds until the blur has cleared |
| Looks | | 6 | Where the eyes go, in order: Pose, Move Time, Hold Time, Sound. The last has no Pose, which means standing |
| Player, Interactor, Hands, Flashlight | | | Held back during the scene |
| Fear | 0.4 | | Starting [fear](#playerfear), for the breathing |
| Ringing | | `Wake_Ringing` | Played while the eyes are shut |
| Steady Lamps | | `Cold Storage Lamp` | Lamps that must not black out during the scene |
| On Started, On Finished | | | Events, for voices and what comes next |

- `Player` must be placed where the scene ends, standing beside the slab. The camera moves; the player's body doesn't.
- The blur is a post-processing volume made when the scene starts and removed when it ends.

## PlayerFear

`PlayerFear.cs`, on `Player Camera`. Breath follows whichever is higher: `Fear` (0 to 1) or tiredness from running.

| Breathlessness | What is heard |
|---|---|
| 0 | Quiet breathing (Calm Volume) |
| Up to 0.4 | Heavy breathing, getting louder |
| 0.4 to 0.75 | Changes over to panting |

Fear also brings in the heartbeat, faster the more frightened the player is.

**`Scare(float strength)`** is the jolt for any jumpscare: call it the moment it lands. The view shakes and snaps inwards, its
edges go dark red and warped, then the player gasps, pants and slowly calms down. `SpiderScare` uses it. For unease without a jolt, set `Fear`.
`Jolt(strength)` is the blow to the view alone, for each hit after the first.

| Setting | Default | Meaning |
|---|---|---|
| Running Speed | 5 | Faster than this tires the player. Walking is 4, sprinting 7 |
| Tire Time, Recover Time | 6, 9 | Seconds of running until fully out of breath, and to recover |
| Calm Time | 16 | Seconds for a full scare to wear off |
| Heavy Breath, Panting, Heartbeat, Gasp | | Sound clips, the first three loop |
| Calm, Breath and Heart Volume | 0.1, 0.5, 0.6 | Set Calm Volume to 0 for silence at rest |
| Gasp Delay | 1.9 | Seconds after the scare lands until the gasp, so the scare's own sound doesn't cover it |
| Shake Angle, Shake Distance, Shake Time | 9, 0.035, 1.1 | Degrees, metres, seconds |
| Knock Angle | 13 | Degrees the head is knocked back |
| Zoom Kick | 14 | Degrees the field of view snaps inwards |
| Vision Time | 3 | Seconds the red edges take to clear |

- The shake is added just before the frame is drawn and taken off before the next `Update`, so it never moves the aim.
- The sound sources and the `Fear Vision` post-processing volume are made when the game starts.

## Flashlight

`Environment/Flashlight.cs`. Needs a `Light`, and must be a child of the camera because it follows its parent.

| Setting | Default | Meaning |
|---|---|---|
| Toggle Key | F | Turns the light on or off |
| Follow Speed | 12 | How quickly the beam catches up with the camera |
| Full Power Distance | 7 | Closer surfaces get less light, so they don't wash out |
| Minimum Power | 0.0005 | Lowest brightness, as a fraction of full |

The light sits at the front of the torch model, just ahead of the hands, so the beam never lights them from behind. If you
move it back, the hands will glare white. Distance is measured from the light itself.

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
| Wind Audio | | `Wind_Bed` | Steady wind that never stops |
| Min Volume | 0.12 | 0.16 | Its volume between gusts |
| Max Volume | 0.5 | 0.34 | Its volume at the peak of a gust |
| Gust Audio | | `Wind_Gust` | Howling layer that swells with each gust |
| Gust Volume | 0.35 | 0.5 | Its volume at the peak of a gust |
| Indoor Volume | 0.4 | | Loudness under a roof, as a fraction of outdoors |
| Indoor Cutoff | 450 | | Under a roof, sound above this many Hz is cut |

- The wind blows along the object's blue (forward) axis.
- It sets both audio sources' volumes every frame, so change the volumes here, not on the audio sources.
- The two loops last 41 and 35 seconds, so the mix takes about 24 minutes to repeat.
- **Under a roof:** a ray goes straight up from the camera. If it hits anything other than a tree, the wind fades down and is
  muffled by the `AudioLowPassFilter` on the same object, over about a second.
- Other scripts can read `WindController.Gust` (0 to 1) and `WindController.Openness` (1 outdoors, 0 under a roof).
- It sends `_GraveyardWind` and `_GraveyardWindTime` to the shaders; see [shaders.md](shaders.md).

## CricketChorus

`Environment/CricketChorus.cs`. Creates its own 3D audio sources when the game starts. Needs a player tagged `Player`.

| Setting | Default | Meaning |
|---|---|---|
| Songs | | `Cricket_A`, `_B`, `_C`, shared out between the crickets |
| Crickets | 6 | How many there are |
| Volume | 0.22 | Loudest a cricket gets |
| Distance | 7 to 20 | How far from the player one settles, in metres |
| Hush Distance | 4.5 | It goes quiet when the player is closer than this |
| Sing Time | 14 to 40 | Seconds of song |
| Rest Time | 4 to 16 | Seconds of silence between songs, and after being disturbed |

- Crickets only settle on objects whose names start with `Ground`, like the grass.
- One left more than 30 m behind moves to a new spot near the player.
- They get quieter in strong gusts and can't be heard under a roof.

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

`Steady`, set from scripts, stops the blackouts but not the shimmer. `Out` puts the lamp out until it is set back.

## SecretDoor

`Environment/SecretDoor.cs`. An [Interactable](interaction.md). The panel sinks into the floor when the player uses it. It
opens once and stays open.

| Setting | Default | Meaning |
|---|---|---|
| Drop | 2.28 | How far it sinks. The panel is 2.25 m tall, so it ends just under the floor |
| Duration | 5 | Seconds the slide takes |
| Shake | 0.004 | Sideways judder while moving, in metres |
| Grind Sound | | `Stone_Grind`, on the same object |
| Prompt | Press E to push the stones | Leave empty for no hint |

- `IsOpen` is true from the moment it starts to move. Call `Open()` to trigger it from another script.
- The thud in `Stone_Grind.wav` lands at 5 seconds. If you change Duration, change the sound in `make_sounds.py` too.
