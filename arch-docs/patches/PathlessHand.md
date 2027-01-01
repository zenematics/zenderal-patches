# The Pathless Hand — thieves' guild questline (design)

## Current summary

> The former `CLAUDE.md` allocations row, moved here verbatim on 2026-12-27. Keep it current: it is the
> short version of this doc.

- **Ships:** `Zenderal - Pathless Hand.esp` + 11 `.pex`
- **Block:** `0x800–0x9DE`, the Penny's copied objects `0xC00–0xDC1` (412, The False Dog) + dialogue `0x900–0x97F`, `0xA00–0xAFF`, `0xB00–0xB61`, the Penny Ring `0xE00–0xE7F` + its room `0xF00–0xF7F` (phase 5 from `0x9E0`/`0xE80`)

Curator's request (2026-11-20): thieves' guild *The Pathless Hand* in Ark's Undercity, its silent backer Mysir Ostric Dal'Penn; design + 281-line voice sheet (`dialogue/lines.csv`) for the whole questline. **Phase 2 built:** the hideout *The Honest Penny* = **a new interior cell `0x806` holding a copy of The False Dog** (the Undercity's tavern: 412 of its objects (its back-room bed left out) + its navmesh `0x807` + an entry in our override of FS's NAVI `000802`, `tools/penny.py`; 2026-11-21 after three tests: SureAI's unused Apothecarii wing dressed by hand "made no sense", then The Drunken Bee was too clean; its fence contract moved to the Pit Ore barrack), entered **since 2026-12-27 from the Old Marketplace** (curator: "theres a door that can't be interacted with we could use"): dead door `002C83:UndercityCutContent.esp` in Undercity Cut Content's cell `0029C9`, made persistent with teleports both ways, **masters UndercityCutContent.esp** (+ RAO for the Old Waterworks contract cell); **Brakk stands out front in the archway** above it (marker `0x8EA`, aside `0x8EB`; the curator first said Bram; the outside twin's recorded lines are Brakk's, and they confirmed "Keep Brakk"), lanterns `0x8F0`-`0x8F3`, the ambush gang `0x8ED`-`0x8EF` on the way there; `PH_HideoutQuest.MoveEntrance` takes old saves over once; the Marketplace drinks stall (`0CC545`, 2026-11-20 to 12-27) is SureAI's again and its IDs `0x8A6`-`0x8A8`, `0x8C8`-`0x8CA` are retired; verified in game the same day, intro through to Halfcrown's offer); **Ostric's booth chair**: the wall shelves beside it left him 44 units, his own width, to stand up in, so they moved 110 toward the door (`0x8F5`-`0x8FA`, `move_shelf`; 2026-12-27, unverified); **no invisible walls**: the Old Marketplace door and Halfcrown's door are locked (requires key) by `UpdateGates` until the player is a member or expected; **the "no dialogue" of Tilda/Odo/Benno over four tests was the voice file names** (every `PH00_Hideout` line installed as `ph00_hideo_...`; the game asks for `ph00_hideout_...`, so subtitles flashed by unvoiced; renamed 2026-11-21 by `tools/03 --rename-old`; speakers are `GetIsReference` on the placed ref since a wrong `GetIsID` guess, both work); Odo/Brakk/Bram got a hello for the appointment window (not a member, `PH_Appointment` 1) at **fixed** INFO IDs `0x969`–`0x96B` (`LATE_INFO_IDS`: every other line's ID is its sheet position, carried by its `.fuz` name, so never shift them), voiced 2026-11-21; a cast member a save left elsewhere goes home 3 s after loading, saved waits restart after a load (`Clock()`); scene lines face their listener (`LOOK_AT`); the cast on ambient packages (`[PH hideout]` trace); 6 NPCs on placeholder Traits faces (Master Thief / Gorm outfits as our own records on the mods' unchanged files), fence (stolen goods) and bar vendors, since 2026-11-28 each with its own container restocked daily from a use-all leveled list (`0x8E6`/`0x8E7`: a save keeps Auto array properties, so never stock through one) (`0x8CB` Odo: lockpicks, Magic Key + teleport scrolls incl. our Penny scroll, thief potions/books, the guild's playable armor `0x853`–`0x858` on base Thief stats as **Set of the Pathless Hand** (enchantments + Enderal's `_00E_ArmorSetScript` set bonus, `0x8DA`–`0x8E5`), and pistol/musket ammo + Apocalypse stealth scrolls added by `GetFormFromFile`; `0x8CC` Tilda: food, drink, restoratives), two invisible gates until the player is in `PH_GuildFaction` (`cqf PH00_Hideout JoinGuild`), 68 hideout lines. **Voiced 2026-11-20** (`tools/03-install-voice.py`, the curator's Motion Array recordings, 1.2× louder, 190 lines; the voice type is the Traits template's, so Tilda's lines go under FS's `VT_FS_Female_Generic_05` too; rerun after each phase). **Phase 3 built** (`tools/phase3_intro.py`): *A Nervous Patron* (Ostric at The Fat Leoran's corner table, escort with barks, ambush scene at the stall, Brakk's door scene, Ostric's word with Bram where Bram stands (stage 33, `PH01_BramScene 0x995`, split from the booth scene's topic list so no voice file is renamed), the booth 120 further back (set re-IDed `0x8BA`–`0x8C0`), Ostric stands (`0x8B9`) through Halfcrown's greeting, sits at her "Sit, both of you" (stage 36) and the business (`PH01_BoothSeatedScene 0x997`) waits for the player to sit; a bard and two dancers (`0x99D`–`0x99F`, refs `0x8C1`–`0x8C7`, Enderal's idle-marker package + its dance music marker); the ambush = a gang of three already waiting at the curator's spot in the Marketplace, on the way in from the Barracks (placed disabled `0x8C8`–`0x8CA`, `0x8A9`–`0x8AB` retired; enabled at the hiring; marker `0x8A8`; extra NPCs `0x98E`/`0x98F`), the booth scene, Halfcrown's offer; a candle on his Fat Leoran table `0x99A`/`0x99B`) and *One Last Contract* (sealed casket in Gaboff's Premium Wares' top-floor chest `09878F` made persistent; seen/unseen by Ark crime gold; return + farewell scenes; membership + the guild's penny; Ostric leaves); Ostric in our copies of the Wayrest Sellsword Set (installed loose by `tools/02`, its plugin unticked). **Phase 4 built** (`tools/phase4_jobs.py`, script `PH_JobsQuest` on board quest `PH03_Jobs`): Halfcrown's five radiant jobs (since 2026-11-22 the player picks the type, one job of each type at once, no daily wait: per-type globals `PH_JobState<t>` `0x8D0`–`0x8D4` / `PH_JobSeen<t>` `0x8D5`–`0x8D9`; her new menu line `PH03_HAL_006` recorded 2026-11-22), each its own restarted quest with targets from hand-checked tables (6 house containers made persistent, 6 Ark merchants, 4 Undercity spots with our markers, 4 quarters by `Pockets Picked`, Ark Prison's empty east cell `00E2C4` locked Adept by script); heat = Ark + Undercity crime gold; ranks at 3/8/14 jobs; rumour hellos. **Dialled back 2026-12-06 (curator): intro + trial + endless radiant jobs only, the questline and Ostric in a later update; the PH04 purge rumours + "trouble" topics off (`STORY_RUMOURS = False`, IDs `0xB64–0xB71` kept for it).** **Jail break:** Benno's old way = SureAI's NQ_G_07 lever `13F9C5` + trapdoor `13F9B6` (alias script passes the player while no NQ_G_07 quest is in progress, everything put back after); curator's option: Odo sells one **Scroll: Teleport to the Honest Penny** per jail break at 35% of its reward, handed to the prisoner (a real SCRL `0x9BD` since 2026-11-28, readable by the player: Enderal's TeleportPlayer to the Penny; misc `0x9B8` retired) (since 2026-11-22 plays Enderal's teleport sequence on them and tells the job, which had snapped them back). Since 2026-11-22 the cell also takes a key `0x9DA` carried by lower-floor guard `14C08C` (the job swaps in its own keyed copy of the door, `0x9DC`: no script can set a lock's key), and guards attack the freed prisoner (`PH_EscapeeFaction 0x9DB`, SetEnemy at runtime). **The Penny Ring** (2026-11-30, `tools/fightclub.py`, quest `PH08_Ring`): a fist-fighting club in the back room, the ring on the open floor 101 clear of the walk to Halfcrown; Wexley Bell (bets 50/100/250 on Hagen or Tobin, paid double; sign-up fights through Enderal's own brawl, 100 purse), two bare-chested brawlers fighting a bout every 75 s while the player is in the Penny, three patrons on SureAI's spectator packages; 20 lines (`PH08_*`), voiced 2026-11-30. Tests 1-2: the quest ran but Wexley/Hagen/Tobin could not be talked to (on a `HoldPosition` package, as the hideout's first cast was) and the fighters roamed the tavern; third build (curator's spec): sandbox packages, 15 s break after each knockdown, a no-circling combat style + 250-unit leash, a bet fades to black and starts its match, plus a SEQ file and a one-time scripted quest restart as backstops. Test 3: `StartCombat` made them chase round the tavern; test 4: Wexley talks (the sandbox fixed it: **an NPC on a `HoldPosition` package cannot be talked to**, verified), but SureAI's UseWeapon pit-fight package left the unarmed fighters standing; fifth build scripts the bout (ghosts on Weapon Drawn hold packages to fight marks `0xE30`/`0xE31`, the script swings and deals the damage); test 5: single punches, nobody went down (NPC health regen outhealed them), MoveTo jumps, Wexley in the way -> sixth build: combos of 2-4 landing on `HitFrame` within reach, HealRate 0 for the bout, own allied faction `0xE32` + IgnoreFriendlyHits (no combat), no mid-bout snaps, Wexley seated at the bar's end (chair `0xE33`, `_DefaultSitLinkedRef`); test 6: still few hits, "dodges" = FHR's `Brawler - NPC Addon` side-step feints (`FakeHit`, no swing; 25% a side via FHRDirectionalFrequency) -> seventh build lands on `FakeHit`/`HitFrame` after a swing, punch sounds `0xE34`/`0xE35` + a flinch per hit, combos only within 115; test 7 ("nothing changed": FHR's cooldown spell only holds after a side attack, regen still healed them) -> eighth build: fighters join FHRDirectionalFrequency's opt-out faction for the bout, regained health taken off each tick; test 8 (0 feints; real punches hit the crowd; "Tobin wins" = a 4-4 streak of coin-toss attackers; fighters drifted off their marks, two bouts stuck 115.5 apart) -> **ninth build (2026-12-04): the ring room** (`tools/ringroom.py`): the back room's east wall moved 512 east under new FormIDs (`penny.build(pull=...)`, no other copy ID shifts), a raised stockade ring with ropes and a step in the new bay, its own navmesh (`navedit.compact`), seven ghosted patrons all round it; markers re-IDed `0xF40`+ (floor ring's `0xE10–0xE18`/`0xE30`/`0xE31`/`0xE33` retired), the attacker balanced, damage scaled to health, drifted fighters sent back (`Recentre`); test 9: the bay unlit until stepped into (outside the False Dog's main room box) -> tenth build stretches RoomMarker `0xC0D` over it (`widen_room`); same build (curator's screenshot): Wexley stands by the step on marker `0xF49` (chair `0xF44` retired, Patron E to `0xF58`) and the fighters box in Muay Thai, F2's fist set (StanceMovesets `npc_factions` = `PH_RingFighterFaction`; its clips send `preHitFrame`, never `weaponSwing`, which the bout script now takes as the swing); test 10 (single punches, stumbling, no tracking): eleventh build presses each follow-up on the attacker's `MCO_WinOpen` (it went in 0.7-0.9 s after the hit, past Muay's jab window), Reach 100, only a combo's last punch staggers; test 11 (rigid, jittery: SetAngle snaps up to 77 degrees, 38 apart, slow): twelfth build has the defender keep 60 in front of the attacker with `KeepOffsetFromActor` (no script turning mid-bout, no step-ins; unproven in Enderal), WeaponSpeedMult 1.35, 0.25 s tick; test 12 ("rotate 90 degrees for no reason"): their `HoldPositionWithTravel16` fight package walked each back to his mark after every punch that moved him 16 off it, left facing the walk (every combo began 75 apart = the marks), and KeepOffsetFromActor stood the defender 95 degrees off -> thirteenth build: from "fight!" `PH_RingFighting` 2 = plain HoldPosition packages `0xF59`/`0xF5A` (never travel), no KeepOffset, a facing loop in its own thread (mod event `PH_RingFace`) turns each toward the other at most 8 degrees a pass; test 13 ("barely do anything"): facing fixed (< 4 degrees) but the loop had no wait, spun on instant getters and starved the script (punch on screen at :53.8, handled at :00), and they stood clinched 39 apart -> fourteenth build: the loop waits 0.1 s a pass, a last punch or combo end inside 55 knocks the defender back (stagger 0.5), no 2 s pre-combo wait, real-second timing traces; test 14 ("still slow, rigid and not fluid"; "block when they can and combo when attacking"): swing lag fixed (0.26-0.83 s) but a tick takes 0.6 s and an NPC out of combat has no footwork -> fifteenth build: the combat AI fights (`UseCombatAI`, SureAI's Bash Hole archetype: `StartCombat` at each other, ghosts, `PH_RingBrawlStyle` = verbatim `csHumanMeleeLvl7`, faction no longer allied), the script scores each man's swing on its hit frame (Reach, in front, `IsBlocking` guard, PO3 `IsPowerAttacking` breaks it and staggers) and presses 1-3 combo attacks on `MCO_WinOpen` (65%); `UseCombatAI = False` restores the scripted bouts; test 15 ("they don't fight at all, just move around each other"): 3 swings in 5 s, then 25 s of dueling circles, combat and targets intact -> sixteenth build: no `Dueling`/circling/fallback (offensive 1.0, defensive 0.6) + `Press` (the Fog Wood's `PressTick`: 1.5 s without a swing, within 140, facing -> `blockStop` + `attackStart`, 25% `attackPowerStartForwardH2HRightHand`); unverified. **Odo sells each Set of the Pathless Hand piece for 250** (2026-12-08, curator: Value 77 = 250 / EGO's barter factor at Speech 5, its enchantments `NoAutoCalc` at cost 0, since an enchanted item's value adds its enchantment's cost; unverified). **The cast no longer gets up to watch the ring** (2026-12-08, curator: Ostric and Halfcrown left their chairs mid-dialogue): the bouts are real combat, and every cast package carried `ObserveCombatBehavior`; `no_spectate()` drops it, the cast runs calm copies `PH_CastSit 0x9DD` / `PH_CastSandbox 0x9DE`; the ring's own NPCs keep it; unverified. **The jackets' texture swaps are numbered from the installed mesh** (`number_swaps`, 2026-12-27: Master Thief's plugin is one part off on its male jacket; sleeves and trousers stayed black; unverified). Ostric waits seated in the booth from trial stage 20 (`SeatForReturn`: set behind his chair while the Penny is unloaded; a MoveTo onto the chair had left him stuck). **Heirloom and casket are quest items since 2026-12-26** (player report: sold the heirloom, then neither the report nor the give-up line was offered: stuck; the trial's casket had the same hole): once held, the script swaps them for a reference in a `QuestObject` alias, `VendorNoSale` on them and the evidence, *I couldn't get the heirloom.* whenever the player has none (frees stuck saves), a lost casket is back in its chest; unverified. Generated; read 2.1 from `reference/base-2.1.4.4`; `tools/09` round-trips it. Deployed as MO2 mod with Gorm + Wayrest; three in-game tests 2026-11-20/21, the False Dog build unverified in game

- **Status:** phase 2 (the hideout), **phase 3 (the intro + trial job)** and **phase 4 (the five radiant jobs, ranks,
  rumours, the jail break's Penny scroll) built 2026-11-20**, round-trip through Spriggit
  (`tools/09-roundtrip-check.py`: 506 files, no difference), deployed as MO2 mod `Zenderal - Pathless Hand` with
  `Gorm HDT-SMP Armor` and `Wayrest Sellsword Set`. **First in-game test the same evening (the intro to the Penny):**
  the wing's interior made no sense, the entrance could not be reached, Tilda, Odo and Benno had no dialogue and the
  voices were too quiet. **Rebuilt over three more tests (to 2026-11-21):** the Penny is a copy of The False Dog
  (the Bee came first and felt too clean), the stall in front of the door is open with Brakk standing at it, the doors
  are locked instead of invisible walls, scene lines face their listener, the lines are 20% louder. **The "no
  dialogue" was the voice file names** (fourth test): every `PH00_Hideout` line was installed as `ph00_hideo_...`,
  the game asks for `ph00_hideout_...`, so each line's subtitle flashed by unvoiced; renamed. A cast member a save left
  elsewhere is sent home 3 s after loading, and saved waits restart after a load (see
  [Phase 2 as built](#phase-2-as-built-2026-11-20)); **the latest build is unverified in game**. The purge,
  hunt and pardon are design. Source `src/PathlessHand/`, plugin `Zenderal - Pathless Hand.esp` (ESL), generated by
  `tools/01-build-hideout.py` (+ `tools/phase3_intro.py`, `tools/phase4_jobs.py`) — see
  [Phase 2 as built](#phase-2-as-built-2026-11-20), [Phase 3 as built](#phase-3-as-built-2026-11-20) and
  [Phase 4 as built](#phase-4-as-built-2026-11-20).
- **Dialled back for now (2026-12-06, curator):** *"dial back the pathless hand quest progression to just the intro
  and the radiant quests. in a later update we will expand on the questline and Ostric. just have the Radiant quest
  infinitely repeat."* What ships: the intro (*A Nervous Patron*), the trial (*One Last Contract*, kept: it is the
  intro's end and grants the membership the jobs need), the radiant jobs, which already repeat without end (no
  counter cap; each report stops, resets and re-offers its type), the ranks (top rank at 14 jobs) and the Penny Ring.
  **Off:** the PH04 rumour hellos and Halfcrown's / Benno's "trouble" topics, which foreshadow the unbuilt purge:
  `STORY_RUMOURS = False` in `tools/phase4_jobs.py`. They were the last IDs of phase 4's pool (`0xB64–0xB71`), so no
  other FormID moved, and setting the flag back restores the same IDs. Their 9 recordings stay installed (unused).
  The plugin rebuilt against the deployed one differs by exactly those 14 records. Phases 5-7 (purge, hunt, pardon)
  stay design for the later update.
- **Journal knotwork (2026-12-31):** the seven quests that show in the journal (PH01, PH02 and the five PH03 jobs; the
  other three have no objectives) draw the guild's own piece, a gloved hand holding a penny at the start of a straight
  path, in the journal and beside the compass. `SKSE/Plugins/Knotwork/zenderal-pathless-hand.ini` gives them ID 46 (by
  FormID; the name must start in lower case to beat `_Knotwork.ini`). The piece is Zenderal's alone (curator,
  2026-12-31), so it is not in Enderal Knotworks: `tools/05-build-knotwork.py` adds it to that mod's two Vel'dun
  `knotwork.swf` files. **The built files are not committed and not in the archive** (Nithog's and Jelidity's work):
  install `src/PathlessHand/knotwork/` in `Zenderal - Patch Collection`, with the plugin (it wins over `Enderal Knotworks - Vel'dun UI Patch`), and **rebuild after
  every update of that mod**. Without them ID 46 is a placeholder banner. With Quest Journal
  Overhaul - Enderal Conversion (put in Zenderal 2026-12-31) the same script also builds that mod's Vel'dun quest page,
  `questjournal.swf`, because the page stores where each piece starts and would draw the hand 27 px too far left: it
  goes in Patch Collection too, as an overwrite of that mod's Vel'dun UI patch (Nexus Enderal SE 1238, installed as downloaded). That build also moves the page's Misc Objectives
  screen **from Q and gamepad X, which open Wheeler over the journal (both seen in game), to N and the left stick
  click** (curator, 2026-12-31). Y, U and K were free too; Wheeler itself uses N and the left stick click only while
  editing wheels. Both are hard-coded in the page, so an INI or MCM cannot change them. `interface/quests/Zenderal - Pathless Hand.json` puts
  the quests under Guilds there; its Enderal logo only shows where Knotwork does not choose the piece, and is not
  `PathlessHand` because QJO flickers through every piece on a label it lacks. **A new quest with objectives needs a line
  in both files.** All of it worked in game 2026-12-31, keyboard and gamepad.
- **Navmesh winding fixed and deployed to Patch Collection (2027-01-01), not yet tested in game:** all 208 triangles our generator added for
  the Penny Ring's room were wound clockwise, SureAI's are counter-clockwise (116,975 of 116,975 non-degenerate ones in
  a sample of base Enderal's interiors). `navedit.py` had the rule written down backwards; it now winds them right and
  asserts it. See [the ring room's navmesh](#the-ring-rooms-navmesh-was-wound-backwards-2027-01-01).
- **Curator's brief (2026-11-20):** a thieves' guild in Ark's Undercity with repeatable (radiant) jobs, a
  Nobleman Benefactor who introduces the player and later betrays the guild to the city guard, a hideout bar with a
  guarded private booth, five job types, a purge after 20 jobs, a hunt for the Benefactor and a pardon quest. Fully
  voiced through the curator's Motion Array licence. The Benefactor wears the **Wayrest Sellsword Set**, made into a
  merchant set (more money found, better prices).

## Lore ground truth (what the design leans on)

Everything here was read from `reference/base/` on 2026-11-20. **[verified]** unless marked.

| Fact | Evidence |
|---|---|
| The Undercity is run by the **Rhalâta** (led by "the Father"), not by the Order: *"They handle the bright surface, and the Rhalâta the stinking lower caverns."* There is no Rhalâta faction record; the Undercity runs on `UC_MasterFaction 103476` + `UCCrimeFaction 137A04` | `arch-docs/enderal/factions.md`; FS dialogue |
| Undercity residents pay a **shadow tax**; who can't ends up with broken limbs or in the corpse pit | base dialogue (*"anyone unable to pay their shadow tax ends up ... right in the corpse pit"*) |
| The outcast caste is the **Pathless**; nobles are of the **Sublime Path**; *Mysir* is the honorific | 107 + 56 uses of "pathless"/"Pathless"; *"I'm of Sublime Path"*; *"Mysir, I'm sorry..."* |
| The **Black Libra** is Enderal's assassin order (Jael Tannerson) | FS dialogue |
| The Undercity rose once (**Bloodmoon Riots**; Kilana Hammerfist's riot, 7288, crushed 7290); the Order keeps gas tunnels to put down a revolt | base dialogue |
| **The Golden Sickle** = Ark's merchant guild (`ArkHaendlergilde 0A8D25`, the only lore faction with ranks) | `factions.md` |
| **The Fat Leoran** (`CapitalCityBar01 009906`) is in **Ark, Nobles Quarter** (its outer door `071671` stands in worldspace `CapitalCityUpperCity 07072B`) | door teleport traced |
| Ark's law: `A_CrimeFaction 08D90C` (Ark), `UCCrimeFaction 137A04` (Undercity, jail plumbing only in FS's override) | `factions.md` |
| **Ark, Prison** (`CapitalCityJail01 0098FC`, 1043 forms) already holds a jailbreak: Golden Sickle quest NQ_G_07 (Dijaam) has a prison guard, a cell-door key, a distraction bell and a **secret-door lever** (`_00E_NQ_G_07Mael_PrisonOpenSecretDoorLeverREF`) | cell refs |
| SureAI has copied a whole tavern interior into a new cell before: `FSNQ03Tavern 02B47F` (FS) = The Dancing Nomad with its navmesh, 992 forms | `EnderalFS/Cells` |
| Barter perk entry points exist and are used by Enderal's own talents: `ModBuyPrices` 0.93 / `ModSellPrices` 1.07 on Infiltrator *Devious* `069D2E` | perk record |

Undercity interiors that matter: Main Cavern `0813CB`, Barracks `07FBF0`, Marketplace `0813CC`, Arena `0CBEA5`,
Dust Pit `076E70`, Old Waterworks `0E495B`/`0E495A`, *Fog Sponge Road* (hidden walkway) `0ED974`, taverns
**The False Dog** `0E4959` (490 forms) and **The Silver Cloud** `0CBEA4` (498). All are interior cells, so the
hideout's door goes into one of them.

## Names (chosen 2026-11-20)

| Who / what | Name | Character |
|---|---|---|
| The guild | **The Pathless Hand** | The casteless taking from the Paths. Rejected: The Rusted Sickle, The Shadow Tithe, The Dust Sparrows |
| Nobleman Benefactor | **Mysir Ostric Dal'Penn** | The guild calls him "Penny" behind his back. Rejected: Lodewick Ad'Varren, Barnaby Dal'Quist, Fennimore Ad'Coyle |
| Hideout bar | **The Honest Penny** | Named for the money that built it: "Penny" is Dal'Penn, its silent backer, and he hates the name. (The Crooked Copper was picked first, changed the same day; also rejected: The Blind Lantern, The Last Candle) |
| Leader (job giver) | **Maren "Halfcrown" Vosk** | Feet up in the booth. Earned the name paying half of every crown she owes. Unhurried, amused, never raises her voice |
| Fence | **Odo Scales** | Weighs everything. Buys anything not nailed down "and a few things that were" |
| Mentor | **Old Benno Greywick** | Retired; left two fingers in a Sun Temple lock. Knows every member's story and every job's trick |
| Muscle twin, entrance | **Brakk Ironjaw** | The one who talks |
| Muscle twin, booth | **Bram Ironjaw** | The one who doesn't (one-word barks: fewer lines to record, and a running joke) |
| Bartender | **Tilda Tapwell** | Quick tongue, sells food and drink, jokes and advice |

The guild's name and the Benefactor's secret meet: a Pathless guild forged a Pathless man's Sublime papers.

## Story

### Ostric Dal'Penn: the silent partner who wants out

**Curator's lore (2026-11-20):** Ostric has been the Pathless Hand's **silent partner**, funding the guild, and now
wants to cut ties. The rest of this section is design built around that, not Enderal canon.

- **What he paid for:** his money keeps The Honest Penny's lamps lit, pays the guild's shadow tax to the Rhalâta and
  buys the guards who look the other way. In return: a cut of every job, and quiet work against his trade rivals.
  Only Halfcrown knows who the backer is; Benno suspects; to everyone else he is a rich, nervous client. The bar's
  name is Halfcrown's private joke at his expense.
- **How it began:** he was born Pathless in the Undercity and made his fortune as a sellsword (the armor is **his
  own**, from those years: that is why he is "stronger than he lets on"). The Hand **forged his Sublime Path
  papers**, and bankrolling the guild was the price of its silence. It paid him back well.
- **Why he wants out now:** a seat on the Golden Sickle's council is in reach. A Sublime who funds a thieves' guild,
  on forged papers, would be finished.
- **"Cutting ties" in his first scene** means one last contract, accounts settled, and the guild never says his name
  again. Halfcrown agrees, on the surface.
- **The last contract (the trial job)** is a sealed casket that he calls a rival's heirloom. It really holds the Path
  registry's copy of his forged record. He hires the guild because the guild already knows; he insists an outsider
  with no ties carries it, so no member opens it. The player cannot open it either (quest item).
- **The betrayal:** with the registry copy gone, the only proof left is the guild itself: its books, the forger's
  ledger, Halfcrown. So he cuts ties for good: he sells the hideout to the Order, and his money stops. During the
  radiant jobs the members notice the purse closing (rumour lines: dues late, a bribe unpaid, a guard who no
  longer looks away); he never comes back to the bar.
- **The reveal:** after the purge, the raid captain's orders name him, and his ledger (in the room he rents upstairs at
  The Fat Leoran) holds the partnership accounts: every payment to the Hand, every job he commissioned, the forger's
  fee and what the casket held.

### Arc

| # | Quest | Beats |
|---|---|---|
| 1 | **Intro** (scripted) | The Benefactor at a corner table of The Fat Leoran (Nobles Quarter), in sellsword armor, jumpy, over-tipping. He hires the player to walk him to the Undercity. Comic escort (he insists on routes, startles at rats, carries himself a little too well when a thug steps out). Brakk lets him through: he has an appointment. Bram lets him into the booth. He and Halfcrown talk like partners settling accounts; he is "winding down his interests below"; one last contract: a sealed casket. Halfcrown gives it to the player as a trial, since he wants an outsider |
| 2 | **The trial job** (scripted) | Steal the casket from a noble house (a fixed location, built like the heirloom job) and bring it back sealed. Ostric pays, says goodbye a little too warmly, and leaves for good. Membership, guild key, the fence and the jobs open |
| 3 | **Radiant jobs** (repeatable, below) | From Halfcrown in the booth. Ranks with the job count. Rumour lines track the backer's money drying up (**off since 2026-12-06**: for now the jobs repeat without end and nothing follows them) |
| 4 | **The purge** (after 20 jobs) | Tilda stumbles out of the Marketplace door, wounded: the guards came in with a key. Inside, a raid captain of the Holy Order's guard (*"The Sublime said there'd be a booth in the back"*). **Brakk dies holding the entrance hall** (curator, 2026-11-20); Bram, who only ever says one word, kneels by him: *"...He talked enough. For both of us."* Aftermath: they knew the door, the knock and where the books were; only Ostric knew all three |
| 5 | **The hunt** | His room upstairs at The Fat Leoran (a "Sublime" living in an inn) → his ledger → **Golden Sickle's Basement** `13B612`, where he is buying his council seat from the Sickle's treasurer. The mask comes off for good (*"No more Mysir. No more peach."*): he explains himself, then fights like the sellsword he was. The treasurer, spared, gives up the receipts: half of Ostric's gold went to the Commander who signed the raid writ |
| 6 | **The pardon** | Two routes. Confront the Commander with the receipts (Rhetoric): he signs. Or, if he refuses, steal his seal for Benno, who forges the pardon. Halfcrown makes the player a **Ghost** of the Hand (rank 4) and gives them Ostric's armor; the jobs reopen |

New minor characters, never named in a voiced line so their names stay free: the **Raid Captain**, the **Treasurer**
of the Golden Sickle, the **Commander** (Ark's guard, Holy Order) and two **jail-break clients** (one male, one
female voice, used by every client of that sex).

**After the purge:** every line that needs Brakk alive carries *before the purge* in the sheet's `condition`
(his hellos and topics, Bram's *"...Brakk talks."*, Tilda's Brakk joke, Benno's twins topic, which
`PH07_BEN_005` replaces). Bram stays at the booth.

## The hideout

**Survey (2026-11-20, `tools/00-survey-cells.py`):** top-down renders of 18 candidate cells (navmesh, doors and
where they lead, NPCs, furniture), plus a scan of every interior cell that no load door leads into. Renders are
not committed; rerun the tool to see them.

- **Proposed base: SureAI's unused wing of the House of the Apothecarii**, `UndercityBarracks2ApothekariLower
  0D8E1B` (372 refs, its own navmesh, 2 load doors placed but linked to nothing; no load door anywhere leads in).
  A different layout from the live Pest House (`0DE74F`), so players have never seen it. Lore fit: the Pest House is
  the Golden Sickle's charity (*"The Sickle maintains it ... we might be forced to shut it down"*); its old wing
  closed, and Ostric's money turned it into The Honest Penny. Proposed use:

  | Area | Now | Becomes |
  |---|---|---|
  | South hall, door `0D8F50` (z 56) | entrance | entrance hall, Brakk; Odo's counter beside it |
  | Main room (x −100…800, y 1,000…2,100) | benches, book stacks | the bar: Tilda's counter on the east wall, tables, members mingling |
  | Book towers by `0DEB9A`/`0DEBE6` | reading corner | Benno's corner |
  | West room | 6 cots | members' bunks |
  | Raised north-east platform (z ~300–430), door `0DEAB0` | crates, blue lights | **the booth** (Halfcrown); Bram at its foot; the door = back way out |

  Used in place, not copied: we override the cell header (EGO's winning copy verbatim: EGO swapped one wardrobe,
  `0DEB8F`, to its own container; owner → the guild faction) and add our refs; its two "Sick Person" refs are
  disabled. **To check in game first:** `coc UndercityBarracks2ApothekariLower` (unused cells can have holes or
  dark lighting).
- **Proposed entrance: a dead door in the Undercity Marketplace.** `UndercityBarracks2 0813CC` holds two
  `RiftenDoorLoad01` load doors with no destination and no navmesh link: `0CC545` (north stalls, a Rhalâim stands
  nearby) and `0CC546` (by the market stalls). One gets a teleport to the wing's south door. The Marketplace's header
  is overridden by FS, Kata Hidden Powers and RAO: forward the last winner's. With no navmesh door link, AI cannot
  path through: escorted NPCs are moved through by script when the player passes. **To check in game:**
  `coc UndercityBarracks2`, then `player.moveto 0CC545` / `0CC546`.
- **Option, later: Fog Sponge Road**, `UndercityBarracksHiddenWalkway 0ED974` (title still German: *Unterstadt*), a
  cut hidden walkway with 1,396 refs and a navmesh, also unconnected (6 doors, none linked). It could be the
  booth's secret way out (the purge's escape, the jail break's quiet route home). Check it with `coc` too.
- **Fallback:** copy a whole tavern (shell, furniture, lights and navmesh) into a new cell, SureAI's own
  `FSNQ03Tavern` archetype (= The Dancing Nomad). Rendered: The False Dog, The Silver Cloud, The Fat Leoran,
  The Dancing Nomad, The Drunken Bee, Frostcliff and Silvergrove taverns, Ark's Beer Cellar.
- Other never-connected interiors found: `WarehouseTraps 0D340F` (no navmesh), `IsleOfKorCave`, the Sun Temple
  treasury, an abandoned Riverville house; and quest-only cells (MQ, Starcity) reached by script.
- **Re-dress:** guild banners (Enderal's own cloth/flag meshes), the booth's padded bench and table, the fence
  counter, a stash chest, a job board.
- **Who gets in:** Brakk stands inside the entrance hall; the way past him and past Bram is a **collision box**
  enabled until the player is a member / has an appointment (Enderal's own pattern: `NQG07Dijaam_SC4_EscapeCollision`
  in Ark Prison). Both twins force-greet a non-member.

## What they wear (curator, 2026-11-20)

| Who | Armor | Source and permission (Nexus pages read 2026-11-20) |
|---|---|---|
| Guild members (Halfcrown, Odo, Benno, Tilda, extras) | **Master Thief Armor** (Nexus SSE 141700, FafnyB), installed in Ultra for ProphecySets, its plugin unticked | Page reads *"You are not allowed to use assets from this file under any circumstances"*. **Curator's ruling (2026-11-20): our own records pointing at FafnyB's unchanged files, with the mod a download the player installs, are a visual replacer for our armor and do not breach it.** Nothing of FafnyB's is modified or redistributed. Built that way (also ProphecySets' Veilwalker) |
| Brakk and Bram | **Gorm Armor** (Nexus SSE 119257, Fuse00; helmet, body, gloves, boots; FSMP physics on body and boots) | Asset use allowed without permission or credit (credit anyway); not in paid mods; ask before generative-AI modification. **Installed 2026-11-20** as MO2 mod `Gorm HDT-SMP Armor` (its plugin stays unticked; not yet enabled in Ultra); serialized into `reference/mods/Gorm` |
| Ostric Dal'Penn | Wayrest Sellsword Set (above) | asset use allowed with credit |

Master Thief ships three colours as texture sets: black (default, the Veilwalker look), **brown** (`00080F`) and
**green** (`00080E`), each with its own ARMO records. The guild wears brown, Halfcrown green (with the mantle), so
the Prophecy reward stays black and distinct; no hoods in the bar so faces show. The twins wear Gorm's body, arms and
boots without its helmet, so their identical faces show.

## Radiant jobs

Shape: Halfcrown's dialogue starts a job quest; its aliases are filled by **script from curated lists** (not
Story Manager, not find-matching-ref), so every target is a place we have checked by hand. On completion the
quest stops, resets and can be given again; a global counts finished jobs (ranks, and the purge at 20). Voiced
lines **never say a name or place**: the job's note (`<Alias=...>` text replacement) and the objective carry the
specifics, the way Skyrim's radiant quests do.

| Job | Mechanism | Success / failure |
|---|---|---|
| **Retrieve the heirloom** | Pick a house from a curated list (Ark first, Riverville later); a unique heirloom (new MISC on an Enderal clutter mesh: locket, signet ring, jewelled goblet, war medal...) is added to a chosen **existing** owned container there, flagged as a quest object | Bring it back. Failed if the player is caught (Ark bounty rises during the job) |
| **Plant evidence** | Pick a named Ark NPC from a list; the player gets an incriminating item (forged letter, Rhalâta coin, a ledger page) and must reverse-pickpocket it onto them | The target alias sees `OnItemAdded` from the player. Failed if caught |
| **Remove the competition** | A nameless target (noble, thug, smuggler) spawned from Enderal NPC templates at one of a curated set of spots, with a few guards for the thug type | Target dead. Bonus if the Ark bounty did not rise (no witnesses) |
| **Widespread panic** | Pickpocket *X* times in one of Ark's quarters (each quarter is its own worldspace: Nobles Quarter, Marketplace, Foreign Quarter, South Quarter) | `Game.QueryStat("Pockets Picked")` counted while in that worldspace. Failed if caught once |
| **Jail break** | The client is placed in an Ark Prison cell. The guild knows the prison's secret door (SureAI's NQ_G_07 lever). Get the key (pickpocket the guard / lockpick), escort the client back | Client reaches the hideout and the player's bounty never rose ("no heat"). **Check first** that NQ_G_07's state doesn't own that door/lever |

"Heat" everywhere = `A_CrimeFaction.GetCrimeGold()` (Undercity: `UCCrimeFaction`) compared with its value when the
job started.

**Ranks** (proposed, by jobs done): Footpad (0) → Cutpurse (3) → Shadow (8) → Fingers (14) → Ghost (20, given
after the pardon). Rewards: gold per job scaling with rank, the fence's stock improving with rank.

## Services

- **Fence (Odo):** vendor faction that buys stolen goods, its own chest, stock from leveled lists. **Daily
  refresh:** the engine's vendor reset is global (`iDaysToRespawnVendor`), so the chest is refilled by script at
  6:00 each game day instead.
- **Bartender (Tilda):** food/drink vendor (Enderal's tavern lists), jokes and advice as topics.
- **Mentor (Benno):** lore topics (the guild's history, the Rhalâta and the shadow tax, the Bloodmoon Riots, each
  member) and one tip topic per job type.

## The merchant set (the Benefactor's armor)

**Source:** Wayrest Sellsword Set (Nexus SSE **103601**, by **Pulcharm**; archive in MO2 `downloads/`). Read
2026-11-20: `WayrestSellswordSet.esl` (HEDR 1.70, master `Skyrim.esm`) = helmet (closed + open), cuirass with an SMP
cape, gauntlets, boots, shield and a sword (7 ARMO/WEAP, 8 ARMA, 15 recipes); meshes in
`meshes\pulcharmsolis\wrstknight\`, physics XMLs loose, **requires Faster HDT-SMP**.

**Permissions (Nexus page, 2026-11-20):** asset use allowed **with credit**, not in paid mods; modification
allowed with credit; **"You must ask me before modifying my files through the use of generative AI"**, and forks
need asking. So: our own records point at its meshes and textures **unmodified**; no recolour or mesh edit unless
Pulcharm agrees first. Its plugin stays unticked (Skyrim recipes and stats); its BSAs load only with that plugin,
so the files are installed loose (ProphecySets' Woodland Wizard precedent).

**"Wayrest" is a Tamriel name** — renamed for Enderal (proposal: *Coin-Warden's* plate, or after the Benefactor).

**Effects (proposal; numbers to balance against EGO's armor ladder like ArmorBalance):**

| Piece | Effect |
|---|---|
| Helmet | Buy 6% cheaper (`ModBuyPrices`) |
| Cuirass | Sell 6% dearer (`ModSellPrices`) |
| Gauntlets | +15% gold looted from containers, bodies and pockets (player alias `OnItemAdded` on gold, not while barter/gift menus are open) |
| Boots | Pickpocket chance up (`ModPickpocketChance`, verify the entry point in Enderal's records) |
| Shield / sword | Hits on people sometimes knock a few coins loose |
| Full set (Enderal's `_00E_ArmorSetScript`, ProphecySets' pattern) | Looted gold +25% and prices a further 5% better |

Obtained from the Benefactor's body (he wears it all game; make sure it drops).

**Risk:** SMP armor in the inventory is where the list's FSMP crash happened (Show Player In Inventory, see
[`mod-gotchas.md`](../modlist/mod-gotchas.md)); test the cuirass and cape in the inventory early.

## Voice

**Line sheet:** [`src/PathlessHand/dialogue/lines.csv`](../../src/PathlessHand/dialogue/lines.csv) (UTF-8 with BOM, opens
in Excel). One row per recording: `file` is the recording's name (`PH01_OST_006_1.wav`; `_2`, `_3` are the next
responses of the same line), `text` is exactly what is said **and** the subtitle (the lip sync is generated from
it, so a recording that changes the wording means changing `text` too), `prompt` is the player's choice (not
recorded), `direction` and `condition` are for the recording and the build. **The whole questline, 284 lines** (277 on 2026-11-20, then 4 for the Penny scroll, 3 "expected" hellos on 2026-11-21)
(2026-11-20): PH00 hideout regulars (75), PH01 intro (59), PH02 trial (18), PH03 radiant jobs (39), PH04 ranks and
rumours (12), PH05 purge (22), PH06 hunt (22), PH07 pardon and epilogue (30). Radiant briefings never name a person
or a place: the job's note and its objective carry those.

**The player's lines (DBVO), 2026-12-04:** the player's choices are spoken by the list's two DBVO voices (Gary,
Mer), which only cover Enderal's own dialogue: **68 of the questline's 73 choices have no file in either pack**
(the five covered: *What do you want?*, *Who are you?*, *What's in it for me?*, *What's the pay?*, *What is this
place?*). [`src/PathlessHand/dialogue/dbvo-player-lines.csv`](../../src/PathlessHand/dialogue/dbvo-player-lines.csv)
is the recording sheet (`python tools/dbvo-player-lines.py sheet src/PathlessHand/PathlessHandESP`, rerun after any
topic change); Odo's priced scroll line gets five names (raw + 46/68/91/114 gold), one recording. Install per voice
into `Zenderal - Pathless Hand` with `tools/dbvo-player-lines.py install ... --voice gary|mer`. Pack rules, levels and
where the audio comes from (Gary = the Vampire ElevenLabs voice, ~1,600 characters for all 68 lines; Mer = the
Witcher's Ciri, not extended): [`voice-files.md`](../workspace/voice-files.md#the-players-side-dbvo-voice-packs).
**Curator's decision 2026-12-04: the player's side stays silent in both voices** (no Gary-only voicing, since Mer
can't be extended). DBVO 2 has no per-topic exclusion (its whole option set is `default_options.json`), so the five
covered choices were **reworded** off the packs' text the same day, in `lines.csv` and the topics' YAML:
*What do you want from me?* (`PH1Ost01`), *And who are you?* (`PH1Ost03`), *What does it pay?* (`PH1Ost06`), *And
what's in it for me?* (`PH1Hal02`), *What is this place, then?* (`PH8Place`). The sheet now reads 73 of 73 unmatched in
both packs. **A new player choice must not copy an Enderal line word for word**, or DBVO voices it: run the `sheet`
step after adding topics and reword any `in pack` row. Rebuilt (round-trip: only the usual Mutagen-default
differences, none in dialogue) and deployed 2026-12-04 11:51; NPC voice files are named by topic/INFO ID, untouched.

**Recording scripts:** `python src/PathlessHand/tools/00-recording-scripts.py` writes one text file per character to
`src/PathlessHand/dialogue/recording/` (gitignored): the casting note, then each line with its file name, situation,
direction and exact text. `--only Ostric,Bram` / `--quest PH05` narrow it. Rerun after any sheet change.

**Casting (for picking the Motion Array voices):**

| NPC | Voice |
|---|---|
| Ostric Dal'Penn | Male, 50s, refined and fussy, comic. Lines marked *THE MASK SLIPS* drop into a low, cold, rougher Undercity voice: the same voice, not a second actor. From `PH06_OST_002` on, every line is the rough voice |
| Halfcrown (Maren Vosk) | Female, 40s, low and unhurried, dry; never raises her voice (except once, in the purge) |
| Brakk Ironjaw | Male, 30s, deep, gruff, deadpan humour |
| Bram Ironjaw | Male, 30s, deeper still; one-word lines and grunts |
| Tilda Tapwell | Female, 30s, quick, bright, cheeky |
| Odo Scales | Male, 60s, thin and precise, a little nasal |
| Old Benno Greywick | Male, 70s, gravelly, warm storyteller, wheezy laugh |
| Thug (ambush) | Male, rough Undercity drawl |
| Raid Captain | Male, 40s, hard and clipped, military |
| Treasurer (Golden Sickle) | Male, 50s, reedy, a panicking clerk |
| Commander (pardon) | Male, 50s, smooth authority that cracks into fear |
| Jail-break clients | One male and one female voice: weary prisoners, rough |

The curator records each NPC in Motion Array; `tools/` installs them as `.fuz` the way FogWood's Rogue does
([`voice-files.md`](../workspace/voice-files.md)). Each new NPC gets **its own voice type**, so Enderal's generic
lines in other voices never come out of their mouths; the cost is that they have no generic combat/idle barks, so
the fighters (twins, Halfcrown, the Benefactor) get a short set of combat barks recorded too.

**Installing (2026-11-20):** `python src/PathlessHand/tools/03-install-voice.py --src "<recordings folder>"` turns each
`<file>.mp3`/`.wav` that the plugin has an INFO for (`dialogue/voice-manifest.json`) into a `.fuz` with Fog Wood's
pipeline (imported from `src/FogWood/tools/03-install-rogue-voice.py`), lip sync from the INFO's own text (it asserts
plugin, manifest and sheet agree), into `mods/Zenderal - Pathless Hand/Sound/Voice/Zenderal - Pathless Hand.esp/`.
**Loudness: each line's speech is ×1.8 (+5.1 dB) over its recording** (`--boost-db`, default `20·log10(1.2 × 1.5)`).
History: 2026-11-20 after the first test the curator asked for 20% louder (×1.2, a tanh soft clipper at 0.9);
**2026-12-06 "they need to be increased by 50%"**: ×1.5 on that. A fixed ×1.8 would have pushed up to 1.3% of a
line's samples into the soft clipper, and a fixed ×1.8 into a limiter raised the peaky lines only +1.1 dB. So the
installer uses Zen's loudness stage (imported from `src/Necromancers/tools/07-install-zen-voice.py`): per line, the
gain (1-3×) whose result, through a lookahead peak limiter (ceiling −1.5 dBFS, 3 ms ramps), reaches the target speech
RMS (samples above 1%). The decoded xWMA is asserted to have no full-scale sample. Measured over the 214 wired
recordings, every line is +3.5 dB over the 2026-11-20 install except two that hit the 3× cap (`PH03_CLM_004_1`
+3.3 dB, `PH03_HAL_032_1` +3.2 dB). The limiter pulls peaks down 4.9 dB at the median and 10.7 dB at the deepest.
The pre-raise files are in `E:/Zenderal-backups/2026-12-06-pathless-hand-voice-before-50pct/`.
**Verified on the deployed files** (each `.fuz`'s xWMA decoded before and after, same samples): 239 files rewritten,
speech +3.2 to +3.6 dB (median +3.52), no full-scale sample, every lip present. The thug's two ambush lines also went
under `VT_Female_Bandit_01` (the 2026-11-21 gang's voices; only the leader says them). Not rewritten: the 11 files
of the PH04 rumour lines switched off the same day (no INFO), still at the old level. Rerun the installer when the
rumours come back.
Recordings for quests not built yet are listed and skipped: **rerun it after each phase is built** and after any text
change. **Voice type = the Traits template's winning one**, not the record's `Voice` field: Tilda's template
`103256` is overridden by FS with `VT_FS_Female_Generic_05 02E7E3` while her record copies base Enderal's
`146530`, so the tool installs every line under both (all others agree). First run: 144 of the 145 wired lines
voiced (`PH02_BEN_002_1` not recorded yet), 53 more recorded for later phases (PH00 combat barks, PH03, PH04).
`tools/00-recording-scripts.py --missing "<recordings folder>"` writes what is still to record into
`dialogue/recording/left/` (80 lines on 2026-11-20, mostly PH05–PH07). Unverified in game.

Per character: Halfcrown 75, Ostric 62, Benno 42, Tilda 19, Brakk 19, Bram 18, Odo 11, Commander 10, the two
clients 6 each, Raid Captain 5, Treasurer 5, Thug 2. Quest and topic EditorIDs are short enough that the `.fuz`
names are never cut, **which the first install rule got wrong**: it always cut the quest to 10, so `PH00_Hideout`'s
82 files went in as `ph00_hideo_...` and played silent until 2026-11-21 (`--rename-old` fixes such an install).

## Build shape and order

- **Plugin:** `Zenderal - Pathless Hand.esp`, ESL, masters Skyrim/Update/FS + **Reverb and Ambiance Overhaul -
  Enderal.esp** (the Marketplace's winning header carries RAO's acoustic space). The hideout reuses an existing cell,
  so the ESL budget is ample: phase 2 used ~190 of the 2,048 IDs.
- **Generated**, like every patch here: `tools/` scripts build cell, NPCs, dialogue and quests from tables.

| Phase | What | Needs from the curator |
|---|---|---|
| 0 | Names, story and scope signed off | picks |
| 1 | Intro + hideout line sheet | recording in Motion Array (can run alongside 2–3) |
| 2 | Hideout: survey, copy, re-dress, door, collision gates, cast placed, fence/bartender working | pick the base layout from renders; first walk-through in game |
| 3 | Intro quest + trial job | in-game test |
| 4 | Radiant framework, then jobs one at a time (heirloom → panic → evidence → competition → jail break) | in-game test of each |
| 5 | Purge, hunt, pardon | recordings, test |
| — | Merchant set (independent; any time) | name; ask Pulcharm if a recolour is wanted |

## Phase 2 as built (2026-11-20)

`python src/PathlessHand/tools/01-build-hideout.py` rewrites `PathlessHandESP/` from tables (never hand-edit it);
`tools/00-survey-cells.py` renders any interior top-down (`--overlay src/PathlessHand/PathlessHandESP` draws ours on
top). Read Enderal **2.1.4.4** (`reference/base-2.1.4.4`); `reference/base` is still 2.0. The generator asserts
every door arrival and NPC is on navmesh (except the Marketplace arrival, below), every FormKey resolves, and the
plugin round-trips through Spriggit (154 files, no semantic difference).

> **Superseded 2026-12-27:** the way in, Brakk's post and the ambush are in the Old Marketplace now, see
> [the last section](#the-way-in-moved-to-the-old-marketplace-2026-12-27). What follows is the stall build.

**The way in:** the dead load door `0CC545` in the Undercity Marketplace is the **back door of a covered drinks
stall**. In the first test its counter stood between the door and the market: the door could only be reached with
collision off. **The stall stands open**: its counter (`0CC03C`–`0CC042`: BarRight01, BarLeft01, five
BarStraight01), the two vertical scaffold planks forming its front below the counter (`0CC52C`, `0CC52D`) and its two
"Closed!" signs (`0EEDA4`, `0EEDA5`) are initially disabled (no list mod touches them: asserted). `0CC545` and the
Penny's door (the copy of The False Dog's own `RiftenDoorLoad01` `0E5E4B`) teleport to each other; arrivals 64 units
out from each door's local +Y (Enderal's own pairs: 40–55), facing away from the door. The Marketplace arrival is
inside the stall, off SureAI's navmesh: NPCs cannot path through it, so escorts are moved by script (phase 3). Door B
`0CC546` sits behind the Ratbar stall, 183 units from any navmesh: unused.

**Brakk stands outside** (curator 2026-11-21: "at the entrance, not inside"), on SureAI's navmesh at the open stall's
front, 80 units north of where the intro's thug steps out, facing the market (`2193, 1473`; his ref `0x8A3` sits in the
Marketplace override). His door scene with Ostric plays there (stage 25, below) and ends on his "Inside.". He joins the
ambush fight: the intro calls `StartCombat(thug)` on him when the thug attacks. Package `PH_GuardStand 0x809` (both
twins): `_DefaultHoldPositionEditorLoc128` minus Weapon Drawn and the Combat override, plus the sandbox's interrupt
flags, so they hold their spot and still greet and talk.

**No invisible walls** (since 2026-11-21: the curator walked into gate 1 and found it confusing). The gates were two
`CollisionMarker` PortalBox walls (`0x89B`–`0x89C`, now retired; a PortalBox's `Bounds` is its full size: SureAI's
prison escape wall `03BD72` is 175 wide across a corridor of about that width). Now the **doors** are the gates:
`PH_HideoutQuest.UpdateGates` locks the Marketplace door `0CC545` and Halfcrown's door (the copy of `0E5E3E`, its own
Adept lock dropped) with `SetLockLevel(255)` + `Lock(True)` ("requires a key", no lockpicking) while the player is
neither in `PH_GuildFaction` nor expected (`PH_Appointment`), and unlocks both otherwise; checked hourly, on joining,
and when Brakk's scene ends. Leaving is never locked (the Penny's own door is a different reference). The gate marker
`0x89D` stays for the script property; it parents nothing.

**The cell: a copy of The False Dog** (2026-11-21, the curator's pick after the Bee felt too clean for the rundown
Undercity). History: first SureAI's never-connected Apothecarii wing `0D8E1B` dressed by hand ("made no sense", a desk
on a stairway; first test 2026-11-20), then a copy of The Drunken Bee (Riverville's tavern `FlusshaimTavern 019C50`;
second and third tests, the same night). Now the **new interior cell `PH_HonestPenny 0x806`** holds a copy of **The
False Dog** (`UndercityBarracks0FalseDogTavern 0E4959`, the Undercity's own tavern), written by `tools/penny.py`: every
placed object (base Enderal with FS's overrides merged per FormKey, FS's deletions honoured) as our refs `0xC00–0xDC1`
(413), and its navmesh (base Enderal's: FS does not rebuild it) as NAVM `0x807` with its door triangle on our door,
plus its entry in our override of FS's navmesh info map `000802:FS`, which holds only that entry (Fog Wood's pattern:
every NAVM needs one, the engine merges NAVI entries per plugin). **Left out (79):** the 19 NPCs; its 5 location
markers; the tavern games (2 tables, 4 chairs, the invisible gambling seat `0E5D65`, 2 chests: their scripts want a
dealer NPC) and the 37 things lying on those tables (cards, dice, coins, quills, a candle, a flagon, the board game:
within 75 units of a table's centre at table height; the Bee's copy had them floating, curator's video 2026-11-20);
the merchant chests (ours sit under the floor); the dance markers; and the False Dog's quest boxes:
`_00E_CQJ04_CheckTavernTGBX` (Jespar's companion quest checks the tavern), `_00E_NQ_G_06_DebugBox`, the dancers'
`_00E_Game_SyncAnimationTGBX`, FS's `SearchChest`. Copies lose their EditorIDs, ownership (the cell owner is the guild),
location references and ref types; links between copies are remapped. Header: the False Dog's lighting, music (its
tavern track `10486D`), acoustic space and image space; name *The Honest Penny*, location `PH_HonestPennyLocation`
(parent `_00E_UEMasterLocation`), owner `PH_GuildFaction`, Interior + Public Area. Block 4 / sub-block 5 (the object
ID's last two decimal digits, the CK rule, checked on base and FS cells). FormIDs are handed out before the riders are
left out, so a rule change never shifts the others. **The `0xC00` block was the Bee's copy until 2026-11-21**: test
from a save that never entered the Bee version of the Penny (a save holds changes to placed objects by FormID). The
real False Dog keeps its own job: phase 4's fence contract moved from it to the Pit Ore barrack (phase 4 below).

**The layout** (`PLACED`, `BEE_ROLES`, `CAST_AT` in the generator; the False Dog's coordinates, floor z −200):

| Where | What |
|---|---|
| Marketplace, outside the door | Brakk (above) |
| Entry hall (door at −556, 342) | the arrival; nothing blocks it any more |
| Common room | the prisoners' arrival marker (250, 20); Ostric's seat while the trial is on = chair `0E5D67`'s copy |
| Bar room (north-east) | Tilda at Samuu's spot (917, −3), his own package `_00E_UC0_SaamuLeaning10x23` on our copy of his marker `0E5DA5`, all day (`PH_TildaWork 0x808`) |
| The fence's corner | Odo at the Undercity Hehler's wall-lean marker (`138269`'s copy, his sit package's linked ref) |
| Tables and book stack (south) | Benno in chair `0E5CCE`'s copy by the book stack |
| South-east corridor, antechamber | Bram before Halfcrown's door (1270, −930), facing the corridor |
| Inner room (behind `0E5E3E`'s copy) | Halfcrown's booth: rug, `CommonTable02`, candle + light, her `UpperChair01L` facing the door (sit package's linked ref), 2 guest chairs (Ostric's `0x897`); the False Dog's bed, dresser and book stacks |
| Under the floor (z −500) | the two merchant chests |

Our own refs keep their first-build FormIDs, so saves keep their actors and props: booth `0x892–0x898`, gate marker
`0x89D`, chests `0x89E–0x89F`, cast `0x8A0–0x8A5`. `0x880–0x891`, `0x899–0x89A` (the first build's bar, tables and
round chairs) and `0x89B–0x89C` (the gates) are retired: never reuse. **Saves from earlier builds** keep the cast
where they stood (an actor's position is saved): `PH_HideoutQuest.Migrate()` sends each one home (`CastCells`: the
Penny, or the Marketplace for Brakk) when the player enters the Marketplace or the Penny (`cqf PH00_Hideout Migrate`
by hand). A save made inside an older Penny leaves the player in a cell that changed under them: `coc
UndercityBarracks2`.

**No dialogue, tests one to three (Tilda, Odo, Benno; really every player topic and scene line).** First the
packages: all three stood on `_DefaultHoldPositionEditorLoc128 0B8178`, a combat-override package (Weapon Drawn,
Combat override, **no interrupt flags at all**); now every cast member runs ambient packages (above). The third test's
`[PH hideout]` trace then showed `PH00_Hideout` running, every package right, nobody in combat, and the dialogue menu
opening for Benno, Tilda and Halfcrown. My reading then: **every line was gated on `GetIsID` of a Traits-templated
NPC**, which SureAI never does, so every speaker condition became `GetIsReference` on the speaker's placed reference
(the six cast refs `0x8A0–0x8A5`, Ostric's `0x998`; the spawned thug by `GetIsAliasRef` on his intro alias 6). **That
was wrong** (fourth test, below): the actors' bases are our own records, so `GetIsID` matched all along. The cause was
the `.fuz` names, which I had wrongly "ruled out": every `PH00_Hideout` line was installed as `ph00_hideo_...`, the
engine asks for `ph00_hideout_...` ([`voice-files.md`](../workspace/voice-files.md)), and a line with no file flashes
its subtitle and is gone. Tilda, Odo and Benno speak only `PH00_Hideout` lines; Halfcrown's and the twins' scene lines
are on `PH01_Intro`/`PH02_Trial` (10 characters, never cut), so only their hideout chatter was silent.
`GetIsReference` stays (it works too). Also ruled out by reading the records: Enderal's blocking branches (none can
catch the cast), list mods overriding the templates' voices, and the topic, branch and response records (the same
shape as Enderal's).

**Scene lines face their listener** (curator 2026-11-21: "our NPCs don't face the person they're talking to"). Every
scene action had `HeadtrackActorID -1` and no `FaceTarget`, where SureAI's scenes set both. `phase3_intro.LOOK_AT`
names who each line is said to (from its text and direction: Brakk's "This one with you?" and "Inside." to the player,
Halfcrown's offer to the player, the thug's first line to Ostric ...); the rest face the previous other speaker. The
Player alias (ID 1 in both quests) joins each scene as a silent actor so it can be a target.

**Vendors:** Tilda = `PH_BarVendorFaction` (copy of the False Dog's, food and drink), Odo = `PH_FenceVendorFaction`
(copy of the Undercity fences': **only buys stolen goods**). Trade opens from their own topics through fragment
`PH_TIF_Barter` (`ShowBarterMenu`), Enderal's per-merchant pattern (there is no generic barter topic).

**Postmortem: both shops sold nothing (2026-11-29, curator: "she only sells 1 potion").** The restock ran (log:
`Tilda restocked: 29 kinds of item`, `Odo restocked: 52`), yet the barter window held only what the merchant carried:
Tilda's one potion is SPID's (NPC Potions gives humanoids one). The vendor factions kept their sources' vendor
location type, `LocationTarget` (near a reference), and the generator pointed it at our Location record
`PH_HonestPennyLocation 0x803`, which is no reference. The engine then counts the vendor as out of place, and an
out-of-place vendor's barter window leaves out the merchant chest. All 52 of Enderal 2.1's `LocationTarget` vendor
factions link a placed ref; its 10 `LocationCell` ones name a cell. Both factions are now `LocationCell` → the Penny
cell `0x806`. Unverified in game.

**The shops (2026-11-28, curator: their stock was not suited to them).**
- **What was wrong:** Odo's daily restock re-added base Enderal's Undercity fence list (Marksman/Light Armor learning
  books, blueprints, a few lockpicks). Tilda's chest was the False Dog innkeeper's (EGO's record: food and drink, no
  potions, plus powder barrels) and nothing restocked it.
- **The containers:** each now has its own, `PH_MerchantOdo 0x8CB` / `PH_MerchantTilda 0x8CC` (the False Dog chest's
  model), as the base of their chest refs `0x89E` / `0x89F`.
- **The restock:** `PH_HideoutQuest.RestockShops` empties both and adds a **use-all leveled list** once a game day
  (`PH_StockOdo 0x8E6` / `PH_StockTilda 0x8E7`, every entry with its count; the same items as the containers). A save
  from an earlier build is restocked at its first tick (`StockBuild` 3).
  - **Postmortem (same day):** the first build passed the stock as `Form[]`/`Int[]` Auto properties
    (`OdoStock`/`OdoStockCounts`, `TildaStock`/...). A save keeps those values, so the Penny scroll added hours later
    would never have reached a save that had run the first build. A leveled list is read from the plugin at every
    restock; change the stock in `ODO_STOCK`/`TILDA_STOCK`, never through a script property. (`ExtraPlugins`/`ExtraIds`/
    `ExtraCounts`/`ExtraShops` are still arrays: rename them if `SHOP_EXTRAS` changes.)
- **Odo** (`ODO_STOCK`):
  - 1200 pennies, to buy stolen goods (EGO's fence had 920), and 25 lockpicks.
  - The four Scrolls of Magic Key (unlock, Apprentice to Master).
  - Ten teleport scrolls: Enderal's list minus the quest-only Kurmai's Cave and Strange Place, plus FS's Undercity
    Barracks. Plus three of our own **Scroll: Teleport to the Honest Penny** a day (below).
  - Thief potions: Invisibility, Fingersmith, Paralysis and Woe.
  - EGO's fence's twelve Sneak / Lockpicking / Sleight of Hand books, at EGO's counts.
  - The guild's armor, below.
  - **Added by the script from plugins this one does not master** (`SHOP_EXTRAS`, `Game.GetFormFromFile`, each
    checked against its serialization by the generator; a missing plugin is logged and left out): Flintlock Bullets
    `0x800` and Silver Musket Balls `0x815` (Zenderal - Flintlock Overhaul); Ordo's Musket Balls, Minié Balls and
    Blunderbuss Scrapnel; Apocalypse's stealth scrolls Pale Shadow, Ghostwalk (invisibility), Shadowbond, Veil of
    Misdirection, Vanish, Shroudwalk and Detonate Lock. Base Enderal has no invisibility or muffle scroll.
- **The guild's armor** (`ARMOR_SETS['shop']`, `0x853`–`0x858`): playable copies of the members' brown Master Thief
  pieces (Armor, Boots, Gloves, Hood, Gear). The NPC outfit copies are `NonPlayable` and carry no keywords, so they
  can't be sold. Each takes base Enderal's Thief set piece's rating, value, weight and keywords: Tunic 23.85, Boots
  9, Gauntlets 8.37, Hood 13.05, light armor, leather. EGO leaves those four as they are, and its Thief tier is
  Smithing 28. The hood is light armor (Master Thief's is clothing); the Gear piece keeps Master Thief's own values.
  - **Set of the Pathless Hand** (2026-11-28, curator: "needs a set bonus and enchantment too"; block `0x8DA`–`0x8E5`,
    `SET_ENCH`/`SET_BONUS` in `01`): Enderal's own set mechanism, copied from Set of the Tracker (`_25E_LSet_Pathfinders*`,
    base 2.1). Pieces are named `(Set of the Pathless Hand) Pathless Hand <piece>`, each with a constant enchantment
    `PH_SetPathlessHand<piece>_Ench` ("The Pathless Hand"; cost 386 = the Tracker's 772 per four effects, by effect
    count). Each runs `_00E_ArmorSetScript` (2.1's `ArmorSetListener` version, the Tracker cuirass's VMAD verbatim) on
    `PH_SetPathlessHand_SetList 0x8E3`, `_Bonuses 0x8E4` and counter `PH_SetPathlessHand 0x8E5`. The effects are base
    Enderal's constant-self enchantment effects:

    | Piece | Enchantment |
    |---|---|
    | Armor | Sneak 8% better, Stamina +15 |
    | Boots | Sneak 8% better, Stamina regenerates 15% faster |
    | Gloves | Lockpicking 12% easier, Sleight of Hand 10% |
    | Hood | Sneak 8% better, Sleight of Hand 10% |
    | Gear | Carry weight +25, prices 5% better |

    | Worn | Set bonus (ability) |
    |---|---|
    | 2 | (I) Lockpicking 10% easier |
    | 3 | (II) Sleight of Hand 15% |
    | 4 | (III) Sneak 8% better |
    | 5 | (IV) movement noise halved (`EnchMuffleConstantSelf` at 0.5, as `EnchArmorMuffle`), prices 10% better |

    The members' NPC outfit copies carry none of it. Needs Enderal 2.1's `_00e_armorsetscript.pex` live (KataPUMB's
    old loose copy is hidden; see [`mod-gotchas.md`](../modlist/mod-gotchas.md)). Unverified in game.
  - **250 a piece at Odo's** (2026-12-08, curator: *"make the pathless hand armor set cost 250 per piece from Odo"*;
    `SHOP_PRICE` / `shop_value()` in `01`). An enchanted item's gold value is its own Value **plus its enchantment's
    cost**: SkyrimSE.exe 1.7.104's `InventoryEntryData::GetValue` (ID 15995) adds `MagicItem::CalculateCost` (ID
    11321) for a constant-effect enchantment, and that returns the stored cost when the enchantment has `NoAutoCalc`
    and the effects' summed cost otherwise (both disassembled). Our enchantments had no `NoAutoCalc`, so their effects'
    cost sat on top of the Thief values. Now each `PH_SetPathlessHand<piece>_Ench` has `NoAutoCalc` at cost 0, and every
    piece's Value (Gear included) is 77 = 250 / the barter factor at the player's starting Speech 5
    (`fBarterMax - (fBarterMax - fBarterMin) * Speech / 100` with EGO's 3.3 / 2.3 = 3.25). So 250 is Odo's asking
    price for a character who has not raised Speech; it falls to about 177 at Speech 100, and lower with barter perks,
    Fortify Barter or the set's own price bonuses. Read from the base form, so pieces already in a save change too.
    The armor ratings, weights and keywords are still the Thief set's. Unverified in game.
- **Scroll: Teleport to the Honest Penny** (2026-11-28, curator: it was a misc item, and Odo's shop had none): a real
  scroll now, `PH_PennyScroll 0x9BD` (FS's Scroll: Teleport to the Undercity verbatim; EGO's value 40 and weight 0.2).
  The misc item `0x9B8` is **retired, never reuse it**; `PH_JobsQuest`'s property is now `PennyTeleportScroll`
  (`Scroll`), a new name because a save keeps an Auto property's value. Its effect `PH_PennyScrollEffect 0x9BE` is FS's
  Undercity teleport effect (its stage condition dropped) with our script `PH_PennyScrollEffect`: Enderal's
  `TeleportControl.TeleportPlayer` to the Penny's landing (`pennysetdown 0x8B8`, the marker Ostric is set down on, at
  the navmesh's height), refused like Enderal's own (a story companion along, `_00E_TeleportGlobal`, the meditation),
  in which case the scroll is given back (our scroll is not in Enderal's refund lists). A jail-break prisoner handed
  one still runs `PH_PennyRecall`; Odo's one-per-job offer (35% of the reward) stays. Unverified in game.
- **Tilda:** EGO's False Dog list minus the powder barrels, plus mead and wine and the restoratives (`TILDA_STOCK`):
  Health, Mana and Morning Air (stamina) potions at the Rancid, Cheap and Standard tiers, and Cure Disease.
- **Properties:** `OdoStockList`/`TildaStockList` (the leveled lists) and `ExtraPlugins`/`ExtraIds`/`ExtraCounts`/
  `ExtraShops`. `cqf PH00_Hideout RestockFence` still works (it restocks both).

**The cast** (placeholder faces: each NPC is Traits-templated on a rarely seen Enderal NPC, which also gives the
template's **voice type** — fine for our own lines, which the voice tool files under that voice type, but generic
barks come out in that voice; RaceMenu presets + own voice types replace them later, Dakeyras' method):

| NPC | FormKey | Template | Voice | Outfit |
|---|---|---|---|---|
| Halfcrown (Maren Vosk) | `0x810` | `_25E_Soeldner01Patrol 095DA9` | `13743A` | Master Thief green + mantle |
| Odo Scales | `0x811` | `_00E_SchneefelstaverneGast05 0DD714` | `023147` (the Undercity fences' voice) | brown |
| Old Benno Greywick | `0x812` | `_00E_CapitalCity_Citizen01 0E03EF` | `0E03EB` | brown |
| Brakk / Bram Ironjaw | `0x813` / `0x814` | both `_03E_BanditDummy 0A1552` (identical twins) | `07BBC6` | Gorm, no helmet |
| Tilda Tapwell | `0x815` | `_00E_Undercity3Dummy03 103256` | `146530` | brown |

All essential + unique, in `PH_GuildFaction` (ranks Footpad…Ghost) and `UC_MasterFaction`, crime faction
`UCCrimeFaction`. Armor pieces are our NonPlayable ARMO/ARMA/TXST copies (`0x830–0x849`) of the source records,
pointing at the mods' unchanged files.

**Dialogue:** quest `PH00_Hideout` (start-game enabled, priority 60) carries the 68 PH00 lines of `lines.csv` (combat
barks wait for phase 5): hellos/goodbyes in two Misc topics, 22 player topics; member-only lines check the player's
`PH_GuildFaction`, Dal'Penn lines check global `PH_TrialDone`. `dialogue/voice-manifest.json` maps each recording
file to its INFO FormID and response number for the `.fuz` tool. Lines are silent until recorded.

**FormIDs:** factions `0x800–0x802`, location `0x803`, quest `0x804`, `PH_TrialDone 0x805`, NPCs `0x810–0x815`, outfits
`0x820–0x822`, armor `0x830–0x849`, refs `0x880–0x8A5` (furniture `0x880–0x89A`, gates `0x89B–0x89C`, gate marker
`0x89D`, chests `0x89E–0x89F`, NPCs `0x8A0–0x8A5`), dialogue `0x900–0x968`. Phase 3 starts at `0x980` for records,
`0xA00` for dialogue.

**To test (in MO2):** refresh (F5), enable `Gorm HDT-SMP Armor` (its `_Fuse00_ArmorGorm.esp` stays **unticked**) and
`Zenderal - Pathless Hand`; tick `Zenderal - Pathless Hand.esp` after RAO and EGO (with the late patches, before
DynDOLOD/Occlusion/Vyn Full Extend). In game: `coc UndercityBarracks2`, find the open drinks stall with Brakk at it;
the door says it needs a key until `cqf PH00_Hideout JoinGuild`. Check: faces and outfits (Gorm's FSMP), Halfcrown
seated in the inner room, Benno in his chair, Tilda at the bar, Odo at his wall, their topics and trade, Odo's stock
changing the next day, Bram's door locked until invited, the door back out landing you in the stall.

**Phase 5 hook:** 22 rows of `lines.csv` carry "before the purge" in `condition` (Brakk dies in the purge; tagged by
the dialogue session 2026-11-20). `tools/01` does not read that tag yet: phase 5 adds a purge-done global and a
`== 0` condition for them.

**Second test (2026-11-20, 23:00, video):** stuck in the entrance room behind gate 1, objects floating in the hall.
The log had the ambush but never `[PH intro] inside The Honest Penny`: the save held `PH_IntroQuest.PennyCell` =
the old wing (**a save keeps an `Auto` property's value**, [`workspace/papyrus.md`](../workspace/papyrus.md)), so
stage 30 never came, `PH_Appointment` stayed 0 and the gates stayed shut. Renamed: `PennyCell` → `HonestPennyCell`
(intro, jobs), `WingDoor` → `PennyDoor` (trial); new names load from the plugin. The intro's arrival also calls
`PH_HideoutQuest.Migrate()` and `StartTicking()`, so a first-build cast is in place for Brakk's door scene. The
floating objects were the gambling tables' riders (above).

**Third test (2026-11-21, after the Bee rebuild):** the gates opened (the renamed properties worked: `[PH intro]
inside The Honest Penny`, the cast migrated), but Tilda, Benno and Odo still had nothing to say and "many
interactions didn't take place" (scene lines). Cause and fix: the `GetIsID` conditions above. The curator also asked
for a rundown Undercity look (the False Dog), Brakk outside the door, and NPCs facing whoever they talk to: all three
in the same build. Unverified in game.

**Fourth test (2026-11-21, 14:31, the False Dog build, on a save made at the stall door in an earlier build):**
- *Brakk was not outside.* The save had him inside the old Penny; `Migrate()` ran only on a cell change, and the save
  was made in the Marketplace, so he was sent home only when the player walked in (`Brakk Ironjaw was not at home` at
  the arrival). The same save knew Ostric had knocked but not when (`knockAt` newer than the save, 0), so the 30 s
  "no scene" fallback opened the door 2 s after loading, before Brakk could play his scene. Fixed: the hideout tick
  also sends home anyone away from home who is not in the player's own cell, every 3 s, so a cast member left
  elsewhere by a save is home 3 s after loading; and the three quest scripts read time through `Clock()`, which
  restarts a running wait after a load (`GetCurrentRealTime` restarts at every launch,
  [`papyrus.md`](../workspace/papyrus.md)), incl. a knock with no time.
- *Tilda, Odo and Benno still silent.* The trace: bases = our records (`FE159810`–`FE159815`), `PH00_Hideout`
  running, ambient packages, the menu opening. The cause was the voice file names (above). `tools/03-install-voice.py
  --rename-old` renamed the 82 deployed `PH00_Hideout` files; all 223 deployed files now match a plugin line, none
  left. Unverified in game.
- The curator asked whether everyone needs a "speak to the boss first" line. Tilda and Benno already talk to anyone.
  Odo, Brakk, Bram and Halfcrown have hellos only for members and for strangers **without** an appointment
  (`PH_Appointment` == 0), so during Ostric's visit and the trial they had no hello and no topic of ours (Enderal's
  generic hello or nothing). **Added the same day (curator: yes):** one hello each for that window, condition text
  `expected` in the sheet = not a member and `PH_Appointment` == 1: Odo *"Halfcrown first. Then we'll talk
  scales."* (`PH00_ODO_002_1`), Brakk *"She's expecting you. Don't make her wait."* (`PH00_BRK_003_1`), Bram
  *"...Boss first."* (`PH00_BRM_003_1`). Their INFOs take fixed IDs `0x969`–`0x96B` (`LATE_INFO_IDS` in `tools/01`):
  every other line's ID is its place in the sheet and the `.fuz` names carry it, so rows inserted mid-sheet must
  never shift them (the build asserts all 223 deployed files still match). Recorded by the curator and installed the
  same afternoon (`--only` the three; 226 deployed files, all matching a plugin line). Unverified in game.
  Halfcrown needs none: she is the boss the others send you to, and she speaks in the booth scene.

**Fifth test (2026-11-21, 16:41):** the intro ran from the stall through Brakk's door scene to stage 35, but Ostric
stood at the top of the Penny's stairs doing nothing. Ruled out: the navmesh (the copy is the False Dog's one NAVM,
all 145 triangles linked into one piece from the landing's triangle 118 to the booth seat's 110, every link
symmetric), its NAVI entry (identical to Enderal's for `0E5E44` but for our IDs), locks (none on the booth or the
four clay-house doors), the sit package (Enderal's `_DefaultSitLinkedRef`, retargeted). Cause: the Marketplace
door's TeleportDestination was **23 units under the landing** (-5.36, the door's own height; the navmesh there is at
17.62): `arrival()` kept the door's z, and its navmesh check allowed 60 units. The player got pushed up through the
floor; Ostric stayed under the navmesh, so he could not path. Enderal's own arrival into the False Dog (the Main
Cavern door `0E5AA1`) is (-500.40, 331.46, 17.62): now `penny.SRC_ARRIVAL`, asserted on the navmesh and within 32
units of the computed one, and `arrival()` takes its height from the navmesh. For saves where he already stands
there, `PH_IntroQuest.WatchStuck`: at stage 35, if he has not moved 16 units in 6 s and is over 400 from Halfcrown,
it logs `[PH intro] Ostric stuck` and moves him onto his booth seat (`BoothChair` 0x897, the trial's own rule).
Unverified in game.

**Sixth test (16:52): still frozen; the real cause.** Entering the Penny, `EnterPenny` brings Ostric at once with
`BringOstric`, which set him **120 units behind the player**. A player coming out of a load door faces away from it,
so behind was the door: x -620, past the door (-555) and the navmesh's edge (-540), inside the wall (navcheck: 123
units from the nearest triangle). He could not take a step. `BringOstric` now sets him 80 units **in front** (in the
Penny the top of the stair ramp, triangle 0, on the navmesh) and logs where; `PH_JobsQuest` had the same 110-behind
teleport for following clients and got the same fix. Stage 35 logs his position and package. (The game closed 6 s
after stage 35, before the watchdog's check.) Unverified in game.

**Seventh test (16:58): the actual cause.** Ostric now arrived on the landing's navmesh with his booth-sit package
(`FE15998A`) and still stood; after 9 s the watchdog moved him onto his seat, and he **vanished**: in game the seat
`0x897` stood at (740, 2211, 252), where the plugin puts it at (1471, -925, -200). The curator's test save kept the
booth set (`0x892–0x898`) where the first build had put them, so his package aimed at a chair outside the False Dog's
rooms (no path: he stood still) and the MoveTo sent him there. The booth set now has **new IDs `0x8B0–0x8B6`**
(`REF_IDS`; the old ones retired, never reuse), which no save has a record of, and the seat property is renamed
`BoothSeat` in both `PH_IntroQuest` and `PH_TrialQuest` (a save keeps a property's old value). The arrival and the
in-front set-down of the two tests before stay right.

**Dialogue that opens up (curator, same day: "you should need to ask what he wants"; "the dialog all needs to flow
and make sense").** A follow-up topic sits in a branch **without** TopLevel and is offered by its parent response's
`LinkTo`, Enderal's own shape (`BardDialogue_Request 149585`); topics, responses and IDs are unchanged, so no voice file
is renamed (all 226 still match). Each follow-up offers its siblings, so the player can keep asking:
- Ostric (Fat Leoran): only *What do you want?*; his pitch opens *Below the city?*, *Who are you?*, *Why not hire a
  guard?*, *What's the pay?*, *I'll take you.*, *Not interested.*; *Who are you?* also opens *That armor doesn't look
  delicate.* (`phase3_intro.OSTRIC_FLOW`, `Phase3.flow`/`link`).
- Benno, trial: *Halfcrown sent me about the casket.* opens *Any advice?* and *Why can't I open the casket?*
- Benno, hideout: *Tell me about the Pathless Hand.* opens Halfcrown, the twins, Tilda and Odo, the Rhalâta and
  Dal'Penn (`01-build-hideout.HIDEOUT_FLOWS`); his fingers stay a direct question; each job tip shows only while that
  job runs (`TIP_JOB`, `PH_JobActive`).
- Halfcrown, jobs: *I want to drop the job.* is offered after *About that job...* (`phase4_jobs`).
Left top level on purpose: Halfcrown's offer after the booth scene (the scene is the pitch), the trade topics (a
barter response cannot link on), Tilda's four, Odo's and the twins' two each.

**A seat at Ostric's table.** His "Sit, if you must" had no chair to offer: `NobleChair02Front` `0x999` on the
table's north side (two place settings laid there; on SureAI's navmesh), facing the table centre (the chair's sit
marker faces local +Y; his own chair is turned 65 degrees off the table, so it is not mirrored).

**Eighth round (2026-11-21, the curator's list after a test).**
- **Brakk at the door.** He now stands 50 units in front of the stall's back door, facing the market
  (`BRAKK_AT`), and once his door scene ends (`OpenDoor` sets `PH_Appointment` and calls `EvaluatePackage` on him) his
  `PH_BrakkAside 0x80A` package walks him 115 units to the south side wall's side (`BRAKK_ASIDE`, marker `0x8A6`).
  **The stall has no navmesh**: SureAI's starts at the stall's front, 304 units out (probed along the door's line at
  every height), and an actor off the navmesh does not walk. The first build of this round therefore put him 328
  units out, at that edge, which was nowhere near the door. The stall floor now carries **our own navmesh island**
  `0x8A7` (`STALL_NAV`, two triangles at the door's height, a 20..110 out, b -150..40 across, with one grid cell as
  SureAI does for small meshes and its own NAVI entry next to the Penny's). It is not linked to SureAI's mesh: only
  Brakk walks on it. The generator asserts it nowhere overlaps SureAI's mesh. The stall's survey: open floor 245 deep
  to the disabled counter, side walls at b -193 / +184, and a door 138 wide. Two consequences: **Brakk no longer joins
  the ambush fight** (he could not reach the thug; he holds the door), and `PH_HideoutQuest.Migrate` moves him back to
  his post (`MoveToMyEditorLocation`) when a save has him more than 300 units from `BrakkPost` in the same cell, since a
  save from an earlier build keeps him out in the Marketplace, where he could never walk back. Linking the island to
  SureAI's mesh would mean overriding its Marketplace navmesh (no list mod touches it); not done.
- **Ostric stops at Bram.** In one booth scene he walked past Bram and sat down while their three lines played. Now
  stage **33** (new) walks him to XMarkerHeading `0x8B7`, 85 units in front of Bram (`PH_OstricToBram 0x996`, radius
  24). There `PH01_BramScene 0x995` plays (Bram, Ostric, Bram), once he is within 120 units and the player within 600
  of Bram, or 20 s after he arrived. Then stage 35 sends him on to the booth, where `PH01_BoothScene` holds
  Halfcrown's lines only. The two scenes are written from the one `SCENES['Booth']` list (`SCENE_PARTS`), so the topic
  EditorIDs (`PH1Booth01..17`) and every voice file name stay as they were. The stuck watchdog now takes its goal
  (the marker at 33, the booth seat at 35) and moves him there.
- **Halfcrown's hood:** the Master Thief set's green hood is added to her outfit (`OUTFIT_EXTRAS`, new armor `0x851`).
- **The Penny's back-room bed** (`_00E_DungeonBedSingleR`, the False Dog's) is left out of the copy
  (`penny.LEAVE_OUT_LATE`, dropped after FormID allocation so no other copy's ID moves; 412 objects now).
- **A candle on Ostric's Fat Leoran table** (curator: "a little dark"): `CandleLanternwithCandle01` `0x99A` on the
  corner farthest from the plates and cutlery, and the booth's `_00E_CandleWarmFlickerNS` light `0x99B` 107 units
  above it.
- **The fire by the door was too loud** to hear Ostric and Brakk: fixed list-wide in
  [`QuieterFires`](QuieterFires.md) (that fire is Enderal's own campfire loop, at the loudest setting).
- **The thug's ambush spot.** The curator marked it on the local map; registering that screenshot against the cell
  (door icons, the navmesh's shape) did not give a reliable point, so the curator sent `player.getpos` from the spot:
  1792.59, -180.69, -470.55. That is near Zorkban and Sons (its doors `0CC509` / `1032E5` 360 / 185 units away), 1824
  units south-west of the Penny's door, on SureAI's navmesh (height there -469.3). XMarkerHeading **`0x8A8`**
  (`AMBUSH_SPOT`, asserted on the navmesh and outside the door trigger) faces away from the door. `PH_IntroQuest`'s
  new property `AmbushMarker` (new, so saves take it from the plugin) spawns the thug there with `PlaceAtMe` on the
  marker (so his sandbox's editor location is the marker, not the door 1800 units off), turned to face the player,
  once the player is within **800** of it. A player who reaches the door (900) without passing the marker gets the old
  spot by the stall (`AmbushOffsetX/Y`). The stage-22 journal text no longer says "by a drinks stall".

### Ninth round (2026-11-21, same evening)

- **Brakk never stepped aside** after his door scene. `PH_BrakkAside 0x80A` was a copy of the guard package
  (`_DefaultHoldPositionEditorLoc128`) pointed at the aside marker, but its template, Skyrim's `HoldPosition
  0503D0`, has one procedure, HoldPosition, which holds the actor **where he stands**: it never travels, so the
  marker made no difference. (The guards' own package only works because they start at their editor location.) Now
  it is Skyrim's `_DefaultHoldPositionLinkedRef512WithTravel 101C01` on template `HoldPositionWithTravel16 0EE526`
  (a Travel procedure while more than 16 units from data input 12, then HoldPosition). Input 0 is the aside marker
  (radius 16) and input 12 is the same marker as a specific reference instead of a linked ref, at walking speed, with
  no Combat override. **A HoldPosition package moves nobody: to send an actor somewhere and keep him there, use a
  `HoldPositionWithTravel*` template.**
- **A gang waits at the spot instead of one spawned thug** (curator: the spawn was jarring, and the leader's "Get him!
  The pretty one too!" calls to more than him). Three placed, initially disabled, persistent actors in the
  Marketplace (`THUG_SPOTS`): the leader (`PH_Thug 0x982`, unchanged, so the scene's voice files still match)
  on the marker, `PH_Thug2 0x98E` (Traits on `_05E_Bandit08_Aggressive`, an Imperial man) and `PH_Thug3 0x98F`
  (Traits on `_05E_Bandit05_Range0800`, a Breton woman) beside him. **Second pick, the same night:** the curator
  moved them to -532.56, -850.68 (`player.getpos`), on SureAI's navmesh (height -561.7), 3842 units from the door and
  about 1220 in from the Marketplace's entrance from the Barracks (`0CF102`), on the way in; the other two stand 90
  left (40 back) and 90 right (40 ahead). The marker `0x8A8` moved with them (an unmoved marker takes the plugin's
  position). The actors moved to **new refs `0x8C8`–`0x8CA`** (the first pick's `0x8A9`–`0x8AB` are retired): they
  had been enabled and had walked about in test saves, which keep an actor where it last stood. For the same reason,
  the script's array and its flag are new names (`AmbushGang`, `gangReady`; were `AmbushThugs`, `thugsReady`). Every
  base bandit has its own fixed face, hence three templates. The walkway is narrow: those are the nearest spots with
  navmesh all round within 40, and the generator asserts it. All three: `PH_ThugFaction`, Unaggressive (they wait
  until the scene ends), Skyrim's `_DefaultSandboxEditorLocation256` (loiter at their spot), Respawn dropped (placed
  actors must not come back). `PH_ThugFaction` is now **Ally to itself** (faction members are not allies by default,
  as Fog Wood found). `PH_IntroQuest.AmbushThugs` (new property, leader first): `Hire()` enables them while the player
  is in The Fat Leoran. A save already past the hiring gets them once the player is outside the Marketplace or more
  than 1500 from the marker. Within 700 of the leader his scene plays (the leader is forced into the thug alias 6,
  whose `GetIsAliasRef` the lines are conditioned on). Then all of them `StartCombat`. If the player strikes first, or
  reaches the door without passing them, they go straight to the fight with no scene. Stage 25 comes when the whole
  gang is down (`CheckThugs` each tick; the leader's alias death still reports the killer for Ostric's line). Entering
  the Penny disables them (`TidyThugs`). The spawning, `ThugBase`'s use and the door-offset fallback are gone.
- **Ostric teleported from the Penny's stairs to Bram** (test 9). The Papyrus log: at stage 33 his running package
  was `000DD723` (`_DefaultSitLinkedRef`, his own NPC's), never `PH_OstricToBram`. The stuck watchdog moved him to
  Bram's marker after 9 s. The Penny's navmesh is one connected piece (145 triangles, the stair landing's triangle
  reaches Bram's), so the path existed. He had been set down at the **player's** height, z 10.9, while the navmesh
  there is at 17.6. The travel found no path from under it, the AI fell back to his own package, and nothing
  re-evaluated it once he had settled onto the floor. Three fixes:
  - `BringOstric` in the Penny moves him onto XMarker **`0x8B8`** (`PENNY_SETDOWN`, on the landing at the navmesh's
    height, asserted with clearance).
  - The watchdog first calls `EvaluatePackage` after 6 s still, and teleports only after 18 s; it logs the package
    both times.
  - `PH_OstricToBram` and `PH_OstricLeave` are rebuilt from Ark's plain `Ark_CityGuardTemple_Travel 0CAF91`.
    `TRAVEL_SRC` was `A2_Starlingdummy_MoveToSpider`, whose copies carried Weapon Drawn and its script fragment
    (SureAI's spider-dummy code on package end). `package()` now refuses a script or Weapon Drawn.
- **Halfcrown's booth 120 further back** (curator: room for Ostric to walk in and stand). `BOOTH` 1560 → 1680:
  her chair is 80 from the east wall (x 1856) and the guest chairs are at x 1591, leaving 230 of open floor inside
  the door (x 1360). The False Dog's dresser with its lamp, wardrobe, barrel and hay behind her, and its rug (which
  the moved booth rug would overlap), are left out (`penny.LEAVE_OUT_LATE`, 406 objects now). **The booth set moved
  to new FormIDs `0x8BA`–`0x8C0`** (`0x8B0`–`0x8B6` retired): a save keeps a placed ref where an earlier build had
  it. For the same reason the chair property is renamed `BoothSeat` → **`OstricChair`** in both `PH_IntroQuest` and
  `PH_TrialQuest`, since a save keeps an Auto property's old value.
  - **2026-11-28 (curator):** the lantern on her table moved from the middle to the table's south end
    (`BOOTH_LANTERN_Y` −68, 8 from the edge), its light with it, under new IDs `0x8E8`/`0x8E9` (`0x8BC`/`0x8BD`
    retired). The generator checks these two against the table top, not the navmesh, which is cut round the table.
- **Ostric stands, then sits on her word; the business waits for the player to sit** (curator). Stage 35:
  `PH_OstricStandBooth 0x99C` (the shared `hold_at_package`: travel, then hold) walks him to XMarkerHeading
  **`0x8B9`** behind his chair. The greeting `PH01_BoothScene` now ends on Halfcrown's "Sit, both of you" and Bram's
  "Mm." (`SCENE_PARTS` `('Booth', 3, 7)`). New stage **36**: his sit package takes over (`PH_OstricSitBooth1` now
  from 36), and objective 36 says "Take a seat at Halfcrown's table". The rest, **`PH01_BoothSeatedScene 0x997`**
  (`('BoothSeated', 7, None)`), starts once the player sits (`GetSitState() == 3` within 350 of Halfcrown) and Ostric
  has sat, or 20 s after her line. Topic EditorIDs are unchanged, so every voice file still matches.
- **A bard and two dancing girls in the Penny** (curator). Enderal's own setup, as in the Silver Cloud and Ark's
  Common Tavern:
  - **Performers:** each stands on an idle marker its placed ref links to, running the one package Enderal's tavern
    dancers use (`_DefaultUseIdleMarkerLinkedRefSkipFallout 0590F8`). The NPCs are Traits copies, no respawn:
    **`PH_Bard 0x99D`** on the False Dog's own `_00E_Undercity0TavernBarde02`, plus **`PH_DancerA 0x99E`**
    (`_00E_Undercity0Dancer01`, the False Dog's dancer) and **`PH_DancerB 0x99F`** (Ark's
    `_00E_CapitalCity_StrangerArea_Gispy_Dancer`), both women.
  - **Placement (`PENNY_SHOW`, refs `0x8C1`–`0x8C6`):** the dancers are on `_00E_Dance_GypsyMarker`s at the False
    Dog's own two dance spots and rotations. Its dance floor is still fenced by four avoid walls (collision layer
    34, x 168–414, y -404 to -241). The bard is on a `PlayLuteMarker` just west of the floor, facing it. Every marker
    is `IsIgnoredBySandbox`.
  - **Music:** a sound marker `0x8C7` over the bard plays `_00E_MUSBard_Dance_AllDanceAttenuatedM` (the Common
    Tavern band's dance music, the copy already 13 dB down, looping). The Penny's music type is the False Dog's
    "tavern silence", so nothing competes.

**Open:** the open stall's height under its awning
(estimated 160+ units from the planks' tilt); the booth's table and chairs were placed on open navmesh in the inner
room, not seen in game.

## Phase 3 as built (2026-11-20)

`tools/phase3_intro.py` (called by `tools/01`) writes two quests, their dialogue, five scenes, five alias packages,
Ostric, the ambush thug, two items and two globals; scripts `PH_IntroQuest`, `PH_TrialQuest`, `PH_TIF_Intro`,
`PH_TIF_Trial`, `PH_ThugAlias` (all compiled, 0 errors). Its lines come from `lines.csv` rows PH01/PH02 by file id
(tables at the top of the module); `dialogue/voice-manifest.json` now holds all 145 wired lines.

**"A Nervous Patron" (`PH01_Intro`, start-game enabled, polls once a second until stage 50):**

| Stage | What happens | How |
|---|---|---|
| 0 | Ostric sits at the far-west corner table of **The Fat Leoran** (chair `00CE5B`; FS's cell header + his ref `0x998`); calls out once when the player comes within 450 | `Say` bark; his own package `_DefaultSitLinkedRef` |
| 20 | "I'll take you." pays 50; he becomes a teammate and follows (alias package `PH_OstricFollow`); barks leaving the tavern, in the streets (3, 45 s apart), at the Undercity gate (Main Cavern) and when the player wanders >900 off; if he is in another cell for 3 s he is moved behind the player | script |
| 22 | (Old Marketplace since 2026-12-27, gang `0x8ED`–`0x8EF`) In the Marketplace within 700 of the gang's leader (since 2026-11-21: three thugs `0x8C8`–`0x8CA` waiting at the curator's spot on the way in from the Barracks, marker `0x8A8`, enabled when Ostric is hired; the leader is `PH_Thug`, Traits on `_05E_Bandit02_Aggressive`); without the scene if the player struck first or reached the door (900) first; **ambush scene** (thug, Ostric's slip), then he attacks | `PlaceAtMe` disabled → `MoveTo` → `Enable`; `PH_ThugAlias.OnDeath` |
| 25 | Ostric's after-fight line (his own one if he landed the killing blow); "knock twice" at the door, then **Brakk's door scene outside** (since 2026-11-21); his "Inside." sets `PH_Appointment` = 1 and unlocks the door | barks, scene `0x991` |
| 30 | In the Penny: 50 more, Ostric moved in (no navmesh link on that door), the cast tidied (`Migrate`); straight on to 35 | script |
| 35 | Ostric walks to the booth (`PH_OstricSitBooth1`, guest chair `0x897`); once the player is within 500 of Halfcrown and he is near (25 s at most), **booth scene** (17 lines) | |
| 40 | Halfcrown's four topics; "I'll do it." → stage 50 (quest complete), Ostric's "I'll wait in the bar" and `PH_OstricSitBar` (table `0x88D`), PH02 begins | `PH_TIF_Intro` |

**"One Last Contract" (`PH02_Trial`):** the **Sealed Casket** (`0x983`, Enderal's strongbox model) is added to Gabor
Gaboff's top-floor chest `09878F` in **Gaboff's Premium Wares** (Nobles Quarter; Adept lock; made persistent for the
alias/property; no quest or list mod touches it — FS_NQ02 only names Mara Gaboff). Benno's three briefing topics.
Ark's crime gold is watched: if it rose during the job, `PH_TrialSeen` = 1 and Halfcrown says "You were seen".
"I have the casket." → Ostric (already in his booth seat, below) → **return scene** → "I didn't look." /
"Maybe I did." (his mask slips) → **farewell scene** → 250 gold (+50 if the player said they didn't look),
`PH00_Hideout.JoinGuild` (gates open for good), the **Pathless Hand Penny** (`0x984`, the guild's sign at the door),
`PH_TrialDone` = 1, `PH_Appointment` = 0 → Ostric walks to the wing's door (`PH_OstricLeave`) and is disabled (stage
100). He returns in phases 5–6.

**Why Gaboff's:** Dal'Geyss' Estate (the obvious Sublime house) is Ketaron Dal'Geyss's from main quest MQ11c (Black
Libra NPCs, a quest chest): a heist there could collide with main-quest state. Gaboff is a merchant (a plausible rival
for Ostric's Golden Sickle seat). The voiced lines never name the house; the objective does.

**Ostric** (`0x980`): Traits on `_00E_CapitalCityCitizen02 0A1A26` (placeholder face, voice `VT_Male_Nobleman01`),
essential, Ark crime faction, Enderal's Duneville steel sword; outfit `0x823` = our copies of the Wayrest cuirass
(with its cape addon), boots and gauntlets (`0x84A–`, Pulcharm's files unchanged, installed loose by
`tools/02-install-wayrest.py` because its BSAs only load with its own plugin, which stays unticked; credit Pulcharm).

**Grey hair (curator, 2026-11-21).** Through the Traits template Ostric also took the citizen's pre-built head mesh,
and a head mesh carries its hair colour baked into each hair-tinted shader: a record's `HairColor` alone changes
nothing on screen. So Ostric **owns the citizen's face** now (no template: `phase3_intro.OSTRIC_HAIR`, record
`HairColor13BrightGrey 0A0438`), and `tools/04-ostric-face.py` writes his facegen
`meshes\actors\character\facegendata\facegeom\Zenderal - Pathless Hand.esp\00000980.nif` into the MO2 mod (not
committed): the citizen's winning head mesh (Enderal NPC Overhaul's) byte for byte, except the hair tint of its four
HairTint shaders (hair, hairline, brows, beard). The face tint stays the citizen's (the mesh names
`FaceTint\Skyrim.esm\000A1A26.dds` by path; present). Tint, measured: the Creation Kit bakes 2 × the record colour
(the citizen's auburn `#302321` sits in the mesh as 0.376, 0.275, 0.259), right for Bethesda's grey textures; the
list's winning hair textures (Sassy's Salt and Wind hair and beard edits, Hvergelmir's brows) are brown, so each
texture's visible strands (alpha > 128) are measured and tinted to average a warm silver `HAIR_TARGET` (128, 122, 114).
Vanilla's greys lean blue and came out blue on the brown textures (rendered before building, `head_render`-style
preview: the renderer must move the hair into the head's local space, PyNifly returns it in world space). The ESL
facegen name `00000980.nif` (local ID, 8 digits) is unverified in game; a wrong name shows as a dark or mismatched
face. Rerun `tools/04` after an NPC Overhaul or hair texture change.

**A fuller moustache (curator, same day: "Bigger, keep beard").** His beard `HumanBeard33` (`HumanBeardShort10.nif`)
became `HumanBeard34 0CDCBE`: Bethesda's own pairing of a heavy moustache running into a chin strip
(`HumanBeardMedium07.nif`) with `HumanBeardShort10` as its extra part (`HumanBeardShort10_Headpart 0CDCC0`), picked
from contact sheets of every human beard fitted to his face (the short beards are all stubble-length). Record:
`phase3_intro.OSTRIC_PARTS`. Head mesh (`tools/04`): the old beard shape stays byte for byte, renamed to the extra
part (a facegen shape carries its head part's EditorID; each part has its own expression `.tri`), and Medium07 is
**fitted the CK's way without the CK**: each vertex moves like its 4 nearest base-head vertices moved from
`MaleHead.nif` to his facegen head (inverse distance ^4). Measured on the beard he had, that reproduces the CK's
fitted `HumanBeard33` to 0.008 units mean, 0.023 max (unfitted 0.41 / 1.13); the tool asserts it each run. The new
shape, skin instance, skin data and partition are written by PyNifly as a `BSDynamicTriShape` with Medium07's own skin
(head bone, partition 130) and spliced in with nifse; flags and transform copied from the CK's beard (PyNifly writes
flags 0); shader, texture set and alpha are copies of the old beard's (both `BeardShort06`). Checks: block sizes equal
the base Medium07's, its 433-vertex dynamic array present, the partition 6 bytes smaller than the base exactly as the
CK's was; render front and three-quarter shows it seated on the lip and chin. Unverified in game (expressions,
lighting).

**Crash on loading a save (16:30, the first own-face build).** Render thread, `SkyrimSE.exe+154C9A0`
(`mov rax,[rdx+0x48]`, rdx 0), material `BSLightingShaderMaterialFacegen` on Ostric's `MaleHeadBreton`. Disassembled:
the caller (ID 107298, `+0x1548A61`) passes the facegen material's `+0xA0`, its **tint texture**, to the texture
setter (107327), and it was null. The game does not take an NPC's face tint from the head mesh: it builds
`data\Textures\Actors\Character\FaceGenData\FaceTint\<plugin>\%08X.dds` itself (`+0x3BFC70`, the only user of that
string), with the FormID masked to `0xFFF` for a light plugin (so `00000980` is right, and the head mesh name follows
the same rule) and after following the NPC's face-template pointer (`+0x1F0`), which is why the templated build loaded
the citizen's tint. With no template and no `FaceTint\Zenderal - Pathless Hand.esp\00000980.dds` the texture stayed
null. `tools/04` now copies the citizen's tint (`E - Textures1.bsa`, 349,700 bytes) to that name (written before the
mesh) and points the mesh's tint slot (texture set slot 6) at it, as the CK writes it; every texture the mesh names
was checked to resolve. **An NPC's own facegen is two files: head mesh and face tint.** Unverified in game.

**FormIDs (phase 3):** `0x980–0x998` (Ostric, thug faction/NPC, casket, penny, two globals, two quests, packages
`0x989–0x98D`, scenes `0x990–0x994`, Ostric's ref `0x998`); dialogue `0xA00–`. PH00's dialogue ends below `0x980`.

**To test:** besides phase 2's steps, enable `Wayrest Sellsword Set` (its `WayrestSellswordSet.esl` stays
**unticked**). New game or existing save: `coc CapitalCityBar01`, walk to the far-west corner. Things to watch, in
order: the call-out; hiring pays 50; he follows through the Nobles Quarter and down into the Undercity (and catches up
when left behind); the ambush by the drinks stall; the door and booth scenes play in order (lines are silent until
recorded, so they move fast); Halfcrown's topics; then the casket (`coc CapitalCityGaborsWarenhaus`, top floor), the
seen/unseen line, the two scenes, fee, penny, gates open, Ostric leaves. Debug lines: `[PH intro]`, `[PH trial]` in
the Papyrus log. Shortcuts: `cqf PH01_Intro Hire` (skip the tavern talk), `cqf PH01_Intro Accept` (take the job;
starts PH02), `help "Sealed Casket" 4` for the casket's runtime ID to `player.additem`.

**Open:** scene lines without recordings flash by (the engine's silent-line timing); package-driven walking inside the
Penny (Ostric to the booth/bar/door) and sitting on the placed chairs are unproven here (the scripts fall back to
moving him); the follow through Ark's load doors relies on the engine's follow + the 3 s catch-up.

## Phase 4 as built (2026-11-20)

`tools/phase4_jobs.py` (called by `tools/01` after phase 3) writes the job board, five job quests, their dialogue, the
marks, the prisoners, the items and the cell overrides; scripts `PH_JobsQuest` (the board), `PH_TIF_Jobs` (every
choice), `PH_TrapdoorAlias`, `PH_PennyRecallEffect` (11 scripts in all, 0 errors). All 43 PH03 and 12 PH04 rows of
`lines.csv` are wired (manifest: 200 lines); 190 recordings installed by `tools/03` (it now lets one speaker name
cover several NPCs: the four prisoners).

**The board (`PH03_Jobs`, start-game enabled, Misc).** **Since 2026-11-22 (curator): the player picks the type, may
hold one job of each type at once, and there is no daily wait.** Each type has a state global `PH_JobState<t>`
(`0x8D0`–`0x8D4`: 0 offerable, 1 running, 2 done/report it, 3 failed/report it, 4 not offerable now) and a seen
global `PH_JobSeen<t>` (`0x8D5`–`0x8D9`). These replace the one-job `PH_JobActive`/`JobResult`/`JobSeen`/`JobReady`/
`NextJob`/`NextVariant`, which are kept only so a running job carries over. `PH_JobsQuest.Ensure` moves a one-job
save's running job into the per-type arrays once, then zeroes `PH_JobActive`. **Until 2026-11-30 it never managed
to:** it opened with `If TIndex != None`, a cast the game fails, and the broken temp made the three `new Int[6]` after
it fail too (`Cannot create an array into a non-array variable`, every tick since 2026-11-22). `TIndex` stayed None,
so `Ensure` ran every tick and remade `TItem`/`TActor`, wiping a running heirloom/evidence/contract/jail job's item
and target (a reason to retest every job type). Now `If TIndex` / `If !Spawned`
([`workspace/papyrus.md`](../workspace/papyrus.md), "Never compare an array to None"); unverified in game.
- *Got any work for me?* gets Halfcrown's new **`PH03_HAL_006`** ("Always. Depends what you've got the stomach for.",
  appended to `lines.csv`; recorded and installed 2026-11-22) while any type is offerable, or *You've already got work* when none
  is.
- Her answer offers one non-top-level choice per offerable type (`PH3Choose<Type>`, prompts in `TYPE_PROMPTS`), each
  answered by one of that type's two offer lines at random. Each choice offers the remaining free types again
  (`flow`), so several jobs can be taken in one conversation. *Nothing today, come back tomorrow* (`PH03_HAL_003`)
  is no longer used.
- Offerable = evidence only while a target lives, the jail break only while no NQ_G_07 quest is in progress
  (`UpdateOffers`, every tick).
- *About that job...* offers *I'm dropping the <type> job* for each running evidence, contract or panic job
  (`PH3Drop<Type>`, all answered by `PH03_HAL_005`). The heirloom and the jail break keep their own give-up lines.
- The reports are per type. `PH_TIF_Jobs` steps: 1–5 take, 31–35 paid, 41–45 failed / dropped / given up (were 10/11).
- **Voice:** `tools/03` now builds one recording into every INFO that uses it (the drop line), and the job lines were
  reinstalled under their new topics and IDs (old files moved out).
- **Heat with several jobs:** each job keeps its own baseline. A rise while an evidence job runs fails it only if the
  player is in the target's cell, and a panic job only if the player is in its quarter; otherwise it only halves
  that job's pay. Seen is no longer tracked once a job is done.

Taking a job restarts that type's quest (`Stop` + `Reset` + `Start`), fills its alias 0 by script and shows the
target's own objective. Every 2 s the script watches each running job; reports pay `RANK_PAY[rank] x TYPE_PAY[type]` (100/150/200/250 x heirloom 1.0, evidence 0.8,
contract 1.5, panic 1.0, jail 1.3), **half if seen**: Ark + Undercity crime gold rose during the job (a paid-off
bounty lowers the baseline). Ranks: Cutpurse at 3 jobs, Shadow 8, Fingers 14 (`PH_GuildFaction` rank + Halfcrown's
rank line once the dialogue closes). Rumour hellos (Tilda, Brakk, Bram, Odo, Benno, Halfcrown) at 5-18 jobs, 40% of
the time; Halfcrown's *Is the guild in trouble?* (15 jobs) and Benno's *Something's wrong* (17). **All three off
since 2026-12-06** (`STORY_RUMOURS = False`; the curator dialled the questline back to the intro and endless radiant
jobs, see Status): switch them back on with the purge. `PH_JobsDone` is what phase 5 counts for the purge; nothing
caps it, and past rank 3 (14 jobs) the jobs simply go on.

| Job (quest, journal name) | Target, from the tables in `tools/phase4_jobs.py` | Done when | Failed when |
|---|---|---|---|
| Heirloom (`PH03_Heirloom`, *A Family Matter*) | one of 5 new heirlooms (signet ring, locket, golden goblet, war medal, silver chalice: vanilla/Enderal meshes, value 0) added to one of 6 house containers: Elumund's Tailoring jewel box (Marketplace), Lateral View jewel box (South Quarter), Graybeard's Potion Palor top-floor chest and Rotang's Bakery chest (Foreign Quarter), Fitzai's Puzzle Box wardrobe and Mirella's top-floor chest (Nobles Quarter). Base-only cells; containers no quest, scene or package names; made persistent by our header copies | the player holds it (it then becomes a quest item, see "Job items cannot be sold" below) | given up (*I couldn't get the heirloom.*, whenever the player has none) |
| Evidence (`PH03_Evidence`, *Pocket Justice*) | a forged letter, Rhalâta blood coin or torn ledger page, to plant on one of 6 persistent merchants: Elumund Nobleyarn, Calicia Erbgoth, Accountant Tiwon, Mirella Godshand, Bawyn Rotang, Porim Ironhoof | the target carries it (reverse pickpocket) | crime gold rises before that |
| Contract (`PH03_Contract`, *Closing Accounts*) | an Unsworn Smuggler (+2 thugs) in the Old Waterworks, a Cutthroat (+1) in the Undercity's Barracks, or a Fence alone in the Pit Ore barrack (was The False Dog until 2026-11-21: the Penny copies it now) or The Silver Cloud, spawned at our persistent marker (the navmesh centroid farthest from doors and people; headers: RAO's for the Waterworks, FS's for the rest) | the mark is dead | given up |
| Panic (`PH03_Panic`, *Light Fingers*) | one of Ark's Nobles Quarter, Marketplace, Foreign Quarter, South Quarter (worldspaces); goal 3 + rank, counted from `Game.QueryStat("Pockets Picked")` while the player stands in that worldspace (inside a house does not count) | goal reached | crime gold rises once |
| Jail break (`PH03_JailBreak`, *The Old Way Out*) | a Pathless Prisoner (4 bodies: SureAI's 2.1 Ark prisoners 01/03 and two Undercity extras, Traits copies) in Ark Prison's empty **east cell**, whose door `00E2C4` the job locks at Adept (it has no lock in Enderal; every occupied cell is lock 255, no key exists) | the prisoner reaches The Honest Penny | the prisoner dies, or given up |

**The jail break.** The prisoner greets the player through the bars (bark); *The Pathless Hand.* (offered only once
the cell door is unlocked) makes them a teammate who follows (alias package, stage 15), with barks for falling behind,
guards near, and the alarm; if they end up in another cell for 3 s they are moved behind the player. **Benno's old
way** is SureAI's NQ_G_07 escape: lever `13F9C5` (initially disabled) opens secret door `13F9B2` (its activate
parent), behind it trapdoor `13F9B6` -> NQG07Sewer -> House of the Actors -> Nobles Quarter. SureAI's trapdoor script
blocks activation and lets the player through only once NQ_G_07Mael >= 50 or NQ_G_07Dijaam >= 72. During a jail break
the board enables the lever (if disabled) and alias `PrisonTrapdoor` (`PH_TrapdoorAlias`) passes the player through;
at the job's end the board closes the secret door and disables the lever again, **unless** an NQ_G_07 quest is in its
own lever window (Mael 45-69, Dijaam 70-99); jail breaks are not offered while either quest is in progress. Prison
survey (cells, locks, guards, the route, quest ownership): 2026-11-20, summarised in the generator's comments. The
prison is base Enderal only (no FS or list-mod override); Ark's crime system jails the player in its west cell.

**Ninth round (2026-11-22, curator's jail-break test):**
- **The cell has a key.** `PH_PrisonCellKey 0x9DA` ("Ark Prison Key, East Cell", a copy of SureAI's
  `_00E_NQ_G_07_DijaamCellKey 13FA1D`) is put on guard `14C08C` (`_30E_CityGuardOutsidePatrol06`, Aggressive, who
  patrols the lower floor 300 units from the cell) when a jail break starts. Take it by pickpocketing him or from his
  body. It comes off him and the player when the job ends. **No script can give a lock a key** (vanilla, SKSE and
  powerofthree have no setter), and a save keeps the keyless lock the first build put on SureAI's door `00E2C4`. So a
  jail break swaps in **our own copy of that door, `0x9DC`** (same base, place and rotation; initially disabled;
  `Lock: Adept`, `Key: 0x9DA`): SureAI's door is disabled and ours enabled, and the reverse at the end. The
  prisoner's *The Pathless Hand.* line now checks our door's lock. Lockpicking still works.
- **Guards attack the freed prisoner.** Before, nothing told them a prisoner was out. When the prisoner is freed
  (stage 15), `PH_EscapeeFaction 0x9DB` is set hostile to `ArkGuardFaction 09B715` at runtime. `Faction.SetEnemy`
  writes both sides, so ArkGuardFaction is not overridden in the plugin; relations in a record are one-way. The
  prisoner is added to the faction and removed when the job ends. The prison's three guards are Aggressive, so they
  attack on sight. The prisoner is Cowardly and flees, and helping them fight is an assault on the guards.
- **The scroll teleport plays and sticks.** It had blinked the prisoner out for a second and back next to the player,
  with no effect. Two causes:
  - **No effect:** Enderal's scroll does its visuals in `_00E_TeleportControl.TeleportPlayer`, not in the magic
    effect, and our copy replaced the effect's script.
  - **The snap-back:** the job read the arrival from the prisoner's cell, which is not the Penny while the Penny is
    not loaded. The follow catch-up then set them in front of the player 3 s later.

  Now `PH_PennyRecallEffect` plays Enderal's sequence on the prisoner: the ascend idle (`IdleT02AscendMale`/`Female`),
  `_00E_MagicProtectionSpellM`, then 2.7 s later `TimeFadeOut01FXS`, then 1.3 s later the blue NPC teleport flash
  `_00E_NPCOorbayaTeleportExplosionBlue` and the Ghostwalk done sound. They are held still meanwhile. It tells the job
  before (`RecallBegin`: the catch-up keeps out, teammate off) and after (`Recalled`: objectives and `Done`). The
  spell lasts 10 s (was 2) so the effect outlives the sequence, and the copied quest-stage condition is gone. The
  jail tick also returns once the job is done, so the old arrival branch no longer repeats `Done` and the "home"
  bark every 2 s.

**The Penny scroll (curator, 2026-11-20).** Odo sells one *Scroll: Teleport to the Honest Penny* per jail break for
**35% of that job's reward** (`PH_ScrollPrice`, shown in the prompt by text replacement; a second line answers when
the player lacks the gold). Handing it to the prisoner (*Read this scroll. It'll take you to the Hand.*) casts
`PH_PennyRecall` on them once the dialogue closes: Enderal's own teleport-scroll effect (`_00E_Teleport_Undercity`'s
flash, shader and sound), then they are set down in the Penny's common room (marker `0x9D0`) and the job is
done. The player still has to get out, and heat still halves the pay. Four new lines for it (Odo x2, the prisoner in
both voices) are in the sheet, not recorded yet.

**FormIDs (phase 4):** board + job quests `0x9A0-0x9A5`, globals `0x9A6-0x9AF` and `0x9BA`, heirlooms
`0x9B0-0x9B4`, evidence `0x9B5-0x9B7`, scroll `0x9B8` (a misc item; retired 2026-11-28 for the real scroll `0x9BD` + effect `0x9BE`), heirloom list `0x9B9`, factions `0x9BB-0x9BC`, marks
`0x9C0-0x9C3`, prisoners `0x9C4-0x9C7`, packages `0x9C8-0x9C9`, recall spell/effect `0x9CA-0x9CB`, markers
`0x9D0-0x9D5`; dialogue `0xB00-0xB61`. The Penny's copied objects took `0xC00-0xE10` (block to `0xE7F`), so
phase 5 starts at `0x9E0` / `0xE80` (the False Dog copy since 2026-11-21 uses `0xC00–0xDC1`).

**To test** (after phase 3's steps; the board needs membership): `cqf PH00_Hideout JoinGuild` if the trial is
skipped, then ask Halfcrown for work. `cqf PH03_Jobs Offer 5` forces the next offer (1 heirloom ... 5 jail break),
`cqf PH03_Jobs Ready` skips the day's wait. Papyrus log: `[PH jobs]`. Watch: each type's objective and marker; the
heirloom in the named container; evidence counted after a reverse pickpocket; the mark and his thugs at the spot; the
panic counter in the objective; the prisoner in the east cell behind an Adept lock, the old way through the trapdoor,
Odo's priced prompt, the scroll's flash; pay halved after a bounty; the rank line at the 3rd report.

**Open:** quest restart by `Stop`/`Reset`/`Start` is unproven here; text replacement in a topic prompt
(`<Global=PH_ScrollPrice>`) relies on the board's TextDisplayGlobals; marks and prisoners are spawned by `PlaceAtMe`
at persistent markers in unloaded cells; a freed prisoner holds position in the Penny (default package) until the
player leaves, then is deleted; panic pickpockets inside houses do not count.

## Ostric waits seated for the casket (2026-11-30)

**Curator:** bringing the casket back, Ostric got stuck trying to sit down; have him already seated with Halfcrown when
the player walks in. **Cause:** he sat at a bar table until stage 30 (the casket handed over), then walked to his booth
chair; after 25 s the script `MoveTo`'d him onto the chair itself, which leaves an actor standing inside the furniture.
In the intro he sits in the same chair fine, starting from his standing spot behind it (`boothstand 0x8B9`). **Now:**
`PH_OstricSitBar` ends and `PH_OstricSitBooth2` starts at **stage 20** (the player has the casket, away in the Nobles
Quarter); `PH_TrialQuest.SeatForReturn` sets him on `boothstand` while the Penny is unloaded (new property
`OstricStand`), so he sits before the player reaches the back room, and if he is still not seated 6 s after the player
is in the cell it sets him there again (3 tries, `[PH trial]`). The stage-30 fallback uses `boothstand` too. Unverified
in game.

## The Penny Ring (2026-11-30)

**Curator:** "make this end of the Honest Penny a small boxing fight club with 2 guys brawling and some patrons around,
have there be a ring leader who takes bets and can also sign you up to fist fight"; "keep access to Halfcrown clear
still". Generator `tools/fightclub.py` (its docstring has the whole shape), quest `PH08_Ring 0xE00` (script
`PH_RingQuest`, fragment `PH_TIF_Ring`), records `0xE00–0xE3F`, dialogue `0xE40–0xE7F` (the Penny copy's allocator
now stops at `0xE00`).

- **Where** (until the ninth build, 2026-12-04: since then a raised ring in its own room east of here, see the eighth
  test below): the copied False Dog's storage room (clothesline, crates, SureAI's *Bets of the night* board
  `_00E_UndercityPromotionPlaylist`). The walk to Halfcrown crosses it: from the common room (west) to Bram's
  antechamber door (south, x 1170–1300, y −576; navmesh triangles 96–99). The ring is the 100-unit circle on the open
  floor farthest from that walk, centre (1280, −245), 101 clear of it; everyone stands ≥ 73 from it. East of the ring
  (crates, clothesline) is off the navmesh, so the crowd stands north and south-east. `penny_refs` fits each spot
  (navmesh 25 all round, clear of the walk, 45 apart) and asserts.
