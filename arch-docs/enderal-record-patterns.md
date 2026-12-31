# Enderal SE record patterns — known-good archetypes and the traps

A field guide to record shapes that **actually work in-game**, and the plausible-looking ones that
silently don't. Every entry here cost someone a build-deploy-launch-test cycle to discover.

**Why this file exists.** An Enderal plugin can be perfectly valid — Spriggit deserializes it, xEdit
reports no errors, the Creation Kit opens it — and still do nothing at all when you play. The engine
has a large set of unwritten rules about which field combinations are live and which are inert. None
of them produce an error message. The only feedback is "I pressed the button and nothing happened,"
twenty minutes after you started the game.

Enderal runs the **SkyrimSE engine**, so every engine-level rule below is inherited from Skyrim and
holds unchanged. What does *not* carry over is Enderal's **design**: progression, crafting, lighting
and the character UI are SureAI's own. §0 covers the Enderal-specific traps; §1 onward is the engine.

> **This file is about record *shapes*. For how Enderal's *systems* work — the two-ESM structure,
> memory trees and affinities, repurposed ActorValues, the crafting and lighting inventories — see
> [`enderal/`](enderal/), starting with
> [`enderal/plugin-architecture.md`](enderal/plugin-architecture.md).**

**How to use it:**

- **Before authoring a patch**, find the closest archetype below and copy its shape. Prefer a proven
  pattern over an invented one — the failure mode for invented mechanics is silence, not an error,
  so you pay for the experiment in full test cycles.
- **Before shipping**, run the checklist at the bottom, or ask the `spriggit-formkey-auditor`
  subagent to scan for these anti-patterns.
- **When something doesn't fire in-game**, read the anti-pattern column first. It is usually there.

Confidence is marked per entry:
**[verified]** — observed on this machine's Enderal install, or observed failing and then fixed in a
real playthrough in this project's lineage.
**[community]** — long-established Skyrim-engine modding knowledge, not independently re-tested here.

---

## 0. Enderal-specific — read this before the engine sections

### 0.1 A patch is a forwarding problem, not an authoring problem

Most records this repo touches already exist and are already overridden by somebody. The override
you write **replaces the whole record**, not the field you changed. Every field you did not
deliberately set is silently reverted to whatever your copy happened to contain.

> **Anti-pattern: overriding a record copied from the wrong source.** Copy an Enderal record from
> `Enderal - Forgotten Stories.esm` when the list's winning version comes from a combat overhaul,
> and your bugfix patch quietly undoes the entire overhaul for that record. It builds clean, xEdit
> is happy, and the regression shows up as "the combat mod stopped working on wolves".
> **Fix:** copy from the **winning** plugin in the list's load order, then apply your delta. Load the
> whole list in xEdit (`-EnderalSE`) and read the conflict column before you copy anything.

**Rule:** a patch's master list is a design statement. If your `RecordData.yaml` doesn't master the
mod whose change you are forwarding, you are not forwarding it.

### 0.2 Vanilla perk trees are invisible in Enderal **[verified]**

Enderal's character sheet is a custom menu (`_00E_Game_SkillmenuSC`, a ReferenceAlias script
registered for `"Journal Menu"`), and its *talents* are three-tier **Perks** paired with
**WordOfPower** unlocks, read back through `_00E_TalentLibrary`:

```papyrus
int Function GetPlayerTalentLevel(Perk Perk01, Perk Perk02, Perk Perk03) Global
    if Player.HasPerk(Perk03)
        return 3
    ...
```

> **Anti-pattern [verified]: adding a perk to a vanilla Skyrim perk tree.** The perk exists, the
> entry points work if something grants it — but there is no UI in which the player can ever see or
> buy it, because Enderal never draws the vanilla tree. The mod appears to do nothing.
> **Fix:** attach new combat behaviour to an existing Enderal talent perk, to a keyword on the
> weapon/armor, or to a spell/ability you grant directly. Do not build progression UI.

### 0.3 Skyrim lighting/weather mods are not drop-ins **[verified]**

SureAI, in Enderal's own readme: *"since Enderal changes all light settings, no ENB preset made for
Skyrim would produce adequate lighting in Enderal. Furthermore, ENB mods may deactivate fadeouts in
cutscenes, leading to visual bugs."*

> **Consequence for the visuals pillar:** an imported weather/lighting mod needs an Enderal-specific
> reconciliation pass, and **cutscene fades are the regression to test for** — Enderal is full of
> scripted cutscenes and a broken fade reads as a hang, not as a visual bug.

### 0.4 Check `E - Update.bsa` before believing an asset **[verified]**

