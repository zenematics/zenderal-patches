# PistolRamrodReload

## Current summary

> The former `CLAUDE.md` allocations row, moved here verbatim on 2026-12-27. Keep it current: it is the
> short version of this doc.

- **Ships:** `Zenderal - Pistol Ramrod Reload.esp` + `ZP_PistolReloadArmScript.pex` + generated OAR clips (3P + 1P) + prop meshes + loading sounds (not committed) + Pandora patch `zpistolreload` + SPID ini
- **Block:** `0x800–0x810`

Our own ramrod reload after a pistol shot (other hand empty; Hair Trigger's 1.75x twins (tools/07) were built and undone on 2026-11-02 when the talent lost its faster reload): ball from a hip pouch into the muzzle, rod drawn, rammed, stowed; 2.67 s inside the staff shot clip `StfMagic_Release` (its state holds until the clip ends, in 1P too). Procedural (tools/01: IK onto beats, least wrist strain + face clearance, falls through load poses whose in-between frames break a wrist). **The free hand's arm belongs to an idle blend** (3P left staff: `1hm_behavior` `MLh_1HM_Idle_Blend`; right staff: `0_master` H2H_MRh bone switch, replaced by a blender; 1P: the `1stP` twins): `zpistolreload` binds its weight to `fZenPistolRightArmIdle`/`fZenPistolLeftArmIdle`, which `ZP_PistolReloadArmScript` (quest 0x806) zeroes for a reload; first-person patch files are `firstperson~<graph>.xml` (Pandora's pack-file names). Right hand: solved in a mirrored world (`mirror_hkx`), props on `AnimObjectL` (0x807–0x80C). 1P (tools/04, both hands): the musket's `Retarget`, arms lifted so the muzzle is 14° below the crosshair. **Two pistols** (2026-11-02): magicbehavior's `DualStaff_Blend` (`CastBlendDamped`) wrapped in a blend on `fZenPistolDualReload` (−1/+1 = the firing gun's clip owns the body); the clip tucks the other gun in the belt (its attach node pinned), reloads, draws it back, holds the vanilla pose while the script hands back; the Flintlock script's mod event `ZP_FlintlockHolster` keeps the tucked gun's charge at 0. Loop's clips scale `NPC R Hand` 0.852 (his free hand); `mirror_hkx` left it on the bone, so his right-hand set showed the gun at 85% until 2026-11-02 (mirror fixed, set regenerated; tools/01 asserts `RIGHT_GUN_SCALE` 1.0). **Rerun Pandora with `zpistolreload` ticked**; tools/02 can't replace the `.esp` while the game runs. Every clip is written with the float tracks of vanilla's clip of the same name (`tools/hkx_floats.py`); without them, the 1P right-gun two-pistol reload hid both guns. Clips with a weapon off the hand (two pistols, melee stows) carry 4× keys (`densify`): between 28.8 fps keys the engine's local interpolation swung a sheathed dagger 4.5 units (1P jitter, traced). Both hands and two pistols verified in game in both views (2026-11-02). **A melee weapon in the other hand** (2026-11-02, `STOW`): sheathed on XPMSE's sheath nodes (the hand pushes it in as deep as it reaches, reverse grip for blade-down weapons, the flip turned away from the body), freed by `fZenPistolLeftStow` (`MRh_1HM` idle, shield blend, the root's `DW_ShieldAdjustment` grip override); daggers per sex. **Both pistols fired at once:** the left gun's `(two pistols, second)` clip (OAR graph var `IsCastingRight`) reloads after the right's (`SECOND_SHIFT`). **Guns load on the clips' `ZenPistolLoadedL/R` event** (the Flintlock script; a reload cut short by an attack leaves the gun empty; 8 s fallback). **Reload on demand** (2026-11-02): a shot plays Loop's shot alone; fire pressed on the empty gun clicks and plays the reload as a cast with no shot, started the engine's way (`bWantCastLeft` + idle event `MLh_SpellAimedStart`; the engine never sends cast events by name), every reload submod requiring `fZenPistolReloadL/R` = 1 (Pandora patch variables, **rerun Pandora**); one reload at a time; no timer behind it (press-to-reload verified in 1P; on-demand gating unverified). The both-fired-at-once "second" clip is retired. **First-person aim** (`tools/05`, OAR mod `Zenderal - Pistol Aim 1P` in the same MO2 mod): arms extended, the gun in Loop's grip, its bore on the crosshair; raise, hold, shot with kick (unverified in game). Melee stow + second clip unverified in game. **A shield** (2026-11-03: the timer loaded the gun by itself, no reload): third person keeps it strapped on the loading forearm (`SHIELD_STYLE` 'arm', `SHIELD_STRAP`), first person slings it on XPMSE's `ShieldBack` and takes it back (`SHIELD_STYLE_1P` 'back', built into `%TEMP%` for tools/04; verified in game) (right-hand gun; **OAR's `IsEquippedType` shield = 11**, Papyrus's 10); the left arm holds it as Smooth Moveset's sword-and-shield idle on all of Loop's right-hand clips (`tools/07` → OAR `Zenderal - Pistol Shield Arm`, run after 01/04; the reload rests on the same arm; the hand through the Pandora variable `fZenPistolShieldIdle`, third person, held at 0 by the arm script — never supply `shd_blockidle`: the block graph's shield block has that name, and OAR's `IsBlocking` is not up when it starts; idle, movement and block verified in game 2026-11-03); **a torch** (2026-11-05) goes into a loop on the belt behind the left hip, still lit, and is drawn back up (a melee stow, `Ctx.torch`/`torch_place`; the Pandora patch frees `MRh_Torch_Blend` with `fZenPistolLeftStow`, **rerun Pandora**; OAR's torch type = 18; unverified in game); **a spell** (2026-11-07, a player's report) is loaded and rammed by the spell hand (either hand; the Pandora patch wraps magicbehavior's staff-and-spell blends on `fZenPistolDualReload`, **rerun Pandora**; conditions on the graph's `iLeftHandType`/`iRightHandType` == 9, since OAR numbers spells by school; first person one submod per school for SIGMA's idles; unverified in game); mounted, a gun reloads on the fire press, by timer. **Enemies** (2026-11-11): an NPC's staff spends charge and at 1 of 2 the AI puts the pistol away for good, so pistol enemies fired once per fight (traced); an ability SPID gives every NPC (`0x80F`–`0x810`, `ZP_PistolReloadArmNPCEffect`, active while a staff is held) leaves the gun empty at the shot (charge 1: the AI keeps re-drawing it; at 0 it never does) and reloads it the player's way (dry cast at 0.5 charge; `ZenPistolLoaded` fills it). The player's request-variable condition never held for an NPC (traced), so `tools/08` gives each 3P reload submod a `, NPC` twin gated on "not the player" + that hand's item charge < 0.75 (AV 82/64; only the 0.5 reload cast); run it after tools/01. Shot clips with the reload in them were tried first and dropped: the AI re-cast in the 0.337–0.667 s window or after a swing. Twelfth test: every enemy shot after a reload (log; curator: looked right). The files ship in **Patch Collection** since its 2026-11-03 merge; the tools write there (`tools/01` `DEPLOY`). **Two pistols** (2026-11-02): between the hand-offs the free arm rests on the one-gun reload's (`Variant.relaxed`; on the other gun's hold its shoulder turned `body_frame()` and the ramming arm hung in front of the 1P face), and tools/04 bends the carrying elbow down while its hand is below the view. Loading sounds at the ball drop (`SOUNDS`, SNDR `0x80D`–`0x80E`; tools/06 installs the curator's licensed .wavs). Unverified in game

- **Source:** `src/PistolRamrodReload/` (`tools/01-build-pistol-reload.py` (third person, both hands),
  `tools/02-build-pistol-props.py`, `tools/03-build-pandora-patch.py`, `tools/04-build-pistol-reload-1p.py` (first
  person), `tools/06-install-sounds.py` (the loading sounds), `tools/07-build-shield-arm.py` (the shield arm on Loop's
  right-hand clips), `tools/08-build-npc-reload.py` (the enemies' reload submods), `Pandora_Engine/mod/zpistolreload/` (generated by 03), `Scripts/source/ZP_PistolReloadArmScript.psc` +
  compiled `.pex`, generated `PistolRamrodReloadESP/`)
- **Ships:** inside `Zenderal - Patch Collection` since 2026-11-03 (the standalone MO2 mod `Zenderal - Pistol Ramrod
  Reload` was merged into it and moved to `E:/Zenderal-backups/2026-11-03-patch-collection-merge`; every tool now writes
  there, `tools/01` `DEPLOY`): OAR clips, third and first person (generated, not committed),
  prop meshes (generated, not committed), two loading sounds (`Sound/FX/Zenderal/PistolReload/`, licensed, not
  committed), `Zenderal - Pistol Ramrod Reload.esp` (ESL: 12 ANIO records, the arm quest, 2 SNDR, 1 GMST, the enemies'
  reload ability (MGEF + SPEL)), `Scripts/ZP_PistolReloadArmScript.pex`, `Scripts/ZP_PistolReloadArmNPCEffect.pex`,
  `Zenderal - Pistol Ramrod Reload_DISTR.ini` (SPID, mod root; source `spid/`), Pandora patch `zpistolreload` (`1hm_behavior`, `0_master`,
  `magicbehavior` and their `firstperson~` twins). Not in `build/manifest.json`: the clips are built from Loop's
  (installed, never committed), so the MO2 mod is the deliverable, as with `Zenderal - Loop Pistol Animations`.
- **FormID block:** `0x800–0x810` (ANIO on `AnimObjectR`, the right hand rams: `ZEN_PistolBall` 0x800,
  `ZEN_PistolRod_<barrel>` 0x801–0x805; quest `ZP_PistolReloadArmQuest` 0x806; ANIO on `AnimObjectL`, the left hand
  rams a right-hand pistol: `ZEN_PistolBallL` 0x807, `ZEN_PistolRodL_<barrel>` 0x808–0x80C; SNDR `ZEN_PistolLoadGun5`
  0x80D, `ZEN_PistolLoadGun9` 0x80E; enemies: MGEF `ZP_PistolReloadArmNPCEffect` 0x80F, SPEL `ZP_PistolReloadArmNPC`
  0x810)

## What it does

Curator's request (2026-11-01): "a reload mod for Flintlock pistols … that places the bullet in the barrel similar to
the musket". No such animation exists for Skyrim SE: every pistol pack on Nexus (Loop's, hatly's GLENMORIL/VIGILANT
OAR set, thenewkid20's blunderbuss, gaju's LE set, Gun Animations) covers only aim, fire, idle and movement, because
pistols are staves and a staff has no reload state. The only one-handed reload clip found was Spaghetti Western's
revolver (a crossbow). So this is **our own animation**, built procedurally with the musket reload's machinery
([`FlintlockOverhaul`](FlintlockOverhaul.md) tools/09–11).

After a shot with a pistol in the **left hand** and the **right hand empty**, third person: the pistol comes down in
front of the body, muzzle up; the right hand takes a ball from a belt pouch at the right hip, drops it into the muzzle,
draws the ramrod from under the barrel, rams it (one push, one short stroke), stows it and returns; the pistol goes
back up to Loop's idle. 2.67 s in all (the shot fires at 0.334 s; the Flintlock Overhaul script reloads the gun 2.0 s
after it, as the rod is stowed at 2.32 s). The head turns toward the muzzle while loading. The same, mirrored, for a
pistol in the **right hand** with the left hand empty (2026-11-02), and in **first person** for the left hand.

## Why it can live in the shot clip (magic behaviour graph, Pandora output, read 2026-11-01)

`StfMagic_Release` (clip generator `#0916`) sits in `MLh_AimedSpellReleaseState` of `MLh_AimedFireAndForgetBehavior`.
Its clip triggers: `MLh_SpellFire_Event` 0.334 s (the shot), `MLh_WinStart` 0.337 s, `MLh_WinEnd` 0.667 s,
`MLh_Equipped_Event` at the clip's end. The state's only transition, `MLh_SpellAimedStart -> PreCharge`, uses the
`WinStart`–`WinEnd` initiate interval; otherwise the state is left only at the clip's end. So a longer shot clip holds
the reload, exactly as Zodd's musket shot clip does in the 1hm graph.

