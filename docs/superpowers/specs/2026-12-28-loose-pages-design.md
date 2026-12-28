# The Handbook stays put, the rest is loose pages

Approved 2026-12-28. **Replaced the same day** by [the Handbook on Tab](2026-12-28-handbook-on-tab-design.md). The page by the gate and the open guard room are still as below.

**Why.** Carrying a book that grows pages was more system than the story needs. The player reads the Handbook once, and torn pages lead them on.

**What was agreed**

- The Handbook is back on the coffin store workbench, its first place. E reads it, any number of times. Nothing is carried and Tab does nothing.
- One torn page is stuck to the pillar beside the main gate. It joins the texts of the old pages 2 and 3, and sends the player to the guard room.
- That page appears only once the gate has been tried ("that didn't work"), and while the player isn't looking at it.
- The guard room door isn't locked. Its key goes, and so does the grave with the lantern, cap and page.
- The locker keeps its number lock. The five offerings are loose pages, read there.
- Esc shows the current objective, and the five items once their page has been read.

**Approaches**

- *Pages read where they are found* (chosen): uses `Readable`, which every other note uses already.
- *Pages collected into a list*: the carried book again under another name.

**Accepted:** the locker can be solved before the gate has been tried. The story then skips to the five offerings.

**Plan**

1. `Handbook` becomes a `Readable` that says "NoBelief" when first closed. `StoryKeeper` and `ObjectiveLine` forget about it.
2. `AppearsInStory` can wait until the player looks away. `PauseMenu` shows the objective.
3. Scene: move the book, put up the page, make the locker's pages a `Readable`, free the guard room door, remove the grave scene.
4. Remove the `Handbook` input action. Play it through, then update the docs.
