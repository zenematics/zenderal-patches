# Traps that have each cost a full debugging cycle

> Moved out of `CLAUDE.md` on 2026-12-27, text verbatim. `CLAUDE.md` keeps a one-line trigger for each group. Add new
> traps here, under the matching group, and link the patch or toolchain doc that holds the evidence.

## Records and load order

- **A list-shaped record (container, LVLI, NPC inventory) is replaced wholesale** — a late override
  silently deletes earlier mods' stock. `EGO SE - Leveling Redone.esp` is the big offender. Run
  `python src/KataFixes/tools/00-audit-vendor-conflicts.py`. → [`modlist/list-shaped-records.md`](../modlist/list-shaped-records.md)
- **EGO overrides 6203 records** — grep [`arch-docs/EGO/conflict-index.md`](../EGO/conflict-index.md)
  before touching any record and build from EGO's YAML. EGO is not Localized; `Player 000007` carries
  its 42 perks. → [`modlist/ego-conflicts.md`](../modlist/ego-conflicts.md)
- **FS overrides base Enderal** — grep `reference/base/EnderalFS/` before `Skyrim/`, and in game
  `prid <id>` shows `Ref last changed by:`. → [`patches/ArkMyradPlatformFix.md`](../patches/ArkMyradPlatformFix.md)
- **A third mod loading after ours reverts us silently** (Dynamic Sprint vs Faster Sprint). Re-run
  conflict greps whenever a mod's enabled state changes. → [`patches/FasterSprint.md`](../patches/FasterSprint.md)
- **A ported mod's distribution is the likeliest thing to be dead** — vanilla leveled lists mostly
  don't exist in Enderal, and a surviving vanilla FormID may be a different record (`00003C` is
  `MQP01Home`, not Tamriel). Delete any ported `NavigationMeshInfoMaps/`: `012FB4` is a floor tile in
  Enderal. → [`enderal/porting-from-skyrim.md`](../enderal/porting-from-skyrim.md)
- **Exterior-cell refs need 4 scaffolding files** or Spriggit silently drops the tree; YAML comments
  do not survive a re-serialize. → [`workspace/spriggit.md`](spriggit.md)
- **A quest alias script needs `Object: <the quest>` in its VMAD alias binding** or it silently never binds
  (`Unable to bind script ... <nullptr quest>` in the Papyrus log). → [`workspace/spriggit.md`](spriggit.md)
- **Generated navmesh: the parent cell is written `Y, X` in Spriggit's YAML (NAVM and NAVI entries), and every NAVM
  needs a NAVI entry.** X, Y crashed every save load far from the new worldspace; a missing NAVI crashed at boot.
  → [`workspace/spriggit.md`](spriggit.md)