Enderal's archives load in order and `E - Update.bsa` is last, so it **overrides** the earlier
`E - Meshes.bsa` / `E - Textures*.bsa`. A mesh or texture you extracted from the wrong archive is a
mesh the game is not using.

### 0.5 Never master a DLC **[verified]**

`Dawnguard.esm`, `HearthFires.esm` and `Dragonborn.esm` are present in Enderal's `Data/` but are not
in `plugins.txt` and are not mastered by Enderal's ESM. Mutagen's implicit base-master list for
`EnderalSE` *does* include them, so **Spriggit will not warn you**. The game will simply not load a
plugin that masters one. See [`enderal/install-and-engine.md`](enderal/install-and-engine.md) → "Masters".

---

## 1. Spells and Magic Effects

### Delivery and casting type must match how the effect reaches its target

| Intent | Casting Type | Delivery | Notes |
|---|---|---|---|
| Passive always-on bonus (an "ability") | `ConstantEffect` | `Self` | The standard boon/perk-carrier shape. Duration 0. Added with `AddSpell`. |
| Player-activated, once per day | `FireAndForget` | `Self` | A **Greater Power**. `Spell.Type = Power`. |
| Player-activated, unlimited uses | `FireAndForget` | `Self` | A **Lesser Power**. `Spell.Type = LesserPower`. |
| Effect applied to another actor at range | `FireAndForget` | `Aimed` | **Requires a Projectile on the MGEF.** |
| Effect applied to whoever you touch | `FireAndForget` | `Touch` | No projectile needed. |
| Radius effect around the caster | `ConstantEffect` | `Self` + Cloak archetype | See §1.2. |

> **Anti-pattern [verified]: an `Aimed` spell with no projectile.**
> The spell casts, the animation plays, magicka is spent — and nothing ever arrives at the target,
> because `Aimed` delivery is implemented by firing a projectile and there isn't one. This is
> especially insidious for effects like *force the target to flee*, where you stand there watching an
> enemy calmly not fleeing with no indication why.
> **Fix:** either attach a Projectile to the MGEF, or restructure so the *victim* self-casts the
> effect (script: `victim.DoCombatSpellApply(fleeSpell, victim)` or `victim.AddSpell(...)`), which is
> usually what you actually wanted for a debuff.

> **Anti-pattern [verified]: using a Greater Power where you meant scaling or repeatable use.**
> `Spell.Type = Power` is hard-gated to once per game day by the engine. If the design says "costs a
> resource" or "usable whenever the condition is met," you want `LesserPower` plus your own gating
> condition — otherwise the mechanic appears broken the second time the player tries it.

### 1.2 Cloak effects always need a cooldown gate

The cloak pattern is: an ability (`ConstantEffect`/`Self`) whose MGEF uses
`MagicEffectCloakArchetype` and points at a **proc spell**; the engine re-applies that proc spell to
every actor in the radius **on a repeating tick**, not once on entry.

```
<Ability Spell>  ConstantEffect / Self, magnitude = radius
  └── <Cloak MGEF>  MagicEffectCloakArchetype, Association -> <Proc Spell>
        └── <Proc Spell>  FireAndForget / Contact (or Self, cast on the victim)
              ├── <Real Effect MGEF>   conditions: cooldown marker ABSENT (+ any filters)
              └── <Cooldown Marker MGEF>  Script archetype, no script, duration = cooldown
```

> **Anti-pattern [verified]: a cloak proc with no cooldown marker.**
> The real effect re-fires on every cloak tick. A "heal a nearby ally" boon becomes an infinite heal;
> a "chance to frighten" becomes a permanent stunlock; a counter becomes a rapidly incrementing one.
> It reads as a wildly overpowered bug rather than a subtle one.
> **Fix:** add a second MGEF to the proc spell that does nothing but exist for `duration` seconds,
> and put `HasMagicEffect(<marker>) == 0` in the real effect's conditions. The marker's *only* job is
> to answer "have I fired recently?"

Enderal uses this shape itself — `_00E_A1_OnslaughtCloakSC` and its dummy/impact companions are a
worked example in `ScriptsEnderal.zip` worth reading before you build one. **[verified]**

### 1.3 A Script-archetype MGEF with no script attached is decoration

`MagicEffectArchetype: Script` tells the engine "the behaviour lives in an attached Papyrus script."
If `VirtualMachineAdapter` is empty, the effect has **no behaviour at all** — it only contributes its
name, description and duration to the active-effects UI.