Bone masks (which bones the clip drives): standing, `LeftHandMagicCast_MSG[iLeftHandType 8] ->
LHStaff_RHMagicCast_MSG[iRightHandType 0] -> MLh_ReadyCast_Behavior` has **no mask** (whole body); moving
(`MagicCast_UpperBody_BoneSwitchGen`), sneaking (`SneakMagicCast_BoneSwitchGen`) and turning take the **UpperBody**
mask (property names per graph: each behaviour has its own `characterPropertyNames`, not the character file's). With
a weapon in the right hand the sword arm would ram, so the submods require `IsEquippedType` right = 0 (OAR's unarmed,
as Beam Walking Assist uses it).

**But that is not the graph the player is in** (found with [`ZenBoneTrace`](ZenBoneTrace.md), 2026-11-01): a staff in
the left hand with the right hand empty is the **one-handed** state, `1hm_behavior` → `1HM_Readied_Staff_State` →
`1HM_MLh_Behavior` → `MLh_1HM_Idle_Blend`, a blend of the magic graph (`1HM_MagicBFR`: our clip) and the clip
`1HM_Idle` (the free hand's idle) with complementary bone weights (template `#4472` / `#4470`): our clip gets the whole
body except the right arm, where the right clavicle, upper arm and their twists are **half and half** and the right
forearm, hand, fingers, forearm twists, `AnimObjectR`, `Weapon` and `NPC R MagicNode` are **the idle's alone**. The
idle that wins is Goetia Enchanted Magic Staves' OAR submod *Unarmed Right Staff Left sprint* (priority 68527: drawn,
right hand unarmed, left hand staff), the same file as Goetia Magic Spell Casting's DAR 68522/68523. Traced: the right
forearm and hand matched that idle within 0.1° and barely moved (≤ 4°) through the reload; the right upper arm fitted a
50/50 blend of the idle and our clip (residual 1–3°). Vanilla does this so a free hand keeps its own idle while the
other hand casts.

**The free right arm (fix, 2026-11-01):** the Pandora patch's `1hm_behavior.xml` (`tools/03`) binds the `1HM_Idle`
child's weight to a new graph variable `fZenPistolRightArmIdle` (default 1.0; also declared in `0_master` so the
engine finds it by name from Papyrus) and raises the magic child's zero right-arm weights to 0.01. At 1 the free hand
looks as before (1% of the magic graph mixed in); at 0 the magic graph, i.e. our clip, owns the whole right arm. The
quest `ZP_PistolReloadArmQuest` (0x806, player alias) runs `ZP_PistolReloadArmScript`: on a player spell-fire from the
left hand with a pistol (Loop's keyword `801`, looked up by FormID), the right hand empty and no Hair Trigger, it sets
the variable to 0, and back to 1 2.1 s later (the newest shot owns the reset). Every frame of the clip gives the right
arm the pose the game showed before the switch (`Variant.rest`: clavicle, upper arm and their twists halfway
between the clip's own and the idle's, the rest the idle's most typical frame, rotation and scale; the idle sways
≤ 6.7°), and the reload's
right-arm motion starts and ends there, so the switch at either end is seamless whenever Papyrus gets to it.

Fan the Hammer (0.1 s reload) refills inside the re-cast window and cuts this clip as it does Loop's. Hair Trigger
no longer matters here (see its section). Two pistols: the right hand is not empty, Loop's plain shot.

## How the clip is built (`tools/01`)

- **From the hold** (since 2026-11-02; before, Loop's shot frames 0–16 were kept, to the top of his recoil): frames
  0–16 (`KEEP_FRAMES`, 0.555 s) are Loop's `staff_idle` frame 0, with the free arm on its rest (checked after
  writing). The reload's motion starts there, so the pistol leaves the hold straight for the load pose. The body
  stays on that idle frame, and the clip ends on it exactly ("end 0.00 off"). Once checked, `trim()` cuts those 16
  frames off: the written clip starts in motion, every beat lies `TRIM` (0.555 s) earlier, the single reload runs
  2.11 s and the two-pistol one 3.40 s. `LOOP_FD` (0.034667) is asserted against Loop's clip.
- **Load pose** (`load_pose()`): candidates over muzzle height (from the shoulders), distance ahead, tilt forward and
  sideways, roll about the bore, and how far up the pistol the left hand holds it (the 40.6-unit Battlestained
  pistols are held 24 up the barrel: at the grip the left arm can't hold the muzzle low enough for the right hand to
  reach the rod's top). The left hand is solved exactly; the 12 cheapest candidates get every right-hand beat solved
  and the least strained one that reaches wins. **Holding further up = the Shield node's own track slides the pistol
  down through the hand** (the pistol hangs on `Shield`, a child of the hand; Loop's clips animate that node too). The
  first build moved only the hand target, so the pistol rode 24 units above every target and the rod was drawn from
  the middle of the barrel.
- **Beats** (`targets()`, `BEATS`): pinch beats (pouch, over the muzzle, drop) place the thumb–index pinch point
  (fingers from vanilla `male\mt_idlehhleftexitfast` frame 27, tips 0.82 apart); fist beats (grab, drawn, over the
  bore, rammed, stroke, withdrawn, stowed) place the grip centre = the right hand's `Weapon` node (fingers from
  `1hm_staggeridle` frame 9) on the stowed rod's line (beside the barrel on its underside, the pistol's +X) or the bore.
- **Each beat solved for the least strain** (`solve_beat()`): elbow direction around the shoulder–wrist line × the
  fist's roll about the rod × which way up the fist holds it; cost = wrist bend + ½ roll (steep past 60°/80°) +
  elbow above the shoulder or across the chest + **face clearance** (arm and grip ≥ 15 from the middle of the face;
  the first build passed 4.7 from it while ramming) + **continuity** with the previous beat (0.5/deg of hand turn,
  0.25/deg of elbow), solved in order.
- **Between beats the hand's rotation against its forearm is blended** (not its world rotation): a world-space blend
  let the IK forearm roll its own way, 152° wrist rolls between two beats of ~50°. The arm is solved twice per frame.
  The wrist roll goes 2/3 : 1/3 onto `ForearmTwist1/2` (Loop's own split: 31.5° / 15.7° on his left wrist).
- Elbows ease from the pose's own into the solved ones and back over each transition (no pop at Loop's last frame or
  into his idle; a 0.15 s ease flung the right arm out sideways at 2.50 s).

Build checks (fail the build): every hand within 0.5 of its target (all 0.00), wrist bend ≤ 80° and roll ≤ 100°
(worst: left 57/73, right 51/81), face clearance ≥ 10 (worst 16 on the long pistol), Loop's frames unchanged, the end
on Loop's idle, the annotations as written, Havok's block header.

Groups (one OAR submod each, priority 1000020000 + i; identical barrels share one):

| Barrel | Pistols | Muzzle | Rod | Load pose |
|---|---|---|---|---|
| `flintlockpistol` | Dueling Pistol 01–04 (`816–819`), Reversal Shadow (`800:Zenderal - Reversal Shadow.esp`, same mesh) | 40.6 | 24.0 | muzzle 8 below the shoulders, 26 ahead, tilt 20 fwd / 30 right, held 24 up |
| `pistool` | Pistool 01 (`834`) | 28.6 | 24.0 | same, held 12 up |
| `pistool02` | Pistool 02 (`838`) | 27.2 | 23.2 | muzzle 6 below, 22 ahead, held 6 up |
| `pistool03` | Pistool 03 (`839`) | 27.2 | 23.2 | 8 below, 24 ahead, tilt 20/20, roll 30, held 6 up |
| `pistool04` | Pistool 04 (`83A`) | 27.5 | 23.5 | 6 below, 24 ahead, held 6 up |

Inputs: Loop's OAR set from whichever enabled mod carries it (Patch Collection's copy in `Ultra`; the standalone
`Zenderal - Loop Pistol Animations` is disabled), the equipped pistol meshes (the WEAPs' FirstPersonModel statics,
the rotated `Zenderal\LoopPistols` copies, also the third-person model), the skeleton and finger clips from the user's
`Skyrim - Animations.bsa`.

**Loop's clips scale `NPC R Hand` by 0.852 on every frame** (found 2026-11-02; vanilla's and Goetia's are 1.0), and the
engine applies animated bone scale. In his own left-hand clips that is the free hand, which the idle owns, so it never
showed, until the reload handed the arm to the clip: the right hand, ball and rod were 85% size during the first
builds' reloads and snapped back after, and the solver (which assumed unit scale) put the fist's grip centre 1.1 units
off the bore. Now the free arm takes its scale from the idle it hands over to (`Variant.rest`), so the ramming hand is
1.0 throughout. `LoopPistolAnims/tools/mirror_hkx.py` copied scale tracks by bone, not by partner, so in Loop's
right-hand set the scaled hand was the gun hand and right-hand pistols showed at 85%: **fixed 2026-11-02** in
`mirror_hkx` and Loop's right-hand set regenerated ([`LoopPistolAnims`](LoopPistolAnims.md)); the right-hand gun is
now 1.0 like the left.

## The right hand (`tools/01`, 2026-11-02)

A staff in the right hand with the left hand empty is `0_master`'s `H2H_MRh_IdleMSG`[0] =
`H2H_MRh_Idle_BoneSwitch_3rdP`: the magic graph everywhere but the `LeftArm` mask (clavicle to fingers, binary, no
half-weighted bones), which plays `1HM_Idle` (Goetia's *Unarmed L Staff R sprint* submod, priority 68528, wins). The
Pandora patch replaces that selector slot with a blender built like vanilla's one-handed one: the magic graph (the
LeftArm bones at 0.01) and `1HM_Idle` (its weight bound to `fZenPistolLeftArmIdle`), and the script zeroes that
variable on a right-hand shot exactly as it does the right arm's on a left-hand one.

The clip is **solved in a mirrored world** (`Variant`): Loop's right-hand shot and idle and Goetia's idle mirrored
left <-> right (`mirror_hkx`, the gun's 180° turn on `Shield`), so the solver sees the same left-hand problem; the
result is mirrored back (the turn on `Weapon`). A double mirror is the identity, scale tracks included (they follow
the pose to the partner bone since the `mirror_hkx` fix). What else the mirror leaves to us:
- **The gun's scale.** The solver works with the gun at its real scale (`gun_scale`: the muzzle, barrel radius and
  rod scaled, the Shield offset and slide in world units) and asserts the right hand's is `RIGHT_GUN_SCALE` (1.0 since
  the fix; the first right-hand build kept Loop's 85% gun, with rods cut short for it). An old right-hand Loop set
  still installed fails the build.
- **The pistol mesh** in the mirrored `Shield` frame is z-flipped (`MESH_FLIP`): measured, the map from the real
  `Weapon` frame to the mirrored `Shield` frame is diag(1, 1, −1) (× 0.852 with the old right-hand set).
- **`AnimObjectR`/`L` are their own partners** in `mirror_hkx`, so each lands at its own reflection, hanging from the
  other side's hand (32 units off at the end). Both tracks are rebuilt from Loop's right-hand clips; over the prop
  frames the props move onto **`AnimObjectL`** (reflected: position S·p, rotation S·R·S, which keeps the rod on the
  reflected bore) and the annotations name the `AnimObjectL` records `ZEN_PistolBallL` / `ZEN_PistolRodL_<barrel>`
  (a mesh's `Prn` picks its node, so a prop serves one hand).

Checked in the real world (`check_right`): Loop's right-hand frames kept on the gun side, the end on his right idle,
the free left arm on Goetia's within 1.5°, ball and rod on the real bore line at the drop, the ram and the stroke
(≤ 0.5 units, rod axis parallel), the annotations. The frames between beats can still break a wrist the beats don't
(right-hand pistool03: a 130° roll), so `build_clip` falls through the load-pose candidates until the finished clip
stays within the wrist and face limits (pistool03 takes candidate 5). OAR submods `Reload <barrel> (right hand)`,
priority 1000021000 + i, with Loop's right-hand aim clips copied with `AnimObjectUnequip`.

## First person (`tools/04`, left hand, 2026-11-02)

First person plays **vanilla's staff clips** for the pistols (no list mod replaces the first-person `stfmagic_*`,
`staff_idle` or their right-hand twins). The first-person magic graph's `StfMagic_Release` has the third person's
triggers (fire 0.334 s, the state left only at the clip's end), so the longer clip holds the reload here too.
`tools/04` retargets each third-person left-hand clip with the musket's first-person `Retarget`
([`FlintlockOverhaul`](FlintlockOverhaul.md) tools/10): everything under Spine2 mapped through the eye with the
first-person bone lengths, both hands solved exactly onto the mapped hands; head, camera and the bones above Spine2
stay vanilla's. The clip is vanilla's 0.67 s shot to 0.40 s (sampled by time: Loop's clips run at 28.8 fps, vanilla's
at 30), blended into the reload by 0.72 s (before the ball loads), and into vanilla's `staff_idle` over the last
0.34 s, ending on it.

**The arms are lifted per barrel** so the muzzle sits 14° below the view's centre at the ram (`MUZZLE_BELOW`; +29 to
+35°). With only the head's look-down as lift (the musket's rule) the whole loading happened below the screen
(rendered from `Camera1st`, 2026-11-02); lifted, pistol, ball, rod and fist are in view from 0.72 s to the stow.

The free right arm in first person is not `1HM_Idle`: `1stP_MLh_1HM_Idle_Blend` gives the `RightArm` mask to
`1HM_1stPUpperBody`, the first-person upper-body locomotion, whose standing unarmed idle is SIGMA Fisting's `h`
(`h2h_idle`, priority 1000010) for a staff left and an empty right hand. The clip starts and ends on that idle's
least-swaying frame (**unverified**: no first-person trace yet; its hand is in view, so a wrong guess shows as a small
jump when the arm is handed over). The Pandora patch's first-person half (`firstperson~1hm_behavior`) appends the
weight binding to that child's existing binding set (its bone weights are bound to the `RightArm` character property)
and gives the magic child 0.01 on the 27 `RightArm` bones. OAR: `Reload 1P <barrel>` (first-person folder), the
third-person submod's priority and conditions, vanilla's first-person aim clips copied with `AnimObjectUnequip`.

**The right hand** (2026-11-02, after the scale fix): the same, from the third-person right-hand clips, on vanilla's
first-person `stfmagicright_release` (fire 0.341 s, also held to the clip's end) and `staffright_idle`. Its free left
arm is `0_master`'s `H2H_MRh_1stPUpperBody`, whose standing idle for an empty left hand is `H2H_Idle` too
(`LeftHandWeapIdle_MSG` by `iLeftHandType` 0), so the rest is SIGMA's `h` idle's left arm. It needed the full-size
gun: vanilla's first-person clips show it at 100%, and the 85% third-person solve would have left the muzzle 6 units
off the rod.

## Props (`tools/02`) and the Pandora patch

Ball (radius 1.0, the musket ball's dark steel) and one ramrod per barrel (shaded like that pistol's barrel), hung on
**`AnimObjectR`** (the right hand rams), drawn and dropped by `AnimObjLoad.<EditorID>` / `AnimObjDraw.<EditorID>` /
`AnimObjectUnequip` annotations, as the musket's. The rod is laid on the bore (or the stowed line) through the fist's
grip centre, whichever way up the fist holds it. The mesh writer is the musket's (`FlintlockOverhaul/tools/11`
`write_prop`, which takes a `prn` attach bone since 2026-11-01).