- **Navmesh triangles are counter-clockwise seen from above** (positive signed x/y area). Edge links and connectivity
  checks pass either way, so assert it: the Penny Ring's room shipped 208 flipped ones.
  → [`patches/PathlessHand.md`](../patches/PathlessHand.md#the-ring-rooms-navmesh-was-wound-backwards-2027-01-01)
- **Skipping to a main-quest point = find Enderal's own `SetStage`**, don't re-author the transition.
  → [`patches/SkipPrologue.md`](../patches/SkipPrologue.md)
- **A save keeps every `Auto` property's value**: a rebuilt plugin pointing a property at a different form changes
  nothing in an existing save (Fog Wood's stone; the Pathless Hand's moved Penny kept its gates shut). Rename the
  property, or use `AutoReadOnly` / `GetFormFromFile`. → [`workspace/papyrus.md`](papyrus.md)
- **`PlaceAtMe(form, 1, True, True)` places the thing DISABLED** (the fourth argument): the `Enable()` goes on the next
  line, or it never shows and no log says so. The Fog Wood's Rogue sat invisible in every save from 2026-11-15 to 11-19.
  → [`patches/FogWood.md`](../patches/FogWood.md)
- **A save keeps a placed ref where an earlier build had it**: moving our own refs to a rebuilt place under the same
  FormIDs left Ostric's booth seat in the old spot in the curator's test saves; his package aimed at it and he never
  walked. Moved props get **new FormIDs**. → [`patches/PathlessHand.md`](../patches/PathlessHand.md)
  → [`patches/PathlessHand.md`](../patches/PathlessHand.md)
- **Enderal's cell EditorIDs are German** (Riverville = `Flusshaim*`, Ark = `CapitalCity*`).
- Before porting any Skyrim mod, use the **`skyrim-to-enderal-porter`** subagent; for magic mods,
  follow with **`enderal-magic-porter`**.
- **A start-game quest with dialogue ADDED to a plugin the save already has stays silent without `SEQ/<plugin>.seq`** (a brand-new plugin's works): the Penny Ring, Clockwork Thunder's sale and the Unsent's lines (2026-12-08; Zen's worked only because `coc` from the main menu is a new game). Ship the SEQ with every plugin whose start-game quests own topics (`src/Necromancers/tools/common.py` `write_seq`). → [`enderal-record-patterns.md`](../enderal-record-patterns.md)

## Papyrus

- **A shout word's `RecoveryTime` is one clock shared by every shout, in this list too.** Enderal ships `_00E_Game_TalentCooldownSC` (source: saves/restores each shout's remaining voice recovery on equip), but in the curator's game five Prophecy talents with `RecoveryTime` 200 locked each other out all the same (2026-12-31). Per-talent cooldowns need their own clock: Prophecy's Occult talents stamp a GlobalFloat with the game time they are ready again (`ZP_CastFromFileEffect` ReadyAt); the older talents use a hidden cooldown spell. **[verified in game]**


- **`OnHit`'s `akWeapon` is the hit source** — a `Spell` on every combat-framework hit.
  → [`patches/BrawlFixes.md`](../patches/BrawlFixes.md)
- **Never name a Papyrus local `x`, `y` or `z` in a script that extends ObjectReference**: inside a loop the
  compiler read them as the reference's own `X`/`Y`/`Z` properties (`propget z, self`), so Argent Verdict's orbs left
  from the enemy's feet whatever height the script added, for three test rounds. → [`workspace/papyrus.md`](papyrus.md)