This is a legitimate and common technique — it is how you show a status or a cooldown marker in the
UI — but it is a trap when someone reads the description text and assumes the mechanic is
implemented. **[verified]** in this project's lineage, an entire set of "tenets" was cosmetic for a
long time because the enforcement actually lived, hardcoded by index, inside a third-party mod's
compiled `.pex`.

**Rule:** if a MGEF's description promises a mechanic, either attach a script that implements it, or
record in this repo's notes that it is display-only and where the real logic lives.

### 1.4 A weapon enchantment's EnchantArt needs an EnchantShader too

Sting and Rise (2026-11-13) gave their weapon-enchant MGEFs an `EnchantArt` (the art hung on the drawn weapon,
Chillrend's way) and no `EnchantShader`, to keep a glow off the hilt: in game **nothing showed**. Every MGEF in
the list whose enchant art does show pairs it with an `EnchantShader` (Enderal's Druid affinity `02F1A1` =
Chillrend's art `10A045` + shader `10A043`, the bound weapons, Elemental Fury, Kittytails' Aero). Inferred from
the records, not read from the exe. **Rule:** give the MGEF an EnchantShader; if the art alone should be the look,
use a shader that draws nothing (Sting and Rise's `ZP_EnchantArtCarrierFXS 000813`: Chillrend's with every colour
black and every alpha ratio 0). **In this list the shader is then nulled at load** by Glow Be Gone Redone - NG
(`RemoveWeaponFX = true`: every magic effect's `enchantShader`, and with `RemoveActorFX` its Hit Shader, except
Conjuration/bound/summon-type effects and its toml's exclusions), so a new weapon effect also needs an entry in its
`MagicEffectExclusionList`
([`modlist/mod-gotchas.md`](modlist/mod-gotchas.md)). [`patches/StingAndRise.md`](patches/StingAndRise.md).
**[verified in game]** 2026-11-13: the same art meshes stayed invisible with no shader and with the shader nulled by
Glow Be Gone, and showed once the shader survived.

---

## 2. Perks and entry points

> **Anti-pattern [verified]: `MultiplyOnePlusAVMult` on a value-modifying perk entry point.**
> The multiplier is applied to the underlying value, so the mechanic *works* — but the **inventory
> card never updates**. A player looking at their weapon's damage number sees no change and concludes
> the change is broken, then reports it as a bug.
> **Fix:** use a flat `Multiply: <ratio>` entry point instead. The displayed number then tracks the
> real value.

**[community]** Other perk-entry-point notes worth knowing:

- Perk entry points are evaluated by the engine at specific moments; a perk added mid-combat may not
  affect an already-swung attack.
- A perk attached via `PerkToApply` on a MGEF is added/removed with the effect. A perk added by
  script via `AddPerk` persists until you `RemovePerk` it — including across the effect ending.
  Mixing the two mechanisms for the same perk leaves orphaned copies in the save.
- **In Enderal, also check §0.2** — a perk the player cannot reach through the talent UI is only
  useful if something else grants it.

---

## 3. Activators and scripted objects

> **[verified] Property names are matched by string.** A `ScriptObjectProperty`'s `Name:` must equal
> the Papyrus property name exactly, including case. A typo doesn't fail the build — the property is
> simply `None` at runtime, and the script silently no-ops or throws into the Papyrus log where
> nobody looks.

```yaml
VirtualMachineAdapter:
  Scripts:
  - Name: <ExactScriptName>
    Properties:
    - MutagenObjectType: ScriptObjectProperty
      Name: <ExactPropertyName>     # must match the .psc, case included
      Object: <FormKey>
```

> **[verified]** Prefer a **clickable activator** over an effect that tries to detect a player
> action. Detecting an action is fragile; an activator the player walks up to and presses E on is
> unambiguous, discoverable, and trivially debuggable.

---

## 4. Placed objects, map markers and cell edits

Map markers are **two** PlacedObject records in the target worldspace's **persistent** cell:

```yaml
- MutagenObjectType: PlacedObject
  FormKey: <markerKey>:<YourPatch>.esp
  MajorRecordFlagsRaw: 1024                 # 0x400 = Persistent — required
  SkyrimMajorRecordFlags: [0x400]
  Base: 000010:Skyrim.esm                   # MapMarker base
  LocationRefTypes: [10F63C:Skyrim.esm]     # MapMarkerRef — REQUIRED for discoverability
  LinkedReferences:
  - Reference: <linkKey>:<YourPatch>.esp    # the XMarker you fast-travel to
  MapMarker:
    Name: { TargetLanguage: English, Value: <Marker Name> }
    Type: <Shrine|Town|Cave|...>
  Placement:
    Position: <X>, <Y>, <Z>
- MutagenObjectType: PlacedObject
  FormKey: <linkKey>:<YourPatch>.esp
  MajorRecordFlagsRaw: 1024
  SkyrimMajorRecordFlags: [0x400]
  Base: 000034:Skyrim.esm                   # XMarker base
  Placement:
    Position: <X+300>, <Y>, <Z>
    Rotation: 0, 0, 0
```

The worldspace FormKey is **Enderal's**, not `00003C:Skyrim.esm` — look it up in a serialized copy
of `Enderal - Forgotten Stories.esm` rather than reusing Tamriel's.

> **Anti-pattern [verified]: a map marker with no `LocationRefTypes`.**
> It renders on the map but does not behave as a discoverable location — no discovery notification,
> no fast-travel entry. Add `10F63C:Skyrim.esm`.

> **Anti-pattern [verified]: reading placement coordinates off the in-game console.**
> Console coordinates are the *player's* position, not the object's origin, and mesh geometry is
> frequently offset from the reference origin. Read the canonical `Position` from the existing
> PlacedObject record in the serialized worldspace instead. (Concretely, in this project's lineage a
> shrine `.nif` sat **55 units above** its reference origin, so every one placed from console
> coordinates floated.)

> **[community] Never delete a reference** in a cell you're patching. A deleted reference (UDR) that
> another mod or a save still points at causes crashes. Set it *Initially Disabled* and move it far
> below the world instead. xEdit's QuickAutoClean pass catches deleted refs and ITMs.

---

## 5. Quests, aliases and script attachment

**Start-game-enabled setup quest** — the standard way to run code once when a patch first loads, and
the standard way to attach a script to the player:

- `Quest.Flags` includes `StartGameEnabled` (and `RunOnce` if it is genuinely one-shot).
- Put persistent per-player behaviour on a **ReferenceAlias pointing at PlayerRef**
  (`000014:Skyrim.esm`), not on the quest itself — alias scripts receive `OnObjectEquipped`,
  `OnHit`, `OnPlayerLoadGame` and friends; a bare quest script does not. This is the shape Enderal
  itself uses for `_00E_Game_SkillmenuSC`. **[verified]**

> **Anti-pattern [community]: relying on `RunOnce` for something that must survive a list update.**
> A `RunOnce` quest that has already run will not re-run for players updating from a previous
> version of the list. Version your setup with a global or a script property and re-run on version
> bump — for a modlist patch this matters far more than for a standalone mod, because players update
> mid-playthrough.

> **[verified] Index-based logic in a third-party compiled script does not extend to your records.**
> If you are appending to arrays inside another mod's quest, any behaviour keyed off `if index == 4`
> inside their compiled `.pex` applies only to *their* indices. Your new entries inherit the
> data-driven parts and none of the hardcoded parts. Verify which is which by reading their
> decompiled source before you promise the mechanic works. For Enderal's own scripts, read the real
> source in `ScriptsEnderal.zip` instead of decompiling.

---

## 6. Globals, gating and persistence

**[community]** `GlobalVariable.SetValue` from Papyrus persists in the save. The standard daily-gate
pattern is to store `GameDaysPassed` (`000039:Skyrim.esm`) at use time and compare on the next
attempt:

```papyrus
If (GameDaysPassed.GetValue() as Int) > (LastUsedDay.GetValue() as Int)
    LastUsedDay.SetValue(GameDaysPassed.GetValue())
    ; ... do the thing
Else
    Debug.Notification("You must wait until tomorrow.")
EndIf
```

Prefer this over a Greater Power's built-in once-per-day when you need the cooldown to be visible,
adjustable, or conditional.

---

## 7. Plugin-level shapes

- **ESL / `Small`-flagged plugins are limited to FormIDs `0x800–0xFFF`** for *new* records — 2048 of
  them. Overrides consume none of that budget, so an ESL patch can override thousands of records.
  Allocate a contiguous block per feature and grep the whole workspace before assigning a hex ID;
  the `formkey-check` skill does this.
- **New records** take your patch's ModKey as the FormKey suffix (`000801:YourPatch.esp`).
  **Overrides keep the defining master's suffix** (`0099B0:Enderal - Forgotten Stories.esm`) — that
  is how you tell at a glance which records you invented and which you are modifying.
- **Set a sane `Stats.Version` in `RecordData.yaml`.** SSE Wrye Bash rejects `0.85`-style versions;
  use `1.7` (which is what Enderal's own ESM carries **[verified]**).
- **Every master you reference must be declared** in `RecordData.yaml`'s `MasterReferences`, in load
  order: `Skyrim.esm`, `Update.esm`, `Enderal - Forgotten Stories.esm`, then third-party plugins.
  A FormKey pointing at an undeclared master resolves to garbage at runtime.
- **`GameRelease: EnderalSE`** in `RecordData.yaml` and `spriggit-meta.json`, matching `.spriggit`.

## 8. Weapon models

- **A weapon with a `FirstPersonModel` static is drawn from that static when EQUIPPED — in third
  person too.** The WEAP `Model` is then only the world/dropped model. **[verified in game
  2026-10-17]** Re-pointing the Gentleman's pistols' WEAP `Model` at new meshes changed nothing in hand
  (3×-scaled copies there stayed normal size); 3× copies at the static's path turned the held pistol
  giant. To change what an actor holds, override the static (`FirstPersonModel`), not the WEAP. See
  [`patches/LoopPistolAnims.md`](patches/LoopPistolAnims.md).
- **Test "is my mesh even loaded" with an unmistakable change** (scale the shape 3×) before reasoning
  about orientations — two rounds of subtle rotations were judged in game against a mesh the game never drew.

---

## Pre-ship checklist

Run through this before packaging. The `spriggit-formkey-auditor` subagent can check most of it.

| # | Check | Failure mode if skipped |
|---|---|---|
| 1 | Every override was copied from the **winning** plugin in the list, not from Enderal's ESM by default | Silently reverts another mod's change |
| 2 | `GameRelease` is `EnderalSE` everywhere; no DLC in `MasterReferences` | Plugin fails to load in Enderal |
| 3 | No duplicate FormIDs within the plugin | Spriggit or the game picks one arbitrarily |
| 4 | ESL-flagged → all **new** FormIDs in `0x800–0xFFF` | Records silently dropped or remapped |
| 5 | Every referenced FormKey resolves; every master declared in load order | Dangling ref, garbage at runtime |
| 6 | Filename `<EditorID> - <FormID>_<Master>.esp.yaml` matches the `EditorID:`/`FormKey:` inside | Confusing diffs; usually a copy-paste bug with a real wrong-record behind it |
| 7 | No new perks placed in vanilla perk trees | Player can never see or buy them |
| 8 | No `Aimed` spell without a projectile | Spell casts, nothing happens |
| 9 | Every cloak proc gated by a cooldown-marker MGEF | Effect fires every tick |
| 10 | No value-modifying perk entry point using `MultiplyOnePlusAVMult` | Works, but inventory card never updates |
| 11 | Every map marker has `LocationRefTypes: [10F63C:Skyrim.esm]` and a linked XMarker | Not discoverable, no fast travel |
| 12 | Every Script-archetype MGEF either has a script or is documented as display-only | Description promises a mechanic that doesn't exist |
| 13 | Every `ScriptObjectProperty.Name` matches the `.psc` property exactly | Property is `None`; script silently no-ops |
| 14 | Scripts compiled with Enderal's source **first** on `-i` | Built against vanilla signatures; fails at runtime, not compile time |
| 15 | Every `.psc` changed → recompiled **and the `.pex` committed** | Ships stale scripts; CI cannot detect this |
| 16 | Parallel arrays / linked record sets are the same length | Silent per-index failure |
| 17 | No deleted references in patched cells | Crashes for anyone whose save references them |

**And the rule that supersedes all of the above:** a clean deserialize, a clean xEdit report, and a
clean Papyrus compile prove the patch *builds*. They prove nothing about whether it *runs*. Deploy
to a real Zenderal profile and look at it with your own eyes before you call it done.

## A faction's members are not allies unless the faction is Ally to itself (2026-11-06)

A new FACT with `Relations: [PlayerFaction: Enemy]` and nothing else makes its members **neutral** to each other,
not allies: the engine reads only the interfaction relations, and there is no implicit self-relation. A neutral
hit by a stray swing or an area spell is being attacked and fights back (`IgnoreFriendlyHits` covers friendly
hits only). Enderal's data shows the pattern: 102 of its 339 factions carry `Reaction: Ally` with their own
FormKey as target (`UndeadFaction 005104`, `AnimalFaction 046E73`; `Creature_WolfFaction 103D94` has that as
its *only* relation). Found by the Fog Wood arena after three guessed fixes
([`patches/FogWood.md`](patches/FogWood.md), postmortem). Any faction you create for a group that must not
fight itself: add the faction to its own `Relations` as `Ally`.

## A package with `InterruptOverride: Combat` runs instead of combat (2026-11-09)

A package's Interrupt Override (PKDT; Spriggit `InterruptOverride`: None / Spectator / ObserveDead / GuardWarn /
Combat) names a behaviour the package replaces while it is the actor's current package. SureAI's
`_DefaultSitLinkedRef 0DD723` carries `Combat`, and `_10E_Bandit05_Range2500 02F48C` (EGO's Vagrant) uses it as
her own package, without the `AIPackages` template flag that lets her sisters take their templates' packages. A
spawned copy has no linked chair, so in combat she stood where she was, target set, never moving
(Fog Wood, 2026-11-09). Before reusing an Enderal NPC base by `PlaceAtMe`, read its effective packages (own, or
the template's when `AIPackages` is set) for an override; a quest alias package (`PackageData:` on the alias)
outranks the actor's own list and is the cheapest cure ([`patches/FogWood.md`](patches/FogWood.md)).

## `_DefaultHoldPosition*` packages are combat packages: never an ambient NPC's (2026-11-20)

Every `_DefaultHoldPosition*` package in Enderal's `Skyrim.esm` (`EditorLoc128 0B8178`, `EditorLoc256 073FDA`,
`CurrentLoc128 0296AE`, ...) is built for a combat-override list: `Flags: WeaponDrawn`, `InterruptOverride: Combat`
and **no `InteruptFlags` at all** (no `HellosToPlayer`, no `RandomConversations`, no `AllowIdleChatter`...).
Enderal's tavern NPCs instead run packages with the full set of 15 (`_DefaultSandboxEditorLocation256 09361E`,
`_DefaultSitLinkedRef 0DD723`, the Drunken Bee innkeeper's `FL_MatressaCora_Work 07062C`). The Pathless Hand's
cast stood on `0B8178` "to stay put" (no hellos, no chatter). To keep an NPC near a spot, use a sandbox at the
editor location, a sit/use package on a linked furniture ref, or this package with Weapon Drawn and the Combat
override removed and the sandbox's interrupt flags added (`PH_GuardStand`,
[`patches/PathlessHand.md`](patches/PathlessHand.md)). Its missing dialogue had another cause (next entry).

**A `HoldPosition` package moves nobody.** The template these packages sit on (`HoldPosition 0503D0`) has a single
procedure, HoldPosition, which keeps the actor where he already stands. Pointing its location at another marker
changes nothing: the Pathless Hand's Brakk was meant to step 115 units aside after a scene and never left the door
(2026-11-21). The editor-location packages only appear to work because the actor starts there. To send an actor to a
spot and keep him there, use a `HoldPositionWithTravel*` template (`16 0EE526`, `512 02A85F`, `1024 10FAAF`): a
Travel procedure while farther than the template's distance from data input 12, then HoldPosition. Copy
`_DefaultHoldPositionLinkedRef512WithTravel 101C01` and set inputs 0 and 12 (input 12 as a
`PackageTargetSpecificReference` when there is no linked ref).

**The reverse trap: a `WithTravel` package walks him back whenever anything moves him past its distance**, root motion
included, and he stays facing the way he walked. The Penny Ring's brawlers sat on `HoldPositionWithTravel16` copies
during the fight: every punch (Muay Thai's clips step 20-130 forward) took the attacker more than 16 off his mark, so
between combos both walked back and stood side-on ("rotate 90 degrees for no reason", 2026-12-04; every combo began
exactly the marks' distance apart). Once an actor is where he should be and animations will move him, switch to the
plain template (the Penny Ring's `hold_still_package`, a copy of `MQ07a_SC9_ShootHoldPosition 10A6D5`).
`Actor.KeepOffsetFromActor` is no substitute: nothing in Skyrim's or Enderal's scripts calls it, and with an offset
angle of 180 it stood the kept actor 95 degrees off (same test).

## Nearby combat stands NPCs up to watch: `ObserveCombatBehavior` (2026-12-08)

The package interrupt flag `ObserveCombatBehavior` (Spriggit `InteruptFlags`, CommonLib's `kObserveCombatBehaviour`,
`1 << 2`) lets the engine pull an NPC off its package to stand and watch a fight between others nearby. Every default
package carries it, `_DefaultSitLinkedRef 0DD723` and `_DefaultSandboxEditorLocation256 09361E` included. A seated
NPC near a staged fight therefore gets up in the middle of its dialogue: the Pathless Hand's Ostric and Halfcrown in
their booth while the Penny Ring's bouts ran as real combat (2026-12-08). An NPC that must stay put near a fight gets
a copy of its package without that one flag (`no_spectate()`, `PH_CastSit` / `PH_CastSandbox`; the Fog Wood's
`ZFW_DakeyrasSit` dropped it too). Leave it on the spectators that are meant to watch. Unverified in game.

## A "silent" NPC: check the voice file names before the conditions (2026-11-21)

**Retracted:** this entry first said `GetIsID` fails on a Traits-templated speaker (the Pathless Hand's Tilda, Odo
and Benno had "no dialogue" in three tests, and SureAI never uses `GetIsID` on one). The next trace showed each actor's
base object, actor base and leveled base = our own NPC record (`FE159815` for Tilda), so `GetIsID` would match.
The real cause was the `.fuz` names: every line of their quest `PH00_Hideout` was installed as `ph00_hideo_...`, while
the engine cuts quest + topic only past 25 characters and so asks for `ph00_hideout_...`
([`workspace/voice-files.md`](workspace/voice-files.md)). A line without its file flashes its subtitle and moves on,
which reads in game as an NPC with nothing to say. The lines now use `GetIsReference` on the placed ref (and
`GetIsAliasRef` for the spawned thug), which also works; keep it, but do not cite this as a reason to avoid `GetIsID`.

## Two NPCs brawling each other in place: `StartCombat` in a pen, never UseWeapon (2026-12-01, revised 2026-12-04)

**Revised 2026-12-04:** fourteen builds of scripted blows (below) never looked like a fight: a tick of ~25 native calls
takes 0.6 s, and an NPC out of combat has no footwork or guard. The Penny Ring's fifteenth build went back to SureAI's
archetype, `StartCombat` at each other inside the raised ring, with a full dueling combat style (`csHumanMeleeLvl7`)
and the script only scoring the hits and pressing combos. With `Dueling` they swung for 3 s, then only circled
(two duelists wait for each other's opening): the sixteenth build drops Dueling, circling and fallback and adds the
Fog Wood's press-the-attack backstop (unverified). The rest of this section is the scripted way.

`StartCombat` between two neutral, unarmed NPCs hands them to the combat AI, which in the Penny Ring had them chase each
other round the tavern (no-circling combat style and Foolhardy notwithstanding; there was no ring then). A **UseWeapon** package
(`UseWeapon 01C338`, SureAI's `FS_NQR01_FistFighter_01_BattlePkg 043C0C`) with the other fighter as *Target to Attack*
does **nothing for an unarmed NPC**: they stood 133 apart at full health (it wants a weapon to use). SureAI's own
Bash Hole pair fight through `StartCombat` (`_00E_FS_NQR01_PitFighterSC.OnInit`) as ghosts, penned by a navcut box: a
show, not a fight with a loser. What the Penny Ring does (unverified): a hold-and-travel package with **Weapon Drawn**
to a fight mark each (fists up, facing) for the countdown, a plain hold package from "fight!" (see the reverse trap
above), both `SetGhost(True)` for the bout so no real hit turns anyone hostile, and the script trades the blows: a
facing loop in its own thread turns both toward each other a few degrees at a time, `Debug.SendAnimationEvent(attacker, "attackStart")`, then
`DamageActorValue` + `staggerStart` on the other; an essential fighter at 0 Health bleeds out
([`patches/PathlessHand.md`](patches/PathlessHand.md), the Penny Ring).

## An NPC standing on a `HoldPosition` package cannot be talked to (2026-11-30, **verified** 2026-12-01)

Twice in the Pathless Hand an NPC whose quest ran and whose lines were all valid opened no talk at all on activation:
the hideout's Tilda, Odo and Benno on `_DefaultHoldPositionEditorLoc128 0B8178`, then the Penny Ring's Wexley, Hagen
and Tobin on `HoldPositionWithTravel16 0EE526` (all interrupt flags set; logged `OnActivate`, then
`IsInDialogueWithPlayer()` False). Both templates run the `HoldPosition` procedure; every speaking cast member runs
Sandbox, Sit or Travel. To keep someone on a spot and talkable, copy SureAI's `_DefaultSandboxEditorLocation256
09361E` onto a marker (`LocationTarget`, small radius) with eating, sleeping, sitting and special furniture off and
low energy ([`patches/PathlessHand.md`](patches/PathlessHand.md), the Penny Ring). **Verified 2026-12-01:** on that
sandbox Wexley's talk opened at the first activation (`IsInDialogueWithPlayer` True), where 13 activations on
`HoldPositionWithTravel16` had opened nothing. Related: a start-game quest's dialogue is listed in `SEQ/<plugin>.seq` (FormIDs with the plugin's own master
index, as xEdit's *Create SEQ File* writes); our plugins shipped none until 2026-11-30 and the hideout's start-game
dialogue worked anyway, so treat the SEQ as a backstop, not a known cause. **The pattern by 2026-12-08:** a brand-new
plugin's start-game dialogue works (the hideout); a start-game quest with dialogue **added later to a plugin the save
already has** stays silent: the Penny Ring (2026-11-30), Clockwork Thunder's sale (2026-12-07), and the Unsent's lines
(quest added 2026-12-06 to a plugin from 11-29; Zen's lines in the same plugin worked only because the curator
reached him by `coc` from the main menu, a new game). Ship the SEQ with every plugin that has a start-game quest owning
topics, and for a quest without aliases or state, stop and start it once per save by script as well
([`patches/Necromancers.md`](patches/Necromancers.md), `common.write_seq` and `KickLore`).

## A vendor faction's `LocationTarget` must link a placed reference (2026-11-29)

A faction's vendor location of type `LocationTarget` means "near this reference" (with the faction's `Radius`). Linking
a Location record there builds clean, and the vendor is then never in place: the barter window still opens through
`ShowBarterMenu`, but holds only what the merchant carries, never the merchant chest (the Pathless Hand's Odo and
Tilda: the restock filled both chests, and Tilda "sold" just her one SPID potion). Enderal 2.1's 70 vendor factions with
a location: 52 `LocationTarget`, every one a placed ref; 10 `LocationCell` (a cell); 8 `LocationFallback` (`NearSelf`
etc.). For a merchant who works in one interior, use `LocationCell` with the cell.

## Painting something on the ground: a placed decal, one texture set per size (2026-12-04)

A flat mesh laid on the ground (the Unsent's first ritual pentagrams, a 290-unit glow quad on the camp's metal ring)
floats over uneven ground and reads as an object, not a marking ("a tiny little metal circle", curator). A **decal**
follows whatever is under it: a TXST with a `Decal` block (alpha blended, no subtextures; width, height, depth) placed
as a REFR rotated (90°, 0, yaw) projects straight down onto the terrain, rocks or floor inside its box. Two rules the
Necromancers build follows (`src/Necromancers/tools/build_ritual.py`): **the ref's scale is ignored**, so one TXST per
size (the ritual's four: `0xE80–0xE83`), and the box is centred on the ref, so the ground under the whole decal must
lie within half its depth of the origin (`02` asserts ±56 on depth 112). Unverified in game.

## An activator whose mesh has no collision can never be activated (2026-12-04)

The crosshair picks activators by collision. Dawnguard's portal door `Effects\FXDA14PortalDoor.nif` (vanilla's and the
loose *Summoning Portals VFX Edit* copy alike) has none, so the Unsent's rift `ZNC_ZenRift` built clean, showed its
"Step through" text nowhere and could never be used. Check a mesh for a `bhkCollisionObject` before putting it on an
ACTI meant to be activated. For a portal, make it walk-in instead: `src/Necromancers/Scripts/source/ZNC_RiftScript.psc`
checks the player's distance every 0.5 s while loaded, arms once they have been 220+ away (so arriving beside it does not
send them straight back) and sends them within 90; `OnActivate` stays for the console. Unverified in game.

## A non-autocalc NPC's `HealthOffset` does not reach the game (2026-12-07)

Zen (`src/Necromancers`, no `AutoCalcStats`, level 100) has base Health 1000 + `HealthOffset` 3600 in his record, yet
his full Health in game was 1855, less than the offset alone (Papyrus `GetActorValue / GetActorValuePercentage`, the
18:26 test). A "double his Health" that doubled both fields only raised the base part (1355 to 1855). What else makes
up the 1855 is unproven (base + race 55 + 100 levels × 8 fits, but Enderal's `fNPCHealthLevelBonus` is 5). Put an NPC's
Health in its base value (`PlayerSkills` `Health`), never in the offset, and for a boss whose number matters set it by
script and log it: `ZNC_ZenScript.FullHealth` measures `GetActorValueMax("Health")` (SKSE) and moves the base by the
difference with `SetActorValue`. The same likely holds for Magicka/Stamina offsets. Unverified in game.

## A radiant job's item needs a `QuestObject` alias, and every state needs a way out (2026-12-26)

An item a script drops into a chest with `AddItem(form)` is an ordinary item: the player can sell it. The Pathless
Hand's heirloom job stuck for good that way (its report needed the item, its give-up line only showed before pickup).
Mark it by exchanging it for a reference forced into an Optional + `QuestObject` alias (`PlaceAtMe`, `ForceRefTo`,
`AddItem(ref)`; `src/PathlessHand/Scripts/source/PH_JobsQuest.psc` `ProtectHeirloom`), put `VendorNoSale 0FF9FB` on the
item, and check for each job state that some line is offered both with and without the item. An item that must be
reverse-pickpocketed cannot be a quest item. Unverified in game.
