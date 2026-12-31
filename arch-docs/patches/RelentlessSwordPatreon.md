# RelentlessSwordPatreon

## Current summary

> The former `CLAUDE.md` allocations row, moved here verbatim on 2026-12-27. Keep it current: it is the
> short version of this doc.

- **Ships:** `Zenderal - Relentless Sword.esp`
- **Block:** `0x800–0x835`

johnskyrim's Patreon "Zen" build; filename and `0x800–0x827` kept from the retired six-blade release so saves keep their swords. 1H Relentless Zen (2026-10-31): silver, the list's strongest 1H sword (45 / crit 34; `tools/00` checks it), and consecrates corpses it hits (contact copy of Prophecy's Consecrate Dead `0x832`–`0x833`, without its particle burst since 2026-12-08: a pile of corpses flashbanged the screen; its tempers need the Phasmalist talent Arcane Smith (it is enchanted; kept by the curator 2026-12-08); **masters Prophecy**; skeletons too since 2026-12-07: the copy still had the `MagicNoReanimate` refusal Prophecy dropped on 11-08). **Named "Relentless" since 2026-12-05** (Zen's boss sword), both forms: a forge reforges it 1H ↔ 2H for nothing else (`0x834`/`0x835`); the 2H `00082B` is its match, the list's strongest greatsword (44 / crit 23; `tools/00` checks both kinds), silver, same enchantment; both carry Prophecy's `ZP_SmiteEmpowered 0xB87`, so Smite places its ×1.3 copy (pillar 52, beams 13). **Zen is the only source** (curator, same day): the blueprint `826` (temple ref `827`, trader list `148ABE` override) and all 8 blueprint recipes are deleted, retired IDs; the other six blades stay in the plugin for saves that hold one, unobtainable. Unverified in game

> Moved out of `CLAUDE.md` on 2026-10-13. Text is verbatim; `[verified]` marks and dates are as originally recorded.

- **Source:** `src/RelentlessSwordPatreon/`
- **Ships:** `Zenderal - Relentless Sword.esp`
- **FormID block:** `0x800–0x835` (`834`/`835`: Relentless's reforge recipes, 2026-12-05; the blueprint, its ref
  and its eight recipes `812–814`, `819–81B`, `826`, `827`, `82C`, `82D` deleted the same day, retired)

