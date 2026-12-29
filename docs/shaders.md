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

## Graveyard/Ground Mist

`GroundMist.shader`, for the `Atmosphere/Ground Mist` particles.

| Property | Meaning |
|---|---|
| Colour | Tint, multiplied by the particle colour |

- Each particle is a soft round puff worked out in the shader, so it needs no texture.
- Puffs fade out between 5 m and 1 m from the camera, so mist never pops in the player's face.
- It is unlit: lamps and the flashlight don't brighten it.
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

## Eyelids

`Assets/Shaders/Eyelids.shader`, used by `Assets/UI/Eyelids.mat` on a full-screen UI image. Black except for an eye-shaped gap.

| Property | Meaning |
|---|---|
| Lid Colour | Near black |
| Open (`_Open`) | 0 shut, 1 the whole screen shows. `WakeUpScene` drives it on its own copy of the material |
| Edge Softness | Width of the soft edge |
