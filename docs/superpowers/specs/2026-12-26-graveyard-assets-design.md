# Graveyard asset set: design

**Intent:** a matching set of environment models for a ground-level graveyard escape game (Unity 6, URP).

**Approaches:** stylized low-poly (picked: suits scripted modelling, fast to render) vs realistic (needs sculpting and photo textures).

**Art direction (all assets):** chunky, slightly crooked low-poly; muted moonlit palette; flat-shaded; one shared
hand-painted-style tileable texture set (base colour + normal) at a uniform texel density. 1 unit = 1 m.

**Models (FBX):**
- Graveyard: assembled ~40x40 m walled plot. Separate fence, gate, dead tree and grave mound files.
- Church: ~14 m to top of steeple, bell tower, arched windows, separate hinged door, walk-in empty interior.
- Tombstones: rounded, square, cross, obelisk, broken, leaning.
- Pavement: straight, corner, T-junction, crossing, end; snap together.
- Ground: 10x10 m uneven tile with matching edges, plus a flat version.

**Constraints:** named materials, sensible pivots, Unity orientation, existing scene untouched.
**Non-goals:** gameplay code, colliders, LODs, church furniture.
**Checks:** preview renders, dimension/edge checks, import in a copy of the Unity project.
