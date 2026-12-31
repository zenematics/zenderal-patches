# Necromancers → `Zenderal - Necromancers.esp`

## Current summary

> The former `CLAUDE.md` allocations row, moved here verbatim on 2026-12-27. Keep it current: it is the
> short version of this doc.

- **Ships:** `Zenderal - Necromancers.esp` + 8 `.pex` + TrueHUD ini (+ generated belt textures, pentagram meshes, the night mote, Zen's facegen + voice, not committed)
- **Block:** `0x800–0x9FF` (NPCs to `0x94F`; lore line memory `0x950–0x97F`; lore documents + chests `0x9C0–0x9FF`), refs `0xA00–0xD85` + `0xF80–0xFC0` (sigils `0xF83–0xFA1`, glyph decals `0xFA2–0xFC0`); ritual `0xE00–0xE0E`, `0xE80–0xE8D`; Lost One Lord copy `0xE8E`; lore lines `0xEC0–0xEFF`; Zen `0xE10–0xE7F`, his stage-2 motes `0xE90–0xE97`, the Set of the First `0xEA0–0xEAF` (to `0xEBF`) (old arena refs `0xF00–0xF1E` retired); hall plugin `0x80B–0x80F`, `0x828–0x82F`, its copies, fills and props by ledger `tools/hall-ids.json` up to `0xFFD` (88 free since the exit `0x8F7`/`0x8F8`/`0xACD`; retired: Askamahn build's `0x805`, `0x810–0x827`, `0x900–0xA93`, Ice King's `0x800–0x80A`, `0x830–0x847`, `0xB00–0xCB6`)

Curator's request (2026-11-29): **the Unsent** (named 2026-12-03, was the Ebon Covenant: "the anti-emissaries", Phasmalists who learned of the Cycle from its dead predecessors and try to stop the player and the Keepers repeating their mistake; roles Unsent Initiate/Phasmalist/Soulspeaker/Squire/Warden, Warden-Captain, Second of the Unsent; role keys and EditorIDs keep the working names, faction `ZNC_UnsentFaction`), Phasmalists in robes and wardens in plate, hostile like bandits, **allied with the undead**: own faction (BanditFaction's relations + Ally UndeadFaction) and every member also IN UndeadFaction `005104` (Ally to itself; no override; nothing reads its membership). 54 NPCs, each a copy of an EGO-winning Enderal enemy of its level (Entropy Mages/Entropists for casters, bandits/Sunborn for knights; stats, perks, EP kept) with a Traits face template, Kata's Lost One summons above tier I; 7 roles x 4 tiers; Second of the Unsent = the camps' boss. **Their Lost One Lord is our copy `ZNC_LostOneLord 0xE8E`** (2026-12-07 night: Enderal's `04807D` inherits Selna's Vizor `034920` from its inventory template, so camps, tier-IV rites and Zen's waves dropped it again and again; `roster.UNDEAD_COPIES` + `tools/undead_copies.py`: template items minus the Vizor, no Inventory template flag; unverified). Gear = **Ebonwraith - Dark Knight 2.0 (Nexus 172689, plugin UNTICKED, + its SMP patch above it)** for the knights and acolytes, **Eclipse Mage Outfit (Nexus 77244, plugin UNTICKED, MO2 mod BELOW Pretty Enderal Armory, whose copies of its textures/SMP XMLs dress Enderal's Fine Robes)** for the necromancers and soulbinders, as our own records on EGO's ladder, lootable; **never Ebonwraith's robes, gloves, light boots, crowned hood, mask or hooded helmet: the Deathbinder's look (curator 2026-11-29: keep the Prophecy set unique)**; **Ebonwraith's belts name a paid CC texture Enderal lacks (purple)**: `tools/04` repaints each body piece's belt with ProphecySets' painter, swapped by model alternate textures. 31 camps (8/10/9/4 by tier; local median level of nearby hostiles, none below 6), ritual ring + candles + coffin + fire + bedrolls + chest, flat props tilted onto the navmesh plane; forwards the WRLD + 41 cell headers: **load right before PG_1.esp, rerun `02 --revise` -> 03 when a Vyn cell editor changes (never a fresh 02 on the live plan: it no longer reproduces it)**. **Even ground (2026-12-08):** evLRise found a rite's circle and candles on a lake by the Vatyr Encampment, the Unsent swimming: the planner laid props on the navmesh, which floats on lakes and cuts under bumps; every camp is now judged as built against Enderal's LAND (`vyn_terrain`), five re-sited with new FormIDs (the lake rite -> cell [-7, 9]; Cliff Camp and Lone Tower had a trunk in the circle; Honeybrewery and Collapsed Path stood on hillsides), the other 26 settled onto the LAND, 197 refs retired (never reuse), refs now also in `0xF1F–0xF7F` and `0x8B0–0x8EF`; unverified. **Cliff edges (2026-12-09):** a tester's Unsent fell off the mountain at a rite west of the Crystal Forest's crossroads (the Crossroads camp, cell [-38, 16], on a mountain static with a 3000-4300 fall within 128-384 of every member); `02`'s `cliff_fault` walks the navmesh out 448 from the centre and members and faults a gap that never comes back with the ground 400+ below; Crossroads, Bone Farm and Old Uskasarak re-sited (two now by Old Cabin), 339 refs retired, new refs `0x878–0x8AF` / `0x980–0x9BF` (build_npcs' MISC / NPC blocks now end at `0x878` / `0x980`); unverified. **Same night (curator):** Thur's site sat in a pond (placed water: an ACTI with a `WaterType`, which the planner never read): `02`'s `placed_water()` / `water_over()` now fault any camp under one, Thur -> Old Ruin (floating dead `0x8EA`, 232 refs retired in all); each personal document in ONE chest, Rules of the Circle / Orders of the Second fill the rest (`build_lore.CIRCULATED`, chests `0x9D8`/`0x9D9`; four camps had held the same letter); the camp's crucified corpse is ACTI `ZNC_RitualPost 0xE0E` (*Examine*, linked to its circle): it counts a rite that did not count itself once no caster within 2500 lives; a broken circle's `OnLoad` -> `Lie` -> `SetPosition` -> `OnLoad` loop (Vatyr `0xD76`, thousands of suspended stacks per session) guarded (`LiesAt`); **the Unsent never spoke on existing saves: no SEQ file** (`data/SEQ/`, `common.write_seq`: `0xE1F` + `0xEC0`) + a once-per-save lore-quest restart (`KickLore`); built and deployed to both mods; unverified. **2026-12-04:** the Lord is the **Second of the Unsent**; every camp is a **ritual scene** its 53 casters link to (rebuilt the same evening after "a tiny little metal circle": a blood pentagram **decal** projected onto the ground (TXST per size `0xE80–0xE83`: a placed decal ignores ref scale), 10 candles, a skeleton floating over it in the reanimation glow (`ZNC_RitualLink 0xE00`; `ZNC_RitualScript` + PO3 `GetLinkedChildren`: while one fights, the tier's dead rise after 20 s; kill every caster and the body falls, the rite is broken); **since 2026-12-05 a glowing violet pentagram with violet flames** (curator: "Purple and have purple flames / glow instead of just a decal"): round 1's glow quad hung over sloping ground ("don't sit well on the ground"), so the glow is a **decal with a glow map** (TXST `ZNC_RitualGlyph* 0xE0A–0xE0D`, SureAI's rune-decal shape: the glow map carries the colour), projected onto the real ground over the scorch decal (whose soot leaves the lines unburnt); MSTT `ZNC_RitualSigil 0xE8B` = only the flames, Enderal's fire volume `bfxfirevol01_rhalata.nif` with its emitter rebuilt round the double ring (a decal's turn is unmeasured, a ring needs none), FS's violet palettes, on the ground's fitted plane (`vyn_terrain.py`), `tools/11`; `tools/12` updates a built plugin in place (02/03 carry both); `Lie()` puts out flames (`0xE8C`) and glyph (`0xE8D`; a painted decal goes at the next cell load); mesh path in PGPatcher's blocklist; unverified in game; quest **The Unsent** `0xE87` (a Side Quest since 2026-12-08, was Misc) counts n/31; **from 5 left (2026-12-06) the Second of the Unsent (a fresh `0x934`) comes through the conjuration portal to each rite that kindles, essential through quest alias 1 so a "kill" sends him back through it, a tier-IV camp's own Second standing down; at the last rite he is mortal (alias 2, objective 15) and the **rift** `0xE8A` opens 140 behind his body once he and the rite are both down; unverified**; the rift is walked into (its portal mesh has no collision: never activatable), into **Hall of the First** = `Zenderal - Necromancers Hall.esp` (`tools/08`, ESL, masters this plugin; the rift finds entry `0x80B` by file): a new interior cell copying Ark's Sun Temple, Sanctum `0BCB8C` + navmesh, **dark and grim** (curator 2026-12-05: "a Cathedrals / church main hall but make it dark a grim", picked "A, the Sanctum" from rendered churches, after Old Askamahn's Throne Room (too tight) and Old Hatolis' Ice King's Hall (disliked); 1,003 of its 1,322 objects, no priests/pews/scaffold/daylight lights; the crypt under the west stairwells sealed and the stairwells floored with the aisle's own tiles, the candles back on their fire bowls (2026-12-05: floating candles, holes where the pews stood); cell light darkened to a red murk, no sky; its fires dim embers `ZNC_HallEmber`; the Order's banners withered; crypt music; its three remaining load doors key-locked `Level: 255`; the rift back `0x80E` (head of the west stairs, across the hall from the statue) leads to the outdoor rift (`ReturnPoint`, else the Sun Temple) and is **the way out once Zen is dead** (shut while he lives); the exit `0x8F7` that faded in before his circle as he died (2026-12-06) is **retired since 2026-12-07 night**: the walk to his body crossed it and sent the player to the Sun Temple before they could loot him; `ShutExit` disables it in saves where it opened, its records stay placed disabled; unverified), ticked right after this plugin in Ultra; **Zen, First of the Unsent** (`0xE10`, level 100 since 2026-12-05; Attack barks at 50%; **his combat lines (attack / power / hit) one per 15–25 s and never the same twice running** (18:34: "Is that all the Cycle gave you?" six times seconds apart): GLOBs `0xE24`/`0xE25` gate the INFOs, their Begin fragment `ZNC_ZenBarkInfo` calls `CombatBark`), a four-stage boss in his circle on the crossing in front of Malphas' statue (the outdoor arena at cell -16, 26 retired, `03`'s `ZEN_OUTDOORS`): he heals and changes fight three times (2026-12-05 rework, curator: sword + Warden's Shield `0x833`, 70% absorb, dashes / he levitates over his circle toward the line of Malphas' arm in Nocturnal's hover (`IdleNocturnalEnter` + `_Rise`, SureAI's Father fight; sheathed; `SetDontMove`; a watchdog re-levitates and logs `levitates (...)` if his AI draws), a ghost (`SetMotionType(4)`, 1 after: **7 is refused as invalid**), **casting nothing**, while one Second of the Unsent at a time (`0x934`/`0x935`, both in the TrueHUD boss ini) and the dead come, each Second slain = 25% of his stage Health, the fourth ends it; **each Second warded (a ghost in Ghostlight's Penance Aura swords `0x85A`, set by SKSE `SetHitEffectArt`: no master) until the player walks into the one mote of night (a black sun since 18:34: Magelight's ball with a black core in a violet corona, `tools/10`; the Black Stone was "just a black colored crystal") among eight motes over the fire bowls (`MoteSpot`, asserted against the hall by `zen.py check_motes`), which moves after each Second (2026-12-05 evening)**; **with his AI off (`EnableAI(False)`) his graph took nothing, sheathed or not: neither 0_master's `Unequip` nor Nocturnal's idles (17:48 and 18:09 'stood on thin air'); since 18:34 he rises unseen-restrained with his AI on and out of combat (`Unbind`, the 16:20 build's and SureAI's Father's conditions), his AI goes off only to hold the hover (`Bind`, SureAI's Rift), and his combat restarts `BAR_FADE` 2.5 s later (`RejoinCombat`): TrueHUD drops a boss bar at combat end and ignores a restart during its fade**; effect refs fade with `EnableNoWait`/`DisableNoWait` (`Enable(True)` waits: the shift had stalled 40 s) / blade + 2 Echoes + Dark Hierophant **Retribution** light storms (`0x86B`, RemoteCast onto the floor; the pentagram ruptures are gone: "not clear enough they damage you") / all of it, 3 Echoes, the dead every 4 s; his own boss music, the curator's licensed Synthezx "Broken Spirit" (build-up / intense / build-up / intense loops + a finale, cut on its 140 BPM bar grid by `tools/09` into `.xwm`, not committed; MUSC `0xE70–0xE74`, MUST `0xE75–0xE79`, `ZNC_ZenScript.Music`); never more than 20 of his own (`TOTAL_CAP`), on 16 `SpawnSpot`s that `08` asserts against the navmesh; no purple glow; Height 1.1), dash/blink/flee by a homing `TranslateTo` glide (`Glide`, never `MoveTo`: it redrew his weapon and refilled his Health), press, **each shift: tendrils of black magic round his circle, he vanishes in ink and a burst and rises out of the floor in Nocturnal's rise (seen from the first frame), Grand Cross `0x86C` out of his kit (curator's 'Arcane Cross'), Echoes placed like the dead (stage 3's never came: `no AI process`), music +3.5 / +7 dB through a soft clipper (2026-12-05 evening)**, `ActorTypeBoss` + TrueHUD ini; knockdown immune (his race = `ZNC_ZenRace 0xE23`, the Lightborn's `NoKnockdowns` copy), **stagger immune since 2026-12-08** (hidden perk `0xE3D` Mod Incoming Stagger x0 + ability `0xE3F` carrying Prophecy's `ZP_StaggerLockout`: this plugin **masters `Zenderal - Prophecy.esp`** since, SEQ master index 08; unverified) and only a stage shift heals him (`HoldHealth`: his Health filled to full after every `MoveTo`/`SetPosition`, the 2026-12-05 log shows the guard taking each refill back; why moving him heals is unknown; **Ordinance of Light (Ghostlight `0x821`) out of his kit** (and Fog Wood Malphas', unlearned on loaded saves): its dome explosion `000849` (`Light\LightDomeMegaExplosion.nif`) crashed the render thread in stage 2, the Fog Wood's crash family again; unverified); his arena is 225 (the crossing; a 38 step to the nave, arches 222 overhead), so his dash, blink, summons and Echoes land at the floor's height there (`FloorOffset`) and `GroundZ` probes from 180 above his circle within it; carries Relentless (Zen's blade, named so 2026-12-05), so it **masters `Zenderal - Relentless Sword.esp`**; dressed after the curator's reference (Ebonwraith Lord plate + thorn crown, bare head) with a Silvergrove guard's face (`0966B6`) and red eyes (`06`: donor's mesh + tint, eyes repointed) and his own voice type; the sword's meshes = MO2 mod `Relentless ZEN`, ticked again 2026-12-04 with a Wabbajack Ignore rule (Patreon, no source: players get no blade mesh yet); his 26 lines voiced by the curator (installed 2026-12-05 by `07`, speech +6 dB through a peak limiter); **his last words** (19:01 test: none heard, said in bleedout in combat under the finale) follow SureAI's Konstantin since 19:18: Aggression 0, ghost, `SetNoBleedoutRecovery`, `StopCombat`, music off, then the line, waited for through `ZNC_ZenLineInfo`'s Begin/End fragments (on every scripted line: `line N begins` / `ends`) and since 20:30 for at least its 7.6 s recording (the End fragment fired with the Begin: he died 1 s into it), then the finale and the kill; an Echo the player slays heals him 25% (`EchoSlain`, 20:30); **reward = the Set of the First** (19:18: his own four pieces, Crown of the First etc., each enchanted, Enderal's `_00E_ArmorSetScript` 2/3/4-piece bonus: Entropy, Health + magic resist, then the slain rise for the player 60 s (PO3 `OnActorKilled`, not in the Fog Wood) + a ward below a third of Health; `DressFirst` takes off the old pieces and equips the First by hand at load, fight start and defeat: the 19:18 `SetOutfit` from `OnLoad` never ran for a save made beside him). **2026-12-07 (curator, after a fight):** the mote of night is activated, not walked near (ACTI `0xE98` + a layer-15 pick sphere), the Second's ward down 10 s then back, the mote moving every 10 s; his Retribution storms spare him and his Echoes (the PO3 keyword + temper perk ×0 did nothing in the 18:26 test; **since the evening this plugin masters `Ghostlight.esl` and overrides Kittytail's `0x81F`/`0x86B`/`0x869`/`0x86A` verbatim + `HasPerk ZNC_ZenSpellTemper == 0` on every effect**) and hit ×2 in stages 3-4 (SKSE, the shared spell reset after); Echoes dash, hit 0.8, Health halved; Zen's Health doubled, never paralysed/grabbed/slowed below 60%, a dropped blade taken back; **no god mode in his fight since 2026-12-08** (`NoGodMode`: ConsoleUtil's `tgm` turns it off each tick; if it stays on, no fight); an A-pose watchdog; his last words as a sound `0xE9A–0xE9B` when the line goes unvoiced in bleedout; the hall's rift back shut while he lives; the Echo blade no longer copies Relentless's Prophecy keyword (no Prophecy master); in stages 3-4 any healing the player gets heals him by half the amount (`HealLinkTick`); his waves (stages 2 and 4) add Enderal's undead mages and archers (`roster.ZEN_UNDEAD`); stage 4 has the motes too, the ward of blades on Zen himself (`Stage4WardTick`); **evening (18:26 test): the Echoes (13 s of fades and 3D waits), the raised dead and the storm volley ran inside his tick, so he stood still at stage 3's start: all three now run in their own threads (mod events to himself, `WorkGen` drops a stale worker's placements); the heal link is measured by a 0.1 s watch thread (SKSE `GetActorValueMax`; the net per 0.5 s tick hid it); the Echo bond: in stages 3-4 every blow heals Zen (lost Health back ×2) while one of his Echoes stands, a new set of Echoes 15 s after the last falls (curator's pick over a fixed clock), a slain Echo heals him no more; his record's HealthOffset never reaches the game (full Health measured 1855 against base 1000 + offset 3600, so "double his health" had only taken 1355 to 1855): the script now sets his maximum to 2710 at every stage (`FullHealth`, SKSE GetActorValueMax + SetActorValue); **night: the 2 -> 3 shift took 23 s (9.7 s unseen clearing stage 2 one ref at a time, the rise refused out of the hover, 4 s to the first dash; line 3 never played, said with his AI held): clearing in a worker (`OnZenCleanup`), `IdleNocturnal_Exit` on leaving the hover (SureAI's Father), a refused rise retried once then skipped, the line first, a dash as stages 3-4 start; **later that night (20:19 test: "does not rise from the ground and is not present on stage 3") that retry's `IdleNocturnal_Exit` left him in Nocturnal's sunk Sleep pose under the floor for all of stage 3: in `mt_behavior` the Nocturnal sub-machine starts in Sleep, Rise leaves Sleep only, nothing returns to it and Exit has no way out; so out of the hover his 3D + graph are rebuilt unseen (`Rebuild3D`: disable, enable 400 under his circle, OnUnload/OnLoad skipped via `InRebuild`), Exit is never sent, and `RiseStart` checks the body sinks then climbs (Rise resent; else a fresh graph, never left sunk); unverified** **21:00:55 crash (stage 2): a ranged raised Lost One's combat cover search ran after `FreeSlot` deleted its body (ID 37929 via 44397, no null check on the attacker handle); every actor the fight removes now goes through `Retire` (stop combat, disable now, delete 20 s later), a slain Echo waits 20 s before `Delete()`; unverified**; **his death** (curator: vanish as at stage 1's end, rise into the air, burst in white and black, drop; late night: at once at 0 Health, "with the black smoke effect already used", his last words during it): `Defeat` starts the shifts' smoke at once and hands the fight's leftovers to the cleanup worker (22:08 test: clearing them one by one held him unseen 9 s, his words over before he rose), then `DeathRise` unseen onto his circle, his last words (the recording as a sound) with Nocturnal's rise (curator: "at the same time as the nocturnal rise") + stage 2's float under Malphas' arm, and on his last word **he explodes**: Arcane Cross's own explosion (Ghostlight's `_BL_ExpFlare 00084A`, by form ID, no record of ours) bursting from his chest in the air (not the floor under him: one build, curator corrected it), with 8 dragon priest black smoke bursts round it (`DeathBlast`); a white flash LIGH `0xE9F` + Shatter Soul redrawn in white EXPL `0xEB0` (23:04: "the room just lights up white") and the motes thrown out (22:08) read as no explosion, both retired, never reuse `0xE9F`/`0xEB0`; the first build's three explosions `0xE9C`-`0xE9E` (retired) drew as purple/blue boxes; then gravity back and the kill, so the body falls; the fight's workers stand down at stage 5 (his ward of blades went back on him mid-death, an Echo worker's line ran over it); 3 undead every 10 s (stage 2) / 4 s (stage 4) again after one build of one every 10 s ("too little now"); unverified****; unverified. **The Unsent's lore (2026-12-06, `build_lore.py`, `13`, `14`):** 34 clue-only lines (Death02/03 `0xEF1`/`0xEF2` retired 2026-12-10 by `build_lore.RETIRED`: IDs are list positions, never delete a `LINES` entry) for every member but Zen (quest `ZNC_UnsentLore 0xEC0`, priority 100 over BanditDialogue's 99; idle, detection, combat start/end, death), voiced by the curator in a male and a female take, installed into the 8 voice folders the members' face templates give them (`14`, `_M`/`_F` per line); 8 documents, two per tier, each in a copy of its tier's camp chest (`assign_chests`, called by `02`). Unverified. Open: message LeiteUHT before shipping (author notes); credit nukanekom3260 (Eclipse). Generated. Unverified in game

