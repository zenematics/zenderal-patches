# PrettyFineBootsFix → `Zenderal - Pretty Fine Boots Fix.esp`

## Current summary

> The former `CLAUDE.md` allocations row, moved here verbatim on 2026-12-27. Keep it current: it is the
> short version of this doc.

- **Ships:** `Zenderal - Pretty Fine Boots Fix.esp`
- **Block:** none

Men in Pretty's Fine Clothes 02 had bare shins (curator 2026-11-21): Pretty Enderal Clothing's boots addon `FineBoots02AA 0CEE81` claims Feet + Calves for knee-high boots, but Pretty ships the men's only under `black\`, so the male path fell through to Tempered Skins for Males' low shoes. Pretty's record with the male model on `black\BootsM_1.nif`. Masters Pretty Enderal Clothing; in Patch Collection, ticked in Ultra + co-op right after it (2026-11-21). Generated. Unverified in game

- **Status:** built 2026-11-21, Spriggit round trip identical. **Unverified in game.**
- **Shape:** patch, ESL, HEDR 1.7, no new records. One ARMA override.
- **Masters:** Skyrim.esm, Update.esm, Enderal - Forgotten Stories.esm, `Pretty Enderal Clothing.esp` (so it always loads
  after it).
- **Ships in:** `Zenderal - Patch Collection` (deployed 2026-11-21). Ticked in Ultra and Ultra - Co-op (testing),
  right after `Pretty Enderal Clothing.esp` (2026-11-21).
- **Generated:** `tools/01-build-fine-boots-fix.py`. Rerun after a Pretty update (re-serialize
  `Pretty Enderal Clothing.esp` into `reference/mods/PrettyEnderalClothing/` first).

## The report

Curator, 2026-11-21: men wearing Fine Clothes 02 had no shins (Ark upper-city tavern's Tavern Customer
`_00E_CapitalCityUpperCityTavern_DanceSpectator02 137871`, outfit `FineClothesOutfit02withGloves 0F871A`: Fine Clothes
`0CEE80` + Fine Boots `0CEE82` + gloves). Black outfit, bare legs between the knee straps and the shoes.

## Cause

Pretty Enderal Armory replaces Fine Clothes 02 with its Fuse00 Aemond outfit. Pretty Enderal Clothing's boots addon
`FineBoots02AA 0CEE81` claims **Feet + Calves**, because Pretty's boots for it are knee-high (mesh z 0–31, partitions
37 + 38). With the boots owning slot 38, the game hides the calf partition of Pretty's trousers
(`FineClothes02Torso01AA 0CEE7F`, `OutfitM_1.nif`, which itself reaches the ankle).

Pretty ships the women's knee boots at the addon's own path (`BootsF_1.nif`), but the men's only under
`Clothes\FineClothes02\black\BootsM_*.nif`. The addon's male path `Clothes\FineClothes02\BootsM_1.nif` therefore falls
through to **Tempered Skins for Males - Dressed Version**, whose boots are low shoes (z up to 12). So the trousers'
calves are hidden and nothing covers them. No other plugin in the list overrides `0CEE81`.

## Fix

Pretty's record verbatim with the male world model on `Clothes\FineClothes02\black\BootsM_1.nif` (Pretty's own knee
boots; textures under `textures\armor\Eclipse Mage Outfit\`, shipped by Pretty). No mesh copied. Every man in Fine
Boots 02 now wears Pretty's black knee boots, as women already did. The generator asserts one line changes, that
Pretty's boots still claim Calves, and that both `black\bootsm_0/1.nif` exist.