The two-build history and the one-ModKey/two-archives shape are in [`../workspace/release-shapes.md`](../workspace/release-shapes.md#two-mutually-exclusive-upstream-builds).

## What it does

`800–806` statics (1st-person models), `809–80F` weapons, `811–81F` forge + temper recipes (johnskyrim's original offsets, preserved for traceability), `820–825` dismantle recipes (new, this repo's), `826` crafting blueprint, `827` its placed reference in Riverville Temple — those 33 records were the free six-blade Nexus release. Then `828–829` statics, `82A–82B` weapons, `82C–82D` forge recipes, `82E–82F` tempers, `830–831` dismantle recipes for johnskyrim's Patreon "Zen" blade, allocated **above** the first block so a user coming from the six-blade build keeps every FormID. **The six-blade release was removed on 2026-08-16** (`src/RelentlessSword/`, plus `build-zen-tree.ps1`, which derived this tree from it and had no input left) — this folder is now hand-edited source of truth, and its assertions (42 record files, 8 blueprint-gated recipes, no `0F46CE`/`0F46D1` Skyforge refs) went with it. The **plugin filename was deliberately NOT renamed with the release**, for the same FormID reason

## Relentless: Zen's sword, reforgeable, stronger Smites (2026-12-05)

The curator asked: "Zen's Sword, Rename it to: Relentless, make an option to reforge it to a 2hander at a Forge.
additionally it makes smites 30% stronger". Zen, First of the Unsent (the [Necromancers](Necromancers.md) boss) carries
the 1H Zen blade, so it is his loot.

- **The name.** Both Zen forms (`00082A` 1H, `00082B` 2H) are named **Relentless**, and the EditorIDs are unchanged.
  The plain blade `000809`/`00080D`, which a player can forge from the Riverville blueprint, was already named
  "Relentless". A player holding both sees two weapons of that name.
- **The greatsword form `00082B` now matches the 1H.** It gets the same enchantment `000833` (charge 1000), the same
  silver/unique/no-disenchant keywords and value 2500. Its stats are 44 damage and 23 critical (it was 37 / 11), which
  beats the strongest other obtainable greatswords on the 1H's rule: +4 / +3 over EGO's Commander Greatsword
  `090A15` and Black Widow's Elegy `0670F4`, both 40 / 20. Speed 0.7, reach 1.3 and stagger 1.1 are unchanged.
  **`tools/00-scan-swords.py` now ranks two-handed swords as well**, compares each form only with other swords (not
  with its own deployed records), and exits 1 when either form is no longer the strongest of its kind.
- **Reforging.** Two forge recipes (`WorkbenchKeyword 088105`, the forge itself) turn one form into the other:
  - `ZEN_RelentlessReforgeTwoHanded 000834` turns the 1H into the 2H;
  - `ZEN_RelentlessReforgeOneHanded 000835` turns the 2H back into the 1H.
  - The only ingredient is the sword. Each recipe is listed only while the player carries the source form (its
    `GetItemCount` condition, the shape of the dismantle recipes). The result is a new item, so tempering is not kept.
  - Zen's two blueprint recipes `82C`/`82D` are gone; see the next section.
- **Smites 30% stronger.** Prophecy's Smite (faith3) is an `ApplyCombatHitSpell` on silver weapons. Its damage comes
  from two sources (`_LIP_LightshaftSkyboltActivatorScript`, disassembled 2026-12-05):
  - a 40-point **pillar**, a hazard the sky-bolt places with `PlaceAtMe`, so it has no owner;
  - nine 10-point **beams**, `RemoteCast` blamed on the player.

  A player perk (`ModSpellMagnitude`) therefore could not raise the pillar. Instead, Prophecy's generator copies the
  whole chain, scaling the pillar to 52 and the beams to 13 (undead parts likewise). The copied records are
  `0xB88–0xB8E`, made by `write_smite_empowered` in [Prophecy](Prophecy.md). Faith3 has a second, exclusive entry for
  silver weapons carrying `ZP_SmiteEmpowered 000B87:Zenderal - Prophecy.esp`, and both Relentless forms carry that
  keyword. The roll is unchanged: 15%, or 30% with the Lightborn Penitent set. The enchantment's text names the bonus
  ("With the Smite talent, its pillars of holy light strike 30% harder."). Without the Smite talent, the keyword does
  nothing.
- **Unverified in game:** the two names, the reforge recipes at a forge, the 2H's enchantment, and the empowered
  Smite (log: none; check the damage numbers).

## Zen is the only source (2026-12-05)

The curator ruled: "There should be no other available sword from the Relentless Mod than the one Zen the First
unsent has". Before this, three things handed out blades:

- **The blueprint on a table.** `JS_CraftingPlan_RelentlessSword 000826` was placed as `000827` in Riverville Temple.
  The only purpose of the plugin's `FlusshaimTemple 015282` cell override was to hold that ref.
- **The blueprint at merchants.** The plugin overrode the base trader list `_00ETraderCraftingPlansC 148ABE`
  (Forgotten Stories' 52 entries + the blueprint). It loaded last of five overrides, so it also dropped
  `Enderal SE - Crossbows.esp`'s entry. Since that override is removed, Crossbows' 53-entry copy wins again. EGO's
  57-entry copy already lost to Crossbows' before this change; nothing here changes that.
- **The blueprint recipes.** Eight forge recipes needed the blueprint: `812`–`814` and `819`–`81B` for the plain,
  Fire and Ice blades, and `82C`/`82D` for Zen's.

All of these are deleted (records 46 → 36). The only blade now comes from Zen's inventory (`ZNC_Zen 000E10` in
Necromancers carries `00082A`), plus its reforged form through `834`/`835`. Zen's Echoes carry Necromancers' own
`ZNC_EchoBlade 000E21`, which is NonPlayable + CantDrop, so it is never loot.

**The other six weapons, their statics, tempers and dismantles are kept**, so a save that already holds a crafted
blade keeps it and can still temper it. Nothing gives a new one. Their FormIDs and the blueprint's (`812–814`,
`819–81B`, `826`, `827`, `82C`, `82D`) are retired: never reuse them.

## Relentless Zen: the curator's own blade (2026-10-31)

The 1H Zen blade `00082A` is made the list's strongest one-handed sword, silver, and a corpse-consecrating weapon (curator's design).
The 2H Zen `00082B` and the other six blades are unchanged.

- **Stats:** damage 23 → **45**, critical damage 6 → **34**, value 1000 → 2500. The strongest obtainable one-handed sword was
  EGO's Al-Rashim's Heritage `15037B` (41 / 31), then Thorium Sword `0240F7` (35 / 26). SureAI's `_00E_Debug_Sword` (75) is
  console-only and excluded. **Rerun `tools/00-scan-swords.py` after any weapon mod change**: it ranks every winning
  one-handed sword in the Ultra profile and exits 1 when Zen is no longer strictly the strongest in damage and in critical damage.