- **Status:** built 2026-11-29; casters re-dressed the same day (the Deathbinder swap, below); renamed the
  **Unsent** 2026-12-03 (names only, regenerated and redeployed; the build read back with the new names). The plugin reads back
  as built (Spriggit round trip keeps all 139 records and all 871 placed refs), and every FormKey resolves to its
  five masters or itself. **2026-12-04:** the Lord renamed **Second of the Unsent**; every camp got a **ritual
  pentagram** its casters hold; **Zen, First of the Unsent**, a four-stage boss in his own circle (both below). Built,
  deployed and the three scripts compiled the same day (1,136 own records and refs, no duplicate IDs); Zen's lines
  installed as silent placeholders until the curator recorded them (2026-12-05, see Voice). xEdit not run. **Later the same day** (curator
  after a look in game: "a tiny little metal circle", no helmet, an invisible sword): every circle rebuilt as a
  ritual scene (a blood pentagram decal on the ground, ten candles, a skeleton floating over it in the reanimation
  glow, the coffin moved outside), the quest **The Unsent** counting broken rites, and a **rift** to Zen's
  hall where the last one breaks; Zen dressed and faced after the curator's reference picture (below). Built,
  deployed and all five scripts compiled. **Evening:** the curator picked **Old Askamahn's Throne Room** for the hall:
  `Zenderal - Necromancers Hall.esp` (below) holds a copy of it, *Hall of the First*, with Zen and his circle inside;
  the outdoor arena is gone; the rift is walked into (its mesh has no collision, so it was never activatable). Both
  plugins built and deployed, the hall's locks and NAVI read back from a Spriggit round trip, all five scripts
  recompiled, the hall ticked in Ultra right after this plugin. **Night:** after a fight there the curator disliked
  the Throne Room (too tight: 350 clear against his 600 flee) and picked **Old Hatolis' Ice King's Hall** from
  rendered views of seven candidate halls ("A, Ice King's Hall"); the hall plugin is rebuilt on it under new FormIDs
  (the Askamahn build's are retired), and Zen's script lands his dash, blink, summons and Echoes on the hall's
  sloping snow (`FloorOffset`). Built, round-tripped, deployed. **2026-12-05:** stage 2 crashed the game (Ordinance
  of Light, out of his kit, below), and the curator asked for "a Cathedrals / church main hall but make it dark a
  grim": picked **Ark's Sun Temple, Sanctum** from rendered church candidates ("A, the Sanctum"). The hall plugin is
  rebuilt on it, darkened, under new FormIDs again (the Ice King's build's are retired). Built, round-tripped,
  deployed. **Afternoon** (curator after a fight in the Sanctum): the hall's floating candles stand on their fire
  bowls again, the stairwells where the pews stood are floored and the crypt under them sealed (Hall of the First);
  Zen loses his purple glow, stands 10% taller, fights stage 1 with sword and shield, dashes by a homing glide (no
  `MoveTo`: it redrew his weapon), floats over his circle in stage 2 while Seconds of the Unsent come for the player
  (each one slain takes a quarter of his Health), and calls Retribution's light storms in stages 3–4 instead of the
  pentagram ruptures, with three Echoes in stage 4 and never more than 20 of his own at once (Zen). Both plugins
  built and deployed, the script compiled. **Later the same afternoon** (curator: "stage 2 Zen just floats up like
  he's walking on nothing is there no Levitating Idle we can use? He should not cast anything while hes in stage 2 ...
  make sure Zen has a boss bar and so does the 2nd unsent"): he levitates in Nocturnal's hover (the idles Enderal's
  Father fight sends), casts nothing in stage 2, stays in combat throughout (no `StopCombat` at a shift), and the
  Seconds of the Unsent are in the TrueHUD boss ini beside him. Script and ini deployed (the esp is unchanged).
  **Then** (curator: "can you make the boss music this. Stage 1 is the build up Stage 2 gets intense Stage 3 build up
  again Stage 4 Intense", Synthezx's "Broken Spirit" from Motion Array): his own boss music, one looping section of the
  track per stage and its last hit as he falls (Music, below). Plugin, script and the five `.xwm` deployed.
  **Unverified in game.** **2026-12-06:** the **Second of the Unsent comes to the last five rites** through the
  conjuration portal, leaves the same way when beaten, and dies at the last one, where the rift now opens behind his
  body (The Second at the last rites, below). Quest, rite and Zen scripts rebuilt and deployed (record diff against
  the deployed plugin: only `ZNC_Rites` changed); the rite and Zen scripts' reanimate sound had never played (a
  descriptor ID cast to `Sound`). Unverified in game. **Then** (curator: "add some dialog to the other NPCs from the
  faction to add the factions lore, just clues ... we could also have journals"): **the Unsent's lore**, 36 lines
  their members say out of and in combat and 8 documents, one in every camp's chest (The Unsent's lore, below).
  Built (record diff: 62 new records, the 31 chest refs re-based, nothing else), deployed, and voiced by the
  curator the same day (a male and a female take of every line). Unverified in game. **Evening** (curator: "we need
  to have a portal open to return to the Sun temple after the Zen boss fight, currently there's no way out"): **the
  hall's exit**, a rift that fades in in front of Zen's circle as he dies and leads to the real Sanctum, in front of
  its Malphas statue (Hall of the First, below). Hall plugin rebuilt (record diff: 3 new records, nothing else), rites and rift scripts
  recompiled, deployed into Patch Collection (the live copy; the standalone mod is unticked) and the standalone mod.
  Unverified in game. **2026-12-07** (curator, after a fight): the mote of night is **activated** (the activate
  key, "Touch"), not walked near, and opens the Second for 10 s before his swords come back, while the mote moves to
  another bowl every 10 s; Zen's own Retribution storms no longer hurt him or his Echoes, and hit twice as hard;
  the Echoes dash, hit harder and have half the Health; Zen dashes more in stage 3, has double the Health, cannot be
  disarmed, paralysed, grabbed or slowed past 60%, and has a watchdog for the A-pose he stood in after stage 2; his
  last words play as a sound when the dialogue line goes unvoiced; the hall's rift back is shut while he lives
  (Zen, below: The 2026-12-07 round). Plugin rebuilt (the Echo blade had picked up Prophecy's `ZP_SmiteEmpowered`
  from Relentless, which this plugin does not master: dropped), five scripts compiled, mote mesh and the last
  words' `.wav` built, all deployed into both mods. Unverified in game. **2026-12-07 evening** (curator after the
  18:26–18:36 test: the storms still hurt Zen, the heal link did nothing, he stood still at the start of stage 3; then
  "hits against Zen when he has clones active heal him", "clones spawn every 15 seconds", "make the clones no longer
  heal Zen"): Kittytail's four attack spells are overridden with a "not on Zen or an Echo" condition on every effect
  (the plugin **masters `Ghostlight.esl`** since), the Echoes, the raised dead and the storm volleys are placed in
  their own threads, a watch thread measures the player's healing, and the **Echo bond** makes every blow heal Zen
  while one of his Echoes stands (Zen, below: The 2026-12-07 evening round). Unverified in game.
  **2026-12-07 night** ("stage 3 he still just stands there static for a 10 seconds"): the shift clears stage 2 in a
  worker thread, leaves the hover with Nocturnal's exit so the stage-3 rise plays, says line 3 (never heard before)
  and dashes as the stage starts (Zen, below: The 2026-12-07 night round). Unverified in game. **Later the same
  night** ("after stage 2, Zen does not rise from the ground and is not present on stage 3"): the exit buried him in
  Nocturnal's sunk pose for all of stage 3; out of the hover his 3D and graph are now rebuilt unseen before the rise,
  and the rise is checked to sink and climb (Zen, below: the stage-3 rise and Nocturnal's graph). Unverified in game.
  **Late the same night**, after a full fight (21:36 log): "after boss fight it teleported me straight out, thats not
  what I want, you need to be able to loot the body and leave at your own pace via the portal we had before, it should
  only be active as a portal after you kill Zen", "the portal should be the opposite side of the room from the statue
  on the stairs going down", "the particles on explosion of Zens death didn't work they were purple / blue boxes, the
  animation of him rising did work though", "reduce the frequency of undead spawning to 1 every 10 seconds", "as soon
  as Zens health reaches 0 he teleports to the spot to rise up and explode, during this he says his death dialog", "I
  mean immediately teleports with the black smoke effect already used": the exit before his circle is retired and the
  rift back on the west stairs is the way out once he is dead; at 0 Health he vanishes in the shifts' smoke at once,
  his last words playing over the rise; his burst is the fight's own motes thrown out of his chest (the three
  explosions are gone); one dead every 10 s in stages 2 and 4 (Zen, below: The 2026-12-07 late-night round).
  Unverified in game.
  **After the 22:08 fight** (a recording): "revert the undead spawn to how it was before its too little now", "his
  death animation still plays after dialog I want it at the same time as the nocturnal rise and he still needs to
  explode": 3 dead every 10 s (stage 2) and every 4 s (stage 4) again; his last words begin with Nocturnal's rise, and
  nothing is cleared one by one before it (the tendrils' ground probes and the clearing had held him unseen 9 s, his
  words over before he rose); he explodes in a white burst of our own (Enderal's Shatter Soul redrawn in white,
  `ZNC_ZenDeathBurst 0xEB0`, the since deleted `tools/15-build-death-burst.py`) inside a ring of black smoke bursts;
  the fight's workers stand down at his death (his ward of blades went back on him in the air, and an Echo worker's
  "We are the Unsent. We are many." ran over the death). Zen, below: His death.
  **After the 23:04 test:** "everything works great but there's no actual explosion the room just lights up white, use
  the spell effect for Arcane Cross": the white flash and the white burst are gone (`0xE9F`, `0xEB0` retired, never
  reuse); Arcane Cross's own explosion (Ghostlight's `_BL_ExpFlare 00084A`) goes off on the floor under him, the black
  smoke kept. The log of that test: his words and the rise 3.95 s after his Health ran out, the burst 8.7 s after the
  words began, the kill 12 s after 0 Health.
  **Then** (curator, before a test): "you misunderstood where to place the arcane cross effect, it needs to burst from
  Zen in the air not on the floor below him": the flare is placed at his chest where he floats (the smoke's marker,
  before it moves), the floor marker gone. Unverified in game.
  **2026-12-08:** "remove the ability to TGM from the Zen Boss fight": god mode is turned off as the fight begins and
  on every tick of it (Zen, below: No god mode). Unverified in game. **2026-12-29** ("turn off the no god mode
  restriction so i can film somethings"): the curator's dev plugin lifts it for them alone; players keep the block.
  **2026-12-08 night:** a ritual site in a pond (Thur) re-sited and the planner taught placed water (Even ground,
  below); each personal document in one chest only (The Unsent's lore); the camp's crucified corpse is examined to
  count a rite that did not count itself, and a broken circle no longer loops its `OnLoad` (The ritual circles);
  the plugin ships its **SEQ** file, without which existing saves never loaded the Unsent's lines (The Unsent's lore).
  Built and deployed to both mods. Unverified in game.
  **2026-12-10:** two of the four death lines out (curator: the voice did not sound good), Death02 and Death03,
  for men and women (The Unsent's lore: Retired lines). Deployed to both mods. Unverified in game.
  **2026-12-31:** the Unsent re-voiced by a cast of four (Shadow, James, Schritt, Ava; Artlist text-to-speech; zip
  `Zenderal - Unsent Voices 2026-12-31.zip`, its tooling and cast in PR 15). Zen unchanged. 272 `.fuz` (34 lines x 8
  voice types) swapped in both mods; each was decoded and matched to its source take, no clipping, men about as loud
  as before, women about 3 dB quieter. Old voices: `E:/Zenderal-backups/2026-12-31-unsent-voices`. Unverified in game. Before a public release:
  Artlist's licence.
  **2026-12-31, later:** Death02 and Death03 back with their new voices (16 `.fuz` per mod), and the Unsent speak far
  less and never repeat each other (curator: "if one NPC says a line, the other don't repeat it. because what happens
  you kill 4 of them and they all say the same thing ... so lower the frequency by a lot"): The Unsent's lore, How
  often. Unverified in game.
  **2026-12-08, later:** "make Zen stagger immune": a hidden perk and an ability carrying Prophecy's stagger lockout,
  so the plugin masters `Zenderal - Prophecy.esp` (Zen, below: Stagger immune). Deployed to both mods with the SEQ at
  its new master index 08. Unverified in game.
  **2026-12-09:** a tester's Unsent fell off a mountain edge at a rite west of the Crystal Forest's crossroads: the
  Crossroads camp, and with it Bone Farm and Old Uskasarak, re-sited by a new cliff-edge fault in `02` (Even ground,
  below: Cliff edges). Deployed to both mods. Unverified in game.
- **Shape:** patch, ESL, HEDR 1.7. Records `0x800–0x9FF` (gear: addons `0x800–0x814`, armor `0x820–0x834`, weapons
  `0x840–0x84A`, first-person statics `0x850–0x85A`; faction `0x860`, weapon lists and outfits `0x861–0x870`, belt
  texture sets `0x8F0–0x8F3`, NPCs `0x900–0x935` (block to `0x94F`); the lore's documents `0x9C0–0x9C7` and chests
  `0x9D0–0x9D9` (block `0x9C0–0x9FF`), its quest `0xEC0`, topics `0xEC1–0xEC9` and lines `0xED0–0xEF3` (block `0xEC0–0xEFF`: groups' quiet `0xECD–0xECF`, `0xEFF` the hush), the lines' memory `0x950–0x973` (block to `0x97F`)); placed refs `0xA00–0xDFF`, `0xF1F–0xFFF` and `0x8B0–0x8EA` (192 actors, 853 props + 31 floating dead in 31 camps,
  41 Vyn cells; the five camps re-sited onto even ground on 2026-12-08 took `0xF1F–0xF7F`, `0xFC1–0xFFF` and
  `0x8B0–0x8C7`, and Thur's move out of its pond the rest to `0x8EA`; 232 refs retired: never reuse; the three cliff-edge
re-sites of 2026-12-09 took `0x8EB–0x8EF`, `0x878–0x8AF` and `0x980–0x9AE`, 339 retired in all). Ritual circles:
  records `0xE00–0xE0E` and `0xE80–0xE8D` (decals, lights, the rites quest and its globals, the rift, the camp's
  crucified corpse `ZNC_RitualPost 0xE0E`, 2026-12-08; `0xE0F` free; `0xE8E` is the Lost One Lord copy `ZNC_LostOneLord`, 2026-12-07 night), the 31 floating skeletons at the old pentagram refs `0xD67–0xD85`, and the relaid camps' new
  props spill into `0xF80–0xF82`, the 31 violet sigils (`0xE8B`, 2026-12-05) into `0xF83–0xFA1` and their glowing decals (`0xE0A–0xE0D`) into `0xFA2–0xFC0` (`03` takes free IDs from `0xA00–0xDFF`, then `0xF80–0xFFF`, `0xF1F–0xF7F`, `0x8B0–0x8EF`). Zen: records
  `0xE10–0xE7F` (`0xE10–0xE23`, topics `0xE28–0xE34`, lines `0xE40–0xE55` (room to `0xE6F`), music types
  `0xE70–0xE74` + tracks `0xE75–0xE79`; stagger immunity `0xE3D–0xE3F`, 2026-12-08; the rest reserved), the motes `0xE90–0xE97`, the mote of night's
  activator `ZNC_MoteOfNightTouch 0xE98`, keyword `ZNC_ZenLight 0xE99`, his last words as a sound
  (`ZNC_ZenFinalSD 0xE9A` + `ZNC_ZenFinalSound 0xE9B`, 2026-12-07), his death's white flash `ZNC_ZenDeathFlash 0xE9F`
  (2026-12-07 night, retired the same night; its three explosions `0xE9C–0xE9E` were retired the same night, never reuse;
  `0xE90–0xE9F` full), the Set of the First
  `0xEA0–0xEAF`, `0xEB0` retired (his death's white burst `ZNC_ZenDeathBurst` for one build, 2026-12-07; never
  reuse; `0xEB1–0xEBF` free); his outdoor arena's
  refs `0xF00–0xF1E` are retired (never reuse: a save keeps a placed ref). Overrides: the Vyn WRLD header and
  the camps' 41 cell headers, each copied verbatim from its winner, and since 2026-12-07 evening four of
  Kittytail's spells (`0x81F`, `0x86B`, `0x869`, `0x86A:Ghostlight.esl`, verbatim + a condition per effect: the
  evening round). **The hall** is a second plugin,
  `Zenderal - Necromancers Hall.esp` (ESL, HEDR 1.7, masters Skyrim/Update/FS and this plugin): entry marker `0x80B`,
  cell `0x80C`, navmesh `0x80D`, rift `0x80E` + light `0x80F`, the exit `0x8F7` + its light `0x8F8` (base
  `ZNC_HallExitLight 0xACD`; from the ledger, 2026-12-06), hub `0x828`, decal TXST `0x829` + decal `0x82A`,
  circle light `0x82B` (base `ZNC_HallCircleLight 0x82E`), Zen `0x82C`, `ZNC_HallEmber 0x82D`; the props and the
  copied hall from the free IDs in order (`0x82F`, `0x848–0x8FF`, `0xA94–0xAFF`, `0xCB7–0xFFF`, kept by the ledger
  `tools/hall-ids.json`: 88 left after the exit, 2026-12-06); FS's NAVI `000802` overridden with the hall's entry alone. Retired, never reuse (a save keeps a placed ref):
  the Askamahn build's `0x805` (its Zen), `0x810–0x827`, `0x900–0xA93`; the Ice King's build's `0x800–0x80A`,
  `0x830–0x847`, `0xB00–0xCB6`.
- **Masters:** Skyrim.esm, Update.esm, Enderal - Forgotten Stories.esm, `Enderal SE - Gameplay Overhaul.esp`
  (donor perks, items, spells), `KataPUMB_SpellPackage.esp` (its Lost One summons), since 2026-12-04
  `Zenderal - Relentless Sword.esp` (Zen's blade, `JS_RelentlessSwordZen 00082A`; loads before this plugin in
  Ultra), since 2026-12-07 `Ghostlight.esl` (Zen's storm spells) and since 2026-12-08 `Zenderal - Prophecy.esp`
  (`ZP_StaggerLockout 000B4C` on Zen's stagger ability; the Relentless plugin already needed it). The header lists
  them in Ultra's load order (`03` computes it).
- **Load order:** right before `PG_1.esp` / `DynDOLOD.esp` (after every Vyn cell editor: the cell headers it
  forwards are the last overriders' as of 2026-11-29). **Rerun 02 → 03 whenever a plugin that edits a Vyn cell
  changes.**
- **Ships in:** its own MO2 mod `Zenderal - Necromancers` (plugin, the nine scripts, the TrueHUD boss ini, and,
  generated and not committed: the four belt textures, the pentagram meshes/textures, the night mote, Zen's facegen and voice,
  his last words as `Sound\FX\Zenderal\Necromancers\ZenFinal.wav`), ticked in Ultra
  2026-11-29 (profile backup `E:/Zenderal-backups/2026-11-29-necromancers-tick/`). Before the next compile it needs a
  Wabbajack Include rule or a move into Patch Collection.
- **Needs:**
  - EBONWRAITH - Dark Knight Armors and Weapons 2.0 (Nexus 172689, crafting-only file) and its EBONWRAITH - HDT SMP
    Patch, installed with the plugin `LEITEUHTDarkKnight.esp` **unticked** (meshes and textures only), the SMP patch
    above the main mod in MO2 (the belt swaps name the SMP meshes' shape indices).
  - **Eclipse Mage Outfit HDT-SMP** (Nexus 77244), its plugin `Eclipse Mage Outfit.esp` **unticked**. Re-enabled in
    Ultra 2026-11-29 for the casters (Prophecy Armor Sets had dropped it that morning) and moved **below Pretty Enderal
    Armory** in MO2 (profile backup `E:/Zenderal-backups/2026-11-29-necromancers-eclipse/`). Pretty ships its own
    copies of six of Eclipse's textures (`Upper/Lower` normal, mask, glow; `Boots` normal and mask) and of its two SMP
    XMLs, because Enderal's Fine Robes (`ClothesJarl 05DB7B`, worn by Samuel Goldfurt and found in noble wardrobes)
    wear the Eclipse robe mesh under Pretty. With Eclipse ranked above it, as it was from 2026-11-19, Eclipse's
    originals replaced Pretty's on those robes.
  - Kata's spell package (already in the list).
  - powerofthree's Papyrus Extender (`GetLinkedChildren`, knock state, `GetGodMode`), SKSE (`SetCombatStyle`),
    **ConsoleUtilSSE NG** (`ExecuteCommand("tgm")`: Zen's fight turns god mode off, since 2026-12-08), Prophecy's
    `ZP_Aim.GroundBelow` (ZenProphecyRage.dll, Patch Collection) and **Dark Hierophant Magic** (`Ghostlight.esl`,
    KittytailsPacksClean's cleaned copy; Zen's stage-2/4 spells, read with `GetFormFromFile`, so not a master). All in
    the list already.
- **Credit:**
  - **LeiteUHT** (Ebonwraith; asset use allowed with credit), and the authors it credits: Xavbio (textures),
    Furexarot (physics XMLs and rigs), NordwarUA (shield), Jg1 and Raymondgcx1 (weapon meshes). Their page asks to be
    told when the mod goes into a project, and to be asked before their files are modified with generative AI. We do
    not modify them: the meshes are referenced unchanged and the records are ours. **Message LeiteUHT before
    shipping.**
  - **nukanekom3260** (Eclipse Mage Outfit). Their page asks for permission before anyone uses its assets, and to be
    asked before their files are modified with generative AI. We neither copy nor modify them: the mod is required, its
    meshes are referenced unchanged, nothing is redistributed. That is the curator's stance for Prophecy Armor Sets'
    source mods. A courtesy message is still worth sending.

## The request

Curator, 2026-11-29: a new enemy faction of necromancers, from death knights in full armor to necromancers in robes
summoning undead, wearing the Ebonwraith armor, allied with the undead. Picked in the design questions: overworld
camps; a renegade Phasmalist cult; loot wearable and rebalanced onto EGO's ladder; tiers across the whole game.

### The name: the Unsent (2026-12-03)

The working name was the Ebon Covenant. The curator asked for "something less edgy" and gave the lore: the cult are
**the anti-emissaries**, Phasmalists who learned of the Cycle and its roles through their magic and try to stop the
player and the Keepers from making the same mistake as their dead predecessors. The curator picked **the Unsent**
from four proposals (the Unsent, the Forewarned, the Remembrance, the Heedful).

- **The hook.** Phasmalists speak with souls. These spoke with the souls of the last Cycle's chosen ones and learned
  how it ended. The dead they raise are those predecessors and their followers, which is why they are allied with
  the undead.
- **Why "Unsent".** Enderal's English text has no "Emissary" title for the player. Its word is *envoys*: the High One
  says "We are the envoys of determination" (MQ09, `0EAA89:Skyrim.esm`), and the Red Madness and the wars are "the
  envoys of the end" (MQ05, `0CE0DF:Skyrim.esm`). The Unsent are the envoys no one sent.
- **Enderal terms checked (2026-12-03):** *Keepers* are the Order's soldiers ("a division of Keepers", FS NQ02; "the
  Truchessa and around half of the remaining Keepers", MQ14). *Sunborn*, *Light-Born* and *Sinistra* are taken, and
  *Pathless* is our thieves' guild. None of the four proposed words occurs in Enderal's text.
- **In game:** faction `The Unsent`; roles Unsent Initiate, Unsent Phasmalist, Unsent Soulspeaker, Unsent Squire,
  Unsent Warden, Warden-Captain, Second of the Unsent (First of the Unsent until 2026-12-04: the First is Zen);
  gear Initiate's / Phasmalist's / Soulspeaker's / Warden's pieces and the Crown of the Second. The plugin, folder, role keys (`Acolyte`, `Necromancer`, `Soulbinder`,
  `DeathKnight`, `Champion`, `Lord`) and every EditorID except the faction's keep their working names.

## What Enderal already had

- **No living necromancer enemies in the world.** The only Phasmalist NPCs are Forgotten Stories' 21 ghost
  "Apparitions" (`_00E_FS_Phasmalist_Faction 01F272`, Ally to the player: the player's own summons).
- **The necromancer archetype exists**: the Entropy Mages / Entropists (`_12E_Hexe0*`, `_19E_UniEntropieschuelerin`,
  `_28E/_33E_UniEntropiemagier`): class `CombatMageNecro 0C969F` or `CombatMageConjurer 01CE14`, combat style
  `csWarlock 044CD0`, Conjure Skeleton, Chaos Nova, Reanimate. They are the casters' donors.
- **No leveled NPCs.** Enderal has no LVLN records: every enemy has a fixed level (its EditorID's `_NNE_`) and the map
  is banded by region. So "tiers across the whole game" is done Enderal's way: a camp takes the tier of the level of
  the enemies around it.

## The faction

`ZNC_UnsentFaction 0x860` (`ZNC_CovenantFaction` until 2026-12-03) is BanditFaction's relations (FS's winning record) with BanditFriendFaction dropped and
**Ally to UndeadFaction `005104`** added. Every member is **also in UndeadFaction**, which is Ally to itself (FS
owns it; nothing in the list overrides it). So the undead treat them as their own without any override, the members
inherit UndeadFaction's Enemy to the player and the town factions, and stay Neutral to bandits. That is how Enderal
makes its four bandit-friendly undead (`BanditFriendFaction 02F431`). Nothing in Enderal 2.1, EGO or our patches
reads UndeadFaction membership (grep 2026-11-29: only NPC and faction records name `005104`), so no anti-undead
effect hits the human members. Summoned and reanimated creatures are their caster's allies anyway (commanded actors).

## The roster (`tools/roster.py`)

Each record is a copy of an Enderal enemy of the same archetype and level **as it wins in the load order** (EGO for
all of them): its level, stats, skills, class, perks (EGO's `XionNPCHumanoid`), keywords, death item
(`_00E_FS_DeathItem_Human`), loot lists and `_00E_EPOnDeath` reward. What changes: name, factions, outfit, spells,
AI (Aggressive, Brave, Helps allies), the camp package and the face. Dropped from the donor: its weapon lists (the
outfit carries the weapon), its face data, `ActorTypeBoss` (the Entropist donors are named bosses; only the Second of the
Unsent keeps it), its compression flag, and region-specific loot (Arp/Sunborn lists on the Sunborn donors).

**Faces** come from a Traits template: 17 generic Enderal bandits and mages, five races and both sexes (race, sex,
face, its facegen, voice, height, weight). Each (role, tier) has 4 records (the Lord 2), cycling the faces.

| Role | Tiers (donor, level) | Gear | Spells |
|---|---|---|---|
| Unsent Initiate (`Acolyte`) | I `_12E_Hexe04` 12, II `_12E_Hexe01` 12 | Ebonwraith Tunic and Hood; Eclipse Gloves and Boots | Conjure Skeleton, Death Spark, Drain Life, Ward |
| Unsent Phasmalist (`Necromancer`) | II `_19E_UniEntropieschuelerin` 19, III `_28E_UniEntropiemagier` 33 | Eclipse Robes, Hood, Gloves, Boots; Warden's Dagger | Kata's Lost One Warrior (II) / Mage (III), Reanimate, Death Spark, Drain Life / Chaos Nova, Ward, Mage Armor (III) |
| Unsent Soulspeaker (`Soulbinder`) | III `_33E_UniEntropiemagier` 33, IV `_45E_Sunborn01Mage` 40 | Eclipse Robes, Cloak, Gloves, Boots + Pauldron, Vambraces, Greaves (cosmetic); Warden's Dagger | Lost One Knight (III) / Lich (IV), Reanimate / Revenant, Deaththunder / Deathstorm + Death Spark, Ward, Mage Armor (IV) |
| Unsent Squire (`Squire`) | I `_10E_Bandit04` 10, II `_20E_BanditDUPLICATE002` 20 | Mail, Helmet, Greaves; EGO steel 1H + steel shield or 2H | — |
| Unsent Warden (`DeathKnight`) | II `_20E_Bandit06Heavy` 20, III `_30E_BanditDessert01` 30, IV `_45E_Sunborn03` 40 | Half Plate, Horned Greathelm or Helmet, Gauntlets, Greaves; Warden's 1H + shield or 2H | Winter Skin (III, IV) |
| Warden-Captain (`Champion`) | III `_30E_BanditDessert03` 30, IV `_45E_Sunborn02` 40 | Plate Armor, Horned Greathelm, Gauntlets, Sabatons; Warden's 1H + shield or 2H | Winter Skin, Conjure Skeleton |
| Second of the Unsent (`Lord`) | IV `_45E_Sunborn04`, raised to level 50, Health offset × 1.6, EP 400 | Plate Armor, Crowned Helmet, Gauntlets, Sabatons, Warden's 2H; carries the Crown of the Second | Winter Skin (50), Lost One Knight, Reanimate; `ActorTypeBoss` |

Spell values are their winning ones (`arch-docs/magic`). Kata's summons have no conditions; EGO's Conjure Skeleton
tops out at a level-10 skeleton, hence Kata's ladder above tier I. Every caster gets `csWarlock`.

**The raised dead** placed in each camp (1–3) are Enderal's own undead at the tier's level, on vanilla/UCR races:
I `_08E_LostOne`, `_14E_LostOne`; II `_16E_LostOneBlackVer1`, `_20E_Skelett_Range1500`, `_20E_LostOne01Bow`;
III `_25E_Skelett02/03`, `_26E_LostOne01`; IV `_38E_LostOneLord01_Aggressive`, `_30E_LostOneDesert05`,
`_25E_Skelett03`. **Never a skeleton on Mihail's race** (Enemy Density's crash postmortems): `01` refuses one, and
did: `_40E_SkelettGhost_Range1200` wins on that race in the full load order (Lost Ones Revised).

**The Lost One Lord is our own copy, `ZNC_LostOneLord 0xE8E`** (2026-12-07 night, curator: "the Unsent Skeletons are
dropping Selna armor set pieces. stop this."). Enderal's `_38E_LostOneLord01_Aggressive 04807D` takes its inventory
from its template `_38E_LostOneLord01_Range1200 13CA4B`, which carries **Selna's Vizor** (`_15E_HSet_SelnasVizor
034920`, one piece of Enderal's Selna set, meant to drop from a Lord or two). The Unsent place that Lord in tier-IV
camps (5 refs), raise it at the tier-IV rites (`ZNC_RisenT4`) and in Zen's waves (`ZNC_ZenSummons`), so the Vizor
dropped again and again. The copy (`tools/undead_copies.py`, table `roster.UNDEAD_COPIES`) is the winning record
(UCR's EGO patch's) without the Inventory template flag and with the template's items minus the Vizor (left: `090A15`);
death item and outfits stay the template's (asserted), everything else still comes from the template. `01` writes it
and puts its FormKey into `records.json`'s `undead`, so `03` and the FormLists use it. No other undead the Unsent use
carries a Selna piece (scan over `01`'s load-order chain: items, inventory templates, death items, outfits, nested
leveled lists). On the curator's existing saves, a Lord already placed in a visited camp may keep the Vizor in its saved
inventory, and a dropped one stays where it lies.

## The gear (`tools/gear.py`, `build_gear.py`)

21 armor pieces and 11 weapons as our own records (`ZNC_*`) on two mods' meshes (`gear.MODS`):

- **Ebonwraith:** the knights' Mail / Half Plate / Plate Armor, Winged Helmet, Horned Greathelm, Crowned Helmet (the
  Lord's), Gauntlets, Greaves, Sabatons, Shield and 11 weapons; the acolytes' Tunic and plain Hood; the Lord's crown.
- **Eclipse Mage Outfit:** the necromancers' and soulbinders' Robes, Hood, Cloak (a hooded cloak, the soulbinders'
  head piece), Gloves and Boots (every caster's), and the soulbinders' shoulder, arm and leg plates (biped slots
  57/59/60).

Each piece sits at one EGO tier (EGO's winning ladder, ArmorBalance's scan): heavy cuirass Mail 39.1 (Fine Steel) /
Half Plate 44.7 (Starling) / Plate Armor 52.8 (Endralean Plate); light Tunic 23.9 and Hood 13.1 (Thief), Robes 27.0,
Hood and Cloak 17.1 (Assassin), Gloves 10.1 and Boots 9.3 (between the two); heavy helmets 20.1–28.8, gauntlets
18, greaves 12.6, sabatons 21.6, shield 43.6. The three plates are cosmetic: clothing with no armor, Prophecy Armor
Sets' `EXTRA_STATS` shape. Weapons are at Starling's values (sword 18, mace 22, greatsword 31, warhammer 36), with
Starling's speed/reach/stagger. Ebonwraith's own numbers were Skyrim's (its robes, 38, beat every light cuirass in the
list); Eclipse's are clothing with no armor. Keywords are Enderal's (`ArmorLight`/`ArmorHeavy`, slot, material,
`VendorItemArmor`; `WeapTypeMelee`, which EGO's perks read). Lootable from corpses; not craftable or temperable (no
recipes).

**Kept apart from the Deathbinder** (curator 2026-11-29: "keep our Prophecy set unique"). Prophecy Armor Sets'
Necromancy set is Ebonwraith's Robes, Gloves, light Boots, Crowned Hood and Mask (`crownedhelmethooded`). None of them
is in `gear.py`. Nor is Ebonwraith's Hooded Helmet (`hoodedcrownedhelmet`): renders show it is that same crowned
hood worn over a helmet. The first build had dressed the necromancers in those robes, gloves and boots, the
soulbinders in the crowned hood and the Lord in the mask, so the set's look would have been common loot.
The casters moved to the Eclipse Mage Outfit (free since the Sorcery set moved to Desert Trader that morning; under
Pretty only one Enderal NPC wears its robe). The Lord moved to the Crowned Helmet, a plate helmet under the same
spiked crown, worn by him alone; the champions moved to the Horned Greathelm. The Unsent and the Deathbinder share
no mesh (checked against every model path of both plugins).

**Belts.** Ebonwraith 2.0 points every belt at a paid Creation Club texture Enderal lacks (BGSSSE050 Daedric Mail,
purple in game); its other Creation Club textures (BGSSSE025) ship with the list. `tools/04-build-belts.py` paints one
texture per Ebonwraith body piece the Unsent wear (Tunic, Mail, Half Plate, Plate Armor) over that piece's belt UV
islands with Prophecy Armor Sets' belt painter (each piece's belt has its own UV set). They are leather all over
(no metal islands picked yet). Swapped in by model alternate textures on the worn models and the ground model, **both
sexes**. The Eclipse pieces need none.

## The camps (`tools/02-plan-camps.py`, `03-build-camps.py`)

Planned with Zenderal - Goblins' reader and clearance rules (imported), on Enderal 2.1's masters plus every enabled
plugin up to `PG_1.esp`:

- **Site:** a flat walkable navmesh triangle outside Ark, the star city, the intro/temple regions, the tropical idyll
  and the Isle of Kor (deserts, Fogville and the Crystal Forest are open); 9000 units between camps; Enemy Density's
  quest clearance (3000 from quest/trigger/scene refs and persistent NPCs); 3500 from any Goblins pack or Enemy
  Density group; 1500 from any creature; Goblins' road, water, waterfall, people, farm-animal and settlement-marker
  clearances.
- **Tier:** the median level of the hostile NPCs within 9000 (`_NNE_` EditorIDs, at least 4): below 13 → I, 25 → II,
  38 → III, else IV; **no camp below local level 6** (the start area: tier I's casters are level 12). Placed scarcest
  tier first (IV, II, I, III). Targets 8 / 10 / 9 / 7; placed **8 / 10 / 9 / 4**: the high mountains rarely have the
  flat patch a camp needs.
- **Layout** (`roster.PROPS`, from Enderal's own camps: "Bandit Camp" cell -36,-6 and the Wild Mage Camp): a ritual
  ring `_00E_Beacon_SphereCircle_Ruined 14F4AE` with six floor candles, an open coffin, bones and a candle light;
  a burnt crucified corpse behind it; 360 units on, a campfire (`Campfire01LandBurning`, scale 0.78, with
  `LightCampFire01` 115 above, as Enderal's bandit camp), two sit markers, three ground bedrolls, firewood and the
  tier's lootable chest (`0?E_ChestSmall02Beute01*`). The whole layout turns to a random heading (12 tried); the
  ring shrinks (× 0.75, × 0.55) before it is dropped; every prop stands on walkable navmesh; flat props (ring,
  coffin, bedrolls, chest, firewood, bones) lie on the ground's fitted plane up to 15° (ProphecySets' verified
  rotation convention), the rest stay upright within a height tolerance. 25 camps got the full ring.
- **Members** stand round the ring (300 units, raised dead 220), facing it, on Enderal's camp package
  `_DefaultSandboxEditorLocation512 01B217` (it is what sits bandits at the fire and sleeps them in the bedrolls).
  Plain temporary refs: they come back with the engine's cell reset, like Enderal's own.
- **Refs** go into the cell their position is in; each touched cell's header (and its group files) and the WRLD
  header are forwarded from the last overrider, exactly as Goblins / Enemy Density do.

Camps on 2026-12-09 (nearest map marker; `tools/camps.json` lists each with its marker distance; five re-sited on
2026-12-08 and three off cliff edges on 2026-12-09, see *Even ground* below):

- **I (8):** Borek's Farm (2), Dragon Aerie (2), Lighthouse of the Western Cliff, Myrad Tower, Farmers Coast, Sawmill, Thur.
- **II (10):** Castle Firerock, Firerock (2), Icecrack, Lighthouse of Firerock, Shipwreck, Smuggler's Harbor, Tower Encampment, Vatyr Encampment (2).
- **III (9):** Deep Diggers' Gouge, End of The Journey, Fortress Rockwatch, Moonglow Meadow, Old Cabin (2: the former Crossroads and Bone Farm camps), Old Darkesh, Old Uskasarak, Stonepath.
- **IV (4):** Excavation Site (2), Old Iniath, Shipwreck.

### Even ground (2026-12-08, `vyn_terrain.py`, `02 --revise`)

evLRise (Discord, 2026-12-07 22:24): *"No ground at ritual circle. The ground is missing at the ritual circle next to
the Vatyr encampment between the dark valley and farmers coast. NPCs are swimming in water"*, with a screenshot of the
violet circle and its candles on a lake. That camp (tier II, cell [-6, 10], centre (-22997, 42389, 106)) stood on a
**swim navmesh**: the planner laid every prop on the walkable navmesh and compared its height only with the cell's
water level (the default marker reads as 0), and the lake's navmesh lies at 106 over LAND at -519. The curator: move it
to solid ground, and *"make sure all ritual sites are on even enough ground and space"*.

What `02` does since (constants at the top of the file, helpers in `main`):

- **Judged as built.** Each camp is copied, its circle relaid (`relay_ritual`, the candles and bones as 03 builds them)
  and its props settled onto Enderal's LAND (`as_built`): `vyn_terrain.Terrain().z` is the bilinear LAND height from
  `reference/base` (orientation verified against navmesh vertices; 2.0 = 2.1 in the camp cells, no mod LAND there).
  The navmesh is not the ground: it floats on lakes, cuts under bumps and sits high on statics.
- **Faults that re-site a camp** (`site_fault`): over water (LAND under the water level + `WATER_UNDER` with the navmesh
  more than `STATIC_GAP` 40 above it); a tree trunk within `TRUNK_CLEAR` 120 of the centre; a circle that does not fit;
  uneven ground, read as the ring's props (within `CIRCLE_R` 230) spanning more than `RING_SPREAD` 80 units of height,
  the camp more than `CAMP_SPREAD` 160, or a terrain camp's props/members off the LAND past `UNEVEN_TOL` 40 (the circle
  area, a quarter of the points, or any point past 100). A camp whose centre stands on a static (`STATIC_GAP`) is read
  by its spreads only. Candidates: the fresh pool of the camp's tier nearest first, then the neighbouring tiers' bands
  (the lineup keeps its tier), then at 3/4 of `SITE_SPACING`; a candidate must be even (`CAND_SPREAD` 48 / 120), every
  prop within `GROUND_TOL` 24 of the LAND, none in a trunk / fence-wall-road piece / rock, its circle fitting; the camps
  that must move (water, trunk, circle) pick before the uneven ones.
- **Settled** (`settle`): every other camp's props are set down on the LAND's plane under their footprint (flat kinds
  re-tilted, their yaw recovered from the stored rotation), props in a trunk, a fence/wall/road piece, a protruding rock
  or on rough ground are dropped, buried members lifted. This run: 147 props set down, 15 dropped (6 in trunks, 7 rough
  ground, a fence piece, a rock), 6 members lifted.
- **Saves.** A ref moved more than `REID_TOL` 24 gets a new FormID and its old one is retired (`retired_refs` in
  camps.json; 03 adds them to its used set and never hands them out: a save keeps a placed ref where an earlier build
  had it, see CLAUDE.md). This run retired 197 refs (the five camps' plus 24 settled props) and placed 0 new
  ones: `REF_BLOCKS` now `0xA00–0xDFF`, `0xF80–0xFFF`, `0xF1F–0xF7F`, `0x8B0–0x8EF` (the last is the top of the gap
  between the gear records, to `0x870`, and the belt texture sets / NPCs from `0x8F0`; never give a record an ID there).
- **`--revise` keeps the live plan.** A fresh plan no longer reproduces the shipped one: the committed code rerun on the
  2026-11-29 dump gives 30 camps with 21 of 31 centres matching (the committed plan came from other inputs), so a fresh
  run would re-ID every camp. `02 <all> <cache> --revise` loads camps.json as the plan, skips placement and `plan_zen`
  (zen.json, the retired outdoor arena, stays as committed; a fresh run had overwritten it, restored from HEAD), skips
  `assign_chests` (a moved camp's chest takes its predecessor's document, the others keep theirs), and only re-sites and
  settles. **Always revise the live plan; never run 02 fresh on it.**
- `03`: the retired set; a cell whose last overrider only places refs and has no cell header (`mihailRavensInEnderalesp`
  at `001FC2`) is skipped when the header is forwarded.

The five camps re-sited (their old refs retired):

| camp (tier) | fault | was | now |
|---|---|---|---|
| Vatyr Encampment (II) | over water: LAND -519 under a swim navmesh at 106 | cell [-6, 10], (-22997, 42389, 106) | Vatyr Encampment, cell [-7, 9], (-28437, 36949, 191), a tier-I band spot, local level 10 |
| Cliff Camp (I) | a tree trunk at the centre | cell [-10, -12], (-38496, -46411, 3003) | Dragon Aerie, cell [-15, -14], (-60565, -56448, 2844) |
| Lone Tower (III) | a tree trunk at the centre | cell [-38, 26], (-154624, 108608, 121) | Deep Diggers' Gouge, cell [-24, 19], (-98052, 78626, 29212) |
| Honeybrewery at the Upper Farm (II) | uneven: the ring's ground spans 98 units of height | cell [3, 9], (15723, 40299, 5977) | Tower Encampment, cell [-18, 6], (-69717, 27691, 2691) |
| Collapsed Path (II) | uneven: the ring's ground spans 85 units, the camp's 175 | cell [10, 5], (43343, 21749, 5117) | Castle Firerock, cell [8, 18], (33724, 76344, 194), a tier-III band spot, local level 30.0 |

The other 26 stand: 7 on statics (East Wind Tower, Icecrack, Myrad Tower, Bone Farm, Old Miskahmur, Crossroads, Old
Uskasarak: the navmesh is the walkable surface there, spreads within the thresholds), the rest on LAND within 40 units
after settling. Built (`03`): 31 camps, 192 actors, 853 props + 31 floating dead in 41 cells; deployed to Patch
Collection and the standalone mod 2026-12-08 00:06. Unverified in game.

**Placed water (2026-12-08, later).** The curator found tier-I Thur (cell [-15, 4], near (-59435, 18880)) *"in the
middle of a lake, which I told you to move"*, then: *"no Ritual sites should be in bodies of water"*. Enderal's ponds
and mountain lakes are **placed water**: an ACTI with a `WaterType` (`Water1024`, bounds ±512, scaled and turned),
not the cell's water level, which was all `site_fault` knew. `placed_water()` now reads every winning ref of such an
ACTI in Vyn (deleted / initially disabled ones, flags `0x820`, dropped) and `water_over()` faults a camp whose centre
or any point lies under one's surface (`WATER_MARGIN` 96 round its bounds); `in water` re-sites before the other
faults. Thur stood under `01D799:Skyrim.esm` (surface 3352, LAND 3256) and moved to Old Ruin, cell [-15, 3],
(-59208, 14214, 3858), tier I, level 10, its floating dead `0x8EA`; 35 more refs retired (232 in all). Over the
rebuilt plan no camp stands under placed water; every camp is at least 78 units above its cell's water.

**Cliff edges (2026-12-09, `cliff_at` / `cliff_fault` in `02`).** A tester: an Unsent ritual site *"west of the
crossroads around the Crystal Forest"* sat so close to the mountain edge that its enemies fell over it (no screenshot,
camp not named). The Crystal Forest is `KristallwaldRegion 12ECF1` (X -150000 to -116000, Y 35000 to 80000); the
Crossroads map marker stands on its west edge at (-147618, 75692, 12003). Only one camp lies west of it: the tier-III
**Crossroads** camp, cell [-38, 16], (-154496, 69461, 10859), 9281 from the marker to the south-west. It stood on a
mountain static 3608 above the LAND; walking its navmesh out from the centre, the walkable ground ended 128-384 units
away over half the circle (north-east round to south-west) with nothing below for 6000 units and the LAND 3000-4300
down. All 8 of its points (centre + 7 members) were within 448 of that edge. The 2026-12-08 rules could not see it: a
camp on a static is judged by its spreads only, and its ring and camp were flat (45 / 80).

`02` now walks the navmesh (every triangle but swimming ones, roads included) out from the centre and each member in
24 directions to `EDGE_R` 448: where the surface at the walked height (-250 / +300) ends, does not come back within
`EDGE_RUN` 512 (else it was a rock or a trunk) and the navmesh / LAND there lies more than `EDGE_DROP` 400 below, that
is a cliff edge. A camp whose centre or more than a quarter of whose members have one is `at a cliff edge`, re-sited
after the water faults and before the others; candidates and the final check run the same test. Over the live plan it
flagged three, all re-sited with new FormIDs:

| camp (tier) | fault | was | now |
|---|---|---|---|
| Crossroads (III) **= the report** | 8 of 8 points within 448 of a drop, nearest 64 from a member, 3579 deep | cell [-38, 16], (-154496, 69461, 10859) | Old Cabin, cell [-12, 16], (-47814, 67632, 8774), level 25.5 (no even, edge-free tier-III spot was left in the west: the nearest is 106697 units east) |
| Bone Farm (III) | 4 of 7 points, nearest 128 from a member, 897 deep (a 1000-1400 fall to its south-west) | cell [-22, 13], (-89088, 55979, 10466) | Old Cabin, cell [-15, 16], (-60928, 65685, 10517), level 26 |
| Old Uskasarak (III) | 5 of 8 points, nearest 224 from a member, 1690 deep | cell [7, 0], (30763, 1963, 14213) | Old Uskasarak, cell [6, 0], (25365, 3797, 12461), level 25 |

Bone Farm is east of the Crystal Forest, so it does not fit the report's directions, but the same fall waited there.
Below the threshold and left: Moonglow Meadow and Icecrack (one member each near a 500-unit drop). 108 refs placed new,
339 retired in all; the old ID blocks were full, so `03`'s `REF_BLOCKS` took `0x878–0x8AF` and `0x980–0x9BF` from the
tops of `build_npcs`' MISC and NPC blocks (now `0x861–0x877` and `0x900–0x97F`: 7 and 74 spare). Built (`03`: 31 camps,
193 actors, 853 props + 31 floating dead in 43 cells) and deployed to Patch Collection and the standalone mod
2026-12-09. Unverified in game.

## The ritual circles (2026-12-04, `tools/build_ritual.py`, `05-build-ritual-assets.py`)

Curator: "can we place ritual sites? like pentagrams on the ground where the Unsent are trying to raise an undead?"

**Rebuilt the same evening.** The first build stood a glowing pentagram mesh on each camp's metal ritual ring; in
game it read as "a tiny little metal circle". Curator: "make sure they are attached to the ground and have candles
placed around them and a Skeleton levitating in the middle of them with magical effects, it needs to look like we
are interrupting a ritual of raising the dead".

- **The painting:** an inverted pentagram in dried blood (generated distance fields: wobbling strokes, pools,
  spatter), two rings, and eight glyphs cut from Enderal's own floor rune (Eldritch Blood Marking,
  `meshes\enderal\magic\eldritchrunemarked.nif`). `05` writes `RitualPentagram.dds` / `_g` / `_n` into the MO2
  mod, plus two meshes: `RitualPentagram.nif` (no longer placed) and `RitualPentagramLit.nif` (`0xE05`, now only Zen's
  floor and his ruptures).
- **On the ground = a decal.** A TXST with a Decal block (`ZNC_RitualDecal100/75/55/60 0xE80–0xE83`, alpha
  blended, no subtextures) placed as a REFR rotated (90°, 0, yaw) projects straight down onto whatever is under
  it (terrain, rock, floor), so it follows the ground. **A placed decal ignores the ref's scale**, so there is one TXST
  per ring size: width = 2 × 145 × the ring's scale (1.0 / 0.75 / 0.55; 0.6 for a camp that had no ring),
  depth 112 (±56 round its origin: `02` asserts the ground under the circle stays inside that).
- **The scene** (`02`'s `relay_ritual`, after the camps are planned; every camp and member stays where it was): the
  decal at the old ring's centre, 10 candles at r 165 on the ground's fitted plane, skulls and a ribcage just
  outside the circle, the coffin moved out of the circle to the first free spot 270–420 units behind it
  (100 clear of everything), a violet light `ZNC_RitualLight 0xE84` (r 320) at 120. `RITE_*` in `roster.py`.
- **The floating dead:** ACTI `ZNC_RitualSkeletonT1–T4 0xE01–0xE04` (Enderal's crucified skeleton mesh, `Tier`
  property, at the old circle refs `0xD67–0xD85`) hangs 95 units over the centre, bobbing 7 units
  (`TranslateTo` loop) in vanilla's `ReanimateFXShader 075272`, linked to its light by keyword
  `ZNC_RitualLightLink 0xE86`.
- **The casters hold it.** Every Initiate, Phasmalist, Soulspeaker and Second (53 in 31 camps) carries a linked ref
  to its camp's skeleton, keyword `ZNC_RitualLink 0xE00`. `ZNC_RitualScript` finds them with PO3's
  `GetLinkedChildren`. While one of them lives and fights, the rite runs: the lit light `0xE85` (r 640),
  `FXNecroTendrilRing 0EBEB5` on the ground, `DA10ReanimateTargetFX 107D9B` on the body, `MAGConjureReanimate`, a
  notification ("Kill the casters before the dead rise"), and the body rises 45 units over the rite. After 20 s the
  tier's dead rise at its centre ("Risen Predecessor": 1, tiers III–IV 2, from FLST `ZNC_RisenT1–T4 0xE06–0xE09`)
  and attack the caster's target; the floating body is gone (it rose). Every caster dead = "The rite is broken.":
  the body drops onto its back across the circle, its light goes out, and the rite is counted. A camp whose casters
  are not found for 15 s (corpses cleaned up) counts as broken too. One raising per visit; the cell's next load
  hangs a new body if the rite was not broken.
- **The crucified corpse counts a rite by hand (2026-12-08).** Curator: *"each ritual site has a Post with a corpse
  on it, make it an interactable that ticks off the Ritual site for the quest, we already encounter a site that didn't
  auto complete that site. which would bug the entire quest"*. Each camp's burnt crucified corpse
  (`_00E_Crucified_BurntCorpse_01 14DA95`, a STAT; no list plugin overrides it) is placed by `03` as ACTI
  `ZNC_RitualPost 0xE0E` (the same model and bounds, *Crucified Corpse*, prompt *Examine*, `ZNC_RitualPostScript`),
  its plain linked ref (no keyword) = the camp's floating dead. Examined: "This rite is already broken." once
  counted; "N of the Unsent still keep this rite." while a linked caster lives (not disabled) within `KEEP_RANGE`
  2500 of the post, each logged `ZNC ritual: ... still keeps the rite`; otherwise `ZNC_RitualScript.PostActivated`
  calls `Break()`, which lays the body down and counts the rite. `camps.json` and `roster.py` keep the STAT for
  planning; `03` asserts it and swaps the base, so the 31 refs keep their FormIDs (`build_ritual.post_record()`
  writes the ACTI).
- **A broken circle looped its `OnLoad` (found 2026-12-08).** `Lie(False)` sets the body down with `SetPosition` /
  `SetAngle`, which reload its 3D, and a broken rite's `OnLoad` calls `Lie(False)`: the Vatyr Encampment's circle
  `0xD76` (broken in the curator's save) queued 3,300 to 4,800 `OnLoad` stacks in each of the Papyrus logs of
  2026-12-08 21:28 to 22:10 ("Suspended stack count is over our warning threshold") whenever it was loaded, which
  slows every script in the game; a rite that never counted itself is a likely victim. `Lie` now moves the body
  only when it is not lying there already (`LiesAt`: 2 units, 2°).

### The violet sigil (2026-12-05, `tools/11-build-ritual-sigil.py`, `12-place-sigils.py`, `vyn_terrain.py`)

Curator, after a look at the camps: "the pentagram needs to be reworked maybe it should be Purple and have purple
flames / glow instead of just a decal on the floor".

**Round 1** (same evening) put the glowing painting on a flat quad inside the flame mesh, tilted to a plane fitted to
the ground and lifted clear of it. **Round 2** (curator's screenshot from the Western Cliff camp, a sloping beach:
"the pentagrams don't sit well on the fground texture / mesh"): a rigid quad cannot follow a curved ground; it hung
over the low side, and the sigil's flames stood as one white cloud over the whole circle. Now:

- **The glow is a decal** again, a second one over the scorch: TXST `ZNC_RitualGlyph100/75/55/60 0xE0A–0xE0D`
  (one per ring size, as the scorch; width 2 × 145 × the ring's scale) with a **glow map**, the way SureAI's own
  glowing decals are built (`DecalRuneFire 06051D` and Enderal's `_00E_A2_ChaosruneDecal 0EEE69`: glow = the
  painting; `DecalFalmerGlow01 0B9E1F`: alpha blended with a glow map, our flags). The engine projects it onto
  whatever is really under the circle (terrain, rock, floor, whatever a landscape mod made of it), so it fits the
  ground as the blood decal did. Textures from `11`: `RitualSigil.dds` (two rings, the star, five tip circles, `05`'s
  eight glyphs, violet, alpha with a halo), `RitualSigil_g.dds` (the glow map **carries its colour**, violet
  (0.48, 0.08, 0.92) at the halo to (0.72, 0.36, 1.0) in the lines: a decal has no emissive colour or multiplier of
  its own), `05`'s flat normal. Refs `0xFA2–0xFC0`, on the scorch decal's own placement (`build_ritual.glyph_prop`).
- **The scorch** `ZNC_RitualDecal* 0xE80–0xE83` (`RitualScorch.dds`: round, ragged soot, a violet cast at the rim)
  **leaves the pentagram's lines unburnt** (its alpha × (1 − 0.9 × the glyph's)): two alpha-blended decals in one
  spot draw in an order no record sets, so the soot can never cover the glow, and a circle whose glyph is gone shows
  the pentagram as pale lines in the soot.
- **The flames** (MSTT `ZNC_RitualSigil 0xE8B`, `meshes\Zenderal\Necromancers\RitualSigil.nif`, `11`): Enderal's own
  fire volume `bfxfirevol01_rhalata.nif` (FS, `E - Meshes.bsa`), its particle systems, controllers and shaders
  SureAI's:
  - the emitter shape (`EmitGeo`, hidden: `11` asserts it, a decal would paint onto a visible one) is a band of 48
    equal rectangles round the **double ring** (r 127–136, equal triangle areas so the flames spawn evenly). Round 1
    burned them along the star's lines; a decal's turn in game is not something a record fixes (the texture's
    orientation inside the projection box is unmeasured), and a ring needs no alignment with the star;
  - the flames (`PCloudFire02`: radius 9 ± 3, speed 16 ± 8, life 0.9 s, 140 a second, cap 170, gravity 45 world-up)
    and the slow columns (`PCloudFire`: radius 18 ± 6, life 1.6 s, 24 a second, cap 60) take FS's violet palettes
    (`GradVioletFlame`, `GradVioletBright`);
  - the puddle, wisps, `Plane01`, the editor marker and round 1's glow quad are off the tree.
  Bounds −12…60 high, looping fire sound `FXFireMedium01LPSD 0DDE3B`. Refs `0xF83–0xFA1`, scaled to the ring
  (1.0 / 0.75 / 0.55 / 0.6).
- **Placement of the flames** (`build_ritual.sigil_prop`): the ground under the painted disc (r 138, a sample every
  12 units) is the higher of the camp's navmesh plane and base Enderal's terrain (`vyn_terrain.py` decodes VHGT from
  `reference/base`, FS's cell first; landscape mods are not read); the sigil sits **on** the plane fitted to those
  samples (round 1 lifted it clear of every sample: up to 14.5 units of hover). The flames rise out of the ground
  where it bulges over the plane. Widest gap between the plane and the ground, either side: Honeybrewery 10.6,
  Borek's Farm 7.8, End of The Journey 6.6, Old Iniath 5.4; most camps under 4.
- **Each camp's props**, in order: decal, glyph, sigil, then the rest. `02` (`relay_ritual`, also for a plan read
  back: adds what is missing and refreshes the sigil's placement) and `03` carry them; `12` brought the current
  build up to date without rerunning `03` (adds, moves, relinks; a second run changes nothing).
- **A broken rite puts it out:** the skeleton links to its light (`0xE86`), its sigil (`ZNC_RitualSigilLink 0xE8C`)
  and its glyph (`ZNC_RitualGlyphLink 0xE8D`). `ZNC_RitualScript.Lie()` (on the break, and on load once broken)
  disables the light and the flames (with a fade) and the glyph. **A decal the engine has already painted stays
  until the cell is loaded again**, so the glow goes on the next visit (the saved disabled ref is never painted);
  the pale lines in the scorch remain.
- **PG Patcher** skips `*\zenderal\necromancers\*` (blocklist added the same day).
- **Built and checked:** the plugin round-trips through Spriggit with all 1,089 placed refs identical (base,
  position, rotation, links); the script compiles. **Unverified in game:** that a placed decal's glow map glows
  (SureAI's rune decals say it does), the glow's strength under ENB, the ring of flames' look and density, whether the
  world-space flames follow the ref's scale on the smaller rings, the glyph going out on the next visit, the fire
  sound's level.

### The Unsent (quest) and the rift (`ZNC_RitesQuestScript`, `ZNC_RiftScript`)

Curator: "A copied Enderal hall, but have this be a portal that opens once you've finally killed the Second Unsent
for the last time. this is if you interrupt all Rituals".

- **Quest** `ZNC_Rites 0xE87` (start game enabled), **The Unsent**, a Side Quest since 2026-12-08 (curator: "its own
  quest not 'misc'"; was Misc, named The Unsent's Rites; Enderal's own side quests FS_NQ01 on are `SideQuest`; the
  dialogue-only lore quest `0xEC0` shares the name but never shows in the journal): the first broken rite starts it (stage 10, objective
  "Break the Unsent's rites: n/31" from globals `ZNC_RitesBroken 0xE88` / `ZNC_RitesTotal 0xE89`; the script sets
  the total from `RITES` at every count, since a save keeps a global's value).
- **The rift:** ACTI `ZNC_ZenRift 0xE8A` ("Rift to the First", Dawnguard's portal door mesh
  `Effects\FXDA14PortalDoor.nif`, ×1.6, with the lit light and a dark burst) opens once the 31st rite is broken
  **and** the last Second of the Unsent is dead, whichever comes last (since 2026-12-06, below): 140 units behind
  his body as the player sees it, facing them, on the ground under that point (`ZP_Aim.GroundBelow`), so looting
  the body never walks the player in. Stage 20, objective "Step through the rift where the last Second fell" with
  the rift as its target (alias 0). Before 2026-12-06 it opened 140 behind the last broken tier-IV circle; that stays
  as the fallback when there is no body.
- **Through it:** the player **walks into** the rift: the portal mesh has no collision (vanilla's and the loose
  *Summoning Portals VFX Edit* copy alike), so the crosshair never finds it and it can never be activated. While
  loaded, `ZNC_RiftScript` checks every 0.5 s; it arms once the player has been 220+ away (so arriving beside it
  never sends them straight back) and sends them within 90 (`OnActivate` stays, for the console). Outdoors it sends
  them to the hall's entry marker (`0x80B` in `Zenderal - Necromancers Hall.esp`, `HALL_ENTRY` in `ZNC_RiftScript` and
  `build_ritual.py`, looked up by file, so this plugin does not master the hall; without the hall plugin it says
  "The rift will not hold yet."), leaving an XMarker where they stood (`ReturnPoint`). Inside the hall the rift
  `0x80E` leads back: 160 in front of the outdoor rift, or
  to `ReturnPoint` if there is none, or with neither (came in by the console) to the real Sun Temple (until
  2026-12-06 it said "The rift leads nowhere." and left the player in the hall). Zen's death sets stage 30
  (quest complete; the log entry carries `CompleteQuest`) and opens the rift back (until 2026-12-07 night it opened
  the hall's exit to the Sun Temple instead: Hall of the First, below).

### The Second at the last rites (2026-12-06, `ZNC_RitesQuestScript`, `ZNC_RitualScript`)

Curator: "when the player has only 5 left have the 2nd of the unsent teleport in (use a summon effect) and when you
"kill" him he teleports away. on the last Ritual in the quest to complete have the 2nd of the Unsent die and it Opens
a portal to the First of the unsent boss room".

- **When:** `SECOND_FROM` = 5 rites or fewer left (`ZNC_RitesTotal` − `ZNC_RitesBroken`), no rift yet. A rite
  kindling (a caster starts to fight: `ZNC_RitualScript.Kindle`) calls `RiteKindled`; one Second at a time (one still
  at another rite leaves first).
- **Who:** a fresh `ZNC_LordT4_1 0x934` each time (placed by script, deleted when he goes), so he comes at full
  Health; he is in the TrueHUD boss ini already. A tier-IV circle's own Second **stands down** while this phase is on
  (the rite script disables him on its first tick, before the camp fights), so there is never a second Second; if he
  is already fighting when the rite kindles, he becomes this rite's Second instead (no summon).
- **The arrival:** 150 units out of the circle's centre toward the player (the body floats over the centre), on the
  ground there (`ZP_Aim.GroundBelow`), facing the player; placed disabled, enabled at alpha 0, then the conjuration
  portal (`DA07SummonTargetFX 107D96`, the summon art `SummonTargetFX 03F811` every Enderal summon uses), the summon
  release sound (`MAGConjureFire 03ADB5`) and a dust burst; he fades in 0.7 s later, ghosted until he stands.
- **Beaten:** quest alias 1 (*Second*, `Essential`) holds him, so a "kill" is a bleedout. The quest watches him every
  0.5 s; bleeding out or under 10% Health, he goes the way he came: the portal again, Shadowmere's ink, a dark
  burst, a 1.4 s fade, deleted ("Beaten, the Second of the Unsent tears a way out. He will be back."). He does not
  come back to that circle until it loads again (`FledFrom`, cleared by `CircleLoaded`). The player 8000+ away: he
  leaves quietly.
- **The last rite** (1 left when it kindles): alias 2 (*LastSecond*, mortal) and objective 15 "Kill the Second of the
  Unsent" pointing at him. He does not leave when the player does. His death and the rite's end in either order open
  the rift at his body (`Slain`, `RiteBroken`). If the last rite is broken without a fight (every caster killed
  before any fought), he comes to avenge it at that circle.
- **Old saves:** new aliases on a running quest are filled by `ForceRefTo` only; the trace line `in alias True/False`
  says whether it took. Under 10% Health he goes anyway, so a failed alias still sends him away unless a single hit
  takes him from above 10% to dead (the trace then says "died, though essential").
- **Log:** `ZNC rites: the Second of the Unsent (...) at ..., N rites left, last ..., in alias ...`, `the Second leaves
  ... (beaten | called to another rite | the player left)`, `the last Second of the Unsent is dead`, `rift opened by
  ...`; `ZNC ritual: the circle's own Second ... stands down`.
- **Testing:** `set ZNC_RitesBroken to 26` (5 left) and walk into any unbroken camp; `set ZNC_RitesBroken to 30` for
  the last rite (the console sets a global by its EditorID). Each camp's centre is `center` in `tools/camps.json`
  (`player.setpos x/y/z` in Vyn).

### The Unsent's lore (2026-12-06, `tools/build_lore.py`, `13-build-lore.py`, `14-install-unsent-voice.py`)

The curator asked for "some dialog to the other NPCs from the faction to add the factions lore, just clues nothing
fully spelling their intentions out" and "journals with lore about the Factions findings and their goals". What a
player can piece together, never said outright: they question the dead under Vyn; the dead are older than any record
and all tell one story (a dreamer they followed, a madness, a red sky, a climb at the end, never told what came
after); there were several such turnings, each with its one, each told it was the last; the dead thank the gods; the
Keepers burn the circles; the First walked that road and came back; whoever breaks the last circle is brought to him
(the rift). The word *Prophet* is never used: Enderal saves it for late in the main quest.

- **Lines.** Quest `ZNC_UnsentLore 0xEC0` (start game enabled, priority 100; BanditDialogue is 99, so these win for
  a member and nobody else hears them), nine topics: `Idle` (14 lines at the camp), `NormalToAlert` (3),
  `AlertIdle` (2), `CombatToLost` (2), `LostIdle` (2), `LostToNormal` (2), `NormalToCombat` (5), `CombatToNormal`
  (2), `Death` (4). Subtype codes read from Enderal's own topics (`ALIL`, `LOIL`, `COLO`, `LOTN`, `NOTC`, `COTN`,
  `DETH`; Enderal has no `AlertToNormal` topic). Every line asks `GetInFaction ZNC_UnsentFaction` and not Zen / his
  Echoes (their own lines); one idle line quoting the Second skips the Second himself; three `NormalToCombat` lines
  ("You. The dead described you well.") ask `GetIsID Player` on the **combat target**. Texts gender-neutral.
- **How often (2026-12-31, `ZNC_UnsentLineInfo`, `build_lore.LINE_DAYS` / `GROUPS` / `CHANCE`).** Until then every line
  was always valid, so every death, every notice and every idle tick got one. Now a line needs all three:
  - **nobody said it for 3 game days:** GLOB `ZNC_UnsentSaid<line>` (`0x950` + its slot, block `0x950–0x97F`) holds the
    game day it is free again;
  - **its group is not quiet:** GLOB `ZNC_UnsentQuietIdle` / `Fight` / `Death` (`0xECD–0xECF`): 3-6 real minutes after
    an idle line, 3-6 after any detection or combat line (one shared group), 5-10 after a dying one (the script
    converts by the `TimeScale` global, so waiting and sleeping pass it too);
  - **the roll:** 20 % a moment for idle and death, 12 % for the rest. Every line of a kind rolls for itself, so each
    asks the n-th root (`roll()`: death 5 %, idle 2 %). Low because a whole camp notices the player in the same second,
    before the script can shut the group. Six deaths in a row give one line about 3 times in 4, and never two within
    5 minutes unless they die in the same instant.
  Both globals are compared with GameDaysPassed (`ConditionGlobal`), as Enderal's own conversations do
  (`ArkBadegast_StartConversation 047D2C`). The Begin fragment sets them, as Zen's `ZNC_ZenBarkInfo`; log `ZNC lore: ...
  said by ...; its group is quiet for N min`. The engine's reset hours would not do: they are kept on the speaker
  (`ExtraSayTopicInfoOnceADay`). Idle lines also ask for the player within 2,500, so none is used up unheard.
  **What is said instead: nothing.** A line that fails falls through to BanditDialogue, whose lines ask for Enderal's
  `IsVoiceActor...` / `BanditVoiceFaction` factions, and the members are in none of them. The one exception, its
  CombatToLost for VT_Female_Bandit_02 (*"By the Prophet's ass... Fucking coward."*), is kept out by a blank answer
  behind ours, `ZNC_Unsent_LostHush 0xEFF` (no voice, no sheet row; `14` skips it). For the same reason the members have
  **no attack cries, pain grunts or death groans** (static reading of 2.1's topics, unverified in game); adding the
  matching voice-actor faction per voice type would give them, with two or three bandit phrases at a fight's start.
- **Retired lines (2026-12-10, back 2026-12-31).** Curator: "some dialog from the Unsent NPCs I want removing the Ai voice I used
  just doesn't sound good ... it's some of the death dialog", then picked Death02 *"So that's how... it ends..."*
  (`0xEF1`) and Death03 *"Now I'll... ask them myself..."* (`0xEF2`), both voices. `build_lore.RETIRED` skips them:
  no INFO, no sheet row, no recording-script line, so `14` never installs them again. They keep their place in
  `LINES`, because an INFO's FormID is its position (`ID_INFO0 + n`) and every installed `.fuz` name carries it:
  deleting the entries would have renumbered Death04 (`0xEF3`) away from its eight voice files. Death01 and Death04
  remain, Death04's `PreviousDialog` now Death01 (`0xEF0`). Their 16 `.fuz` per mod moved to
  `E:/Zenderal-backups/2026-12-10-necromancers-death-lines` with the old esp. **Back on 2026-12-31** with the
  re-voicing's takes, on their old IDs: `RETIRED` is empty and stays as the way to take a line out. The same
  `13` run moved the *Journal of a Soulspeaker* between two tier-III camps (chest copies `0x9D4` / `0x9D9` swapped in
  cells `02AD8E` and `02AE48`): `assign_chests` re-spread the tier after the 2026-12-09 cliff-edge re-sites, which
  the deployed build had not caught up with; a rerun swaps nothing.
- **Voice.** The members speak with the eight bandit voice types of their Traits templates (`voice_types()`: male
  MaleBandit, VT_Male_Brigand01, VT_BanditMale01/02/03; female VT_Female_Bandit_01/02, VT_Female_Brigand01). Sheet
  `dialogue/unsent-lines.csv`; `14` takes a male and a female take per line (`<INFO>_M` / `_F`, or `_<voice type>`
  for one voice) and installs it into every voice type of that sex; `--silent` put 288 placeholders (36 x 8) in
  place on 2026-12-06 so the subtitles stay up. File names follow Fog Wood's `voice_name`: the quest is cut to
  `znc_unsent` only where quest + topic pass 25 characters (Alert, Search, GiveUp, Fight, Death); Idle, Hunt, Lost
  and Won keep `znc_unsentlore` (checked against the installed files 2026-12-08).
  The sheet has a row per take (`voice` male / female, `voice folders` = the voice types' EditorIDs, which are
  Enderal's bandit voice names: only the voice records are called that, the members are not bandits) and `13` writes one recording
  script per voice, `dialogue/recording/Unsent_male.txt` / `Unsent_female.txt` (casting note `VOICES`, gitignored).
  The curator recorded all 72 takes the same day (`C:\Users\frien\Music\Zen boss\unsent`, .mp3; the first idle
  lines' male takes carry no suffix, which `14` reads as male) and `14` installed them over the placeholders: 288
  files, +6 dB speech (two short takes capped at x3.0, +5.6 / +5.8 dB), each line's male take identical in the five
  male folders, the female in the three female ones. Placeholders backed up in
  `E:/Zenderal-backups/2026-12-06-unsent-voice-placeholders`. Audio not committed.
- **The SEQ file (2026-12-08).** Curator: *"non of the Unsent NPC dialog seems to be working"*. The plugin shipped no
  `SEQ/Zenderal - Necromancers.seq`, so a save that already had the plugin never loaded the dialogue of its
  start-game quests (Clockwork Thunder's sale, the Penny Ring); Zen's lines worked because the curator reached him by
  `coc` from the main menu, a new game. Files, names, voice types, conditions and the topics' categories were checked
  against the plugin and Enderal's bandit lines and are as they should be. `common.write_seq()` (run by `01` and
  `13`) writes every start-game quest that owns topics, `0xE1F` (Zen) and `0xEC0` (the lore), at the plugin's master count as index (07, 08 since Prophecy became a
  master on 2026-12-08: ship the SEQ with every plugin build that changes the masters);
  it ships from `data/SEQ/` with the manifest's `data` files. Backstop: `ZNC_RitesQuestScript.KickLore` stops and
  starts the lore quest once per save when the first ritual circle loads (the console's `stopquest` / `startquest`
  cure; the quest has no aliases or script), traced `ZNC rites: the Unsent's lines ... restarted once in this save`.
  Unverified in game.
- **Documents.** Eight BOOKs, two per tier, on Enderal's own note and journal models: I *Letter, Never Sent*
  (bloodstained), *Rules of the Circle*; II *Notes on the Questioned Dead* (journal), *Transcript of a Questioning*
  (torn paper); III *Journal of a Soulspeaker* (tattered diary), *On the Light*; IV *Orders of the Second* (rule 4:
  whoever breaks the last circle comes before the First), *Letter from the First* (signed "Z."). Each sits in a copy
  of its tier's camp chest (Enderal 2.1's `0?E_ChestSmall02Beute01*` verbatim, no list plugin overrides them, plus
  the document). **Each personal document lies in one camp only** (2026-12-08, curator: *"there's repeat copies of
  'letter never sent' which makes no sense"*; until then `assign_chests()` dealt a tier's two documents in turn, so
  four camps held the same letter): the tier's `CIRCULATED` document fills its other chests, *Rules of the Circle*
  in tiers I to III (with copies of the tier II and III chests, `0x9D8` / `0x9D9`, `EXTRA_CHESTS`) and *Orders of the
  Second* in tier IV; the personal ones are spread over the tier's camps in cell order. Now: I letter 1, rules 7;
  II notes 1, transcript 1, rules 8; III soulspeaker 1, light 1, rules 7; IV first 1, orders 3 (`13` asserts each
  personal document in exactly one chest). `02` calls it at the end of a plan; `13` builds the records and re-bases the 31 built chest refs.
- **Old saves:** a chest the player already opened keeps its stored contents; one not yet opened shows the document.

### Hall of the First (`tools/08-build-hall.py` → `Zenderal - Necromancers Hall.esp`)

Curator, 2026-12-04: first "Old Askamahn Throne Room" (from the shortlist `AltIshmartepL2`, `DesertAltAskamahnL2`,
`AltSherathL2`); after fighting Zen there, "I don't like the arena he's in"; then, from rendered views of seven
halls (a cut-away from above and two eye-level shots each, drawn from the winning meshes by a scratchpad renderer):
"A, Ice King's Hall". 2026-12-05: "I also don't like the arena, can you make a Cathedrals / church main hall but
make it dark a grim ?"; from rendered church candidates (Ark's Sun Temple Sanctum, Riverville's temple and others,
each as it is and darkened): **"A, the Sanctum"**. Both earlier builds' IDs are retired (Shape, above).

- **The copy** (the Pathless Hand's Honest Penny way, `src/PathlessHand/tools/penny.py`): a new interior cell
  `ZNC_ZenHall` "Hall of the First" holding a copy of Ark's Sun Temple, Sanctum `SuntempleSanctum 0BCB8C` (base
  Enderal 2.1, read from `reference/base-2.1.4.4`; Forgotten Stories only adds five `NobleChair01`s, which `08`
  asserts and leaves out) and of its floor navmesh `0D8F2B` (the nave, crossing, aisles, west stairs and undercroft;
  the upper gallery's 14-vertex scrap `0D8F2C` is left out). The nave runs 3,750 west to east with Malphas' statue
  at the east end. **1,003 objects copied** of 1,322 (91 IDs left; 1,096 before the crypt was sealed). Left
  out: the sealed crypt (below), the priests and guards, their idle markers, books, loot, containers, every furniture (pews, meditation
  mats, chairs, workbenches), the wooden scaffold (beams, their pits, loft rails), the light-shaft dust, clutter but
  the candles and sconces, potted plants, the undercroft's drapery and candles, editor markers, the two initially
  disabled refs, and the main quest's two failsafe trigger boxes (`_00E_MQ06_ConsecrationFailsaveTGBX`,
  `_00E_MQ10b_SC02_LishariFailsaveTGBX`). Each copy loses EditorID, location, owner and ref types; links between
  copies are remapped. Its own plugin: this ESL has ~120 IDs left.
- **Dark and grim** (the curator's words; previewed on the church sheet, then rendered from the built YAML): the
  cell's own light block, darkened from grey-gold daylight to a faintly red murk (`LIGHTING`: ambient 17/12/12, fog
  4,500), no `ShowSky`, no water, no region weather; the Sanctum's window, sun and fill lights left out; its 10 fire
  lights re-based on `ZNC_HallEmber 0x82D` (its `SolitudeInnFirePlacesDefault` copied, radius 300, colour
  `A8341C`, fade 1.6 for 2.5), and six more embers over the candle clusters at the nave's piers; the Order's 12
  banners hang **withered** (Enderal's own `_00E_Ark_BannerOrderWithered 0970E5`, as in the Ark tomb); music
  `_00E_Music_Dungeon_Crypts 0B366F` for the temple's.
- **The crypt sealed, the stairwells floored (2026-12-05 afternoon,** curator after the first fight: "lots of
  floating candles that don't make sense as they aren't attached to anything", "missing floor meshes where the
  benches used to be"**):** the nave's west end has a stairwell on each side of its central floor, running down from
  the apse to the undercroft; a railing guarded each and a pew stood over its east end, so with both left out the
  aisles ended in a drop. Now the stairwells are floored at nave level with copies of the aisle's own floor pieces
  one and two grid steps west (`FILL_*`: 10 placed, 6 spots already held SureAI's own; set 1 under the nave floor so
  SureAI's shows where they overlap), two interior walls (`SMdFWInSol02` ×1.4) close the space under that floor from
  the apse, and everything wholly below the nave floor (`CRYPT_Z` 1330: the undercroft and the stairs' lower half,
  103 objects with three of the six load doors) is left out with the navmesh over it (385 → 201 triangles, edges
  re-linked by the Pathless Hand's `navedit`). The floating candles had stood on the fire bowls (`WinterholdPit01`)
  round the scaffold's posts, left out with the scaffold; the bowls are back. Renders from the built YAML show both.
  The scratchpad renderer cost a round here: it applied a mesh's root-node transform, which the game ignores for a
  placed object (checked on Bethesda's `SMDAFloCon03` against its bounds), and drew false gaps between joint strips.
- **No door out, only rifts:** the three load doors left (`SHouseDoor01`; the other three were the crypt's) stay,
  with no teleport, no navmesh door link and a lock that needs a key nobody
  has (`Level: 255`, as Enderal's own YAML writes it: `RequiresKey` deserializes but reads back as 255); the
  navmesh's five door triangles are removed.
- **Entry** `0x80B` at the nave's west end (700, −6580), facing east down the nave; a `COCMarkerHeading`, so
  `coc ZNC_ZenHall` lands there too. **Rift back** `0x80E` 370 behind it at the head of the west stairs, facing the
  nave, with the rite's violet light: the player arrives beyond its 220 arming range. **Shut while Zen lives**
  (2026-12-07, curator: "the portal to leave should only be accessible once Zen is dead"): `ZNC_RiftScript.Send`
  in an interior asks `ZNC_RitesQuestScript.ZenBeaten()` (stage 30, or `ZNC_ZenDefeated` set) and otherwise shows
  "The rift will not open while Zen lives." and re-arms once the player walks 220 away (log `the way back is shut`).
  The outdoor rift still takes the player in.
- **Exit to the Sun Temple** (2026-12-06; curator: "we need to have a portal open to return to the Sun temple after
  the Zen boss fight, currently there's no way out"): `0x8F7`, the rift's ACTI at 1.6, 300 from his circle toward
  the entry (1870, −6580) on the nave floor past the crossing's step, facing the circle, placed **initially
  disabled**, with a gold light `0x8F8` (`ZNC_HallExitLight 0xACD`: the fire light at 520, `#FFD27A`, barely
  flickering) whose enable parent it is. `ZNC_RitesQuestScript.OpenExit` enables it from `ZenDead` (fade-in, the
  dark burst, "Zen is dead. Before his circle, a way back to the Sun Temple has opened."); on a save where he died
  before the exit existed, the rift back's first tick after its cell loads calls `CheckExit` (stage 30 or
  `ZNC_ZenDefeated 0xE1E` at 1). Walking into it (`ZNC_RiftScript` knows it by `HALL_EXIT` and arms it 140 out, not
  220: nobody arrives at it) runs `ToTemple`: the player is moved, with the real Sanctum's persistent west door
  `0BE5DF` as the anchor, to **in front of the real Malphas statue** (curator, same evening: "infront of the Malphas
  statue in the same room but in the actual sun temple"): (2320, −6580, 1480.8), 294 before the statue (2614, −6587),
  between the priests' kneeling spot `13DD5D` (2228) and the floor candles (2397+), on the Sanctum's navmesh with
  60 clear all round (nearest object an idle marker 76 off), facing the statue (91.4°). The first build landed them
  at the west door, where Ark's door `0BCB93` does. The dark copy gives way to the real temple in the same room. The
  rift back still leads to the outdoor rift. `08` asserts the exit's ID against both scripts' `HALL_EXIT`. Its three
  IDs came off the ledger's released list: floor and trim statics of an earlier build, nothing a save keeps.
  **Retired 2026-12-07 night** (curator, after the 21:36 fight: "after boss fight it teleported me straight out ... you
  need to be able to loot the body and leave at your own pace via the portal we had before, it should only be active
  as a portal after you kill Zen"). It faded in 300 from his circle on the line from the entry, armed once the player
  stood 140 away, and the walk to his body crossed it: the player stood in the Sun Temple 3 s after it opened. Now
  `ZenDead` never enables it and says "Zen is dead. The rift on the west stairs will take you back."; `ShutExit`
  disables it in a save where it opened (the rift back's first tick, `CheckExit`), and `ZNC_RiftScript` on the exit
  disables itself and sends nobody. The way out is the **rift back** `0x80E` at the head of the west stairs, the far
  side of the hall from the statue (curator: "the opposite side of the room from the statue on the stairs going
  down"), shut while he lives, unchanged in place; it leads where the player came in from (`Leave`: the outdoor rift,
  `ReturnPoint`, or the Sun Temple when they came by the console). The exit's records stay in the hall plugin,
  placed disabled.
- **Zen's circle** at (2170, −6580), on the crossing in front of Malphas' statue (2614, −6587), picked from the
  navmesh on a 15-unit grid (a scratchpad script): the crossing stands 38 over the nave in a step 180–200 west of it,
  so the circle sits east of the most open spot (320 clear, but on the step). 240 clear of every navmesh edge; the
  decal (360 wide, on the crossing's red rug) within 16 of flat. Zen `0x82C` (persistent, linked by
  `ZNC_ZenHubLink 0xE22` to hub `0x828`, facing the nave), the blood pentagram decal `0x82A`, a red light
  (`ZNC_HallCircleLight 0x82E`, radius 560), 12 candles, skulls and ribcages round it, two crucified dead flanking
  the statue (props slide to the nearest navmesh spot). 1,470 from the entry, so his intro line (1500) plays as the
  player arrives and looks down the nave.
- **His arena:** `ARENA` = 225 (`08` and `ZNC_ZenScript` share it; 540 on the Ice King's snow): every point within
  it is navmesh, within 38 of the circle (the step). Overhead, the crossing's arch pieces (`SMDAFloCon03`) come down
  to **222 above the circle** inside 225 (measured from the winning meshes with the scratchpad renderer), so `GroundZ` probes from
  `HALL_PROBE` = **180** above the circle there (300 on the snow would have started inside the arches and found
  their tops). `FloorOffset` still lands his dash, blink, summons and Echoes on the floor's height (the step). His
  flee (600) is clamped to 225 from the circle, so he flees less here than on the snow.
- `03-build-camps.py` places no outdoor arena any more (`ZEN_OUTDOORS = False`; `02` still writes `zen.json`).

## Zen, First of the Unsent (2026-12-04, `tools/zen.py`, `ZNC_ZenScript`)

Curator: "a special boss battle, voiced by me and rewarding an armor set and Relentless sword (Zen version, 1
handed)"; "several stages, once he gets to 25% health his health replenishes and his combat style changes, this
happens 3 times"; "Dark Hierophant spells ... a Hyper Aggressive moveset, and the ability dash like the Lightborn
bosses"; and the stages:

| Stage | Curator | Built |
|---|---|---|
| 1 | melee, buffs, absorbs most magic (high %, not immune), highly mobile, lots of dashing; 2026-12-05: "wield a Sword and Shield" | Relentless Zen and the Warden's Shield (`ZNC_DKShield 0x833`, in his inventory; stage 1's style defensive 0.35 so he blocks), Spell Absorb 70%, speed 130, weapon speed 1.3, dashes |
| 2 | ranged magic, 3 undead every 10 s (one every 10 s for one build, 2026-12-07 night: "too little now"); 2026-12-05: "Float up into the air and become immune, he floats up to where the Malphas statue is pointing in the centre of the arena", "spawns waves of undead and the Second of the unsent ... each time you kill the 2nd of the unsent it removes 25% of Zens stage 2 health" | sword and shield put away (prevent-equip), sheathed, **no spells at all** (curator, later 2026-12-05: "He should not cast anything while hes in stage 2"; his record and race carry none, the Dark Hierophant set is taken off and the script's bolts are stage 4 only); he **levitates** over his circle (below) and cannot be hurt (ghost). The enemies are the dead and one **Second of the Unsent** (`ZNC_LordT4_1/2 0x934/0x935`, TrueHUD boss bars) at a time, 3 s into the stage and 5 s after each falls; each slain sets his Health to 75 / 50 / 25% of the stage's, the fourth brings him down into stage 3. 3 dead every 10 s (8 standing at most). Each Second stands **warded** until the player walks into the one **mote of night** among eight motes over the fire bowls (below) |
| 3 | melee with clones of himself, area magic spawning round the area; 2026-12-05: "You added the pentagrams as AOEs, don't ever do this its not clear enough they damage you, instead there is a Dark hierophant AOE that was used in stage 2" | the blade again (no shield), 2 **Echoes** (`0xE11`, his face via Traits template, a non-playable copy of the sword `0xE21`, vanish to dust on death; a new set 15 s after the last falls; while one stands every blow **heals** Zen (the Echo bond, 2026-12-07 evening; a slain Echo healed him 25% from 2026-12-05 20:30 until then)), and every 8 s a **Retribution** volley (below) |
| 4 | a mix of everything; 2026-12-05: "undead spawning rapidly to a limit of 20 in total (just to help performance never go over this) have 3 clones of Zen spawn and the AOEs"; 2026-12-07: "also add the mote mechanic to stage 4 and have the shield of swords on Zen" | **warded** himself (the motes as in stage 2, 10 s windows), blade + spells, absorb 50%, speed 135, weapon speed 1.4, **3 Echoes** (a new set 15 s after the last falls; blows heal him while one stands), 3 dead every 4 s (one every 10 s for one build, 2026-12-07 night), a Retribution volley every 9 s, the bolt every 9 s |

- **Never more than 20 of his own** (`TOTAL_CAP`, every stage): the dead, the Echoes and a Second count together;
  nothing spawns past it. The dead's array holds 20 (a save's old 12-slot array is grown on load), and a shift deletes
  the fallen bodies with the living (twenty corpses a stage would pile up).
- **Where they appear:** `SpawnSpot`, 16 fixed points round his circle (110–480 out), picked at random but at least
  200 from the player (350 for a Second): navmesh triangle centres on his floor. `08` reads the table from the script
  and asserts every point is on the built navmesh, within 50 of the circle's height and 25+ from its edge (57+ as
  built). A first pick by a clear-floor raster put spots on the crypt's arches under the crossing; the navmesh is the
  truth. The old ring round Zen (160–260 at a random angle) could land in a pillar.
- **Retribution** (`_BL_NPC_OppressiveBarrierLeftHand 0x86B:Ghostlight.esl`, the light storm the curator saw in
  stage 2): a cone projectile whose impact leaves `_BL_OppressiveBarrierHazard 000842` (8 s, drops to the ground). A
  volley is two runes (`AoeVolley`): each RemoteCast from an `FXEmptyActivator` 200 over the floor (under the
  crossing's arches, 222) onto a second marker on it, the first on his target, the other 220–320 away; markers
  deleted after 2 s. The pentagram ruptures and their lit decal are gone from his script (`ID_LIT 0xE05` stays a
  record only because the retired outdoor-arena plan names it).
- **No glow (2026-12-05, curator):** `ZNC_ZenShader 0xE1B` is never played (stage 1/4, shifts, dashes, bolts, Echoes
  all had it); `OnLoad` stops a copy a save carries. The record stays.
- **10% taller (curator):** `Height: 1.1` on Zen and his Echo (`zen.py` `HEIGHT`, asserted).
- **The float (stage 2):** Malphas' statue (2614, −6587, scale 0.75) holds its left arm out level toward the nave;
  fitted from the statue's mesh, the arm's line crosses over his circle at about z 1964 (≈ 480 over the circle, 690
  of headroom there). He rises with `SetMotionType(4)` (keyframed: no gravity, the way SureAI's Father fight floats
  the Father) and a 150 u/s `TranslateTo` to hub + (0, 18, 325); then bobs ±8 at 10 u/s (`OnTranslationComplete`),
  turning to face the player; `SetDontMove`, his AI held (`HoldAI`, below) and a ghost throughout, still in combat.
  A hover that drifts 40 off is resumed (at most every 3 s); a save loaded in stage 2 puts him back up
  (`ResumeHover`). After the fourth Second he vanishes in the air and rises from the floor (the shift, below);
  `LeaveHover` / `ResetFight` give him `SetMotionType(1)` (Motion_Dynamic, what SureAI's Father fight ends its float
  with). **`SetMotionType(7)` is refused** (`Attempting to set an invalid motion type`, 16:20 log): the earlier build's
  landing never restored gravity.
- **The levitation (later 2026-12-05, curator: "floats up like he's walking on nothing is there no Levitating
  Idle"):** the first float played his standing/walking pose in the air. Now `Levitate`: the vanilla Nocturnal idles
  SureAI's `_00E_FS_NQR05_BossFight_FatherSC.Levitate` sends the Father (`IdleNocturnalEnter` + `IdleNocturnal_Rise`;
  Fog Wood's Lightborn rise the same way). In `mt_behavior`, `IdleNocturnalEnter` snaps the body to the 5 s Enter
  clip's first frame, sunk in Nocturnal's pool under the origin, and `IdleNocturnal_Rise` plays it up into the hover
  loop (IdleA), feet about 51 × Height over the origin, hence the float point 325 (was 375, which put his standing
  chest on the arm's line). He is sheathed first (both events are a wildcard of `mt_behavior`'s root
  `MT_RootBehavior`, the movement graph, which runs only sheathed: a drawn weapon's graph never sees them) and hidden
  (`SetAlpha 0`) for the first `RISE_HIDDEN` 1 s, while the body is still under his origin, inside the shift's dust.
  `SetDontMove` stops his AI walking him (the walk in the air). **SureAI's Father fight `StopCombat`s the Father
  while he floats; Zen stays in combat** so TrueHUD keeps his bar, so `KeepLevitating` re-sends the rise (at most
  every 7 s) when his weapon is drawn or his feet sit under 25 over his origin for two ticks, logging
  `ZNC Zen: levitates (<reason>; weapon drawn B, in combat N)`. Since the 17:00 build the ground rise is
  `RiseFromGround`'s (the shift, below) and is seen from the clip's first frame; `Levitate` (hidden 1 s) only re-sends
  the hover in the air. Log: `floats N over his circle ...; feet F over his origin, chest C from the arm's line`.
- **Boss bars (curator, same message):** never `StopCombat` at a shift any more (TrueHUD drops a boss bar when the
  boss's combat ends; the shift used to stop and restart it); `FightTick` restarts combat if it ever lapses. **The
  16:20 test: his bar vanished in stage 2.** TrueHUD (ersh1's source) adds a boss bar on a combat-start event with
  the player as target and removes it on combat-end; no distance, sight, ghost or restraint check, no Papyrus API.
  The log read `in combat 0` all through stage 2: `SetRestrained(True)` had ended his combat. Curator: "just set Zen
  to be technically still in combat even in the levitate state". So nothing restrains him now: `HoldAI` turns his AI
  off (`EnableAI(False)`, as SureAI's Rift talent holds levitating enemies) through each shift and stage 2, and
  `KeepCombat` (every tick, every stage) starts combat again the moment it lapses, with his AI on for 0.1 s if held;
  after three lapses with it held, his AI stays on for the stage (`combat lapsed N times with his AI held`). Every
  change of his combat state is traced (`combat state A -> B`). Whether `EnableAI(False)` keeps an actor in combat,
  and whether `TranslateTo` moves one with no AI (SureAI only translates actors with theirs on; `Rise` retries with
  it on and traces `no TranslateTo with his AI held`), is not known yet. The
  **Superseded by the 18:34 build** (the shift, below): he is restrained again, but only unseen in a shift and for a
  re-levitation, and his combat starts again `BAR_FADE` 2.5 s later. TrueHUD's source (`HUDHandler.cpp`, read
  2026-12-05): combat end calls `RemoveBossInfoBar(..., Normal)` at once, and a combat start while that bar is still
  fading is skipped (`HasBossInfoBar` is still true), after which the bar goes for good; a `TESHitEvent` on an actor in
  combat can add it back. So `KeepCombat`'s immediate restarts could never have kept a bar: it now waits `BAR_FADE`
  after a lapse (`LapseAt`). The
  Seconds of the Unsent (`0x934`, `0x935`) are in the boss ini (`zen.py` `second_ids`), so they get bars in his
  stage 2 and as the bosses of the tier-IV camps. `uBossBarMaxCount` is 3 in the list, enough for Zen + a Second.
- **Music (2026-12-05, curator: "can you make the boss music this. Stage 1 is the build up Stage 2 gets intense
  Stage 3 build up again Stage 4 Intense"):** Synthezx's "Broken Spirit" (Motion Array, the curator's licence; the
  full 1:37 version, the four short edits are separate mixes and unused). The audio is never committed:
  `tools/09-install-zen-music.py --src "<MA_Synthezx_Broken Spirit.wav>"` cuts it and encodes it with the Creation
  Kit's `xwmaencode` (192 kbps, 48 kHz stereo; Enderal's own music is xWMA, its "deceptive peace" record names a
  `.wav` and the archive holds the `.xwm`) into the MO2 mod's `Music\Zenderal\Necromancers\`, so a CI release has no
  music: install it with the tool. Measured: 140 BPM (a tempo comb on the spectral flux), bar lines at
  0.4166 + n × 1.7143 s (the downbeat transients of bars 18, 32, 50, 54; the tool re-finds each and asserts it on the
  grid). Every section ends in one bar of reverb tail before the next section's downbeat, so every loop runs
  downbeat → next section's downbeat and wraps tail → downbeat the way the track moves:

  | Stage | File | Section | Length |
  |---|---|---|---|
  | 1 | `ZNC_ZenStage1` | build-up A: its first note after the intro hit (4.70 s) to bar 18 | 26.6 s |
  | 2 | `ZNC_ZenStage2` | the drop, bars 32–49 | 30.9 s (18 bars) |
  | 3 | `ZNC_ZenStage3` | build-up B, bars 18–31 | 24.0 s (14 bars) |
  | 4 | `ZNC_ZenStage4` | bars 32–53, the climax bars 50–52 in it | 37.7 s (22 bars) |
  | defeat | `ZNC_ZenFinale` | bar 53's tail, the last hit (bar 54), the end | 6.0 s, once |

  First build −2.5 dB on everything: its loud bars sat 2.5 dB over Enderal's Prophet and Bloodthirst (loudest-quarter
  RMS −12.8 against −15.3 / −15.2 dBFS, decoded from `E - Sounds.bsa`). Curator: "music is too quiet needs to be
  double the volume I think". A plain +3.5 dB into the peak limiter made the build-ups 6 dB louder but the intense
  loops only 2 (mastered near full scale, limited 4.9 dB deep), so build-up and drop sounded alike (their ~5 dB step
  shrank to ~1.5). **Since 17:07:** the build-ups (before bar 32) take +3.5 dB and the intense part +7 dB (the step
  falls on bar 32's cut, which no loop crosses), through a tanh soft clipper (knee 0.6) and the limiter at −2.5 dBFS
  (−1.5 and −2 let xWMA decode samples at full scale; the tool asserts none). Decoded loudest-quarter RMS: stages 1/3
  −13.6 / −14.9, stages 2/4 −8.8 dBFS (first build −19.3 / −20.0 and −14.4). Records (`zen.py` `MUSIC`): one MUST per file
  (`SingleTrack`, `data\music\Zenderal\Necromancers\<file>.xwm`) and one MUSC per stage, `AbruptTransition` +
  `CycleTracks` like Enderal's arena and Bone Hunter types, fade 2 s, priority 22 / 21 / 20 / 19 (a lower number wins,
  so each stage outranks the last; Enderal's epic combat is 23, its arena 25, death music 1); the finale
  `PlaysOneSelection`, priority 18. No loop points (`LoopData`): whether the engine honours them is unchecked, so a
  type simply replays its track, and any restart gap falls on the quietest part of the tail.
  `ZNC_ZenScript.Music` puts the stage's type on the stack in `StartStage` (the fight's start after his intro line,
  and each shift's end, so stage 2's drop lands as he rises), the finale in `Defeat`, none in `OnDeath` /
  `ResetFight`, and the current stage's again in `OnLoad` mid-fight. It removes a type before adding it and removes
  the others after, so nothing stacks twice; logs `ZNC Zen: music N`.
- **The dash (2026-12-05, curator: "makes him have to redraw his weapon and seems to be very inconsistent on
  placement, try make this more fluid"):** the old rush ended in a `MoveTo` beside the target and the blink was one;
  a `MoveTo` re-inits an actor (weapon sheathed and drawn again: the redraw) and landed wherever the offset fell, and
  it was also the call that refilled his Health. Now `Glide`: a homing loop that every 0.05 s re-aims a
  `TranslateTo` (2600 u/s, facing the target) at where the move wants him now, under `SetDontMove`, never `MoveTo`,
  `SetPosition`, `SetAngle` or `SetRestrained`. The rush stops 110 in front of the target on the line from him and
  starts the power attack 240 out, so it lands as he arrives; the blink is two legs (170 to the target's flank, then
  130 behind its back) with a light attack on the second; the flee (stage 4) glides to its clamped point. Each logs
  `ZNC Zen: dash from N, lands D from his target, swung in flight B, weapon drawn B`. Only the shift and the leash
  home still `MoveTo` (hidden in dust, and the stage re-arms him).

- **The shift:** in stages 1 and 3 at 25% Health (or a bleedout: he is essential until stage 4), in stage 2 at the
  fourth Second slain, three times. In stage 4 the bleedout ends it: the final line, essential off, killed by the
  player (EP 1500, `ZNC_ZenDefeated 0xE1E` = 1). **Since 17:07 (curator: "each stage have him disappear and Rise out
  of the ground with black magic surrounding the area", "and an effect to the 'vanish' too"):** tendrils of black
  magic ring his circle (`BlackMagic`: five `FXNecroTendrilRing 0EBEB5`, his centre and four 150 round it, on the
  floor) while he says the stage's line and **vanishes** (`Vanish`: `ShadowmereTransFXS 0F4575` ink over him, the
  dragon priest's small burst `0EBB73` (no damage, no screen effect), a 1.2 s fade). Unseen (from the air in stage 2:
  `LeaveHover`) he is unarmed, sheathed (`Sheathe`), his AI held, set on his circle's centre facing the player and
  healed; 1 s later he **rises out of the floor** (`RiseFromGround`): the Nocturnal idles with the origin on the floor,
  seen from the clip's first frame so the floor hides the body until it comes through (the Fog Wood Lightborn's
  emergence), ink on him and another burst. Stages 3 and 4 stand in a burst once his feet are 8+ over his origin
  (1.8–5 s) and take up the blade; stage 2 floats on up after 1.5 s (`Rise`) as the motes appear. Logged:
  `vanishes`, `sheathed B after N s`, `rises out of the ground for stage N (feet over his origin every 0.25 s: ...)`.
  **The 17:48 test (curator: "Zen no longer raised out of the ground with the levitating animation, he was just
  stood on thin air"):** his feet stayed 13 over his origin through the whole rise and every `sheathed` line said
  False. `SheatheWeapon` is an AI request: with his AI held (`EnableAI(False)`, kept since 17:07 so his combat and
  boss bar last) it does nothing, and with his AI on for a moment in combat his combat AI keeps the blade out. At
  16:20 he had sheathed because `SetRestrained` had ended his combat. Since 18:04 `Sheathe` sends his graph
  0_master's own sheathe event `Unequip` (`Weap_Readied_State`'s transition to the sheathe) while his AI is held, and
  the shift sheathes before his blade is taken; `RiseFromGround` sheathes again if he is still drawn and logs
  `weapon drawn before the idles B`. Unproven: read that line and `sheathed`. **And the shift had stalled 40 s:**
  `Enable(True)` / `Disable(True)` wait for their fade, so the five tendril rings held him 10 s before he vanished
  (17:47:53 → 17:48:03), taking them down 10 s more (→ 17:48:19) and the sixteen motes 21 s (→ 17:48:40), and only
  then did he float up: half a minute standing where the failed rise left him. Every effect ref now fades with
  `EnableNoWait` / `DisableNoWait`.
  **The 18:09 test (curator: "Zen on stage 2 still does not do the Nocturnal rise out of the ground and stay
  levitating in the Nocturnal idle"):** the stalls were gone (stage 1 → 2 at 18:09:43, vanish :47, rise :58), but
  `sheathed False after 3 s (AI held TRUE)` twice: **`Unequip` sent to his graph with his AI off did nothing**, and the
  rise's feet stayed at 39 (`weapon drawn before the idles TRUE`). From 18:10:10 he was sheathed (`weapon drawn
  False`, AI held, in combat 1) and every re-sent rise still left him standing (`feet 5`). What worked (the 16:20
  build, `levitates (the rise; weapon drawn False, in combat 0)`, feet 54 at the float) had his AI ON, restrained, out
  of combat; SureAI's Father fight `StopCombat`s its Father (AI on) before the same idles; SureAI's Rift plays its
  ascend idle with the target's AI on and only then holds it with `EnableAI(False)`; the mannequins turn their AI on
  to re-equip. The reading: **with `EnableAI(False)` his graph takes no event** (not proven apart from combat: every
  failure had both). **The 18:34 build:** `Unbind` (vanished, or hidden for a re-levitation): AI on,
  `SetRestrained(True)` + `StopCombat`, waits for combat 0; `Sheathe` = `SheatheWeapon` (+ `Unequip` once more);
  the idles; stage 2 floats up (`Rise`) and `Bind` holds the pose with his AI off (the Rift's hold), restraint off;
  stages 3/4 just lose the restraint; then `RejoinCombat` waits out TrueHUD's fade (`BAR_FADE` since `LapseAt`) and
  `StartCombat`s, alone first and with his AI on for 0.1 s only if that does not take. `Levitate` (a lost hover, a
  loaded save) does the same round, at most `RELEVITATE_MAX` 3 times a stage 2 (each costs the bar a few seconds).
  `KeepCombat` no longer leaves his AI on after three lapses (it would draw and break the hover). Logged: `unbound
  (why): AI on, restrained, in combat N after W s, weapon drawn B`, `bound (why): AI off, feet F over his origin`,
  `combat again (why): N by StartCombat alone, now N; AI held B, weapon drawn B, feet F over his origin`.
- **Hyper aggressive:** one combat style per stage (`0xE13–0xE16`: `csHumanBoss1H` / `csSpellsword` copies, no
  dueling, the relentless shape of the Fog Wood Lightborn), set each tick with SKSE's `SetCombatStyle` (not saved);
  Aggression 2. A **rush** every 4 s (stage 3: 3 s since 2026-12-07, was 7) at a target 260–1600 out (the glide above, a stagger `0xE1A`
  within 220, a power attack); closer than 260, a 40% chance (stages 1 and 4; stage 3 60% since 2026-12-07, was none) of a **blink** round the target, or in
  stage 4 half of those (stage 3 35%) a **flee** (600 out, never past `ARENA` 225 from his circle; the next dash 1 s later); and **press** (no swing for
  2.5 s within 200 → swing, 35% power). None of them in stage 2.
- **Damage:** level 100 (curator 2026-12-05, was 60; his Echoes too). **Health: 2710 in every stage**, set by the
  script (`FullHealth`, `ZEN_MAX`, at each stage start and on a load mid-fight). His record reads base 1000 +
  `HealthOffset` 3600 since 2026-12-07 (curator: "double Zens current health"; was 500 + 1800), but the offset never
  reaches the game: the 18:26 test measured his full Health at 1855 (the Echo heal line `of 1855`, a refill to 1879),
  under the offset alone, so the doubling only took him from about 1355 to 1855 ("but it didn't seem changed").
  What makes up the 1855 is not proven (base 1000 + race 55 + 100 levels × 8 fits exactly, but Enderal's
  `fNPCHealthLevelBonus` is 5). `FullHealth` measures his maximum (SKSE `GetActorValueMax`) and moves his base value
  (`SetActorValue`, saved with him) by the difference, whatever the engine adds; log `his full Health A -> B (why;
  base b -> b', now c, level L)`. 2710 = twice the 1355 he had before the request. The Echoes' offsets likely do
  nothing either (their Health is unmeasured). Enemy Threat's `ActorTypeBoss` rules apply, so his own spells at the player are
  tempered by perk `0xE18` (×0.192 = 0.25 after the boss ×1.3, the Lightborn's numbers) and his melee by
  `DAMAGE_MULT` 0.77. TrueHUD boss bar: `data/SKSE/Plugins/TrueHUD/TrueHUD_ZenderalNecromancers.ini` (Zen and the
  two Seconds; Echoes left out).
- **Only a shift heals him (2026-12-04, first fight in the hall):** his Health filled up on every dash. The log had no
  shift or reset line, and nothing in his records, the dash's shock spell or his dialogue heals, so one of the move's
  engine calls (`SetRestrained`, `TranslateTo`, `MoveTo`; which one is not known yet) did it. `ZNC_ZenScript.HoldHealth`
  keeps a ceiling (`LastHp`, set by `StartStage` after each shift's full heal) and takes back any Health above it,
  after every step of a dash, blink, flee or leash-home and on every tick; a gain of 20+ is traced
  (`ZNC Zen: +N Health taken back (… , dash: after MoveTo)`), so the next fight's log names the call. A save from
  before the guard starts the ceiling at his current Health. **The next fight's log (2026-12-05 12:32–12:33) named
  the call:** every refill came right after a `MoveTo` (dash, blink) or the flee's `SetPosition`, always to his full
  1855, five times in stage 1 (gains of 87 to 1239), and the guard took each one back; stage 1 then shifted at 22%
  as it should. Why moving him refills his Health is still not known; the guard stays.
- **Stage 2 crash (2026-12-05, `crash-2026-12-05-12-33-57`):** 20 s into stage 2 the render thread read a garbage
  pointer (`SkyrimSE.exe+15603A7`, ID 107644: the batch renderer's static current-shader global held
  `0xC617C616C613C612`) while drawing `GeoSphere01` of `Light\LightDomeMegaExplosion.nif`, explosion
  `_BL_ExpMegaDome 000849:Ghostlight.esl`, under Community Shaders' LightLimitFix pass (particle lights are on in the
  list's settings). That explosion is **Ordinance of Light** (`000821`): its dome activator `00082B` places it 5.96 s
  after the cast, and Zen's script threw it as the fifth of his stage-2 bolts. The fourth spell of the Fog Wood's
  render-thread crash family (Chaos Furnace, Wrath of the Heavens' light shafts, the mist), handled the same way:
  **Ordinance is out of his kit**, and `DropOrdinance` takes it off a Zen a save left holding it (each stage's
  loadout and `OnLoad`). **Grand Cross (`0x86C`) went the same way at 17:07** (curator: "remove Arcane Cross from his
  spell roster"; no spell of that name exists in the list, Grand Cross is the cross-shaped one): `HierophantID` 0–2
  thrown (Penance, Absolution, Retribution), 3 the ward (Chains of Light); the script's bolt is Penance or
  Retribution. The Fog Wood's Malphas learned it too: out of his kit
  and unlearned on a save-loaded Malphas (FogWood `tools/07`, `unlearn`). Unverified in game.
- **Knockdown immune (curator 2026-12-04):** his race is `ZNC_ZenRace 0xE23`, a copy of the winning `ImperialRace
  013744` (EGO's DS Unique Races) with the engine's `NoKnockdowns`, not Playable, `ArmorRace` = `DefaultRace` (every
  one of his addons names it first: `zen.py` asserts it), the Fog Wood Lightborn's recipe (`race_copy`). His Echoes take
  it through their Traits template. No animation config in the list keys on `ImperialRace`. Unverified in game.
- **The outdoor arena (retired the same evening for the hall; `03`'s `ZEN_OUTDOORS`)** (`02`'s `plan_zen` →
  `zen.json`, `03` placed it): the highest-level tier-IV candidate 6000+ from
  every camp whose samples out to 600 units are walkable navmesh (all within 200, 85% of the whole disc; flatness
  0.6, within 120 of the centre, no slope over 8°, clear of roads, water and mod objects). The strict first rule
  (every sample out to 700, flatness 0.75) found nothing in Vyn. **Picked (2026-12-04): cell −16, 26, 3,700 units
  from East Wind Tower, local level 45, 87% walkable** (the only site that passed). The lit pentagram at ×2.4 on the
  ground's plane, the ritual ring, a candle light, his hub marker, 12 candles, 4 coffins, 2 crucified corpses, 6 skulls,
  2 ribcages (a prop slot without walkable ground slides up to 80 units / 9° to one). He stands at the centre facing
  the nearest map marker, on SureAI's sandbox package; the intro line plays when the player comes within 1500, and he
  leashes back past 3500. Leaving mid-fight resets the fight (`ResetFight`); coming back plays the return line.
- **Look** (curator's reference picture, 2026-12-04: Ebonwraith's Lord, bare-headed under the thorn crown, dark
  swept-back hair to the shoulders, a short dark beard, red eyes): outfit `0xE20` = Ebonwraith's Lord plate (cowl,
  cape, belts), gauntlets, plated greaves and the thorn crown `ZNC_LordCrown` (the crowned helmet stays the Seconds').
- **Face:** the donor `_00E_Silberhain_GuardDummy 0966B6`'s face data on his own record (a Silvergrove guard: Nord,
  `HairMaleNord14`, beard `HumanBeardLong11_1bit` + `HumanBeard42`, hair tint 0.08; picked from renders of the
  dark-haired facegen heads, `zen.py` `FACE_DONOR`). Not a Traits template: that would lend the template's voice
  type; his is `ZNC_ZenVoice 0xE12`. That guard has no EP script, so `zen_npc` adds Enderal's `_00E_EPOnDeath`
  (`EP_SCRIPT`, RewardExp 1500), and no AttackRace, so the extra fields anchor on `Race:`. `06-zen-face.py` copies the
  donor's head mesh (`E - Meshes.bsa`) and face tint (`E - Textures1.bsa`) to
  `…\Zenderal - Necromancers.esp\00000E10.nif/.dds`, tint slot repointed, and the eyes' diffuse to vanilla's
  `eyevampire_01.dds` (red); **both files, tint first** (a missing tint crashes the renderer, the Pathless Hand's
  Ostric). The first donor (`_26E_Magier00_Aggressive 0D93F7`) is retired.
- **Voice:** 26 lines (`dialogue/zen-lines.csv`, written by `zen.py`: file, text, direction, when): intro, return,
  three stage lines, final, dash/summon/echo/rupture barks, attack / power-attack / hit combat topics (each Attack
  line asks `GetRandomPercent < 50` since 18:04, curator: "a little less frequent"; a failed roll is silence;
  **18:34: one combat line, then none for 15–25 s, never the same twice running**, after the curator's recording of
  "Is that all the Cycle gave you?" six times seconds apart: the 7 attack / power / hit INFOs ask GLOB
  `ZNC_ZenBarkReady 0xE24` = 1 and `ZNC_ZenBarkLast 0xE25` ≠ their own `Line`; each carries the Begin fragment
  `ZNC_ZenBarkInfo`, which calls `ZNC_ZenScript.CombatBark(Line)` (gate shut, line remembered, `combat line N; the next
  no sooner than S s`); `BarkTick` opens it again, and a scripted line shuts it for 6 s), and (17:07)
  the ward breaking (`ZNC_ZenWard 0xE35`, gate 14) and a Second falling (`ZNC_ZenSecond 0xE36`, gate 15), appended
  so no earlier DIAL or INFO moved; stage 2's line now tells the player about the dark mote. Quest
  `ZNC_Zen 0xE1F` (start game enabled); the scripted lines open one at a time through GLOB `ZNC_ZenSayGate 0xE1D`
  (each topic's lines ask `GetIsID Zen` and the gate = its order). `07-install-zen-voice.py --src <folder>` builds
  each `.fuz` with Fog Wood's pipeline into `Sound\Voice\Zenderal - Necromancers.esp\ZNC_ZenVoice\`. **The curator's
  recordings are installed (2026-12-05 evening, all 26)**, each with its LipGenerator lip data. At gain 1.0 (speech
  about -16 dB RMS, peaks to -0.3 dB) he was too quiet (curator: "double the volume"), so `07` now raises each line's
  speech RMS by `--boost-db 6` through a lookahead peak limiter (ceiling -1.5 dBFS, 2 x 3 ms gain ramps; the music's
  15 ms radius held whole syllables down and reached only +4 dB), gain capped at 3x, and asserts the decoded xWMA
  never reaches full scale. Measured on the installed files against the gain-1.0 ones (same samples): +5.1 to
  +6.0 dB, mean +5.9; the two short shouts with one hard peak (Attack 1, Dash 2) stop at the cap. The gain-1.0
  files are in `E:/Zenderal-backups/2026-12-05-zen-voice-gain1`; `--silent` still writes a placeholder of
  a line's reading time for a line without a recording, so its subtitle stays up.
- **The Echoes never came (16:20 test, curator: "the clones were missing from stage 3 too"):** the log had `Actor has
  no AI process` on every call to them right after their placing. They were placed from Zen (`self.PlaceAtMe`) and
  moved with a rotation match, and `ZNC_ZenEchoScript` deleted an Echo on `OnUnload`. Likely cause (not proven): that
  unload delete. Now `PlaceEcho` places them exactly as `RaiseDead` places the dead (which always arrive: from the
  hub marker, 20 over the floor, no rotation match, `StartCombat` at once), `ArmEcho` waits up to 4 s for its 3D and
  otherwise traces `an Echo has no 3D after N s (disabled, dead, distance, cell)` and places it once more; the Echo
  script only traces `OnLoad` / `OnUnload` / `vanishes (dying|dead)`. `ZNC Zen: N Echoes stand` after each summon.
- **The motes (stage 2, curator 2026-12-05):** "there are 8 columns in the arena. at stage 2 have 8 white motes of
  light appear slightly above them. Randomise 1 of them to be a Black color ... if the player doesn't the 2nd unsent
  is immune to all damage (put an effect on him from Dark Hierphant that has swords surrounding him) this is removed
  when you interact with the correct mote. randomise which column the black mote appears each time you kill the 2nd
  Unsent ... make sure that Zen's Boss Health remains on screen on stage 2". `PlaceMotes`: a **mote of light**
  (`ZNC_MoteOfLight 0xE90`, MSTT on Magelight's `Magic\LightSpellProjectile.nif` ×1.5, light `0xE92`) 100 over each
  of the hall's eight **fire bowls**, the `WinterholdPit01` candle pedestals flanking the carpet (`MoteSpot`: the
  hall's copies `FF6`–`FFD`, dx −1370 / −1018 / −734 / −442 and dy ±144–160 from his hub; `zen.py check_motes`
  asserts the table against the hall's YAML on every build). One of them is replaced by the **mote of night**
  (`ZNC_MoteOfNight 0xE91`, ×1.5, violet light `0xE93`): since 18:34 a **black sun**, `Zenderal\Necromancers\NightMote.nif`
  from `10-build-night-mote.py` (MO2 mod, not committed): Magelight's ball with its star flash black on normal blending
  (the core), its glow spot shrunk ×0.3 and drawn through our palette `NightMoteCorona.dds` (black over the core, a
  pale-violet ring at its edge, violet haze), its swirls and sparks violet. The 18:04 build's Black Stone
  (`BlackStoneStaticNEW.nif`) was rejected at 18:09: "just a black colored crystal, it needs to be a black mote of
  light"; a dark core alone (the Black Stone smoke's black palette) vanished on the dark hall in a preview, hence the
  corona. **The 17:48 test** (curator: "The motes are not
  placed above the columns", circling the bowls; "all the motes were the same color"): they stood by the nave
  columns, and the night mote was the Boethiah shrine's orb ×0.13, an additive glow in a blue palette that read as one
  more white mote. Additive blending cannot draw dark. Each Second
  (`Ward`) is a ghost carrying `ZNC_SecondWard 0xE95`, whose effect `0xE94` (FXPersist) is given Ghostlight's
  Penance Aura swords `_BL_BladesCloakFanInFX 0x85A` by SKSE `SetHitEffectArt` (no Ghostlight master; not saved, so
  set again on load and before each ward); a one-time notification names the mote. **Since 2026-12-07 it is
  activated** (curator: "the dark mote needs to properly interacted with not simply walked near"; until then it was
  walked into within 130, tick 0.25 s): the mote of night is the activator `ZNC_MoteOfNightTouch 0xE98` ("Touch",
  script `ZNC_NightMoteScript`, bound to Zen by `MoveBlack`), and `10-build-night-mote.py` gives its mesh a
  `bhkSphereShape` on layer 15 (NONCOLLIDABLE: the crosshair picks it, the player walks through it). The activate key
  calls `MoteTouched`, which breaks the ward (`BreakWard`: ghost off,
  ability off, a burst, the player gets `ZNC_MoteOfNightBuff 0xE97` (effect `0xE96`, "Mote of Night", shown under
  active effects), Zen's ward line, once per Second). **The window (2026-12-07, curator: "add a 10 second window after
  activating the mote for damage, then reapply the shield of swords on the Second of the unsent, randomise the motes
  every 10 seconds"):** the ward stays down `WARD_WINDOW` 10 s; then the swords come back on the same Second, the buff
  goes and the mote moves ("The blades of light return to the Second."). While a ward stands, the mote of night moves
  to another bowl every `MOTE_MOVE_EVERY` 10 s. A mote of an older build (the plain MSTT) is swapped for the activator
  on load. Each Second slain takes the buff away, moves the mote of night to another bowl
  (`MoveBlack`) and plays Zen's Second line; his bar shows the 25% (`KeepCombat` above). `ClearMotes` at the shift,
  his defeat, death and reset.
- **The 2026-12-07 round** (curator after a fight: "THe Aoe on stage 3 also hurts Zen, stop this. and he also was not
  moving after stage 2 for a while, he was stuck A posing", "make Zen Dash and his clones dash more in stage 3", "make
  it so Zen can't be disarmed or immobilized", "Zens death voice lines still dont play", "make the stage 3 and 4 clones
  and AOE magic do more damage", "give the clones lower health", "double Zens current health"; the mote and the rift
  are in The motes and Hall of the First):
  - **His storms spare him:** Retribution's rune effects (`0x805`, stagger `0x814`) and the storm's hit (`0x806`,
    `0x807:Ghostlight.esl`) get `ZNC_ZenLight 0xE99` at runtime (PO3 `AddKeywordToForm`, not saved: `LightKeyword` on
    load, each stage 3/4 start and before each volley and bolt), and his temper perk `0xE18` gains an entry: Mod
    Incoming Spell Magnitude ×0 for a spell with that keyword, on Zen and his Echoes (both carry the perk). Why
    the storm hit its own caster at all is not known (its damage comes from the hazard the rune leaves). **This
    did nothing** (18:26 test); effect conditions replaced it in the evening round.
  - **Twice the storm:** `LightPower` sets the storm spell `_BL_OppressiveBarrierHazardDamage 0x81F`'s Health damage
    (its effect 0, `0x806`) from 40 to 80 (`LIGHT_MULT` 2) through stages 3 and 4, and back to 40 at his defeat,
    death and reset (SKSE `SetNthEffectMagnitude`, not saved: set again on load). The spell is Kittytail's and the Fog
    Wood's Malphas casts it too, so it is never left raised; `zen.py check_light` asserts the script's base against
    her record.
  - **Echoes:** Health 100 offset + 200 base (was 300 + 300), `AttackDamageMult` 0.8 (was 0.5). They dash as he does
    (`ZNC_ZenEchoScript.Dash`, stages 3–4, every 4–6 s at a target 260–1400 out in line of sight: a homing glide at
    2400 u/s that lands 110 in front, a power attack 240 out, dust at both ends; log `ZNC Echo: … dashes from D,
    lands L from its target, swung B`). They come at the end of a shift now (`SummonEchoes` after `Busy` is off), not
    inside it: placing them waits for each Echo's 3D, and that wait held the shift.
  - **Never disarmed or held:** keywords `ImmuneParalysis 0F23C5` and `ImmuneStrongUnrelentingForce 0172AC` on his
    record (the list's paralysis effects ask the first `== 0`, Malviser's Gauntlet's grab the second). For anything
    else, `OnMagicEffectApply` reads the effect's archetype (PO3): paralysis (21) or grab (45) is dispelled
    (`ShakeOff`, log `shook off NAME (archetype N): K dispelled`); a disarm (9) is answered 0.3 s later by `Rearm`,
    which takes the dropped blade back off the floor into his hands (`FindClosestReferenceOfTypeFromRef`, 3000), so
    the player never picks up a second Relentless, or adds one if none lies there (log `rearmed (why): his blade …`);
    every tick re-arms him too if the blade is gone in stages 1, 3 and 4. A slow never takes him below 60%
    (`SPEED_FLOOR`) of his stage's SpeedMult: `KeepSpeed` adds the difference back each tick and returns it as the
    slow ends (log `SpeedMult N of W: +C (held at L at least)`).
  - **No god mode** (2026-12-08, curator: "remove the ability to TGM from the Zen Boss fight"): `NoGodMode` runs as
    the fight would begin (`WaitTick`) and on every tick of stages 1-4, busy or not. God mode on (PO3 `GetGodMode`)
    is turned off with ConsoleUtil's `tgm`, waited for up to `GOD_OFF_WAIT` 1 s, with the note "God mode is disabled
    during Zen's fight." (log `god mode turned off (why, stage N)`). Only his tick calls it, so two threads never
    toggle it back on. If it stays on (ConsoleUtil missing), there is no fight: a running one resets (`ResetFight`,
    never while `Busy`), a new one does not begin and his combat is stopped, with "Zen will not fight an immortal.
    Turn god mode off." at most every 10 s (log `god mode stays on after tgm`). **Dev mode (2026-12-29):** while
    [`FogWoodDev`](FogWoodDev.md) is loaded with `ZFW_DevMode` at 1 (`DevMode()`, as in `ZFW_ArenaQuest`), god mode is
    left alone (log `god mode allowed (dev mode)` as the fight begins); `set ZFW_DevMode to 0` in the console brings the
    block back. Never shipped, so players always have the block. `tim` (immortal mode) is not checked: nothing reads
    it. Unverified in game.
  - **Stagger immune** (2026-12-08, curator: "make Zen stagger immune"): the Lightborn's two parts
    (`zen.no_stagger`). Hidden perk `ZNC_ZenNoStagger 0xE3D`, Mod Incoming Stagger ×0 (the engine's stagger and
    Chocolate Poise Reforged's poise, which reads that entry point), and the constant ability
    `ZNC_ZenAbNoStagger 0xE3F`, whose script-archetype effect `0xE3E` (HideInUI) carries Prophecy's
    `ZP_StaggerLockout 000B4C`: Prophecy's ten stagger effects and EGO's power-attack `XionStagger` (Enemy Threat's
    override) refuse an actor carrying it. Both sit on his NPC record (`Perks`, `ActorEffect`), so they hold in every
    stage and through the `MoveTo` rebuilds. Knockdowns were already off (his race). His Echoes are untouched and
    still stagger. Unverified in game.
  - **The A-pose after stage 2:** the shift from stage 2 now sends `IdleForceDefaultState` 0.5 s after its `MoveTo`
    to the hub, and logs `stage N under way: <pose>` at its end. `PoseTick` watches each tick: hands and head in his
    own frame, as a share of his head's height, against his skeleton's rest pose (hands ±0.240 out, 0.015 forward,
    0.605 up, head over the feet; tolerance 0.04) and still within 0.3 units since the last tick. After 1 s of that it
    sends `IdleForceDefaultState` + `EvaluatePackage`, after 3 s a `MoveTo` onto himself (the call that rebuilds his
    graph, `HoldHealth` after it), after 7 s a last trace (`in his rest pose S s (pose)` / `still in his rest pose`).
    Not proven: the cause. The Echoes' 3D wait inside the shift is one candidate (the stand-still matched it); the
    rest pose is the skeleton's own with no clip playing.
  - **His last words as a sound:** "Zens death voice lines still dont play" after the 20:30 build. The 2026-12-05
    20:16 log had `line 5 begins` and `line 5 ends` in the same second, while lines 1, 2 and 4 ended after 13, 10
    and 8 s: in bleedout the engine runs the INFO and voices nothing. `Defeat` now waits `FINAL_EARLY_END` 1 s after
    the Begin; an End inside it (or no Begin at all) plays `ZNC_ZenFinalSound 0xE9B` on him (SNDR `0xE9A`, voice
    category and the dialogue 3D output model) with the line's text as a notification, then still waits the
    recording's 7.6 s. `07-install-zen-voice.py --final-sound` writes `ZenFinal.wav` from the installed `.fuz`'s
    xWMA (decoded by `xwmaencode`, 7.2 s, the same take and level), and does so after any install that includes the
    final line. Log: `the last words as a sound (dialogue began S s, its End after E s; sound …, instance N; …)`, and
    `as a sound True` in the closing line. A voiced line (End after its length) plays no sound. **Since 2026-12-07
    late night** the dialogue line is no longer tried: the sound plays at once, as he vanishes (`LastWords`, His death
    below); `FinalLine`, `FINAL_EARLY_END`, `FINAL_BEGIN_WAIT` and `FINAL_LINE_MAX` are gone.
  - **His death** (2026-12-07 night, curator: "can we give him a animated death animation, have him disappear like at
    the end of stage 1, then rise up in the air and explode in white and black light, then dropping to the floor";
    late the same night: "as soon as Zens health reaches 0 he teleports to the spot to rise up and explode, during this
    he says his death dialog", "I mean immediately teleports with the black smoke effect already used"; after the
    22:08 test: "his death animation still plays after dialog I want it at the same time as the nocturnal rise and he
    still needs to explode"). `Defeat`, at 0 Health (his bleedout in stage 4 with no Echo standing):
    - First thing, the stage shifts' smoke on him (`VanishStart`: ink, the dark burst, the fade); a ghost; the combat
      lines' gate shut; his motes and ward (`DoomMotes`), Echoes and dead (`DoomEchoes`, `DoomSummons`) handed to the
      cleanup worker (`CleanupAsync`), as the shifts do; the music off. Nothing waits on the game here: in the 22:08
      test the previous build cleared everything one by one and laid the tendrils (`BlackMagic`, five ground probes)
      before he went, and that held him 9 s (last words at :50, gone at :59, risen at :06), the words over before the
      rise. The tendrils are not laid at his death any more.
    - `DeathRise`: unseen, out of his bleedout (`SetNoBleedoutRecovery(False)`, Health back, `Unbind`; if still down
      after 1.5 s, `bleedOutStop`), sheathed, onto his circle, the default state; then his **last words**
      (`LastWords`: the recording as the sound `ZNC_ZenFinalSound 0xE9B` on him, its text as a notification) as he
      comes up out of the floor in Nocturnal's rise (`RiseFromGround(2)`) and on up to stage 2's float point under
      Malphas' arm (`Rise`, 325 up). Until the 22:08 test the words began at 0 Health, before the vanish.
    - In the air the ink gathers on him (`DEATH_GATHER` 1.5 s at least) while what the fight left on him is done
      (aggression 0, `StopCombatAlarm`, his light storms' power off, `DressFirst`).
    - **The explosion** (`DeathBlast`) on his last word (the recording's `FINAL_LINE_LEN` 7.6 s from its start, never
      more than `BURST_WORDS_MAX` 8 s past the gather): the ink stops, **Arcane Cross's explosion** bursts from his
      chest where he floats (Ghostlight's own `_BL_ExpFlare 00084A`, Grand Cross `0x86C`'s impact:
      `Light\LightBigExplosion.nif`, a flare with a light column rising from it, its light and both sounds,
      as when the spell's sword strikes a target in the air; no enchantment, so no damage; placed by form ID, no
      record of ours, `zen.py death_burst` asserts the model and that it carries no hit), and eight of the dragon
      priest's black smoke bursts (`FXDragonPriestSmallExplosion 0EBB73`, the shifts' "black smoke") on a sphere 110
      out round it. A worker (`OnZenBurst`) deletes the marker 5 s later. For one build the flare went off on the
      floor under him: "it needs to burst from Zen in the air not on the floor below him". Its mesh has one strip particle system (`StreaksAdd`),
      the render-thread crash family's shape, placed once while the fight's other effects are cleared (unverified).
      **Retired the same night:** a white flash (LIGH `0xE9F`, radius 1400) with Enderal's Shatter Soul explosion
      redrawn in white at his chest three times (EXPL `0xEB0`, the deleted `tools/15-build-death-burst.py`): after
      the 23:04 test, "there's no actual explosion the room just lights up white, use the spell effect for Arcane
      Cross". Never reuse `0xE9F` or `0xEB0`.
    - `Defeat` then plays the finale, stops the float (`StopTranslation`, `SetDontMove(False)`,
      `SetRestrained(False)`, `SetMotionType(1)`) and kills him, so his body drops to the floor below the float
      point, with his loot.
    - The fight's workers stand down at stage 5: in the 22:08 test a tick already inside `Stage4WardTick` put his
      motes and **ward of blades** back on him while he died (the swords round him in the air: its natives let the
      death in between its check and its work), and an Echo worker placing a set said "We are the Unsent. We are
      many." over the death. `Stage4WardTick` checks stage 5 again after its natives, `Ward` refuses him, `PlaceMotes`
      clears what it placed, `SayLine` and `BarkTick` refuse, a Retribution volley stops between casts; the Echo and
      raise workers drop what they place when `Doom*` moves `WorkGen` on.

    **The burst before** (the late-night build, 22:08 test): twelve of the fight's motes gathered in his chest and
    thrown 320 out under the white flash: the recording shows the hall lighting white, no explosion.
    **The first burst** (the night build, seen at 21:36 as "purple / blue boxes") placed three copies of 2.1
    explosions at his chest, retired since (`0xE9C–0xE9E`, never reuse): the vanilla mass illusion dark and white
    bursts (`Magic\ExpIlusionMass*01.nif`) are ground effects whose vapour and ripple planes (`WispsGround`,
    `Ripples`) hung flat in the air at 325 up, coloured by Glorious Gradients' blue and purple illusion palettes; and
    Enderal's black-and-white burst (`Enderal\magic\ExplosionBlackAndWhite.nif`, the shadow wisp's) names two
    palettes, `textures\Enderal\effects\gradients\GradIllusionBlackWhite.dds` and `...BlackAndWhiteThin.dds`, that
    no archive or mod in the list ships (missing texture: purple), and carries strip particles. Enderal's MQ17 Black
    Stone explosion misses a palette too (`GradIceExplosion`). Found with a resolver over Ultra's loose files and
    archives (scratch, `CollisionMoppFix`'s `BsaIndex`) and a dump of each mesh's effect shaders. The same dump ruled
    out Enderal's other bursts for the white: Flashpowder, Tharael's banishing and the vanilla light illusion carry
    strip particles; Turn Undead's mass burst and Enderal's Rift explosion lay ground planes.

    Log: `vanishes at 0 Health (N s)`, `unbound (the death)`, `his last words (sound …, instance N)`, the rise's lines,
    `the death: out of bleedout after S s, his words and the rise R s after his Health ran out, N over his circle; B
    bursts at his chest (C) T s after his last words began`, `defeated, N s after his Health ran out`, `his death's
    flash out`, then `his body lies N over his circle, 2.5 s after the kill` (near 0 = he fell). Unverified in game.
  - **The player's healing heals him** (curator, same day: "if the player uses Light magic to heal, it also heals Zen
    by at a 50% reduced rate", then "on stage 3 and 4", "actually make it any source of healing"): `HealLinkTick`,
    every 0.5 s tick of stages 3 and 4 (not during a shift, not while he or the player is down, the player in his
    cell), gives him `HEAL_LINK` 0.5 of the Health the player got back since the last tick: spells, potions, food,
    abilities and natural regeneration alike. Measured as the drop in the player's missing Health (maximum − current),
    so Arcane Fever and Fortify Health, which move both together, count nothing. Half the **amount** (a 200-point
    potion gives him 100 of his 2,710), capped at his full Health, past `HoldHealth` as an Echo's heal is (the healed
    Health is the new ceiling). A tick that both hurt and healed the player counts only the net. Log: `the player's
    healing heals him too: +N since the last line (this tick the player +G, he a -> b of full)`, written each 25 he
    gains or on a heal of 40+.
  - **Undead mages and archers in his waves** (curator, same day: "for the undead waves on stage 2 and 4 add some
    variety, some undead mages and archers"): his raise list `ZNC_ZenSummons 0xE1C` is `roster.ZEN_UNDEAD` now, the
    camps' tier-4 three (Lost One Lord, Rotting Lost One, Decayed Lost One) plus the desert Lost One mage
    (`_30E_LostOneMageDesert_Aggressive 02F51D:FS` and `_Range1500 047DAD`, one look; two records so mages come as
    often as archers), the Lost One archer `_28E_LostOne01Bow_Aggressive 02F51B:FS` (30 arrows) and the skeleton
    archer `_25E_SkelettBogen_Aggressive 02F51C:FS` (15 arrows, vanilla `SkeletonRace`). All Enderal's own, levels
    25–30, all in `UndeadFaction` like the rest, resolved and Mihail-checked by `01` like the camps' dead (which are
    unchanged). Left out: the uniques (the Lost Fire Mage `13F1B5`, 07E's mage) and the Apothecarius ghosts (a
    faction more). `RaiseDead` picks evenly: 3 in 7 melee, 2 mages, 2 archers.
  - **The motes in stage 4, the ward on Zen** (curator, same day: "also add the mote mechanic to stage 4 and have the
    shield of swords on Zen"): as stage 4 begins (`Stage4WardTick`, called at the shift's end, and on the first stage-4
    tick of a save from before this build: `ZenWardSet`), the eight motes go up over the fire bowls and Zen himself
    wears the ward of blades (`Ward(self)`: a ghost, Penance Aura's swords), so nothing harms him until the player
    touches the mote of night: then 10 s to strike, the blades come back ("The blades of light return to Zen.") and
    the mote moves, and every 10 s while the ward stands. `WardHolder` is the Second in stage 2 and Zen in stage 4;
    `MoteTouched`, `BreakWard` and the hint ("Blades of light ward Zen himself.") follow it, his ward line once in
    stage 4. `ClearMotes` (his defeat, death, reset) takes the ward ability off him; his bleedout, so his defeat,
    can only come inside a window. The buff's text no longer names the Second.
- **The 2026-12-07 evening round** (the curator's 18:26–18:36 test, Papyrus.0.log: "The AOE on stage 3 and 4 still
  damage Zen, he needs to be immune to it", "the player healing giving health to Zen also doesn't work", "at the start
  of stage 3 Zen just stands still for quite some time before moving"; then "change it to hits against Zen when he has
  clones active heal him. the goal of stage 3 and 4 is to now kill the clones so you can deal damage properly clones
  spawn every 15 seconds", "make the clones no longer heal Zen though"):
  - **His storms spare him, by condition.** The log showed all four effects carrying `ZNC_ZenLight` (`is his own light
    now: TRUE`) and the storm still struck him; two Echoes `fell to None` (a hazard kills with no killer). The
    perk entry (Mod Incoming Spell Magnitude ×0 on that keyword) does nothing here; why is not known (both spells
    are `NoAbsorbOrReflect`, the storm's comes from a hazard). It is left in place, inert. Instead this plugin
    **masters `Ghostlight.esl`** (loads before it in Ultra and the co-op profile) and overrides Kittytail's
    `_BL_OppressiveBarrierHazardDamage 0x81F` (the storm's hit), `_BL_NPC_OppressiveBarrierLeftHand 0x86B`
    (Retribution), `_BL_NPC_PenanceRightHand 0x869` and `_BL_NPC_Discharge 0x86A` (Absolution), byte for byte as
    installed but for one condition on every effect: `HasPerk ZNC_ZenSpellTemper 0xE18 == 0` on the target (only Zen
    and his Echoes carry the perk). Effect conditions are checked as each effect lands. `zen.py
    own_light_conditions` writes them from `reference/mods/DarkHierophantMagic` (asserts plain effect blocks). The
    Fog Wood's Malphas and anyone else casting them are unchanged. `LightPower`'s ×2 still applies.
  - **Workers.** The stand-still: from `stage 3 under way` (18:35:42) his tick was inside `SummonEchoes` until `2
    Echoes stand` (18:35:56): each Echo's `Enable(True)` fade and 3D wait ran in his tick, so no rush, press or
    swing for 13 s. The dead (`RaiseDead`, an `Enable(True)` fade each, three every 4 s in stage 4) and the storm
    volley (2.5 s of waits) did the same. All three now run in their own call stacks, mod events to himself
    (`EchoesAsync`/`OnZenEchoes`, `RaiseAsync`/`OnZenRaise`, `AoeAsync`/`OnZenAoe`; the Penny Ring's pattern), one
    of each at a time (`WORKER_STALE` 30 s frees a lost one; `ResetClocks` frees them all on a load). `WorkGen`
    (bumped by a shift, `ClearEchoes`, `ClearSummons`) makes a worker still inside a fade drop what it placed.
  - **The heal link, measured in its own thread.** Nothing in the log: the first build counted only a tick's net
    gain, so blows and storms on the player in the same 0.5 s hid any heal. `OnZenHealWatch` (a loop, `HEAL_SAMPLE`
    0.1 s, restarted by `HealWatchKeep` when its beat is 2 s old) adds every rise of the player's Health beyond a
    rise of its maximum (SKSE `GetActorValueMax`: Fortify Health counts nothing, Arcane Fever lowering the maximum
    counts nothing); `HealLinkTick` passes `HEAL_LINK` 0.5 of it on each tick (half the HP, the curator's pick).
    Log: `the heal watch starts (…)` and, every 2 s while there is any, `the player healed N; it healed him M (now
    a of full)` (M is 0 while he is at full).
  - **The Echo bond** (`EchoBond`, `BOND_HEAL` 2): in stages 3 and 4, while one of his Echoes stands, the Health he
    lost since the last look comes back twice over, so a blow heals him by what it cost. Run on every `OnHit`, by
    `HoldHealth` on a loss the hit event has not reached yet (burns, DoTs), and on a bleedout (which then neither
    shifts nor defeats him). Hints: "While his Echoes stand, your blows heal Zen. Cut the Echoes down." (once a
    stage) and "The Echoes are gone: your blows no longer heal Zen." Log every 3 s at most: `an Echo stands (n): B
    blows healed him, L lost given back x2 (…)`. Stage 4 keeps the motes: Zen is only hurt with no Echo standing
    and inside a mote window.
  - **A new set 15 s after the last falls** (`ECHO_EVERY`; curator, asked whether a fixed clock or after the last:
    "15 s after last dies"): the shift brings the stage's set (2 in stage 3, 3 in stage 4: `EchoCount`) at once;
    once none stands (and no set is being placed) the tick starts a 15 s clock (`no Echo stands: a new set in 15
    s`), then a full set comes. A load restarts a running wait whole. The last one's fall says "The Echoes are gone:
    your blows no longer heal Zen. More come in 15 seconds." The first evening build topped up on a fixed 15 s
    clock. **Slain Echoes heal nothing** now (`EchoSlain` only traces `an Echo fell to K; n stand`; `ECHO_HEAL` is
    gone).
- **The 2026-12-07 night round** (the curator's 19:06–19:24 test). The Echo sets, the bond, the heal link and
  `FullHealth` (1885 → 2710) all ran. Complaint: "stage 3 he still just stands there static for a 10 seconds". The
  log timed the 2 → 3 shift at 23 s from the fourth Second's fall to his first dash:
  - the line, tendrils and vanish took 4 s;
  - **9.7 s unseen**, while stage 2's dead (up to 9), 8 motes, 8 glows, the mote of night and its light were each
    disabled and deleted inside the shift. The 1 → 2 shift, which clears none, was unseen for 3 s;
  - he appeared **standing**: Nocturnal's Enter was refused. His feet stood 8 7 7 7 8 16 15 36 over his origin
    (19:16), and 50 22 11… at 18:35; stage 2's and stage 4's rises start near −200. He waited out the 2 s rise
    check;
  - 2 s of StartStage and combat restart;
  - 4 s before the tick's first dash.

  **Stage 3's line never played in any test** (no `line 3 begins`): it was said while his AI was still held for
  the hover. Fixes:
  - The shift hands its clearing to a **cleanup worker** (`Doom*` → `CleanupAsync` → `OnZenCleanup`, mod event
    `ZNC_ZenCleanup`; log `cleared N (why) in X s, in their own thread`). This covers the Echoes, stage 2's dead and
    motes, and the tendrils after the rise. `WorkGen` is still bumped at once.
  - ~~`LeaveHover` sends `IdleNocturnal_Exit` before `IdleForceDefaultState`, as SureAI's Father leaves his float~~
    and ~~`RiseStart` judges the rise by the feet a quarter second in (under −60 = taken), resending the exit and the
    rise~~: both removed the same night, they buried him (next bullet).

  **The stage-3 rise and Nocturnal's graph** (2026-12-07 night, 20:19 test; curator: "after stage 2, Zen does not
  rise from the ground and is not present on stage 3"). The log: the first rise `refused (feet 0)`, then after the exit
  `taken` with the feet at a flat −202 for 5 s, and `stage 3 under way` with his head 94 under his origin: he fought
  all of stage 3 from 2 m under the floor. Read in `mt_behavior` (the list's Pandora output, `scratchpad`
  `nocturnal_graph.py`):
  - `IdleNocturnalEnter` is a local wildcard of `MT_RootBehavior` into `FurnitureState`, nested state 60
    (`IdleNocturnalState`), whose sub-machine `IdleNocturnalBehavior` **starts in `Nocturnal_Sleep`**: the Enter clip
    user-controlled at its first frame, the body ~200 under the origin.
  - `IdleNocturnal_Rise` leaves **Sleep only**, into `Nocturnal_Enter` (the 5 s clip), then `IdleA` (the hover loop).
    **No transition leads back to Sleep.**
  - `IdleNocturnal_Exit` (a local wildcard) goes to `Nocturnal_Exit`, **a state with no transitions out**.
  - `IdleForceDefaultState` is a global wildcard of the root back to `MT_State`. Self-transitions are off.

  The flat −202 is Sleep held (the Exit clip would have moved). The rise record of the day: every rise from a graph
  that had fought on its feet took (stage 2 three times, stage 4 once, 18:30-20:16); every rise a few seconds out of
  the hover failed (18:35: the body went back up toward the hover; 19:16: stood; 20:19: buried). So:
  - **Out of the hover the shift rebuilds him** (`Rebuild3D`): disable, move 400 under his circle, enable, wait for
    the 3D, alpha 0, his AI, ghost and restraint set again, his swing events registered, then onto his circle and
    0.4 s for the new graph. A fresh graph is what the Fog Wood's Lightborn rise from, and disable + enable is the
    console fix that freed MQ16's Yuslan. His `OnUnload` (`ResetFight`!) and `OnLoad` skip while `InRebuild()` (30 s
    this launch; a save keeps the flag, a new launch clears it), his tick registers again if a tick found no 3D, and
    the stage's line is said after the rebuild (a disable cuts a line). Log `a fresh graph (why): 3D back after …`.
  - **`RiseStart` checks the body**, every 0.1 s: under −120 within 1 s (the Enter taken), then 25 over its lowest
    within 0.6 s (the Rise taken), the Rise resent up to twice. Seen (alpha 1) only once climbing. 0 rising, 1 sunk
    but still, 2 never sunk. Not rising: a fresh graph and one more try; still sunk after that, a fresh graph again
    and he stands at once. **Never left in Sleep.** Log `the rise taken: <samples>` / `sunk but still …` /
    `refused, never sunk …`, `; on a fresh graph …`.
  - `LeaveHover` sends only `IdleForceDefaultState` (never `IdleNocturnal_Exit`).

  Unverified in game.

  **The 21:00:55 crash and `Retire`** (2026-12-07 night; curator: "I just crashed in the fight"). Stage 2, the fourth
  Second of the Unsent up, Hall of the First. `crash-2026-12-07-21-00-55.log`: `EXCEPTION_ACCESS_VIOLATION` at
  `SkyrimSE.exe+06ADD27` (ID 37929 +0x17, `mov r9, [rbx+0x38]`, rbx 0), no mod DLL on the stack, the pathing tasklet
  thread running a `CombatPathingRequestGeneric<FindCover>` for a ranged combatant (`CombatProjectileAimController`)
  on the hall's navmesh, a raised Lost One (`FF001242`) on the stack. Disassembled (`scratchpad` `mote/disasm.py`):
  ID 44397 takes the aim controller's `CombatController` and gets its actor from `cachedAttacker` (+0xD0) when
  `handleCount` (+0xC8) is set, else from `attackerHandle` (+0x28) (CommonLib's AE layout), and calls ID 37929
  (the actor's aim heading: its `AimHeadingCurrent` graph variable) **without a null check**. The combatant's own
  handle resolved to nothing: **its actor had been deleted while its cover search was still queued.** The only deleter
  there: `FreeSlot`, which deleted a fallen one's body the moment its slot was reused ("raised 1" at 21:00:52, 3 s
  before). Ranged undead are new in his waves that day (`roster.ZEN_UNDEAD`), and only ranged fighters search for cover.
  The shift cleanup, `ClearSummons`/`ClearEchoes` and a slain Echo (`ZNC_ZenEchoScript.Vanish`) also deleted fighting
  actors on the spot. Now:
  - **`Retire(ref, dust)`**: out of combat (`StopCombat`), disabled (in dust if it stands) at once, **deleted
    `DELETE_GRACE` (20 s) later** by `PurgeRetired`, every tick (after his death the tick runs on until the list is
    empty). A disabled reference keeps its handle, so a late search finds its actor. The list (128) is filled and
    compacted with no native call in between (several threads retire). Every actor deletion in `ZNC_ZenScript` goes
    through it (`FreeSlot`, the cleanup worker, `ClearSummons`, `ClearEchoes`, an Echo with no 3D, `DropRef`).
  - **A slain Echo** stops combat, fades out and waits 20 s in its own death-event thread before `Delete()`.
  - Not changed: the outdoor rite's Second (`ZNC_RitesQuestScript.SendAway`) already stops combat 2 s before.

  The Fog Wood learned the first half on 2026-11-07 (`Doom`: disable now, delete a tick later, for a freed 3D root);
  its one-tick gap is shorter than this crash's 3 s. Unverified in game.
  - The stage's line is said first (from stage 2: right after `Unbind`, once his AI is on).
  - In stages 3–4 he dashes as the stage starts (`NextRush = 0`, `RushTick`).
  - `stage N under way` gives `the shift took S s (vanished at +a, rose at +b)`.

  Unverified in game.
- **Reward:** his sword in his inventory (the Patreon 1H `JS_RelentlessSwordZen`, named **Relentless** since 2026-12-05:
  reforgeable to a greatsword at a forge, Smites 30% stronger, see [RelentlessSwordPatreon](RelentlessSwordPatreon.md))
  and his outfit `0xE20`, the
  **Set of the First** (2026-12-05 19:18, `zen.py` `first_set`, block `0xEA0–0xEBF`; curator: "his crown still says
  "Crown of the second" ... it should be First" and "we should give the armor set a special unique bonus set effect /
  enchantment"). Until then he wore the Wardens' own records and the Seconds' crown. Now his four pieces are their
  own records (`FIRST_SET`), copies of the Warden pieces with new names and values, each enchanted with base
  Enderal's constant-self effects:
  - Plate of the First `0xEA0`: Health +30, magic resistance 10%;
  - Gauntlets of the First `0xEA1`: One-Handed +10, Block +10;
  - Greaves of the First `0xEA2`: Stamina +30, Stamina regeneration +15;
  - Crown of the First `0xEA3`: Mana +30, Entropy +10.
  The enchantments are `0xEA4–0xEA7`. The Seconds keep the Crown of the Second, and the Wardens keep their gear.
  The set bonus uses Enderal's own mechanism, as the Pathless Hand's set does: every piece runs
  `_00E_ArmorSetScript`, with the Tracker cuirass's VMAD pointed at our bonus list `0xEAC`, counter `0xEAD` and set
  list `0xEAB`, and the script holds bonus *i* while *i* + 2 pieces are worn:
  - **2 pieces** (`0xEA8`): Entropy +15.
  - **3 pieces** (`0xEA9`): Health +50 and magic resistance 15%.
  - **4 pieces** (`0xEAA`):
    - **The Dead Remember:** `ZNC_FirstSetDeadEffect` (`0xEAE`, PO3 `OnActorKilled`) casts
      `ZNC_FirstSetRaise 0xEAF` on an enemy the player slays, 0.75 s after the kill. That spell is Enderal's
      `ReanimateCorpseRightHand` (60 s) with its level limit raised from 20 to 100. The effect does nothing in the
      Fog Wood (its arena counts and clears its own dead), and a raised thrall counts against the player's
      summon limit.
    - **Ward of the First:** two ability effects that apply only below 34% Health (`AbResistDamage` armor rating
      +150, magic resistance 25%). There is no visual: Zen's purple aura was rejected on him.
  The set was my design, not the curator's spec. In a save made before this build, Zen still wears the old
  pieces. **The 19:18 `DressFirst` did nothing (20:16 test, curator: "it still says Crown of the second and the
  armor he wears has no enchantment"):** it called `SetOutfit` from `OnLoad` only, and the log had no trace from
  it at all. The save was made beside him, and `OnLoad` does not come for an actor whose 3D is already loaded when
  the save loads. `SetOutfit` with the outfit record he already has is also suspect, since its contents changed
  but the record didn't. Since 20:30 `DressFirst(when)` runs at his load, at the fight's start (`Begin`) and at his
  defeat. It removes the old Warden plate, gauntlets, greaves and Crown of the Second (`ID_OLD_*`, asserted
  against `ZEN_OUTFIT` by `zen.py`), then adds and equips any missing piece of the First by hand (`ID_FIRST0` + 0–3).
  Log line, written whenever it changes something: `the Set of the First (fight): 4 of 4 worn, 4 added, 4 old
  pieces taken off`.
  **The sword was invisible in game (2026-12-04):** its meshes come from the MO2
  mod `Relentless ZEN`, unticked in Ultra since 2026-11-03 (no Wabbajack source; Patreon content needs johnskyrim's
  permission to ship). The plugin is fine. **Ticked again in Ultra the same night** (curator: "Yes, tick it"), with a
  Wabbajack **Ignore** rule (`mods\Relentless ZEN`): the zip it came from is gone and Patreon meshes are not ours to
  bundle, so players still get no blade mesh until johnskyrim allows it (or a source is found). Its own plugin
  `Relentless Sword SE - Johnskyrim.esp` stays inactive; only its 8 meshes + textures are wanted (all 8 model paths
  of `Zenderal - Relentless Sword.esp` and the Echo blade `0xE21` are in it; no other mod ships them).

## Build

```
python -I src/UnresolvedRefsCleanup/tools/00a-serialize-all.py <all dir>     # or a fresh dump of Ultra
python src/Necromancers/tools/04-build-belts.py              # belt textures -> the MO2 mod; belts.json
python -I src/Necromancers/tools/01-build-records.py <all dir>
python src/Necromancers/tools/02-plan-camps.py <all dir> [<cache.pickle>]     # numpy: no -I
python -I src/Necromancers/tools/03-build-camps.py <all dir>     # camps, pentagrams
python -I src/Necromancers/tools/08-build-hall.py                # Zen's hall -> src/Necromancers/HallESP
spriggit deserialize src/Necromancers/NecromancersESP -> Zenderal - Necromancers.esp
spriggit deserialize src/Necromancers/HallESP -> Zenderal - Necromancers Hall.esp   (both in the manifest release)
compile Scripts/source/*.psc: own folder first, then Enderal, SKSE, vanilla, tools.json importDirs, and
    src/Prophecy/Scripts/source (ZP_Aim)                      # -> Scripts/compiled (committed)
python src/Necromancers/tools/05-build-ritual-assets.py        # pentagram textures + meshes -> the MO2 mod (numpy: no -I)
python src/Necromancers/tools/06-zen-face.py                  # Zen's head mesh + tint + red eyes -> the MO2 mod
python src/Necromancers/tools/07-install-zen-voice.py --src <recordings> [--silent]
python src/Necromancers/tools/10-build-night-mote.py          # the mote of night (black sun) -> the MO2 mod (numpy: no -I)
python -I src/Necromancers/tools/13-build-lore.py             # the lore alone (01 + 02 write the same), chests re-based
                                                               # (01 and 13 also write data/SEQ/Zenderal - Necromancers.seq)
python src/Necromancers/tools/14-install-unsent-voice.py --src <takes> [--silent]    # numpy: no -I
```

`01` writes the ritual and Zen records and the TrueHUD ini; `02` writes `zen.json` (and asserts nothing about the
camps changes: `camps.json` stays byte for byte when only the arena moves).

A rerun keeps every surviving camp's ref FormIDs (`camps.json` carries them). The 2026-11-29 dump skipped only
DynDOLOD.esp, Occlusion.esp and Vyn Full Extend (they load after this plugin).

## Open

- **Zen stagger immune (2026-12-08, unverified):** power attacks, shield bashes, Prophecy's staggers (Seismic
  Stomp, the Rage actions) and FHR's poise breaks never stagger him in any stage, and his Echoes still do.
- **2026-12-08 night round (unverified):** on a save that already had the plugin, the Unsent speak (idle lines at
  their camp, alert, combat, death; Papyrus log `ZNC rites: the Unsent's lines ... restarted once in this save:
  TRUE`); examining a camp's crucified corpse counts a rite whose casters are dead and refuses while one lives; the
  Papyrus log has no suspended-stack dumps of `ZNC_RitualScript.OnLoad` near the Vatyr Encampment; Thur's site is
  at Old Ruin (`player.moveto` its floating dead `0x8EA`), out of its pond; each personal document is in one chest
  (chests already opened in a save keep what they held).
- **Selna's Vizor (2026-12-07 night, unverified):** the Unsent's Lost One Lords are our copy `0xE8E` without the
  Vizor. Check on a new tier-IV camp, a tier-IV rite's raised dead and Zen's waves that no Lord drops it.
- **Zen's death (2026-12-07 night, unverified):** after his last words he vanishes, rises from the floor up under
  Malphas' arm, bursts in black and white, and his body falls. Check that he really leaves his bleedout (`out of
  bleedout after S s (still False)`), that he floats and the rise plays, that the three bursts and the flash show,
  and that his body lies near 0 over his circle. Risks: a ragdoll that stays in the air (the kill came out of a
  keyframed float), and a rise refused out of bleedout.
- **The 21:00:55 crash (2026-12-07 night, unverified):** every actor the Zen fight removes is now disabled at once
  and deleted 20 s later (`Retire`). No crash like it should come back; if one does, read its stack for
  `CombatPathing`/ID 37929 and the Papyrus log for which removal came before it.
- **Zen's stage-3 rise (2026-12-07 night, after the 20:19 test, unverified):** check the log for `a fresh graph (out
  of the hover)` with the 3D back within a second, then `the rise taken:` with samples going down past −120 and back
  up, and `stage 3 under way` with his head well over his origin. Risks: a frame of him on his circle at the enable
  (enabled 400 under it to avoid that), and his `OnLoad` running only after the shift has ended (it then takes the
  stage-3 load path: health, music, clocks; harmless, but traced as `the Set of the First (load)`).
- **Zen (2026-12-07 night build, unverified):** the stage-3 shift shorter. Check that the log shows `line 3
  begins`, `the rise taken` (or the retry) for stage 3, `cleared N (the shift to stage 3)`, and `the shift took` well
  under the 19:16 test's 18 s. A `dash` should come within a second or two of `stage 3 under way`. The 19:16 test
  verified the evening build's Echo sets (19:16:20, 19:17:00, 19:18:06; one of the second set had no 3D, `1 Echoes
  stand`), the bond, the heal link and `FullHealth`.
- **Zen (2026-12-07 builds):** the 18:26 test showed the mote of night working (touched, 10 s windows, the mote
  moving) and Echo dashes; it failed on the storms, the heal link and the stage-3 start (the evening round). **Evening
  build, unverified:** no damage on Zen or an Echo from Retribution's storms, Penance or Absolution (no Echo `fell
  to None`); in the first seconds of stage 3 he rushes and swings at once (`stage 3 under way`, then `dash` lines
  before `2 Echoes stand`); the heal link (drink a potion or cast a heal in stage 3 below full Health: `the player
  healed N; it healed him M`); the Echo bond (blows heal him while an Echo stands, the two hints, `blows healed
  him`); a new set of Echoes 15 s after the last falls (`no Echo stands: a new set in 15 s`); a
  downed Zen while an Echo stands (`downed while an Echo stands`: does he get up). Still from the earlier build:
  his last words heard, `rearmed`/`shook off`/`SpeedMult` lines, the `rest pose` watchdog, the rift back refusing
  while he lives, whether the doubled Health makes the fight too long, stage 4's motes and his own ward, the mages
  and archers in his waves.
- **The hall's exit (2026-12-06), in game:** it fades in in front of Zen's circle as he dies (the burst, the
  notification), its gold light with it; walking in lands the player inside the real Sun Temple in front of the
  Malphas statue, facing it (no priest standing in the way); on a save made in the hall after he died it is there once the hall loads (`CheckExit`), and the
  rift back after `coc ZNC_ZenHall` leads to the Sun Temple too.
- **The lore (2026-12-06), in game:** members say the idle lines at their camp, the detection lines and the death
  lines in the right voice (men the male take, women the female; loudness next to their bandit grunts); "You. The
  dead described you well." only at the player;
  each camp's chest holds one document (a personal one in a single camp of its tier, the circulated one in the
  rest) and the text reads well in the note / book view (line breaks, the handwritten
  font). The curator may rewrite any text before recording: rerun `13`, then `14`.
- **Other halls, if the Sanctum does not suit either** (survey of all 424 interiors in base 2.1.4.4, largest
  open circle on one level by navmesh clearance; the Throne Room had **350**): Thalgard Crematory
  `ThalgardKrematorium` 412 (818 objects); Old Ishmartep Burial Halls `AltIshmartepL2` 535 (2,817); Gravespath Root
  Hall `DGraeberpfadeL1` 513 (1,508); Old Askamahn upper level `DesertAltAskamahnL1` 622 (1,997); FS's Old Temple
  Heart `FSNQR05Temple03` 957 (3,159); Starcity Nexus Bridge `StarCityNexusBridge` 969 (1,007). Churches rendered on
  2026-12-05: Riverville's temple `FlusshaimTemple`, Malphas' temple `CapitalCityMalphasTemple`, the Forgotten
  Temple, Thalgard's order monastery, the forest monastery. The hall plugin (ESL) has 10 IDs left after the
  Sanctum: anything bigger needs a full plugin or the room cut down further.
- **The Second at the last rites (2026-12-06, unverified):** with `set ZNC_RitesBroken to 26`: the portal and his
  fade-in at a kindling rite, his footing 150 out of the centre on sloping camps, the bleedout → portal/ink exit and
  the trace's `in alias True` (a running quest given new aliases), a tier-IV camp's own Second standing down (and
  its loot gone with him); with `30`: objective 15's marker, his death, the rift 140 behind his body, the rift
  arming only after the player walks 220 away. His level is the Lord's 50 at whatever camp is left last (a tier-I
  camp included).
- **Zen's hall in game:** `coc ZNC_ZenHall` (or the rift): how dark it really is under the list's ENB (the ambient
  is 17/12/12; raise `LIGHTING` in `08` if it is pitch black, lower it if it still reads as a church at noon), the
  embers and the circle light, the withered banners, the crypt music, the sealed doors, the decal on the rug,
  Zen's intro as the player arrives, his rushes / blinks / flees landing on the floor and not on the arches, the
  filled stairwells and the candles on their bowls, the rift back out (walk-in, the 220 arm), `ReturnPoint`. Not run
  through xEdit.
- **Zen (20:16 test → 20:30 build, unverified):** the curator's report: "the armor set didn't change it still says
  Crown of the second and the armor he wears has no enchantment", "he still says the death line too early", "if the
  player kills one of his Echoes have it heal Zen by 25%".
  - **The set:** see Reward (`DressFirst` never ran; it is now done by hand at load, fight start and defeat).
  - **The last words:** the log had `line 5 begins` and `line 5 ends` in the same second. The INFO's End fragment
    fired with its Begin, so the defeat went on to the finale and the kill 1.5 s into a 7.2 s recording. The xWMA
    length of `znc_zen_znc_zenfinal_00000e45_1.fuz` was measured. The defeat now waits at least `FINAL_LINE_LEN`
    7.6 s after the line begins, and for the End fragment, with 14 s at most. Log: `the last words began after S s;
    their End came after E s; he fell after W s`.
  - **Echoes heal him:** `PlaceEcho` binds each Echo to Zen (`ZNC_ZenEchoScript.Bind`). The Echo's `OnDying` /
    `OnDeath` (once) call `ZNC_ZenScript.EchoSlain`. When the player is the killer, in stage 3 or 4, outside a shift
    and not bleeding out, Zen restores 25% (`ECHO_HEAL`) of his full Health, capped at full. `HealGrace` keeps
    `HoldHealth` from taking the heal back, and the healed Health is the new ceiling (`LastHp`). Kills by anyone
    else, Zen's own volleys included, heal nothing. Echoes placed by an older build have no binding (`no Zen bound`).
    Stage 4 places three Echoes and brings them back 25 s after all three fall, so killing every one is +75%.
    Log: `the player slew an Echo: +N Health (a -> b of full)`. **Removed 2026-12-07 evening** ("make the clones no
    longer heal Zen though"): the Echo bond took its place (Zen: The 2026-12-07 evening round).
- **Zen (19:18 build, unverified):**
  - **His last words.** In the 19:01 test the defeat ran (`music 5` at 19:01:18, `defeated` at :26), but the curator
    heard no final line. That build said it in bleedout, still in combat, under the finale.
  - **The fix** follows SureAI's Konstantin (`_00E_MQ08_KonstantinSCN`) before his last words: Aggression 0,
    ghost, `SetNoBleedoutRecovery`, `StopCombat`/`StopCombatAlarm`, and the boss music off.
  - **Then `FinalLine`** says the line and waits for its INFO's Begin fragment. Every scripted INFO now carries
    `ZNC_ZenLineInfo` Begin/End fragments (`line N begins` / `ends` in the log). If the line has not begun after
    2.5 s, Say runs once more; the defeat waits for the End fragment (14 s at most). Only then do the finale and
    the kill come, and `OnDeath` lets the finale ring for 8 s before the music comes off.
  - **What to read in the log:** `the last words began after S s; ended True`, or `the last words did not begin` /
    `never began`.
  - **Also unverified:** the Set of the First (its pieces on his corpse, the set bonus counting, `ZNC First: ...
    risen True`, the ward below a third of Health).
  - **Verified in the 19:01 log:** the stage-2 rise (feet −190 → 0, `floats`, `bound (the hover)` feet 54,
    `combat again (stage 2): 1 by StartCombat alone`), the stage 3 and 4 rises, the combat lines spaced 15–25 s.
- **Zen (18:34 build):** the rise and hover with his AI on and restrained (read `unbound (the shift)` =
  in combat 0, `sheathed True`, the `rises out of the ground` feet climbing from under the floor, `bound (the hover)`
  feet ~50, then `combat again`: does `StartCombat` alone take with his AI off, and does the hover survive it), his
  boss bar back after each shift, how often `levitates (...)` runs; the black-sun mote among the white ones; the
  combat lines (`combat line N` at most every 15–25 s, never the same twice). Verified in the 18:09 log: the shift no
  longer stalls, the motes over the fire bowls, the touch beside a pedestal. Unverified from 18:04: level 100 on
  his bar. From the 17:07 build: the
  vanish (ink, burst, fade), the tendril rings, stage 2 keeping his bar (read `combat
  state` and `AI held` lines; `no TranslateTo with his AI held` means the fallback ran), the motes and the orb's size,
  the ward's swords on the Seconds, the touch range, the Echoes (`Echoes stand`, `an Echo has no 3D`), the music's
  new level.
- **Zen:** the Set of the First in game (see Reward); the 26 recorded lines in game (level against the music, lip sync); shipping the blade's meshes (johnskyrim's
  permission; `Relentless ZEN` is Wabbajack-ignored). Settled 2026-12-05: Zen is the only source of Relentless (the
  blueprint and every recipe deleted, [RelentlessSwordPatreon](RelentlessSwordPatreon.md)). In game: his new look
  (crown, hair, red eyes; no glow; 10% taller), sword and shield in stage 1, the glide (read the `dash from` lines:
  weapon drawn True, lands near 110), the stage-2 levitation (does he rise out of the dust in Nocturnal's hover, how
  often `levitates (...)` repeats, does `SetMotionType(7)` bring him back to normal walking after `lands`), boss bars
  on Zen through every shift and on each Second, the 25% steps on Zen's bar, the music (each stage's section takes
  over at its shift, the loops' wraps, its level against the hall's own music and Zen's lines, the finale's last
  hit as he falls), Retribution volleys landing on the floor, three Echoes, the 20 cap in stage 4, `ResetFight` on leaving
  (also from mid-air).
- **Ritual scenes in game:** the glowing pentagram decal (does it glow, does it hug the ground at the Western Cliff
  lighthouse beach), the ring of violet flames, all going out once the rite breaks (the glow on the next visit), the scorch decal on slopes (all within ±56 of the plane, asserted), candles, the floating
  skeleton and its bob, the 20 s rite and the risen dead, the fall when the casters die, the count and the rift.

- Belt metal islands for the tunic, mail and both plates (leather all over now): pick them from a render.
- In game: the Eclipse robe's and cloak's SMP cloth (Pretty's XMLs win), and the soulbinders' plates over the
  gloves and boots.
- Tier IV: 4 camps of 7.
- In game: faces (Traits facegen), summons and reanimation, members sitting/sleeping, props on slopes, the belts,
  allied undead, difficulty per tier, Papyrus load.

## Side finding (2026-11-29, not fixed here)

- **Zenderal - Goblins and Enemy Density forward Enderal 2.0 cell headers.** Their tools read
  `reference/base/` (2.0.12.4) as the base for cells no mod overrides: 16 of Goblins' and 76 of Enemy Density's Vyn
  cell headers equal 2.0's and drop what 2.1 added (OcclusionData, MaxHeightData, cell flags; a Location in 8 cells).
  Fix: point both readers at `reference/base-2.1.4.4`, rerun them.
