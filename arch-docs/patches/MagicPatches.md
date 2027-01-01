# MagicPatches

## Current summary

The one home for magic balance and compatibility in the list. History and reasons are in the dated sections below.

- **Ships:** `Zenderal - Magic Patches.esp`, 3 loose `.pex` (`ZMP_HealingAuraScript`, `ZMP_ResistDepletionScript`, `WB_HethothsGrimoire_Script`),
  `Zenderal - Myths and Legends Tomes_DISTR.ini`
- **Block:** `0x800–0x807` enemy frost Stamina, `0x808` resistance depletion (both in the installed list, so in saves), `0x810–0x819` merchant lists; next free `0x81A`
- **Built on:** Apocalypse - Enderal Patch 2.1.0, Triumvirate - Enderal Conversion 2.0.1 (2026-12-28).
- **Load after:** Apocalypse, Triumvirate, Gargoyles in Enderal and the Kata/EGO plugins it masters. **Load before:** Reversal Shadow, Prophecy, Unresolved References Cleanup. It does *not* master
  Legendary Enemies Enhanced ([LegendaryEnemiesTomeFix](LegendaryEnemiesTomeFix.md) owns those lists) or Sunfire's Light
  ([MasterTomesPatch](MasterTomesPatch.md) owns Sunwright's).
- **Status:** generated, except the resistance depletion records (below). Since 2026-11-19 only the tome prices have been looked at in game.

| Area | State | Tools |
|---|---|---|
| Costs | Apocalypse and Triumvirate (both 2.0) on EGO's cost ladder; summons repriced | `01`–`03`, `05`–`07`, `12`, `18` |
| Fever | self-heals taxed; 2.0's duplicate Mental Expert variant dropped from 19 heals; 53 buff spells charge 0.5 to 5% a cast ([list](../magic/buff-fever-proposal.md)) | `03`, `07`, `14`, `35` |
| Schools | Warlock/Shadow destruction → Entropy; 11 Apocalypse spells and Kata's Spirits re-schooled | `09`–`11`, `18` |
| Tome prices | Adept, Expert and Master tomes: base value 200 / 370 / 1,200 by tier, scaled by Magicka cost ([list](../magic/tome-prices.md)) | `27`–`29` |
| Weapon enchants | damage/absorb ×2 (30 overrides, restored 2026-12-29) | `08` |
| Duplicates and ranks | Magic Key, Twister, Blink, Curse out of play; Nova V, Telekinesis I–III, Create Illusion I–V, Grave Curse IV, Spectral Chest IV | `16`, `17` |
| Merchants | Master tomes: Light Magic = Sunwright (after his quest), Elementalism = Torius, or Talia with the [quest mods](MasterTomesPatch.md), Mentalism = Gabrielle, Psionics = Sister Envy, Entropy = Aurora, or Isra with the quest mods; every other sold spell has one merchant who always stocks it | Master Tomes Patch `01`, `19`–`24` |
| Triumvirate tomes | **Temporarily off sale everywhere** until Prophecy's perk tree has settled which spells it takes ([below](#triumvirate-tomes-off-sale-for-now-2026-12-29)) | `30` |
| Resistance | The player's fire/frost/shock/magic resistance wears down as spells land (`ZMP_ResistDepletion 000808`) | `33` |
| Enemy frost | Enemy frost drains a quarter of the Stamina it did | `32` |
| Psionics on undead | Apocalypse's and Triumvirate's perk twins use Enderal's Sinistrope perk `069E5D` | `34` |
| Fixes | Kata shields don't stack; Eventuality Grimoire doesn't hit its caster; Healing Aura vs food; Stable Spellwork vs potions; Ritual of the Damned's text, and no two-handed spell costs 2.3x Mana as a dual cast | `13`, `16`, `25`, `26`, `31` |

**Regeneration order (the only current one; orders quoted in older sections are history):**
02 → 03 → 11 → 14, 06 → 07 → 09 → 10, 04, 12, 13, Master Tomes Patch `01`, 16 → 17 → 18 → 19 → 20 → 21 → 22 → 23 → 24, 25, 26, 28 (27 → 28 → 29 when spell costs or stock changed). Then Master Tomes
Patch `02`, **30 (always after both Master Tomes Patch steps, while the hold lasts)**, 31 (any time after 18), 35 (any time after 02, 03, 11 and 14), Kata
Fixes `tools/01`, Legendary Enemies Tome Fix `tools/01` (reads `tools/exclusive-tomes.json`, written by 24) and Reversal
Shadow `tools/02`.

**Do not run 08 as it stands.** It stops on `01EB4B`, because the magic dataset now lists this plugin as that record's
winner, and it rebuilds the whole `ObjectEffects/` folder, which would delete the 5 frost staff enchantments of step `32`.

### Open for 1.0

- Put the Triumvirate tomes Prophecy does not take back on sale (step `30`).
- Test in game: buff fever (amounts shown, stored buffs, Depth of Concentration), merchant stock, Sunwright's quest lock, the renamed ranks, Eventuality Grimoire, Healing Aura,
  Stable Spellwork, and switching Ritual of the Damned off with Practiced Ritualist learned. The Kata Magic Package changes need a new game.

> Moved out of `CLAUDE.md` on 2026-10-13. Text is verbatim; `[verified]` marks and dates are as originally recorded.

- **Source:** `src/MagicPatches/`
- **Ships:** `Zenderal - Magic Patches.esp`
- **FormID block:** _(none used)_

> **2026-10-18:** `TVR_Warlock_D000_Spell_EldritchBlast 19B465` is also overridden by
> [`ReversalShadow`](ReversalShadow.md), which loads later and forwards this plugin's copy plus a Witch Bolt
> bonus effect. After regenerating this plugin's Triumvirate spells, rerun
> `src/ReversalShadow/tools/02-build-records.py`.

## What it does

ALL magic compat/balance patches for the list live in this one plugin. Currently: **Apocalypse cost-ladder repricing** — 175 overrides of the book-taught Apocalypse player spells (their live costs ran 4–7× EGO's ladder: FF tier medians 56/83/175/393/720 vs EGO's 30/53/76/97/124). Mechanism: the spells are ALL auto-calc, so the engine reprices them from effects at runtime and a bare `BaseCost` override does nothing — each override adds `ManualCostCalc` + a hand `BaseCost` (EGO's own archetype, 78/81 of its Kata patch overrides). New cost = per-(tier, FF/conc) ratio onto EGO medians, from `src/MagicPatches/tools/01-build-cost-table.py`; YAML generated by `02-apply-cost-table.ps1` from `reference/mods/Apocalypse`, then `03-retune-fever.ps1` retunes the heals' Arcane Fever tax (Wild Healing 5→1.5 to EGO's flat burst rate, Resurgence 5→4 and King's Heart 12→5 to Enderal's 78-HP-per-point / Panacea precedents; Healing Blossom's 8 was already on the rule). **Regeneration order is 02 then 03** — never hand-edit the Spells folder. Also one MGEF override, NOT script-generated (the `MagicEffects/` folder survives regeneration): `_00E_IncreaseArcaneFeverFFSelf 11A4B6:Skyrim.esm`, EGO's record forwarded verbatim except its fever description — EGO baked the literal `<1,5>%` into the shared effect's text (safe for EGO, whose every user is 1.5), so all four Apocalypse heals displayed "1,5%"; restored base Enderal's `<mag>` token so each spell shows its real fever. Plus **five LVLI distribution-list merges** from `04-merge-distribution-lists.py`: the four `_00E_SpellBooksLoot*` lists (winner = the EGO-Kata patch, which dropped Apocalypse's 8 loot injections each) and `02E_Scrolls 0905A5` (winner was Apocalypse itself, whose override reverted EGO's rebalance — renamed EditorID, `ChanceNone` 0.5→0.15, entry trims — while adding its 4 scrolls). Each = deliberate winner's record verbatim + Apocalypse's additions re-appended. **Weapon-enchantment ×2** from `08-scale-weapon-enchants.py` (regenerates the whole `ObjectEffects/` folder — never hand-edit it): 30 ENCH overrides, every damage/absorb effect on an enchantment a weapon carries set to `2 × max(base Enderal, live)` — undoes EGO's cuts (Boneripper's `EnchWeaponAbsorbHealth02` 3→2 under EGO, now 6) without weakening the few EGO raised (Winter's Edge 13→26); riders (slow, turn undead, paralysis, fear, crit dummies) untouched. Nothing else scales these: EGO's `XionEnchantmentBuff`/`XionEnchantDouble` are `ModEnchantmentPower` (player-crafted only) and `XionMagicDamage` skips `XionWeaponEnch`. They were auto-calc, so each override also gets `NoAutoCalc` + the cost charged today (CK formula, matches 111/113 base-Enderal stored costs; uses EGO's winning MGEF BaseCost — EGO cut `EnchAbsorbHealthFFContact` 40→17) so hits per charge do not change. **Ownership split: Magic Patches owns these five LVLIs; `KataFixes` owns the three vendor chests — neither plugin may touch the other's records.** Since 2026-08-27 also the **Triumvirate cost-ladder repricing + fever tax** (the Triumvirate — Enderal Conversion v1.0.0 deliberately ships Enai's costs untouched, and its master FF tier ran ~10× EGO's ladder: live medians 46/82/168/356/1207): 75 overrides from `05-build-triumvirate-cost-table.py` (tier from Enai's own `TVR_<Arch>_<School><Tier>_` EditorID encoding — known outlier `TVR_Cleric_R025_Spell_Aura_1` carries a shared skill-75 proc) + `06-apply-triumvirate-cost-table.ps1` + `07-add-triumvirate-fever.ps1`, which taxes its three self-heals: Aura of Vigor gets EGO's whole Boon fever block copied verbatim (`106EA4` 0.25/s + the two Mental-perk-conditioned `0083D3:EGO` variants — the magnitude is NOT tunable, `106EA4`'s description bakes in "0,25% per second"), Mass Immortality `11A4B6`@5 (King's Heart/Panacea ceiling), Spirit of the Sun `11A4B6`@10. Drains, fortifies and Aura of Thorns' scripted release-heal stay untaxed, documented in 07's header. **Regeneration order: 02→03 (Apocalypse), 06→07 (Triumvirate) — the two pairs share the Spells folder and each deletes only its own mod's suffix.** **`halfCostPerk` is kept, not cleared**: 274/278 of EGO's own player spells carry the vanilla half-cost perks, so they are live in Enderal's cost system. Masters now eight: base three + `KataPUMBSpellPack.esp` + EGO + Apocalypse + `EGO - KataPUMB Spell Package.esp` + `Triumvirate - Mage Archetypes.esp` — **which forces Magic Patches to load AFTER Triumvirate (319 in the Alpha 0.3 order, i.e. after our old slot 292); move it when deploying**

## Warlock Destruction → Entropy (2026-10-13)

Triumvirate's five Warlock "Destruction" spells (Eldritch Blast, Balefire, Witch Bolt, Cloudkill,
Hurl Into Sinistra) now sit under **Entropy**, not Elementalism. Generated by
`tools/09-reschool-warlock-destruction.ps1`. **Regeneration order is now 06 → 07 → 09**: 06 rewrites
the Spells folder, and 09 re-applies its five `HalfCostPerk` edits. 09 is safe to re-run on its own.

**Why.** Lore: Elementalism is environment-drawn fire, earth, water and air. These spells are raw,
magic and poison damage plus spirit-binding, which is Entropy's necromancy
([`../enderal/magic-schools.md`](../enderal/magic-schools.md)). Perks: every Elementalist
damage/duration perk keys `MagicDamageFire/Frost/Shock` or `MagicRune`, and these effects carry
none of them, so under Elementalism they only ever got the cost discounts. Now the whole Warlock kit
(damage, summons and curses) lives in the Sinistrope tree. **[verified]**

