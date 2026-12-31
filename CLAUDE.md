# Zenderal Patches — Spriggit Workspace Guide

> **This file is the index a future session reads first.** It holds the rules every session needs and
> points at `arch-docs/` for everything else.
>
> **Keep it short (it loads into every session).** What you learn goes in the matching `arch-docs/` file:
> a patch's story in `arch-docs/patches/<Patch>.md`, an engine or toolchain trap in
> [`traps.md`](arch-docs/workspace/traps.md). Add one line here **only** if every session must know it.
> Never add per-patch history, dates or test logs to this file.
>
> Facts marked **[verified]** were checked against this machine's actual Enderal install or toolchain.
> Facts marked **[upstream]** come from Mutagen/Spriggit/SureAI source or documentation. Anything
> unmarked is convention, not measurement — treat it as changeable.

## What this is

**Zenderal** is an Enderal: Forgotten Stories (Special Edition) modlist aiming at three things:
**bug fixes**, **modern combat**, and **modern visuals**. *This repo is not the modlist.* It is the
workspace where the **patch plugins Zenderal ships** are authored, built and released — the
compatibility and bugfix `.esp` files that make the list's third-party mods work together on
Enderal — plus the curation docs that record what the list does and why.

Plugins are decompiled to YAML, edited as text, and re-packed to `.esp`.
**Never hand-edit binary plugins — edit the YAML.**

- Game: **Enderal: Forgotten Stories (Special Edition)**, running on the SkyrimSE engine.
- Spriggit game release: **`EnderalSE`** — *not* `SkyrimSE`. It makes `Enderal - Forgotten Stories.esm`
  an implicit base master. Keep `.spriggit`, `spriggit-meta.json` and `tools.json`'s
  `spriggit.gameRelease` all reading `EnderalSE`. **[verified]**
- Spriggit package/source: `Spriggit.Yaml.Skyrim`
- Spriggit CLI version: **`0.40.0` — deliberately pinned, do not upgrade.** 0.41.0 silently drops
  leveled-list entries that carry COED owner data — exactly the loot/vendor records this list patches.
- CLI path + all tool paths: `.claude/config/tools.json` (gitignored; see Tooling config below).

Detail: [`arch-docs/workspace/spriggit.md`](arch-docs/workspace/spriggit.md).

Every patch in this repo should trace back to one of these pillars. If it doesn't, it probably belongs in a
different repo.

| Pillar | Goal | What patches here typically do |
|---|---|---|
| **Bug fixes** | Ship Enderal as SureAI intended, minus the bugs | Fix broken records, quest blockers, bad navmesh/refs, dangling references; forward community bugfix mods onto Enderal's ESM |
| **Modern combat** | Contemporary combat feel without breaking Enderal's balance | Reconcile combat overhauls with Enderal's talent/perk system, weapon/armor keywords and combat styles |
| **Modern visuals** | Current-generation look, Enderal's art direction intact | Reconcile lighting/weather/ENB-adjacent mods with Enderal's own lighting, and mesh/texture replacers with Enderal's assets |

## Knowledge base (oculory-rag) — search it before answering

If the `oculory-rag` MCP tools are available, use them **before** answering from memory and
before grepping `reference/` by hand:

- **`search`** — the written knowledge base: engine behaviour, record patterns, SPID, Spriggit
  and Mutagen workflow, third-party mod analyses, prior art and design notes.
- **`game_search` / `game_read`** — the decompiled game files themselves: ~331k records and
  ~19k Papyrus scripts, looked up by EditorID, FormID, FormKey or in-game name. Prefer these
  over walking `reference/` by hand; they are indexed and answer in milliseconds.
- Pass `game="enderal"` for this repo. Enderal ships a MODIFIED `Skyrim.esm`, so a
  vanilla-Skyrim answer is often the wrong one.

Cite the doc id or FormKey a claim rests on, and keep the `[verified]` / `[community]` /
`[unverified]` marks honest — retrieved text is evidence, not proof.

