# Arcane Fever on buff spells

> **Accepted and built 2026-12-29** (Magic Patches step `35`), not tested in game. Values are the winning records of the installed list (profile Ultra, extracted
> 2026-12-29). A tome counts as obtainable when a merchant, chest, NPC or leveled list they use holds it; tomes placed in
> the world or handed out only by a script were not traced.

## In short

- 53 obtainable buff spells (16 lines) charge Arcane Fever once per cast. The charge is flat across the ranks of a line, as EGO
  does for heals, so a higher rank is a better deal.
- **1.5%** for Blessing of Life, the same as a Flash Heal: Light Magic is the fever discipline in the lore. **1%** for most other
  buffs. **0.5%** for the short, already taxed Empower Magic. **2%** for the two mantras that restore Mana or Stamina, **5%** for Healing Aura.
- Free: buffs on allies, Spell Ward, movement and utility, invisibility, talents, scrolls.

This departs from Enderal, where only healing spells raise fever, and from our own step `07`, which left "fortifies" free on purpose.
The lore supports it for Light Magic (*Encyclopedia Arcana*: buffs need unbroken concentration, and Light Magic raises the Fever).
It is weaker for Mentalism, which [`magic-schools.md`](../enderal/magic-schools.md) calls safe, so Mentalism pays less.

## What fever costs today

| Source | Fever |
|---|---|
| Flash Heal, any rank | 1.5 |
| Boon, any rank | 0.25 a second |
| Second Breath (heals an ally) | 1 |
| Apocalypse and Triumvirate heals | 1.5 to 10 |
| Health, Mana and Stamina potions | 2 to 6, by quality |
| Ambrosia | −15, about 210 pennies at Rhetoric 50 |

At 40% you lose 25 Health, 10% magic resistance and some regeneration. At 70% you lose another 30 Health and 15%. At 100% you die.
Fever does not fall by itself.

## Buffs that cost fever

Rank values are in rank order.

| Spell | Ranks | School | Effect | Lasts | Mana | Fever |
|---|---|---|---|---|---|---|
| Blessing of Life | 5 | Light Magic | Health +15 / 25 / 40 / 55 / 70 | 240 / 270 / 300 / 330 / 360 s | 67 / 92 / 123 / 160 / 206 | **1.5** |
| Healing Aura | 2 | Light Magic | 1% / 1.5% of max Health a second, out of combat | 300 / 600 s | 85 / 125 | **5** |
| Resistance against Poison | 2 | Light Magic | poison resistance 30 / 50% | 300 s | 66 / 105 | **1** |
| Aegis | 4 | Light Magic | blocks the next 1 / 2 / 3 / 4 hits | 30 / 35 / 40 / 45 s | 50 / 88 / 126 / 164 | **1** |
| Sealed Resolve | 1 | Light Magic | half damage taken once you lose 50% of your Health | 15 s | 68 | **1** |
| Tree Rings | 1 | Light Magic | max Health +150, falling off in 10 layers | 30 s | 81 | **1** |
| Divine Shield | 6 | Mentalism | armor +60 / 75 / 95 / 120 / 145 / 175 | 210 / 240 / 270 / 300 / 330 / 360 s | 55 / 70 / 87 / 107 / 132 / 160 | **1** |
| Protection from Magic | 3 | Mentalism | magic resistance 10 / 17 / 25% | 240 / 300 / 360 s | 80 / 125 / 176 | **1** |
| Fire Shield | 5 | Mentalism | fire resistance 8 / 14 / 20 / 35 / 50% | 240 s | 22 / 38 / 55 / 68 / 168 | **1** |
| Frost Shield | 5 | Mentalism | frost resistance 8 / 14 / 20 / 35 / 50% | 240 s | 22 / 38 / 55 / 68 / 168 | **1** |
| Shock Shield | 5 | Mentalism | shock resistance 8 / 14 / 20 / 35 / 50% | 240 s | 22 / 38 / 55 / 68 / 168 | **1** |
| Stable Spellwork | 3 | Mentalism | other buffs last 40 / 70 / 100% longer | 600 / 900 / 1200 s | 60 / 100 / 145 | **1.5** |
| Empower Magic | 4 | Mentalism | spell damage +10 / 15 / 20 / 25%, spells cost 5 / 10 / 15 / 20% more | 90 s | 35 / 50 / 70 / 95 | **0.5** |
| Battletide | 1 | Mentalism | takes 80 armor from each nearby enemy | 30 s | 121 | **1** |
| Mantras of Concealment, Distraction, Pain (One / Two Handed) | 4 | Psionics | Sneak / Rhetoric / One-Handed / Two-Handed +10 | 300 s | 50 / 35 / 80 / 80 | **1** |
| Mantras of Concentration, Resolve | 2 | Psionics | Mana / Stamina regeneration +5 | 300 s | 180 / 180 | **2** |