- **Who** (Ark NPCs as Traits templates): **Wexley Bell** the ring leader (Ark's herald `0C2E28`, `VT_Herold`), at
  the ring's south-west edge beside the walk; **Hagen the Anvil** and **Little Tobin** (harbour workers `0C68BC` /
  `0C68C0`, Skyrim's Ragged Trousers `PrisonerPantsOutfit 0A1984`, no weapon, essential, `Foolhardy`: never flee);
  three patrons on SureAI's Fat Leoran spectator packages (applause, crossed arms, drinking; `Travel` to their own spot,
  unconditioned). All `Assistance: HelpsNobody`, no faction, no crime faction: a stray blow stays between two.
  Wexley's `IsGhost` (Ark's crier is untouchable) is dropped from the copy. **Wexley sits (sixth build,** curator
  2026-12-04: "often gets in the way of the fighters ... sat down near the fighters by the end of the bar"): a common
  chair `0xE33` (`CommonChair01L 06D911`) at (1334, -100), 16 from the bar's end (the counter wall along y -64, Tilda
  behind it, ends near x 1360 north of the ring; behind its west end there is no floor, only barrels and crates),
  facing the ring; his placed ref links to it and SureAI's `_DefaultSitLinkedRef 0DD723` comes before his sandbox
  (now round the chair), as Halfcrown and Odo sit; Patrons A and B moved off that strip to the ring's south and east
  sides. **Until 2026-12-04 (tenth build): he now stands by the ring's step, the chair is gone** (below). **Packages (third build):** SureAI's
  `_DefaultSandboxEditorLocation256 09361E` copied onto each one's spot (radius 64 Wexley, 48 the fighters; no eating,
  sleeping, sitting or special furniture; energy 10), `0xE20–0xE22` reused. Until then they held their spots on
  `HoldPositionWithTravel16`, and no talk ever opened (second test, below).
