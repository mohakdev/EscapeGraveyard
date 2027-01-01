# Unholy Grave: designer's guide

How the game fits together, how to change what is there, and how to add new scenes by hand in the Unity editor. Most of it needs no code.

This page is the overview. Every setting of every script is described in [docs/](docs/README.md).

**Contents:** [The game at a glance](#1-the-game-at-a-glance) · [How the story works](#2-how-the-story-works) · [Before you edit](#3-before-you-edit) ·
[Change an existing scene](#4-change-an-existing-scene) · [Add a new story scene](#5-add-a-new-story-scene) · [Add a new Unity scene](#6-add-a-new-unity-scene) ·
[Where to look in the code](#7-where-to-look-in-the-code) · [Testing](#8-testing) · [When something doesn't work](#9-when-something-doesnt-work)

---

## 1. The game at a glance

First-person horror, Unity 6000.6.8f1 with URP. "Scene" means two different things here:

- A **Unity scene** is a file in `Assets/Scenes`. There are four.
- A **story scene** is a part of the story, numbered 0 to 9. Story scenes 1 to 8, and the start of 9, all happen inside `Graveyard.unity`.

```
SampleScene.unity       Scene0.unity         Graveyard.unity                       Ending.unity
main menu        ---->  story scene 0  ----> story scenes 1 to 8, escape   ---->   drive, credits  ----> main menu
      |                 (the house)          (one open map, one save)
      '---- Continue ------------------------------^
```

| Story scene | Where in the Hierarchy | Chapter | State |
|---|---|---|---|
| 0. The knock | `Scene0.unity`: `Scene 0 - The Knock`, `House` | none, nothing is saved | Built |
| 1. Waking up | `Scene 1 - Waking Up`, `Scene 1 - The Rat`, `Mortuary` | 1 | Built |
| 2. The guard room | `Scene 2 - ...` (four objects), `Guardroom`, `Fences/Main Gate Lock` | 2, 3, 4 | Built |
| 3. The necklace | `Scene 3 - Lenora Vane`, `Scene 3 - The Church` | 5 | Built |
| 4. The broken mirror | `Scene 4 - The Page On The Altar`, `Last Tomb` | 5 | Built |
| **5 to 7** | **Nothing yet** | | **To be decided** |
| 8. The devil's skull | `Scene 8 - The Devil's Skull` | 6, 7, 8 | Built, but [nothing leads to it yet](#join-it-to-scene-8) |
| 9. The escape | `Scene 9 - The Escape`, then `Ending.unity`: `Drive`, `Credits` | 8 | Built |

**The folders you will use**

| Folder | What is in it |
|---|---|
| `Assets/Scenes` | The four Unity scenes |
| `Assets/Story/Books` | The words of every book, page and letter |
| `Assets/Prefabs/Interactables` | Cupboards, chests, books and notes, ready to drag in |
| `Assets/Models/Graveyard` | Models, with their `Materials` and `Textures` |
| `Assets/Audio`, `Assets/Audio/Dialogues` | Sounds, and spoken lines |
| `Assets/Scripts` | The code; see [section 7](#7-where-to-look-in-the-code) |

---

## 2. How the story works

Nothing runs the story from the top. The game keeps a **chapter number** and a **list of things that have happened**. Each object watches that list and reacts by itself.

```
the player does something                the story remembers it          other objects react
-------------------------                ----------------------          -------------------
takes the necklace        ---------->    "Taken: Necklace"      ----->   the objective changes
lays it in a vessel      ---------->    "Placed: Necklace"     ----->   a page appears on the altar
takes that page           ---------->    "Taken: Page - ..."    ----->   the last tomb unlocks
```

That list, the chapter and where the player stands are all that is saved.

### The words it remembers

You type these into **After** boxes. They must match exactly, capitals and spaces included. Most are made from **the object's name in the Hierarchy**.

| Words | Remembered when |
|---|---|
| `Taken: <object name>` | A `PickUp`, `KeyItem` or `TornPage` is taken |
| `Unlocked: <object name>` | A locked door or drawer is opened with its key, or a padlock or the pin map is solved |
| `Placed: <item>` | An item is laid in a vessel. `<item>` is Item on its `Offering` |
| `Scared: <object name>` | A jumpscare has happened |
| `Said: <clip name>` | A spoken line has been heard |
| `Been in: ...` | The player walks into a `BeenHere` box. You choose the words |
| Anything | An event calls `StoryKeeper.Remember`. By habit, letters use `Read: <name>` |

### The components that do the work

| Component | What it does for you |
|---|---|
| `StoryKeeper`, on `Story` | Holds the objective of each chapter, and of each step inside one. Can start a chapter |
| `AppearsInStory` | Shows objects, or takes them away, from a chapter on or after something has happened |
| `DoorInStory` | Keeps a door locked until then |
| `BeenHere` | Notices that the player has entered a box |
| `PickUp`, `KeyItem`, `TornPage`, `Readable` | Something to take, a key, a page for the Handbook, something to read where it lies |
| `Offering`, `Vessel` | Laying an item in a vessel on the altar |
| `Dialogue`, on `Story` | The player's spoken lines |
| **On Interact**, on everything usable | An event box: "when the player uses this, also do that" |

### Chapters

The list is `Chapter` in `Assets/Scripts/Story/Story.cs`: 1 `WakingUp`, 2 `LockedGate`, 3 `MissingPage`, 4 `GuardRoom`, 5 `FiveItems`, 6 `Offering`, 7 `DevilsGrave`, 8 `Release`, 9 `Drive`.

**Don't renumber it or squeeze one in.** The numbers are in players' saves. You don't need to: a new story scene is a few new **steps** inside chapter 5, just as scenes 3 and 4 are.

---

## 3. Before you edit

1. **Commit first.** Scene files are huge, and Undo doesn't survive closing Unity.
2. **Leave Play mode before changing anything.** Changes made while playing are lost.
3. **Names matter.** Renaming a `PickUp`, key, lock or scare breaks every After box that uses the old name, and old saves forget it. Search for the old name first.
4. **A copy keeps the names of its children.** Copy a page or an item and the game thinks the player already has it, until you **rename the copy**. This is the easiest mistake to make here.
5. **The Inspector wins over the code.** Changing a default in a script does nothing to objects already in a scene.
6. **Don't edit a generated FBX.** The next export overwrites it. Models come from [Python scripts](docs/asset-pipeline.md).
7. **Don't round odd positions** such as 0.002. They keep surfaces from flickering.
8. **Don't run `Scene8Builder`** (`Assets/Scripts/Editor`). It is a leftover tool, marked temporary, that deletes and rebuilds parts of scene 8, so changes made there by hand would be lost. It has no menu entry, so you can't start it by accident.

---

## 4. Change an existing scene

Click the object, change it in the Inspector, save. Hover over a setting for its explanation.

### Words, sound and objectives

| To change | Where |
|---|---|
| The text of a book, page or letter | Its asset in `Assets/Story/Books`. About 450 characters a page reads best. Pages for the Handbook have **one page** |
| An objective | `Story` > `StoryKeeper`: **Objectives** and **Details** (one per chapter), **Steps** (inside a chapter) |
| A hint such as "Press E to take it" | Prompt on the object |
| A spoken line | `Story` > `Dialogue` > Lines. Put a new clip in `Assets/Audio/Dialogues`, add it **at the end**, and call `Say` with its number, counted from 1 |
| The news on the television | `Scene0.unity`: `House_TV` > `Television` > Reports |
| Names in the credits | `Assets/Text/Credits.txt`, **and** the objects in `Screen/Titles` in `Ending.unity` |

### Places and things

| To change | Do this |
|---|---|
| Where a key or item lies | Move it. To put it in a drawer, make it a **child of the drawer** |
| A lock's number | `Guardroom/Locker Lock` > Code. Then change the clue in `Guard's Log` |
| What a key opens | Key on the drawer's `Openable` or the door's `KeyDoor` |
| When something appears | `AppearsInStory` on its parent. **Behind Their Back** waits until the player looks away |
| When a door unlocks | `DoorInStory` on the door |
| Fog, wind | `Atmosphere/Fog`, `Atmosphere/Wind` |
| A lamp | `Light` for brightness and colour, `FlickerLight` for flicker and blackouts |
| How the player moves | `Player` > `FirstPersonController` |

**When you move something big**, these don't come along by themselves. The details for each building are in [scene.md](docs/scene.md).

- A building: its box in `Atmosphere/Fog`, or it will be foggy inside
- A grave: the keepsakes on it. A wall: the ivy on it. A roof or tree: the crow perches on it, in `Crows/Perches`
- The church and the cult basement: their own ground tile, which has a hole for the stairs
- Anything solid: run **Unholy Grave > Work out the devil's ways**, then read the Console. It says whether the devil can still reach the church and the gate
- Anything also seen in the credits: the ending uses **copies**, in `Assets/Prefabs/Ending/Sets`, which don't follow the graveyard

### Cutscenes

| Cutscene | Object | How to change it |
|---|---|---|
| The knock | `Scene0.unity`: `Scene 0 - The Knock` | A few settings here. The order and most of the timing are in the code: `Prelude.cs` |
| Waking up | `Scene 1 - Waking Up` | Move the numbered objects to change where the player looks. **Looks** has the times and sounds, **Open** the blinks |
| The guard room door | `Scene 2 - The Door Opens` | Settings. **Opening** is drawn to fit the sound |
| The church opens | `Scene 8 .../In The Church/The Church Opens` | Settings |
| The release | `Scene 8 .../The Release` | **Show Moment** slider, and the lists of shots |
| The escape | `Scene 9 - The Escape` | Move the objects in `Eyes`. The hotwiring is on `Hotwiring` |
| The drive | `Ending.unity`: `Drive` | **Show Moment** slider, and the times at the top |
| The credits | `Ending.unity`: `Credits`, `10 The Wreck` to `15 The Gate` | **Show Moment** slider. The cuts follow the music: make one picture longer and another must get shorter |

**Show Moment** shows any second without playing, but it really moves the objects. Drag it back to 0, or don't save.

### Jumpscares

| Scare | Object | Set off by |
|---|---|---|
| Spider | `Mortuary/Spider` | Opening the hatch in Trigger |
| Rat | `Scene 1 - The Rat` | The chapel's light switch, or waiting in the room |
| Ghost among the graves | `Scene 2 - Something Moving` | Looking at it |
| Hand under the cot | `Guardroom/Under The Cot` | Walking up to the Folded Note |
| Ghost behind the player | `Scene 3 - Lenora Vane/Behind You` | Turning round after taking the necklace |
| Ghost from above | `Scene 3 - The Church/Ghost From Above` | A step or two into the church, with the broken mirror |
| At the bars | `Scene 8 .../At The Grave/The Cell` | Taking the skull |

- Each happens once per game. **Fright** or **Strain** is usually how hard it hits; every setting is in [interaction.md](docs/interaction.md) or [scripts.md](docs/scripts.md).
- Their times are mixed into their sound. Change one and the other has to change too.
- **How hard the hunt is:** `Scene 8 .../The Hunt` > **Speed**. The player walks at 3 and sprints at 6 there. His settings are matched to that sprint: if you change it, [change them with it](docs/scripts.md#hunt).

---

## 5. Add a new story scene

Build it **inside `Graveyard.unity`**. Then saving, the Handbook, objectives and doors simply work. Scene 5 is next, so this is the recipe for it.

The example is a scene shaped like 3 and 4: a page asks for an item, the player finds it with a letter beside it, and lays it in a vessel. "Dagger" is only an example, not a decision.

```
Placed: Broken Mirror --> page appears --> Taken: Page - The Dagger --> item can be found
      --> Taken: Dagger --> Read: The Dagger's Letter --> laid in a vessel --> Placed: Dagger --> scene 6
```

**Step 0. Write it down first** in [docs/story.md](docs/story.md): what the player does, what they learn, and which one scare it has.

**Step 1. Make a home for it.** Create an empty object at the top of the Hierarchy, at (0, 0, 0), called `Scene 5 - The Dagger`. Put everything new under it, so the scene is easy to find.

**Step 2. The page that asks for it.**
1. In `Assets/Story/Books`: right-click > Create > Graveyard > Book Text. Write one page.
2. Copy `Scene 4 - The Page On The Altar`. Rename the copy, **and its child**, for example to `Page - The Dagger`.
3. On the child's `TornPage`, drag your text into **Text**.
4. On the parent's `AppearsInStory`: From `FiveItems`, After `Placed: Broken Mirror`. Check that **Objects** holds the new page.
5. Move it where it should lie. Two pages mustn't share a spot.

**Step 3. The item.**
1. Put the model in the world, with a collider. Name it `Dagger`.
2. Add `PickUp`. Set Prompt, Sound and, if you like, Message.
3. If it shouldn't be there earlier, put it under an empty object, and add `AppearsInStory` to **that object's parent**: After `Taken: Page - The Dagger`, Objects the empty object. The component must never sit on something it hides.

**Step 4. The letter beside it.**
1. Copy `Last Tomb/On The Lid/Doctor Marsh's Letter` and rename it, for example to `The Dagger's Letter`.
2. Give it a new Book Text. Leave **Is Letter** on.
3. In its **On Interact** event, change the words after `StoryKeeper.Remember` to `Read: The Dagger's Letter`.

**Step 5. The objectives.** On `Story` > `StoryKeeper` > **Steps**, add these **right after** the one whose After is `Placed: Broken Mirror`, which is empty today. Fill that one in too. All are Chapter `FiveItems`.

| After (one entry for each) | Objective |
|---|---|
| `Placed: Broken Mirror` (exists) | Read the new page |
| `Placed: Broken Mirror`, `Taken: Page - The Dagger` | Find the dagger |
| the above, and `Taken: Dagger` | Read the letter |
| the above, and `Read: The Dagger's Letter` | Take it to the church |
| `Placed: Dagger` | Leave empty until scene 6 exists |

**Order matters:** the game goes through the list from the bottom and uses the first step that fits.

**Step 6. The vessel.** On `Scene 3 - The Church/Five Vessels` there is one `Offering` for each item.
1. Under `Scene 3 - The Church`, make two objects like `Mirror In The Hand` and `Mirror In The Vessel` with your model. Both switched off. The first pivots where the fingers hold it, the second where a vessel's foot is. In both, the model is the first child. In the first one z points out of the fist and y up from the palm. Pose it in the second one as it should lie in the bowl: touching it in two places, with the part the hand holds outside the rim.
2. Right-click the mirror's `Offering` > Copy Component, then Paste Component As New.
3. On the new one set **Item** to `Dagger` (exactly the item's name), Prompt, **Hanging** and **Laid** (your two objects), **Hangs** (its length in metres) and Sound. Leave **Stiff** on for anything that isn't a chain.
4. On all five `Vessel_1` to `Vessel_5`, add the new `Offering` to **Offerings**.
5. To see it in the player's hand on the way there, copy `Player/Player Camera/Held Mirror`, put your model in place of the mirror, and set **After** to `Taken: Dagger` and **Until** to `Placed: Dagger`.

**Step 7. Locks, scares, sound.** Use the recipes below.

**Step 8. Play it**, both straight through and after leaving and choosing Continue; see [Testing](#8-testing). Then update `story.md` and `game-plan.md`.

### Recipes

| You want | Do this |
|---|---|
| **A door locked until something happens** | `DoorInStory` on the door. After: the words. **Opens**: `Drive`, or the door will stand open during the hunt |
| **A locked drawer and its key** | A `KeyItem` with a name of its own. On the drawer's `Openable`: Locked, Key, and a child with a `Keyhole` |
| **A new door** | Copy a similar one with a `HandDoor`. Place it **shut**, with its pivot on the hinge |
| **Something that changes when the player walks in** | A `BeenHere` box with words of your own, and an `AppearsInStory` that waits for them |
| **A spoken line on using something** | On Interact > drag in `Story` > `Dialogue.Say` > the line's number |
| **Start a chapter** | On Interact > drag in `Story` > `StoryKeeper.StartChapter` > the number |
| **A small scare without code** | On the On Interact of a `PickUp`, add: a lamp > `FlickerLight.Fail`; `Player Camera` > `PlayerFear.Scare` with 0.3 to 1; a sound > `AudioSource.Play` |
| **A big staged scare** | Needs a script. Give a programmer `SpiderScare.cs` (leaps out) or `BehindScare.cs` (set off by taking something) as the pattern |
| **A new puzzle or cutscene** | Needs a script. `CodeLock.cs` and `PinMap.cs` are puzzles, `OpensByItself.cs` is the shortest cutscene |

**On Interact runs on every use**, also when a door turns out to be locked. On a `PickUp` that is only once, so it is the safest place for a scare.

### Join it to scene 8

Scene 8 starts when the story remembers `Offered: All Five` and the player is inside the church. Nothing says those words yet. Once the last item can be laid in its vessel, this does it without code:

1. Make an empty object `The Last Offering`. Add `AppearsInStory`: From `FiveItems`, After `Placed: <last item>`.
2. Give it a child, an empty object scaled to fill the inside of the church. Add `BeenHere`: What `Offered: All Five`, From `FiveItems`, Player `Player`.
3. Put the child in the **Objects** of the `AppearsInStory`.

This follows from how the scripts work, but nobody has played it yet, so try it early.

### House rules

- **One scare, one trick.** Something leaping at the face, something at the feet, a hand from below, a far figure coming closer, a ghost from above and a dead man sitting up are all used. Leave quiet minutes after a big one.
- A scare has to fit the line the player says after it.
- Items lie where they belong, with their letter beside them. No treasure boxes.
- The devil doesn't care about the player: no thanks, no gifts, no farewell. His face isn't seen before the car's mirror.
- New models match the ones already here. Compare them side by side.

---

## 6. Add a new Unity scene

Only for a place cut off from the graveyard, such as the house or the drive. **Never for a place the player should save in or walk back to**: the save holds a position but not which Unity scene it belongs to, and Continue always loads `Graveyard`.

**1. Start from a copy of the house.** Its player, screen texts, pause menu and fog don't depend on anything else in it.
1. In the Project window copy `Assets/Scenes/Scene0.unity`, rename it and open it.
2. Delete `House`, `Scene 0 - The Knock` and `Black`.
3. Keep `Player`, `Interaction UI`, `Pause Menu`, `Fog`, `Post Processing` and `Dialogue`. Empty the Lines of `Dialogue`.

**2. Build the place.**
- Floors and walls need colliders. Put `Player` just above the floor.
- Doorways: the player is 1.8 m tall and 0.7 m wide, and steps up 0.35 m.
- Give each building a box under `Fog`: its position is the middle, its scale the size. Up to 16, not turned, not overlapping.
- Leave Unity's own fog **off** (Window > Rendering > Lighting > Environment), or everything is fogged twice.
- Ground needs a name that starts with `Ground` if grass should grow on it.
- Only one `EventSystem`. The Pause Menu brings it.

**3. Know what isn't there.** This kit has no `StoryKeeper`, Handbook, message line or reading screen. Doors, drawers and items work; books, pages, item messages and objectives don't. If the place needs those, build it in `Graveyard.unity` instead.

**4. Add it to the game:** File > Build Profiles > Scene List > Add Open Scenes. A scene that isn't in the list can't be loaded.

**5. Lead there and back.** The way in is a scene name typed into a box:

| From | Setting |
|---|---|
| Main menu, new game | `SampleScene.unity`: `Main Menu` > New Game Scene |
| Main menu, Continue | the same, Game Scene |
| The house | `Scene0.unity`: `Scene 0 - The Knock` > Next Scene |
| The escape | `Graveyard.unity`: `Scene 9 - The Escape` > Next Scene |

The way **out** needs a script, because no ready-made component loads a scene from an event. Ask a programmer for this one. Its `Go` can then be picked in any event box:

```csharp
using UnityEngine;
using UnityEngine.SceneManagement;

public class GoToScene : MonoBehaviour
{
    [SerializeField] string scene = "Graveyard";

    public void Go() => SceneManager.LoadScene(scene);
}
```

For a cut without a loading pause, `NextScene.cs` is what the escape uses.

---

## 7. Where to look in the code

All in `Assets/Scripts`. Each file starts with a summary of what it does.

| Folder | What is in it | Look here for |
|---|---|---|
| (top) | `FirstPersonController`, `PlayerHands`, `PlayerFear`, `GameSettings` | Movement, arms, breathing and the jolt of a scare, options |
| `Interaction` | `Interactable` and everything based on it, books, the shared scares | Anything used with E |
| `Story` | `Story`, `StoryKeeper`, `Handbook`, `Dialogue`, `Offering`, `AppearsInStory` ... | Progress, saving, objectives, pages |
| `Story/Home` | `Prelude`, `Television`, `DoorKnocks`, `Attacker` | Scene 0 |
| `Story/Skull` | `ChurchOpens`, `PinMap`, `DigSite`, `Release`, `Hunt`, `DeathScreen` ... | Scene 8 |
| `Story/Ending` | `Escape`, `Hotwire`, `Drive`, `Ending`, `CreditShot` ... | Scene 9 |
| `Environment` | `Crow`, `CricketChorus`, `WindController`, `GraveyardFog`, `FlickerLight`, `Flashlight` | Mood |
| `Menu` | `MainMenu`, `PauseMenu`, `OptionsMenu` | Menus |
| `Editor` | `PlayThe...` | The [Unholy Grave menu](#8-testing) |

**To find the script behind something:** click the object, look at its components, and double-click the name in the Script box.

**Four things every script here agrees on**

| Rule | In code |
|---|---|
| Something usable is an `Interactable`, with a `Prompt` and a `Use()` | `Interactable.cs` |
| What must survive a reload is told to the story. In `Start`, an object looks there and sets itself up to match | `Story.Set("...")`, `Story.Has("...")` |
| A cutscene takes the controls away, and always gives them back, also when it is cut short | `player.InputBlocked`, `interactor.Allowed` |
| Nothing starts while the player reads, speaks or is in a cutscene | `BookReader.IsOpen`, `Dialogue.IsTalking`, `player.InputBlocked` |

---

## 8. Testing

**Start in the middle of the game** with the **Unholy Grave** menu at the top of the editor. It never touches your save.

| Menu entry | Starts at |
|---|---|
| Play the necklace from ... | Scene 3: the grave, or the church door |
| Play the mirror from ... | Scene 4: the page, the last tomb, or the church door with the mirror in hand |
| Play the devil's skull from ... | Scene 8, in seven places |
| Play the ending from ... | The gate, the drive or the credits |

- **For scene 5**, use "Play the mirror from the church door" and lay the mirror down. A programmer can add an entry for the new scene by copying `PlayTheMirror.cs`. The lists of what has already happened are at the top of `PlayTheEnding.cs`; new items belong in `BeforeTheRoom` too, or scene 8 will start without them.
- **Play on `Graveyard.unity`** starts a new game at scene 1, and its first save **replaces your save**. To skip the waking up, untick Play On Start on `Scene 1 - Waking Up`, and tick it again before you commit.
- **To test saving**, start from `SampleScene.unity`, play, leave through the pause menu, and choose Continue. Test every new item and scare this way: it must not come back.
- **The save** is `save.json` in Unity's persistent data folder. It is plain text: open it to see exactly which words the story has remembered, or delete it to start clean.
- **In the house**, hold E to skip to the graveyard.

**Before you call a scene finished**

- [ ] It plays from start to end, and again after Continue at every step
- [ ] Every new `PickUp`, page, lock and scare has a name of its own
- [ ] The objective is right at every step, and in the Handbook (Tab)
- [ ] The Console shows no errors
- [ ] Nothing solid was moved, or the devil's ways have been worked out again
- [ ] `docs/story.md` and `docs/game-plan.md` are up to date

---

## 9. When something doesn't work

| What you see | Most likely |
|---|---|
| A copied page or item isn't there | It still has the old name, so the story thinks it has been taken. Rename it |
| Something never appears | The words in After don't match exactly, or `AppearsInStory` sits on the object it hides, or the chapter in From hasn't started |
| The objective doesn't change | A later step in the list fits as well, or the words don't match. Compare them with `save.json` |
| No hint when pointing at something | No collider, something solid in front of it, or it is out of reach (2.6 m; 1.5 m for doors and switches) |
| The item can't be laid in a vessel | Item on the `Offering` isn't the item's exact name, or the vessel doesn't list that `Offering` |
| A scare doesn't happen | It happens once per game. Start again, or check its chapter and area: select it to see the box |
| A door won't stay unlocked | `DoorInStory` decides, not the Locked box |
| A page gives an error when taken | There is no Handbook in that Unity scene |
| It is foggy inside a building | Its box under `Fog` is missing or in the wrong place |
| Grass grows through the floor | The floor's name starts with `Ground`, or it has no collider |
| The devil gets stuck, or walks through something new | Run Work out the devil's ways again |
| The next scene doesn't load | It isn't in the Scene List, or its name is misspelt |
| The game stands still | Unity was in the background. Click the Game view |

---

**More detail:** [story](docs/story.md) · [what is left to build](docs/game-plan.md) · [the map](docs/scene.md) · [things to use](docs/interaction.md) · [every script](docs/scripts.md) ·
[shaders](docs/shaders.md) · [models and textures](docs/asset-pipeline.md)