**What it adds up to.** Fever for 30 minutes of keeping buffs up without a gap:

| Kept up | Fever | With Stable Spellwork III |
|---|---|---|
| Blessing of Life V + Divine Shield VI | 12.5 | about 8.5 |
| + Protection from Magic III and one element shield | 25 | about 15 |
| + Mantra of Concentration | 37 | about 21 |

So buffing only before fights costs little, and permanent full buffs cost one to two and a half Ambrosia per half hour. Zen Traits'
Mental Expert handling cuts every charge by a third.

## Buffs that stay free

| Spell | Effect | Why |
|---|---|---|
| Spell Ward I–VI | armor and ward +38 to +198, 10–15 s | cast many times a fight; fever would punish using it as meant |
| Elixir I–IV | an ally's Health and Stamina +20 to +60 | for allies |
| Inspiring Aura I–III | allies: Health +10 to +30, 10–20% less damage taken | for allies |
| Entropic Aura I–III | allies deal 15 / 25 / 35% more damage | for allies |
| Consuming Power | a summon deals 75% more damage, then dies | for allies |
| Transcendence | 15 Mana a second for 20 s | already costs 100 max Health |
| Mystic Wind | 5 Mana a second while sprinting, 10 s | tiny |
| Equilibrium I–III | turns Health into Mana | already costs Health |
| Willpower | turns Stamina into Mana | already costs Stamina |
| Ritual of the Damned | +2 summons | already costs 50 Health and 50 Stamina |
| Silvery Barbs | +10% magic resistance each time the target casts | needs an enemy |
| Lamb of Irlanda, Leech Seed, Poisoned Chalice, Life Absorption | Health from an enemy | drains; no heal of this kind pays today |
| Worm Shroud | Light Magic +5% per corpse, up to 10 times | needs corpses |
| Strength of Earth, Longstride | +40% attack damage / +20% speed, held | you hold the cast and pay Mana all along |
| Fins of Kilé, Water Breathing I–III, Waterwalking, Safe Fall, Wind Running, Thundering Hooves | movement | utility |
| Silence I–II, Night Eye, Ghostwalk, Shroudwalk, Shadowbond, Phase Retreat | stealth and invisibility | utility |

King's Heart (+15% to most skills, and a heal) already pays 5.

### Triumvirate, off sale for now

Decide these when Prophecy's perk tree has settled which spells it takes. Suggested: **Spirit of the Oak** (Health +20, 60 s, you and allies) **1**.
Free: Aura of Might (+40% attack damage, held), Aura of Thorns (held), Aid (allies), Shadow Stride (+15% speed), Gather Shadows (up to +50% melee damage in
darkness), Holy Fire, Holy Shock and the two Staves (power attack effects), Spirit of Thornbriar, Nightfall.

### Paid spell packs, left to their authors' balance

Race Against Time (slows time, no stagger), Orbit Ward (absorbs 5 hits), Penance Aura - Shielding (100-point ward), Corrosive Aura (poisoned weapon).

### Not spells from tomes

- **Talents and powers** have cooldowns and stay free: Colossus, Well of Life, Skaraggian Stance, Elemental Fury, Feast, Brute Force, Arcane
  Exploit, Spirit Realm, Dark Arena, Veil Wyrm, War Banner, and Transmute Self (15% or 25% of one resistance, permanent).
- **Scrolls** are used up and cost pennies: Oakflesh (armor +25), Tree Rings, Fins of Kilé, Mystic Wind, Water Breathing.
- Fortify potions are not covered.

### Buffs nobody can get

EGO's patch empties the lists of this Kata pack, so these need no change unless a tome comes back:

| Spell | Ranks | Effect |
|---|---|---|
| Elemental shield: Fire / Frost / Shock I–VI | 18 | 10–100% of one resistance, 60 s |
| Aquamarine / Beryl / Heliodor Body I–V | 15 | armor +20 to +110 and 10–80% less from one weapon type, 240–360 s |
| Quick March I–IV | 4 | movement speed +5 / 10 / 20 / 50%, 60 s |
| Maximize Magic I, IV | 2 | spells 2% / 10% stronger for 10 / 50 less Mana, 60 s |
| Recital of Erodan | 1 | Mana +50, Light Magic +10, two schools 10% cheaper, until recast |

