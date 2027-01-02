# KataFixes

## Current summary

> The former `CLAUDE.md` allocations row, moved here verbatim on 2026-12-27. Keep it current: it is the
> short version of this doc.

- **Ships:** `Zenderal - Kata Fixes.esp` + `.pex`
- **Block:** none

**Owns** vendor chests `102AD5`, `118050`, `05BCD6` (must keep each `*_CustomMerchandise` hook); dedupes Kata spell packs; since 2026-12-05 also keeps the Magic Package's Blink and Curse I–III out (`;ZP-REMOVE`), and all its summons (Spell Package ones replace them); since 2026-12-05 Torius' chest drops the shared trader tome lists, Mark/Return and the Mystical list, and Gabrielle's the trader, Mystical and Emberlord sell-all lists (`DROP`); the script no longer injects Fire/Frost/Shock Shield V, Lightborn Recital III, Mind Wrack VII, Death Beam VI and Ritual of the Damned

> Moved out of `CLAUDE.md` on 2026-10-13. Text is verbatim; `[verified]` marks and dates are as originally recorded.

- **Source:** `src/KataFixes/`
- **Ships:** `Zenderal - Kata Fixes.esp`
- **FormID block:** _(none used)_

## What it does

Kata-related fixes. Currently the **magic-vendor chest merge**, covering the **three** contested chests: Funkentanz `102AD5`, Torius `118050` and Tarhutie `05BCD6`. Base = EGO's record (`Enderal SE - Gameplay Overhaul.esp`; the Emberlord patch masters EGO and its Funkentanz record is exactly EGO's 79 entries + its own 5 — verified 2026-10-14) + each loser's own-suffix additions: Kata's 15 staves per chest, xxOpenSpells' 4 books and the Emberlord patch's 5 entries at Funkentanz. 54 entries restored across the three (Funkentanz 79→103, Torius 128→143, Tarhutie 80→95). **Until 2026-10-14 the base was `EGO SE - Leveling Redone.esp`'s trimmed record (62/108/68) and the plugin mastered LR; LR was removed from the list, so the base reverted to EGO and the master was dropped — do not re-master LR, or the plugin fails to load without it.** Derived (not hardcoded) by `src/KataFixes/tools/01-merge-vendor-chests.py` from the reference trees (`EGO`, `KataPUMB`, `xxOpenSpells`, `KataEmberlord`), which asserts every count AND fails if Apocalypse's reference tree ever overrides a foreign container again. **Until 2026-08-27 this was a SEVEN-chest merge restoring Apocalypse's 160 tomes; its Enderal Patch v1.2.0 moved all vendor stock into the `<Merchant>_CustomMerchandise` hook lists, so the four Apocalypse-only chests (Milbert `127928`, Maxus `022BF2`, Barnabas `13824A`, Ora `0F9320`) were retired — keeping them would have double-stocked every tome — and the Tarhutie novice-tome CURATION stage went with them (upstream now sells every tome deterministically at exactly one shop, Apprentice tier at Tarhutie in Riverville). Our three chest overrides are the final winners, so they MUST keep the chest's `*_CustomMerchandise` hook entry (`0302D5`/`0302FE`/`0302F7:Enderal - Forgotten Stories.esm`) — dropping it kills Apocalypse's distribution at that shop; verified present in all three.** `_00E_Test_Container_Weapons 0465BB` deliberately untouched. Seven masters (Skyrim, Update, FS, `KataPUMBSpellPack.esp`, EGO, `xxOpenSpells.esp`, the Emberlord patch); `Apocalypse - Magic of Skyrim.esp` is no longer one. **Whoever owns these chest records owns them alone** — no other Zenderal plugin may override them (the RelentlessSword lesson). Also ships the recompiled `Kata_Enderal_SpellPackageAddToLLists.pex` (absorbed from the retired `Zenderal - No Kata Debug Prompt` release): kills pack 2's debug prompt AND comments out (`;ZP-DEDUPE`) the 58 `AddForm` lines injecting the **29 spell lines duplicated between the two Kata packs** — the injection is `Books.GetAt(<hardcoded index>)`, so the script is the only place it can be fixed (editing the FormList would shift every index). Dedupe reaches **new games only** (`StartGameEnabled` + `RunOnce`); the mod folder must win the loose-script file conflict with `KataPUMB Magic Package`

## Blink and Curse removed (2026-12-05)

Curator's duplicate pass: the Magic Package's Blink (`Books` index 35) and Curse I–III (64–66) are no longer handed out.
Their 8 `AddForm` lines in `Kata_Enderal_SpellPackageAddToLLists` are commented out with `;ZP-REMOVE`, next to the 58
`;ZP-DEDUPE` lines; `.pex` recompiled. The Spell Package's Blink ranks stay. Same caveat: new games only. The rest of
that pass (Magic Key, Twister, the Novas, Deep Storage) is in [`MagicPatches`](MagicPatches.md#duplicate-spells-out-of-play-2026-12-05).

Also 2026-12-05: all 32 summon injections (Wood Elemental, Lost One I–VI, Spirit I–VIII; Books 67–81) are
`;ZP-REMOVE`d: summons now come from the Spell Package, distributed by Magic Patches' `tools/18`.

## Torius sells Elementalism (2026-12-05)

`tools/01`'s new `DROP` table takes seven entries out of Torius' chest `118050` (asserted): the shared trader tome lists
`_00ETraderSpellBooksLevelA-D`, Mark and Return, and EGO's `_00E_FS_MysticalSpellBooks`. His tomes now come from Magic
Patches' `ZP_Torius_ElementalismTomes`, hung on his `TuriousFlammentrunk_CustomMerchandise` hook (which the chest keeps).
Gabrielle's chest `102AD5` (same day) drops the trader lists A–D, the Mystical list and the Emberlord patch's five
sell-all lists (`DROP` now also filters restored additions); Mark/Return, the xxOpenSpells books and her hook stay. The
script `;ZP-REMOVE`s Books 10, 15, 26 and 34 (Fire/Frost/Shock Shield V, Lightborn Recital III), now Gabrielle's alone.
Also fixed: the tool read EGO from `reference/mods/EGO`, but that tree keeps the plugin under `EGO/esp` now.