- **Bouts** (curator 2026-11-30: "when one gets knocked into downstate they both get up and have a 15 second break and
  then repeat"): while the player is in the Penny, the first "fight!" 6 s after they walk in, then 15 s (`Break`)
  after each knockdown, held while Wexley is in dialogue: `PH_RingFighting 0xE2D` = 1 at the bout's start walks both
  to their fight marks (below), Wexley's "Ready... fight!", 3 s later the blows start;
  the bout ends when one bleeds out (essential) or on health left after 90 s (or when the player leaves); `StopCombat` +
  `StopCombatAlarm`, the winner announced, both healed 2 s later and back to their corners. Log `[PH ring]`.
- **The fight is scripted, no combat AI** (fifth build; combos since the sixth, below). `StartCombat` sent them chasing round the tavern (third
  test); SureAI's UseWeapon pit-fight package (below) left them standing 133 apart at full health (fourth test). Now
  `PH_RingHagenBattle 0xE2E` / `PH_RingTobinBattle 0xE2F` are hold-and-travel packages (`hold_at_package`) to each
  fighter's **fight mark** (`0xE30`/`0xE31`, XMarkerHeadings 36 either side of the ring's centre on the line between
  the corners, 72 apart, facing each other) with **Weapon Drawn** (fists up), conditioned on `PH_RingFighting` = 1
  and listed before the corner sandbox. Both are **ghosts** for the bout (`SetGhost`: no real punch lands, so nobody
  turns hostile and the combat AI never starts), and `PH_RingQuest.Blow()` trades the punches: every 1.0-1.8 s one
  fighter at random is turned to face the other (`SetAngle` by `GetHeadingAngle`) and swings (`attackStart` /
  `attackStartLeftHand` by animation event), and 0.4 s later the other takes 10-18 Health (1 in 4 a heavy blow,
  22-32) and staggers (`staggerMagnitude` 0.15 / 0.6, `staggerStart`); at 0 Health the essential fighter bleeds out
  (`BleedOutStart` sent if the engine has not) = the knockdown; `BleedOutStop` on healing. 172 Health = about 10
  blows, ~15 s a bout. A fighter more than 120 from his mark is set back on it; one in combat is stopped. Traces:
  the first three blows of each bout (with `IsAttacking`), and every 10 s blows / health / distance.
  `PH_RingBrawlStyle 0xE2C` stays on the records, unused by a scripted bout.
