# Shaders

Both are hand-written URP shaders in `Assets/Shaders`.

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
- Lit by the main light and additional lights, with shadows and fog, so the flashlight and lamps light it.
- The `DepthOnly` and `DepthNormals` passes use the same bending function. Change the motion in `WindPosition` so all
  passes stay in step.
- There is no shadow caster pass: grass receives shadows but doesn't cast them.

## Graveyard/Ground Mist

`GroundMist.shader`, for the `Atmosphere/Ground Mist` particles.

| Property | Meaning |
|---|---|
| Colour | Tint, multiplied by the particle colour |

- Each particle is a soft round puff worked out in the shader, so it needs no texture.
- Puffs fade out between 5 m and 1 m from the camera, so mist never pops in the player's face.
- It is unlit: lamps and the flashlight don't brighten it.

## Eyelids

`Assets/Shaders/Eyelids.shader`, used by `Assets/UI/Eyelids.mat` on a full-screen UI image. Black except for an eye-shaped gap.

| Property | Meaning |
|---|---|
| Lid Colour | Near black |
| Open (`_Open`) | 0 shut, 1 the whole screen shows. `WakeUpScene` drives it on its own copy of the material |
| Edge Softness | Width of the soft edge |
