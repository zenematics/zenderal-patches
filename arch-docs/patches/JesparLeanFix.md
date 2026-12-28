# JesparLeanFix

## Current summary

> The former `CLAUDE.md` allocations row, moved here verbatim on 2026-12-27. Keep it current: it is the
> short version of this doc.

- **Ships:** `Zenderal - Jespar Lean Fix.esp` (in Patch Collection)
- **Block:** none

The Word of the Dead (MQ07A) last scene: Jespar leaned inside the dead pine `020915`, whose Happy Little Trees mesh reaches 77 units toward his lean marker at his feet, 43-54 above (vanilla 36-44; Puffer 2026-11-21). Marker `10A759` (persistent) moved 45 -> 62 units out along the same line; headers forwarded from the EPPI lever fix. **Load directly after `Zenderal - EPPI Shortcut Lever Fix.esp`** (ticked there in Ultra + co-op). Generated. Unverified in game

- **Source:** `src/JesparLeanFix/` (generated: `tools/01-build-jespar-lean-fix.py`)
- **Ships:** `Zenderal - Jespar Lean Fix.esp` (ESL), copy in Patch Collection. **Load directly after
  `Zenderal - EPPI Shortcut Lever Fix.esp`**, before DynDOLOD.esp.
- **FormID block:** none (one override)
- **Status:** built 2026-12-05. Ticked in Ultra + co-op directly after the EPPI lever fix (2026-12-05); unverified in game.

## Why

Player report (Puffer, 2026-11-21, screenshot): "Jespar glitches into a tree during the dialogue after getting the
Word of the Dead." MQ07A's last scene (SC13, objective *Search for Jespar*) puts Jespar on the lean marker
`MQ07a_SC13_JesparLean 10A759` (persistent, base `052FF5`), 45 units from the dead pine `020915`
(`TreePineForest02Dead 0B927B`, cell `MQ07aManorEntry`), and he speaks his last lines leaning on it.

No list plugin places anything there (scan of every serialized plugin within 350 units). The tree's mesh is the
cause: **Happy Little Trees** ships `landscape\trees\TreePineForestDead02.nif`. Trunk reach toward the marker,
measured on the meshes (tree space, marker at z -38):

| Height (tree space) | Vanilla | Happy Little Trees |
|---|---|---|
| -40..0 (feet) | 36-44 | 77 |
| 0..40 (knees) | 33-41 | 54 |
| 40..90 (waist) | ~36 | 50 |
| 90..130 (chest) | ~40 | 43 |

## Fix

The marker moves along the same line from the tree, 45 -> 62 units (vanilla's few units of clearance at waist and
chest height); height and rotation unchanged (it already faces away from the tree). WRLD and persistent-cell headers
are forwarded from the EPPI lever fix's YAML. Spriggit round trip identical.

## Open

Happy Little Trees may thicken other trees SureAI placed lean/sit markers against; only this one is reported.
