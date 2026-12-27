# ScarlettNightHoodFix → `Zenderal - Scarlett Night Hood Fix.esp`

## Current summary

> The former `CLAUDE.md` allocations row, moved here verbatim on 2026-12-27. Keep it current: it is the
> short version of this doc.

- **Ships:** `Zenderal - Scarlett Night Hood Fix.esp`
- **Block:** none

The Eye of the Scarlett Night `0E1F17` showed as Skyrim's Ancient Shrouded Cowl (evLRise 2026-11-29): Beard Mask Fix (a Skyrim plugin) overrides that vanilla FormID with Skyrim's whole cowl (Fortify Marksman `0BE00D`, no set script). **Owns** `0E1F17`: Enderal 2.1's record + BMF's slot 44 flag `0x4000`; Unresolved References Cleanup's copy dropped. Does not master BMF: **place after `BeardMaskFix.esp`**. In Patch Collection; not ticked yet. Generated. Unverified in game

- **Status:** built 2026-11-29, Spriggit round trip identical. **Unverified in game.**
- **Shape:** patch, ESL, HEDR 1.7, no new records. One ARMO override.
- **Masters:** Skyrim.esm, Update.esm, Enderal - Forgotten Stories.esm. It does **not** master `BeardMaskFix.esp`
  (the fix must still work if Beard Mask Fix leaves the list), so it has to be placed after `BeardMaskFix.esp` by hand.
- **Ships in:** `Zenderal - Patch Collection` (deployed 2026-11-29). **Not ticked yet**: MO2 was open. Tick it in Ultra
  and Ultra - Co-op (testing) directly after `BeardMaskFix.esp`.
- **Generated:** `tools/01-build-scarlett-night-hood-fix.py` from `reference/base-2.1.4.4`. Rerun after an Enderal update.

## The report

evLRise, 2026-11-29: the Eye of the Scarlett Night (the hood of the Set of the Scarlett Night) "doesn't exist in game".
`help` finds the set's other pieces; `0E1F17` shows as **Ancient Shrouded Cowl**, with an enchantment worth 23% bow
damage.

## Cause

`0E1F17` is Enderal's `_30E_LSet_ScarlettNightsHood` and vanilla Skyrim's `DBArmorHelmetSP` (the Dark Brotherhood's
Ancient Shrouded Cowl). **Beard Mask Fix** (`BeardMaskFix.esp`, MO2 mod *Beard Mask Fix - Beards Use Slot 44 SKSE
Plugin*) is a Skyrim plugin: to give the Dark Brotherhood cowls the beard slot 44 it overrides them with Skyrim's whole
records. In Enderal that replaced the hood:

| Field | Enderal 2.1 | Beard Mask Fix |
|---|---|---|
| Name | (Set of the Scarlett Night) Eye of the Scarlett Night | Ancient Shrouded Cowl |
| Enchantment | `01EB41` (the set hood's) | `0BE00D` EnchArmorFortifyMarksman05 |
| Script | `_00E_ArmorSetScript` (set bonus) | none |
| Value / weight / armor | 1250 / 0.5 / 13.5 | 150 / 1 / 15 |

So the hood was sold under the cowl's name, counted for no set bonus, and carried a vanilla bow enchantment. Its other
records are harmless here: four of the five ARMO/ARMA it touches are Skyrim cowls nothing in Enderal uses; the hood's
addon `DBArmorHelmetAA 0D2840` keeps BMF's change.

**Unresolved References Cleanup** (loads last) had copied BMF's cowl record, so it would have won over this fix; its
`0E1F17` was dropped (see [`UnresolvedRefsCleanup`](UnresolvedRefsCleanup.md)).

## Fix

Enderal 2.1's record verbatim plus BMF's one deliberate change, first-person flag `0x4000` (slot 44), so a beard still
hides under the hood as Beard Mask Fix intends. The name is written English-only (our plugin is not Localized; that is
what Spriggit writes back). Every FormKey it names resolves in 2.1 (set list `046E09`, set global `01EB45`, bonuses
list `01EB46`, `ArmorSetListener 0493BF`). Same FormID, so hoods already in saves change with it.
