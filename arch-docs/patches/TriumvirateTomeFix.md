# TriumvirateTomeFix

## Current summary

> The former `CLAUDE.md` allocations row, moved here verbatim on 2026-12-27. Keep it current: it is the
> short version of this doc.

- **Ships:** rebuilt Triumvirate `.esp` (hotfix, MO2 mod `Zenderal - Triumvirate Tome Fix`)
- **Block:** none

No merchant sold an Adept/Expert/Master Triumvirate tome (player report 2026-11-20, Undercity Shrouded Mage): the conversion dropped the skill `Global:` but kept `ChanceNone: 1`, which **Spriggit writes as a fraction = 100% nothing**, on 45 tier lists. Fixed in the conversion's `tools/17` (enderal-mods clone in `lib/rebuilds`, uncommitted, PR pending); Prophecy's 6 copies fixed too (deployed esp rebuilt from its own serialization). Ticked in Ultra + co-op directly above `Triumvirate - Enderal Patch` (2026-11-20); Include rule added. **Retire it (2026-12-28):** this full copy masks the conversion's 2.0.1. That version still has the 45 lists at 100%, but once Magic Patches from `magic-patches` is installed no merchant uses them.

- **Source:** the Triumvirate Enderal Conversion itself, `src/Triumvirate/tools/17-tier-gating.ps1` in
  [`whisperdealer/enderal-mods`](https://github.com/whisperdealer/enderal-mods) (local clone in the gitignored
  `lib/rebuilds/enderal-mods`; the change is uncommitted there, and this account has read access only, so it reaches upstream by PR).
  Nothing in `src/` here.
- **Ships:** *(HOTFIX — rebuilt `Triumvirate - Mage Archetypes.esp`, MO2 mod `Zenderal - Triumvirate Tome Fix`)*,
  plus the same fix in Prophecy's 6 copies of those lists (`Zenderal - Prophecy.esp` in Patch Collection).
- **FormID block:** _(none)_
- **Status:** built and deployed 2026-11-20, round trip identical. **Unverified in game.**
  `Zenderal - Triumvirate Tome Fix` sits directly above `Triumvirate - Enderal Patch` in Ultra and Ultra - Co-op
  (testing) since 2026-11-20, so it wins the plugin. Wabbajack Include rule added.
- **Retire it** once the conversion's 1.0.2 is on Nexus and installed in the list.

## The report

grategroda (2026-11-20): the Undercity **Shrouded Mage** (`_00E_FS_Wildmage_*`; *Wildmage* is the German EditorID)
sold Triumvirate's Warlock spells only up to Apprentice, never Adept or above.

## Cause

Triumvirate gates its Adept/Expert/Master tome lists (`TVR_Tomes_Litem_<Archetype>_050/075/100_<School>`, 45 lists)
with Skyrim's skill globals: `Global: PC<School><Tier>` plus `ChanceNone: 1`. A named global overrides the list's own
chance-none, and Enderal never lowers those globals, so the conversion (tool 17) deleted the `Global:` line, believing
the remaining `ChanceNone: 1` meant a 1% miss. **Spriggit writes ChanceNone as a fraction**: Enderal's own lists read
0.5 for 50%, so `1` is 100%. With the global gone, every one of the 45 lists yielded nothing, in all five archetypes
and at every merchant (the Shrouded Mages, Sister Envy, the Bash Hole, the Fence, Marius, the Ark guard smith).
The rest of the chain was intact: every vendor-chest override (EGO, Kata Hidden Powers, EGO-KataPUMB Hidden Powers)
keeps its `*_CustomMerchandise` hook, and only the conversion overrides the hooks.

Prophecy owns 6 of the 45 lists (the ones that held a Prophecy-granted spell's tome; `write_unsold_tomes` in
`src/Prophecy/tools/01-build-trees.py` copies the winning record minus those entries), so it carried the 100% too.

## Fix

- **Conversion:** tool 17 now also removes `ChanceNone: 1` from the 45 tier lists (idempotent, asserts 45), and its
  proof fails on any `ChanceNone`/`Global` left in the merchant chain. It also knows tool 20's withheld Force of Nature
  tier list (`43820F`), which made a rerun after 20 fail its parent-list check. Rebuilt plugin = the installed 1.0.1
  record for record except those 45 lists (serialized and diffed against the live copy).
- **Prophecy:** `reference/mods/TriumvirateEnderalPatch` refreshed from the new build, so the generator's next run
  writes the lists without the line; the 6 YAML files edited to match. The deployed `Zenderal - Prophecy.esp` was
  rebuilt from **its own** serialization with only those 6 lines removed (the working tree carries other sessions'
  unshipped Prophecy edits), round trip identical. Backup of the previous copy:
  `E:/Zenderal-backups/2026-11-20-triumvirate-tome-fix/`.

## Rebuild recipe

```
cd lib/rebuilds/enderal-mods/src/Triumvirate
powershell -File tools/17-tier-gating.ps1
spriggit deserialize --InputPath TriumvirateESP --OutputPath "<out>/Triumvirate - Mage Archetypes.esp"
```

Then copy the plugin into `mods/Zenderal - Triumvirate Tome Fix/`.