## How it is built

1. Magic Patches step `35` copies the winning record of each spell and appends the fever effect `11A4B6:Skyrim.esm` (duration 1) as
   the last effect. All 53 spells have a fixed Mana cost, so it does not change. No new FormIDs and no new master.
   It runs after `02`, `03`, `11` and `14`, which rewrite the Apocalypse spells.
2. 42 of the 53 need EGO's three-way version. Depth of Concentration multiplies every magnitude in a spell with a Light
   Magic or Mentalism keyword by 1.14 or 1.26, the fever included. EGO's heals divide it back out per perk rank (1.5 / 1.3158 / 1.1904),
   and these must too.
3. The spell's text gains "Worsens your Arcane Fever by X%".

**Side effects to expect**

- Baledor's Recital, Esara's Memory, Spell Sentinel and Lightborn Recital cast stored buffs for no Mana. They should still pay the fever. Spell Sentinel recasts
  every 30 seconds in combat, so Divine Shield in it would cost 2% a minute.
- NPCs and summons pay nothing: the script ignores everyone but the player.
- Builds that want high fever (Corpse Fever, the Eclipse set) get one more way to raise it.

**To check in game:** 0.5 and 1.5 display properly in the spell text and message; the recitals charge fever; Depth of Concentration leaves
the charge unchanged.

## Decisions

1. All schools, or Light Magic only? **All, Mentalism cheaper.** Light Magic only would cover 15 spells and miss armor and magic, fire, frost and shock resistance.
2. Flat per line, or rising with rank? **Flat, like EGO's heals; it does not fall with skill either.**
3. Healing Aura: **5.** It was the one self-heal that paid nothing.

## Records

| Spell | Plugin | FormIDs | Current winner |
|---|---|---|---|
| Blessing of Life | Skyrim.esm | 0F858F, 0F8581, 0F8582, 12E169, 04623D | Enderal SE - Gameplay Overhaul.esp |
| Healing Aura | Enderal SE - Gameplay Overhaul.esp | 0008A3, 0008A4 | Enderal SE - Gameplay Overhaul.esp |
| Resistance against Poison | Enderal SE - Gameplay Overhaul.esp | 0008A8, 0008A9 | Enderal SE - Gameplay Overhaul.esp |
| Aegis | KataPUMBSpellPack.esp | 00D230, 00D237, 00D233, 00D235 | EGO - KataPUMB Spell Package.esp |
| Sealed Resolve | Apocalypse - Magic of Skyrim.esp | 01FCCA | Zenderal - Magic Patches.esp |
| Tree Rings | Apocalypse - Magic of Skyrim.esp | 13DA15 | Zenderal - Magic Patches.esp |
| Divine Shield | Skyrim.esm | 03F74E, 085653, 0F8586, 0F8585, 0F8584, 0F8583 | Enderal SE - Gameplay Overhaul.esp |
| Protection from Magic | Skyrim.esm | 085610, 135737, 135736 | Enderal SE - Gameplay Overhaul.esp |
| Fire Shield | KataPUMB_SpellPackage.esp | 0049E1, 0049E4, 0049E2, 0049E3, 0049E8 | KataPUMB_SpellPackage.esp |
| Frost Shield | KataPUMB_SpellPackage.esp | 0049EA, 0049EC, 0049EE, 0049F0, 0049F2 | KataPUMB_SpellPackage.esp |
| Shock Shield | KataPUMB_SpellPackage.esp | 0049F4, 0049F6, 0049FB, 0049F8, 00570C | KataPUMB_SpellPackage.esp |
| Stable Spellwork | Enderal SE - Gameplay Overhaul.esp | 0083E6, 0083EB, 0083F9 | Enderal SE - Gameplay Overhaul.esp |
| Empower Magic | KataPUMBSpellPack.esp | 002DD4, 002DD6, 002DDA, 002DDC | EGO - KataPUMB Spell Package.esp |
| Battletide | Apocalypse - Magic of Skyrim.esp | 05ECEE | Zenderal - Magic Patches.esp |
| Mantras of Concealment, Distraction, Pain (One / Two Handed) | KataPUMB_SpellPackage.esp | 00B341, 00B340, 00B347, 00B345 | KataPUMB_SpellPackage.esp |
| Mantras of Concentration, Resolve | KataPUMB_SpellPackage.esp | 00B343, 00B349 | KataPUMB_SpellPackage.esp |