| Records | Count | Change (everything else verbatim from `reference/mods/Triumvirate`) |
|---|---:|---|
| SPEL | 5 | `HalfCostPerk` Destruction&lt;tier&gt; → Conjuration&lt;tier&gt; (`0F2CA7`/`0C44BB`/`0C44BC`/`0C44BD`/`0C44BE`), so Sinistrope's "… of the Dark Arts" discounts apply |
| MGEF | 7 | `MagicSkill: Destruction` → `Conjuration` (= Entropy). All 7 are used **only** by these spells and their staff enchantments |
| BOOK | 5 | tome mesh `SpellTomeDestructionLowPoly.nif` → `SpellTomeConjurationLowPoly.nif`, inventory art `02FBB5` → `02FBB6` (matches Triumvirate's Warlock summon tomes and Enderal's Entropy tomes) |
| WEAP | 4 | staff `Data.Skill: Destruction` → `Conjuration` (Hurl has no staff) |

Deliberately untouched, with the evidence:

- **The 4 staff enchantments** point only at the MGEFs above, so they inherit the new school.
- **Distribution.** Tome and staff lists for all three Warlock schools feed the same FS merchants (`BashHole`, `SisterEnvy`,
  `Wildmage_Undercity` `_CustomMerchandise`), so nothing needs to move.
