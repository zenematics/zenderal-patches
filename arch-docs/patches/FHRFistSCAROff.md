# FHRFistSCAROff

## Current summary

> The former `CLAUDE.md` allocations row, moved here verbatim on 2026-12-27. Keep it current: it is the
> short version of this doc.

- **Ships:** OAR `user.json` in Patch Collection (generated)
- **Block:** none

Unarmed NPCs raised their fists and never attacked (curator 2026-12-04): SCAR replaces the AI's attack start whenever the active clip carries `SCAR_ActionData`, and FHR's `Brawler - NPC Addon/SCAR Data` offers only a power attack on `attackPowerStartInPlace` (refused for fists, `iRightHandType > 0`) and a punch within 35.89 + reach. Its config with `disabled: true`, so the game's own fist attacks run. Rerun `tools/01` after an FHR update. Unverified in game

- **Source:** `src/FHRFistSCAROff/tools/01-build-fist-scar-off.py` (generator; output not committed)
- **Ships:** one OAR `user.json` in `Zenderal - Patch Collection`, at
  `meshes/actors/character/animations/OpenAnimationReplacer/Brawler - NPC Addon/SCAR Data/`. Patch Collection
  outranks For Honor Reforged (FHRDirectionalFrequency's `user.json` files rely on the same). Goes into the next
  Patch Collection upload.
- **FormID block:** none
- **Status:** built and written into the live list 2026-12-04. Unverified in game.

## Why

Curator (2026-12-04): "other NPCs with raised unarmed fists don't actually attack at all".

SCAR (Skyrim Combos AI Revolution, with SCAR AE Support) hooks the combat AI's attack start. When the NPC's active
graph holds a clip with `SCAR_ActionData` annotations, the hook returns SCAR's own result and never calls the game's
attack start (max-su-2019/SCAR `main`, `Hook_AttackStart.cpp`). For every NPC with a bare right hand that clip is For
Honor Reforged's `Brawler - NPC Addon/SCAR Data/SCAR_1hmReadyDummy.hkx` (priority 8070052: not the player, right hand
type 0 or a claw, no sword/axe/mace/staff in the left). It offers two attacks, tried in descending annotation time
(`SortByWeight`):

| Order | Idle (`scar-adxp-patch.esp`) | Event | Window (horizontal) | Chance |
|---|---|---|---|---|
| 1 | `ADXP_NPCPowerAttack 000801` | `attackPowerStartInPlace` | 188.46 + reach + target bound radius | 30% |
| 2 | `ADXP_NPCNormalAttack 000800` | `attackStart` | **35.89** + reach + target bound radius | 100% |

- Attack MCO-DXP's graph takes `attackPowerStartInPlace` only with a weapon in the right hand
  (`amco/1hm_behavior/#4787`: `iRightHandType > 0`), the refusal [`MCODirectionalPowerAttacks`](MCODirectionalPowerAttacks.md)
  fixed for the player's fist power attack. So the first action never plays.
- The second fires only that close. FHR's other NPC sets give their normal attacks 23.77 to 177.05; most sword sets
  115-150.
- Any request outside that window, without line of sight, or failing SCAR's pathing check returns false, and the
  game's own attack never runs: fist NPCs raised their fists and stepped about.
- SCAR's own plugin ships fist versions of both idles (`ADXP_NPCNormalAttack_H2H 000802` = `AttackStartH2HRight`,
  `ADXP_NPCPowerAttack_H2H 000803` = `attackPowerStartForwardH2HRightHand`); FHR's fist data names the weapon ones.

The source reading and the scan of every SCAR clip in the list are in
[`modlist/mod-gotchas.md`](../modlist/mod-gotchas.md). The exact fist reach was not measured.

## How

OAR reads a submod's `user.json` in place of its `config.json`. The file is FHR's `config.json` with only
`"disabled": true`. Fist NPCs then carry no SCAR data, and the game's own attack start runs: the fist idles
`AttackRightH2H 0870D6` (`attackStart`) and `H2HRightHandPowerAttack 0E3F3D` (`attackPowerStartForwardH2HRightHand`,
MCODirectionalPowerAttacks). FHR's fist clips (Brawler normal, side and back attacks) still play; only SCAR's choice
of attack is gone. No other enabled SCAR data has a bare-hand condition, and every other enabled SCAR folder tests a
weapon (scan 2026-12-04), so nothing else takes over.

Weapon NPCs keep their SCAR data. Sets with very short windows (Centurion, Orochi, Virtuosa single rapier: 23.77) may
stall the same way; not reported, not changed.

The Penny Ring's fighters are fist NPCs too ([`PathlessHand`](PathlessHand.md)): their combat AI now starts attacks
the game's way as well.

## Upkeep

- The script refuses to write if FHR's clip no longer carries the data above (an FHR update may fix it: read it,
  then `--force` or retire this), or if another enabled mod ships that folder's config above Patch Collection.
- `--check` compares the deployed file with what the script would write.
- Rerun after an FHR update.

## Test

Start a fight with an unarmed NPC (a brawl, or an unarmed bandit): it should punch, power-punch now and then, and
still use FHR's side steps.