- **Never compare a Papyrus array with None (`== None`, `!= None`, `= None`)**: the cast fails in game and can leave
  the temp broken, so later `new X[n]` in the same function fail too (the Pathless Hand's jobs never set up, 8 days).
  Use `If arr` / `If !arr`; `python tools/papyrus-array-none-scan.py` finds them. → [`workspace/papyrus.md`](papyrus.md)
- **`GetFormFromFile(...) as Sound` on a sound DESCRIPTOR (SNDR) is None**, and the guarded `Play` silently never runs:
  a Papyrus `Sound` is a SOUN (`SoundMarkers/`). Three scripts were silent this way (rites, Zen, Tyr). Look the ID up in
  `SoundMarkers/`, and read the winning descriptor's conditions. → [`workspace/papyrus.md`](papyrus.md)
- **Never `Delete()` an actor that was fighting seconds ago.** Its combat AI's pathing requests run on the pathing thread and look up its own handle without a null check (`SkyrimSE.exe+06ADD27`, ID 37929 from 44397, a ranged fighter's cover search): the Zen fight crashed 3 s after deleting a fallen undead (2026-12-07). Stop its combat and disable it now, delete it 20 s later (Necromancers' `Retire`); the Fog Wood's one-tick `Doom` gap came from another crash (a freed 3D root). → [`patches/Necromancers.md`](../patches/Necromancers.md)
- **A `.pex` string over ~4 KB crashes the game at load** (`SkyrimSE.exe+14AA7ED`, `RBX` = the length): the script
  loader copies each string, docstrings included, into a fixed buffer. Caldera's 4407-byte docstring did it
  (2026-11-16); keep docstrings short and the history in `arch-docs/`. → [`workspace/papyrus.md`](papyrus.md)
- **A Papyrus `While` loop needs a `Utility.Wait` each pass**: getters like `GetHeadingAngle` return at once, so a
  loop of them never lets go of its script and every event of that script queues behind it (the Penny Ring's facing
  loop held each punch's events 3-6 s, 2026-12-04). → [`workspace/papyrus.md`](papyrus.md)
- **`Utility.GetCurrentRealTime()` restarts at 0 every launch, a saved timestamp does not**: after a load, a wait
  compares two sessions (a 3000 s timestamp holds 50 minutes). Restart running waits on a new session (the Pathless
  Hand's `Clock()`). → [`workspace/papyrus.md`](papyrus.md)
- **Resizing a stat ability with `RemoveSpell` + `SetNthEffectMagnitude` + `AddSpell` blinks**: `RemoveSpell` is queued
  for the main thread, `AddSpell` is immediate, so the stat is at its unmodified value for some frames and the HUD
  number flickers (the traits' max-Health cuts). Apply the difference with one `ModActorValue` and give it back in
  `OnEffectFinish`. A percentage of max Health must also ignore a Myrad flight's temporary +1,000,000.
  → [`patches/TraitsRework.md`](../patches/TraitsRework.md)
- **`SetPosition` / `SetAngle` / `MoveTo` on a loaded ref fires its `OnLoad` again**: an `OnLoad` that always moves its own ref loops forever (the Unsent's broken circle queued thousands of suspended stacks a session, 2026-12-08). Move only when it is not already there. → [`workspace/papyrus.md`](../workspace/papyrus.md)

## NPCs, AI and world placement

- **A load door's origin is not its floor**: a TeleportDestination at the door's height can sit under the floor (the
  False Dog's door is 23 units below its landing). The player is pushed up; an NPC stays under the navmesh and never
  walks (Ostric at the Penny's stairs). Take the arrival from the source door's own destination or the navmesh height.
  Likewise never `MoveTo` a companion BEHIND a player who just came through a load door: behind is the door and the
  wall past it (Ostric, then the jobs' clients); set them down in front. Even in front, `MoveTo(PlayerRef)` uses the
  player's FLOOR height, which can be under the navmesh (the Penny's landing: 6.7 below): a travel package then finds
  no path and the AI silently falls back to the NPC's own package. Set companions down on a marker at the navmesh's
  height.
- **A `HoldPosition` package moves nobody**: its template's only procedure holds the actor where he stands. To send
  one somewhere and keep him there, use a `HoldPositionWithTravel*` template (the Pathless Hand's `hold_at_package`),
  but not while animations move him: it walks him back after any push past its distance and leaves him facing the walk
  (the Penny Ring's brawlers, 2026-12-04; the fight now uses the plain template, `hold_still_package`).
  **And an NPC on any `HoldPosition`-procedure package cannot be talked to** (activation opens nothing; the hideout's
  first cast and the Penny Ring's three, verified 2026-12-01): a talkable NPC that must stay put gets SureAI's
  `_DefaultSandboxEditorLocation256 09361E` copied onto a marker with a small radius.
  → [`enderal-record-patterns.md`](../enderal-record-patterns.md)
- **An interior with room markers draws only the current room's lights**: anything placed outside every room box is unlit
  while the camera stands inside a room, and lights up the moment the player steps out of all of them (the Pathless
  Hand's ring room, 2026-12-04). Before adding space to a copied interior, grep its cell for `Base: 00001F` (RoomMarker)
  and stretch a box over the new part. → [`patches/PathlessHand.md`](../patches/PathlessHand.md)
- **TrueHUD drops a boss bar the moment its actor's combat ends, and a combat start while that bar is still fading
  adds nothing** (the bar then goes for good; ersh1's `HUDHandler.cpp`, read 2026-12-05). A boss that must leave
  combat (a scripted pose, a restraint) gets its combat back at least ~2.5 s later, never at once (Zen's
  `RejoinCombat`). → [`patches/Necromancers.md`](../patches/Necromancers.md)
- **A navmesh triangle's height is not the ground.** Lakes carry a swim navmesh at the water's surface (the Unsent's Vatyr rite
  stood on one, its circle and candles on the lake, its Phasmalists swimming; evLRise 2026-12-07) and terrain navmesh cuts
  under bumps. Place props from the LAND height (`src/Necromancers/tools/vyn_terrain.py`), and judge a layout as built.
  → [`patches/Necromancers.md`](../patches/Necromancers.md)

## Animation and first person

- **PyNifly writes HKX clips with no float tracks, and the engine hides `Weapon`/`Shield`/the magic nodes whose
  `hkVis:` float slot reads 0** (ID 63835). A PyNifly clip that owns the whole pose makes the gear vanish. Copy the
  source clip's float tracks with `src/PistolRamrodReload/tools/hkx_floats.py`. → [`patches/PistolRamrodReload.md`](../patches/PistolRamrodReload.md)
- **A first-person OAR submod with `triggersFromAnnotationsOnly` on power-attack clips also needs `ignoreDontConvertAnnotationsToTriggersFlag`**: the player's 1P power-attack generators carry the don't-convert flag, so neither the graph's nor the clip's `attackStop` fires and the 1P graph stays in the power attack until a camera switch (JellyFishFP DAGGER's dual wield, 2026-11-12). → [`patches/FHRFirstPerson.md`](../patches/FHRFirstPerson.md)
- **An HKX annotation string at an odd offset arrives in game as an EMPTY event** (Havok's `hkStringPtr` keeps a flag in
  bit 0 of the pointer). Writers must align each string (Havok uses 16 bytes); `src/FHRFirstPerson/tools/hkx_annotate.py`
  does since 2026-11-10 and refuses odd offsets (`check_string_alignment`). Cost: LSdF's F1 combo window and FHR First
  Person's `$ParryKnockdown` never fired. → [`patches/LSdFHighStance.md`](../patches/LSdFHighStance.md)
- **The first-person arms and weapon are drawn from their own camera**: ID 107123 puts the 1P `NiCamera` at
  `FirstPersonState::firstPersonCameraObj` (`Camera1st`, read through ID 50786) with the world camera's rotation.
  Improved Camera moves only the world camera (scene + HUD dot), ~16 units away while strafing. Line 1P geometry up
  with `firstPersonCameraObj`, never `WorldRootCamera`: MusketHandling 1.8.0–1.8.3 put the musket 16 units beside the
  dot. → [`patches/MusketHandling.md`](../patches/MusketHandling.md)
- **A `SetBooleanGraphVariable` perk entry's conditions are evaluated ONCE, at the actor's animation-graph initialisation** (1.7.104: the only `HandleEntryPoint(54)` call is in function 37982, the graph-init; disassembled 2026-11-16). A weapon-type or state condition there only decides the flag at 3D load; keep such flags in a DLL tick (Rage DLL 1.13.0's `graphFlags`). → [`patches/Prophecy.md`](../patches/Prophecy.md)
- **The animation event `PowerAttack_Start_End` is not a power attack in first person**: SIGMA's and JellyFish's 1P
  light-attack clips carry it (2,129 clips in the list carry the event). Anything keyed on it (Triumvirate's
  `TVR_BlinkStrikes_Script`) must also ask `IsPowerAttacking`. → [`patches/Prophecy.md`](../patches/Prophecy.md)

- **Posing an arm by hand (Soulglass orb, 2026-12-31): the hand bone's z is the forearm axis and the palm is −y; a positive hand twist with the
  fingers forward turns the palm DOWN, and the game's clips drive `NPC L ForearmTwist1` at 1.0× and `ForearmTwist2` at 0.5× of that twist
  about their local x every frame.** Replace both twist bones from your new hand (keeping the clip's keys leaves 30–60° per-frame jumps
  because they follow the hand you removed). And render the pose from the `Camera1st [Cam1]` bone before deploying: five blind rounds
  produced an elbow swung inward and a hand off the screen edge that one stick-figure render would have shown. **[verified]**

## Meshes, textures and facegen

- **A worn nif's skinned shapes are bound to the ACTOR skeleton by bone name.** The engine pulls every NiSkinInstance shape of armor /
  casting-art geometry out to the skeleton root and resolves its bones by name; a shape skinned to custom bones that live only in the nif
  (Prophecy's orb hands, `ZP_OrbHand{i}_X##`, 2026-12-31) draws nothing, with no log line, while the same shape works in a world-placed
  activator. Bake such geometry rigid (per bone group, parented to the nodes you animate: `src/Prophecy/tools/_orbarm.py`; PyNifly
  `bone_world @ skin_to_bone` is the identity on the bind pose). And measure a borrowed quad's real vertex extent (FW's smoke quad is
  1 x 1 unit) instead of reading its size off a node in the donor nif.

- **Splicing nif blocks by hand: `BSLightingShaderProperty` begins with the shader TYPE, not the name.** Every other NiObjectNET block (nodes, shapes, effect shaders, alpha) names itself at offset 0; the lighting shader names itself at offset 4. Writing -1 at offset 0 to clear a copied name sets the type to 0xFFFFFFFF, the engine's material factory returns null, and the game crashes in the nif loader the first time the mesh loads (write to 0xC; Prophecy's orb hands, 2026-12-31). Assert the type (0-20) after any splice, as the existing shader-type assertion says.

- **texconv weights colour by alpha when it builds mips**: a Complex Material env mask (alpha 0) got black mips, so Bottled Shaders (which tests the 1×1 mip) refused it as grey and nothing reflected past mip 0 (Rise's gold read matte). Write RGBA textures with `-sepalpha` and assert on the decoded 1×1 mip; R = G = B on average is refused too. → [`patches/StingAndRise.md`](../patches/StingAndRise.md)
- **A weapon mesh needs its root `NiStringExtraData` `Prn`** (the skeleton node it hangs from: `WeaponAxe`, `WeaponSword`, `WeaponBack`...). Without it the equipped weapon is invisible while its inventory preview shows it. PyNifly conversions drop it unless copied, and also write every shape's NiAVObject flags as 0 (blood edges always drawn); copy both and assert them. Cost: two of Whisper's in-game tests (2026-11-15). → [`patches/Whisper.md`](../patches/Whisper.md)
- **An SSE `BSLightingShaderProperty` block starts with its SHADER TYPE; the name is at offset 4** (`nifse.LSP_CTRL`
  = 12 assumes this). A splicer that wrote a string index to offset 0 as "the name" gave Malphas' Blessing Underwear's
  Bra/Panty type 25, and every load of that mesh crashed (Community Shaders makes no material for a type past 19,
  then writes through null+0xC). Assert every lighting shader type is 0-19 after a splice. → [`patches/MalphasBlessingUnderwear.md`](../patches/MalphasBlessingUnderwear.md)
- **PG Patcher Output outranks Patch Collection in MO2 and keeps its own patched copy of every mesh it touched.** A
  mesh we rebuild into Patch Collection stays invisible until PGPatcher is rerun or its stale copy removed; a mesh
  that must keep our shader/cubemap goes into PGPatcher's blocklist (`Tools/PG Patcher/PGPatcher/cfg/settings.json`).
  Cost: the Starling Power Armor's first gold build (2026-11-15); PG's 2026-11-29 run swapped Sunrise's, Argent Verdict's, Clockwork Thunder's and Owl Bow's own cubemaps for its dynamic one (blocklisted 2026-12-05). → [`patches/Prophecy.md`](../patches/Prophecy.md)
- **An NPC's look lives in its facegen head mesh, not its record**: hair colour is baked into the mesh's hair-tint
  shaders, beards are fitted geometry, and a Traits template lends the template's mesh too. Without the CK (it exits
  here), the Pathless Hand's `tools/04-ostric-face.py` gives an NPC its own facegen: a winning head mesh copied,
  retinted, and a new beard fitted by head-vertex displacement (reproduces the CK's fit to 0.023 units) and spliced in.
  **Own facegen = TWO files**: the head mesh AND `FaceTint\<plugin>\<FormID>.dds`; the game builds the tint path
  itself (FormID & 0xFFF for a light plugin) and a missing tint crashes the renderer on load (`SkyrimSE.exe+154C9A0`).
  → [`patches/PathlessHand.md`](../patches/PathlessHand.md)

## Voice files

- **A voice file name cuts quest + topic EditorIDs only when together they pass 25 characters** (then quest → 10,
  topic fills 25); a 12-character quest with a short topic stays whole. A misnamed `.fuz` makes the line's subtitle
  flash by, which looks like "no dialogue": the Pathless Hand's hideout cast through four tests. Use Fog Wood's
  `voice_name`. → [`workspace/voice-files.md`](voice-files.md)

## SKSE plugins, SPID and debugging

- **Hooking a call site inside ANOTHER SKSE DLL: never use `SKSE::GetTrampoline()`.** That trampoline is allocated within 2 GB of SkyrimSE.exe; a 5-byte rel32 call written into a third-party DLL loaded elsewhere cannot reach it and CommonLib aborts the whole game with a `displacement is out of range` message box (Rage 1.62.0, 2026-12-31). A separate `SKSE::Trampoline` with `create(size, GetModuleHandleW(thatDll))` fails the same way (Rage 1.62.1): CommonLib scans upward from 2 GB below the module and takes the first free block, just outside the range of sites above the base. Allocate the stubs yourself with VirtualQuery/VirtualAlloc, checking the displacement from EVERY site, and patch the rel32 with VirtualProtect (Rage 1.62.2, `FWSpearOrigin::Install`). Windows.h (Detours) makes `REX::W32::MEM_FREE`/`MEM_COMMIT`/`PAGE_EXECUTE_READWRITE` macros: write the numbers. **[verified]**

- **A load crash: bisect the plugin header/masters before the records.**
  → [`workspace/testing-and-debugging.md`](testing-and-debugging.md#debugging-a-load-crash)
- **Since the 1.7.104 update the list's crash logs come from Crash Logger SSE**, as `crash-*.log` in
  `OneDrive\Documents\My Games\Skyrim Special Edition\SKSE\`, next to the SKSE plugin logs. The Papyrus log is in
  `…\Logs\Script\`, not the Enderal folder. .NET Script Framework's `overwrite\NetScriptFramework\Crash\` is the
  1.5.97 era. → [`workspace/testing-and-debugging.md`](testing-and-debugging.md)
- **CRDW is gone (disabled since the 1.7.104 update, 2026-10-21)** — no cache to rebuild after installs
  or Pandora runs. If it is ever re-enabled, a stale `data_*_.cache` makes newly installed files unloadable. → [`modlist/mod-gotchas.md`](../modlist/mod-gotchas.md)
- **Unticking an animation mod without rerunning Pandora can A-pose everyone.** The output still refers to that mod's behaviour
  file (`0_Master.hkx` -> `behaviors/skyparkour_behavior.hkx`). Keep its `.hkx` files or rerun Pandora. → [`ArmedLocomotionUnlock`](../patches/ArmedLocomotionUnlock.md)
- **A clean SPID log does not mean the item reached the player** (NUP stripped corpses).
  → [`patches/NpcPotions.md`](../patches/NpcPotions.md)
- **Change a menu (`Invoke`, `SetVariable`, text) from `AddUITask`, never from `AddTask`.** The main loop runs the UI queue (ID 82082) and then
  draws the menus (ID 36555) on the same thread. The `AddTask` queue is also drained on worker threads (ID 36588), so a text change there can meet the draw:
  crash at `SkyrimSE.exe+0E49E52`. SKSE's own `UI.Invoke` functions use the UI queue. The Rage and Darkness meters still `Invoke` from `AddTask`
  (own movies, no crash known). **[verified: queues; overlap inferred]** → [`patches/DBVOSexDefaults.md`](../patches/DBVOSexDefaults.md)
- **Any SKSE plugin that looks up vanilla EditorIDs is silently dead in Enderal** — grep a DLL's
  strings. → [`patches/ChocolatePoiseEnderal.md`](../patches/ChocolatePoiseEnderal.md)
- **Enderal's `SkyrimRedirector.dll` breaks every `CopyFile`/`CopyFileEx` call in the game** (its detour
  passes the destination as the source → error 2; `CopyFile2` is fine). A DLL that copies files at runtime
  fails silently; Skyrim Runtime Extender can never load Reversed-Z. Not MO2's VFS.
  → [`modlist/mod-gotchas.md`](../modlist/mod-gotchas.md)
