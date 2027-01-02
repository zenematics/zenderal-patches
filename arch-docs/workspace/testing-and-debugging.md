# Testing and debugging

Deploying, loading in xEdit, reading crash logs, and the load-time failure modes that produce no error.

> Moved out of `CLAUDE.md` on 2026-10-13. Text is verbatim; `[verified]` marks and dates are as originally recorded.

## Testing in MO2 and xEdit

MO2 instances under `$Tools.modlistsRoot`, or the Zenderal instance at `$Tools.modlistRoot`.
Use the `mod-deploy` skill rather than copying by hand.

**xEdit must run in Enderal mode:** use a copy named `EnderalSEEdit.exe` or pass **`-EnderalSE`**.
**[upstream]** Plain SSEEdit mode reads the Skyrim game folder and INI and will not see Enderal's
plugins at all. Pass the switch yourself — there is no skill that does it for you.

> **xEdit lives inside the instance now, and the release archive contains no `EnderalSEEdit.exe` —
> you make it yourself.** **[verified 2026-08-27]** xEdit **4.1.5f** is installed at
> `<modlistRoot>/Tools/EnderalSEEdit 4.1.5f/`, which is the exact path the Zenderal
> `ModOrganizer.ini` "EnderalSEEdit" entry already expected (it also passes
> `-D:"<Stock game\Data>" -enderalse`). The `.7z` from
> [TES5Edit releases](https://github.com/TES5Edit/TES5Edit/releases) ships **only** the generic
> per-family binaries — `xTESEdit64.exe`, `xFOEdit64.exe`, `xSFEdit64.exe`, plus `BSArch64.exe` and
> `Edit Scripts/`. **xEdit selects its game mode from the executable's NAME**, so
> `EnderalSEEdit.exe` and `EnderalSEEditQuickAutoClean.exe` here are plain copies of
> `xTESEdit64.exe`. Confirmed working: the running process's window title reads
> `EnderalSEEdit 4.1.5f x64`, and the binary carries `EnderalSE` as a recognised mode string.
>
> Before this, **every** `xedit`/`bsarch` path in `tools.json` pointed into
> `C:/modding/mod-projects/claudemoddev/modlist/tools/`, **which no longer exists** — that whole
> shared tools folder is gone. `tools.json` now points at the in-instance install. **`champollion`
> was in that same dead folder and is still NOT installed**; its key is blanked so `Assert-Tool`
> fails loudly. Reinstall from
> [Orvid/Champollion releases](https://github.com/Orvid/Champollion/releases) if you need to
> decompile a third-party `.pex` — Enderal's own scripts need no decompiler, `ScriptsEnderal.zip`
> is real source.

## Crash logs are written to the SKYRIM SE folder, not Enderal's

**[verified]** Crash Logger SSE (and the other SKSE plugin logs — `skse64.log`, `EnderalSE.log`,
`po3_*.log`) land in:

```
C:\Users\<you>\Documents\My Games\Skyrim Special Edition\SKSE\crash-<timestamp>.log
```

**not** `…\My Games\Enderal Special Edition\SKSE\`, which holds only the INIs and saves. Looking in
the Enderal folder and finding nothing is what makes a crash look like it produced no log at all —
it did. Read the newest `crash-*.log` by mtime and check `Working Directory:` says Enderal before
trusting it.

Two fields to read first, before the call stack:

| Field | Means |
|---|---|
| `PLUGINS: Total: 0` | crashed **during** file loading — the data handler never populated. Suspect the plugin header/masters, not records |
| `PLUGINS: Total: <n>` with a full list | plugins loaded fine; it is a content or runtime problem |

The plugin list in a `.ess` save is a second, independent source for what the engine actually
loaded — useful when the game will not start at all.

**When Crash Logger writes nothing, Windows usually still caught it.** **[verified 2026-11-06]** On the curator's
PC a crash in Better Third Person Selection left no `crash-*.log`. Two places still had it:

- **The WER report** `C:\ProgramData\Microsoft\Windows\WER\ReportArchive\AppCrash_SkyrimSE.exe_*\Report.wer`
  (UTF-16). It names the fault module, its version and timestamp, the exception code and the offset (`Sig[3]`–`Sig[7]`).
  `EventTime` is a FILETIME in UTC.
- **A minidump** in `%LOCALAPPDATA%\CrashDumps\SkyrimSE.exe.<pid>.dmp` (WER LocalDumps is on here).
  - Python's `minidump` package reads the exception record, the faulting thread's registers and every thread's
    stack. Resolve the stack values against the module list, and disassemble the module at the offset.
  - These dumps hold stacks and modules but **not the heap**, so they cannot name a reference or a node.
  - `src/ZenExceptionTrace/tools/minidump_stack.py` reads such a dump with no extra package: the exception record, the
    faulting thread's registers, the modules and the stack's return-address candidates as module+offset (stale values
    included: the faulting frame's true return address sits at its entry RSP). SkyrimSE.exe offsets map to Address
    Library IDs (`versionlib-1-7-104-0.bin` is format 5: `offs[id]` from byte 96, bisect); a DLL's offsets are read with
    BuildTools' `dumpbin -DISASM` (VSROOT in `lib/rebuilds/_env.cmd`; under Git Bash set `MSYS2_ARG_CONV_EXCL="*"` or
    `/NOLOGO` turns into a file path) plus its `.pdata` table (fold chained unwind entries into their primary function).
  - **Exception parameters `(0, 0xFFFFFFFFFFFFFFFF)` are not a null read.** That is Windows reporting a #GP, and a #GP
    on a `movdqa`/`movaps` with a stack operand means the function was ENTERED with a misaligned stack (entry RSP = 0
    mod 16 instead of 8; recompute it from the fault RSP and the prologue). The culprit is a hook or trampoline somewhere
    above that frame, never the data the function was handling, and never a plugin's records. **[verified 2026-11-28]**
    `EngineFixes.dll+96E34` (7.0.21: string-less static TBB/CRT allocator code under its `bOverrideRenderPassCache`
    patch, hook `+3A560` / `+64E80` = a `BSRenderPass` allocation) on the main thread 2 s after a save thawed, chained
    render loop -> `CommunityShaders.dll+2AC3EC` (Bottled Shaders 1.0.27) -> game (IDs 106567 -> 106576 -> 107636)
    -> Engine Fixes. Crash Logger wrote nothing; WER's report and dump had it. Two plugin builds had been deployed
    minutes before (Fog Wood's race copies, Perk Overhaul's thief perks); neither was on the stack.

The previous session's Papyrus log is `Papyrus.1.log`, kept after the relaunch, while every SKSE plugin log is
rewritten.

**A freeze leaves no crash log at all, but Shatterveil's watchdog dumps it.** Once the main thread has been silent for
10 s, it writes `C:\Users\frien\AppData\Local\Shatterveil\hang-<date>-<time>.dmp` (see `Shatterveil.log`; the main
thread's id is in that log line).

- Read every thread with the `minidump` package. A job thread has `SkyrimSE.exe+CEB1DD` (ID 68445) at its base.
- The thread whose RIP is **not** in an `ntdll` wait is the one the main loop is waiting on.
- Resolve its frames with the format-5 `versionlib-1-7-104-0.bin` (a plain offset array indexed by ID).
- Most of these dumps are 10 s stalls the game recovered from (shader compiles, LightPlacer). Only one the player had
  to kill is a real freeze.

> **Since the 1.7.104 update (2026-10-21) the list's crash logs come from Crash Logger SSE again.**
> **[verified 2026-10-23]** `CrashLoggerSSE v1-25-0-0` writes
> `C:\Users\frien\OneDrive\Documents\My Games\Skyrim Special Edition\SKSE\crash-<timestamp>.log` (Documents is
> OneDrive-redirected), with `Working Directory: E:\Zenderal\Stock game`. The Papyrus log is next door in
> `…\Skyrim Special Edition\Logs\Script\Papyrus.0.log`. .NET Script Framework (1.5.97 only) wrote its last log on
> 2026-10-15. The note below is the 1.5.97 era:
>
> **The Zenderal list ships NO Crash Logger DLL — its crash logs come from .NET Script Framework.**
> **[verified 2026-10-10]** The MO2 mod `Crash Logger SSE AE VR - PDB support` contains only
> `SkyrimSE.pdb` (the symbols add-on), no `CrashLogger.dll`, so nothing writes `crash-*.log`. The
> active crash handler is `.NET Script Framework` (`Debug.CrashLog.Path = "Data\NetScriptFramework\Crash"`),
> which under MO2 lands in **`<modlist>\overwrite\NetScriptFramework\Crash\Crash_<date>.txt`**. The
> `crash-*.log` files in the Skyrim SE `SKSE` folder are from other lists (e.g. `Working Directory:
> C:\Modlists\LoreRim\...`). The SKSE plugin logs (`skse64.log`, `TheosRenderPipeline.log`, `po3_*.log`)
> DO still go to `…\My Games\Skyrim Special Edition\SKSE\`, and Documents may be OneDrive-redirected.

### Crash signatures already explained

| Signature (1.7.104) | Means | Doc |
|---|---|---|
| `EXCEPTION_BREAKPOINT` at `SkyrimSE.exe+0CC4904` (ID 67551+0xD14), Havok thread | Havok's MOPP VM met an opcode that doesn't exist: a mesh's collision MOPP is broken. SkyParkour's `ShapeCast` on the stack = its ledge check found it | [`patches/CollisionMoppFix.md`](../patches/CollisionMoppFix.md): rerun its `tools/01 --all-sources`, which reports every broken MOPP in the list |
| `EXCEPTION_BREAKPOINT` at `SkyrimSE.exe+0B91E6F` (ID 62402+0xBFF, `int3`), `hkpWorldRayCaster` + `hkScaledMoppBvTreeShape` in the registers, often under HDT-SMP's `ActorManager::setSkeletonsActive` | The same broken MOPP code as `+0CC4904`, read by the **ray-cast** MOPP walker (ID 62402): it sends exactly the same undefined opcodes to its int3 (`RDX` = the opcode it read, `0xBF` on 2026-11-16). That one was Ark's hanging street lamp in the market district (cell `070791`), back from PG Patcher Output after the fix tool had dropped it; walk the cell's meshes with the fix tool to find the mesh | [`CollisionMoppFix`](../patches/CollisionMoppFix.md) (rebuilt 2026-11-16 with the PG Patcher feed) |
| `EXCEPTION_ACCESS_VIOLATION` at `SkyrimSE.exe+10E675B` (ID 80713+0xBB, `movzx ecx, word ptr [rdx+rax*2]`), called from 80699 under a Havok ray or shape query; `hkpCompressedMeshShapeShared` / `hkScaledMoppBvTreeShape` on the stack | A collision MOPP leaf hands out a key past its compressed mesh's index list, and the engine reads past it into a garbage vertex number (RAX = vertex × 3; R14 often holds the key's index). 11 meshes in the list, SureAI's/Bethesda's data, one bad key each; the first log (2026-11-09) was Hit Where You Aim's crosshair ray through a desert Mangrove Fan Palm (key index 198 = R14) | [`patches/CollisionMoppFix.md`](../patches/CollisionMoppFix.md) (second fault): its `tools/01` drops every such leaf |
| `EXCEPTION_ACCESS_VIOLATION` at `SkyrimSE.exe+10AA1FC` (ID 79445+0x1C, `mov eax, [rax+0x04]`), RDX `FFFF`, called from 25834 (`FOCollisionListener` in R15), `bhkCompressedMeshShape` in RBP | Something touched a collision mesh whose big triangles name **material 65535**, which doesn't exist; the game reads 512 KB past the material list. 37 meshes in the list have it, nearly all SureAI's own. First seen: mesa 2027-01-01, a coin touching the scroll stack `enderal\scrolls\scrolls05.nif` in the Riverville mayor's house. Fixed in Collision MOPP Fix 2027-01-01, unverified in game | [`patches/CollisionMoppFix.md`](../patches/CollisionMoppFix.md#fourth-fault-big-triangles-without-a-material-fixed-2027-01-01-unverified-in-game) |
| `EXCEPTION_ACCESS_VIOLATION` at `SkyrimSE.exe+1569484` (ID 107783+0x14, `cmp dword ptr [rcx+0x18], -1`, RCX 0) under 106352 and 106335, a `BSTriShape` `"Block (0, 0)"` in RDX/RBP, R15 a plain `(void*)` | A ground quad's material was freed while the main thread was lighting it. 106352 checks `property+0x70` (light data), loops over the active lights, reads it again: now null, which is what the property's destructor (105522) leaves. **Verified in the DLL:** Bottled Shaders' True PBR land hook runs the game's own setup first (18791: sets a material, queues the quad for lighting at +0x34F through 106330), then builds a PBR material and swaps it in (`CommunityShaders.dll+116A733` drops the last reference), with no lock. Public Community Shaders source has the same order. **Inferred:** the overlap itself (no dump). The light and the plant the log names are only the last ones processed. Smooth Terrain swaps vertex data only. First seen: curator 2027-01-01 20:01, walking in Vyn, 1 of 20 logs. Not fixed. Planned: at the 18791+0x34F call, hold a reference to the quad's material and drop it on the main thread | none |
| `EXCEPTION_ACCESS_VIOLATION` at `SkyrimSE.exe+0FDDB2D` (ID 76207+0x6D, `call [rax+0x150]`), `15661` and `ImmersiveEquipmentDisplays.dll` on the stack | The game re-hangs an actor's weapon on a biped 3D root that was already freed. It is a use-after-free in vanilla code: IED is only the hook trampoline, and pistol holsters never reach this path. Seen 6 times (2026-10-24 to 11-07), always on undead or goblins whose races our DF patches give limbs. The sixth (a player, Fog Wood arena) came with the stump caps already off and on a corpse the arena had just `Disable()`d + `Delete()`d, so the caps were not the cause and script deletion of a corpse is one way to free the root | [`patches/EnemyDensity.md`](../patches/EnemyDensity.md): see its third to sixth crash postmortems. Ask for `DismemberingFramework.log` before the player relaunches |
| `EXCEPTION_STACK_OVERFLOW` at `SkyrimSE.exe+07E98BB` (ID 43870+0xAB, `comiss xmm4, [rcx]`), RSI around −16000, Havok/raycast frames | The game's raycast-hit quicksort ran off the stack on a NaN hit distance. The NaN came from a convex hull with zero plane normals: seen three times in the Ark bank vault (JS Common Cages' cage), from a guard's foot IK or the player's crosshair pick. The same player (RTX 5080, list with TRP 0.6.5) hit it twice more on 2026-11-09, both in The Hollow Hand `11F9C5`. The cell's 237 meshes and skeletons are clean; the 18:56 stack holds a dropped `DwarvenScrapBent` loot item, whose JS Dwemer Artifacts mesh (`DwarvenScrap2.nif`) has 28 zero-normal hulls that the fix repairs. Their release (plugins from 11-06 and 11-09) ships the fix, so the source is still open; reproduce with their save **Second source (2026-11-13):** the hit list on the stack (64-byte `hkpRootCdPoint`s from about `RSP+0x180`: position, normal + distance, then cast collidable A, its key, hit collidable B, its key) holds entries whose position and normal are all `0xFFFFFFFF`, an unfilled contact with valid A/B pointers. B's key names the triangle. Two crashes in the Golden Mare Mill (FS cell `001515`, Golden Mare Mill SE), both on the camera's collision sweep during the auto vanity camera, failed at key `000C0061` of the Noble Gothic Rug `003F4D` (`runs\deco\rugs\rug_01.nif`, SureAI's own collision, also in ETATU's copy). That triangle is one quantum (0.001 Havok units) wide and 3.1 long; the other hits on the same collidable sit on that rug's triangles at the logged positions. List-wide, 214 MOPP keys in 129 meshes name a triangle that thin. The two Hollow Hand crashes failed at key `00040015`: the Silvergrove door stairs' key past their compressed mesh, which Collision MOPP Fix has closed since 2026-11-09 (the player's install predated it). **Fixed 2026-11-13:** Collision MOPP Fix closes every MOPP leaf whose keys all name a triangle at most one quantum wide (214 keys, 129 meshes, the rug included) | [`patches/ConvexPlanesFix.md`](../patches/ConvexPlanesFix.md): rerun its `tools/01` to rescan the list. First ask whether the player's `mods\Zenderal - Convex Planes Fix` exists and is ticked above PG Patcher Output | To read the hit list: decode the unfilled entry's B key with each candidate mesh's `bitsPerWIndex`, and find the mesh whose MOPP has that key and every other key B produced. Details and the list-wide count: [`patches/CollisionMoppFix.md`](../patches/CollisionMoppFix.md), *Thin triangles*
| `EXCEPTION_ACCESS_VIOLATION` at `SkyrimSE.exe+0E49E52` (ID 88580+0x122, `movzx esi, word ptr [rcx+0x42]`, RCX 0, reads 0x42), called from 88583 / 88584 / 88615, 82084 and the main loop (36555, 36564) below | The game drew a menu text field whose text had a character but no format yet. Both known cases are the **dialogue menu's `SubtitleText`** (stack: field x 17580, width 15920 twips): the curator 2026-11-29 (Tilda's shop line, first character `W`) and mesa 2026-12-31 (new game, first talk with the father, first character a space). Suspect: Dragonborn Voice Over 2.0.2.2 changes that text from SKSE's `AddTask` queue, which runs on worker threads, while the main thread draws it. The queue is **[verified]**; the overlap itself is inferred. Rare and timing-dependent. Fixed in ZenDBVOSexDefaults 1.5.0 (DBVO's tasks moved to the UI queue), unverified in game | [`patches/DBVOSexDefaults.md`](../patches/DBVOSexDefaults.md#fixed-in-150-dbvos-subtitle-write-can-crash-the-dialogue-menu-2026-12-31) |
| `EXCEPTION_ACCESS_VIOLATION` at `BetterThirdPersonSelection.dll+175F7D` (BTPS 0.9.0, `lock inc dword ptr [rax]`) on a job thread, **no crash log** (only `%LOCALAPPDATA%\CrashDumps`), entered from `SkyrimSE.exe` ID 64910+0x45C's call to 64911, which BTPS hooks | BTPS takes a reference (`NiPointer` increment at object + 8) on a 3D object pointer that is garbage: `-1` (write to `0x7`) on 2026-11-15 00:19, `0x400000008` on 2026-11-06 20:24. That 3D was freed under BTPS's walk, a race with whatever tore a model down that frame. Both hit mid-combat in the Fog Wood arena (corpses dismembered, doomed and swept, Argent Verdict beams and orbs placed and deleted, 11-06 Cyclone pushes); the 11-15 one came while the player was hitting a Marauder going out of bleedout. **Third, 2026-12-11 18:06 (curator, first person, Fog Wood wave 4), after the mitigation below:** garbage `0xBF5061FABF47EF07`. The last enemy (Elite Cave Troll) had died ~2.5 s earlier and the wipe worker was disabling the wave's 18 corpses (`wave 4 cleared, 18 corpses listed` at 18:06:21; Disable, then Delete a second later). The player had a musket drawn (Clockwork Thunder, mid-reload). The walk is BTPS's subtree test (`+0x92CE0`): it goes through a node's child array (`[node+0x118]`, count word `[node+0x120]`) to depth 2, takes a reference on each child (`+0x175F70`), and compares `[child+0xF8]` with a ref. The player was in R12. BTPS's caller this time was not on the scanned stack. The dump has no heap memory, so the player's combat flag can't be read; most likely out of combat. BTPS is closed source (no public repo); MO2 lists 0.9.0 as newest | Mitigation (2026-11-15, curator's choice): BTPS `bIsEnabledInCombat = 0` (the game's own crosshair selection in fights) in the `MCM/Settings/BetterThirdPersonSelection.ini` that wins: `Zenderal - Input Defaults` for players (priority 57, above Complete Controller Setup and Zenderal - Settings), `Zenderal - Personal Keybinds` on the curator's PC, and [`ControllerLayout`](../patches/ControllerLayout.md)'s copy (opt-in, outranks both). It held through 26 days of arena testing. The 12-11 crash fell in the gap it leaves: out of combat just after a wave, while the arena deletes corpses. Next step offered: `bIsEnabledWithWeaponsDrawn = 0` (an existing BTPS MCM option) in the same three files; nothing in the logs shows whether it skips the crashing code |
| **Freeze** (no crash log): Shatterveil hang dump with a job thread running in `SkyrimSE.exe+B47660–B4766C` (ID 60796+0x54E), under `TtRayCstCached`/`TtworldCastRayCollector`/`TtPickObject` and `BGSImpactManager::PlayImpactEffect` (36215) | A ray cast with a non-finite or absurd value: the loop `while (x >= (float)i) i++` never ends for +inf or anything above ~2.1e9, while NaN exits. Seen three times, all Fog Wood arena fights: 2026-11-06, and 2026-11-14 at 21:36 (dumped) and 22:57 (no dump: the game was in the background by the 10 s mark, so Shatterveil wrote none). **The 11-14 dump names the call [verified]:** the `ObjectReference.PlayImpactEffect` native (ID 56208, called from 56624, calls 36215) has its stacked arguments right above its return address: pick direction **(0, 0, 0)**, length 512, `false`, `true`. The only calls in the list with those arguments are Enhanced Blood Textures' blood spurts: 12 in `zbloodnpc` (the *DF - Enhanced Blood Textures Patch* copy wins), on ragdolling corpses, kill moves and wolf hits. FEC passes (0, 0, -1, 512/128, true, true); EBT's other calls aim (x, y, -1); Deflection's `FL_VFXScript` is also (0, 0, 0) but length 1. The ray start was an ordinary position, but the end handed to the grid walk was (1.4e25, 1.4e25, start z) (equal x and y), so `while (end >= cell) cell++` never ends. 36215 normalises a zero direction to zero (no ray), and it plays nothing when its pick misses, so these spurts almost never show at all. What makes one in many go wrong cannot be read from a stack-only dump. **The 11-06 FEC attribution is withdrawn**: its 512.0/-1.0 were only somewhere on the stack, not read from the argument slots. Read the slots: `+0x28..+0x58` above the 56624 → 56208 return address | [`BloodSpurtFreezeFix`](../patches/BloodSpurtFreezeFix.md): EBT's `zbloodnpc` without its 12 zero-direction spurts (2026-11-14, unverified in game) |
| `EXCEPTION_ACCESS_VIOLATION` at `oxygenMeter2.dll+0016FC3` (`mov r8, [rsi+0x60]`, RSI 0), `oxygenMenu*` on the stack, job threads in `kLoadScreen` | Oxygen Meter 2's breath-meter update (the winning copy is Nexus 195918's 1.7.104 rebuild, GPL-3.0) reads the PlayerCharacter singleton (ID 403521) without a null check. During some loading screens it is null. Seen 5 times on the curator's PC (2026-10-28 to 11-07): three at ~40 s after launch, one at 74 s, one 6 min in. It is the DLL's only read of the player (function `+16E90`). Its "no value" exit is `+1717E`, and fixed by a null-check stub in the 21-byte `int3` run at `+955DB` | [`patches/OxygenMeterLoadFix.md`](../patches/OxygenMeterLoadFix.md) |
| `EXCEPTION_ACCESS_VIOLATION` at `SkyrimSE.exe+06AEF73` (ID 37952+0x13, `mov r9, [rbx+0x38]`, RBX 0) under `CoreImpactFramework.dll` frames, inside a projectile impact; the hit actor on the stack has FormID `0x00000000` | `Actor::IsBlocking` called on null by Core Impact Framework's `SetDeferredHit` (`DeferredHit.hpp`): its `GetValidReference` rejects an actor already torn down (FormID 0 / `FFFFFFFF` / Deleted) and the code uses it anyway. Still in CIF 2.0.9. Seen once (a player, 2026-11-08, pistol bullet on a Fleshless Lost One in Old Aisolon); why the skeleton was already gone is unknown | [`patches/CoreImpactRemovedTargetFix.md`](../patches/CoreImpactRemovedTargetFix.md) |
| `D3DCOMPILER_47.dll` / `CommunityShaders.dll` `ShaderCache` frames, minutes after launch | Bottled Shaders' background shader compile on a cold cache (seen on the curator's and players' PCs); each compiled shader is cached, so a relaunch continues | — |
| `EXCEPTION_ACCESS_VIOLATION` inside `nvwgf2umx.dll` on a thread that starts in the driver (`KERNEL32+2DDA7` → five or six `nvwgf2umx` frames, Thread Priority 1), no game or mod frame anywhere; or a `DX::com_exception` with `HRESULT 0x887A0005 (DXGI_ERROR_DEVICE_REMOVED)` thrown from Bottled Shaders | NVIDIA's D3D11 driver crashing in its own worker thread on a garbage pointer (e.g. `rbx = 0x24200000001`), or the GPU device lost. The log cannot name a cause. Two players (2026-11-07 RTX 4060 Ti + **i7-14700F**, device-removed at 8 min then this at 5 min; 2026-11-10 RTX 4070 + **i7-13700KF**, at 4 min) share the exact driver path (`+06A480F`, `+06A4770`, `+06991AD`, `+0B9430A`, `+0FD36D6`: same driver version). Both are **RTX 40 (Ada)**, driver 621.14. **Lead: Theo's Render Pipeline fails on the first frame in the world.** Both players' `TheosRenderPipeline.log`s (11-07: TRP 0.6.0; 11-10 18:49: TRP **0.5.2**, rolled back from the shipped 0.6.5 on the curator's request to test for a regression) show the same failure, so it is **not new in 0.6.x**: 0.5.2, 0.6.0 and (by the 07:15 crash) 0.6.5 all hit it, right after `player camera ready` and `[CS Adapter] NR input=post-processing scene allocation=...`: `[SourceDLSSG] depth copy failed HRESULT=0x80070057`, then three `[NvidiaHost] outer Present failed result=0x80070057`. For the 4060 Ti player, that was at 16:44:55.769; the driver crash log is 16:44:58. The 4070's 18:49 session then ran 5 minutes with `CS world NR stage failed` every 5 s and frame generation never on; its log stops at 18:56:25 (TRP logs no shutdown, so it is unknown whether that ended in a crash). The curator's TRP 0.6.5 on an RTX 5090 never logs it: `[DLSSNR Source] feature initialized`, then `frame generation DLSS-G x2`. Differences on the failing side:<br>- **Neural Rendering**: on in Zenderal - Settings' `TheosRenderPipeline.User.ini` (`NeuralRenderingEnabled = true`, NR after upscaling, since 2026-10-23). TRP ships it off. Its DLL is absent from the crash logs because its setup failed, not because it was off.<br>- **Native render size**: render = output (1920x1080, 2560x1440). The curator's renders 1976x847 into 3360x1440.<br>- **The Ada route** (`selected route=Ada`; it patches `nvngx_dlssg.dll` in memory). RTX 50 runs `Native`.<br>**Unproven, two samples.** The RTX 4080/4090 players (Ada, NR loaded in their crash logs) crashed elsewhere. Video memory was not full, and Bottled Shaders' own frame generation is off. The rest of the list-side modules are in every NVIDIA player's log. Both players are also 13th/14th-gen Intel; the 13700KF player's BIOS update did not help. The curator's own (2026-11-09, RTX 5090 + Ryzen, co-op, different driver path) is a separate single sample | Ask for `TheosRenderPipeline.log` from the same folder as the crash log, right after a crash; check `depth copy failed`, `selected route=` and the TRP version on line 2 (must match the list's). Then bisect, one launch each, in Zenderal - Settings' `SKSE/Plugins/TheosRenderPipeline.User.ini`: (1) `NeuralRenderingEnabled = false` under `[SourceDLSSG]` (TRP's own default); (2) add `SourceDLSSGMFGUnlock = false` under `[Experimental]`; (3) `[FrameGeneration]` `Enabled = false`; (4) untick both TheosRenderPipeline mods. If (1) stops it, ship NR off. Report to TRP's author with GPU, driver, `TRP-FULL-PACKAGE.txt` and the log |
| `EXCEPTION_ACCESS_VIOLATION` at `VCRUNTIME140.dll+001C460` (`vmovdqu8 [rcx]`, a **write to `0xC`**) under `SkyrimSE.exe` 70047 ← 70032 ← 71027 ← `CommunityShaders.dll` `NiBinaryStream::binary_read` ← `BSLightingShaderProperty_LoadBinary` (`TruePBR.cpp`), a `BSResourceNiBinaryStream` with a `streamName` on the stack, on a background 3D-load thread | A mesh whose `BSLightingShaderProperty` has a **shader type past 19**: Community Shaders' LoadBinary makes no material for it and writes the UV offset through null + 0xC. The `streamName` is the mesh. 2026-12-07: `meshes\MB\0bodies\F\femalebody_1.nif` = our Malphas' Blessing Underwear build 1 (type 25 written by its splicer), loaded for Calia Sakaresh | Find the winning copy of the named mesh and read every lighting shader block's first uint (`nifse`); a type above 19 is the bug. Ours: fixed in build 2 of [`MalphasBlessingUnderwear`](../patches/MalphasBlessingUnderwear.md); a third-party mesh: report it, and ship a fixed copy that outranks it |
| `EXCEPTION_ACCESS_VIOLATION` inside `nvgpucomp64.dll` (NVIDIA's shader compiler) under `nvwgf2umx.dll` frames, on a driver thread (`KERNEL32` start, Thread Priority -15), no game or mod frame; e.g. `nvgpucomp64.dll+3EE574A` `mov ecx, [rax+rdx*4]` with a wild index `rdx = 0xACBB98`. A register holding `0x14` shows up as "PlayerCharacter": a coincidence | NVIDIA's driver turning a shader into GPU code in the background and crashing inside its compiler. The game side starts it: Bottled Shaders builds a material's shader the first time something with it is drawn, so a new item, area or effect can set it off. 2026-12-07: a player (RTX 5070 Ti, **i9-13900K**, 3.5 min in, Vyn wilderness) had just spawned an item with the console. The log cannot name the shader. **Third driver-thread crash, all three on 13th/14th-gen Intel** (the row above: 14700F, 13700KF). The Raptor Lake instability Intel confirmed in 2024 shows first in shader compiling and decompression, and a wild array index fits a miscomputed value, but nothing here proves it; Intel's microcode only stops further damage, it does not repair a degraded chip (the 13700KF player's BIOS update did not help). The curator's RTX 5090 + Ryzen never shows it | Ask: (1) which item, and does spawning it again crash again (the same item every time = that shader hits a driver bug: report it to NVIDIA with the driver version; crashes at random = the machine); (2) the driver version, and a clean driver install (it also clears the driver's shader cache); (3) a BIOS with Intel microcode 0x12F or newer on Intel's default power profile, and whether other games crash while compiling shaders. If they do, it is the CPU: Intel replaces degraded 13th/14th-gen chips under its extended warranty. The NR bisect in the row above applies too |
| `EXCEPTION_ACCESS_VIOLATION` at `SkyrimSE.exe+02D6301` (ID 19377, `lock xadd [rdx+0x08]`, an NiPointer refcount on a garbage child such as `rdx = 0x00290101001F0101`), called from `hdtsmp64.dll` `ActorManager::Skeleton::doSkeletonMerge` ← `processGeometry` ← `BSFaceGenNiNodeHooks::SkinSingleGeometry`, with `RaceSexMenu*` and SMP hair head parts on the stack | FSMP merging an SMP hair's bones into the head while the race menu re-skins the face: one child of the node it walks was already freed. Seen 2026-11-12 (FSMP 4.1.1, Dint999 BDOr `PHW69` SMP hair, a player 5 h into character creation swapping hairs). `ZenHighPolyPlayerHead.dll` sits on that stack only as the `RaceSexMenu::AdvanceMovie` wrapper: the return address `+0x2275A` follows its call to the game's own update, and its check runs after that call (disassembled). FSMP 4.2.0's changelog lists no fix for this | Not fixable list-side without forking FSMP. Tell the player to save a RaceMenu preset often while browsing hairs, and to finish the creator in shorter sessions (`showracemenu` reopens it). Recheck after an FSMP update |
| `EXCEPTION_ACCESS_VIOLATION` at `SkyrimSE.exe+0D105EE` (ID 82940, `and rdi, [rax+0x08]`, `rax` a small number like 9) under `83047` ← `82292` ← three `skse64_1_7_104.dll` frames ← the item list update `51011`…`50945`, with `BarterMenu*` and `StandardItemData*` on the stack | Scaleform's member lookup on an item entry whose member table is garbage, while SKSE's item-list extension writes that entry's fields during the barter list refresh after a sale (2026-11-13, a player selling junk to Gabor Gaboff `0A1E20`; i9-13900K + RTX 4090). Something damaged the entry earlier; the log cannot say what. The same player also crashed on 11-09 in the map menu at `+0D14736` (`83034`, another bad Scaleform object). Other UI plugins in that log: moreHUD + moreHUD Inventory, Description Framework, Inventory Injector Improved, Inventory Refresh Fix, InfinityUI, QuickLoot IE, Show Player In Inventory, Tween Menu Overhaul, Wheeler. **Item Stacking Tweaks** (1.0.10, DLL only) is the one that rewrites barter stacks, and it is already the suspect for the earlier sell crashes in [`SuraClaymoreFix`](../patches/SuraClaymoreFix.md); unproven | Ask the player to untick *Item Stacking Tweaks SKSE* (its page says it can be removed at any time) and sell again. If the crash goes, read its source (Nexus misc file) or drop it; if not, bisect the other UI plugins |
| `C++ Exception` `std::bad_function_call` thrown from `TrueHUD.dll+0018042` (`HUDHandler::Process`, `HUDHandler.cpp:773`) under `TrueHUDMenu::AdvanceMovie` | TrueHUD's task queue: `AddHUDTask` pushes under `_lock`, but `Process` reads, runs and pops `_taskQueue` with no lock (TrueHUD master, read 2026-11-14). A task added from another thread while the menu drains the queue can leave `front()` an empty `std::function`, and calling it throws. A TrueHUD race, not list data. Seen once (2026-11-14, GreaseLord, TrueHUD 1.1.10, 1 h 12 min in). Our own TrueHUD pieces (`ZenTrueHUDCombatIcons`, the Arcane Fever gauge) only touch its Flash movie, never its task queue | Nothing to fix list-side for one sample. If it repeats, the fix is upstream: hold `_lock` while `Process` drains the queue (swap it out under the lock, run the tasks after) |
| `EXCEPTION_ACCESS_VIOLATION` at `Cinemacam.dll+00A0FD0` (CINEMACAM 2.0.1, `lock inc dword ptr [rcx+0x08]`, RCX a float such as `0x4483FF4D`), `FirstPersonState*` in RAX, `PlayerCamera*` in R13, under `FirstPersonFOV.dll`'s `UpdateCamera` thunk (ID 50784) | CINEMACAM's camera update (function `+5D5E0`, call at `+5ECBA`) takes `PlayerCamera::currentState` again, reads its `+0x38` as `ThirdPersonState::thirdPersonFOVControl` and takes a reference on it, but the current state was `FirstPersonState`, whose `+0x38` is `lastPosition.z` (1055.99 here). So its third-person branch ran with the camera in first person; what sent it there was not traced (it reads the state id at `+5D94A`, at entry). Closed source. Seen once (2026-11-16 21:43, curator, 15 min in): the first log CINEMACAM tops among the 14 since 11-07 that load it | No fix for one sample. If it repeats, note what the camera was doing (view toggle, sitting, eating, a scripted camera); dropping CINEMACAM costs only its camera noise (the list already has its FOV and zooms off, SmoothCam owns positions) |
| `C++ Exception` `std::invalid_argument` from `ImprovedCameraSE.dll` (`std::stof` ← `CONSOLE::COMMANDS::SetCameraFOV`, `ConsoleCommands.cpp:270`; IC ships its PDB, so dbghelp names it), **no crash log** (only the `%LOCALAPPDATA%\CrashDumps` dump; the type is read from the throw info in the DLL file, since the dump holds no module data), Scaleform IDs 82xxx–89xxx under it | Improved Camera 2.0 handles the console's `fov` command and parses the argument with `std::stof` inside no try/catch, so an argument that is not a number crashes the game. 2026-11-16 21:50 (curator) the command on the stack was `FOV ^)`, i.e. `fov 60` typed with Shift held | None: type a number. A player typing a word after `fov` crashes the same way |
| `EXCEPTION_ACCESS_VIOLATION` at `hdtsmp64.dll+0010ED6` (FSMP 4.1.1, `cmp dword ptr [rdx+0x40], 0`, RDX 0) in `CollisionCheckAlgorithm<PerTriangleShape,1>`'s pair lambda (`hdtSkinnedMeshAlgorithm.cpp:310`) on a TBB worker thread | FSMP's collision step met a null `ColliderTree*` in its pair list (`+0x40` = `ColliderTree::isKinematic`); the exact race inside FSMP was not pinned. A player (AmiableGlobe, 2026-11-19) crashes **in the inventory** with any SMP armor plus SMP hair: two SMP systems that collide with each other. Plain FSMP never steps in a paused menu (its `FrameEvent` suspends on `GameIsPaused`); in this list **Show Player In Inventory 2.4 opens a FLICK camera session with `kRunPhysics`, and FLICK 1.7.3 (`src/System/Physics.cpp`) zeroes `numPausesGame` around FSMP's frame hook, so FSMP keeps simulating the player's hair and armor inside the paused inventory**, while gear changes there | Player workaround: turn Show Player In Inventory off, or change SMP gear from Wheeler/favorites. **Fix (2026-11-19, curator's choice):** FLICK newer than 1.7.3 holds FSMP paused while the shown character is frozen (its commit of 2026-11-07), so `Zenderal - Settings` ships `FUCKs/ShowPlayerInInventory/settings.ini` with `bAnimateCharacter = false` (the character holds still in menus). Needs FLICK 1.8.x + Show Player In Inventory 3.x: 1.8.2 / 3.0.5 installed 2026-11-19, freeze → physics held read in both binaries; details in [`mod-gotchas.md`](../modlist/mod-gotchas.md). Not reproduced on the curator's PC; unverified in game |
| `EXCEPTION_ACCESS_VIOLATION` at `SkyrimSE.exe+0BE6488` (ID 63951+0x48, `mov rdx, [r8+0x60]`, R8 garbage such as `0x0200710016006F00`), `hkbCharacter*`/`hkbCharacterStringData*` in the registers, `"Magic"` and `"IdleOnLoad.hkx"` on the stack, under `63844` ← `63585` ← OAR's `HavokHooks::Unk3` (pass-through: OAR calls the game first) ← `32893` ← a `BeamProjectile`'s `Load3D` (44119, po3_LightPlacer's hook on the stack) | The game was building the animation graph of a projectile's model: `Magic\LightningMassBolt03.nif` carries `BSBehaviorGraphExtraData` → `Magic\IdleOnLoad.hkx` (both list copies do: Lightning VFX Edit wins over ELECTRIFY S.E), and the shared "Magic" project's data held garbage where 63951 reads the string data (`[arg2+0x20]`): freed or overwritten memory, cause not pinned. The beam was Enderal's own Skyfall bolt (`_00E_A2_SkyfallBoltProjc02 0252B0`, spell `111E2E`, which rains beams every 0.25 s). Seen once (2026-11-20, Puffer, fighting Andrasta, 3 h 13 min in, 18 GB private memory). No list file of ours on the path; OAR, Light Placer, Engine Fixes, FSMP and FLICK are ordinary frames of the projectile/frame update | Nothing to fix for one sample. If it repeats: the same fight or Skyfall again would point at the beam meshes (test without Lightning VFX Edit and ELECTRIFY S.E) |
| `EXCEPTION_ACCESS_VIOLATION` at address **0** (a null call) on a `BSJobs::JobThread`, return address `SkyrimSE.exe+066AFDE` (ID 36991+0x16BE) ← `36891` ← `skse64_1_7_104.dll+001990C` ← `36588`, a `BSTCommonScrapHeapMessageQueue<BSPackedTask>*` on the stack; RBX = RCX = the object, RAX = its "vtable" = a heap address | The engine's packed-task queue ran a task whose object had already been freed and its memory reused: one case of 36991 calls the object's virtual function at vtable `+0x98` with 1 (`mov rax,[rbx]` / `call [rax+0x98]`, after `call 0x5BCBC0`), and the vtable pointer read back a heap block whose `+0x98` is 0. Stack residue: a pressure-plate trap's phantom (`TrapPressurePlateMetal01`, ref `06F8EC` in Old Ishmartep `AltIshmartepL1 0A5894`, whose header our VeiledWomanStatues owns but whose trap it does not touch), a runtime-created spell `FF001585` (aimed fire-and-forget) with a script effect `FF0015FD`, and PO3's `MagicEffectApply` hook; the freed object's type was not pinned. Seen once (2026-11-20 23:48, a player: 3 h 35 min in, **31.8 GB private memory** on 31.8 GB RAM) | Nothing to fix for one sample. If it repeats near Old Ishmartep's traps, or with that private memory again, look for what creates spells at runtime and for a memory leak |

---

### Message box before the menu: `CrashLogger.dll`, `main.cpp(213): Unable to register message listener.`

Not a crash, so there is no `crash-*.log`. Ask for `skse64.log` (same folder as the crash logs). First report: 2027-01-01.

- **What it means [verified in SKSE 2.3.1's code and by running it]:** SKSE's plugin scan broke on one file. SKSE sizes its
  listener table only at the end of the scan (`skse64_1_7_104.dll+80DC8`), and the handler around the scan (`+7FF10`) swallows
  any fault and carries on. The table stays empty, so the first plugin that registers is refused. That is Crash Logger, which
  only reports it: removing Crash Logger does not help.
- **How to read the log:** the culprit is the last `checking plugin X.dll` above `exception occurred while loading plugins`.
  After it comes `registering plugin listener for SKSE at 1 of 0` (a healthy list says `1 of 184`).
- **What triggers it:** a DLL with **no export table** in `SKSE/Plugins`, such as a .NET library (tested with both). DLLs that
  were empty, zeroed, cut in half or filled with garbage did *not* trigger it: SKSE rejects those and goes on.
- **The list itself is clean:** 226 DLLs in `mods/*/SKSE/Plugins`, `overwrite` and the Stock Game, none without exports
  (2027-01-01). So look for a file the player added, or one that changed on their PC.

## Reading a Papyrus stack dump (`Suspended stack count is over our warning threshold`)

When more than 100 Papyrus stacks are suspended at once, the VM writes `Suspended stack count is over our warning
threshold, dumping stacks:` and then every suspended stack (`Dumping stack N:` … `Stack trace:` with each frame's
locals), and repeats it about every minute while it lasts. It means the script budget is gone: every other
script's latent calls (`Disable`, `Delete`, `MoveTo`, `RegisterForSingleUpdate` ticks) queue behind the
suspended ones, so a working script looks dead. Read it as: (1) group the dumped stacks by their *bottom* frame
(the event or function that started them) and their *top* frame (what they wait in); (2) the locals matter -
on 2026-11-10 every one of 100+ `_00e_epondeath.OnDeath()` frames carried `[akKiller]: None`, which named the
cause (deaths synced by Skyrim Together) and the gate to add; (3) a *spinlock* (`While flag / WaitMenuMode(0.1)`)
turns N callers into N suspended stacks waking ten times a second - Enderal's `_00E_EPUpdateFunctions.
_LockLevelUpSystem` is one. The dumped `Return register` / `[::tempN]` lines also surface FormIDs of forms the
scripts hold, which is how to tell an actor is still alive in the VM. Runtime `FF` FormIDs are **reused** after a
ref is deleted, so an `FF` ID seen late in a log may be a different ref than the same ID seen early. Postmortem:
[`patches/FogWood.md`](../patches/FogWood.md).

## Standalone xEdit reads its own game path

- **Standalone xEdit reads its OWN configured game path, not `tools.json`'s `gameDataDir`.**
  **[verified]** On this machine `tools.json.gameDataDir` is `E:/Zenderal/Stock Game/Data` (the MO2
  instance's self-contained copy), but launching `EnderalSEEditQuickAutoClean.exe`/`EnderalSEEdit.exe`
  directly (bypassing MO2) reads `EnderalSEEdit_log.txt`'s own `Using Enderal Special Edition Data
  Path:` line — which pointed at a completely different, genuinely separate Steam install,
  `E:\Steam\SteamApps\common\Enderal Special Edition\Data\`, apparently configured the one time
  someone ran the tool standalone in the past. Staging a built plugin into `$Tools.gameDataDir` and
  then running xEdit standalone silently does nothing — the QuickAutoClean process reports exit 0
  but never touches the file, because it never looked in that folder. **Check the tool's own log file
  in its install folder for the actual `Using ... Data Path:` line before staging anything**, don't
  trust `tools.json` alone for this specific step. Both paths share the same
  `C:\Users\frien\AppData\Local\Enderal Special Edition\Plugins.txt` load order, confirming the Steam
  folder is the real live target MO2's USVFS overlays onto when launched normally.
  **The reliable defence is to stop relying on the tool's remembered path at all: pass
  `-D:"<data dir>"` on the command line every time**, which is what the instance's MO2 entry does
  (`-D:"…\Stock game\Data" -enderalse`). The paths above are from an older machine state and the
  fresh 4.1.5f install has no remembered path yet — so set it explicitly rather than discovering
  which folder it picked. **[verified 2026-08-27]**

## The form-version ceiling (HEDR 1.71) and BEES

> **Since the 1.7.104 update (2026-10-19)** the ceiling below applies only to old 1.5.97 installs, and BEES is disabled in
> the list. We still author at 1.7, except a patch that touches a sub-`0x800` form of a 1.71 light plugin: that one must
> be 1.71, because a 1.7 plugin reads every sub-`0x800` ID as Skyrim.esm (TexGen: *"does not support form IDs <
> 0x800"*; FHR Parry Poise silently hit an AVIF).

> ### THE FORM-VERSION CEILING: Enderal will not load a plugin whose `HEDR` version is 1.71
>
> **[verified in-game 2026-08-02. Read this before porting any Skyrim mod.]**
>
> Enderal SE runs SSE **1.5.97**, and that engine **silently refuses any plugin written at `HEDR`
> form version 1.71**. No warning, no log entry, no missing-master dialog — the plugin is simply
> absent from the game. `HEDR` 1.70 is the ceiling; 1.71 is what the 1.6/AE-era Creation Kit and
> newer tools emit.
>
> **BUT: the Zenderal modlist lifts this ceiling with BEES.** **[verified in-game 2026-08-08]**
> The list ships **Backported Extended ESL Support** (Nukem, Nexus 106441, v1.2.0.0 — SKSE plugin,
> `mods\Backported Extended ESL Support\`), which replicates SSE 1.6.1130's plugin-loading code on
> 1.5.97 so 1.71 plugins load normally. Proof from a live run:
> `Documents\My Games\Skyrim Special Edition\SKSE\BackportedESLSupport.log` logs
> `Emulated old header version for <plugin>` for **exactly the 68 plugins** an independent HEDR
> scan of the profile found at 1.71 (`DynDOLOD.esp`, the `Pretty * Armory` set, `ForHonorBFCO.esp`,
> `Smart_NPC_Potions.esp`, …). BEES was added to the list on 2026-08-08 — *after* the 2026-08-02
> ceiling verification; both observations were correct when made.
>
> Consequences: (a) everything below still applies verbatim to a BEES-less Enderal install, to
> plugins WE author (keep writing `Version: 1.7` — do not make Zenderal patches depend on BEES),
> and to debugging reports from users who dropped BEES; (b) inside *this* list, a 1.71 third-party
> plugin is **not** inert — the "five inert `thepath` plugins" note below describes a list without
> BEES, so audit any Enderal list for 1.71 **or** for BEES; (c) BEES
> is now load-bearing — removing it silently disables 68 plugins. `arch-docs/magic/` datasets mark
> every record whose winner needs it (`winnerNeedsBees`), and the `magic-extract` tool hard-fails
> if 1.71 plugins are present without BEES.
>
> **Proof:** `Apocalypse - Magic of Skyrim.esp` is 1.71. With it enabled, `help wither 4` in the
> console finds nothing, though the mod defines a spell whose EditorID and name both contain
> "Wither". Change **four bytes** — the `HEDR` version float at file offset 30 — from 1.71 to 1.70,
> leave every other byte identical, and the spell appears. Single variable, both directions.
>
> **How this presents, and why it is so hard to spot:**
>
> - The mod appears installed and enabled. MO2 is happy. The game launches.
> - Nothing it adds exists. `help <anything> 4` finds none of its records.
> - **A patch that masters it crashes the game**, because the patch loads, tries to bind to a master
>   the engine skipped, and dereferences null during data load:
>   ```
>   EXCEPTION_ACCESS_VIOLATION  SkyrimSE.exe+05E1F22   mov rdx, [rax+0x158]   rax = 0
>   PROBABLE CALL STACK: ... InitTESThread
>   PLUGINS: Light: 0  Regular: 0  Total: 0      <-- data handler never finished
>   ```
> - Setting the *patch* to 1.71 makes the crash disappear — because the patch is now skipped too.
>   **That is a false fix and it was shipped once.** A crash that vanishes because both plugins
>   became invisible looks exactly like a crash that was fixed.
>
> **Check `HEDR` before you plan anything.** Read the float at offset 30 of the `.esp`
> (`enderal-mods`' `src/Apocalypse/tools/verify-plugin-structure.ps1` prints it, or read the four
> bytes directly). If it is 1.71:
>
> - a patch plugin **cannot** work — the only route is to rebuild the mod's own plugin at 1.70,
>   which means shipping a modified copy under the same filename (keeps its BSAs loading). Check the
>   author's permissions first.
> - when authoring with Spriggit, set `ModHeader.Stats.Version: 1.7` **explicitly**. Mutagen's
>   default is **1.71**, so a plugin that never mentions the field builds itself invisible.
>
> **This is not rare.** Five other plugins in the `thepath` modlist are 1.71 and therefore inert:
> `CS Light.esp`, `DynDOLOD.esp`, `Enderal Weather - HDR.esp`, `standard_lighting_templates.esp`,
> `TerrainHelper.esp` — most of a visuals layer, loading nothing, with no error anywhere. Audit any
> Enderal list for this.

## Debugging a load crash

> ### Debugging a load crash: bisect the PLUGIN, not the records
>
> **[verified — learned the expensive way on the Apocalypse patch.]** When a patch crashes the game
> at load, the instinct is to suspect the records. Six record-level hypotheses were tested and all
> six were wrong, because the cause was in the 24-byte header. **Run the cheap controls first, in
> this order** — each is one launch and each halves the search space:
>
> 1. **Empty plugin.** Hand-write a valid TES4 with no masters and no records under the same
>    filename. If that crashes, nothing you authored is involved.
> 2. **Masters only, no records.** Add the real master list, still zero records. This separates
>    "header/masters" from "content" in one launch.
> 3. **Bisect the master list**, then the header fields (`HEDR` version, flags), then records.
>
> `scratchpad/make-masters.ps1`-style hand-built plugins are better than toolchain output here
> precisely because they remove the toolchain as a variable. Also: **isolate one variable per
> launch** — an early run changed the ESL flag and the record set together and proved nothing.

## Deploy hygiene: check the deployed file's timestamp

Worked example in [`patches/FasterSprint.md`](../patches/FasterSprint.md); the rule:

> **Deploy-hygiene lesson, the expensive part:** a manually-installed (non-`mod-deploy`-skill)
> `.esp` sat stuck at its original `2026-08-09` timestamp through the `NPC_1HM_MT` experiment, a
> +40% rebuild, an ini-flag test, and a +40%-with-ini-flag retest — **four rounds of "no effect"
> in-game results that were actually testing zero code changes at all**, because the file in the
> live MO2 mod folder was never being overwritten by the rebuilds happening in this repo's `dist/`.
> Every one of those "disproven" results had to be discarded once the file's actual `Date modified`
> was checked directly in the mod folder and found to predate every rebuild in question. **Before
> trusting *any* in-game "no change" result on a manually-deployed patch, check the deployed file's
> timestamp against the rebuild's** — this is exactly what the `mod-deploy` skill exists to make
> impossible (it copies from `dist/` and verifies the destination), so prefer it over manual install
> for anything under active iteration.

## Which plugin actually won? Ask the console

From the Ark Myrad postmortem ([`patches/ArkMyradPlatformFix.md`](../patches/ArkMyradPlatformFix.md)):

> **How this was finally caught:** the in-game console's own reference-info panel names the winning
> plugin directly — `prid <formid>` in-game shows `Ref last changed by: <plugin>` — and it said
> `Enderal - Forgotten Stories.esm`, not `Skyrim.esm`. That single field ended a session's worth of
> guessing. **Read that field before trusting any FormKey lookup against `reference/base/Skyrim/` for
> a record FS is known to touch** (recall: 28.7% of FS's own records override base Enderal — see
> "Master order" above) — grep `reference/base/EnderalFS/` for the same FormKey FIRST, or at minimum
> in parallel, never only the base layer, whenever a record's edits aren't taking visible effect and
> the record belongs to an NPC, quest alias, or anything else FS is likely to have touched.
>

## Which sound is that? Bisect with the audio-menu sliders

When an unwanted sound can't be pinned down from the records (and mod A/B runs keep contradicting each
other), find it in game with the volume sliders. Ask the curator which slider silences it, then build a
throwaway plugin that moves groups of that category's descriptors (`Category:`) onto other sliders, i.e. any
`SNCT` flagged `ShouldAppearOnMenu`. At the spot, set one slider at a time to 0, close the menu (menus
duck all audio) and listen. The slider that keeps it gone names the group. Each round cuts the candidates
about sixfold. It found the Ark coast wind bed in three rounds after a day of record analysis →
[`patches/QuieterWaterfalls.md`](../patches/QuieterWaterfalls.md). Load the diag plugin last, and empty
or remove it afterwards: its records override the real fix.

## Tooling traps

- **Never rewrite a UTF-8 doc with PowerShell 5.1's `Set-Content -Encoding utf8`.** **[verified
  2026-08-03]** It reads the file as the system ANSI codepage and writes it back as UTF-8 **with a
  BOM**, double-encoding every non-ASCII character — every `—` in this file became `â€"` in one
  pass, and `git diff` then reports the whole file as changed. It happened here while resolving a
  rebase conflict in `CLAUDE.md`. Use the Edit tool for surgical text changes, or `git checkout` the
  file and redo them; if you must script it, read and write with an explicit
  `[System.Text.UTF8Encoding]::new($false)` rather than the `-Encoding utf8` shorthand.

## PowerShell 5.1 and bulk-edit traps (guardrails 10 and 11 in full)

10. **PowerShell 5.1 is the target** for build scripts and skills: `Set-StrictMode` is on, there is
    no `&&`/`||`, no ternary, no null-coalescing, and no built-in YAML parser. Write `-Encoding utf8`
    explicitly when a file will be read by other tools. Two further traps when bulk-editing YAML:
    - **The Spriggit YAML is CRLF, so `$` in a multiline regex does not match.** `'(?m)^Foo: bar$'`
      silently fails on `Foo: bar\r\n` because `$` anchors before `\n` and the `\r` is in the way.
      Use `(?=\r?$)` or drop the anchor. **[verified]** — this cost a full pass on the Apocalypse
      recipes and it fails *silently*, so always assert the replacement count and throw on zero.
    - `Join-Path` takes **two** arguments in 5.1; `Join-Path $a $b $c` is a parameter-binding error.
      Nest the calls.
11. **Bulk record edits should be scripted, verified by count, and re-validated after.** When a patch
    touches dozens of records, generate them from `reference/` with a script that *asserts* what it
    changed (entry counts before/after, every intended replacement matched at least once) and fails
    loudly otherwise. Then re-resolve every FormKey the patch emits against the serialized masters —
    that catches the dangling references xEdit would, without needing the mod installed. Note
    `000014:Skyrim.esm` (PlayerRef) is **absent from `reference/base/Skyrim/`** despite being valid
    and used by 77 of Enderal's own recipes, so allow-list it rather than chasing it. **[verified]**