These tools are an optional local index. If they are not present, work in this repo exactly as
before: nothing here depends on them.

## Enderal ground truth — the short version

Evidence: [`install-and-engine.md`](arch-docs/enderal/install-and-engine.md),
[`plugin-architecture.md`](arch-docs/enderal/plugin-architecture.md), and the 2.1 move in
[`enderal-update-migration.md`](arch-docs/workspace/enderal-update-migration.md).

- **The list runs Enderal 2.1.4.4 on SSE 1.7.104 with SKSE 2.3.1** (since 2026-10-19; before that 2.0 on 1.5.97,
  which older docs still describe). Every SKSE `.dll` must support 1.7.104 and read Address Library format 5; an older
  build is refused at load, and `skse64.log` says so. **[verified]**
- **`Skyrim.esm` in Enderal's Data folder IS base Enderal** (no Tamriel — the overworld is `Vyn`). A `:Skyrim.esm`
  suffix means "base Enderal"; a FormID from a Skyrim wiki will not resolve to the same record.
  `Enderal - Forgotten Stories.esm` (FS) masters only `Skyrim.esm` + `Update.esm`, and **28.7% of FS's records override
  base Enderal**. **[verified]**
- **The DLC ESMs are empty stubs** (1–2 records each). Never master them in a patch; the engine loads them anyway, so
  third-party mods that master them load fine. **[verified]**