- **Bets:** *I'd like to place a bet.* → *On Hagen / On Tobin* → *Fifty / A hundred / Two hundred and fifty
  pennies* (each needs the gold), any time with no bet on and no player fight. Once the talk is over the screen fades
  to black (`Game.FadeOutGame`, Fog Wood's pattern), a running bout is called off, both are healed and set in their
  corners, and the bet's match starts as it fades in (curator: "When you bet on a fight it fades to black and the
  match starts"); a winning bet pays double.
- **The player's fight:** *Sign me up for a fight.* (no bet on) → *I'll take Hagen / Tobin* → a running bout is called
  off → Enderal's own brawl
  (`_00E_PlayerFunctions.GetBrawlControl().Brawl`, SureAI's `DGIntimidateQuest 11A493`, our BrawlFixes fork):
  stage 15 / the opponent bleeding out = won (100-penny purse, `PH_RingWins` + 1: Wexley's "knuckles" hello),
  180 = lost, 150 = a weapon or spell (no purse).
- **Lines:** 20 (`PH08_*` in `dialogue/lines.csv`), **voiced 2026-11-30** (the curator's recordings, installed by
  `tools/03-install-voice.py --src ... --only PH08_...` over the placeholders; `PH08_WEX_023` answers all three stakes,
  so 22 files). Before that they were silent placeholders: `--silent` installs a silent `.fuz` of each unrecorded
  line's reading time (never over an installed file); `--src` replaces them.

**First test (2026-11-30, the curator's Save94, made before the ring existed): no dialogue from Wexley, Hagen or Tobin
and no bout.** The Papyrus log had no `[PH ring]` line in the whole run. The records are the same shape as the
hideout's working dialogue (quest, branches, `GetIsReference` conditions), and Save94 holds no change form in
`0xE00–0xE7F` (checked with a change-form scan: the Bee copy of 2026-11-20 used `0xC00–0xE10`, but this save never
kept one of those), so the quest's FormIDs are clean. Two things the log does show:
- **The bout clock restarted after every long menu.** The waits ran on `Utility.GetCurrentRealTime()`, and any gap over
  30 s counted as a new session (a load) and restarted them; the run had a 3-minute menu (no log line 17:30:51 →
  17:34:02), so the 75 s wait never ran out. Since then `RingClock` counts the seconds of play the quest has ticked
  through (it stops in menus and is kept in the save): no session rule at all.
- **Silence on all three means the quest most likely never ran** (Hagen's hello has no condition but his ref), although
  a quest new to a plugin starts when an existing save loads (Prophecy's `ZP_ProphecyLevelWatch`, verified). Not
  settled, so the second build logs it: `PH_RingQuest` traces its start, the first tick after a load or a long menu
  and the player's arrival; Wexley, Hagen and Tobin carry `PH_RingActor` (logs each activation: quest running, ring
  state, voice, package, then whether the talk opened); and `PH_HideoutQuest.EnsureRing` starts `PH08_Ring` whenever
  it finds it stopped (each 3 s tick in the Penny and hourly), logged `[PH hideout] PH08_Ring ... was not running`.

**Second test (2026-11-30 18:37, same save): the quest ran, nobody could be talked to.** The log settled the first
test's open question: `PH08_Ring started` at the load, a bout started, Hagen and Tobin fought. But Wexley (13
activations) and Tobin (4) each logged `PH08_Ring running TRUE` and, a second later, `in dialogue with the player
False`; their bark (`Say`) was not heard either. The records are exactly the hideout's working shape (binary DIAL/INFO
dumped: same `QNAM`, `DATA`, `TIFC`, `CTDA` `GetIsReference` to the right ref), the race allows player dialogue, no
Enderal or list-mod greeting outranks ours (scanned: Goodbye hellos by quest priority), and the voice type is not it
(Halfcrown's lacks *Allow Default Dialog* and talks; Tobin's has it and did not). **What only the ring's three had:
a `HoldPosition`-procedure package** (`HoldPositionWithTravel16`), the same thing the hideout's Tilda, Odo and Benno
stood on in their own first tests, when their dialogue menu never opened either (above): that menu opened once they
moved to ambient packages. So the third build moves them to sandbox packages (above). Two backstops ship with it, in
case it is the quest's dialogue instead: **`SEQ/Zenderal - Pathless Hand.seq`** (start-game quests with dialogue,
`804`/`987`/`9A0`/`E00` with the plugin's own index, what xEdit's *Create SEQ File* writes; `01-build-hideout.write_seq`,
shipped through the manifest's `files`), and **`PH_HideoutQuest.EnsureRing` restarts `PH08_Ring` once per save by
script** (`RingRestart`; a script-started quest loads its dialogue), then calls `PH_RingQuest.Restarted()`.
Also seen in that log and fixed: the jobs board's `Ensure` (array compared with None, below in phase 4).

**Third test (2026-11-30 19:00): the fighters ran around and never fought** (curator: "the fighters don't actually
fight each other they just run around"). The hideout's one-time restart ran (`restarted by script ... Start() TRUE`);
"fight!" put both in combat with each other, and 3 s later Tobin was 280 from his corner, then Hagen 343: the leash
pulled them back twice. `StartCombat` between two neutral NPCs hands them to the combat AI, which chased without
punching even with the no-circling style. SureAI never does an NPC-vs-NPC brawl that way (above): the fourth build
uses their pit-fight package. No Wexley activation in that run's log, so the talk fix is still untested.

**Fourth test (2026-12-01 21:01, Save94 again, so the hideout restarted the quest once more): Wexley talks, the
fighters stand still** (curator: "the fighters don't fight"). Wexley's activation now opened the talk (`in dialogue
with the player TRUE`), the curator bet 50 on Tobin and the fade-to-black match started: **the sandbox package was
the fix for the talk** (the hold-position rule, `enderal-record-patterns.md`, now verified). Both fighters sat on their
UseWeapon packages 133 apart at 172 Health for 30 s of each bout, out of combat: UseWeapon wants a weapon to use
(*UseInventoryWeapons*, *NumWeaponsToAcquire*), and SureAI's pit pair carry none either: their fight is the
`StartCombat` in `_00E_FS_NQR01_PitFighterSC.OnInit`, as ghosts, inside a navcut box. Hagen and Tobin, activated
mid-bout on that package, did not talk (expected; between bouts they are on the sandbox). Fifth build: the scripted
bout above.

**Fifth test (2026-12-04 09:26, a 41 s recording + log): single punches, then staring; nobody ever went down; the
fighters jumped about; Wexley stood in their way.** 51 blows over the 90 s limit and both ended near full Health:
**the NPCs' own health regeneration outhealed the punches** (Hagen 117 → 172 between ticks). Eight "went into
combat" and eleven "strayed" lines: each `MoveTo` back onto the mark was a visible jump, and the distance swung 72-223
while the script dealt damage whatever the distance. Frames show the two with arms down most of the time, one at the
far wall beside a patron, one pressed into Wexley. **Sixth build:** health regeneration off for the bout
(`HealRate` 0, the base value restored after); both fighters in their own faction `PH_RingFighterFaction 0xE32`
(allied to itself) and `IgnoreFriendlyHits`, so a punch never starts real combat (the combat AI is what walked them
off); no mid-bout `MoveTo` (only a fighter 400+ from his mark, i.e. lost); "fight!" waits until both are within 40 of
their marks (4 s at most) and draws their fists (`DrawWeapon`, again whenever they drop them between combos);
**combos**: a fighter at random throws 2-4 punches, the next `attackStart` sent 0.15 s after each lands (MCO buffers
it into the combo window), a quarter of them blocked (`blockStart`/`blockStop` on the other, 2-4 a punch); each punch
lands on the attacker's `HitFrame` animation event (`RegisterForAnimationEvent` on both for the bout; 0.2 s after a
`weaponSwing` if no hit frame follows; a 1.2 s timer if neither comes) and only within 135 and ±60° in front: 8-13,
the combo's last punch +6-10 with a 0.35 stagger, others a 0.12 stagger 40% of the time. Traces: each bout's first 12
animation events, first 4 hits and 3 misses, and every 10 s combos / hits / misses / health / distance.

**Sixth test (2026-12-04 09:48, log): "the fighters still barely register hits on each other and they use the
dodge animation which takes them far out of the fight".** No `HitFrame` ever came (only `weaponSwing` /
`weaponLeftSwing` / `MCO_WinOpen` / `attackStop`); the first combos missed at 184-214 apart, two combos in the first
10 s landed nothing, then three blocked hits. **The "dodge" is For Honor Reforged's NPC fist set.** `Brawler - NPC
Addon` replaces an NPC's unarmed `MCO_Attack*` with a side attack on a `Random < 25` roll per side (FHR's own 10,
raised by our [`FHRDirectionalFrequency`](FHRDirectionalFrequency.md)), so one punch in two went sideways, and with a
back attack (50%) while the target is attacking. Its side light clips are feints: a 1.4 s step with footscuffs, a
`FakeHit` at 0.55 s and no swing event at all (read from the clips with `src/FHRFirstPerson/tools/hkx_annotate.py`).
The plain `Brawler/Normal Attacks` that should play carry `WeaponSwing`/`weaponLeftSwing` and then `FakeHit` 0.03-0.12
s later; only `MCO_Attack6` and the power attacks have a `HitFrame`. Nothing else makes these NPCs dodge: TK Dodge,
Timed Block-Dodge and Counter (its timed dodge is off and player-only), Dynamic Dodge Animation and Combat Pathing
Revolution all checked; no other enabled DLL names a dodge event. **Seventh build:** before each punch the script cast
FHR's own `NPCDirectionalCooldownSpell 0008B9:For Honor Balance Patch.esp` on the attacker (wrong, see the seventh
test below). A punch lands on the swing's `FakeHit`/`HitFrame` (registered for the bout),
0.2 s after the swing if neither comes, and never without a swing; a `FakeHit` with no swing is counted as a feint and
traced (the cooldown did not hold). Every landed punch plays a sound (SOUN `PH_RingPunchSound 0xE34` = Skyrim's
`WPNImpactUnarmedVsFlesh`, the combo's last `PH_RingPunchHeavySound 0xE35` = `FXMeleePunchLarge`) and flinches the
victim (`staggerStart` at 0, 0.12 30% of the time, 0.3 on the last punch; a blocked punch none); the angle allowance
is ±75°. A combo starts only with the two within 115 (their hold-and-travel packages walk a fighter back once he is
16+ off his mark; a trace after 6 s of waiting), and stops early when the victim is knocked out of reach.

**Seventh test (2026-12-04 10:10, an 18 s recording + log): "nothing changed".** Three feints in the first 10 s
(`FakeHit` with no swing, at 172 and 223 apart), the frames show Tobin lunging out of the ring to the table by the
camera and walking back; the one clean punch landed (8 on Hagen, at 69 apart, `FakeHit` after `weaponSwing`, as
planned). **FHR's cooldown spell can't switch the feints off:** FHR casts it itself, through Dynamic Animation
Casting on every NPC `HitFrame`/`fakeHit` (`SKSE/Plugins/_DynamicAnimationCasting/ForHonorBalance.toml`), and each
cooldown effect carries the condition `HasMagicEffect` + that side's marker (`LeftLight 000880` for the left light
cooldown), which the attack's PIE tag puts up. So a cooldown only holds right after a side attack of that side; cast on
a fighter without the marker it does nothing OAR sees. **Also Hagen was back at full Health 7 s after a hit** (163.9 →
172, about FHR-less vanilla `HealRate` 0.7% a second): `SetActorValue("HealRate", 0)` did not stop regeneration.
**Eighth build:** an opt-out faction of our own, `ZEN_FHRNoDirectionalFaction 000800:Zenderal - FHR Directional
Frequency.esp` (new record in [`FHRDirectionalFrequency`](FHRDirectionalFrequency.md), whose generator now gives every
FHR NPC Addon side **and back** submod a user.json with `NOT IsInFaction` it: 120 + 49, written straight into Patch
Collection). The fighters join it in `Prepare` and leave in `Release` (`GetFormFromFile`, so no master); the fight!
trace prints their membership. Each bout tick, health a fighter regained since the last punch is taken off again
(`KeepDown`, traced 3 times with HealRate x HealRateMult); `FakeHit` landing, the punch sounds and the flinches stay.

**Eighth test (2026-12-04 10:27, log + a screenshot of the back room's east wall): "the fighters often miss and hit
other NPCs watching the fight", "Tobin seems to win everytime"; the curator asked for a boxing ring in a new room
("a further attaching room from the highlighted area ... a Boxing Ring that has a small step to access and has the 2
fighters in ... people watching all around it").** The eighth build worked where it was aimed: **0 feints in eight
bouts** (the FHR opt-out faction holds) and 28-44 landed hits a bout. What the log shows:
- **The stray hits are real punches.** The fighters are ghosts for the bout, so their `attackStart` swings are real
  Precision attacks that pass through each other, and a patron standing in the swing (three stood within 73 of the
  floor ring) took the blow.
- **"Tobin wins every time" is a streak:** Hagen won the first four (two of them stalemates called on points, where a
  tie goes to Hagen), Tobin the next four. The attacker of each combo was a coin toss.
- **Drift and a stalemate:** a stagger pushes a fighter back and his hold-and-travel package never walks him back
  (it travels once): Hagen stood 125-155 off his mark; two whole bouts went by at 115.5 apart (Tobin 45 off his mark)
  against the 115 closing range, 1 and 0 combos, decided on points.

**Ninth build (2026-12-04): the ring room** (`tools/ringroom.py`, called by `01-build-hideout.py` right after
`penny.build()`; its docstring has the whole shape):
- **The room:** the back room's east bay gets a twin 512 east under a copy of its stone vault. The east wall is
  **moved**, not rebuilt: 23 False Dog pieces (window, window light, stone base, logs, the stacked table and chairs,
  crates, barrel, clothesline, the *Bets of the night* board) go 512 east under new FormIDs `0xF00–0xF16`, left out of
  the copy by `penny.build(pull=...)`, which pops them after the copy's IDs are handed out, so no other copy FormID
  moves (still `0xC00–0xDC1`). Two more (a chair and a barrel mid-wall) are left out. New: four floor tiles, the vault,
  north and south walls and a corner log (copies of Penny refs), `0xF17–0xF24`.
- **The ring:** Riften's stockade deck `StockadeScaffoldTop0Sided01 0533C0` 40 above the floor on a slightly smaller
  copy of itself, its posts `0183DA` and three-sided ropes `0183D9` (open side west), a step of two half-size decks
  before the open side, an Imperial candle chandelier `05F21D` and a warm light `07B8C5` over it (`0xF25–0xF2C`).
  Centre (1680, −320), deck top −160.
- **The navmesh:** SureAI's six triangles east of the line 86-85-90-91 are replaced by a grid over both bays with
  holes for the ring, the step and the two clutter corners, a ramp up the step and the ring's top inside the posts
  (±94), zipped to SureAI's line (`navedit.py`, new `compact()`): 279 vertices, 347 triangles (208 new); connectivity
  and the floor area asserted. The round trip keeps it byte for byte.
- **People** (`fightclub.py`, `0xF40–0xF57`): the corners and FIGHT marks on the deck (corners 60 from the centre,
  marks 36, 72 apart), their sandbox radius 48 → 28; **seven patrons on the floor all round it** (two west either side
  of the step, two north, two south, one east; four new ones, `PatronD–G`), each ≥ 64 from the deck and ≥ 60 apart,
  **flagged `IsGhost`** so a missed punch passes through them; Wexley stays on his chair at the bar's end (tenth build:
  standing by the step instead, below). Every marker
  is a new FormID (a save keeps a placed ref where an earlier build had it); the floor ring's `0xE10–0xE18`,
  `0xE30`, `0xE31`, `0xE33` are retired (`RETIRED`, never reuse).
- **The bout** (`PH_RingQuest`): the corners and marks are read by FormID (`0xF40–0xF43`; the four `Corner*`/`Fight*`
  Auto properties are gone: a save keeps their old values). **The one who has thrown fewer combos this bout attacks
  three times in four.** A punch's damage is scaled to its victim's base Health (`Scale`), so both go down after the
  same share. **Drift:** apart beyond `Closing` (now 125) for `ApartFor` 3 s → `PH_RingFighting` is switched off and
  on again so both hold packages travel anew; the second time in a row the one still `Drift` 30+ off his mark is set on
  it (`Recentre`, traced; replaced by step-ins in the eleventh build, below). `Lost` 400 → 200 (off the deck). Traces: wins so far and both base Health at each start;
  each bout's combos, hits and wins per fighter, and how often they were set back.

**Ninth test (2026-12-04 11:55, a 16 s recording + log): "theres no light until you step over into the new room".**
From the back room the new bay was black (only the chandelier's flames and the people showed); one step past the old
wall line and it was lit (the window's blue, the candle light on the ring), one step back and black again. **Cause:
the False Dog's room markers.** Its main room box (RoomMarker `00001F`, the copy's `0xC0D`, two portals `0xD72` /
`0xD73` naming it) spans x −67…1510, i.e. it ends at the old east wall. While the camera is inside a room the engine
draws only that room's lights (and those of rooms seen through its portals); the bay was in no room, so its lights
were dropped; outside every room nothing is culled, so stepping in lit it. **Tenth build:** `ringroom.widen_room`
stretches that box 512 east (x −67…2022, centre 977.5, half extent 1044.7; its south face stays on the antechamber
room's north face, y −588.3), same FormID (room markers never take a change form). The bout itself ran as built: the
two stayed 39–62 apart, 10 hits and 10 misses in the first 20 s, nothing needed `Recentre`; one feint at 152 apart
despite the opt-out faction. Unverified in game (tenth build deployed 12:01).

**Same morning, the curator's screenshot of the room (the woman on the step's south side circled): "Move Wexley to
stand up here instead of the woman, remove that chair now" and "give the fighters the F2 stance moveset".**
Still the tenth build (deployed 12:20, plugin + `PH_RingQuest.pex`):
- **Wexley stands** on Patron E's old spot, the floor marker `0xF49` (1400, -445), 155 from the deck, facing the
  ring: his chair `0xF44` is gone (retired, `RETIRED`) and so is `_DefaultSitLinkedRef` from his packages; his
  sandbox `0xE22` is round that marker at radius 32 (a sandbox, never a hold: a `HoldPosition` NPC cannot be talked
  to). The marker did not move, so a save's copy of it is right. **Patron E** moved to a new marker, `SpotH 0xF58`
  (1505, -125), the west side by the step's north end; same asserts as every spot (navmesh, off the walk, >= 40 from
  the ring, >= 60 apart).
- **The fighters box in Muay Thai**, the Mid stance's (F2) fist set (cheming1228's *Skyrim Martial Arts - Muay
  thai*, DAR `40050`, installed untouched): [`StanceMovesets`](StanceMovesets.md) `npc_factions` gates every Mid
  folder on "F2 perk or `PH_RingFighterFaction 0xE32`" and "player or that faction", so only Hagen and Tobin
  among NPCs get it, and only unarmed folders match them. Their guard idle and their attacks come from it (FHR's
  special submods keep their exceptions; the fighters are in FHR's opt-out faction during a bout anyway).
- **Muay Thai's clips send no `weaponSwing`**: each punch or kick goes `preHitFrame` then `HitFrame` (0.06-0.1 s
  later, `Hitframe` in the power attacks), so the bout script would have counted every one as a feint.
  `PH_RingQuest` registers `preHitFrame` and treats it as the swing. The bout still sends only `attackStart`
  (light attacks: `mco_attack1-9`, kicks in 3-6 and 9). Its clips carry forward motion (20-220 units); `Recentre`
  covers drift.

**Tenth test (2026-12-04 12:22, log): "the fighters fubble around too much and often just do single punches, not
following up and they have very poor tracking of their target".** The log, read against Muay Thai's clip annotations
(`hkx_annotate.read`):
- **Single punches.** A combo's next press went out after `LandHit` had done all its work (about a dozen calls on
  actors, roughly a frame each, plus a 0.15 s wait), so 0.7-0.9 s after the hit. Muay Thai's jabs open their window
  at 0.37-0.4 s and close it at 1.0 s (`mco_attack1/2/7/8`; kicks 0.6-0.83 to 1.17-1.33; `mco_attack9` has none).
  Every late press was refused: `attackStop`, then "miss (Timer), swing seen False". 13 hits in 8 combos; the SIGMA
  set in the 12:05 test had chained 18 in 7.
- **Fumbling.** 9 of 13 clean punches staggered the victim (every clean punch flinched at magnitude 0 or more).
- **Tracking.** They only faced each other at a combo's start, and a punch counted from up to 135 apart (`Reach`):
  punches thrown into the air at 95.

**Eleventh build** (`PH_RingQuest.pex` only, deployed 12:37):
- **Follow-ups on the window.** `LandHit` decides the next punch before any call that costs a frame. The press goes
  in on the attacker's `MCO_WinOpen` (`pressQueued`), or at once if that window already opened while the hit was
  being counted (`windowOpen`). It falls back to `attackStop` (a fresh attack), and the combo ends if neither comes
  within 2 s. The event trace now runs after the handling.
- **Facing.** Both face each other before every punch (`NextPunch`), not only at a combo's start. `Face` skips
  turns under 4 degrees.
- **Step-ins.** Further apart than `Closing` 90, the next attacker (`PickAttacker`) steps in to `StepTo` 68 from
  the other (`StepIn`). His FIGHT mark moves there, facing the other. The other's mark moves onto the spot he stands
  on, so neither hold package walks anyone back. He walks there with `PathToReference` at pace 0.3, in its own
  thread (`SendModEvent("PH_RingStep")` -> `OnRingStep`): one that never returned would otherwise stop the ring's
  tick. A step is given 4 s, with two tries, then the combo starts from where they stand. `Recentre` (walk both
  back to fixed marks) is gone. **The marks move with the fight:** each bout puts them home first (`HomeMarks`:
  0.6 of the way from the ring's centre, between the corners, to each corner, = fightclub's 36 / 60). "Lost" is now
  140 from the ring's centre or 25 below the deck (`OffDeck`), then back on his home mark.
- **Reach** 135 -> 100. **Only a combo's last clean punch staggers** (0.3); the others only make the punch sound.
  The pause between combos is 0.5-1.2 s (was 0.7-1.6).
- Traces: `stepped in: reached X, apart A -> B` (first 6 and every failure), `step-in timed out`, `no window ... in 2
  s`; bout lines count follow-ups, steps, failed steps and refused presses.

Unverified in game.

**Eleventh test (2026-12-04 12:48, log + a 90 s recording): "the fighting still looks rigid and jittery", then "they
need to attack faster, track better and not teleport / jitter".** The follow-ups worked (31 in the first bout, up from
almost none). What the log and the recording show:
- **Teleports:** `Face` snapped both men round with an instant `SetAngle` before every punch, by up to 54-77 degrees
  (the misses' angles).
- **Jitter:** with the per-punch stagger gone, nothing made room. Muay Thai's punches carry the attacker 20-50
  forward each, so most punches landed at 38-42 apart, bodies overlapping, and the engine shoved them apart frame by
  frame.
- **Step-ins:** `PathToReference` counts ~30 units as "arrived": one step "reached" without moving (91.6 -> 91.6),
  another took over 4 s, and one came back after its combo had already run.
- **Nine combos cut short by my own race:** `Swing` set `swungAt` after a call, so a swing's 0.2 s wait could see the
  next punch half set up and count it as refused ("miss (Swing), swing seen False").
- **Pace:** Muay Thai's attacks are 1.33-1.67 s long, the next combo waited for a 0.5 s tick and a 0.5-1.2 s pause.

**Twelfth build** (`PH_RingQuest.pex` only, deployed 12:59):
- **The defender keeps `Gap` 60 in front of the attacker, facing him, with `KeepOffsetFromActor`** (`Guard`: offset
  0, 60, 0 in the attacker's frame, 180 degrees, run beyond 70 off, hold within 12). The engine's own movement makes
  him give ground as the punches carry the attacker forward and walk back in after a stagger. Because he always
  stands in front of the attacker, nobody is turned by script mid-bout. Roles switch by moving the offset to the other
  man (they already stand squared up, so the spot is where he is). The attacker is swapped when the defender has no
  room behind him and the attacker has (`RoomBehind`: 60 back still inside +-85 of the centre). A combo starts once
  the defender is within `Closing` 85 and within 30 degrees ahead, or after 2 s (then the attacker turns smoothly,
  "slow start"). Step-ins, `PathToReference` and the moving FIGHT marks are gone; `HomeMarks` still resets the marks
  each bout (an eleventh-build save may hold them moved). **`KeepOffsetFromActor` is used nowhere in Enderal's
  scripts: unproven here**; the first four combos trace apart / angle / the defender's angle to check it.
- **No snaps:** `SmoothFace` turns at most 6 degrees a frame, used only at the fight's start and for a slow start.
- **Faster:** WeaponSpeedMult 1.35 for the bout (set in `Prepare` before the fight package draws the fists, the
  graph's `weaponSpeedMult` set at the fight's start too, restored in `Release`; MCO's attack behavior reads
  `weaponSpeedMult`, unverified for fists). 0.25 s tick during a bout, 0.3-0.8 s between combos, combos 2-5 punches.
- **The race:** a punch counter (`punchNo`), raised before any call in `Swing`.

Unverified in game.

**Twelfth test (2026-12-04 13:01, log + recording): "the fighters turn away from their opponent, they just seem to
rotate 90 degrees for no reason".** The recording shows them side-on or back to back between exchanges. Two causes,
both ours (Muay Thai's clips carry `animmotion` forward keys only, 20-130 a clip, no `animrotation`):
- **The fight package walked them back to their marks.** `PH_Ring*Battle` is a `HoldPositionWithTravel16` copy: the
  moment a punch's forward motion had carried a fighter more than 16 off his FIGHT mark, its Travel procedure walked
  him back, and he stayed facing the way he had walked. Every combo after the first began exactly 75.1 apart, the
  two marks' spacing (fightclub `FIGHT_GAP` 36 a side), with the attacker 21-28 degrees off.
- **`KeepOffsetFromActor` did not do what its signature suggests.** With offset angle 180 the defender stood 95
  degrees off the attacker (combo 1), and from combo 2 on he was 75 away, not 60: the package's travel won.

**Thirteenth build** (plugin + `PH_RingQuest.pex`, deployed 13:14):
- **From "fight!" `PH_RingFighting` = 2:** each fighter's first package is now `PH_RingHagenHold 0xF59` /
  `PH_RingTobinHold 0xF5A` (fightclub `hold_still_package`: Skyrim's `MQ07a_SC9_ShootHoldPosition` on the plain
  `HoldPosition` template `0503D0`, which never travels; Weapon Drawn, no Combat override). Value 1 still walks them to
  their marks during the countdown. A save from the twelfth build mid-bout switches on its next tick (`holding`).
- **No `Guard`, no `KeepOffsetFromActor`** (cleared at the fight's start and in `Release` for old saves). The roles
  still swap for room behind the defender (`RoomBehind`); nothing makes him give ground but the punches' push.
- **A facing loop in its own thread** (`Hold` sends mod event `PH_RingFace` -> `OnRingFace`): for the whole fight each
  fighter is turned toward the other by at most `MaxTurn` 8 degrees a pass, left alone within `Deadband` 3. A pass is
  six native calls (each waits for a frame), so each man is corrected about ten times a second. `SmoothFace` is left
  only at the fight's start; the slow start no longer turns anyone (the loop does).
- Traces: the 10 s bout line gives the loop's passes, turns and largest correction; `facing loop over: N passes in T s`
  at the fight's end; the first four combos still trace the defender's angle (should now read under 10).

**Thirteenth test (2026-12-04 13:22, log + 29 s recording): "the fighters barely do anything now".** The facing
worked: every traced angle was under 4 degrees. But they stood chest to chest 39 apart and punched once every 4-6 s;
every follow-up punch was a timer miss. The recording shows Tobin's combo-4 punch start at 13:22:53.8, the moment the
combo was traced; the script handled its swing event at :00. So the attacks were prompt and the script was late: the
facing loop had no wait in it, and once both faced each other it made only getter calls (`GetHeadingAngle` returns at
once), so it spun without ever letting go of the script. The animation events and the tick queued behind it (the log
comes in 3 s bursts; no 10 s bout line in 32 s). And with no walk back to the marks, nothing parted them after the
first punches.

**Fourteenth build** (`PH_RingQuest.pex` only, deployed 13:30):
- **The facing loop waits `FacePause` 0.1 s each pass** (`workspace/papyrus.md`: a `While` loop must wait each pass).
- **Clinches are broken by a knock-back:** a combo's last clean punch inside `Clinch` 55 staggers at 0.5 (Skyrim's
  medium stagger, ~60 back; 0.3 further out), and a combo that ends inside `Clinch` without one knocks the defender
  back all the same (`clinchBreaks`; not when the bout is called off).
- **No idle wait before a combo:** a combo starts as soon as the attacker faces the defender (or after 0.6 s); the old
  2 s wait for the defender to come within `Closing` waited for something nobody moves any more.
- **Timing traces in real seconds:** the bout line now comes every 10 real seconds (`timing:` ticks, average and
  longest tick, longest gap between ticks; swing events, average / longest seconds after `attackStart`; clinch
  breaks), and the first six punches trace `punch N: swing event X s after attackStart` (Muay Thai's own lead is
  0.17-0.47 s to `preHitFrame`; much more means the script is still waiting on something).

**Fourteenth test (2026-12-04, log): "fights are still slow, rigid and not fluid", then "the fighters should block
when they can and combo when attacking".** The paced loop worked: swing events now arrive 0.26-0.83 s after
`attackStart` (Muay Thai's own lead), no more 3 s bursts. What is left is the scripted bout itself: a bout tick takes
0.6 s on average (up to 1.4 s: each native call waits a frame or more, and a tick makes about 25), so a script can
start a combo, wait for its hit and decide the next only a couple of times a second; and an NPC out of combat has no
footwork at all (no circling, stepping in or out, guard up between blows; he faces where he walks). Fourteen builds of
moving, turning and timing two men by script have reached the ceiling of that approach.

**Fifteenth build** (plugin + `PH_RingQuest.pex`, deployed 13:49): **the combat AI fights the bout**, as SureAI's own
Bash Hole pit fighters do (`_00E_FS_NQR01_PitFighterSC`: `StartCombat` at the other, ghosts, a dueling combat style,
a navcut pen; the ring is ours). The third test's chase round the tavern happened with no ring and a stripped style.
- **"fight!" (`UseCombatAI`, `AutoReadOnly` True):** the plain hold packages as before (`HoldStill`: they apply only
  when combat lapses), then `Hagen.StartCombat(Tobin)` / `Tobin.StartCombat(Hagen)`. Each tick `Engage` starts it
  again for a man whose combat target is not the other (the AI may drop a target it cannot hurt; a save may load out of
  combat); counted as `StartCombat again`. No facing loop, no scripted combos, no `StopCombat` on the tick.
- **`PH_RingBrawlStyle` is Skyrim's `csHumanMeleeLvl7 0E6C50` verbatim** (offensive 0.92, defensive 0.77: they block;
  circling 0.73, fallback 0.41, `Dueling`; power attacks on a blocker 3.2x). It was `csHumanMeleeLvl1` stripped of
  blocking, circling and fallback for the scripted bouts. **`PH_RingFighterFaction` is no longer allied to itself**
  (the fifth build's alliance kept stray real punches from starting combat; now combat is the point). The Stance
  Overlays still read its membership (Muay Thai). Nobody in the club helps anybody (`HelpsNobody`), and the fighters
  stay ghosts for the bout, so the engine's own hits do nothing.
- **The script scores** (`AIEvent` / `AILand`): each fighter's own swing (`weaponSwing`, `weaponLeftSwing`,
  Muay Thai's `preHitFrame`) is counted on its `HitFrame`/`FakeHit` within 1 s, or 0.25 s after the swing when no hit
  frame comes; a hit frame with no swing is a feint. A counted swing lands within `Reach` 100 and 60 degrees in front:
  8-13 damage, a power attack (PO3 `IsPowerAttacking`) +6-10 and a stagger (0.3, 0.5 inside `Clinch`). On a raised
  guard (the victim's graph variable `IsBlocking`) a light blow does 1-3, a power attack `GuardBreak` 0.5 of its
  damage and still staggers. Same `Scale`, health clamp (`KeepDown`), bleed-out and sounds as before.
- **Combos:** a counted punch starts a pressed combo 65% of the time (`ChainChance`; not within 1 s of the last one's
  end): 1-3 more `attackStart`s, each sent on the attacker's own `MCO_WinOpen`. A stagger empties the victim's chain.
- **The ring:** a fighter more than `Lost` 140 off his mark or 25 under the deck is still set back on it (`OffDeck`);
  the deck is linked to the floor by the step's ramp, so the AI's fallback could take one down it. Watch the
  `lost: back on his mark` lines.
- **`UseCombatAI = False`** brings back the fourteenth build's scripted bouts unchanged.
- Traces: every 10 real seconds `combat AI: swings, hits (power, on a guard), missed, feints, combo presses,
  StartCombat again, targets, apart, health`; the first six hits and four misses with distance, angle, power, guard.

**Fifteenth test (2026-12-04 14:02, log): "now they don't fight at all, just move around each other".** The combat AI
took them: both swung within 3 s of "fight!" (three hits, one combo press), and both stayed in combat with the right
target for the whole 30 s (`StartCombat again` 0). After those first swings neither attacked again: 25 s of circling
60, 98, 128 apart. That is the dueling style: a duelist holds at his distance and waits for an opening (circle 0.73,
fallback 0.41), and two duelists wait for each other. The Fog Wood's gods stalled the same way (FogWood `tools/07`
`AGGRESSIVE` + `PressTick`).

**Sixteenth build** (plugin + `PH_RingQuest.pex`, deployed 14:08):
- **`PH_RingBrawlStyle`:** `csHumanMeleeLvl7` without `Dueling`, circling, fallback and stalk time; offensive 1.0,
  avoid-threat 0; defensive 0.6 so a guard still goes up.
- **`Press`, the Fog Wood's `PressTick`:** each tick, a fighter with no swing of his own for `PressIdle` 1.5 s,
  within `PressRange` 140 and facing his man (45 degrees) drops a raised guard (`blockStop`) and attacks:
  `attackStart`, or `PressPower` 25% of the time the fist power-attack idle's own event
  `attackPowerStartForwardH2HRightHand` (MCODirectionalPowerAttacks). Never while staggered (`IsStaggering`),
  attacking (`IsAttacking`), bleeding out or knocked down (PO3 `GetActorKnockState`). Swings and combo presses reset
  the clock.
- **Traces:** the 10 s `combat AI:` line adds `pressed`, each man's `GetCombatState`, guard (`IsBlocking`), Stamina
  and `IsHostileToActor`; the first six presses are traced with distance, angle, guard and combat state.

**Works in the log of 2026-12-27** (15:51-15:55, the curator in the Penny on other business: *"seems to work well"*,
said about the whole visit): seven bouts, each fought to a knockdown about 20-25 s after "fight!", 23-32 hits a bout, never a stall
(`pressed` at most 2 a bout), no restarts; Hagen 5, Tobin 2. Nobody blocked (`on a guard 0` in every bout), so the
guard half of the design does not show yet. Betting and the sign-up fight were not used in that run.

Unverified in game (ninth build deployed 2026-12-04: plugin + `PH_RingQuest.pex`).

## The cast stays seated through a bout (2026-12-08)

Curator: *"The Fighting area in the Honest penny is disrupting Ostric and Halfcrowns dialog, they keep getting up out
of their chairs like they want to observe the fight"*. Since the fifteenth build the Penny Ring's bouts are **real
combat** (`StartCombat`, the combat AI). An NPC whose running package carries the interrupt flag
**`ObserveCombatBehavior`** (`kObserveCombatBehaviour`, `1 << 2` in `TESPackage::InterruptFlag`) leaves that package to
stand and watch a fight between others nearby. Every package the cast ran had it: Skyrim's `_DefaultSitLinkedRef
0DD723` and `_DefaultSandboxEditorLocation256 09361E` (Halfcrown, Odo, Benno, Ostric's default), and every copy we made
from Skyrim's packages (Ostric's booth / bar / stand packages, Tilda's bar, the twins' guard post, Brakk's step aside,
the jobs' client in the Penny). Before the fifteenth build the fighters were never in combat, so nobody watched. The
Fog Wood's Dakeyras sit package (`ZFW_DakeyrasSit 0x83C`) drops the same flag for the same reason.

- `no_spectate()` in `tools/01-build-hideout.py` removes the flag (asserted gone); applied to Tilda's, the guard's and
  Brakk's packages there and to every package `phase3_intro.package()` writes (Ostric's, and phase 4's `PH_ClientPenny`),
  plus Ostric's stand-booth package.
- **New: `PH_CastSit 0x9DD`** (copy of `0DD723`) and **`PH_CastSandbox 0x9DE`** (copy of `09361E`), both without the
  flag, everything else verbatim (`HellosToPlayer` and the sit package's `InterruptOverride: Combat` kept).
  Halfcrown, Odo and Benno now run `PH_CastSit` + `PH_CastSandbox`, Tilda `PH_TildaWork` + `PH_CastSandbox`, Ostric
  `PH_CastSit` by default.
- **Left alone:** the ring's own packages (Hagen, Tobin, Wexley, the seven patrons: watching is their job), the Fat
  Leoran's bard and dancers, the Marketplace thugs.
- The rebuilt YAML against the previous one: exactly 10 `ObserveCombatBehavior` lines gone, the 2 new packages, and the
  5 NPCs' package lists. Round trip: 643 files, the usual default-value differences only.
- Deployed 2026-12-08 into **`Zenderal - Patch Collection`** (the live copy; the standalone `Zenderal - Pathless Hand`
  mod is unticked in Ultra) and the standalone mod. No script changed.

Unverified in game. If they still get up, the next suspect is the sit package's `InterruptOverride: Combat` (a
different field from the flag) or a combat alarm from a stray hit; neither leaves a trace in the Papyrus log.

## Job items cannot be sold (2026-12-26)

Player report (evLRise, 2026-12-15): the heirloom is not marked as a quest item, so it can be sold by mistake, and
Halfcrown then no longer lets the player give the job up. **Confirmed from the records and script:** the job turns to
"done" (`PH_JobState1` 2) the moment the player holds the heirloom; its report needs the heirloom, and *I couldn't get
the heirloom.* asked for state 1. Sold after that, neither line was offered, for good. **Ostric's trial had the same
hole and worse:** the sealed casket was a plain item too, and the trial cannot be given up, so losing it closed the
guild.

- **A way out in every state:** *I couldn't get the heirloom.* (`PH3HeirFail`) is offered while the job is running
  **or** done and the player has none. A dialogue condition only, so it frees saves already stuck.
- **Quest items:** `PH03_Heirloom` has alias 2 *Heirloom* and `PH02_Trial` alias 5 *Casket* (Optional, `QuestObject`).
  Once the player holds the plain item, the script exchanges it for a placed reference forced into that alias
  (`PH_JobsQuest.ProtectHeirloom`, `PH_TrialQuest.WatchCasket`; every tick, so items picked up before this build are
  covered too; if the exchange leaves the player with nothing, the plain item is given back and logged). The report
  takes the reference and clears the alias (`TakeHeirloom`, `ReturnCasket`).
- **A lost casket** (gone for 3 ticks at stage 20, a save from before this) lies in Gaboff's chest again and its
  objective is shown again.
- **`VendorNoSale 0FF9FB`** (SureAI puts it on its own quest items) on the 5 heirlooms, the 3 pieces of evidence and
  the casket. The evidence cannot be a quest item (it has to be planted in someone's pocket); its job could always be
  dropped.
- A heirloom job whose item the pre-2026-11-30 `Ensure` bug had forgotten (`TItem[1]` None) now takes whichever
  heirloom the player holds (`HeldHeirloom`).
- The other jobs were checked for the same hole: evidence, contract and panic can be dropped while running and need no
  item to report; the jail break's give-up line covers running and failed.
- Log lines: `[PH jobs] the heirloom is a quest item now`, `[PH trial] the casket is a quest item now`.

The rebuild changed exactly 12 records (9 items, 2 quests, 1 dialogue line) and no FormID; round trip as before.
Deployed 2026-12-26 into Patch Collection and the standalone mod (old files:
`E:/Zenderal-backups/2026-12-26-pathless-hand-quest-items`). **Unverified in game.**

## The way in moved to the Old Marketplace (2026-12-27)

Curator, with a screenshot of the door selected in the console: *"lets move the Honest Penny to the undercity "old
marketplace" theres a door that can't be interacted with we could use"*, then *"have Bram stand out front here"* with
a screenshot of the archway above it. Only the way in moved; the Penny's interior is untouched.

- **The door:** `002C83:UndercityCutContent.esp` (`RiftenRWDoorLoad01`, scale 1.4) in **Undercity, Old Marketplace**
  `dnnUndercityMarket 0029C9`, a cell of dnn00's *Undercity Cut Content* (Enderal Nexus 542, in the list), which is now
  a **fifth master**. The door had no teleport and the ref flag `0x100` (Inaccessible); ours is persistent (`0x400`)
  with a teleport to the Penny and back. The mod's cell header is copied verbatim; no other active plugin masters the
  mod (scanned). Way there: Main Cavern (door `018582`, near The False Dog) → Town Hall Square → Old Marketplace.
- **It has a real floor and navmesh**, unlike the stall: from the market through the archway, across a dark room and
  down the steps (z −775 → −1107) to the landing. No navmesh of ours any more (`0x8A7` retired). The doors still have
  no navmesh *link*, so escorts are still moved through by script.
- **Brakk stands in the archway** (900 out from the door, on its axis, between the candle table and the Dust Pit
  poster), then steps out beside its pillar once the player is expected. **Read as Brakk, not Bram:** the twin outside
  has the door scene (*"Brakk. Still standing in doorways, I see."*) and the hellos, while Bram's recorded scenes are at
  Halfcrown's door (*"Will Maren see us?"* / *"Yes."*, *"Bram, nobody else."*). Told the curator, who confirmed: *"Keep Brakk"*.
  He holds at a marker (`PH_BrakkFront 0x8F4` on `0x8EA`, aside `0x8EB`), not "near editor location", which an old save
  may still have as the stall.
- **Two lanterns** (`0x8F0`–`0x8F3`): by the door and at the head of the steps. Everything behind the archway was black
  in the curator's screenshot. Placed from the winning meshes' floor and walls, off the navmesh.
- **The ambush moved with it**: the gang (`0x8ED`–`0x8EF`, marker `0x8EC`) waits on the open floor before the slope down
  to the archway, 1040 from the Town Hall Square's door and 1100 from Brakk. My pick, not the curator's.
- **The Marketplace `0813CC` is no longer touched**: the drinks stall is SureAI's again, closed. RAO stays a master for
  the Old Waterworks cell (the contract job).
- Journal and objectives say Old Marketplace (and that its door is near The False Dog). No recorded line names the old
  place; the voice manifest is byte-identical.
- **Saves:** a save keeps `Auto` properties, so everything about the way in has a new property name (`PennyEntrance`,
  `PennyFront`, `OldMarketCell`, `HomeCells`, `BrakkSpot`, `AmbushSpot`, `OldMarketGang`), and `PH_IntroQuest` puts the
  new door into the objective's alias. `PH_HideoutQuest.MoveEntrance` runs once per older save: it locks or unlocks the
  new door, sets a player who saved behind the stall's counter down in front of it (every walk out of the Penny
  autosaved there), and tells members where the new door is in a message box. Brakk is moved to his new post when the
  player reaches the Old Marketplace or the Penny. A save made mid-ambush in the old place counts the gang as down.
- Placed refs have new IDs. Retired, never reuse: `0x8A6`, `0x8A7`, `0x8A8`, `0x8C8`–`0x8CA`.
- The SEQ file changed with the master count (its FormIDs carry the plugin's own master index, 04 → 05): always deploy
  it with the plugin.
- Log lines: `[PH hideout] the way in is in the Old Marketplace now`, `[PH intro] the objective points at the Old
  Marketplace's door now`, `[PH intro] the gang waits in the Old Marketplace`.

Deployed 2026-12-27 into Patch Collection and the standalone mod (old files:
`E:/Zenderal-backups/2026-12-27-pathless-hand-old-marketplace`). **Verified in game 2026-12-27** (curator: *"seems to
work well"*). The Papyrus log of that run (15:43-15:53, an older save, not yet a member) has the whole intro through
the new entrance: `MoveEntrance` and the objective's new target on load, the gang's scene and fight, Brakk's door
scene, the door opening, Bram's scene, the booth and Halfcrown's offer; no script errors, only the expected "variable
loaded from save not found" warnings for the renamed properties. **Not covered:** the message box a member gets on
an old save, and a save made behind the old stall's counter.

## Ostric caught on his chair in the booth (2026-12-27)

Curator: *"when Ostric gets out of his seat after the initial discussion with Halfcrown he struggles to walk out
without getting stuck on the chair"*.

- **Cause, measured:** his chair `CommonChair01L 06D911` lets a sitter out on the left only, and `Chair_LeftExit`'s root
  motion (Pandora's `animationdatasinglefile.txt`) sets him down 52.09 to that side: y -873. The chair's edge is at
  y -906 and the False Dog's lower wall shelf stood out to y -864 at chest height, right there. **44 units for a body 44
  wide** (the skeleton's BBX, half width 22). The booth's navmesh is SureAI's for the empty room (no holes round our
  table and chairs), but his straight line from there to the door is clear, so it was left alone.
- **Fix:** both wall shelves and the four things on them stand 110 further along the same wall, toward the door (new
  refs `0x8F5`-`0x8FA`; the copies `0xD79`-`0xD7E` are left out). Now 68 clear, he stands up in the middle of it, and
  passes the shelves' new corner 35 off. Asserted in `move_shelf()` in `tools/01`.
- **Not done, on purpose:** the mirrored chair `CommonChair01R 06D90F` (out to the right) would put him between the two
  guest chairs, exactly where the player stands after getting up from theirs.
- `PH_TrialQuest.WatchLeave` logs `[PH trial] Ostric is clear of his booth seat N s after getting up`; if he is still
  beside the chair 8 s after standing, he is set down behind it. Runs both times he leaves the booth.

Deployed 2026-12-27 into Patch Collection and the standalone mod (old files:
`E:/Zenderal-backups/2026-12-27-pathless-hand-booth-shelf`). **Unverified in game.**

## The Master Thief jackets' colours (2026-12-27)

The scan behind [`FatLeoranSignFix`](FatLeoranSignFix.md) found our two jacket addons (`PH_MT_Armor_Brown_AA 0x831`,
`PH_MT_Armor_Green_AA 0x83A`) naming one part and numbering another. **The engine goes by the number.** Copied from
Master Thief's own plugin, which counts for a build of the male jacket with one more part ("Bag Belt"):

- **men:** sleeves and trousers stayed the default black; the leg knife and one leg's buckles were drawn with the leather
  texture;
- **women, first person:** the jacket stayed black and the bare arms were drawn with the leather texture.

`01`'s `number_swaps()` now takes every swap's number from the installed mesh, by the part's name (case ignored: the
plugin writes `boots`, the mesh `Boots`), and drops a swap whose part the mesh does not have (`Bag Belt`, twice). It
prints *30 texture swaps moved, 2 dropped*; the boots, gloves, hoods, belts and mantle were right already. Checked in the
built plugin against the winning meshes: 176 swaps, all on the part they name. The other 1,125 records are byte-identical
to the previous build. A reinstall of Master Thief with other meshes needs `01` rerun.

Brown is worn by the members and sold by Odo (Set of the Pathless Hand), green by Halfcrown. Deployed to Patch Collection
and the standalone mod (backup `E:/Zenderal-backups/2026-12-27-pathless-hand-armor-swaps`). **Unverified in game.**

## The ring room's navmesh was wound backwards (2027-01-01)

Curator: *"take a look at the interior of the honest penny. Check the navmesh for it works as it should."*

- **Found** with the ck-agent tools' `diagnose_navmesh`: 208 `flipped-triangle` errors, triangles 139-346, which are
  exactly the ones `ringroom.py` adds (the floor round the ring, the step's ramp, the deck, the strip zipped to
  SureAI's mesh). The 139 copied from The False Dog were right. Nothing else was reported: links, the door triangle,
  the NAVI entry and connectivity are sound.
- **Cause:** `navedit.triangle()` turned every triangle to negative signed area, "like SureAI's". SureAI's are positive.
  The old checks compared edge links and connectivity, which do not depend on winding, so they passed.
- **Fix:** `triangle()` winds counter-clockwise; `self_check()` asserts the rule on the source mesh and `ringroom.py` on
  the result. Same vertices, same triangle numbers, same neighbours, same door and grid. The diagnosis reports no
  problems, and the rebuilt plugin differs from the deployed one in the NAVM `0x807` alone.
- **The full generator was not run** (`reference/base-2.1.4.4` is not on this machine): the committed YAML's mesh was put
  through the corrected `navedit.Nav`, swapping the last two corners of those 208, which is what the generator now emits.
- **Walked in the Creation Kit (2027-01-01, fixed build, its pathing test at person size):** all complete: landing to the
  main hall, the kitchen, the table nook, the ring's step and the booth corridor; hall to the deck; floor to the deck;
  round the ring by the north to the east patron and by the west to the south side; ring to the booth. Flood fill from
  the landing and from the ring room left nothing in view cut off, and all 18 placed NPCs stand on the mesh. The
  south-east corner of the ring room is closed by clutter, on purpose: nobody can walk a full circle round the ring.
- **Two places where the mesh ignores furniture, left alone:** the booth (a route to Halfcrown's side goes straight
  through her table: the mesh is SureAI's for the empty room; the gap beside the table looks too narrow for a person, so
  cutting the table out would leave her on an island) and the animal pen in the kitchen, whose fence corner the route
  from the doors clips (SureAI's own, the same in The False Dog).
- **What it did in game is not established.** The ring's people had been seen working before the fix.
- Necromancers' hall, which also uses `navedit.py`, only removes triangles and is right; so is Fog Wood's own mesh.
- **Opening the Penny in the CK:** use the **Basenderal** list (its CK is set up for Enderal), with this plugin, RAO's and
  Undercity Cut Content's in one MO2 mod. Zenderal's own CK entry points at a mod folder that no longer exists.