- **No scrolls exist.** The shared vanilla `Stagger 0153D3` and the school-less Bind Spirit/Prey MGEFs are unchanged.
- **Scripts.** `TVR_Branded_Script`, `TVR_Damnation_Script` and `TVR_SoundAndImod_Script` (decompiled from Triumvirate's BSA)
  read no skill or school. The Enderal Patch's loose `TVR_PopulateSpellBooks_Script` only starts the conversion quest.
- **Conflicts.** Only `Triumvirate - Mage Archetypes.esp` and this plugin contain these EditorIDs
  among the list's installed plugins.

Verified: deserializes clean under Spriggit 0.40, and a serialize round-trip of the built `.esp`
reproduces all 21 records byte-for-byte. **Tested in game 2026-10-13 (profile `Alpha 0.5`): works.** Not checked in xEdit.

## Shadow Mage Destruction → Entropy (2026-10-13)

The same move for Triumvirate's five Shadow Mage "Destruction" spells: Draining Touch, Shadow's
Wrath (Azra's Wrath upstream), Nightblade, Draining Shroud and Draining Mist. Generated by
`tools/10-reschool-shadow-destruction.ps1`. **Regeneration order is now 06 → 07 → 09 → 10.**

**Why.** They are absorb-health/magicka drains and raw magic damage, with no fire/frost/shock
keywords, so no Elementalist damage perk ever applied. EGO's own Sinistrope cost perks call
Entropy "*Schattenzauber*" (shadow spells). The Shadow Mage is now Thaumaturge (Mentalism mobility) +
Sinistrope (Entropy damage, Psionics stealth). Its Alteration and Illusion sets stay put. The
reasoning is in [`../enderal/magic-schools.md`](../enderal/magic-schools.md).

| Records | Count | Change |
|---|---:|---|
| SPEL | 5 | `HalfCostPerk` Destruction&lt;tier&gt; → Conjuration&lt;tier&gt; |
| MGEF | 15 | `MagicSkill` → `Conjuration`. Includes the **hidden procs that deal the actual drain/damage**: the Draining Shroud cloak proc `31C5BE`, the Draining Mist hazard (`330A36`) proc `3216CF`, and the Nightblade on-hit proc `335B4F` cast by `TVR_BlinkStrikes_Script`. The script re-derives this set from the reference and throws if it drifts |
| BOOK | 5 | Conjuration tome mesh + inventory art `02FBB6` |
| WEAP | 1 | Draining Touch staff `Data.Skill` → `Conjuration` (the only Shadow D staff) |

Deliberately untouched:

- **The 3 proc SPELs.** Their `HalfCostPerk` only feeds `ModSpellCost`, and procs are never paid for.
- **The school-less MGEFs in the chain**, and the staff ENCH `419B13`.
- **Distribution.** All three Shadow schools feed `BibliothekarMarius`, `SisterEnvy`, `UndercityHehler02` and
  `Wildmage_Undercity`.
- **No scrolls exist.**
- **Scripts.** `TVR_BlinkStrikes`, `TVR_PercentageDamage` and `TVR_Flash` read no skill. PercentageDamage's
  `GetActorValue` is the caster's Magicka, through a string property.
- **Conflicts.** Only Triumvirate and this plugin contain these EditorIDs in the list.

Verified: builds clean, round-trips byte-identical. **Not yet tested in game.**

## Apocalypse re-schooling (2026-10-15)

Eleven Apocalypse spells move to the discipline their effects belong to. Generated by
`tools/11-reschool-apocalypse.ps1`. **Apocalypse regeneration order is now 02 → 03 → 11**: 02
rewrites the Spells folder, and 11 re-applies its eleven `HalfCostPerk` edits. 11 is safe to re-run.

| From → to | Spells |
|---|---|
| Mentalism → Elementalism (Alteration → Destruction) | Talons of Vyn, Raise Wall, Undermine, Entomb, Thrumming Stone, Control Weather |
| Mentalism → Entropy (Alteration → Conjuration) | Wither, Prepare for Adventure |
| Psionics → Entropy (Illusion → Conjuration) | Blood for Blood, Pull From Eternity, Magicka Void |

**Why.** Lore only, from [`../enderal/magic-schools.md`](../enderal/magic-schools.md). Earth and weather
are Elementalism's ("fire, earth, water and air"); Mentalism is hardened air and telekinetic impulse.
Withering, conjured gear, corpses and ghosts are Entropy's. Psionics is illusion in the victim's
head, and these three do real, lasting harm or work through the dead. The review also proposed
moving 19 death/disease/drain spells from Light Magic to Entropy. **That was declined on purpose:
the list keeps offensive Light Magic.** Don't re-propose it.

| Records | Count | Change (everything else verbatim from `reference/mods/Apocalypse`) |
|---|---:|---|
| SPEL | 11 | `HalfCostPerk` to the same tier of the new school |
| MGEF | 18 | `MagicSkill` → `Destruction` (11) / `Conjuration` (7). Includes the procs: Talons' hazard spell `097A50` (explosion `097A47` → hazard `097A45`) and Wither's stacking debuff `083FCB`. The script re-derives each group's set from the reference and throws if it drifts |
| BOOK | 11 | the new school's tome mesh + inventory art (`02FBB5` Destruction / `02FBB6` Conjuration) |
| WEAP | 3 | staff `Data.Skill`: Undermine, Entomb (→ Destruction), Wither (→ Conjuration) |

Deliberately untouched, with the evidence:

- **The 4 proc SPELs' `HalfCostPerk`.** Procs are never paid for. The school-less MGEFs on the chains
  (Undermine procs, `PullFromEternity_Ab`, the shared `AbilityFX 006FB1`) stay as they are.
- **The 10 scrolls and 3 staff ENCHs.** Their school comes from the MGEFs above. Every moved MGEF is
  used only by its own spell, scroll and staff enchantment (`arch-docs/magic` `usedBy`).
- **Distribution.** The `ZP_Apoc_Tomes_R*` lists are split by tier, not by school.
- **Scripts.** `WB_Undermine_Script`, `WB_BloodForBlood_Script` and `WB_ManaVoid_Script` hardcode
  `Game.AdvanceSkill("Alteration"/"Illusion")`. That's inert in Enderal (no skill-use advancement),
  so they aren't recompiled. No other script on the chains reads a skill (decompiled from the BSA).
- **Perks.** No Apocalypse perk keys on these spells' school. Its `ModSpellMagnitude` entries scale
  off the Alteration *actor value*, not school membership.
- **Conflicts.** No other list plugin overrides these records. The reference matches the winning
  `.esp` (the `Zenderal - Apocalypse NAVI Fix` hotfix) except for its dropped NAVI record.

Verified: builds clean (355 records), round-trips record-for-record. **Not yet tested in game.**

## Gargoyles in Enderal summons (2026-11-08)

Player report (NickyBoy, 2026-11-05): Summon Gargoyle, from a tome in the Ark catacombs (`ArkTomb 1421B6`), cost 387
while other spells cost far less. `GargoylesInEnderal.esp` ports Dawnguard's Conjure Gargoyle untouched:
`ManualCostCalc`, BaseCost **160** (Summon Gargoyle `000830`) and **240** (Summon Gargoyle Guardian `000875`), no Arcane
Fever. No list plugin overrides either.

`tools/12-balance-gargoyle-summons.py` writes both spells from `reference/mods/GargoylesInEnderal`. Only `BaseCost`
changes, keeping the mod's 2:3 ratio:

| Spell | Was | Now | Reference point |
|---|---:|---:|---|
| Summon Gargoyle (level 13) | 160 | **100** | median of the list's laddered adept summons (Lich 107, Ravagor 104, Pit Fighter 100) |
| Summon Gargoyle Guardian (level 30) | 240 | **150** | between the master summons' low and middle (Dremora Mentor 155) |

- `ManualCostCalc`, the vanilla half-cost perk and the 60 s duration stay verbatim.
- No Arcane Fever, like every other summon in the list.
- The step writes and deletes only `*_GargoylesInEnderal.esp.yaml` files in `Spells/`, so it is independent of the other
  steps' order.
- **Magic Patches now masters `GargoylesInEnderal.esp`** (nine masters); it already loads after it.
- The tomes are placed in the Ark catacombs by the mod itself and sold nowhere, so distribution is unchanged.

Verified: the new plugin differs from the previous build only by these two spells and the master (both re-serialized and
compared). Deployed to Patch Collection; previous copy in `E:/Zenderal-backups/2026-11-08-gargoyle-summons`.
**Unverified in game.**

## Kata elemental shields no longer stack (2026-11-19)

Player report (GreaseLord, 2026-11-17): Fire Shield (Rank I) and Fire Shield (Rank III) were active at the same time.

`KataPUMB_SpellPackage.esp` ships Fire, Frost and Shock Shield in five ranks. Each rank is its own MGEF with the
PeakValueModifier archetype (`ResistFire`/`ResistFrost`/`ResistShock`). The engine keeps only the strongest of the
PeakValueModifier effects that share an `Association` keyword; effects without one all count. Kata made one keyword per
element (`Kata_FireShield 0098C5`, `Kata_FrostShield 0098C6`, `Kata_ShockShield 0098C7`) and put it on each Rank I's
`Keywords`, but set it as the `Association` on Fire Shield I only. So all fifteen ranks stacked: all five Fire ranks
gave 8 + 14 + 20 + 35 + 50 = 127% fire resistance.

`tools/13-shield-no-stack.py` writes the 15 MGEFs from `reference/mods/KataPUMBSpellPackage`: Kata's record verbatim,
plus its element's keyword in `Keywords` (as Kata's Rank I has) and as the archetype's `Association`. Fire Shield I is
already like that, so its override is verbatim; it is kept so this plugin owns all fifteen.

- Only the strongest rank of each element counts. **The three elements still stack with each other** (per-element
  keywords, as Kata made them).
- No list plugin overrides these MGEFs (`arch-docs/magic` provenance chain = Kata only), and nothing else references
  the three keywords.
- Kata's other pack (`KataPUMBSpellPack.esp`) has one shield per element sharing one keyword (`001487`); untouched.
- **Magic Patches now masters `KataPUMB_SpellPackage.esp`** (ten masters); it already loads after it (240 vs 380 in Ultra).
- The step writes and deletes only `*_KataPUMB_SpellPackage.esp.yaml` files in `MagicEffects/`, so it is independent
  of the other steps' order.

Verified: builds clean and round-trips; the new plugin differs from the previous live copy only by these 15 MGEFs and
the master (both serialized and compared). Deployed to Patch Collection; previous copy in
`E:/Zenderal-backups/2026-11-19-magic-patches-shield-stack`. **Unverified in game.**

## Apocalypse 2.0 and Triumvirate 2.0 (2026-12-04)

The curator installed **Apocalypse - Enderal Patch 2.0** (2026-11-26) and **Triumvirate - Enderal Conversion 2.0**
(2026-11-25). Both replace the `.esp` under its original name. `reference/mods/Apocalypse`, `reference/mods/Triumvirate`
and `reference/mods/TriumvirateEnderalPatch` were re-serialized from the 2.0 plugins (Apocalypse minus its NAVI, the
same as the live [`ApocalypseNaviFix`](ApocalypseNaviFix.md) copy). Then steps 02 → 03 → 11, 06 → 07 → 09 → 10, 04 and
the new 14 were rerun.

**Costs: the curator kept our EGO ladder.** 2.0 ships its own Enderal costs (`ManualCostCalc` + a hand `BaseCost` on
182 Apocalypse and 75 Triumvirate spells). Per-tier medians: Apocalypse 35/65/70/110/130, Triumvirate 40/55/75/110/175,
against ours 22/60/69/94/119 and 27/43/69/79/122. The committed cost tables are applied unchanged, so all 250 costs
are what shipped before. 02 and 06 used to refuse a source that was already `ManualCostCalc` ("table stale"). They now
keep the flag and replace only `BaseCost`.

**Everything else is forwarded from 2.0.** Each override is rebuilt on the 2.0 record, so 2.0's renames (10 Apocalypse
spells) and effect changes (Triumvirate's Wildshape, 14 Apocalypse spells) come through. Our overrides now differ from 2.0
only in BaseCost, HalfCostPerk (the re-schooling) and the fever entries 03 and 07 set. The MGEF, Book and Weapon
re-school overrides differ only in MagicSkill, inventory art/model and staff skill. 04's merges keep the same counts
(scrolls 16 + 4; loot A to D 52/78/104/68 + 8 each).

**Step 14 (new): one Arcane Fever charge on Apocalypse's heals.** 2.0 gives 19 heal spells and scrolls Enderal 2.1's
pair: `11A4B6` plus the Mental Expert variant `0493DF` at 0.67×. In base 2.1 the pair excludes itself through
conditions on the magic effects (`11A4B6`: player lacks perk `069D07`). Here `11A4B6`'s winner is EGO's 2.0-era record,
which this plugin forwards and which has no conditions, so a Mental Expert player would pay both: 1.67× the fever.
Under EGO, Mental Expert doesn't touch fever (its text: 30% cheaper expert Mental/Light spells), and no other live
record uses `0493DF`. `tools/14-drop-mentalexpert-fever.py` removes the `0493DF` entry: in place on the 4 heals 02/03
already override (Wild Healing, Resurgence, King's Heart, Healing Blossom), and as new overrides of the other 15 (Breath
of Arkay's 10 level spells and 5 scrolls; nothing else in the list touches them). Each now carries exactly
Apocalypse 1.x's effects (asserted against the 1.x tree on 2026-12-04). **Regeneration order: 02 → 03 → 11 → 14.**

**Distribution is 2.0's own (curator).** Apocalypse moved its tomes off Tarhutie's and Torius' hook lists and onto the
Shrouded Mages, Kurro, Eshra, Fitzai and a new Riverville wild mage. Triumvirate moved its tomes onto Sister Envy,
Aurora, Tarhutie and Torius. The two 2.0 plugins share no hook list, so neither drops the other's stock, and neither
overrides a vendor chest Kata Fixes owns. Prophecy keeps its granted spells out of 2.0's distribution (see its doc).

Verified: all four changed plugins deserialize and round-trip under Spriggit 0.40. **Not tested in game.**

## Sunwright's tomes (2026-12-04)

The Sunfire's Light's merchant, Magister Adrian Sunwright, stocks two `UseAll` lists built from base Enderal's Light
Magic tomes. `_SFL_Sunwright_LightMagicTomes 000A06` is level-gated (every entry at or below the player's level),
using Novice 1–7, Apprentice 10–17, Adept 20–25 and Expert 30–35. `_SFL_Sunwright_MasterTomes 000A07` holds the
Master tier behind `_SFL_MasterStockChanceNone 000A08`, which is 100 until the mod lowers it. Four of the tomes teach
spells EGO retired: Boon II, and Life Absorption II, V and VI.

`tools/15-sunwright-tomes.py` (curator's request) writes both lists as The Sunfire's Light's records verbatim, with
those four removed (found by the winning spell's `*unused` EditorID; asserted to be 4) and these appended:

| Added | Count | Entry level |
|---|---:|---|
| Apocalypse's Light Magic tomes (`WB_R###` books) | 35 | 000 → 1, 025 → 10, 050 → 20, 075 → 30; 100 → the Master list at 1 |
| Triumvirate's Cleric tomes, Destruction (holy fire) and Restoration (`TVR_Cleric_D###`/`R###`) | 10 | same |

Result: 000A06 is 37 → 67 entries, 000A07 is 5 → 16. The **Cleric Psionics set (`TVR_Cleric_I###`) stays out**:
Psionics is forbidden in Enderal, and Triumvirate 2.0 places those five in a stash instead. No tome a Prophecy talent
grants is among the additions (Prophecy grants only Shadow, Druid and Shaman spells). The added tomes keep their other
sources: Apocalypse's Master tier stays loot elsewhere, and the Cleric tomes stay at Torius.

**2026-12-05 (curator): every Master Light Magic spell in the list.** Sunwright's quest lowers the Master list's
none-chance, so that list should hold every Master Light Magic spell players can get (the website's Light Magic page,
live ranks only). Nine tomes were missing and `tools/15`'s `EXTRA` table adds them, asserting each tome's name:

| Spell | Master tome → 000A07 | Lower ranks → 000A06 (stocked from the start) |
|---|---|---|
| Aegis (Kata Spell Package) | Rank IV `00D23D` | I `00D239` at 10, II `00D23B` at 20, III `00D23C` at 30 |
| Holy Sun Burst (Kata Spell Package) | Rank III `006198` | I `006190` at 20, II `006194` at 30 |
| Spirit of the Sun (Triumvirate Druid) | `41EC89` | none |
| Shield of Awe (Triumvirate Shaman) | `414A04` | none |

Both Triumvirate spells are not Prophecy grants (Prophecy keeps them in `TVR_Tomes_Litem_All`), so they may be sold.
The Kata tome FormKeys are the ones EGO's Kata patch distributes. 000A06 is now 72 entries and 000A07 is 20.

**Light Magic only, no unranked low tiers (2026-12-05, curator).** `tools/15` finally filters both lists: a tome stays
only if its spell's winning half-cost perk is a Restoration (Light Magic) one, and a Novice/Apprentice spell only if it
is a rank of a line ("(Rank N)" in its name: Blessing of Life I and II stay, Wild Healing goes). 18 out, asserted
(8 off-school + 10 unranked): Triumvirate's holy-fire Cleric spells Solar Ray, Holy Fire, Consecrated Ground, Holy Shock
and Storm of Vengeance (Elementalism) and Protection from Magic I-III (Mentalism); Aid, Aura of Might, Bone Spirit,
Circle of Strength, Wild Healing, Lamb of Irlanda, Leech Seed, Necroplague, Slay Living, Welling Blood. All stay
obtainable elsewhere (Torius, the Apocalypse merchants, loot). 000A06 is 54 entries, 000A07 20; Sunwright sells 74
spells in all. Mystic Wind stays (its half-cost perk is Master).

**Sunwright-only (2026-12-05, curator: "master light magic spells can ONLY be found with Magister Adrian Sunwright
after his quest").** `tools/15` also moves Elixir IV (the mod files it at Level 35 in 000A06) into 000A07, so all 20
live Master Light Magic tomes sit behind the quest. `tools/19-sunwright-exclusive.py` (since renamed `tools/21-merchant-exclusive.py`; runs last) takes those 20 out of
every other source, traced with the website importer's parent walk:

| Source | Tomes removed | How |
|---|---:|---|
| `ZP_Apoc_Tomes_R100`, `_00ETraderSpellBooksLevelD`, Emberlord's `…LevelDUSEALL`, `_00E_SpellBooksLootD` | 10 + 7 + 7 + 7 | our own lists, edited in place (any list this plugin writes is swept) |
| Triumvirate's `TVR_Tomes_Litem_Cleric/Druid/Shaman_100_Restoration` (`43820D`/`43821C`/`4381E0`) | 1 each | new overrides of the Enderal conversion's records; each held only that tome (fed Torius), now empty |
| Legendary Enemies Enhanced's `LEE_RewardSpellTome_L40 000F56` | 3 (Blessing of Life V, Boon V, Flash Heal V) | new override; LEE's script hands these out on legendary kills |

**Magic Patches now masters `EnderalLegendaryEnemiesEnhanced.esp`** (twelve masters): it must load before Magic Patches.
In the Ultra order of 2026-12-05 LEE is at 500 and Magic Patches at 391, so it moves with The Sunfire's Light.

Left alone, because none reaches a player: the Phasmalist book/spell FormList `00DB60` (a parallel index list a
script reads; removing an entry would shift every spell after it) and the apparitions' hidden inventories, SureAI's test
container, Kata's cheat FormList, Prophecy's `TVR_Tomes_Litem_All` (in no merchant list), and Apocalypse's FormLists,
ritual lists and unplaced school chest. **Mystic Wind is not in the set**: Apocalypse makes it an Apprentice tome
(`WB_R025`, 37 Mana here) and only its half-cost perk says Master, so the game's menu calls it Master; it stays at Kurro,
the Heartland traveler, `ZP_Apoc_Tomes_R025` loot and Sunwright's level-gated list.

Regeneration order is now 02 → 03 → 11 → 14, 04, 08, 15, 16, 17, 18, 19, 20.

## Torius sells Elementalism (2026-12-05)

Curator: Torius Flamedrink (Sun Temple) gets Sunwright's shape for Elementalism: every Master Elementalism spell, the
lower ranks of those lines, and no Novice/Apprentice spell that isn't a rank of a line; Master Elementalism is his
alone (no quest lock); Mystical tomes only if Elementalism; Triumvirate's tome bundles stay with him as they are (he is
their only merchant, so moving them would have stranded 17 Druid/Shaman spells).

- **This plugin's first new records: FormID block `0x800–0x80F`** (`0x800` used). `tools/19-torius-elementalism.py`
  writes `ZP_Torius_ElementalismTomes 000800` (`UseAll`, level-gated): 92 tomes, Novice–Expert at Level 1, Master at 15
  (the trader lists' A–C and D levels), Mystical at 20 (EGO's Mystical list). The table (`TOMES`) came from the
  website importer's trace: Torius' former Elementalism stock plus every live Master Elementalism tome (16 Apocalypse
  Masters were new to him); each row's spell name, Destruction half-cost perk and tier are asserted.
- It **owns `TuriousFlammentrunk_CustomMerchandise 0302FE`**: Triumvirate's record (the Enderal conversion's, which
  wins it) + `000800`. The list hangs on his hook, so Kata Fixes needs no new master.
- Kata Fixes' `tools/01` takes the shared trader lists A–D, Mark/Return and EGO's Mystical list out of his chest
  `118050` (`DROP`); Funkentanz, Tarhutie and the rest keep them.
- `tools/21-merchant-exclusive.py` (was 19, then 20) now keeps two groups: Sunwright's 20 and Torius' 26 Master tomes (the
  Level-15 entries of `000800`). Torius' took 12–14 entries each out of trader D, Emberlord D, loot D and
  `ZP_Apoc_Tomes_R100`, and 6 out of LEE's L40 reward list (9 in all there now).

**Enemy-only (curator, same day):** Fireball III and Chain Lightning III are sold by no one. Each is found only on the
enemy that carries it: Fireball III on EGO's dragon `_40E_Drache 127B47`, Chain Lightning III on Myths and Legends VI's
Seeker `DLC2EncSeeker01` (their NPC records are left alone). `tools/19`'s `ENEMY_ONLY` keeps them out of Torius' list
(90 tomes, 24 Master) and `tools/21`'s `ENEMY_ONLY` group strips them from every list, with no keeper. Their lower ranks
stay at Torius.

Solar Ray and Holy Fire (Triumvirate Cleric, unranked Novice/Apprentice Elementalism) stay at Torius inside Triumvirate's
bundles. No tome lost its last source (website importer, 283 unobtainable before and after).

**Myths and Legends creatures (curator, same day).** Each mythical creature of Enderal's "Myths and Legends" quest
(NQ29) carries one themed Master tome, found nowhere else:

| Creature | NPC | Tome | Theme |
|---|---|---|---|
| The Blind Miner | `14BEC7` | Thrumming Stone | senses tremors in the rock |
| The Steel Warden | `14BF0C` | Battletide | steals armour |
| The Ash Widow | `14BF31` | Volcano | ash and fire |
| The Triceratops | `14CE2F` | Acceleration Rune | its charge |
| Arveldhiin the Wanderer | `14DA48` | Wind Running | the wanderer |

The Forgotten One (Myths and Legends VI) keeps its Chain Lightning III. **Given by SPID**,
`spid/Zenderal - Myths and Legends Tomes_DISTR.ini` (archive root, through the manifest's `files`), not by NPC
overrides: EGO, Zenderal - Flintlock Overhaul (Ash Widow, Arveldhiin) and Steel Warden Replacer - EGO (loads after
Magic Patches) win those records. `tools/21`'s `MYTHS` adds the five to `ENEMY_ONLY` and asserts the ini names exactly
them; `tools/19` keeps Thrumming Stone and Volcano out of Torius' list (now 88 tomes, 22 Master). The other three had
been in `ZP_Apoc_Tomes_R100`. Unverified in game: check the SPID log's `Registered` line and loot each creature.

## Gabrielle sells Mentalism (2026-12-05)

Curator: Gabrielle Emberlord (Emberlord and Fireflash, Ark) gets the same shape for Mentalism, with a stricter low-tier
rule: a Novice/Apprentice spell stays only if its line reaches a Master rank ("no novice/apprentice unless they have
master rank"). Master Mentalism is hers alone; Mystical tomes only if Mentalism.

- `tools/20-gabrielle-mentalism.py` writes `ZP_Gabrielle_MentalismTomes 000801` (`UseAll`, level-gated as Torius':
  Novice–Expert and untiered at 1, Master 15, Mystical 20): 75 tomes (19 Master), each row's name, Alteration half-cost
  perk and tier asserted. Out of her stock by the rule: Candlelight I–III, Magelight I–III, Essence Gift I–II, Detect
  Dead/Life, Water Breathing I, Spectral Chest I (all still sold elsewhere). New to her: Fire and Frost Shield V (Kata
  Magic Package), Triumvirate's Chase the Horizon and Sacred Hearth (were Torius') and Night Gate (was Sister Envy's),
  Apocalypse's Eventuality Grimoire, Milestones and Thaumaturgic Maelstrom (were loot). Equilibrium I–III have no
  half-cost perk and stay.
- It empties her hook `GabrielleFunkenfrst_CustomMerchandise 0302D5` (owned since `tools/16`) of its 17 Apocalypse
  Expert Elementalism/Light Magic tomes (still at Sunwright and in loot) and hangs `000801` on it.
- Kata Fixes `tools/01` drops 10 entries from her chest `102AD5`: the trader lists A–D, EGO's Mystical list and the
  Emberlord patch's five sell-all lists (restored additions; `DROP` now filters additions too). Mark and Return stay (she
  is their only merchant), so do the xxOpenSpells books (Ondusi's Key) and the hook.
- Kata Fixes' script `;ZP-REMOVE`s the injection of Fire Shield V (Books 10), Frost Shield V (15), Lightborn Recital III
  (26) and Shock Shield V (34), 8 lines; `.pex` recompiled. New games only.
- `tools/21-merchant-exclusive.py` (was 20, now 22) adds Gabrielle as a third keeper (the Level-15 entries of `000801`) and
  overrides Triumvirate's `TVR_Tomes_Litem_Druid/Shaman/Shadow_100_Alteration` (`438212`/`4381D3`/`4381ED`, one tome each,
  now empty); LEE's L40 list loses 4 more (13 in all).

**Applied to Sunwright and Torius the same day** (curator): `tools/15` and `tools/19` now keep a Novice/Apprentice
spell only if its line reaches a Master rank. Out: Sunwright's Circle of Protection, Life Absorption and Turn Undead
I–II (his normal list is 48 entries); Torius' Flame Bite, Grounding and Ice Breath I–II (his list is 82 tomes). All
still sold elsewhere.

**Torius' Triumvirate tomes always in stock (same day, curator).** Triumvirate's Enderal conversion hangs per-school
bundles on his hook `0302FE`, nested per tier; the Expert/Master tier bundles (`_075_`, `_100_`) carry `ChanceNone` 1,
which is 100%: as records they never stocked (the website had counted them as a chance). `tools/19` now replaces each
bundle on the hook with the tomes in it (recursively, from each bundle's winner: Prophecy's copy where Prophecy takes
granted tomes out, else the conversion's), Level 1, Master bundles 15; the staves on the hook stay. 35 items, minus
the 5 Masters `tools/24` keeps to Sunwright and Gabrielle: Torius sells all 104 tomes at every restock. Website: Gabrielle sells 79 Mentalism tomes + Mark/Return; no tome lost its last source (283 before and
after).

## Sister Envy sells Psionics (2026-12-05)

Curator: Sister Envy (Strange Place, Rhalâta) gets Gabrielle's shape for Psionics (Novice/Apprentice only in lines that
reach Master; Master Psionics hers alone). Triumvirate's bundles on her hook `SisterEnvy_CustomMerchandise 0302ED` stay
as they are (Torius' rule: she is the only merchant for six Triumvirate Shadow spells; Night Gate already went to
Gabrielle).

- `tools/21-sister-envy-psionics.py` writes `ZP_SisterEnvy_PsionicsTomes 000802` (`UseAll`, Novice–Expert at Level 1,
  Master 15): 66 tomes (18 Master), each row's name, Illusion half-cost perk (= Psionics) and tier asserted. New to her:
  Mind Wrack VII (Kata Magic Package), Triumvirate's Exodus and Decrepify, Apocalypse's Create Illusion II–V, Harrowing
  Dirge, Hidden Cobra, Last Word, Scream of Pain, Shroudwalk and Wyrd. Out of her stock by the rule: Clairvoyance,
  Night Eye, Silence I, Mantra of Distraction/Concealment (all still sold elsewhere); and every Entropy, Elementalism,
  Mentalism and Light Magic tome she had through the shared lists.
- It **owns her chest `_00E_Merchant_Rhalata_SisterEnvyContainer 01E893`** (EGO's record, the winner; no other
  Zenderal plugin touches it): the seven shared tome lists out (trader A–C, EGO's Forbidden A–D, which the Shrouded
  Mages keep), `000802` in; her hook and the rest of her stock unchanged.
- Kata Fixes' script `;ZP-REMOVE`s Mind Wrack VII's injection (Books 51, 2 lines); `.pex` recompiled.
- `tools/22-merchant-exclusive.py` (was 21, now 23) adds her as a fourth keeper, overrides Triumvirate's
  `TVR_Tomes_Litem_Cleric_100_Illusion 438208` and `Warlock_100_Illusion 4381FE` (one tome each, now empty), and a
  container for the first time: **Triumvirate 2.0's Cleric Psionics stash `4C0D60`** in the Sun Temple's secret vault
  loses Exodus (its other four tomes stay). LEE's L40 list loses 2 more (15 in all).

Website: no tome lost its last source (283 before and after).

## Aurora sells Entropy (2026-12-05)

Curator: Aurora Leklerk (her camp, NQ07) gets the same shape for Entropy. She had only Triumvirate's Warlock bundles on
her hook `AuroraLeklerk_CustomMerchandise 0302F1`; they stay (she is the only merchant for four Warlock Psionics
spells). Her list is every Master Entropy spell and the lower ranks of those lines; Adept/Expert Entropy outside them
stays with the Shrouded Mages.

- `tools/22-aurora-entropy.py` writes `ZP_Aurora_EntropyTomes 000803` (`UseAll`, Novice–Expert at Level 1, Master 15):
  76 tomes (28 Master), each row's name, Conjuration half-cost perk (= Entropy) and tier asserted. Summon Spirit's EGO
  ranks (Ghostly Horse, Spider, Vatyr) are in. It **owns her chest `_00E_Merchant_FS_NQ07_Aurora 024A7C`** (EGO's
  record, the winner) + `000803`.
- Not hers, kept off every list (`tools/24`'s `ENEMY_ONLY`): **Summon Gargoyle Guardian** (carried by Gargoyles in
  Enderal's boss), **Call the Glacier Hound** and **Summon Sun Fylgja** (Triumvirate tomes in the Myths and Legends
  reward chest `_00E_NQ29_BossChest 14BECE`, which Prophecy owns and which loads after Magic Patches: they stay that
  quest's reward).
- Kata Fixes' script `;ZP-REMOVE`s Death Beam VI (Books 5) and Ritual of the Damned (29), 4 lines; `.pex` recompiled.
- `tools/24-merchant-exclusive.py` (was 22, then 23) adds her as the fifth keeper and overrides Triumvirate's
  `Shadow_100_Destruction 4381EE` (Draining Mist, fed Sister Envy), `Warlock_100_Destruction 4381FA` (Hurl Into
  Sinistra), `Druid_100_Conjuration 438217` and `Shaman_100_Conjuration 4381DF` (one tome each), and the Undercity
  Shrouded Mage's hook `Wildmage_Undercity_CustomMerchandise 0302F0` (Apocalypse's record, the winner: Grave Curse IV
  out). LEE's L40 list loses 7 more (22 in all).

**Still elsewhere: five hand-placed loose Master tomes** (SureAI's dungeon rewards): Grave Curse III (Tarpit), Revive V
(Old Iniath), Summon Mystic Battleaxe V (Fortress Rockwatch), Bow V (Deep Diggers' Hollow) and Sword V (Agnod). Not
touched: taking them out means disabling placed references. Website: no tome lost its last source (283).

### Every sold spell has a set merchant (2026-12-05)

Curator: after the five school merchants, 73 spells were still sold only by chance (shared random trader lists).
Each now has a merchant who always stocks it: Novice/Apprentice in Riverville, Adept/Expert in Ark, and Psionics with
the Drunken Bee's Shrouded Mage ("Psionics is illegal"). The shared random lists are untouched, so other merchants may
still roll them. Lines are split by tier (Holy Sun Beam I in Riverville, II–III in Ark; Banish, Death Breath, Soul Trap
likewise).

- `tools/23-set-merchants.py` writes six lists (`UseAll`, Level 1, Mysticals 20), each tome FormKey + spell name asserted:

  | List | Where it goes | Tomes |
  |---|---|---|
  | `ZP_Tarhutie_Tomes 000804` | her hook `Tarhutie_CustomMerchandise 0302F7` (Riverville) | 14: Circle of Protection, Life Absorption, Turn Undead I–II, Holy Sun Beam I, Resistance against Poison I, Flame Bite, Grounding, Ice Breath I–II |
  | `ZP_Kurro_Tomes 000805` | his hook `Kurro_CustomMerchandise 0302F4` (Riverville general store) | 12: Magelight, Candlelight I–III, Detect Dead/Life, Essence Gift I–II, Spectral Chest I, Water Breathing I |
  | `ZP_DrunkenBeeMage_Tomes 000806` | chest `ZP_Apoc_Merchant_Wildmage_RivervilleChest 1C1E79` | 11: Silence I, Night Eye, Clairvoyance, both Mantras; Banish I, Death Breath I–II, Soul Trap I, Summon Ancestor, Summon Ghostly Wolf |
  | `ZP_Ora_Tomes 000807` | her hook `OraSteinschlag_CustomMerchandise 0302E3` (Ark marketplace) | 6: Healing Aura I–II, Holy Sun Beam II–III, Resistance against Poison II, Holy Veil |
  | `ZP_UndercityMage_Tomes 000808` | the Undercity mage's hook `0302F0` (appended by `tools/24`, which rebuilds that hook) | 20: Banish II–III, Death Breath III, Soul Trap II, Fire/Frost/Mud/Soil Elemental I–II, Elemental Wolf, Ghostly Black Bear, Ghostly War Horse; Mysticals Deathstorm, Summon Abomination, Hysteria, Mindstorm, Purge |
  | `ZP_Gabor_Tomes 000809` | his hook `GaborGaboff_CustomMerchandise 0302D4` (Ark) | 2: Mysticals Lightblade, Panacea |

  **Owns** `0302F4` and `0302E3` (Apocalypse's records + the list), `0302D4` (FS's empty record + the list), chest
  `1C1E79` (Apocalypse's record + the list).
- It also flattens Triumvirate's hooks the way `tools/19` flattens Torius': Tarhutie's `0302F7` (+ her list), Aurora's
  `0302F1` and Sister Envy's `0302ED`, which it now **owns**: Expert/Master bundles had ChanceNone 100%, so Witch Bolt,
  Cloudkill, Conjure Ravagor/Magister/Leviathan, Iron Maiden, Life Tap and Shadow Dance were by-chance only. Each
  bundle is read from Prophecy's copy where Prophecy has one. `tools/24` then strips other merchants' exclusives (4).
  **Rerun 23 when Prophecy changes a Triumvirate tome list.**
- Website (`import-tomes.py`): Kurro left `LUCKY` (his hook sells tomes). Result: 0 of 562 sold spells by chance only;
  626 obtainable, 283 unobtainable unchanged.

Regeneration order: 02 → 03 → 11 → 14, 04, 08, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24; then Kata Fixes `tools/01`.

**Magic Patches now masters `The Sunfire's Light.esp`** (eleven masters), so it must load after it. In the Ultra order
of 2026-12-04 the Sunfire's Light loads at 498 and Magic Patches at 380. The curator's next list update moves it
before Magic Patches; until then Magic Patches will not load. Ship them together.

Verified: deserializes and round-trips. Not tested in game.

## Duplicate spells out of play (2026-12-05)

The curator went through the duplicate spells in the magic review artifact and picked these. "Remove" means not
obtainable: the books and spells stay in their plugins and only their distribution goes. `tools/16-resolve-duplicates.py`
writes all of the Magic Patches side; Kata's Magic Package side is in [`KataFixes`](KataFixes.md).

| Spell | Change | Where |
|---|---|---|
| Magic Key I–III (Kata Spell Package) | not obtainable: Ondusi's Key is the list's lock spell | EGO's Kata patch puts the tomes (`0061B9`/`0061CA`/`0061D6:KataPUMBSpellPack.esp`) straight into `_00ETraderSpellBooksLevelB/C/D`, Emberlord's three "sells all" lists (`000801`–`000803`) and the loot lists B/C/D (04's merges). One entry out of each of the nine. Kata's own start-game injection (`Kata_Enderal_InitMod`, FormLists `Kata_Loot_lvl*`) adds nothing: EGO's patch empties those lists |
| Twister (Apocalypse) | not obtainable: Prophecy's Druid talent grants Kittytails' Twister | tome `03E09A` out of `ZP_Apoc_Tomes_R100`, scroll `039EE3` out of `ZP_Apoc_Scrolls` |
| Frost Nova, Shock Nova (Apocalypse) | **Rank V** of the Kata Spell Package's Frost Nova and Shock Nova lines (the curator first had them renamed, then chose this) | Spell: name `Frost Nova (Rank V)` / `Shock Nova (Rank V)`, Master tier (half-cost perk `0C44C2`, as Kata's Rank IV), cost 75 / 100 (Rank IV: 56 / 79). Damage keeps Apocalypse's shape, the main effect plus two rings that add up to double: frost 46 + 23 + 23 (92 near the caster), shock 60 + 30 + 30 (120 at the edge); Rank IV does 35 / 46. Slow and disintegrate riders unchanged. Tomes: title and text renamed, 380 / 400 gold; moved out of Barnabas' and Gabrielle's `_CustomMerchandise` and `ZP_Apoc_Tomes_R050`/`R075`, into `_00ETraderSpellBooksLevelD` at level 15 (with Rank IV: Torius, Gabrielle, the Northwind traveller) and `ZP_Apoc_Tomes_R100`. The two damage effects' descriptions now say "up to double". Scroll, staff and enchantment keep Apocalypse's names |
| Deep Storage (Apocalypse) | becomes **Spectral Chest (Rank IV)**, BaseCost 80 → **500** (manual cost, Expert Mentalism; Enderal's Ranks I–III cost 75/110/162) | Enderal's Spectral Chest (`_00E_FS_SpectralChestSC`) opens a hidden actor's inventory capped at 15/30/55 + Mentalism, never in combat; Deep Storage (`WB_DeepStorage_Script`) remotely opens container ref `0E377C` in Apocalypse's test cell, no cap, no combat lock. So Rank IV is the uncapped one. Renamed: spell (02's override), tome title and text, effect name and description, scroll, and container `085009` (its name is the open window's title). Players' stored items live on the placed ref, so they survive |
| Blink, Curse I–III (Kata Magic Package) | not obtainable | Kata Fixes' injection script |

The nine Kata lists and the six Apocalypse lists are each the current winner's record verbatim minus the entries
(verified: no plugin after those winners overrides them). The changed spells, tomes and effects are Apocalypse's, which nothing
else in the list overrides. **Magic Patches now masters `EGO SE - KataPUMB Spells - Emberlord sells all spells.esp`** (twelve
masters); it loads at 251, before Magic Patches. Magic Patches now owns `_00ETraderSpellBooksLevelB/C/D`, Emberlord's
three lists, `ZP_Apoc_Tomes_R050/R075/R100`, `ZP_Apoc_Scrolls`, `Barnabas_CustomMerchandise` and
`GabrielleFunkenfrst_CustomMerchandise`.

**Regeneration order: 16 runs last** (02 → 03 → 11 → 14, 04, 08, then 16). It edits the spells 02 writes and the loot
lists 04 writes. It refuses to run twice on the same
02/04 output (every edit is asserted by count).

Verified: deserializes, and every changed file round-trips identically. Not tested in game. Saves where Kata's
injection already ran keep the Magic Package's Blink and Curse in the lists; the Magic Key and Twister removals reach
existing saves at the next vendor restock.

## Overlapping spells as ranks of one spell (2026-12-05)

Curator's next pass over the duplicate list: where Enderal, Kata and Apocalypse each ship a spell doing the same thing,
each keeps its own mechanics but they become ranks of one spell, ordered by Mana cost and strength.
`tools/17-rank-overlaps.py` holds one table entry per line (`LINES`), and runs after 16 (it adds to 16's trader list D).
Apocalypse spells are edited in 02's overrides; every other record is copied from its load-order winner in
`reference/` (checked against Ultra on 2026-12-05). Base Enderal records are localized and this plugin is not, so the
tool writes their names English-only, which is what the build keeps.

### Telekinesis

| Rank | Was | Does | Cost, tier | Tome |
|---|---|---|---|---|
| I | Telekinesis (Enderal `01A4CC`) | pulls objects | 10/s concentration, Adept (unchanged) | 80 gold; novice trader/loot lists (unchanged) |
| II | Force Grab (Kata Magic Package `00C097`) | pulls objects **and living creatures** | **100/s → 20/s**, Master → **Expert** | 860 → **220** gold; Kata's injection, tier C lists at level 36 (unchanged) |
| III | Telekinetic Gauntlet (Apocalypse `002E2A`) | holds a creature in front of you for 10 s, −50% magic resistance | 102 fire-and-forget, Master (unchanged) | 370 gold; Master loot, and now also trader list D at level 15 (with the other Master tomes) |

Force Grab's 100 was Mana **per second** (a concentration spell's cost is per second), which nobody could hold.
Gauntlet's two magic effects are renamed Telekinesis too. Not tested in game.

## Eventuality Grimoire no longer hurts its caster (2026-12-05)

Apocalypse's Eventuality Grimoire (`00C13D`, effect `082F7B`, script `WB_HethothsGrimoire_Script`) places a floating book
64 units in front of the player and, every 1.25 s for 30 s, re-casts the spell in the player's left hand at a marker
1000 units ahead: `TriggeredSpell.RemoteCast(CreatedBook, CasterActor, FinisherBox)`. The book is the cast's
**source** and the player only its blame actor, so the engine's own-spells-don't-hit-you rule (which looks at the source)
did not cover the player: the curator was being hit by the recasts.

A data-only fix doesn't exist: `ModIncomingSpellMagnitude` has only the Perk Owner and Spell condition tabs (EGO
`001F8A`, Enderal `_00E_FrozenPerk 0EEE89`), so a perk cannot tell the player's recasts from an enemy's spell.

**Fix (curator's choice): the recast is fired from the player**, `RemoteCast(CasterActor, CasterActor, FinisherBox)`.
Trade-off: projectiles now leave from the player, not the book; the book is still placed, moved and removed as before.
Hit Where You Aim re-aims them at the crosshair, the same direction the marker sat in.

`src/MagicPatches/Scripts/source/WB_HethothsGrimoire_Script.psc` is the Champollion decompile of Apocalypse's `.pex`
(no source ships) with that one line changed; no property added or removed. **Magic Patches now ships a loose
`Scripts/` folder** (manifest `scripts` block, `.gitignore` exception); loose scripts beat Apocalypse's BSA. Compiles
with 0 errors; no other script of that name is on the import path. Not tested in game.

### Grave Curse

| Rank | Was | Does | Cost, tier | Tome |
|---|---|---|---|---|
| I–III | Grave Curse (Enderal `02F283`/`02F284`/`02F285`) | curse a living target (slower Health and Stamina regeneration); if it dies while cursed it explodes for 50% of its base Health to nearby enemies | 48 / 66 / 85; Adept / Expert / Master (unchanged) | unchanged |
| IV | Corpse Explosion (Apocalypse `1212EB`) | explode any corpse at once for 40% of its max Health | 76 → **110**, Adept → **Master** (Conjuration = Entropy half-cost perk) | 170 → **420**; still the Shrouded Mage |

Its magic effect `1212EA` is renamed Grave Curse; its description (which explains the corpse) and its proc spell are
unchanged. Folding the corpse case into Enderal's own Grave Curse script was the alternative; the curator chose the
data-only rank. Not tested in game.

### Create Illusion

| Rank | Was | Does | Cost, tier | Tome |
|---|---|---|---|---|
| I | Create Illusion (EGO `001CCE`) | summons a decoy ("Illusion", `XionIllu2`) that distracts enemies for 30 s | 53 → **25**, Apprentice → **Novice** | 50 → **40** gold |
| II | Pale Shadow (Apocalypse `08558A`) | the target enemy is attacked by its own image (same damage, 1 Health) | 21 → **45**, Novice → **Apprentice** | 55 → **110** gold |
| III | Evil Twin (Apocalypse `037332`) | while concentrating, images of every nearby enemy attack them | 27/s, Adept (unchanged) | 210 (unchanged) |
| IV | Spectral Warband (Apocalypse `085579`) | images of every ally in combat within 75 ft (followers, summons, friendly guards) fight for 60 s; nothing without allies. Curator: Phasmalists already create allies, so it sits below the top rank | 216 → **120**, Master → **Expert** | 420 → **300**; loot only (unchanged) |
| V | Mirror Entity (Apocalypse `037E1A`) | you control an image of a humanoid; you can still cast | 148, Master (unchanged) | 480; loot only (unchanged) |

Each Apocalypse rank's main effect is renamed Create Illusion (the "- FX" effects, Pale Shadow's scroll and staff and
the Warband's and Mirror Entity's scrolls keep their names). Distribution unchanged. **Unresolved References Cleanup also overrides Pale
Shadow's, Evil Twin's and the Warband's effects** (`085582`, `020FD4`, `085576`, minus dangling `09E0C9:Skyrim.esm`) and loads last, so 17 starts
from its copy wherever it has one; until it is regenerated (00a → 00b → 01) after this Magic Patches is deployed, those
three effects show their old names in the active-effects list. Not tested in game.

## Summons from Kata's Spell Package, not its Magic Package (2026-12-05)

Curator: the Magic Package is the older pack the Spell Package replaces, so the list's summons should come from the
Spell Package. Before this, players got only the Magic Package's summons (Lost One I–VI, Spirit I–VIII, Wood
Elemental: Kata's injection script put them in the trader and loot lists), and of the Spell Package's summons only EGO's
four Ghostly ones (Horse, Spider, Vatyr, War Horse) were distributed. The rest had no source. Neither pack's Lost One or
Spirit summons is EGO-balanced; the Ghostly ones are.

- **Magic Package summons out:** all 32 summon injections commented out (`;ZP-REMOVE`) in Kata Fixes' script,
  including Ancestor and Wood Elemental, which have no Spell Package version (curator: remove both). New games only.
- **Spell Package summons in** (`tools/18-kata-summons.py`, runs after 17): Lost One I–VI and Spirit III–IX, sold the
  way EGO sells the Ghostly ones: EGO's **Forbidden** trader lists (Sister Envy, the four Shrouded Mages, the Riverville
  wild mage; Entropy is forbidden magic) and the loot lists, by tier: Novice/Apprentice → A, Adept → B, Expert → C,
  Master → D (EGO's own split). Forbidden A–C entries at level 1, D at 15, loot at 1 (Lost One III and Spirit III at 5 since
  2027-01-01, below). Magic Patches now **owns** the four
  `_00E_FS_Forbidden_TraderSpellBooks_A–D` lists (EGO's Kata patch's records + these entries).
- **Spirit summons Psionics → Entropy**, as EGO did for the Ghostly ones: half-cost perk Illusion tier → Conjuration
  tier, effect `MagicSkill` and school keyword (`1076F2` → `1076F4`), tome mesh. Each Spirit effect is used by its own
  spell only.
- **Names follow the tomes:** Kata's spells were numbered differently from their tomes (two "Lost One (Rank II)"s).
  Lost One I Warrior, II Archer, III Mage, IV Knight, V Lich, VI Grotesque; Spirit III Pus Beetle, IV Leopard,
  **V Lion** (its tome said IV, like Leopard's; renamed too), VI Troll, VIII Mammoth, IX Colossus. Spirit I, II, VII are
  EGO's Ghostly Horse, Spider and Vatyr, named as EGO has them.
- **Summon Demon I–V stays out** (curator).
- **Costs on EGO's summon ladder** (curator, same day). Kata's own ran 75–230 (Lost One I at Novice was 75). EGO's and
  Enderal's own summons by tier: Apprentice ~70 (Ghostly Horse 65, Ghostly Spider 70, Ghostly Wolf 70, Ancestor 84),
  Adept ~110–120 (Ghostly Black Bear 110, Panda 112, Elementals I 118–131), Expert ~165–190 (Elemental Wolf 150, Ghostly
  Vatyr 185, Oorbaya I 190), Master ~260 (Oorbaya II); no native Novice summon. Climbing by rank within a tier:

  | Spell | Tier | Kata | Now |
  |---|---|---:|---:|
  | Lost One I Warrior / II Archer | Novice | 75 / 75 | **40 / 45** |
  | Lost One III Mage | Apprentice | 88 | **75** |
  | Lost One IV Knight | Adept | 110 | **115** |
  | Lost One V Lich | Expert | 180 | **175** |
  | Lost One VI Grotesque | Master | 230 | **260** |
  | Spirit III Pus Beetle | Apprentice | 79 | **75** |
  | Spirit IV Leopard / V Lion | Adept | 96 / 106 | **110 / 120** |
  | Spirit VI Troll | Expert | 118 | **165** |
  | Spirit VIII Mammoth / IX Colossus | Master | 168 / 210 | **240 / 270** |

  EGO's Ghostly summons (Spirit I, II, VII, War Horse) unchanged. Durations stay Kata's 180 s (EGO's and Enderal's
  summons last 80–100 s).

Every source record is the current load-order winner (EGO's Kata patch's copy, else the Spell Package's). Not tested
in game.

### Summon tiers and the camp chest (2027-01-01)

Report: a "Master" Summon Lost One (Rank III) tome in the starting chest at Jespar's camp. Two causes:

- **Shown as Master:** Kata's six Lost One effects (`002E65`–`002E6A`) all have `MinimumSkillLevel` 100, which is where
  the game reads the tier from. Step 18 now overrides them with their real tier: 0 / 0 / 25 / 50 / 75 / 100. Same fault
  and fix on Spirit III–VI (25 / 50 / 50 / 75); VIII and IX really are Master. EGO's Kata patch already
  corrects Spirit I, II and VII.
- **In the chest:** Juno's chest rolls `01E_RucksackLoot 09059C` four times → `_00E_SpellBooksLootA 13798C` → our level 1
  entry for the tome (about 1 in 600 per new game). The entry is now level 5, like the Apprentice Apocalypse sublists,
  and so is Spirit III (Pus Beetle, also Apprentice). The Forbidden trader list keeps both at 1.

**Step 18 cannot be rerun alone in place:** it stops on loot lists that already have its tomes, and it would undo later
steps (tome prices, merchants). These records came from running it on a scratch copy with its loot entries taken
out. Labels confirmed in game 2027-01-01.

## Healing Aura and Stable Spellwork vs food and potions (2026-12-06)

Two player reports (GreaseLord, 2026-11-17, still happening 2026-11-20):

**1. Healing Aura healed ~100% of Health a second after eating.** EGO's Healing Aura (`XionHealAura 0008A2`, Rank II
`XionHealAura2 0008A5`) is a PeakValueModifier on `HealRate`, +100 / +150. Base Enderal's player ability
`_00E_Game_AbHealRateDamageFull 01DA25` takes `HealRateMult` down by 99, to 1%. So the aura alone gives
100 × 1% = 1% of max Health a second, as its text says. Enderal Food & Harvest builds food the other way round: the
Pretzel `0B360E` gives `HealRate` +1 and `HealRateMult` +100 for 180 s, and 19 more foods give up to +200. Eat one with
the aura up and the multiplier is 101%: (100 + 1) × 101% ≈ 100% of max Health a second. EGO's own foods (`HealRate`
+70 to +160) multiplied by Food & Harvest's `HealRateMult` blow up the same way. Those are not changed here.

`tools/25-healing-aura-and-stable-spellwork.py` writes both MGEFs: EGO's records verbatim, archetype turned `Script`
with `ZMP_HealingAuraScript` (`Scripts/source`). Once a second, while the caster is out of combat, it restores
magnitude / 100 % of max Health (SKSE `GetActorValueMax`), capped at what is missing. The magnitude is 100 or 150, so
1% or 1.5%. `fCombatHealthRegenRateMult` is 0 in this list, so the old aura did nothing in combat either. Food's own
regen now adds on top instead of multiplying the aura. Restoration magnitude perks still scale it, as they scaled the
old `HealRate`.

**2. Stable Spellwork lengthened potions and food.** A water bottle's 1 Stamina over 20 s ran for 40 s. EGO's perk
`XionSpellIncreasedDuration 0083E8` (Ranks I–III: ×1.4 / ×1.7 / ×2 `ModSpellDuration`) filters its spell tab only
by damage keywords, and the entry point also runs for ingestibles. The same tool adds five spell-tab conditions to
each of its three entries: `EPMagic_SpellHasKeyword` `VendorItemPotion 08CDEC` / `VendorItemFood 08CDEA` /
`VendorItemFoodRaw 0A0E56` / `VendorItemPoison 08CDED` / `VendorItemIngredient 08CDEB` == 0.

- **Engine check (SkyrimSE.exe 1.7.104):** `EPMagic_SpellHasKeyword`'s condition function (`0x14033EC60`) calls the
  item's `BGSKeywordForm::HasKeyword` (vtable +0x20). That is `0x140151AA0` for `SpellItem`, `AlchemyItem` and
  `IngredientItem` alike, and it checks the item's own keywords (`0x1401D89E0`) before its effects' keywords. So an
  ALCH's vendor keyword counts.
- Of the 418 winning ALCH, only FS's werewolf Chymicums / Wolf Blood and Immersive Interactions' Training carry none
  of these keywords, so they keep the bonus.

EGO wins all three records in Ultra (master-aware scan, 2026-12-06). The step writes only those three files.

**Magic Patches now ships a script.** The manifest has `scripts`, and the live copy is in Patch Collection's
`Scripts/`.

Verified so far:
- The plugin builds clean and round-trips.
- The new plugin differs from the previous live copy only by these three records (both serialized and compared).
- Deployed to Patch Collection; the previous copy is in `E:/Zenderal-backups/2026-12-06-magic-patches`.

**Unverified in game.**

## Ritual of the Damned's text (2026-12-06)

Player report (evLRise, 2026-11-17): the tome's spell promises −80% cost for Entropy spells; what it gives is +2
summons.

`KataPUMB_SpellPackage.esp`'s Ritual of the Damned (`Kata_Spell_CowlOfDeath 00717D`, tome `00717E`) has one effect,
the cloak `Kata_CowlOfDeath_Cast 007179`. Its description is what the spell menu shows, and it still reads like the
Cowl of Death it was copied from ("all Entropy spells cost 80% less, last 50% more and are 10% stronger"). What the
spell actually does is the ability `Kata_AB_CowlOfDeath 007178`:
- Health −50 and Stamina −50 (`00717B`/`00717C`).
- The perk `Kata_RitualOfTheDamnedPerk 007E9A` ("Erodan's Recital"): `ModCommandedActorLimit` +2 for summon and
  raise-dead spells.

`00717B`'s own text says the same, and nothing in the pack lowers Entropy costs. So the bug is the text, not the
effect.

`tools/26-ritual-of-the-damned.py` writes `007179`: Kata's record verbatim with the description replaced. It now
reads: lose 50 Health and 50 Stamina, have 2 more summoned or raised minions, recast to remove. Only Kata defines it.
Kata's other pack (`KataPUMBSpellPack.esp`) has its own Ritual of the Damned (+1 summon, its text is right); that one
is untouched.

Deployed to Patch Collection together with the section above. **Unverified in game.**

## Ritual of the Damned could not be switched off (2026-12-29)

Player report (Discord): 422 Mana, menu cost 197, and the recast that should end the ritual fails with "not enough
Mana". Started after taking Sinistrope memories.

- `Kata_Spell_CowlOfDeath 00717D` is two-handed (`BothHands`) but has no `NoDualCastModification` flag. Sinistrope's
  Practiced Ritualist `069D22` (`CanDualCastSpell` for Entropy and Psionics) therefore makes every cast a dual cast.
- A dual cast costs `fMagicDualCastingCostMult` times as much, 2.3 under EGO: 197 x 2.3 = **453**. The menu shows the
  single-cast cost. The first cast worked because the memory was not learned yet (inferred from the report).
- SkyrimSE.exe 1.7.104: the two-handed cast start (`0x1406D6A23`) calls the spell's flag getter (vtable +0x2F8, bit 23)
  and only sets the dual-casting state when it is clear; the Mana check (`0x1405CA304`) and the Mana payment
  (`0x1405BFF38`) multiply the cost whenever that state is set. So the flag removes the extra cost. **[verified]**

`tools/26` now also writes `00717D`: Kata's record plus the flag. Only Kata defines it. No new game is needed.
Builds and round-trips; **unverified in game.**

**The same gap in ten more spells (same day).** `tools/31-two-handed-no-dual-cast.py` adds the flag to every other
taught two-handed spell that lacked it. No cost, duration or strength changes; they just can't be dual cast any more.

| Spell | Record | Cost | Written as |
|---|---|---|---|
| Ritual of the damned (Kata's other one, +1 summon) | `003B14:KataPUMBSpellPack.esp` | 150 | Kata's record + flag |
| Soul Cloak (Rank II) | `003B1B:KataPUMBSpellPack.esp` | 180 | Kata's record + flag |
| Recital of Erodan | `002238:KataPUMB_SpellPackage.esp` | 100 | Kata's record + flag |
| Summon Ghostly War Horse | `00081A:EGO - KataPUMB Spell Package.esp` | 170 | EGO patch's record + flag |
| Summon Ghostly Horse / Spider / Vatyr | `002E84` / `002E86` / `002E90:KataPUMBSpellPack.esp` | 65 / 70 / 185 | EGO patch's record + flag |
| Deep Storage (Spectral Chest IV) | `003907:Apocalypse - Magic of Skyrim.esp` | 500 | flag on step `16`'s record |
| Acceleration Rune | `124EC9:Apocalypse - Magic of Skyrim.esp` | 215 | flag on step `02`'s record |
| Conjure Leviathan | `22E328:Triumvirate - Mage Archetypes.esp` | 111 | flag on step `06`'s record |

Mark and Return (`03C5F5`, `03C5F6`) lack the flag too but need nothing: EGO's effects have no magic school, and the
dual-cast memories only cover schools. **Unverified in game.**

## Apocalypse 2.1.0, Triumvirate 2.0.1 and the installed list (2026-12-28)

- **Charge times.** `ManualCostCalc` also stops the engine working out a spell's charge time, so every spell repriced here
  whose charge time was automatic cast instantly. Upstream now writes the times (33 Apocalypse, 24 Triumvirate spells);
  55 of our overrides lacked them. Rebuilt on the new versions, every override has upstream's charge time (checked).
- **Tiers.** Apocalypse 10.4.1 moved Mystic Wind, Spell Twine and Conjure Entropic Mentor to another half-cost perk. Our
  costs already came from the effects' skill level, so 37, 55 and 155 stay. Mystic Wind is now an unranked Apprentice
  spell and leaves Sunwright's list; Kurro always stocks it.
- **Resistance depletion imported.** The installed Patch Collection's Magic Patches held 36 record files this repo
  lacked: 8 effects `000800`–`000807`, quest `000808`, 27 overrides, and `ZMP_ResistDepletionScript.pex`. They were
  serialized from the installed plugin and added unchanged. No generator or `.psc` came with them.
- **Renumbered.** The merchant lists had used `0x800`–`0x809` on this branch only, never in a release. They moved to
  `0x810`–`0x819`. Older sections of this doc quote the old IDs.
- **Sunwright's lists** went to [MasterTomesPatch](MasterTomesPatch.md), with `tools/15` as its `tools/01`.
- **Triumvirate's 45 tier lists** still have ChanceNone 100% in 2.0.1. Every merchant hook that used them is flattened
  here, so none is reachable and the Triumvirate Tome Fix hotfix can go.

## Tome prices (2026-12-28)

Curator: Zenderal pays far better than Enderal, so Master tomes should be expensive and Expert tomes should cost what
Master tomes did. Approved values: Adept 200, Expert 370, Master 1,200.

**Why these numbers.** Pathless Hand jobs pay about 110 at first and 280 at top rank with no daily limit; the bounty
boards hold 8,080 in total; the Learning Books for a skill's last 25 points cost 14,000 at Rhetoric 50 (25 × 200 × 2.8).
A Master tome cost about 1,050, or four top-rank jobs. It now averages 3,519 (12–13 jobs), so five of them cost about as
much as those books.

**Rule** (`tools/27`, which reads the live list and writes `tome-prices.json`): tier value × √(Magicka cost ÷ median of
the tier and cast type), clamped to 80–130%, rounded to 25. `tools/28` writes the overrides (the winning record, only
`Value` changed), `tools/29` the [readable list](../magic/tome-prices.md).

| Tier | Tomes | Average value | At Rhetoric 50 |
|---|---|---|---|
| Adept | 137 | 143 → 201 | 562 |
| Expert | 153 | 234 → 376 | 1,052 |
| Master | 124 | 363 → 1,257 | 3,519 |

- **Left alone:** Aero, Kitty's packs, Supernova and Shatterveil (own injector quests, priced by their authors);
  Ghostlight (tomes are crafted); Kata's retired copies (only in form lists that EGO's Kata patch empties); Mystical
  tomes (value 1,000, not taught by a normal tome).
- **New master:** `xxOpenSpells.esp` (Ondusi's Key).
- **Found by the scan:** SureAI's Death Storm `1379E6`, which EGO retired, is still in Legendary Enemies' level 40
  reward list. It is priced, not removed.
- **Checked:** all 414 tomes equal the live winner except for the value, no plugin after this one touches them, and the
  rest of the plugin is unchanged. Installed 2026-12-28; the curator booted the game with it and the prices look good
  (2026-12-29).

## Triumvirate tomes off sale for now (2026-12-29)

Curator: some Triumvirate spells are moving into Prophecy's perk tree, and which ones is not settled. Until it is, no
merchant sells any of them. `tools/30-hold-triumvirate-tomes.py` runs last and takes 58 entries (52 tomes) out of ten
finished lists: Torius' hook 22, Aurora's 9 + 2, Sister Envy's 7 + 4, Tarhutie's 4, Gabrielle's 3, and in Master Tomes
Patch Sunwright's 2 + 3 and Isra's 2.

- **Left alone:** the 20 staves on those hooks (they teach nothing), the Psionics stash in the Sun Temple's vault
  `4C0D60`, the Myths and Legends reward chest `14BECE` (Prophecy's), and the tome prices.
- `exclusive-tomes.json` still names the Master tomes, so they stay out of trader lists and Legendary Enemies' drops.
- **To bring them back:** take the spells Prophecy grants out of the tables in `19`–`24` and Master Tomes Patch `01`, then
  rerun `19`–`24` and Master Tomes Patch `01` and `02` in the usual order without `30`. Delete `30` when nothing is held.
- **Checked:** in the installed list with the two new builds swapped in, no merchant chest reaches a Triumvirate tome.
  Both plugins differ from the installed ones by those removed entries only. Not tested in game.

## Enemy frost drains a quarter of the Stamina (2026-12-08)

Curator: "in general turn down the amount of stamina enemies drain from you with frost by 75%" - "its so aggressive at
the moment, 1 frost spell just renders you useless".

Every frost damage effect in the list is a `DualValueModifier` on Health with Stamina as its second actor value;
`SecondActorValueWeight` says how much Stamina goes per point of Health (1 on most, 2 on the wisps' bite, the Ice
Elemental's fist and the trap Ice Storm, 1.3 on MQ07a's battlemage). The survey (`arch-docs/magic/data`, dataset of
2026-12-08) found 95 winning frost effects with a Stamina second value behind 166 spells; which spells enemies actually
get was read from the NPC records and leveled spell lists of Skyrim.esm, FS, EGO, Kata and Apocalypse
(`reference/`). That split the work three ways, all in `tools/32-enemy-frost-stamina.py`:

- **13 enemy-side effects, weight ×0.25** (the winner's record, nothing else changed): Skyrim's `FrostDamageConcAimed
  013CAA` / `FrostDamageFFAimed 01CEA2` / `FrostDamageFFAimedArea 01CEA3` (every `NPCFrostbite*`, `NPCIceSpike*`,
  `NPCIceStorm*` and FS `_xxE_Spell*_NPC` spell, the wisps' breath and storm), `WispFrostConcShortRange 0F117F`,
  `WispIceVolleyEffect 0EFC60`, `crAtronachFrostDamageFFContact 078C11` (the Ice Elemental's fist), the trap
  `TrapFrostDamageConcAimed 101930` / `TrapFrostDamageFFAimedArea 10192E`, MQ07a's `_00E_MQ07a_MageFrostME 10A6F4` /
  `_00E_MQ07a_MageFrostStorm 10A6F8`; FS's `BarrierFrostConcAimed0 0101A2` (the NPC Wall of Frost); EGO's
  `crFrostDamageConcAimedElemental 001DCE` (the Ice Elemental's cloak) and `crWispMelee 001F4D`.
- **The player keeps full drain on the three shared effects.** `013CAA`/`01CEA2`/`01CEA3` are also the player's
  `_01E_Frostbite`, `_01E_Eispfeil` and the Chaos Rune talent's (`_00E_A2_ChaosruneExplosionSP 0EEE75`), plus the Ice
  Spike scroll `01E_RolleEispfeil 01D18D` and the frost staff enchantments (`StaffEnchFrostbite 029B5B`,
  `StaffEnchIceSpike 04DED7`, `StaffEnchIceSpike40 001CF1:EGO`, `StaffEnchIceStorm 029B5A`, `StaffEnchIceStorm2
  001F47:EGO`). Each effect gets a verbatim full-weight copy (`ZMP_*_Player`, **`0x800`–`0x802`**, this plugin's first
  new records) and those nine records (EGO's winners, the Chaos Rune Skyrim's) are re-pointed at it. A frost staff in an
  enemy's hand keeps the full drain.
- **Five player-rank spells NPCs also cast are gated by caster.** `_10E_Eispfeil`, `_32E_Frostbite`, `_34E_Frostwind`,
  `_38E_Eispfeil` and `_28E_SpellWallOfFrost` sit on eight NPC records (MQ07a's battlemage, MQ12b's harbor arcanist,
  MQ16's Echo boss, Bentelor, Sabat Dunkelhand, Kata's summonable lich) and EGO's `XionElementalSpell_30` /
  `_50none` lists (every level-30 elemental mage gets the Wall of Frost). The same record serves both sides, so each
  override carries its damage effect twice: the original with `GetIsID Player 000007 == 1` run on **Target** (in a
  spell's effect conditions Target is the caster - the Prophecy gun hit spell's gates proved it) and a `HideInUI` copy at
  ×0.25 (`ZMP_*_NPC`, **`0x803`–`0x807`**) with `== 0`. A follower or summon casting the player's own rank would get the
  reduced drain; none in the list does.

Left alone, deliberately: Apocalypse's `_NPC` frost spells (no NPC record or leveled list in the load order hands them
out - Apocalypse's distribution is dead in Enderal, as `porting-from-skyrim.md` warns); Kata's frost spells (no NPC
carries one); the frost **hazards** (`HazardFrostDamageFFContact 03E07B` serves the player's Wall of Frost and Diamond
Wall as much as an enemy's); **weapon enchantments** (`EnchFrostDamageFFContact 04605B` at weight 2 is every frost
weapon's, the player's included - a follow-up if enemy frost blades turn out to be the complaint); the trap Ice Spike
`TrapFrostDamageFFAimed 10192F` (shared with the Owl Bow's ice rain); the dragon frost breath `0549B4` (no NPC in the
scanned plugins carries it; Prophecy's Centurion does); and every player-only effect (Frostbite/Ice Spike/Frostwind
ranks II+, runes, cloaks, the Theriantrophist claws, the Druid affinity).

The generator reads the winners from `reference/` and writes only files no other step writes (`MagicEffects/`,
`Spells/`, `Scrolls/`, `ObjectEffects/`), so it is independent of the other steps' order; it asserts exactly one
weight line per record (the reference YAML is CRLF: `$` alone never matches, `?$` does), that every effect its
spells name exists, and refuses to overwrite a file it did not write. Round-tripped through Spriggit (conditions, flags
and weights read back as written). Deployed to Patch Collection. **Unverified in game** - the check is an Ice Elemental
or a Frostbite mage against a full Stamina bar, and the player's own Frostbite still emptying an enemy's.

## Spells wear the player's resistance down (2026-12-08)

Curator: "make it so resistances deplete but a small percentage per hit from said element / magic ... if you have 75%
fire resistance and you get hit by a firebolt, your resistance is dropped to 70, let it drop in 5% for single cast
spells. for channeled spells have it drop by 1% per second they hit you." Same day as Prophecy's crit cap (Rage DLL
1.19.0, 75%).

**The player only.** Quest `ZMP_ResistDepletion` **`0x808`** (start-game enabled, so it starts on an existing save) has a
player alias running `ZMP_ResistDepletionScript`, generated and compiled by `tools/33-resist-depletion.py` (which asserts
the `.pex` holds this script's strings). Papyrus, no DLL. Its `OnMagicEffectApply` reads, for every effect landing on
the player:

- **the effect's own resistance** (SKSE `MagicEffect.GetResistance`): `FireResist`, `FrostResist`, `ElectricResist` or
  `MagicResist` is worn down; poison and disease are left alone. A fire spell wears fire resistance only, not magic
  resistance as well.
- **hostile or detrimental only, never the player's own effects** (`akCaster == PlayerRef`), never constant effects.
- **not contact delivery.** Enchanted weapons, creature claws and bites (the atronachs', wisps', Ice Wraiths' and
  gargoyles' attack spells) and ground hazards (walls of fire/frost/shock, Kitty's and Dark Hierophant's storm fields,
  oil traps) all use contact delivery; the magic dataset of 2026-12-08 shows them sharing it, and nothing at runtime
  tells them apart without a hand-kept list. So standing in fire does not wear resistance; casting a wall of fire at the
  player does (the wall spells are concentration, aimed).
- **fire-and-forget = 5 points a cast.** One caster's effects of one element landing within 0.3 s are one cast (a
  Frostbite's damage and its slow both carry `FrostResist`). The same effect from the same caster landing again within
  1.25 s is not a new cast but a channel tick (multi-projectile volleys, re-applying effects).
- **concentration = 1 point a second of contact**, counted from the time between contacts (gaps over 1.5 s start a new
  channel), so two effects of one spell or two channellers never charge twice. The 1 s tick also checks
  `HasMagicEffect` on the channel's effect, in case the engine sends no further apply events while a beam holds.
- **counted from the resistance as it works**: above `fPlayerMaxResistance` (85, no plugin changes it) counts as 85, so
  a player at 120 goes to 80 on the first cast, not 115. Never below 0 (only what the player has is worn down).
- **it comes back** 6 s after the last hit of that element, 2 points a second (`RecoverDelay` / `RecoverRate`, both
  `AutoReadOnly`, so a change reaches existing saves). Depletion is `ModActorValue` (the permanent modifier: certain to
  apply to every actor value), and the script gives back exactly what it took (`Taken[]`), so gear changes in between
  are kept. After a load every element waits 6 s, then recovers (real time restarts at 0 each launch).

Interplay: EGO's frost slow (below) is conditioned on `FrostResist < 50`, so a frost resistance worn under 50 brings the
slow back.

Logs `[ZMP resist] FireResist 75.0 -> 70.0 (cast)` / `(channel)` and `... back in full` to the Papyrus log. Deployed to
Patch Collection (plugin + `ZMP_ResistDepletionScript.pex`). **Unverified in game**: check that a Firebolt takes fire
resistance 75 -> 70 (`player.getav fireresist`), a Frostbite channel about 1 a second, and that it returns 6 s later.
Open if the curator wants it: NPCs too (an SPID ability), hazards as a channel.

### The frost slow already stops at 50% (finding, 2026-12-08)

Asked at the same time: "remove the slow from Frost spells IF the player has over 60% frost resistance". The slow is
Skyrim's `FrostSlowConcAimed 0B729D`, `FrostSlowFFAimed 0B729F` and `FrostSlowFFContact 0B72A0` (script effects running
SureAI's `FrostSlowFix`, which halves SpeedMult; ~160 spells, scrolls, staffs and frost weapon enchantments), won by EGO
in the list. **EGO's records already carry `GetActorValue FrostResist < 50` and `GetActorValue MagicResist < 50`** (plus
`XionImmuneSlow` and the dragon/dwarven/undead/ghost keywords), for every actor: at 50% frost or magic resistance
nobody is slowed. A 60% rule for the player would make the slow apply between 50 and 60, so nothing was changed.
**Curator's decision (2026-12-08): keep EGO's 50%.** No Zenderal plugin overrides these three records.

## Psionics on undead: Apocalypse's perk twins point at Enderal's perk (2026-12-09)

Tester report: Harrowing Dirge does nothing to undead, even with the perk that makes Psionic spells affect undead.

Apocalypse ships each Illusion spell that refuses undead, Daedra and automatons as a **pair** of effects on the spell.
Harrowing Dirge (`0C74EA`) = `WB_Ill_PassthroughDmg5_Effect_HarrowingDirge 0C74E6` (conditions `IsUndead == 0` and
`HasKeyword` ActorTypeUndead/Daedra/Dwarven/Ghost `== 0`) + its `_Perk` twin `0C74E9`, which lands on exactly those
creatures (OR'd keywords + `IsUndead == 1`) when the **caster** has `HasPerk 059B76:Skyrim.esm` (Run On Target): vanilla
Skyrim's Master of the Mind. **Enderal's Skyrim.esm has no record `059B76`** (in our references only Ordinator's
`ORD_Ill60_MasterOfTheMind…`, which cannot be installed), so the twin never landed.

Enderal's rule is `_00E_Class_Sinistrope_P08_C_Abyss 069E5D:Skyrim.esm` (EGO: "Psionikzauber wirken nun auch auf Untote,
Elementarwesen und mechanische Kreaturen"; base Enderal's Illusionist), and Enderal's own effects gate on it the same
way, `HasPerk 069E5D` Run On Target (29 FS effects, e.g. `_00E_FS_Dreameater_ExtraDamage_ME_Illusionist 02F3D7`; EGO
repoints vanilla's `PerkMasterMind*` effects at it too).

`tools/34-psionic-undead-perk.py` overrides the eight effects that name `059B76`, each the live winner verbatim with
only the perk swapped to `069E5D`: Apocalypse's seven twins (Compelling Whispers `05865D`, Enslave the Weak `0791A0`,
Shared Trauma `0CD2D9`, Empathic Agony `0321BF`, Harrowing Dirge `0C74E9`, Scream of Pain `0321C0`, Mind Vision
`042189`) and Triumvirate's Traitorous Shadow `3727BE` (its automaton gate). It asserts that these are every `059B76`
use in the two plugins and that each has one Run On Target perk condition.

**Read from the live winners, not the old references:** the plugins that win in MO2 are the same-named rebuilds in
*Zenderal - Apocalypse NAVI Fix* and *Zenderal - Triumvirate Tome Fix*, serialized 2026-12-09 into
`reference/mods/Zenderal - Apocalypse NAVI Fix` and `reference/mods/Zenderal - Triumvirate Tome Fix`. They differ from
`reference/mods/Apocalypse - Magic of Skyrim` / `Triumvirate` (an Update.esm keyword in four twins; Triumvirate's
Dawnguard condition dropped). No other plugin overrides these eight (magic dataset provenance 2026-12-08; no other
`src/` plugin carries them). Independent of the other steps' order (writes only these eight `MagicEffects/` files).

Built, round-tripped (the new build = the deployed copy plus exactly these eight records) and deployed to Patch
Collection; previous copy in `E:/Zenderal-backups/2026-12-09-magic-patches-psionic`. **Unverified in game**: with the
Sinistrope Abyss talent, Harrowing Dirge must curse a Lost One (its hit shader) and a cursed undead's death must hurt
the other cursed ones.

The Blessing of Life stagger in the same report was not a magic record: see
[`ChocolatePoiseFortifyFix`](ChocolatePoiseFortifyFix.md).

## Local work merged onto the 1.0 magic branch (2026-12-29)

The three sections above come from the curator's checkout and were never pushed. Their steps are renumbered because the
branch already used 16-18: enemy frost Stamina is `tools/32`, resistance depletion `tools/33`, the Psionic undead perk
`tools/34`. All three write only their own files, so they run at any point in the order.

- **30 weapon enchantments restored.** Commit `1bff9dcb` deleted every `08` override from `ObjectEffects/` and kept only
  the five frost staff enchantments of step `32`. The commit message does not mention it and the installed plugin has
  all 35, so it is treated as an accident. The 30 files are the curator's, identical to the installed plugin's records.
- **Psionic undead perk rebuilt on the new versions.** `34` now reads `reference/mods/Apocalypse` (Apocalypse - Enderal
  Patch 2.1.0 without the NAVI) and `reference/mods/Triumvirate` (Enderal Conversion 2.0.1). 2.1.0 changed one of the
  eight: Empathic Agony's twin has 0.4 where 1.2.0 had 0.75.
- **Frost and resistance records unchanged.** The records imported on 2026-12-28 are the installed plugin's, so `32`
  and `33` were not rerun. Rerunning `32` rewrites its files with the Chinese and Korean strings the import dropped.
- **Checked:** every record file of the installed plugin (9 December) is in this build.

## Buff spells cost Arcane Fever (2026-12-29)

Decided by WhisperDealer: all schools, a flat charge per line, Healing Aura at 5. The spells, prices, reasons and what stays free are in
[`buff-fever-proposal.md`](../magic/buff-fever-proposal.md). `tools/35-buff-fever.py` writes the 53 spells: the winning
record plus the fever effect as its last effects. This reverses step `07`'s "fortifies stay free" for these spells;
Triumvirate's buffs are still free until its tomes are back on sale.

**Depth of Concentration raises fever unless the spell compensates.** `069CFE` / `085638` multiply every magnitude of a
spell with a `MagicSchoolRestoration` or `MagicSchoolAlteration` effect by 1.14 / 1.26. EGO's three fever entries on Flash
Heal (1.5, 1.3158, 1.1904, by perk) divide that back out, so the charge stays 1.5. They are not a discount. 42 of the 53 need
that block and have it; the other 11 have no such keyword and carry the plain effect.

Checked: the built plugin round-trips, and its 53 records equal the live winners (Ultra, extracted the same day) in name,
cost and every effect except the fever. No other Zenderal plugin carries them. **Not tested in game.**
