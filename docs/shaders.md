# Shaders

Hand-written URP shaders in `Assets/Shaders`.

## Graveyard/Wind Grass

`WindGrass.shader`, drawn by the [WindGrass](scripts.md#windgrass) script.

| Property | Meaning |
|---|---|
| Root Colour | Colour at the ground |
| Tip Colour, Dry Tip Colour | Each clump's tip is a random mix of these two |
| Bend Amount | Multiplies how far blades lean |

[WindController](scripts.md#windcontroller) sets two global values:

| Global | Contents |
|---|---|
| `_GraveyardWind` | x and z: wind direction; w: current strength |
| `_GraveyardWindTime` | A clock that runs faster in stronger wind |

- Bending combines a broad wave rolling downwind with a small flutter on each blade. It grows with the square of the
  height up the blade, so roots stay still. The mesh stores that height in `uv.y` (0 at the root, 1 at the tip).
- Lit by the main light and additional lights, with shadows, so the flashlight and lamps light it. [Graveyard/Fog](#graveyardfog) adds the fog.
- The `DepthOnly` and `DepthNormals` passes use the same bending function. Change the motion in `WindPosition` so all
  passes stay in step.
- There is no shadow caster pass: grass receives shadows but doesn't cast them.

## Graveyard/Fog

`GraveyardFog.shader`, drawn over the finished picture before post-processing. It replaces Unity's fog, which can't be kept out of
buildings, and looks the same outdoors.

- For each pixel it works out how much of the straight line from the camera is outside the buildings, and fogs only that part.
  The sky is left alone, as Unity does.
- `FogFree.hlsl` holds the box maths, shared with Ground Mist. [GraveyardFog](scripts.md#graveyardfog) sets the values.
- It runs as the renderer feature **Graveyard Fog** on `PC_Renderer` and `Mobile_Renderer`, with the material
  `Assets/Settings/GraveyardFog.mat`. It needs the depth texture. A new renderer needs both this feature and Ground Mist, in that order.
- It costs about 0.5 ms at 1080p on the Mac it was measured on, and 1 ms in the thick mist of the wood.

## Graveyard/Night Sky

`NightSky.shader`, on `Assets/Settings/GraveyardSky.mat`, the sky of `Graveyard.unity`. It is Unity's six-sided skybox with a moon behind the clouds. `Ending.unity` still uses `HorrorSky`, which has the same clouds and no moon.

| Property | Meaning |
|---|---|
| Colour, Exposure, Rotation, six sides | As in Unity's own six-sided skybox |
| Its face | `Textures/Moon.png`: grey, and the disc in alpha |
| Moon: Colour, Glow in the clouds | The pale moon, and its light in the clouds round it |
| Clouds drifting over it | How much the thin cloud that crosses it hides |
| Blood: Colour, Glow in the clouds, Clouds | The same once it has turned. Clouds is multiplied with their own colour |

[BloodMoon](scripts.md#bloodmoon) sets two global values:

| Global | Contents |
|---|---|
| `_GraveyardMoon` | xyz: the way to the moon; w: the sine of half its width. 0 is no moon, which is what a scene without the script gets |
| `_GraveyardBlood` | 0 pale, 1 red. Ground Mist reads it too |

- The moon is worked out per pixel from the direction, so it is always round and never crosses a seam of the sky.
- The red comes in from one side, over the bright and dark parts of its face at different times, with a dark edge.
- It needs all six passes, in that order: Unity draws one side of the sky with each.

## Graveyard/Ground Mist

`GroundMist.shader`, for the `Atmosphere/Ground Mist` particles.

| Property | Meaning |
|---|---|
| Colour | Tint, multiplied by the particle colour |

- Each particle is a soft round puff worked out in the shader, so it needs no texture.
- Puffs fade out between 5 m and 1 m from the camera, so mist never pops in the player's face.
- It is unlit: lamps and the flashlight don't brighten it. `_GraveyardBlood` turns it red, as [BloodMoon](scripts.md#bloodmoon) says.
- It thins out within 0.6 m of a building and never shows inside one.
- Its pass has its own name, `GroundMist`, so only the renderer feature **Ground Mist** draws it, after the fog. Without that feature
  there is no mist.

## Graveyard/Ink

`Ink.shader`, for the lettering in the credits. Used by `Assets/UI/Ink.mat` (the names) and `InkRoll.mat` (the roll), on UI texts and images.

| Property | Meaning |
|---|---|
| Tint | Multiplied by the text's own colour |
| Soaked In (`_Soak`) | 0 nothing yet, 1 all there. The heart of each stroke comes first, in uneven patches |
| Dried Out (`_Dry`) | 0 all there, 1 gone, in the same patches |
| Patch Size | Size of the patches, in units of the canvas. 34 |
| Uneven Ink | How much thinner the ink is in places. 0.3 |
| Fade At Top And Bottom | For the roll: how much of the screen's height the lines fade over. 0 is off |

[CreditTitle](scripts.md#credittitle-and-creditroll) drives Soaked In and Dried Out on copies of the material.

## Graveyard/TV Screen

`TvScreen.shader`, on the picture tube of the television in `Scene0`. [Television](scripts.md#television) drives a copy of the material.

| Property | Meaning |
|---|---|
| `_MainTex` | The picture |
| `_Caption` | Laid over it, with transparency |
| `_Ticker`, `_TickerSpeed` | The strip that runs along the bottom, and how fast |
| `_Power` | 0 off, 1 on. In between the picture is a bright line that opens up |
| `_Snow` | 0 a good picture, 1 nothing but snow |
| `_Roll`, `_Tear` | How far the picture has slipped upwards, and how much its lines are torn sideways |
| `_Bright`, `_Glass` | Brightness of the picture, and the colour of the tube when it is off |

## Graveyard/Backlit

`Backlit.shader`, for the curtain (`Curtain.mat`) and the frosted pane in the front door (`DoorGlass.mat`). [LitFromBehind](scripts.md#litfrombehind) drives a copy of the material.

| Property | Meaning |
|---|---|
| `_BaseMap`, `_BaseColor` | The cloth or glass, lit by the lamps in the room |
| `_Glow`, `_GlowPlace` | Light from outside, and where it is brightest: middle x and y, width and height, in parts of the surface |
| `_Sweep`, `_SweepPlace` | The same for headlights |
| `_Shape`, `_ShapePlace`, `_ShapeStrength` | A shadow on it: the picture, its middle x and y, width and height, and how dark |
| `_Frost` | 1 for ribbed glass, which breaks up the shadow. 0 for cloth |

The surface's texture coordinates have to run from 0 to 1 over the whole curtain or pane. The two halves of the curtain share one set.

## Eyelids

`Assets/Shaders/Eyelids.shader`, used by `Assets/UI/Eyelids.mat` on a full-screen UI image. Black except for an eye-shaped gap.

| Property | Meaning |
|---|---|
| Lid Colour | Near black |
| Open (`_Open`) | 0 shut, 1 the whole screen shows. `WakeUpScene` drives it on its own copy of the material |
| Edge Softness | Width of the soft edge |