**The magic behaviour lists none of the three events** (the 1hm graphs do; Pandora output, 2026-11-01), and an
annotation only fires if its graph lists the event. Pandora patch `zpistolreload` appends them to `magicbehavior`'s
string data `#0077/eventNames` and graph data `#0079/eventInfos` (node names from Pandora's template, converted with
`EnderalPairedAnims/tools/hkxconv --meta`). Without it the reload still plays, only without props. First person's
magic graph lacks them too (`firstperson~magicbehavior.xml`).

**First-person patch files** are named after Pandora's pack files, `firstperson~<graph>.xml`: Pandora names every graph
`<project>~<file>` (its `Engine.log`: `PackFile "firstperson~0_master"`, `defaultfemale~magicbehavior`), and a plain
`0_master.xml` reaches the third-person one. **Unconfirmed that Pandora's native patches resolve the prefixed name**
(the next `Engine.log` / a converted first-person output shows it: `fZenPistolRightArmIdle` in
`_1stperson/behaviors/1hm_behavior.hkx`).

Every submod also carries copies of Loop's six aim clips with `AnimObjectUnequip` at 0, so a reload cut short (dodge,
stagger) drops its prop when the gun is raised again; every shot clip starts with it too.

## Install / rerun

1. `python src/PistolRamrodReload/tools/06-install-sounds.py <MA_Amenteramco_Loading_Gun_5.wav>
   <MA_Amenteramco_Loading_Gun_9.wav>` (once: the curator's licensed Motion Array files, not committed), then
   `tools/01-build-pistol-reload.py` (≈15 min since the two-pistol, melee and shield clips, both hands), `tools/04` (first
   person, minutes), `tools/07` (the shield arm on Loop's right-hand clips, a minute), `tools/08` (the enemies' twins
   of the third-person reload submods, seconds; tools/01 deletes them), then `tools/02` (props, plugin, quest, sounds' SNDRs, the enemies' ability; copies `Scripts/compiled/ZP_PistolReloadArmScript.pex`
   and `ZP_PistolReloadArmNPCEffect.pex`, compile them first after a source change, and the SPID file to the mod's
   root). **With the game running, tools/02's Spriggit step can't replace the locked `.esp`**:
   close the game and rerun it.
2. In MO2: the plugin `Zenderal - Pistol Ramrod Reload.esp` ticked (it is in `Zenderal - Patch Collection`, where the
   tools write since 2026-11-03; `tools/01` replaces only its own OAR set and `Pandora_Engine/mod/zpistolreload`, never
   Patch Collection's other Pandora patches).
3. Rerun Pandora with **Zenderal - Pistol Ramrod Reload** (`zpistolreload`) ticked.

Rerun 01 → 04 → 02 after Loop's clips, the pistol meshes, the Flintlock Overhaul's statics or the free hands' idles
(`IDLE_SOURCE`, `IDLE_SOURCE_RIGHT`, tools/04 `FREE_IDLE`) change. `tools/03` regenerates the Pandora patch from
Pandora's templates converted with `src/EnderalPairedAnims/tools/hkxconv --meta` (1hm_behavior, 0_master,
magicbehavior, third and first person) plus the output's character files (`defaultmale`, `_1stperson/FirstPerson`):
rerun it after a Pandora update.

## Status and open items

Built 2026-11-01. **First in-game test (recording 2026-11-01 23:01, long pistol, standing): not working yet.** What
works: the shot and Loop's recoil, the pistol coming down into the load pose and back up to Loop's idle on time, the
right hand reaching the pouch, the props (the "dagger" seen in the right hand is the ramrod: the Pandora patch and the
ANIO records work). What doesn't: from the pouch on (clip ~0.9 s) the right arm swings out to the side, the fist at hip
height, and stays there through the ramming, so the rod sticks out sideways. Cause (ZenBoneTrace, 4 shots with Pistool
03): the one-handed blend above, which gave the right forearm and hand to the free hand's idle and the upper arm half
to each. Not the clip (it decodes as solved, every track within 1°), the skeletons (vanilla and XPMSE, male and female,
match bone for bone) or the magic graph's masks. The left forearm and `Shield` followed the clip to 0–2°, and the
`Shield` slide (long pistols held up the barrel) is applied in game (a suspicion that the master graph's `LHStaffOnly`
override takes `Shield` after the shot was wrong).

**Second build (2026-11-01, after the trace):** the free-right-arm fix above. **Unverified in game**: rerun Pandora
(the patch now has `1hm_behavior.xml` and `0_master.xml` too) and tick the plugin (it now carries the quest). Whether
Pandora resolves `$variableID[fZenPistolRightArmIdle]$` in the native format is unconfirmed (events are; Pandora's
`Engine.log` would say). With ZenBoneTrace still on, one shot shows whether the right arm now follows the clip
(`compare.py`).

Still to check once the arm works: the reload plays after a left-hand shot with the right hand
empty (OAR animation log: `StfMagic_Release` from this mod); ball and rod show (after the Pandora rerun); nothing
clips (the long pistol's butt hangs by the left thigh; the right elbow rises to shoulder height while ramming); moving
and sneaking (upper body only); NPCs with an empty right hand (they reload too, so they fire a little slower).

**Left hand, third person: works** (curator 2026-11-01, after the second build: "reload seemed to work").

**Third build (2026-11-02): right hand, first person (left hand), scale fix.** Built and checked offline (70
third-person clips, 35 first-person; every hand on target; rod on the real bore; first person rendered from the
camera). **Left hand, first person: works** (curator 2026-11-02, after a Pandora rerun: "left hand works perfectly"),
so Pandora applies the `firstperson~` patch files and SIGMA's `h` idle is the free arm's rest. The right hand in first
person did nothing yet (not built then: vanilla's plain staff shot).

**Fourth build (2026-11-02): Loop's 85% right hand fixed, right hand rebuilt, first-person right hand.** `mirror_hkx`
now moves scale tracks to the partner bone and Loop's right-hand set was regenerated (see LoopPistolAnims); the
third-person right-hand reload is rebuilt at full gun scale (some barrels on a fallback load pose: candidates 1 and 4),
its rods as long as the left hand's, and tools/04 builds the first-person right hand too (70 first-person clips, 10
with the reload). Deployed; the Pandora patch is unchanged (no rerun). **Right hand: works** (curator 2026-11-02:
"Right hand works great now").

## Dual wielding (2026-11-02)

Curator's choice: **tuck and ram, one gun at a time.** After a shot with a pistol in each hand, the other hand puts its
loaded gun in the belt, does the ball and rod for the fired gun, and takes its own gun back.

**The graph** (third-person `magicbehavior`, Pandora's template; first person has the same nodes and IDs): two staves
take `LeftHandMagicCast_MSG` (standing, moving and sneaking alike) → `LHStaff_RHMagicCast_MSG`[`iRightHandType` 8] →
**`DualStaff_Blend` (#0623)**, for a cast from either hand. A parametric blend (flags 16) on `CastBlendDamped`:
- −1: `RHStaff_MLh_Favor_BoneSwitch`: the left hand's graph (`MLh_ReadyCast_Behavior`) with the `RightArm` mask
  (clavicle to fingers, `Weapon` included) on the right hand's (`MRh_ReadyCast_Behavior`);
- 0: `Equal_Magic_Blend`: the left arm from the left hand's graph, the right arm from the right's, spine, neck and
  head half and half (its bone weights #0594/#0596);
- +1: `LHStaff_MRh_Favor_BoneSwitch`, the mirror.

**Traced** (ZenBoneTrace 1.1.0, 14 shots with two Guardian pistols, 2026-11-02): at a shot `CastBlendDamped` is −1 for
the left gun and +1 for the right (0 when both guns were being aimed); `CastBlend` drops to 0 about 0.03 s later and
the damped value follows within ~0.35 s, so between shots the guns rest on the Equal blend. At the shot the other
arm is exactly Loop's idle for that hand at frame 0 (0.1–0.2°). `CastStop` (~0.55 s after a plain shot) then leaves
the casting state for a two-staff resting pose that matches no single clip, but the graph eases into it on its own,
as after any plain shot.

**The patch** (`tools/03`): the selector's slot 8 becomes a parametric blender on the new variable
`fZenPistolDualReload` (default 0; declared in magicbehavior and 0_master, both views): −1 `MLh_ReadyCast_Behavior`,
0 the vanilla `DualStaff_Blend`, +1 `MRh_ReadyCast_Behavior`, flags 16 | 8 (children at weight 0 keep running, so the
idle hand's graph never misses an event; vanilla already shares those graphs between several parents). The script's
`DualReload` sets −1 after a left-gun shot, +1 after a right-gun one, and 0 again `DUAL_RESET_AFTER` (3.27 s) later.

**The clip** (`tools/01`, `Variant(dual=True)`, `DUAL_*`): the one-gun reload with its beats `DUAL_SHIFT` (0.45 s)
later, and:
- the other arm starts on that gun's idle hold (Loop's other-hand idle, frame 0, traced) and the hand carries the gun
  **level and pointing forward at the waist** (`lower`, 0.75 s) to the **belt** (`tucked`, 0.95 s), lets go
  (`release`), and after the stow takes it again (`regrip`, 3.02 s) and carries it back the same way (`raise_`,
  3.22 s): turned straight from barrel up to barrel down, the gun swept back through the torso (rendered);
- the belt place (`belt_pose`): the gun's attach node (its grip) 13 in front of the pelvis, 12 up and 3 to the side,
  barrel down (tilted 20° out for a left-hand shot, 15° forward for a right-hand one), the grip turned for the least
  wrist strain, the whole barrel (any pistol, up to 41 units) at least 6 in front of the pelvis. The attach node is
  pinned there in world space from `tucked` to `regrip` (drift ≤ 0.11 checked after writing);
- the end: the vanilla Equal pose (each arm on its own Loop idle, frame 0), from 3.42 s held to 3.95 s, so the
  script's hand-back (clip time 3.60) lands inside the hold.
The right-hand clip is solved mirrored like the one-gun one; the tucked left gun hangs on the mirrored `Weapon` node
without the right hand's 180° turn, so its barrel and grip axes there are measured against the real ones
(`gun_axes`). OAR: `Reload <barrel> (two pistols)[ (right hand)]`, priority 1000022000 / 1000023000 + i, a pistol of
the group in the firing hand and any pistol in the other.

**The tucked gun can't fire:** the Flintlock script (which owns charge) holds that hand's charge at 0 for
`DUAL_LOCK` (3.27 s, until the hand-back) on the reload script's mod event `ZP_FlintlockHolster`, and fills it again if
the same gun is still in that hand and loaded; on load it fills any loaded gun it finds at 0 (a save made mid-reload).

**Status (2026-11-02): built, unverified in game.** 20 third-person and 20 first-person two-gun clips (with the 100 one-gun ones), every check passed; the barrel never points back during a carry (rendered and measured). Deployed: clips, the arm script, the Pandora patch (needs a Pandora rerun), and the Flintlock script in Patch Collection (the old one in `E:/Zenderal-backups/2026-11-02-flintlock-holster`).

**First test (2026-11-02, ZenBoneTrace 1.1.0, 25 shots):** every two-gun shot played our clip (its prop events fire on time) and the body followed it, but the tucked gun's attach node never went to the belt (26–43 units off the clip from `tucked` on). Cause: 0_master's root forces a staff hand that is not casting onto its staff idle for `RHStaffOnly` / `LHStaffOnly` (`Weapon` / `Shield` + magic node), above every behaviour (`RHStaff_BoneSwitchMSG` / `LHStaff_BoneSwitchMSG` on IsCastingRight / Left). Fixed in `tools/03` (`root_staff_release`): that override is off for the tucking hand while `fZenPistolDualReload` says so. Curator: the left gun's reload "works"; the right gun's makes **the guns invisible during the animation** (unexplained: the clip tracks are all unit-scale and both clips render with both guns in place; ZenBoneTrace 1.2.0 logs the attach nodes' meshes, hidden flag and scale); firing both at once plays one reload, the other gun reloads unseen (one gun at a time, as designed so far).

**Second test (2026-11-02, after the root release; ZenBoneTrace 1.2.0 + a first-person recording):** third person works for both hands: the tucked gun now reaches the belt (16–24 units from the pelvis), stays to ~2.4 s and comes back. First person: the left gun's reload works (recorded); the right gun's does not: the right hand shows up empty at the edge of the view while the left hand rams, and the right gun goes down out of view. Ruled out: the clip (its right hand and gun in camera space match the one-gun right clip, which works in game, within a unit), the gun meshes (attached, not hidden, scale 1), the patches (all six applied in both views), the graph routing and the release clip generators (identical in both views, no mirroring, no extra modifiers). ZenBoneTrace 1.3.0 logs the first-person skeleton (hands, gun nodes and meshes in camera space) for the next test.

**Third test (ZenBoneTrace 1.3.0): the first-person `Weapon` and `Shield` nodes are hidden.** After a right-gun
two-pistol shot, both nodes get `kHidden` 0.13–0.57 s after the shot. The flag stays until the graph leaves the release
state. The third-person nodes never are, and neither is a left-gun reload. Improved Camera is ruled out by its source.

**Cause (ZenBoneTrace 1.4.0 write watch, 2026-11-02): the clip's missing float tracks.** The engine sets the flag
itself, 0.16 s after each right-gun shot. The write comes from the behaviour update on an animation job thread:
- call chain: ID 69344 → 41371 → 40521 → 32899 → 63358 → 63589 → 63568 → 63573;
- ID 63573 loops over the graph's float-slot channels, and ID 63835 sets `kHidden` exactly when its slot reads 0.

Both skeletons bind float slots to node visibility:

| Slot | Name |
|---|---|
| 0–3 | `hkFade:AnimObjectA/B/L/R` |
| 4 | `hkVis:Shield` |
| 5 | `hkVis:NPC L MagicNode [LMag]` |
| 6 | `hkVis:NPC R MagicNode [RMag]` |
| 7 | `hkVis:Weapon` |

All of them have reference value 0. Vanilla's staff clips carry slots 4–7 as static 1.0. PyNifly writes **no** float
tracks, so when one of our clips owns the whole pose (the right-gun two-pistol clip in first person), no playing clip
carries the slots, they read 0, and both guns are hidden. Wherever another clip in the blend carries the slots, the guns
stayed visible, which is why the other cases worked.

Fix: `tools/hkx_floats.py` copies a source clip's float tracks into a PyNifly write:
- the mask bytes (`0x03`, static) go right after the transform masks, and `maskAndQuantSize` counts them;
- the floats go after the transform data, at `floatBlockOffsets`;
- the binding gets `floatTrackToFloatSlotIndices`.

A round trip of vanilla's clips gives the same transforms and the same float bytes. `tools/01` and `tools/04` write
every clip through `write_clip`, with the float tracks of vanilla's clip of the same name: the reloads take vanilla's
`stfmagic(right)_release` (Loop's shot clips carry none), and the copied aim clips take their own source's.
`write_clip` checks them, and decodes each reload against a plain write. **Verified in game 2026-11-02**
(curator: "Tested, it works"): the first-person right-gun two-pistol reload keeps both guns in view. Loop's own clips mostly carry no float tracks
either (31 of 46), which is normal. LoopPistolAnims' `mirror_hkx` also drops the 15 that do (follow-up).

**First person** (`tools/04`): the same retarget, the free arm resting on vanilla's first-person idle for the other
hand (frame 0), the end on both first-person idles' frame 0 by arm (they agree off the arms, so the camera cannot
move at the hand-back). The tucked gun maps below the view.

**The elbow in front of the face (2026-11-02, curator, first person: "the arm is upside down or something" when
reloading with things in both hands).** ZenBoneTrace 1.6.1 put every test shot in first person (pistol + melee, then
two pistols). The two-pistol clips' carrying arm: in third person, from lowering the other gun to the belly through
the pouch (0.24–0.83 s) and again from `regrip` to `raise_` (2.36–2.70 s), its elbow sits 8–14 units ahead of the
wrist, the forearm folding back to the gun at the belly; retargeted, that elbow sat 20 in front of the camera just
under the crosshair (in view 0.66–0.82 s) while the hand was 40–55° below the view. The one-gun and melee clips never
have the elbow more than 2 ahead of the wrist (the free hand reaches the pouch with the elbow down by the side).
- Why in third person: a barrel-down gun in the hand's idle grip wants the forearm pointing down, so at the belly the
  least-strained elbow goes forward (`belt_pose` / `solve_carry` cost only an elbow above the shoulder or across the
  chest), and the pouch beats, chained on from the hand letting go (`CONTINUITY`), keep it there.
- Tried in `tools/01` and **rolled back**: a cost on an elbow ahead of the wrist plus belt places at the right front of
  the hip (9 and 15 to the side) does give an elbow-at-the-side tuck (wrist 17° bend, −75° roll), but the beats after it
  re-chose the load pose and the ramming arm (elbow across the chest or over the head, wrist bends to 95°, past
  `WRIST_BEND_MAX`), and starting those beats fresh did not bring back the one-gun ramming (the body frame was still
  turned by the free shoulder: below). The third-person tuck keeps its forward elbow (follow-up).
- **Fix, first person only** (`tools/04` `elbow_weights` / `drop_elbows`): wherever the third-person elbow is more
  than `ELBOW_AHEAD` 3 ahead of its wrist (in full 6 further), the first-person arm is solved again with the elbow down
  and half out (`ELBOW_DOWN_OUT`), the hand and what it holds where they were. Faded over `ELBOW_FADE` 0.12 s either
  side, and only while the hand is below the view (`ELBOW_VIEW`: in full 55° under the camera's forward, none from
  32°): the hand keeps its third-person turn, so under the bent elbow its wrist twists up to 165°, and faded by time
  alone the hand came into view still twisted (switched in one frame, the forearm turned 110° in 8.7 ms).
- Checked offline (pistool03, both hands, 16:9 85° view): no frame with an elbow on screen and its hand off it (were
  0.66–0.82 s); the on-screen wrist's extra twist against the third-person clip ≤ 2°; the swing back up (8°/ms at
  0.82 s) happens with both elbow and hand off screen. The one-gun and melee clips: unchanged (0 frames bent).

**But that was not the arm the curator meant** (2026-11-02, a 3360×1440 first-person recording, two pistols, and a
screenshot of the ball pinch: "this does not look natural"). The reloading arm itself: pinching the ball over the
muzzle the hand hung bent over the gun with the forearm coming down from the upper right, and with the rod drawn the
fist sat at the top of the view, the forearm running down from it to an elbow in the middle of the screen and the
upper arm off the bottom: the arm hanging from the fist in front of the face. Measured in first person at the beats
the one-gun reload holds its fist ~54° right of the view's centre with the elbow ~85° right (beside the face); the
two-pistol one 38° and 62°, its shoulder further forward and up. The cause, in third person: the free arm **rested on
the other gun's hold for the whole clip** (`Variant` `full` = clavicle to fingers), so while it reloaded its shoulder
stayed 8.6 units forward and 4 out, and `body_frame()`, which levels the shoulders' line, was turned with it: the
pouch landed 15 units further forward and `load_pose` chose another load pose (22 ahead, 30° out against the one-gun
reload's 24 ahead, 20° out). The melee stows never had it (their free arm rests half on the one-gun reload's idle).
- **Fix** (`tools/01`, `Variant.relaxed`, `RELAX_SKIP`): from `release` to `pouch_near`, and back from `stowed` to
  `regrip`, the free arm's rest blends to the one-gun variant's (left: `Ctx.left`, right: `Ctx.right`; not the gun's
  attach node, pinned to the belt meanwhile, nor `AnimObjectR`); the load pose, pouch and beats are set in the body as
  the reload starts with that relaxed arm (`w_load`, `body_load`), and those beats start fresh as the one-gun reload's
  do (chained on from `release` the pouch kept the carrying elbow 20 in front). The carry beats keep the hold's arm and
  body: the tuck is unchanged (first person still bends its elbow down, above).
- Result (pistool03, decoded): every reload beat (pouch to stowed) within 0.7 units of the one-gun clip for a left gun
  (shoulder, elbow and hand), 2.4 for a right one; the same load pose. New in third person: letting go of the tucked
  gun the hand turns round to the pouch in 0.18 s (up to 82° a key at 0.55–0.62 s; the one-gun reload's fastest is 50):
  the elbow goes from in front of the belly to behind the hip. First person hides it (the hand is below the view and
  that elbow is bent down).
- It showed a `deflick` bug: two windows meeting on a kept frame merged into one, which moved that frame. The
  right-hand two-pistol clip's regrip came out 134° and 19 units off the gun's grip, so the gun snapped into the hand
  one key later. Windows meeting on a kept frame now stay apart.
- Built 2026-11-02 (all checks passed): every two-pistol clip has its one-gun clip's load pose (5 barrels, both
  hands); only the 10 two-pistol clips changed pose in each view (the other 60 are identical but for the loading
  sounds' events). First person (pistool03, 16:9 85° view): at every beat the ramming arm within ~1° of the one-gun
  clip's (the fist had been 15° nearer the view's centre, the elbow 23°); no frame shows an elbow without its hand; the
  arms on screen turn at most 1.2°/ms (one gun: 1.1). The previous clips are in
  `E:/Zenderal-backups/2026-11-02-pistol-dual-relax`.

Unverified in game.

## Hair Trigger (2026-11-02)

Curator: "when I took the Pistol talents in prophecy all reloading requires were removed and I could spam shots".
Prophecy's Hair Trigger (`0xB12`, the pistol branch's root, so every pistol build has it) then said "You reload pistols
in 1.2 seconds instead of 2" and kept the timer model: the Flintlock script skipped the reload clip for it and a 1.2 s
timer loaded the gun after every shot, no press needed. The first answer the same day was a faster animated reload:
`tools/07-build-hair-trigger.py` gave every reload submod (140, both views) a twin `... (hair trigger)` at 1.75× speed
behind the perk, and `ZP_PistolReloadArmScript` scaled its hand-back times by `Pace()`.

**Later that day the curator took the faster reload out of the talent** ("remove the faster reload from Pistols ...
instead let it give an increased chance to ricochet"): Hair Trigger now adds 25% to Ricochet Rounds' chance (50% in all)
([`Prophecy`](Prophecy.md#firearms-the-pistol-branch-curator-2026-11-01)) and reloading is one pace for everyone.
Undone: tools/07 (moved out with its 140 twins and the scripts' old copies to
`E:/Zenderal-backups/hair-trigger-removed-2026-11-02`), the negated `HasPerk 0xB12` condition every base reload submod
carried (tools/01 `conditions*`, and stripped from the deployed `config.json`s in place; without the twins that
condition would have left perk holders with no reload clip and a gun that never loads), `Pace()` and the perk lookup in
`ZP_PistolReloadArmScript`, `HairTriggerDelay` and the perk lookup in `ZP_FlintlockAmmoPlayerScript`. Run order is back
to **06 → 01 → 04 → 02**. Both scripts recompiled and deployed. Unverified in game.

## No "insufficient charge" (2026-11-02)

The reload is a cast of the empty gun, so the engine said "Your item has insufficient charge." at every reload
(`sMagicCastInsufficientItemCharge 0D4BD8`, curator: remove it). tools/02 overrides that GMST with a single space
(vanilla's record otherwise; an empty string may not be written; tools/02 checks the DATA bytes). It is one setting
for every staff, so empty staves stay quiet too. No other plugin in the list overrides it. The Flintlock script's
debug notifications are off (`DebugMode` False) since the same day.

## The melee arm's hand-back (2026-11-02)

Curator, first person: after a reload with a melee weapon in the other hand "the right hand reverts back to neutral
holding weapon before changing to the actual stance idle" (a few frames). What it was (OAR's animation log written to
its text log, `uAnimationActivateLogMode`/`uAnimationLoopLogMode` 2, with ZenBoneTrace, a dagger, Hair Trigger):
- every time the right arm's idle started after a reload it was SIGMA's stance idle (`Daggers Low`), and it started
  at the script's hand-back; no neutral SIGMA variant was ever picked;
- the hand-back was a Papyrus timer (`STOW_RESET_AFTER`, scaled by `Pace`): it landed at ~2.0 s, after the Hair Trigger
  clip had ended (1.95 s). For those frames the right arm still belonged to the magic graph (`fZenPistolRightArmIdle`
  0), whose release state had given way to vanilla's first-person `staff_idle`: its right arm holds the weapon in a
  generic pose, the "neutral". Without Hair Trigger the timer landed on the clip's held end, vanilla's one-handed idle.
- With a staff in the left hand, first person's `1HM_Readied_BehaviorGraph` picks `1HM_Readied_Staff_State`
  (`iLeftHandType` 8): the right arm is `1HM_1stPUpperBody`'s (for a sword its `1HM_1stP_BodyBehavior`: `1HM_Idle`, the
  turn clips), the same clip names SIGMA's stance folders replace.

**Fix:** the stow clips say `ZenPistolArmBack` (tools/01 `ARM_BACK`) `ARM_BACK_AFTER` 0.05 s after the regrip, when
the weapon is in the hand again and out of its sheath; tools/04 copies it, tools/03 lists it in
magicbehavior and 0_master (both views; **rerun Pandora**). `StowReload` registers for it and the event hands the arm
back (`OnAnimationEvent`, the first one of the two views'), while the draw still moves the arm, so it goes straight to
the stance idle. The timer is only the fallback (no event, or the reload cut short). Verified in game 2026-11-02
(curator: "all works amazing now").

## Loading sounds (2026-11-02)

Curator: "add loading gun 5 and then 9 sounds at the point the ball goes into the barrel". tools/01 `SOUNDS`: the clip
says `SoundPlay.ZEN_PistolLoadGun5` as the ball starts into the muzzle (`drop` − `BALL_DROP`) and
`SoundPlay.ZEN_PistolLoadGun9` 0.67 s later, when the first has died away (Motion Array's Amenteramco "Loading Gun 5" is
loud for its first 0.67 s of 1.31; "Loading Gun 9" for 0.54 of 0.71). Every reload clip, both hands and views: vanilla
puts its own bow and crossbow `SoundPlay` events in both views' clips (`bow_drawlight`, `dlc01\crossbow_reload`, read
2026-11-02), so tools/04 copies them (`PROP_EVENTS`). The SNDRs (tools/02, 0x80D–0x80E) are vanilla's
`WPNBowNockSD 03E7B4` (weapon category, positional output model) copied with one file each; tools/06 writes the
files as 16-bit / 44.1 kHz mono (src/BloodyCritSound/tools/01's conversion).

**First test: no sounds** (curator, 2026-11-02; ZenBoneTrace: the clips' `AnimObjLoad` / `AnimObjDraw` arrived, no
`SoundPlay`). A clip annotation fires only as an event its behaviour graph lists: whole (`SoundPlay.WPNStaffHandDraw`,
no payload) or as a listed prefix with the rest as payload (`AnimObjLoad` + `ZEN_PistolBall`). 0_master and
1hm_behavior list a bare `SoundPlay` and dozens of whole `SoundPlay.<SNDR>` names; magicbehavior, where our clip
plays, lists two whole names and no bare one, so ours were dropped. tools/03 `SOUND_EVENTS` adds the two whole names
to magicbehavior and 0_master in both views (not a bare `SoundPlay`: it would wake every mod's magic-clip sound
annotation). **Rerun Pandora.** Unverified in game.

## A melee weapon in the other hand (2026-11-02)

The curator chose "sheathe, reload, draw", shields too (slung on the back: built 2026-11-03, below). A pistol with a one-handed
sword, dagger, axe or mace in the other hand plays its own submod: `Reload <group> (<weapon>)[ (right hand)]`, with
daggers split by sex as `(dagger, female)` / `(dagger, male)`. Each one runs on the two-pistol timeline (`DUAL_BEATS`):
the free hand puts the weapon in its sheath, rams, and draws it again. Built in `tools/01` (`STOW`, `Ctx.stow`) and
`tools/04` (`HANDS['stow …']`).

**Where the free arm comes from** (graph, read 2026-11-02):

| Pistol | Other hand | Free arm in the graph | Freed by |
|---|---|---|---|
| left | melee weapon | `1hm_behavior` `MLh_1HM_Idle_Blend`, as for an empty hand | `fZenPistolRightArmIdle` (existing) |
| right | melee weapon | `0_master` `MRhLeftHandOverride` → `MRh_1HM_IdleMSG`; 3P `MRh_1HM_Idle_BoneSwitch_3rdP` puts `DW1HM1HMIdle` on the `LeftForearm` mask; 1P `…_1stP` puts the upper body on `UpperBodyNoRightArm` | `fZenPistolLeftStow` (new) |
| right | shield | `MRh_Shield_Ready` → `MRh_Shd_Blend` (the shield pose over the magic graph) | `fZenPistolLeftStow` (new) |

The left weapon's grip has a second owner: the root's `DualWieldShieldBoneRootMSG` [1..4] (`DualWieldShieldBone_BoneSwitchGen`) sets the `Shield` node from `DW_ShieldAdjustment` over every behaviour. That is the two-pistol tuck's trap again, so the patch releases it too. `tools/03`'s `stow_release` replaces each of the three with a parametric blend on `fZenPistolLeftStow` (1 vanilla, 0 the clip) in both views. A shield (left-hand type 10) has no root override.

**The free arm's idle is unknown**: 122 OAR submods compete for `1hm_idle` (For Honor Reforged, Smooth Moveset and
others; Goetia's staff idles only cover an empty hand). The clips start and end on vanilla's `1hm_idle` / `dw1hm1hmidle`
(first person: the same names in the first-person folder). `ZP_PistolReloadArmScript.StowReload` fades the variable
over four 0.03 s steps instead of switching it, so any moveset's arm blends into the clip:
- linear for the new parametric blends;
- 0.03 / 0.01 / 0.0033 for the epsilon blend, which gives a quarter / half / three quarters to the clip.

**Sheaths** come from XPMSE's skeleton meshes (`Ctx.sheath`): the node under its weapon-style nodes, all at their
defaults, down to the bone the clips animate (the pelvis; `Spine2` for `ShieldBack`). A left-hand weapon uses the
`*Left` node (Simple Dual Sheath).
- The clips' own `WeaponSword`/`Dagger`/`Axe`/`Mace` tracks equal the meshes' transforms. This is checked, because in
  game the clip's track sits under XPMSE's style chain.
- The axe and mace style nodes carry real rotations (59° and 15°). Swords and daggers hang blade-down on the left hip,
  maces head-down and axes head-up on the right hip.
- Male and female differ only for daggers (about 8 units and 18°, hence a submod per sex) and for `ShieldBack`
  (4 units).
- Weapon meshes run blade and scabbard along +Y from the grip, so "out of the sheath" is whichever way along +Y points
  up.

**Reach and grip:**
- **Depth:** the arm alone reaches few sheaths with the idle's grip. Holding at the sheath, the axe's grip is 60 units
  from the shoulder against a 39-unit arm, and cross-body holds put 146° of roll on the wrist. So, as Skyrim's own
  sheathing does, the hand pushes the weapon in only as deep as it comfortably reaches: the shallowest depth, in
  2-unit steps up to 30 out, with the wrist inside 65° / 75°. It lets go there, and the weapon slides the rest of the
  way in over `DUAL_TUCKED`→`DUAL_RELEASE` (and out again before `DUAL_REGRIP`).
- **Roll:** at every beat the hand may turn on the handle (a roll about the blade, 15° steps), whichever roll strains
  the wrist least.
- **Reverse grip:** a stow may also use a reverse grip, with the blade on the little finger's side. For blade-down
  weapons it keeps the wrist nearly straight right at the sheath; the left-hand sword drops from 58° / 145° to 34° / −1°.
- **Flip:** the grip flips on the way down and back up. It turns progressively about whichever axis across the blade
  (every 30°, either direction) keeps the blade farthest from the spine and leg bone lines; a plain blend swung it
  through the hips.

Built for pistool03 (both hands, all types):

| Weapon | Depth | Grip | Flip clearance |
|---|---|---|---|
| sword | 0 | reverse | 9 |
| dagger, female | 0 | reverse | 9 |
| dagger, male | 4 | reverse | 4–6 |
| mace | 0 | reverse | 8–10 |
| axe | 18–24 | normal | 9 |

`check_stow` decodes each written clip and requires the weapon within 0.3 units and 1° of its sheath while the hand is
off it; the builds measured 0.05–0.10 units. In the renders, the sword's flip passes close in front of the belly for
about 0.2 s. **Unverified in game.**

**Keys between keys (`densify`, 2026-11-02, curator: "the dagger was jittery" in first person).** `check_stow` only
looks at the keys. The engine interpolates each bone's local track linearly between keys: PyNifly writes degree-1
splines, and Loop's clips, so ours, run at 28.8 keys a second. A sheathed weapon (or the tucked gun) hangs on its hand's
attach node with a large local offset that changes fast while the hand moves, so between keys it swings off its spot
with the hand:
- **Measured:** decoded halfway between keys, up to 4.5 units on the dagger's regrip (2.39–2.46 s), 1.3–1.9 at
  2.84–2.88 s, the same in first and third person.
- **In game** (ZenBoneTrace 1.6, first person, 60 fps): the first-person dagger alternated about 2.5 units every other
  frame at clip time 2.4–2.5 and 2.8–2.9 s, while the keys themselves moved less than 0.1.

Fix: every clip with a weapon off the hand (two pistols, the second clip, the melee stows) gets `DENSE` (4) keys per
frame. Bones are interpolated as the engine would. `Weapon`/`Shield` are interpolated in world space wherever they move
less in the world than on their parent, and their local is solved from that. The source keys stay as every fourth key
(asserted). Measured on the male dagger: worst halfway error 4.50 → 0.29 units. `tools/04` builds first person from the
dense third-person frames, so it gets the same keys. `check_stow` and `check_belt` (`dense`) check every dense frame
from the first source key in their window to the last. Started at the window's own time instead, they caught a frame
in the axe's last slide step into the sheath (0.33 units; 0.13 on the source keys' window).

**Arm flips (`deflick`, 2026-11-02, curator: a flick of the arm carrying the other gun).** Where another elbow side
strained the wrist less, the solvers swung an arm across between two keys: the two-pistol carry 145–179° in one key
(on the way to the belt and raising the gun back), the dagger's pinch 82–86°, the single reload's pinch 110°. First
person showed it as a flick.
- Smoothing the elbow's path instead made the carrying wrist roll up to 178°, so all 12 load poses failed the limits
  and the last, worst one was used.
- So `deflick()` runs after the solve. Wherever any bone of an arm (clavicle, upper arm and its twists, forearm and
  its twists, hand) turns more than `DEFLICK_DEG` (60°) in the world between two keys, that arm's local tracks are
  blended from `DEFLICK_SPAN` (5) keys before to as many after. The hand leaves its path for a moment instead of the
  arm snapping.
- Windows never cross a reload beat or the other item's hand-offs (tucked, release, regrip). Frames moved while the
  item is in the belt or sheath get it pinned there again (`repin`).
- Measured on pistool03: no arm bone turns more than 60° per key in any of the six variants checked (the two-pistol
  carry now about 45° a key). Belt, sheath and end checks are unchanged.

More than 256 frames run over several of PyNifly's blocks. Its blocks start a frame later than Havok's (Havok's block
`b` starts at frame `b × 255`, `blockDuration = 255 × frameDuration`), so each later block plays one key (8.7 ms) early.
That's invisible, and our decoder reads the clip back the same way (keys round-trip to 0.001 units).

## A shield in the other hand (2026-11-03)

Curator: "Shields + pistol are allowing players to infinitely shoot with no reload". With a shield in the left hand no
reload clip played, so the Flintlock script fell back to its 2 s timer from the shot: the gun loaded itself during
Loop's shot and fired again. The curator chose the shield slung on the back (the "sheathe, reload, draw" of the melee
stows). The script side is in [`FlintlockOverhaul`](FlintlockOverhaul.md) (*No reload by itself*): a shield counts as
an animated reload for a right-hand gun, and wherever no clip plays the fire press starts the timer instead of the shot.

**What the graph does with a shield** (read 2026-11-03, Pandora's templates):
- magicbehavior: `LeftHandMagicCast_MSG` (on `iLeftHandType`) sends a shield (10) to `MRh_ReadyCast_Behavior`, as an
  empty hand (0): our right-hand release clip plays on the whole body standing.
- 0_master, third person: `MRh_Shield_Ready` → `MRh_Shd_Blend` takes only the left **hand, fingers, `Shield`,
  `AnimObjectL` and the magic node** from vanilla's `Shd_BlockIdle` (bone weights #1088); the clavicle, upper arm and
  forearm stay the magic graph's (ours). The arm bones' child is weighted by `fIsFirstPerson`, 0 here.
- First person: the same blend gives the **whole left arm** to the first-person `1HM_Idle` (standing).
- `tools/03`'s `stow_release` already wraps `MRh_Shd_Blend` in both views (`fZenPistolLeftStow`, since the melee
  stows), so **no Pandora rerun** is needed for shields. There is no root override for a shield.
- **OAR numbers a shield 11** in `IsEquippedType` (214 of the list's shield submods; crossbows are 9 there), while
  Papyrus's `GetEquippedItemType` says 10. `tools/01` `OAR_SHIELD` / `SHIELD`.

**The clip** (`tools/01` `Ctx.shield`, `shield_letgo`; right-hand pistol only, shields are left-hand only): a stow
variant on the two-pistol timeline, solved mirrored, one per sex (XPMSE's `ShieldBack` sits 4 units apart):
- The free hand rests on `Shd_BlockIdle`'s least swaying frame on those hand bones (`SHIELD_IDLE_BONES`), the arm
  above on the clip's own, so the hand-over starts and ends on what the game shows.
- The shield is strapped: its grip in the hand never turns (`stow_hold(rolls=(0,))`). Shield meshes lie in their
  node's XY plane, face toward −Z (measured on five of the list's shields: 19–26 across, kite shields 56 long).
- **Let-go** (`shield_letgo`): searched from `ShieldBack` in the body's frame at `tucked`: down (`SHIELD_DOWN`), out
  along the shield's face (`SHIELD_OUT`), toward the free side (`SHIELD_SIDE`), and a turn in the shield's own plane
  (`SHIELD_ROLL`). The nearest one the hand holds with the wrist inside 65° / 75°, with the shield at least
  `SHIELD_CLEAR` (7) off the spine and leg lines there and at the approach (10 further toward the free side, 8 out).
  First build (free arm resting on Loop's): male **down 0, out 4, side −6, turned −90°**, female **down 15, out 4,
  side 0, +90°**; no smaller turn reached. Since the arm rests on the sword-and-shield idle's (tools/07, below), both
  sexes: **down 5, out 4, side −6, turned +90°**, the approach checked against the looser `SHIELD_APPROACH_WRIST`
  (75° / 90°; it had missed 65° by 0.01°). A kite shield spins a quarter turn as it settles (round and heater shields
  show nothing).
- The beats: `lower` = the approach (behind the hip), `tucked` = the let-go, the shield settles onto `ShieldBack`
  over `tucked` → `release` (0.1 s, `stowed_at`: position and turn blended in ShieldBack's frame), the hand goes to
  the pouch; back the same way before `regrip`.
- **From and to the idle's hold the hand blends against its forearm** (the reload beats' rule), not in the world:
  blending the hand's world pose bent the wrist 111° swinging the shield round the hip; now the worst is 65° / 80°.
  The arm still turns fast leaving the hold (deflick keys at 0.14 s and 2.77 s), within the 60° per key the other
  variants keep.
- `ARM_BACK` hands the arm back after the regrip, as for the melee stows (`ZP_PistolReloadArmScript.StowReload`,
  `TYPE_SHIELD`).

**Built 2026-11-03** (`tools/01` → `04`, straight into Patch Collection; the 140 earlier submods in each view came out
byte-identical): `Reload <group> (shield, female|male) (right hand)`, 10 per view, priority 1000026000+, conditions
drawn, the group's pistol in the right hand, `IsEquippedType` 11 in the left, the request variable, the sex.
- Third person: the shield 0.06–0.08 units / 0.2° off `ShieldBack` while the hand is off it; carried at least 9.0
  (male) / 10.2 (female) off the spine and legs; ramming wrist at most 65° / 83°; ends 0.01 off the idle.
- First person: the shield shows only during the hold's first and last 0.04 s (its rim at the lower left, as
  vanilla), never during the reload, and comes no closer than 21 units to the eye, behind it. The ramming hand's path
  matches the sword stow's within a few degrees; the hand reaches behind the camera (110–140° off the view) for the
  shield.
- **Unverified in game.** No Pandora rerun needed; the scripts (`ZP_FlintlockAmmoPlayerScript`,
  `ZP_PistolReloadArmScript`) were recompiled and deployed to Patch Collection. Backup of the previous live files:
  `E:/Zenderal-backups/2026-11-03-pistol-shield`.

### The shield kept on the arm (`SHIELD_STYLE = 'arm'`, 2026-11-03)

Curator: "can we try the reload but with the shield on the arm?". `tools/01` `SHIELD_STYLE` picks the shield reload:
`'back'` (the sling above, two clips a pistol by sex, on the two-pistol timeline) or `'arm'` (now built and deployed):
the one-gun reload, one clip a pistol, `Reload <group> (shield) (right hand)`, the shield staying on the arm that loads
and rams.
- **In its grip it covered the work:** the shield's handle is at its centre, so with the hand at the muzzle the pistol
  passed through it for 1.4 s (0.6 units at worst) and it rose beside the head. Sliding it up the forearm in the same
  turn was worse.
- **Strapped** (`SHIELD_STRAP`, `strap_at`): slid 18 units toward the elbow and turned 180° about the forearm, the
  hand out past the rim and the shield on the forearm's outside (searched on the plain motion: the best of 60 for gun,
  body, face and right-arm clearance), eased in over the first 0.25 s of the reload and back into the grip over the
  last 0.25 s. The way round is chosen after the solve (whichever keeps it further off the body; a 180° blend picks
  its own). The ramming hand's beats also keep the strapped shield `SHIELD_GUN_CLEAR` (4) off the gun's bore,
  `SHIELD_BODY_CLEAR` (9) off the spine and leg lines and `SHIELD_FACE_CLEAR` (14) off the face (`solve_beat`
  `avoid`).
- **Built:** 5 clips per view; the shield at least about 4 units off the gun and 3.4 off the body lines (both minima
  at the slide in or out, a frame or two past the left thigh; while loading 9–10 off the gun). Third-person renders read
  well: the shield rides the outside of the raised forearm.
- **First person takes the back sling** (curator: "back sling in 1P"). On the arm, the shield was in view from 0.4 to
  1.8 s, over much of the left and centre of the screen, within 6 units of the camera (the loading happens in view by
  design, on that arm). `SHIELD_STYLE_1P = 'back'`: `tools/01` also builds that style's third-person clips (two a
  pistol, by sex) into `SHIELD_1P_SOURCES` (in `%TEMP%`, outside the mod, rebuilt every run), and `tools/04` retargets
  its first-person shield reloads from there (`HANDS[...]['src']`), with their sexed conditions. The two views' shield
  reloads differ in length (third person 2.11 s, first person 3.4 s); each view's clip plays in its own graph.
- **Verified in game 2026-11-03** (curator: "works", both views).

### The shield arm, third person (`tools/07`, 2026-11-03)

Curator: "change the 3rd person shield + pistol animation to look more natural, normal shield idle with a 1 handed
weapon", "make sure the pistol animation in 3rd person is also the correct Loop one". With a shield the magic graph plays
Loop's right-hand clips on the whole body (`MRh_Ready_MSG` [8] `StaffRight_Idle`; the aimed cast, turns and moving casts
too), so the left arm took the pose Loop gave his free arm, hanging wide at the side. 0_master's `MRh_Shd_Blend` laid
`Shd_BlockIdle`'s winner on the hand, fingers and `Shield` only (Dynamic Block Hit's shield idle, else Goetia's
"Shield & Staff"): the shield edge-on at the hip on an arm posed for nothing.

- **Source:** Smooth Moveset's sword-and-shield idle (`Smooth Moveset - 1hm Shield` / `1hm Shield Non-Combat idle
  Loop`, `tools/01` `SHIELD_ARM_SOURCE`), the left clavicle's whole subtree (arm, twists, pauldron, hand, fingers,
  `Shield`, `AnimObjectL`, magic node) at its least swaying frame (250), held still.
- **`tools/07`** writes OAR set `Zenderal - Pistol Shield Arm` (in Patch Collection): a twin of each of Loop's four
  right-hand submods, `<name> (shield)`, 46 clips. Every clip is Loop's with that arm on every frame; the body, legs,
  gun arm, timing and annotations are his (decoded: body within 0.05 units). Conditions: Loop's own, plus
  `IsEquippedType` 11 in the left hand and not `IsBlocking`. Priority Loop's + 155 (1000013500–503): above his, below
  the reloads. Float tracks: vanilla's same-name clip's (Loop's right-hand clips carry none).
- **The hand, and blocking** (curator: "idle is fine but you forgot to add the actual block animation", then "the block
  doesn't move to protect the body"). `MRh_Shd_Blend` lays `Shd_BlockIdle`'s winner on the left hand, fingers and
  `Shield`; that hand on the sword-and-shield arm turns the shield 42–53°. The first build supplied its own
  `shd_blockidle` (the idle with the shield arm). But blocking leaves `MRh_Shield_Ready` for `Magic_Block_State`
  (0_master, on `blockStart`), which runs the whole block graph: for a right-hand staff `BlockRightHandTypeMSG` [8]
  `StaffRightBlockBlend`, the shield block (`BlockIdle_MSG` [10]) with `StaffRight_Idle` on the right hand, fingers and
  gun only, and that shield block is a clip named `shd_blockidle` too. OAR's `IsBlocking` is not up yet when it starts,
  so the twin's low idle hold won the block and the shield never came up. A second try guarded on the graph variable
  `iWantBlock` == 0 lost the idle as well: 0_master only tests it inside the magic block (on `bashExit`, `MagicBlock`
  vs `MagicBlockShieldCharge`), and it is not 0 at idle (curator's recording).
  Now the hand is taken off `MRh_Shd_Blend` instead: the Pandora patch (third person only, `tools/03` `VAR_SHIELD`)
  wraps `MRh_Shield_Ready`'s generator in a blend on `fZenPistolShieldIdle` (default 1; at 0 `Magic_BFR`, Loop's
  clips with the shield arm, owns the hand too), and `ZP_PistolReloadArmScript.SyncShield` holds it at 0 while a Loop
  pistol is in the right hand and a shield in the left (on load and every equip change). `tools/07` supplies no
  `shd_blockidle`, so the block graph plays its own: Goetia's "Shield & Staff" for a staff and a shield (shield 26
  above the pelvis and 21 ahead, like vanilla's; Dynamic Block Hit's needs a one-handed melee weapon). First person
  has no such variable and keeps its `1HM_Idle` shield arm. **Rerun Pandora.** **Verified in game 2026-11-03**
  (curator, after the Pandora rerun: idle, moving and blocking "works").
- **The reload rests on the same arm:** `Ctx.shield` now rests the whole free arm on that frame (it rested only the hand
  bones on vanilla's `Shd_BlockIdle`, the arm the clip's own), and the shield reloads' copies of Loop's aim clips get
  the arm too (`shield_arm`, `with_arm`), so a reload starts and ends on what the idle shows. The arm is set the way
  `Variant.rest` sets it: rotations and scales, the source's offset only for `Shield` (the grip), Loop's `AnimObjectL`
  kept; copying the source's bone offsets too left the thumb 2.6 units off the reload's first and last frames.
- Rebuilt 2026-11-03 (01 → 04 → 07, then 03 and 07 for the hand): every other reload clip byte-identical in both views.
- Rendered: the shield is held front-left at the waist, angled, through idle, aim and shot (before: edge-on, out at the
  hip); the idle's shield stays 17.9 units off the spine and leg lines.
- First person unchanged (its left arm with a shield is already the first-person `1HM_Idle`). The shield reload itself
  (slung on the back) is not yet confirmed in game.

## A torch in the other hand (2026-11-05)

Curator: "Torch + Pistol has the same issue the shield had where it would allow pistols to constantly fire with no
reload. First make this combo require a reload then have the Torch be put away during a reload". With a torch no reload
clip played, so the fire press on the empty gun started the Flintlock script's 2 s timer: a click, then the gun loaded
with no animation.

A torch counts as an animated reload for a right-hand gun (torches are left-hand only;
`ZP_FlintlockAmmoPlayerScript.AnimatedReload`, Papyrus `GetEquippedItemType` 11), so the gun loads only on the reload
clip's `ZenPistolLoadedR`. Mounted or under Fan the Hammer the timer still applies.

**First answer, the same day (replaced):** script only. `ZP_PistolReloadArmScript.OnDryReload` unequipped the torch into
the inventory, waited for the hand to empty, played the empty hand's reload and equipped the torch again. The graph
plays no put-away for a scripted unequip: curator, "add animation that lowers the torch to put it away rather than
just spawning and despawning the torch".

**Now: the torch goes into the belt** (`tools/01` `Ctx.torch`, `TORCH_*`). A torch reload is a melee stow on the
two-pistol timeline whose sheath is a loop on the belt: the free hand lowers the torch, pushes it down into the loop,
lets go, loads and rams, and draws it back up. The torch stays equipped and lit throughout; nothing is unequipped.
- **What the graph does with a torch** (both views' 0_master, read 2026-11-05 from Pandora's templates):
  `MRh_Shield_OR_Torch_ReadyBehavior` → `MRh_Torch_Ready` → `MRh_Torch_Blend` lays `Tor_Idle` over the magic graph.
  - Its bone weights (#1123 third person, #0800 first person, the same) against the magic graph's 1.0: clavicle and
    pauldron 0.5, upper arm and its twists 0.6, forearm and its twists 0.7, hand 0.85, `AnimObjectL` 1.
  - `Shield` (the torch's attach node: XPMSE has no torch node), the magic node and the fingers belong to the torch
    alone.
  - No root grip override: `DualWieldShieldBoneRootMSG` (on `iLeftHandType`) has the plain graph in slot 11.
  - `tools/03` `torch_release` wraps `MRh_Torch_Blend` in a parametric blend on `fZenPistolLeftStow`, as the shield's
    (nodes `$101`–`$104` third person, `$105`–`$108` first person). **Rerun Pandora.**
- **OAR numbers a torch 18** in `IsEquippedType` (UNDERDOG - Animations' torch module: left hand, 18). Submods
  `Reload <group> (torch) (right hand)`, priority 1000027000+, and `Reload 1P <group> (torch) (right hand)`.
- **The free arm starts and ends on what the blend shows:** Loop's right-hand idle (frame 0) under vanilla's
  `tor_idle` at its least swaying frame, by the normalised weights (`TORCH_SHARE`); first person the same from its
  own clips (`tools/04` `share`). UNDERDOG's torch idles and EVG Animation Variance swap in variants of `tor_idle`. The
  arm script's six-step fade covers the difference.
- **Between letting go and taking the torch again, the arm rests on the one-gun reload's** (`relaxed`, as for two
  pistols). On the torch's blend the shoulder sat raised toward `tor_idle`, the reload took a second-best load pose,
  and the rod missed the bore by 0.57.
- **The grip never reverses** (the flame stays up). The torch runs along +Y from its grip (`torch.nif`: handle to
  −10, flame to +42).
- **The place** (`torch_place`): a loop holding the handle 4 below the grip. Measured over the whole clip by
  `torch_clearance` on the first pistol group:

  | Place (out / back / up, tilt back / out) | Off the spine and leg lines | Off the working arm while stowed |
  |---|---|---|
  | 10 / 9 / 0, 15° / 0° (the first search's pick, nearly upright) | 8.6 | 0.4 (forearm through it, on the way to the pouch) |
  | 12 / 6 / 0, 45° / 10° | 5.2 (the handle's foot at the thigh) | 6.4 |
  | 16 / 9 / 0, 45° / 15° | 9.8 | 9.1 |
  | **14 / 12 / 0, 35° / 15° (chosen)** | **10.8** | **9.2** |

  The grid is now that one place, still run as a search, so a changed skeleton or clip fails the build (clearance,
  reach, and `TORCH_ARM_CLEAR` 6 / `TORCH_CLEAR` in `main`) instead of hanging the torch in the body. It hangs from the
  pelvis, which Loop's stance turns about 30° from the shoulders, so seen square to the shoulders it also leans out.
- **The script** (`ZP_PistolReloadArmScript.HandleReload`): a torch takes `StowReload`, as a shield does. It fades
  `fZenPistolLeftStow` to 0, hands the arm back on the clip's `ZenPistolArmBack`, and falls back to `STOW_RESET_AFTER`.
  The unequip code (`PutTorchAway`, `TakeTorchBack`, `torchOut`, `TORCH_*`) is gone.
- `tools/01` and `tools/04` take `--only=<item>` (rebuild one other-hand item's submods, leave the rest) and
  `--out=<mod folder>` (a scratch build) since this change.
- **Built 2026-11-05** (`--only=torch` into a scratch folder, then copied into Patch Collection with the regenerated
  Pandora patch and both scripts; backup of the previous live patch and scripts: `E:/Zenderal-backups/2026-11-05-torch-belt`):
  - Third person, all five groups: the torch 0.08 units / 0.2° off its loop while the hand is off it, at least 10.8 off
    the spine and leg lines, 9.2 off the working arm, no misses, ends 0.01 off the idle.
  - First person: the torch rests upper left (the game's hold) and is 90–112° to the left and 31° below the view while
    it is in the belt.
- **Unverified in game.**

## A spell in the other hand (2026-11-07)

A player on the list's Discord: "No reload animation when holding a pistol and spell in the other hand … the gun still
reloads there's just no animation". No clip matched a spell hand, so the fire press on the empty gun started the
Flintlock script's 2 s timer. Now a spell counts as an animated reload for either hand
(`ZP_FlintlockAmmoPlayerScript.AnimatedReload`, Papyrus `GetEquippedItemType` 9), and the spell hand loads and rams.

- **What the graph does with a spell** (both views' magicbehavior, read 2026-11-07 from Pandora's templates):
  - `LeftHandMagicCast_MSG` (on `iLeftHandType`) sends a left spell (9) to `RightHandMagicCast_MSG`, whose [8] (a
    right staff) is `RHStaff_And_MLh_Blend`. It sends a left staff (8) to `LHStaff_RHMagicCast_MSG`, whose [9] (a right
    spell) is `MRh_And_LHStaff_Blend`.
  - Both are `CastBlendDamped` blends shaped like the two-staff `DualStaff_Blend` (−1 / 0 / +1: one hand's graph
    favoured, `Equal_Magic_Blend`, the other's). At rest, `Equal_Magic_Blend` gives the spell hand's graph that whole
    arm and half the spine.
  - 0_master adds nothing for a spell hand: its root staff switch is off while the gun casts, as for the other reloads.
- **The Pandora patch** (`tools/03` `spell_wrappers`) wraps both blends on `fZenPistolDualReload`, as the two-pistol
  wrapper does (nodes `$111`–`$120` third person, `$121`–`$130` first person; slot 9 shares the two-pistol edit of
  `LHStaff_RHMagicCast_MSG`, `dual_wrapper(also=)`). `ZP_PistolReloadArmScript.SpellReload` fades it to the gun's side
  over six sets, so the gun's clip owns the body, and back `SPELL_RESET_AFTER` (2.2 s) after the hand-over.
  **Rerun Pandora.**
- **Conditions:** OAR's `IsEquippedType` numbers spells by school (12–16, scrolls 17: the list's DAR spell idles). So
  the submods test the graph's own `iLeftHandType` / `iRightHandType` == 9 (`CompareValues`, Int), the value
  `LeftHandMagicCast_MSG` routes on. That catches every spell, whatever its school. Third person `Reload <group> (spell)[ (right hand)]`,
  priority 1000028000+ / 1000029000+.
- **The clip** (`tools/01` `Ctx.spell`) is the one-gun reload, with the free arm resting, whole, on the spell hand's idle:
  - third person, left spell: Goetia Magic Spell Casting's loose `mlh_idle`. No OAR or DAR replacer applies with a staff
    in the other hand: Smooth Combat's want a right melee type or keyword, and Dynamic Random Spell Idle and Smooth
    Magic Casting are disabled.
  - third person, right spell: Goetia Enchanted Staves' "Staves blend override" `mrh_idle` (OAR 68360: drawn, a staff in
    either hand).
  - **First build failed:** on that rest (the spell idle holds the clavicle and upper arm raised in front) the ramming
    wrist rolled 112° between the pouch and the muzzle on every load pose. The spike was at solve time only;
    `deflick` brought the written clip to 50°, but the gate rejects it.
  - So the free arm relaxes onto the one-gun reload's rest between the start and the pouch, and back between the
    stowed rod and the end (`relaxed`, beats `release` = the start, `regrip` = the end). Built: ramming wrist 51–56° bend,
    80–90° roll.
  - The clip then holds the spell idle `SPELL_HOLD` (0.5 s): 2.60 s in all. After it ends, the gun's graph shows Loop's
    idle, whose free arm is not the spell's, so the script hands the body back inside the hold.
- **First person** (`tools/04`): SIGMA - Magic animations replaces `mlh_idle` / `mrh_idle` per school (`Mag<school>L/R`,
  conditioned on that hand's school only). The five hold the hand up to 10 units and 70° apart (measured), so each school
  gets its own submod from the same third-person clip:
  - `Reload 1P <group> (spell, <school>)[ (right hand)]`, resting on that school's idle at its least-swaying frame;
  - SIGMA's own `IsEquippedType` added to the conditions, priority +100 to +500;
  - a generic `(spell)` one on vanilla's idle for spells of no school.
  - The left pistol's spell hand falls 0.77 short at the hip pouch, 81–111° under the view (allowed, as for the
    sheathe variants: `STOW_SHORT`).
- **Built 2026-11-07** (`--only=spell` into scratch, copied into Patch Collection with the regenerated Pandora patch and
  both scripts; backup `E:/Zenderal-backups/2026-11-07-pistol-spell`): 10 third-person and 60 first-person submods, every
  end within 0.03 of its idle. The spell's own hand art (fire, frost…) stays on the hand while it reloads. Casting the
  spell mid-reload isn't handled: the clip holds the body until the hand-back. **Unverified in game.**

## First-person aiming (`tools/05`, 2026-11-02)

Curator: "first person aiming animations, nothing crazy just arms extended" (a screenshot of two pistols held out low,
barrels on the crosshair); third person already aims with Loop's clips. First person plays vanilla's staff clips for
the pistols. tools/05 writes an OAR mod of its own inside the MO2 mod (`Zenderal - Pistol Aim 1P`, so tools/04's
rebuild leaves it alone), one submod per pistol group and hand: `Aim 1P <group>[ (right hand)]`, drawn with one of
the group's pistols in that hand, priority 1000010000+ (below the reload's, which win when a reload is asked for).

- **What the graph plays** (read from the first-person magic graph; every aimed-cast transition is a cut). With
  `ChargeTime` 0 the engine sends `M?h_SpellAimedStart` and `M?h_SpellReady_event` in the same frame (traced). The
  left hand goes PreCharge → PreReady (`stfmagic_preready`, 0.333 s) → ReadyLoop. The right hand has no PreReady:
  PreCharge → ReadyState (`stfmagicright_readyloop`) at once. So the left's raise is PreReady's (0.25 s), and the
  right's ready loop opens with the raise and holds the aim for `READY_HOLD` (30 s; it loops after that).
  Precharge and charge loop raise and hold too. Every clip keeps vanilla's length (the triggers sit at its times) and
  float tracks, and starts with `AnimObjectUnequip`.
- **The pose.** The pistol hand goes on `GRIP` (13, 35.5, −9) in the first-person camera's frame (the left mirrored).
  35.5 forward is about full reach; 38 fell 1.2–1.3 short. The gun turns so its bore points `CONVERGE` (1000) down
  the view axis, upright: the mesh's up is away from the vertex farthest from the bore line, the butt (the centroid
  pointed into the grip on pistool03). The arm is solved with tools/10's `Retarget.solve_arm`, the elbow toward
  `ELBOW`. Every other bone is vanilla's first-person idle (frame 0).
- **The grip is Loop's.** Vanilla's first-person staff idle holds the gun by its back end like a staff, the wrist over
  its top (in the gun mesh at (−5.4, −4.9)). Loop's third-person ready loop has the wrist behind the butt
  ((0.3, −7.1)) with the hand along the barrel. The gun node's track takes Loop's ready-loop local during the aim, so
  the raise turns the gun into a pistol grip and the release turns it back.
- **The shot** (`stfmagic_release` / `stfmagicright_release`, 0.667 s): it holds the aim, kicks at 0.334 s (the
  bullet: the release clip generator's trigger) by `KICK_DEG` 12° up about the hand and `KICK_BACK` 1.5 back, settles
  over 0.22 s, and lowers into the idle over 0.45–0.667 s (the release ends on `M?h_Equipped`, a cut to the idle).
- **The shot leaves the muzzle** (curator 2026-11-02, first test: "pose is great but the bullets don't come from the
  barrels"). A first-person shot launches from the hand's `NPC L/R MagicNode` (ZenSpellAimTrace: launch node `NPC L
  MagicNode [LMag]`, at (−14.7, 101.7, 26) in the camera frame). Vanilla's staff idle keeps that node where a staff's
  tip would be, (−50.5, −9.3, 54.7) in the hand, and the aim clips had copied it. The aim now puts it on the gun's
  muzzle (Loop's grip @ the muzzle point; 0.00 apart in the aim and at the bullet, every group, both hands). Hit
  Where You Aim aims from there at the crosshair.
- Checked by decoding: raise clips start on the idle, the shot ends on it, hands on the aim (miss 0.000), float
  tracks 4–7 present. `--preview <png>` draws both hands' aim as the camera sees it (85°). Pose liked in game
  (curator 2026-11-02); the muzzle launch is unverified in game.

Open:
- Dual wielding works in both views (verified 2026-11-02). A "second" clip once reloaded the left gun after the
  right when both were fired at once (`SECOND_SHIFT` 3.3, OAR on `IsCastingRight`, the arm script's `SecondReload`).
  It was retired the same day, with reloads on demand (below): each press asks for one reload, and a press on one gun
  is ignored while the other pistol fires or reloads. `Variant`'s `shift` and `SECOND_SETTLE` stay in `tools/01`.
- **Load by animation** (2026-11-02, curator: a dagger attack cancelled the reload, and the timer loaded the gun
  anyway): every reload clip carries `ZenPistolLoadedL` (`ZenPistolLoadedR` on right-hand clips, renamed in
  `unmirror`) at the `withdrawn` beat, when the ball is rammed home. `tools/03` lists both events in magicbehavior and
  0_master, in both views. The Flintlock script loads the gun on that event instead of its 2 s timer (see
  [`FlintlockOverhaul`](FlintlockOverhaul.md)).
- **Reload on fire** (2026-11-02): pressing fire on an empty gun clicks and plays the reload. The Flintlock script sends
  `ZP_PistolDryReload`, and `ZP_PistolReloadArmScript.OnDryReload` starts a cast the way the engine does:
  - **The engine never sends the cast events by name** (none of `BeginCastLeft`, `MLh_SpellAimedStart`,
    `MLh_SpellRelease_Event` is a string in `SkyrimSE.exe`). A real cast sets the graph variable `bWantCastLeft`
    (`SkyrimSE.exe+6AECA0`, called once at cast start and once at cast end, not per frame), which the magic graph's
    `BeginCast_OnFalseToTrueMod` turns into `BeginCastLeft` (`MagicRootBehavior`: `MagicReadyState` →
    `CastingState`). In the same frame the action system plays Skyrim.esm's idle `CastLeftFireForgetAimed 013467`, whose
    event is `MLh_SpellAimedStart`. Later idles send `MLh_SpellReady_event` and `MLH_SpellRelease_event`.
  - Sending `BeginCastLeft` (or `MLh_SpellAimedStart` alone) by event failed: `CastingState` is entered, but nothing in
    it is a cast sub-state yet, so `NotCasting` (an inverted `BSIsActiveModifier` on every cast sub-state) reads true,
    `CastStop_EventOnFalseToTrueMod` sends `CastStop`, and the graph is back in `MagicReadyState` within a frame (traced,
    ZenBoneTrace 1.5/1.6).
  - So: `SetAnimationVariableBool("bWantCastLeft", true)` and `MLh_SpellAimedStart` back to back, then
    `MLh_SpellRelease_Event` with no wait (a 0.15 s wait showed the precharge, the gun raised to aim), then
    `bWantCastLeft` back to false (left true, the next real cast has no false → true edge
    and no `BeginCastLeft`). Right hand: `bWantCastRight` / `MRh_`.
  - The release clip's `MLh_SpellFire_Event` (0.334 s) finds the gun at 0 charge: **no projectile** (ZenSpellAimTrace:
    launches only on real shots), but SKSE's spell-fire action still comes. Both scripts' `OnActorAction` take it like a
    shot: the arm hand-over runs at the shot's moment (`OnDryReload` no longer calls `HandleReload` itself), and the
    Flintlock marks the gun pending and animated, so the clip's `ZenPistolLoadedL` loads it.

  Verified in game 2026-11-02 in first person (Improved Camera, camera state 0, read from ZenSpellAimTrace), pistol
  left + dagger right, over two runs. Requests each played the whole reload (ball, rod, `ZenPistolLoadedL` at 2.2 s),
  with no bullet. With the timer removed, a request refused mid-attack, or a reload cut 0.04 s before
  `ZenPistolLoadedL`, left the gun empty until the next press played a full reload. Third person not yet tested.
- **Reload on demand** (2026-11-02, curator: "it does not reload until I press to fire it again", so the other hand is
  free after a shot). The reload clips replace the shot's own release clip, so until now every shot also played the
  reload. Now:
  - **A shot plays Loop's shot alone.** Every reload submod (all 140 in both views, `tools/01` `requested()`, copied
    by `tools/04`) also requires the hand's request variable at 1 as the clip starts: `fZenPistolReloadL` /
    `fZenPistolReloadR`, `CompareValues` Float. They are REAL variables in both views' `0_master` (`tools/03`
    `VAR_REQ`, default 0; **rerun Pandora**). A shot leaves them 0, so OAR falls back to Loop's clip, as it does for
    Hair Trigger.
  - **Pressing fire on the empty gun asks for the reload.** `OnDryReload` sets the hand's variable to 1 before the
    cast, and back to 0 `REQUEST_HOLD` (0.4 s) after the release, once the clip has started. The arm hand-over
    (`HandleReload`) runs `ARMS_AFTER` (0.05 s) after the release (`OnUpdate`), only if that hand's cast is on, and
    hands back early when the reload is cut short (`HoldReload` polls `IsCasting<side>`). Its times count from there:
    `RESET_AFTER` 1.8, `DUAL_RESET_AFTER`/`DUAL_LOCK` 2.95. A shot's spell-fire is no longer used; the first builds'
    registration is dropped in `Setup`.
  - **The right hand needs the ready event.** `MRh_AimedFireAndForgetBehavior` takes `MRh_SpellRelease_Event` only
    from `MRh_AimedReadyState`, reached by the wildcard `MRh_SpellReady_Event`, which the engine sends once the cast is
    charged. The left machine's release is itself a wildcard. Without it the right gun's request ended in its charge
    pose with no reload (traced: `IN MRh_SpellRelease_Event (not accepted)`), so `OnDryReload` sends it first.
  - **One reload at a time** (Flintlock script): a press is ignored while the other pistol casts, firing or
    reloading. Press again after.
  - **The free arm's fade** (2026-11-02, curator: "jittering with the right hand, more with the knife"): the stow
    hand-overs faded the arm in four `SetAnimationVariableFloat` sets 0.03 s apart. In game each took ~4 frames
    (traced, ZenBoneTrace 1.6.1), and with the clip starting from the hold its hand had already moved on, so the first-
    person hand stepped 12–15 units every 4 frames (0.36–0.56 s). The decoded clips are smooth. Now `HandleReload`
    runs right after the release, in `OnDryReload` itself (the `bWantCast`/request resets moved to `OnUpdate`), and
    the fades are `FADE_STEPS` (6) sets with no wait between them, at even shares of the arm (`ArmWeight`:
    x = 0.01 (1 − s) / s against the epsilon). Unverified in game.
  - **Straight to the reload** (curator: "there's an animation like we are about to fire again"): the clips start
    from the hold (`TRIM`, above), and first person starts from vanilla's first-person `staff_idle` (frame 0, free arm
    at rest), blended into the retargeted reload over `BLEND_IN` (0.2 s) instead of vanilla's shot.

  Rebuilt 2026-11-02 (`tools/01` → `04` → `02`). Unverified in game.
- Melee: attacking with the melee hand during a reload is not blocked. Shields: built 2026-11-03 (below); a block
  during the reload should cut it short like an attack (untested).
- The first-person free arm's rest pose (SIGMA's `h2h_idle`) is a reading of the graph, not a trace.
- ~~A Hair Trigger version (retimed); a reload sound.~~ Both done 2026-11-02 (below, and Loading sounds); the Hair
  Trigger version was undone the same day when the talent lost its faster reload.

## Dodging in place with a torch, a shield or a melee weapon (2026-11-07)

Player report (GreaseLord, 2026-11-06), confirmed by the curator: with a pistol and a torch, a dodge plays its
animation but goes nowhere.

**Suspected cause (not proven):** every stow wrapper in both views' `0_master` was a parametric blend with flags 24
(| 8, children at weight 0 keep running). Its child 0 (`Magic_BFR` / `1HM_MagicBFR`, the magic graph) is also inside its
child 1 (`MRh_Torch_Blend`, `MRh_Shd_Blend`, the melee bone switch). So outside a reload the magic graph, where TK
Dodge's dodge and its root motion play, ran in two places at once.

**Change:** `tools/03` `STOW_FLAGS` = 16 (parametric only: a child at weight 0 is not run). It applies to the wrappers
`ZenPistol_MRh_1HM_Idle_BoneSwitch_3rdP_Stow` / `_1stP_Stow`, `ZenPistol_MRh_Shd_Stow`, `ZenPistol_MRh_Shd_Pistol`
(third person) and `ZenPistol_MRh_Torch_Stow`: 5 nodes in `0_master.xml`, 4 in `firstperson~0_master.xml`. The
generated files were edited to match without a template rerun (asserted counts); repo and Patch Collection are
identical. `DW_Shield_Stow` and the root staff releases were already 16.

The magicbehavior wrappers (`ZenPistol_DualReload_Blend`, `ZenPistol_SpellReload_Blend_*`) keep 24. The report is about
torch + pistol only; two pistols have the same shared-child shape and are the next suspect if they dodge in place.

**Rerun Pandora**, then dodge with torch + pistol, shield + pistol and melee + pistol. Also check that a reload still
stows and takes back the torch, shield and melee weapon: during the fade both children run, as before. Unverified in
game. Backup of the previous live patch files: `E:/Zenderal-backups/2026-11-07-pistol-stow-flags`.

## Enemies reload too (2026-11-11)

Player report relayed by the curator (with the musket one, see [`FlintlockOverhaul`](FlintlockOverhaul.md), *NPCs keep
the whole shot*): "enemies need the same reloads or it is unbalanced". Since reload on demand (2026-11-02) every reload
submod requires `fZenPistolReloadL/R` = 1, which only the player's arm script sets, so an enemy's shot played Loop's
shot alone and nothing ever reloaded it.

**What an enemy's pistol actually did (traced 2026-11-11, two Marauders: pistol left, mace / axe right):** an NPC's
staff **spends charge** like the player's (2 → 1 at the shot, cost 1), nothing refills it, and **at 1 the AI treats the
pistol as empty**: it puts it away 0.8–2.4 s after the shot, takes it out again every ~5 s and puts it away again,
never firing. So pistol enemies fired once per fight ("they're just standing there with their pistols in hand") ever
since the Flintlock NPC rebuild; the missing reload was the smaller problem.

**Now (`ZP_PistolReloadArmNPCEffect`, ability `0x810` / effect `0x80F`, `tools/02`; SPID gives it to every
`ActorTypeNPC`, active while a staff is held): the player's mechanism on the NPC.**
- **Charge states** (the Flintlock pistols hold 2, a shot costs 1): loaded = full; **empty = 1**, set at every
  `M?h_SpellFire_Event` (a real shot leaves 1 anyway). The AI fires only a full pistol; at 1 it puts the pistol away
  but takes it out every ~5 s and holds it ~5 s (first test), longer than any reload. **At 0 it never took it out
  again** (fourth test, the first version of this, which emptied to 0: the reload started, the AI put the gun away 2 s
  into it, and that was the last of it). The reload's own cast runs at **0.5**, under the cost, so it fires no bullet,
  and goes back to 1 at its spell-fire.
- Every 0.25 s, an NPC holding an empty pistol drawn, not casting, attacking (`IsAttacking`) or staggered gets the
  reload cast exactly as `ZP_PistolReloadArmScript.OnDryReload` starts it: the hand's request variable at 1,
  `bWantCast<side>`, `M?h_SpellAimedStart` (+ `MRh_SpellReady_Event`), `M?h_SpellRelease_Event`; at 0.5 charge it fires
  nothing. The free side is handed over as the player script does (`HandleReload`, its times); `bWantCast` and the
  request go back from the 0.25 s poll.
- **Which clip (`tools/08`):** the player's submods want the request variable at 1, and **that condition never held
  for an enemy** (fifth test: each reload cast ended after ~0.9 s, Loop's plain shot, and the next was asked for at
  once; never a load), although the script sets the variable and the same submods gated on "not the player" alone had
  played for those same Marauders (the twins below). Cause not found. So each of the 90 third-person reload submods
  gets a twin `<name>, NPC`: the same clips, priority + 500, the request replaced by `NOT_PLAYER` and that hand's item
  charge under 0.75 (1.5 until the eleventh test) (OAR `CompareValues` on actor value `LeftItemCharge` 82 / `RightItemCharge` 64, `"Value"`;
  CommonLib's enum, whose Health 24 / Stamina 26 match the list's OAR configs). A loaded pistol (2) shoots Loop's shot;
  the reload cast at 0.5 gets the reload.
- **Starting the cast (sixth test):** most kicks were refused (no cast) and the one that started was cut by a mace
  swing a second in. The cast begins on `bWantCast<side>`'s false → true edge, and an AI holding an empty staff
  apparently keeps it true, so the kick now sets it false, waits a frame (`EDGE_WAIT` 0.05 s), then true + the events,
  and looks for the cast 0.1 s later (again at 0.5 s before giving the gun back its 1: a late start must still find
  0.5 at its spell-fire, or it would fire a real bullet). The trace logs what `bWantCast` was before each kick.
  **Seventh test: every kick refused, and `bWantCast` was already false each time**, so the edge was not the cause.
  Kicks started 3 times in the fifth test, once in the sixth, never in the seventh.
- **Why (traced, [`ZenPistolNPCTrace`](ZenPistolNPCTrace.md), eighth test):** the NPC's graph takes the `bWantCast`
  edge on its own update, 0.1–0.2 s after Papyrus sent the events. So `M?h_SpellAimedStart` and the release reached it
  before `BeginCastLeft`, were refused, and the graph left its casting state again (`CastStop`). The one reload that
  played that test (21:23:58: ball, rod, both sounds, `ZenPistolLoadedL`, loaded) had its `M?h_SpellAimedStart` land in
  the same millisecond as `BeginCastLeft`. **Fix: [`MusketHandling`](MusketHandling.md) 1.4.0, section 4**, answers an
  NPC's `BeginCast<side>` with the aimed cast and its release when the request variable is set; the script holds
  `bWantCast` (0.8 s) and the request (1.0 s) until the graph has taken them, and hands the arms over the moment the cast
  shows (polled every 0.05 s, up to 0.8 s).
- **Ninth test (1.4.0):** every reload asked for started (no refusals; `ZenMusketHandling.log`: each `BeginCastLeft`
  answered, the events taken), and reloads ran to `ZenPistolLoaded` and loaded the gun (both Marauders, then a shot a
  second later). Most were still cut 1.5–3 s in by the AI putting the pistol away: at 1 charge it counts as empty to the
  AI (the trace showed nothing else: no swing, no stagger). **Now the pistol counts as loaded while its reload plays**:
  0.36 s after the reload cast's spell-fire (past its re-cast window 0.337–0.667 s), if the cast is still on, the gun is
  set to full charge. The release state holds the next shot until the clip ends; a reload cut short (hit, stagger) after
  that point leaves a loaded gun, about a second early.
- **Tenth test:** whole enemy cycles in the log, shot → reload → "counts as loaded" → the clip's load → shot (one
  Marauder 7–11 s, the other 12–15 and 22–26 s). Two faults: (1) a free shot. Papyrus ran one reload's
  `ZenPistolLoaded` handler after the next shot (shot 31 s, "loaded" 32 s, another shot 33 s with no reload): handlers
  interleave whenever a native call yields. Now each hand counts its shots as the very first, pure-script step of
  the shot's handler; the reload remembers the count it began at, and a load (the clip's event, or the "counts as
  loaded" step) applies only if no shot has come since, re-checked after writing. The reload's own cast is told from a
  real shot by a flag the kick sets. (2) Charge written to the actor value does not survive putting the pistol away
  (loaded at 15 s, put away 16 s, drawn at 21 s and reloaded again): SKSE has no working `SetItemCharge` ("use the
  ItemCharge actor values"), so an enemy that holsters a loaded gun reloads it once more when it draws it. Left as is
  (visual only).
- **Eleventh test:** shot → reload → shot for both Marauders (11, 18, 24 s), and one real shot fired in the middle of a
  reload (27 s). Traced: ZenMusketHandling answered the cast start correctly, but the script's own leftover
  `MLh_SpellAimedStart` came in just after and restarted the aimed cast, throwing the reload away; the graph then raised a
  second `BeginCastLeft` (bWantCast and the request still held) and its answer cast at 1 charge, which pays for a bullet,
  while the 1.5 gate played the reload clip over it. Fixed three ways: the script sends no cast events of its own any
  more and lets go of `bWantCast` and the request as soon as the cast shows; ZenMusketHandling 1.4.1 clears the request
  as it answers (once per reload); `tools/08`'s gate is charge under 0.75, so only the 0.5 reload cast plays the reload.
- **Twelfth test (log): correct.** Every shot followed a reload (Marauder 1: shot 53 s, reload, shot 06 s; Marauder 2: shot
  57 s, reload 06–09 s, shot 27 s), no shot during a reload, five cast starts answered once each, all taken; one kick
  refused with `bWantCast` already true, retried at once. A pistol loaded and then holstered was reloaded again when
  drawn (the charge limit above). Curator: looked right; `TRACE` turned off, the trace DLL removed from `overwrite`.
  Committed 2026-11-11.
- **2026-11-12, "why are enemies no longer pistol reloading?"** The Marauders reloaded; this was a bandit with a
  pistol and a **dagger**. Its reloads all started and played (ball, rod, both sounds: ZenPistolNPCTrace), and its AI
  swung the dagger ~1.6 s into each one (`attackStart`), which ended it; only the 4 s fallback loaded its gun.
  `ZenMusketHandling` 1.5.0 refuses an enemy's attack/bash/block events while a reload it answered is still playing.
  First 1.5.0 test too short to tell: the one kick came 0.1 s after the bandit (a sword this time) began a swing of its
  own, when the graph's cast start is off (refused), the held flags kept the next kick off ~1.8 s and the 4 s fallback
  loaded first. So a refused kick now lets go of `bWantCast` and the request at once, and `FALLBACK_LOAD` is 8 s.
  Both traces back on for the check. Unverified in game.
- **Seventh test, the fallback:** a Marauder fired at :18, :32 and :38, each time loaded by the fallback after holding
  the empty gun 4 s: about one shot per 6 s (the player's fastest is ~3–4 s), no rapid fire, never stuck. Balanced, but
  with no reload animation on these pistol-and-mace enemies.
- **Fallback (`FALLBACK_LOAD` 4 s):** an NPC that has held its empty pistol drawn that long without a reload loading
  it gets it loaded with no animation. Melee swings and weapon swaps cut most reloads of a pistol-and-mace enemy short;
  this keeps it from being stuck with an empty gun, and it still cannot fire sooner than about one reload.
- The clip's `ZenPistolLoadedL/R` (ball rammed home) fills the pistol to its full charge (`WornObject.GetItemMaxCharge`:
  at 1 of 2 the AI will not fire it). A reload cut short leaves it empty, and the next time the NPC holds it drawn and
  free the reload starts again; a pistol below 1 at effect start (the first version's 0) is set to 1.
- No clips of its own and no first-person part: the twins copy the player's third-person clips byte for byte.

**Tried first and dropped the same day: shot clips with the reload in them** (as the musket's NPCs have). Every
third-person submod got a `<name>, NPC` twin (Loop's shot, 0.21 s back to the hold, the reload; built and checked
offline), and the ability refilled the gun. In game: refilled at the shot, the AI cast again inside the release
state's re-cast window (`MLh_WinStart`–`WinEnd` 0.337–0.667 s, absolute times in the graph, read from the Pandora
output with `hkxconv`) and the new cast left the reload clip; refilled after the window, a melee swing or weapon swap
still ended the clip early and the full gun fired again ~3 s after the last shot. A shot clip cannot hold an AI that
chooses when to swing, swap and fire; a reload gated by an empty gun can. The shot-clip twin code is not in `tools/01`
any more (the deployed OAR set was put back from the backup, identical to a rebuild; `tools/08`'s twins are the
player's reload clips, not shot clips).

Backup of the pre-enemy OAR set, plugin and script: `E:/Zenderal-backups/2026-11-11-pistol-reload-pre-npc`. The plugin
(`tools/02`) round-trips through Spriggit with the effect and ability as written. `TRACE` (Papyrus log,
`[ZP PistolReload NPC]`) is off since the twelfth test (set `TRACE` in the script to turn it back on).