- **Keywords added:** `WeapMaterialSilver 10AA1A` (EGO's player perks `XionSilverUndeadDmg 001D26` ×2.15 vs undead and
  `XionSilverGhostDmg 001D3F`, and Prophecy's Smite, which keys on silver), `WeapTypeUnique 14CE9A` (only read by merchant
  hello dialogue), `MagicDisallowEnchanting 0C27BD` (can't be disenchanted to learn the effect). Ebony stays, so tempering keeps
  its perk. Enderal's own Lightbringer carries the same silver/unique/disallow set.
- **Tempering needs Arcane Smith, by design** (2026-12-08, curator asked why: "Relentless Sword can't be upgraded as it
  says you don't have the skill"): the two Zen tempers (1H `00082E`, 2H `00082F`, a Shadow Steel Ingot each at the
  grindstone) carry johnskyrim's vanilla gate "item not enchanted OR `HasPerk 05218E`". In Enderal `05218E` is the
  Phasmalist talent Arcane Smith (after Summon Apparition I), and all 221 of Enderal's own enchanted-item tempers carry
  the same gate. The blade was unenchanted when it shipped, so the gate never applied; Consecrate Dead made it enchanted
  (1H 2026-10-31, 2H 2026-12-05). In Enderal 2.1 the refusal for a missing perk reads the same as for low skill ("You
  lack the required skill to improve this item": `sLackRequiredPerkToImproveMagical`, `sLackRequiredPerksToImprove`
  and `sLackRequiredSkillToImprove` share the text). The gate was dropped for one build the same evening and put back:
  the curator keeps the Phasmalist requirement.
- **Consecrate Dead on corpse hits:** enchantment `ZEN_EnchRelentlessZen_Consecrate 000833` (NoAutoCalc, cost 0, the shape of
  vanilla's `BoundSwordEnchantment 069CE7`; the weapon's charge is 1000 so it never runs dry) carries
  `ZEN_RelentlessZen_ConsecrateMGEF 000832`, a contact copy of Prophecy's `ZP_Holy_ConsecrateMGEF 000A30` (same
  `_LIP_ConsecrateScript` and property values; projectile, casting art/light and cast sounds dropped, Touch). **No particle
  burst since 2026-12-08** (curator, with a screenshot of a pile of corpses: "it flashbangs the screen too much when bodies
  are piled up"): the copy's second script `ZP_HolyPlaceExplosion`, which placed Prophecy's `ZP_Holy_ParticlesExplosion
  000A56` (`Lightpower\HolySanctuaryCastParticles.nif`: a glow column + sparks) on every corpse struck, is gone; the body
  still dissolves in its two shaders (`000A52`/`000A53`) and the heal is unchanged. Prophecy's own spell keeps its burst.
  Deployed into Patch Collection, unverified in game. Conditions: `GetDead == 1`, not already under `000832` or the spell's `000A30`. **Skeletons too since
  2026-12-07** (curator: "The Relentless Sword concecrate dead doesn't work on skeletons"): the copy was made on
  2026-10-31, before Prophecy's spell dropped its *no `MagicNoReanimate 06F6FB`* condition (2026-11-08, every skeleton
  race carries that keyword), so it still refused them; the condition is gone here too (deployed into Patch
  Collection, unverified in game). The script
  disintegrates the body into an ash pile (the ash pile keeps the loot) and casts Prophecy's 30-point heal `000A41` on the wielder.
  **Masters `Zenderal - Prophecy.esp`** for those records, and needs its two scripts (Prophecy ships them).
- **Unverified in game.** Whether the engine runs a weapon enchantment on a hit against a dead actor is not proven here; the
  evidence is Bethesda's soul-trap contact effect `EnchSoulTrapFFContact 05B452`, which carries a `GetDead == 0` guard. If the
  test fails, the next step is a read-only trace of the hit, not another guess.

## Where the meshes come from (2026-12-04)

This plugin carries records only. All eight model paths (`johnskyrim\relentless\relentless*.nif`) are in the MO2 mod
`Relentless ZEN` (johnskyrim's Patreon download, installed from a `Relentless_Sword.zip` no longer in `downloads/`); no
other mod ships them. It was unticked in Ultra from 2026-11-03 to 2026-12-04, and every blade, Zen's included, was
invisible meanwhile (the Necromancers' Zen drew "nothing"). Ticked again 2026-12-04 at the curator's word, with a
Wabbajack **Ignore** rule (`mods\Relentless ZEN`): there is no source to download, and Patreon meshes are not ours to
bundle, so a Wabbajack install still gets no blade meshes until johnskyrim allows it. The mod's own
`Relentless Sword SE - Johnskyrim.esp` stays inactive.