- **SkyUI is built into Enderal.**
- **Author plugins at HEDR `Version: 1.7`**, written explicitly (Mutagen defaults to 1.71). **Exception:** a patch that
  overrides or references a form with object ID **< `0x800` from a 1.71 light plugin** must itself be 1.71, because a 1.7
  plugin reads every sub-`0x800` ID as Skyrim.esm.
  [Details](arch-docs/workspace/testing-and-debugging.md#the-form-version-ceiling-hedr-171-and-bees)
- **No Creation Kit or Papyrus compiler ship with Enderal** — both come from a Skyrim SE install (`skyrimSeRoot`),
  pointed at Enderal's `Data`.

## Tooling config (no hardcoded paths)

All tool paths and per-machine settings live in **`.claude/config/tools.json`** (gitignored;
template at `tools.example.json`). Skills load it via `.claude/config/tools.ps1`, which exposes
`$Tools` (e.g. `$Tools.spriggitCli`, `$Tools.papyrusCompiler`, `$Tools.papyrusSource.enderal`,
`$Tools.xedit`) and an `Assert-Tool` guard. **Never reintroduce a hardcoded path into a skill —
change the config instead.**

Note that `gameRoot` is **Enderal's** folder while `skyrimSeRoot` is the **Skyrim SE** folder. They
are separate installs, and several steps need both.

- **The Zenderal modlist itself** installs a full MO2 instance (Enderal copy + mods + tools) that
  can be hundreds of GB. It is gitignored (`/modlist/`, `/downloads/`). Run the **`modlist-install`**
  skill to install it and auto-discover its tool paths into `tools.json`.
- Without a modlist, fill `tools.json` by hand from `tools.example.json`.

## Workflow (round-trip)

```
.esp/.esm  ──serialize──►  YAML (committed)  ──deserialize──►  .esp/.esm
                 ▲                                                  │
                 └──────────── you edit the YAML ◄──────────────────┘
```

Serialize/deserialize commands: see `README.md`. After editing YAML, deserialize and load the plugin
in xEdit (**in `-EnderalSE` mode, with `-D:"<data dir>"`**) to verify before shipping. Deploy with the
`mod-deploy` skill, never by hand. Testing, crash logs and load-crash bisection:
[`arch-docs/workspace/testing-and-debugging.md`](arch-docs/workspace/testing-and-debugging.md).

## Folder map

```
src/                       # EVERY patch lives here — one folder per patch
  <PatchName>/
    <PatchName>ESP/        # Spriggit YAML — COMMITTED, source of truth
    Scripts/source/*.psc   # Papyrus source — COMMITTED
    Scripts/compiled/*.pex # COMMITTED via a .gitignore exception (CI can't compile Papyrus)
    tools/*.ps1|*.py       # generators — when a patch has them, never hand-edit what they generate
    spid/*_DISTR.ini       # SPID configs — COMMITTED; shipped via the manifest's "files" key
build/                     # build.ps1 + manifest.json
arch-docs/                 # all knowledge — see "Where the documentation is" below
  workspace/               #   this repo's toolchain: Spriggit, Papyrus, release shapes, testing, traps
  patches/                 #   README.md = index of every patch; ownership.md; one doc per patch
  modlist/                 #   list-wide conflict lessons (list-shaped records, EGO, mod gotchas)
  enderal/                 #   how Enderal works; install/engine facts; porting from Skyrim
  EGO/                     #   EGO analysis + conflict index
  magic/                   #   GENERATED magic dataset; /magic-extract regenerates it
  tools/                   #   SPID reference + its Enderal guide
reference/base/            # gitignored — Enderal/vanilla decompiles + script source, LOOKUP ONLY
reference/mods/            # gitignored — third-party list mods, serialized for lookup
modlist/                   # gitignored — the installed Zenderal MO2 instance, hundreds of GB
papyrus-source/            # gitignored — spare slot for unpacked .psc trees (see reference/base)
```

`src/` is the only place patch content goes. Each patch gets its own `src/<PatchName>/` folder, its
own `build/manifest.json` release entry, its own `arch-docs/patches/<PatchName>.md` and a row in
[`arch-docs/patches/README.md`](arch-docs/patches/README.md); the `/mod-new-plugin` skill covers
these. `reference/base/` contents (and the fact that `reference/base/Skyrim/` cannot be rebuilt) are in [`spriggit.md`](arch-docs/workspace/spriggit.md).

**Release shapes** — details and per-shape rules in
[`arch-docs/workspace/release-shapes.md`](arch-docs/workspace/release-shapes.md):

| Shape | Ships | Key rule |
|---|---|---|
| Patch | small override `.esp` mastering what it fixes | the default; ESL-flagged |
| Replacement | the third-party plugin rebuilt under its own filename | only with author permission; built in the [`enderal-mods`](https://github.com/whisperdealer/enderal-mods) repo, not here |
| Script-only | recompiled loose `.pex`, `"plugins": []` | never add/remove a `Property`; must sort ABOVE the mod in MO2 |
| SPID config | one `Zenderal - *_DISTR.ini`, `"to": ""` | archive root only (SPID is non-recursive); verify via `Registered X/Y` in the SPID log |

Two mutually exclusive upstream builds → two archives of **one** ModKey, not two plugins.

## Patches — look them up, don't guess

About 235 patches live here. Nothing about a single patch is in this file.

| Question | Where |
|---|---|
| Which patch does X? What does it ship, which FormIDs are its own? | [`arch-docs/patches/README.md`](arch-docs/patches/README.md) (grep it) |
| What is the state of patch P, and why is it built this way? | `arch-docs/patches/<P>.md`: *Current summary* first, history below |
| Does one of our plugins already own this record? What must load after what? What do I rerun? | [`arch-docs/patches/ownership.md`](arch-docs/patches/ownership.md) |

Before working on a patch, read its doc. After changing one, update its *Current summary*, its index row if the
one-liner, files or block changed, and `ownership.md` if ownership, load order or a rerun rule changed.

Rules that cut across patches:

- **One owner per record.** Whichever Zenderal plugin overrides a contested record owns it alone; a second plugin of ours
  touching it silently wipes the first one's entries.
- **`Zenderal - Patch Collection` holds the live copy of many patches.** Check the patch's doc for where it ships, and
  deploy there: an older copy in another mod can outrank or be outranked by it.
- **PG Patcher Output outranks Patch Collection** and keeps its own patched copy of each mesh it touched. After rebuilding
  a mesh, rerun PGPatcher or put the mesh in its blocklist.
- **Generated patches are never hand-edited.** Change the generator in `tools/` and rerun it.
- **Retired FormIDs are never reused**, and moved placed refs get new FormIDs: saves remember the old ones.
- **Generated assets, licensed sounds and other authors' files are not committed.** Before shipping anyone's assets,
  check permission and credit in the patch's doc.
- **Testing tools (`Zen*Trace`, `TestingCheats`) and `FogWoodDev` never ship.**

## Guardrails — how to work in this repo

These are distilled from real failures in this workspace's lineage. They cost test cycles to learn.

1. **Ground-truth before claiming.** Do not conclude a patch is or isn't needed, or that a record
   does what its name suggests, from the name alone. Read the serialized record, trace the
   FormKeys, and **show the evidence alongside the verdict**. If a mechanic depends on a third-party
   mod's compiled script, read that script's decompiled source — data-driven parts extend to your
   records, hardcoded index checks do not.
2. **Assume nothing transfers from Skyrim.** Enderal reuses the engine and almost none of the
   design. Progression, crafting, lighting, economy and the perk UI are all Enderal's own (see
   [`arch-docs/enderal/porting-from-skyrim.md`](arch-docs/enderal/porting-from-skyrim.md)). A pattern
   that is correct for Skyrim modding is a *hypothesis* here until you have read Enderal's record or script.
3. **Prefer a proven archetype to an invented mechanism.** Read
   `arch-docs/enderal-record-patterns.md` first. The engine fails silently: an inert record produces
   no error, so an invented mechanism costs a full build-deploy-launch-test cycle to disprove.
4. **Copy records verbatim; never retype hex.** When basing a record on an existing one, copy the
   file and edit the fields that differ. Hand-transcribing `Data:` blobs has produced odd-length hex
   that fails the build, and dropped array entries that fail silently. Prefer a script over
   retyping. Re-check array lengths after any edit.
5. **A patch's job is to forward, not to author.** The commonest patch bug is not a wrong value —
   it is an override that carries *your* change and silently reverts someone else's. Before
   overriding a record, look at every plugin in the list that already touches it and confirm the
   winning version of every field you are not deliberately changing. Check
   [`ownership.md`](arch-docs/patches/ownership.md) too.
6. **Ask for paths; don't hunt for them.** Install locations, modlist names, MO2 folders and mod
   names live in `tools.json` or in the user's head. Read the config or ask — filesystem-searching
   for them wastes time and lands on the wrong candidate.
7. **Verify the deploy target before blaming the records.** A mod in a wrongly-named MO2 folder is
   invisible; the game runs fine and the change simply isn't there. The `mod-deploy` skill checks
   this. Rule out "never loaded" before debugging "loaded but broken" — including a **stale deployed
   file** (check its timestamp against the build).
8. **A clean build is not a working patch.** Deserialize, xEdit and the Papyrus compiler all passing
   proves it *builds*. Only launching Enderal proves it *runs*. Say which of the two you have
   actually established.
9. **Recompile and re-commit `.pex` whenever a `.psc` changes.** CI cannot run the Papyrus
   compiler. `build/build.ps1` fails on a *missing* `.pex` but cannot detect a *stale* one.
10. **PowerShell 5.1 is the target** for build scripts and skills: `Set-StrictMode` is on, there is
    no `&&`/`||`, no ternary, no null-coalescing, and no built-in YAML parser. Write `-Encoding utf8`
    explicitly when a file will be read by other tools. Two further traps when bulk-editing YAML:
    - **The Spriggit YAML is CRLF, so `$` in a multiline regex does not match.** Use `(?=\r?$)` or
      drop the anchor, and always assert the replacement count and throw on zero. **[verified]**
      (Full text: [`testing-and-debugging.md`](arch-docs/workspace/testing-and-debugging.md#powershell-51-and-bulk-edit-traps-guardrails-10-and-11-in-full).)
    - `Join-Path` takes **two** arguments in 5.1; nest the calls.
    - **Never rewrite a UTF-8 doc with 5.1's `Set-Content -Encoding utf8`** — it double-encodes every
      `—`. Use the Edit tool.
11. **Bulk record edits should be scripted, verified by count, and re-validated after.** Generate
    them from `reference/` with a script that *asserts* what it changed, then re-resolve every
    FormKey the patch emits against the serialized masters. `000014:Skyrim.esm` (PlayerRef) is
    **absent from `reference/base/Skyrim/`** despite being valid — allow-list it. **[verified]**

## FormKey discipline

- **New** records use the patch plugin's own name as the FormKey suffix: `<hex>:<PatchName>.esp`.
- **Overrides keep the defining master's suffix** — that is how you tell at a glance which records
  you invented and which you are modifying:

  | Suffix | Means |
  |---|---|
  | `:Enderal - Forgotten Stories.esm` | a record Enderal itself created — **71%** of its records |
  | `:Skyrim.esm` / `:Update.esm` | a vanilla FormID. May be untouched vanilla, **or Enderal content sitting on an overridden vanilla record** |
  | `:<SomeMod>.esp` | overriding a third-party list mod — check *its* load position |
  | `:<PatchName>.esp` | a record this patch invented |

- **Master order in `RecordData.yaml`** is load order:
  `Skyrim.esm`, `Update.esm`, `Enderal - Forgotten Stories.esm`, then any third-party plugin you
  override, in list order. FS survives as a declared master and may be referenced freely.
- **ESL (`Small`) plugins are constrained to FormIDs `0x800–0xFFF`.** Patches should almost always
  be ESL-flagged — a list carries a lot of them and the 254-plugin limit is real. Note that
  *overrides consume no new FormID*, so an ESL patch can override thousands of records and still
  only need a handful of the 2048 new-record slots.
- Allocate a **contiguous block per feature** for readable diffs.
- ALWAYS grep the whole workspace (your patch folders + `reference/`) for a hex FormID before
  assigning it — use the `formkey-check` skill.
- **Before "injecting" a vanilla FormID Enderal lacks, grep `FormKey: <id>` unanchored** — it may be
  a placed reference inside a cell file (`10CED7` is a REFR in Enderal). **[verified]**

### Useful FormKey constants

Engine-hardcoded, so Enderal's `Skyrim.esm` keeps them. **Do not extend this table from Skyrim
documentation** — look records up in `reference/base/` and cite the EditorID you found.

| FormKey | Meaning |
|---|---|
| `000014:Skyrim.esm` | PlayerRef |
| `000038:Skyrim.esm` | GameHour global |
| `000039:Skyrim.esm` | GameDaysPassed global |
| `000010:Skyrim.esm` | MapMarker base |
| `000034:Skyrim.esm` | `XMarkerHeading` base (verified in `reference/base/Skyrim/Statics`) |
| `10F63C:Skyrim.esm` | MapMarkerRef LocationRefType (required for discoverability) |
| `013F42:Skyrim.esm` | `RightHand` EquipType |

## Papyrus — the rule that matters

The compiler's `-i` path is **first-wins**, and 55 script names exist in both Enderal's and Skyrim's
trees, so Enderal must come first: **[verified]**

```
-i="<your source>;<papyrusSource.enderal>;<papyrusSource.skse>;<papyrusSource.vanilla>;<importDirs...>"
```

**Your own folder first is mandatory for a fork of a SureAI script:** the compiler finds the script by
*name*, so with Enderal's tree first it compiles SureAI's copy and still says `1 succeeded`.
UnskippableCinematics shipped all 7 scripts unmodified this way (found 2026-11-14). Assert in the
generator that the `.pex` holds something only the fork has. **[verified]**

Enderal ships real source for its own (`_00E_`) scripts in `ScriptsEnderal.zip` — read that instead
of decompiling. Toolchain, import-dir table, CK and BSA extraction:
[`arch-docs/workspace/papyrus.md`](arch-docs/workspace/papyrus.md). Record any new import dir there.

## Traps — the triggers

Each of these cost a full debugging cycle. The full text, grouped the same way, is in
**[`arch-docs/workspace/traps.md`](arch-docs/workspace/traps.md)**: read the group before working in that area.

**[Records and load order](arch-docs/workspace/traps.md#records-and-load-order)**
- Containers, leveled lists and inventories are replaced wholesale by the last override.
- EGO overrides 6203 records: grep [`conflict-index.md`](arch-docs/EGO/conflict-index.md) first and build from EGO's YAML.
  FS overrides base Enderal: grep `reference/base/EnderalFS/` before `Skyrim/`.
- A third mod loading after ours reverts us silently. Re-run conflict greps when a mod's enabled state changes.
- Exterior refs need 4 scaffolding files; alias scripts need `Object:`; generated navmesh parent cells are `Y, X` and every
  NAVM needs a NAVI entry. Each fails silently or crashes.
- Saves keep `Auto` property values and placed-ref positions: rename the property, give the ref a new FormID.
- `PlaceAtMe(form, 1, True, True)` places the thing disabled.
- Dialogue added to a start-game quest of a plugin the save already has needs `SEQ/<plugin>.seq`.
- Enderal's cell EditorIDs are German (Riverville = `Flusshaim*`, Ark = `CapitalCity*`).
- Porting a Skyrim mod: use the **`skyrim-to-enderal-porter`** subagent first, then **`enderal-magic-porter`** for magic.

**[Papyrus](arch-docs/workspace/traps.md#papyrus)**
- Never compare an array with `None`; never name a local `x`, `y` or `z` in an ObjectReference script.
- Every `While` loop needs a `Utility.Wait`; `GetCurrentRealTime()` restarts at 0 each launch.
- A `.pex` string over ~4 KB (docstrings count) crashes at load. A `Sound` is a SOUN, never an SNDR.
- Never `Delete()` an actor that was just fighting: disable it now, delete it 20 s later.
- `OnHit`'s `akWeapon` is a `Spell` on combat-framework hits.
- Moving a loaded ref fires its `OnLoad` again: an `OnLoad` that moves its own ref must check first.

**[NPCs, AI and world placement](arch-docs/workspace/traps.md#npcs-ai-and-world-placement)**
- An NPC on a `HoldPosition` package neither travels nor can be talked to.
- Navmesh height is not the ground, and a load door's origin is not its floor.
- In an interior with room markers, anything outside every room box is unlit.
- TrueHUD drops a boss bar when combat ends; restart combat ~2.5 s later, not at once.

**[Animation and first person](arch-docs/workspace/traps.md#animation-and-first-person)**
- HKX: copy the source clip's float tracks after PyNifly; keep annotation strings aligned (an odd offset fires empty).
- First-person arms are drawn from their own camera (`firstPersonCameraObj`), not `WorldRootCamera`.
- `SetBooleanGraphVariable` perk conditions are evaluated once, at graph init. `PowerAttack_Start_End` also fires on
  first-person light attacks.

**[Meshes, textures and facegen](arch-docs/workspace/traps.md#meshes-textures-and-facegen)**
- Weapon meshes need the root `Prn` string; assert every lighting shader type is 0–19 after a splice.
- texconv needs `-sepalpha` for Complex Material masks.
- An NPC's own facegen is two files, head mesh and FaceTint; a missing tint crashes the renderer.

**[Voice files](arch-docs/workspace/traps.md#voice-files)**
- A wrongly truncated `.fuz` name looks like "no dialogue": use Fog Wood's `voice_name`.

**[SKSE plugins, SPID and debugging](arch-docs/workspace/traps.md#skse-plugins-spid-and-debugging)**
- Crash logs are `crash-*.log` in `OneDrive\Documents\My Games\Skyrim Special Edition\SKSE\`; the Papyrus log is in
  `…\Logs\Script\`. For a load crash, bisect the plugin header and masters before the records.
- Any SKSE plugin that looks up vanilla EditorIDs is silently dead in Enderal. A clean SPID log does not mean the item
  arrived.
- `CopyFile` calls fail in game (Enderal's `SkyrimRedirector.dll`); `CopyFile2` works.

## Where the documentation is

| Read this | For |
|---|---|
| **[`arch-docs/workspace/`](arch-docs/workspace/)** | **This repo's toolchain** — Spriggit pin and recipes, Papyrus, release shapes, testing/debugging, voice files, [traps](arch-docs/workspace/traps.md) |
| **[`arch-docs/patches/`](arch-docs/patches/)** | **The patch index, [record ownership](arch-docs/patches/ownership.md), and one doc per patch** — what it does, why, and the postmortems |
| **[`arch-docs/modlist/`](arch-docs/modlist/)** | **List-wide conflict lessons** — list-shaped records, EGO, third-party mod gotchas |
| **[`arch-docs/enderal/`](arch-docs/enderal/)** | **How Enderal actually works** — start with [`plugin-architecture.md`](arch-docs/enderal/plugin-architecture.md); install facts in [`install-and-engine.md`](arch-docs/enderal/install-and-engine.md); [`porting-from-skyrim.md`](arch-docs/enderal/porting-from-skyrim.md) before assuming a Skyrim mod works |
| **[`arch-docs/EGO/`](arch-docs/EGO/)** | **How EGO works and how to patch around it** — start with [`patching-ego.md`](arch-docs/EGO/patching-ego.md) |
| `arch-docs/enderal-record-patterns.md` | Record shapes that build clean and do nothing in-game — the highest-value read before authoring |
| `arch-docs/zenderal-curation.md` | What is actually in the list and why |
| `arch-docs/zenderal-controller-setup.md` | Controller stack setup |
| **[`arch-docs/magic/`](arch-docs/magic/)** | **The actual in-game value of every magic record** — regenerate with the `magic-extract` skill |
| [`arch-docs/perks/`](arch-docs/perks/README.md) | Every Memory-Point perk/talent star (prereqs, ranks, winning text) — `Run-PerkExtract.ps1` |
| [`arch-docs/tools/spid.md`](arch-docs/tools/spid.md) | **SPID reference** for 7.3.x |
| **[`arch-docs/tools/spid-in-enderal.md`](arch-docs/tools/spid-in-enderal.md)** | **SPID in Enderal** — read before installing or authoring a `_DISTR.ini` (only 198/318 keyword entries register) |
| [`arch-docs/ordinator/`](arch-docs/ordinator/) | **Ordinator perk overhaul, studied for cherry-picking** — why it can't be installed in Enderal, which of its 469 perks are entry-point-only vs scripted |

Per pillar: combat patches start at [`arch-docs/enderal/combat.md`](arch-docs/enderal/combat.md),
visuals at [`visuals-and-world.md`](arch-docs/enderal/visuals-and-world.md), and anything touching
progression, potions or scripts at
[`progression-and-classes.md`](arch-docs/enderal/progression-and-classes.md) /
[`crafting-alchemy-economy.md`](arch-docs/enderal/crafting-alchemy-economy.md) /
[`scripting-and-actorvalues.md`](arch-docs/enderal/scripting-and-actorvalues.md).

Edit `.psc`/YAML, never the binary `.pex`/`.esp`. Commit source, not build artifacts.

## Never search from the filesystem root
Do not run `find /` (or any recursive search starting at `/`) in Bash. On this PC it walks into
Windows' device namespace and crashes the system via a vJoy driver bug (BSOD 0x3B in vjoy.sys).
Always search a specific folder instead, e.g. `find /e/Zenderal ...` or `find /c/Users/frien ...`.