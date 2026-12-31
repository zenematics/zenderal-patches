Scriptname ZNC_ZenScript extends Actor
{Zenderal - Necromancers: Zen, First of the Unsent (tools/zen.py; curator 2026-12-04/05). Four stages, each ended in
 his circle with a full heal: he vanishes and rises out of the ground in black magic (Shift). 1 sword and shield, 70%
 spell absorb, dashes; 2 he levitates (Nocturnal's hover) up to where Malphas' statue points, casts nothing and cannot
 be hurt while the dead and a Second of the Unsent come, each Second warded but for WARD_WINDOW s after the player
 touches the one dark mote among eight over the fire bowls (each Second slain takes a quarter of his Health; the fourth
 ends the stage); 3 the blade with two Echoes and Retribution's light storms round his target; 4 all of it: three
 Echoes, the dead rising fast, never more than TOTAL_CAP of his own at once. Never paralysed, grabbed, disarmed or
 slowed past SPEED_FLOOR. Doc: Necromancers.md.}

String Property PLUGIN = "Zenderal - Necromancers.esp" AutoReadOnly
String Property SWORD_PLUGIN = "Zenderal - Relentless Sword.esp" AutoReadOnly
String Property HIEROPHANT = "Ghostlight.esl" AutoReadOnly
Int Property ID_ECHO = 0xE11 AutoReadOnly
Int Property ID_STYLE0 = 0xE13 AutoReadOnly
Int Property ID_RUSH_SPEL = 0xE1A AutoReadOnly
Int Property ID_SHADER = 0xE1B AutoReadOnly
Int Property ID_SUMMONS = 0xE1C AutoReadOnly
Int Property ID_SAYGATE = 0xE1D AutoReadOnly
Int Property ID_DEFEATED = 0xE1E AutoReadOnly
Int Property ID_ECHO_BLADE = 0xE21 AutoReadOnly
Int Property ID_HUB_LINK = 0xE22 AutoReadOnly
Int Property ID_RITES = 0xE87 AutoReadOnly
Int Property ID_TOPIC0 = 0xE28 AutoReadOnly
Int Property ID_BARK_READY = 0xE24 AutoReadOnly      ; GLOB: 1 = a combat line (attack, power, hit) may be said
Int Property ID_BARK_LAST = 0xE25 AutoReadOnly       ; GLOB: the last one said (its INFO's Line), never said twice running
Int Property ID_FIRST0 = 0xEA0 AutoReadOnly          ; ARMO ZNC_FirstPlate, + 1 gauntlets, + 2 greaves, + 3 crown: the
                                                     ; Set of the First (zen.py FIRST_SET, in ZEN_OUTFIT order)
Int Property ID_OLD_PLATE = 0x82C AutoReadOnly       ; what a save from before 19:18 has him wear (zen.py ZEN_OUTFIT):
Int Property ID_OLD_GAUNTLETS = 0x830 AutoReadOnly   ; the Wardens' plate, gauntlets and greaves and the Seconds' crown
Int Property ID_OLD_GREAVES = 0x831 AutoReadOnly
Int Property ID_OLD_CROWN = 0x834 AutoReadOnly
Int Property ID_SWORD = 0x82A AutoReadOnly
Int Property ID_SHIELD = 0x833 AutoReadOnly          ; ZNC_DKShield, the Warden's Shield: stage 1
Int Property ID_SECOND0 = 0x934 AutoReadOnly         ; ZNC_LordT4_1 (+ 1 = ZNC_LordT4_2): the Seconds of stage 2
Int Property ID_RETRIBUTION = 0x86B AutoReadOnly     ; Ghostlight: its rune leaves _BL_OppressiveBarrierHazard 000842
Int Property ID_MUSIC0 = 0xE70 AutoReadOnly          ; ZNC_ZenMusic1-4 (+ stage - 1), ZNC_ZenMusicFinale (+ 4): zen.py MUSIC
Int Property MUSIC_FINALE = 5 AutoReadOnly
; stage 2's motes and the Seconds' ward (zen.py motes(); curator 2026-12-05)
Int Property ID_MOTE_WHITE = 0xE90 AutoReadOnly       ; MSTT ZNC_MoteOfLight
Int Property ID_MOTE_BLACK = 0xE91 AutoReadOnly       ; MSTT ZNC_MoteOfNight
Int Property ID_MOTE_WHITE_LIGHT = 0xE92 AutoReadOnly
Int Property ID_MOTE_BLACK_LIGHT = 0xE93 AutoReadOnly
Int Property ID_WARD_MGEF = 0xE94 AutoReadOnly        ; its art set here (SetWardArt): Ghostlight's swords
Int Property ID_WARD_SPEL = 0xE95 AutoReadOnly
Int Property ID_NIGHT_SPEL = 0xE97 AutoReadOnly       ; the player's buff
Int Property ID_SWORDS_ART = 0x85A AutoReadOnly       ; Ghostlight _BL_BladesCloakFanInFX: Penance Aura's swords
Int Property ID_NIGHT_ACTI = 0xE98 AutoReadOnly       ; ACTI ZNC_MoteOfNightTouch: the mote of night, touched with the
                                                      ; activate key (ZNC_NightMoteScript -> MoteTouched; 2026-12-06)
Int Property MOTES = 8 AutoReadOnly
Float Property MOTE_HEIGHT = 100.0 AutoReadOnly       ; over its fire bowl's origin (bowl top +34, candles to +60)
Float Property WARD_WINDOW = 10.0 AutoReadOnly        ; curator 2026-12-06: the Second open this long, then warded again
Float Property MOTE_MOVE_EVERY = 10.0 AutoReadOnly    ; and the mote of night to another bowl this often while it is
Float Property MOTE_WHITE_SCALE = 1.5 AutoReadOnly
Float Property MOTE_BLACK_SCALE = 1.5 AutoReadOnly    ; the white motes' own mesh made a black sun (tools/10)
; the shift: vanish, black magic round his circle, rise out of the ground (Shift)
Int Property ID_INK = 0x0F4575 AutoReadOnly           ; ShadowmereTransFXS: inky smoke over him
Int Property ID_DARK_BURST = 0x0EBB73 AutoReadOnly    ; FXDragonPriestSmallExplosion (no damage, no screen effect)
Int Property ID_TENDRILS = 0x0EBEB5 AutoReadOnly      ; FXNecroTendrilRing
Int Property ID_CROSS_BURST = 0x84A AutoReadOnly      ; Ghostlight's _BL_ExpFlare: Arcane Cross's explosion (his death)
Float Property DEATH_GATHER = 1.5 AutoReadOnly         ; in the air, the black gathers on him this long before the burst
Int Property BLAST_DARK = 8 AutoReadOnly               ; his death's explosion: the dragon priest's black smoke bursts on
Float Property BLAST_DARK_REACH = 110.0 AutoReadOnly   ; a sphere round his chest, Arcane Cross's at its centre
Float Property BURST_WORDS_MAX = 8.0 AutoReadOnly      ; the burst waits for his last word, never longer than this
Int Property RAISE_COUNT = 3 AutoReadOnly              ; the dead he raises in stages 2 and 4: three at a time,
Float Property RAISE_EVERY2 = 10.0 AutoReadOnly        ; every 10 s in stage 2
Float Property RAISE_EVERY4 = 4.0 AutoReadOnly         ; and every 4 s in stage 4 (one every 10 s for one build on
                                                       ; 2026-12-07 night; curator: "too little now", reverted)
Float Property VANISH_FADE = 1.2 AutoReadOnly
Float Property UNSEEN = 1.0 AutoReadOnly
Float Property TENDRIL_RING = 150.0 AutoReadOnly      ; five rings: his centre and four round it, inside ARENA
Float Property RISE_MAX = 5.0 AutoReadOnly            ; Nocturnal's Enter clip; stages 3 and 4 stand once out of the floor
Float Property RISE_MIN = 1.8 AutoReadOnly
Float Property RISE_SUNK = -120.0 AutoReadOnly         ; feet this far under his origin: in Nocturnal's Sleep (sunk)
Float Property RISE_CLIMB = 25.0 AutoReadOnly          ; feet this far over their lowest: the Rise clip is playing
Float Property RISE_SINK_WAIT = 1.0 AutoReadOnly
Float Property RISE_CLIMB_WAIT = 0.6 AutoReadOnly
Int Property RISE_RESENDS = 2 AutoReadOnly
Float Property REBUILD_BELOW = -400.0 AutoReadOnly     ; enabled under the floor, then set on his circle
Float Property REBUILD_SETTLE = 0.4 AutoReadOnly
Float Property REBUILD_WINDOW = 30.0 AutoReadOnly      ; his OnUnload/OnLoad skipped this long after a rebuild starts
Float Property DELETE_GRACE = 20.0 AutoReadOnly        ; an actor out of the fight is deleted this long after (Retire)
Float Property FLOAT_AFTER = 1.5 AutoReadOnly         ; stage 2: out of the floor first, then up to the float point
Float Property ECHO_WAIT = 4.0 AutoReadOnly
; the scripted lines' gates = zen.py TOPICS order + 1
Int Property LINE_INTRO = 1 AutoReadOnly
Int Property LINE_FINAL = 5 AutoReadOnly
Int Property LINE_DASH = 6 AutoReadOnly
Int Property LINE_SUMMON = 7 AutoReadOnly
Int Property LINE_ECHOES = 8 AutoReadOnly
Int Property LINE_RUPTURE = 9 AutoReadOnly
Int Property LINE_RETURN = 10 AutoReadOnly
Int Property LINE_WARD = 14 AutoReadOnly
Int Property LINE_SECOND = 15 AutoReadOnly

Float Property TICK = 0.5 AutoReadOnly
Float Property SHIFT_AT = 0.25 AutoReadOnly
Float Property SHIFT_WAIT = 4.0 AutoReadOnly
Float Property INTRO_RANGE = 1500.0 AutoReadOnly
Float Property INTRO_WAIT = 9.0 AutoReadOnly
Float Property LEASH = 3500.0 AutoReadOnly
Float Property ARENA = 225.0 AutoReadOnly            ; = 08-build-hall.py ARENA: open floor round his circle
Float Property HALL_PROBE = 180.0 AutoReadOnly       ; = 08-build-hall.py HALL_PROBE
Float Property FLOOR_STEP = 160.0 AutoReadOnly       ; a landing's floor further off than this: a pillar top or a pit
Float Property DAMAGE_MULT = 0.77 AutoReadOnly
; the dash: a homing glide (Glide), never a MoveTo
Float Property RUSH_MIN = 260.0 AutoReadOnly
Float Property RUSH_MAX = 1600.0 AutoReadOnly
Float Property RUSH_STOP = 110.0 AutoReadOnly
Float Property RUSH_WINDUP = 0.15 AutoReadOnly
Float Property RUSH_SHOCK_RANGE = 220.0 AutoReadOnly
Float Property BLINK_CHANCE = 0.4 AutoReadOnly
Float Property BLINK_SIDE = 170.0 AutoReadOnly
Float Property BLINK_BEHIND = 130.0 AutoReadOnly
Float Property GLIDE_SPEED = 2600.0 AutoReadOnly
Float Property GLIDE_STEP = 0.05 AutoReadOnly
Float Property GLIDE_ARRIVE = 24.0 AutoReadOnly
Float Property GLIDE_MAX = 1.2 AutoReadOnly
Float Property STRIKE_LEAD = 240.0 AutoReadOnly
Float Property FLEE_FROM = 320.0 AutoReadOnly
Float Property FLEE_TO = 600.0 AutoReadOnly
Float Property PRESS_RANGE = 200.0 AutoReadOnly
Float Property PRESS_IDLE = 2.5 AutoReadOnly
Float Property PRESS_POWER = 0.35 AutoReadOnly
; his own at once: the dead, the Echoes and a Second together (curator 2026-12-05: "never go over" 20)
Int Property TOTAL_CAP = 20 AutoReadOnly
Int Property STAGE2_DEAD = 8 AutoReadOnly
Int Property SECONDS_TO_FALL = 4 AutoReadOnly
Float Property SECOND_SHARE = 0.25 AutoReadOnly
Float Property SECOND_DELAY = 5.0 AutoReadOnly
Float Property SECOND_FAR = 350.0 AutoReadOnly
; stage 2's float: Malphas' statue (2614, -6587) holds its left arm out level at z 1963, crossing over his circle at
; (2170, -6560): his chest there (headroom 690 there, measured on the built hall). Standing, that is his origin 375 over
; the hub; in Nocturnal's hover his feet hang ~50 over his origin (Fog Wood's measure, x his Height 1.1), so 325.
Float Property FLOAT_DY = 18.0 AutoReadOnly
Float Property FLOAT_DZ = 325.0 AutoReadOnly
Float Property ARM_Z = 1963.0 AutoReadOnly          ; the arm's line, for the trace only
Float Property RISE_SPEED = 150.0 AutoReadOnly
Float Property DESCEND_SPEED = 450.0 AutoReadOnly
Float Property BOB = 8.0 AutoReadOnly
Float Property BOB_SPEED = 10.0 AutoReadOnly
; the levitation (curator 2026-12-05: "floats up like he's walking on nothing, is there no Levitating Idle"): the
; vanilla Nocturnal idles Enderal's Father fight floats the Father with (_00E_FS_NQR05_BossFight_FatherSC.Levitate).
; In mt_behavior, IdleNocturnalEnter snaps the body to the Enter clip's first frame (0.033 s blend), sunk under the
; actor in Nocturnal's pool, and IdleNocturnal_Rise plays the 5 s clip up out of it into the hover loop (IdleA,
; 3 s blend from 3.5 s). The body is under the floor for about the first second, so he is hidden then (RISE_HIDDEN).
; Both are locomotion-graph events: a drawn weapon (another graph) ignores them, so he is sheathed first, and his AI
; must be on: with it off (EnableAI(False)) his graph took neither them nor 0_master's Unequip (the 17:48 and 18:09
; tests), so he rises unseen-restrained out of combat (Unbind) and his AI goes off only to hold the pose (Bind).
Float Property RISE_HIDDEN = 1.0 AutoReadOnly
Float Property HOVER_MIN_FOOT = 25.0 AutoReadOnly    ; feet less than this over his origin: he is standing, not hovering
Float Property STAND_FOOT = 8.0 AutoReadOnly         ; a standing foot node over the origin (7.5 x Height 1.1)
Float Property RELEVITATE_EVERY = 7.0 AutoReadOnly
Int Property RELEVITATE_MAX = 3 AutoReadOnly          ; per stage 2: each one costs his boss bar a few seconds
Float Property BAR_FADE = 2.5 AutoReadOnly           ; TrueHUD ignores a combat start while his old bar is still fading
; Retribution's light storms (stages 3 and 4): the rune falls from AOE_HEIGHT, under the crossing's arches (222)
Float Property AOE_HEIGHT = 200.0 AutoReadOnly
Float Property AOE_NEAR = 220.0 AutoReadOnly
Float Property AOE_FAR = 320.0 AutoReadOnly
; his own light never hurts him or his Echoes (curator 2026-12-06): Retribution's rune and the storm it leaves carry
; ZNC_ZenLight (LightKeyword), which his temper perk takes to 0 on them. The storm's Health damage x LIGHT_MULT while
; his fight lasts (LightPower; curator 2026-12-07: "AOE magic do more damage"); zen.py check_light asserts the base.
Int Property ID_LIGHT_KYWD = 0xE99 AutoReadOnly
Int Property LIGHT_SPELL = 0x81F AutoReadOnly         ; Ghostlight _BL_OppressiveBarrierHazardDamage: the storm's hit
Float Property LIGHT_HEALTH_BASE = 40.0 AutoReadOnly  ; its first effect (_BL_HazardDamageMGEF 0x806, Health)
Float Property LIGHT_MULT = 2.0 AutoReadOnly
Float Property ECHO_DAMAGE = 0.8 AutoReadOnly         ; an Echo's AttackDamageMult (0.5 until 2026-12-07: "more damage")
; never held (curator 2026-12-07: "make it so Zen can't be disarmed or immobilized"): his record carries
; ImmuneParalysis and ImmuneStrongUnrelentingForce; a paralysis or grab that asks neither is dispelled (ShakeOff), a
; dropped blade taken back (Rearm), and no slow takes him under SPEED_FLOOR of his stage's speed (KeepSpeed)
Int Property ARCH_DISARM = 9 AutoReadOnly             ; PO3 GetEffectArchetypeAsInt (CommonLib's ArchetypeID)
Int Property ARCH_PARALYSIS = 21 AutoReadOnly
Int Property ARCH_GRAB = 45 AutoReadOnly
Float Property SPEED_FLOOR = 0.6 AutoReadOnly
; stage 3 dashes more (curator 2026-12-06): a dash every STAGE3_DASH_EVERY s, and up close a blink or a leap away
Float Property STAGE3_DASH_EVERY = 3.0 AutoReadOnly
Float Property STAGE3_CLOSE_DASH = 0.6 AutoReadOnly
; the A-pose (curator 2026-12-06: "stuck A posing" after stage 2): his skeleton's rest pose, hands and head over his
; feet in his own frame, as fractions of the head's height (XPMSE skeleton.nif: hands +-28.9, 1.8, 72.8; head 0, -1.5,
; 120.3). Held still there for POSE_KICK s, his graph is kicked (PoseTick).
Float Property POSE_HAND_X = 0.240 AutoReadOnly
Float Property POSE_HAND_Y = 0.015 AutoReadOnly
Float Property POSE_HAND_Z = 0.605 AutoReadOnly
Float Property POSE_TOLERANCE = 0.04 AutoReadOnly
Float Property POSE_STILL = 0.3 AutoReadOnly          ; units a node may move between ticks and still count as frozen
Float Property POSE_KICK = 1.0 AutoReadOnly
; his last words: in bleedout the dialogue line begins and ends at once, unvoiced (the 2026-12-05 20:16 log: line 5
; begins and ends in one second, every other line after its length); so the take plays as a sound on him (LastWords)
Int Property ID_FINAL_SOUND = 0xE9B AutoReadOnly      ; SOUN ZNC_ZenFinalSound (07-install-zen-voice.py writes its .wav)
Float Property BOLT_MIN = 300.0 AutoReadOnly
Float Property BOLT_MAX = 2000.0 AutoReadOnly
Float Property BARK_EVERY = 10.0 AutoReadOnly
; his combat lines (curator 2026-12-05: "Is that all the Cycle gave you?" six times seconds apart): one, then none for
; COMBAT_BARK_MIN-MAX seconds (ZNC_ZenBarkInfo -> CombatBark closes the gate, BarkTick opens it), none right after a
; scripted line, never the same one twice running
Float Property COMBAT_BARK_MIN = 15.0 AutoReadOnly
Float Property COMBAT_BARK_MAX = 25.0 AutoReadOnly
Float Property COMBAT_BARK_AFTER_LINE = 6.0 AutoReadOnly
Float Property FINAL_LINE_LEN = 7.6 AutoReadOnly      ; Final_1 runs 7.2 s: his death's burst waits for its last word
Float Property ECHO_EVERY = 15.0 AutoReadOnly         ; stages 3-4: a full set of Echoes this long after the last falls
Float Property BOND_HEAL = 2.0 AutoReadOnly          ; EchoBond: lost Health given back this many times over
Float Property WORKER_STALE = 30.0 AutoReadOnly      ; a worker thread still flagged after this is taken for lost
Float Property HEAL_SAMPLE = 0.1 AutoReadOnly        ; the heal watch's look at the player's Health
Float Property ZEN_MAX = 2710.0 AutoReadOnly           ; his full Health in every stage (FullHealth): twice the 1355 he had
Float Property HEAL_LINK = 0.5 AutoReadOnly           ; stages 3-4: the player's healing heals him by this share (HealLinkTick)
Float Property FINALE_RING = 8.0 AutoReadOnly         ; the finale's hit plays out before his music comes off
Float Property GOD_NOTE_GAP = 10.0 AutoReadOnly       ; NoGodMode: its 'turn god mode off' note at most this often
Float Property GOD_OFF_WAIT = 1.0 AutoReadOnly        ; NoGodMode: how long it waits for ConsoleUtil's tgm to take
String Property DEV_PLUGIN = "Zenderal - Fog Wood Dev.esp" AutoReadOnly   ; DevMode: the curator's own plugin, never shipped
Int Property MODE_FRONT = 0 AutoReadOnly
Int Property MODE_SIDE = 1 AutoReadOnly
Int Property MODE_BEHIND = 2 AutoReadOnly
Int Property SPOTS = 16 AutoReadOnly                 ; SpawnSpot's table

Int Stage                       ; 0 waiting, 1-4 fighting, 5 beaten
Bool Introduced
Bool Busy
Float GodNoteAt                 ; NoGodMode: when its 'turn god mode off' note was last shown
Bool Rushing
Bool Hovering
Bool BobHigh
Float LastTick
Float NextRush
Float NextSummon
Float NextAoe
Float NextEcho                  ; stages 3-4: a new set of Echoes then (0: some stand, or none has fallen yet)
Float NextBolt
Float NextBark
Float NextCombatBark
Float LapseAt                   ; when his combat last ended (TrueHUD's bar fade: RejoinCombat)
Int Relevitations
Int BegunGate                                         ; the gate of the last scripted line that began (ZNC_ZenLineInfo)
Int EndedGate                                         ; and of the last that ended
Float NextSecond
Float LastSwing
Float LastHp                    ; HoldHealth: the most Health he may have until the next shift
Float HealGrace                 ; EchoSlain: HoldHealth leaves his Health alone until then
Float StageMax                  ; his full Health in this stage
Float FloatX
Float FloatY
Float FloatZ
Float ResumedAt
Float LastLevitate
Int LowFootTicks
Int SecondsDown
Int MusicOn                     ; Music: the type on the stack (1-4 a stage, 5 the finale, 0 none)
Bool AiHeld                     ; stage 2: his AI off to hold the hover pose (Bind), his combat kept (KeepCombat)
Int CombatDrops
Int LastCombat = -1
Bool SecondWarded
Bool WardHinted
Bool ZenWardHinted              ; stage 4's hint shown (his own ward)
Bool ZenWardSet                 ; stage 4: the motes placed and his ward put on (Stage4WardTick)
Bool SecondHeard                ; the ward line said for this Second (once per Second, not per window)
Float WardBackAt                ; the open Second is warded again then (0: no window open)
Float NextMoteMove
Float WantSpeed                 ; his stage's SpeedMult (Speed)
Float SpeedBoost                ; SpeedMult KeepSpeed has added against slows
Bool LightOn                    ; LightPower raised the storm
Int PoseTicks                   ; PoseTick: ticks held still in the rest pose
Int PoseKicks
Float[] PoseLast
Float HealPending               ; the heal watch: Health the player got back, not yet passed on (HealLinkTick)
Float HealLinkSum               ; healing passed on since the last trace
Float HealSeenSum               ; the player's healing seen since the last trace
Int HealWatchGen                ; the heal watch loop that is current (an older one ends)
Float HealWatchBeat             ; its last look (real time)
Float NextHealTrace
Bool EchoesRunning              ; the worker threads (mod events to himself), each its own call stack
Bool RaiseRunning
Bool AoeRunning
Float EchoesSince
Float RaiseSince
Float AoeSince
Bool EchoesBark
Int RaiseCap
Int WorkGen                     ; a shift or a clear bumps it: a worker still placing then drops what it placed
Int BondHits                    ; blows EchoBond turned to healing since the last trace
Float BondSum
Float NextBondTrace
Bool BondHinted                 ; the Echo bond's hint shown this stage
Int BlackAt = -1
ObjectReference BlackMote
ObjectReference BlackLight
ObjectReference[] MoteRefs      ; never "Motes": Papyrus names are case-blind, MOTES is a property
ObjectReference BurstMark       ; the marker his death's explosion was placed at (DeathBlast)
Float[] BurstV                  ; BurstDir's answer
ObjectReference[] MoteGlows
Actor Second
String LastMove
Float LastMoveAt
Actor[] Summons
Actor[] Echoes
ObjectReference[] Doomed        ; refs the cleanup worker disables and deletes (CleanupAsync)
Int DoomedN
Float RiseFeet                  ; RiseStart's measure: his feet's lowest over his origin in the rise
String RiseCurve                ; RiseStart's samples, every 0.1 s
Float RiseSpent                 ; RiseStart's seconds
Bool Rebuilding                 ; Rebuild3D: his 3D and graph rebuilt, OnUnload/OnLoad skipped (InRebuild)
Float RebuildAt
ObjectReference[] Retired       ; Retire: actors out of the fight, disabled, to be deleted DELETE_GRACE after RetiredAt
Float[] RetiredAt
Int RetiredN
Float[] Spot

; ---- events

Event OnLoad()
	If IsDead() || Stage >= 5 || InRebuild()
		Return
	EndIf
	Rebuilding = False                            ; a save made inside a rebuild
	GlobalVariable beaten = Game.GetFormFromFile(ID_DEFEATED, PLUGIN) as GlobalVariable
	If beaten && beaten.GetValue() >= 1.0
		Return
	EndIf
	DressFirst("load")
	MakeLists()
	RegisterForAnimationEvent(self, "weaponSwing")
	RegisterForAnimationEvent(self, "weaponLeftSwing")
	DropOrdinance()
	NoGlow()
	ResetClocks(Utility.GetCurrentRealTime())
	If Stage >= 1 && Stage <= 4                   ; a save from before FullHealth, mid-fight
		FullHealth("load")
		StageMax = GetActorValueMax("Health")
		LastHp = GetActorValue("Health")
	EndIf
	LightKeyword()                                ; PO3's keyword and SKSE's magnitude are not saved
	LightPower(Stage >= 3 && Stage <= 4)
	If Stage >= 1 && Stage <= 4
		Music(Stage, True)                        ; a loaded save's music stack may not hold it
	EndIf
	If Stage == 2
		SetWardArt()                              ; SKSE's art swap is not saved
		Spell ward = Game.GetFormFromFile(ID_WARD_SPEL, PLUGIN) as Spell
		If ward && SecondWarded && Second && !Second.IsDead()
			Second.RemoveSpell(ward)
			Second.AddSpell(ward, False)
		EndIf
		If BlackMote && BlackMote.GetBaseObject() != Game.GetFormFromFile(ID_NIGHT_ACTI, PLUGIN)
			MoveBlack()                           ; a save's mote of night from before it could be touched
		EndIf
		ResumeHover()
	ElseIf Stage == 4
		SetWardArt()
		Spell ownWard = Game.GetFormFromFile(ID_WARD_SPEL, PLUGIN) as Spell
		If ownWard && SecondWarded
			RemoveSpell(ownWard)
			AddSpell(ownWard, False)
		EndIf
	EndIf
	RegisterForSingleUpdate(1.0)
EndEvent

Event OnMagicEffectApply(ObjectReference akCaster, MagicEffect akEffect)
	{Never held (curator 2026-12-07): a paralysis or grab his record's keywords did not stop is dispelled, a disarm's
	 dropped blade taken back. Traced with the effect.}
	If !akEffect || IsDead() || Stage >= 5
		Return
	EndIf
	Int kind = PO3_SKSEFunctions.GetEffectArchetypeAsInt(akEffect)
	If kind == ARCH_PARALYSIS || kind == ARCH_GRAB
		ShakeOff(akEffect, kind)
	ElseIf kind == ARCH_DISARM
		Utility.Wait(0.3)                         ; the blade is dropped as the effect lands
		Rearm("disarmed by " + akEffect.GetName())
	EndIf
EndEvent

Event OnUnload()
	If Stage >= 1 && Stage <= 4 && !IsDead() && !InRebuild()
		ResetFight()
	EndIf
EndEvent

Event OnAnimationEvent(ObjectReference akSource, String asEventName)
	If akSource == self
		LastSwing = Utility.GetCurrentRealTime()
	EndIf
EndEvent

Event OnTranslationComplete()
	If Hovering && Stage == 2 && !IsDead()
		BobLeg()
	EndIf
EndEvent

Event OnUpdate()
	PurgeRetired(Utility.GetCurrentRealTime())
	If IsDead() || Stage >= 5
		If RetiredN > 0                           ; after his death the tick runs on only to delete the last of them
			RegisterForSingleUpdate(TICK * 4.0)
		EndIf
		Return
	EndIf
	Float now = Utility.GetCurrentRealTime()
	If now < LastTick
		ResetClocks(now)                          ; a new launch: real time starts again at 0
	EndIf
	LastTick = now
	BarkTick(now)
	If Stage >= 1 && Stage <= 4 && !NoGodMode("fight") && !Busy
		ResetFight()                              ; god mode that stays on (no ConsoleUtil): no fight
	ElseIf Stage == 0                             ; (never the same tick as a reset: no second tgm)
		WaitTick()
	ElseIf !Busy
		FightTick(now)
	EndIf
	If (Is3DLoaded() || InRebuild()) && Stage < 5 && !IsDead()
		RegisterForSingleUpdate(TICK)
	EndIf
EndEvent

Event OnHit(ObjectReference akAggressor, Form akSource, Projectile akProjectile, Bool abPowerAttack, Bool abSneakAttack, Bool abBashAttack, Bool abHitBlocked)
	EchoBond("hit")                               ; while one of his Echoes stands, the blow heals him
EndEvent

Event OnEnterBleedout()
	If (Stage == 3 || Stage == 4) && !Busy && LivingEchoes() > 0
		EchoBond("bleedout")                      ; a blow that downed him while an Echo stands heals him instead
		Debug.Trace("ZNC Zen: downed while an Echo stands: healed instead (" + (GetActorValue("Health") as Int) + " Health)")
		Return
	EndIf
	If Stage >= 4
		Defeat()
	ElseIf Stage == 1 || Stage == 3
		Shift()
	EndIf                                         ; stage 2: only the Seconds end it
EndEvent

Event OnDeath(Actor akKiller)
	ClearSummons()
	ClearEchoes()
	ClearMotes()
	LightPower(False)
	Stage = 5
	GlobalVariable beaten = Game.GetFormFromFile(ID_DEFEATED, PLUGIN) as GlobalVariable
	If beaten
		beaten.SetValue(1.0)
	EndIf
	ZNC_RitesQuestScript rites = Game.GetFormFromFile(ID_RITES, PLUGIN) as ZNC_RitesQuestScript
	If rites
		rites.ZenDead()
	EndIf
	If MusicOn == MUSIC_FINALE                    ; Defeat started it as he died: let it ring out
		Utility.Wait(FINALE_RING)
	EndIf
	Music(0, False)
EndEvent

; ---- the waiting, the stages

Function WaitTick()
	Actor p = Game.GetPlayer()
	If IsInCombat() || (GetDistance(p) < INTRO_RANGE && HasLOS(p))
		If NoGodMode("start")
			Begin()
		ElseIf IsInCombat()
			StopCombat()                          ; no fight while god mode stays on
		EndIf
	EndIf
EndFunction

Bool Function DevMode()
	{True while the curator's dev plugin (src/FogWoodDev, never shipped) is loaded and its ZFW_DevMode (0x800) is 1, as in
	 ZFW_ArenaQuest: god mode is left alone (2026-12-29, to film the fight). "set ZFW_DevMode to 0" brings the block back.}
	If !Game.IsPluginInstalled(DEV_PLUGIN)        ; first: GetFormFromFile on a missing plugin logs an error
		Return False
	EndIf
	GlobalVariable dev = Game.GetFormFromFile(0x800, DEV_PLUGIN) as GlobalVariable
	Return dev != None && dev.GetValue() >= 1.0
EndFunction

Bool Function NoGodMode(String asWhy)
	{Curator 2026-12-08: "remove the ability to TGM from the Zen Boss fight". God mode found on as the fight begins or
	 on any tick of it is turned off (ConsoleUtil's tgm). False when it stays on (ConsoleUtil missing): no fight then.
	 Called from his tick only, so two threads never toggle it at once. The curator's dev mode (DevMode) allows it.}
	If !PO3_SKSEFunctions.GetGodMode()
		Return True
	EndIf
	If DevMode()
		If asWhy == "start"
			Debug.Trace("ZNC Zen: god mode allowed (dev mode)")
		EndIf
		Return True
	EndIf
	ConsoleUtil.ExecuteCommand("tgm")
	Float waited = 0.0
	While waited < GOD_OFF_WAIT && PO3_SKSEFunctions.GetGodMode()
		Utility.Wait(0.1)
		waited += 0.1
	EndWhile
	Bool off = !PO3_SKSEFunctions.GetGodMode()
	If off
		Debug.Notification("God mode is disabled during Zen's fight.")
		Debug.Trace("ZNC Zen: god mode turned off (" + asWhy + ", stage " + Stage + ")")
		Return True
	EndIf
	Float now = Utility.GetCurrentRealTime()
	If now - GodNoteAt >= GOD_NOTE_GAP || now < GodNoteAt
		GodNoteAt = now
		Debug.Notification("Zen will not fight an immortal. Turn god mode off.")
	EndIf
	Debug.Trace("ZNC Zen: god mode stays on after tgm (" + asWhy + ", stage " + Stage + "; ConsoleUtil missing?): no fight")
	Return False
EndFunction

Function Begin()
	If Busy
		Return
	EndIf
	Busy = True
	DressFirst("fight")                           ; OnLoad does not come for a save made beside him (20:16 test)
	Actor p = Game.GetPlayer()
	SetAngle(0.0, 0.0, GetAngleZ() + GetHeadingAngle(p))
	If !Introduced
		Introduced = True
		SayLine(LINE_INTRO)
		Float waited = 0.0
		While waited < INTRO_WAIT && !IsInCombat() && !IsDead()
			Utility.Wait(0.5)
			waited += 0.5
		EndWhile
	Else
		SayLine(LINE_RETURN)
		Utility.Wait(2.5)
	EndIf
	If IsDead()
		Busy = False
		Return
	EndIf
	SetActorValue("Aggression", 2.0)
	StartStage(1)
	StartCombat(p)
	EvaluatePackage()
	Debug.Trace("ZNC Zen: the fight begins (stage 1)")
	Busy = False
EndFunction

Function StartStage(Int aiStage)
	Stage = aiStage
	ZenWardSet = False
	FullHealth("stage " + aiStage)
	Music(aiStage, False)
	Float now = Utility.GetCurrentRealTime()
	SetActorValue("AttackDamageMult", DAMAGE_MULT)
	If aiStage == 1
		SetActorValue("AbsorbChance", 70.0)
		Speed(130.0)
		SetActorValue("WeaponSpeedMult", 1.3)
		Hierophant(False)
		Blade(True)
		Shield(True)
	ElseIf aiStage == 2
		SetActorValue("AbsorbChance", 30.0)
		Speed(115.0)
		Shield(False)
		Blade(False)
		Hierophant(False)                         ; curator 2026-12-05: he casts nothing in stage 2
		SecondsDown = 0
		Second = None
		SecondWarded = False
		CombatDrops = 0
		Relevitations = 0
		NextSecond = now + 3.0
		NextSummon = now + 6.0
	ElseIf aiStage == 3
		SetActorValue("AbsorbChance", 40.0)
		Speed(125.0)
		SetActorValue("WeaponSpeedMult", 1.25)
		Hierophant(False)
		Shield(False)
		Blade(True)
		LightKeyword()
		LightPower(True)
		NextEcho = 0.0                            ; his first Echoes come as he fights again (Shift)
		NextAoe = now + 5.0
	Else
		SetActorValue("AbsorbChance", 50.0)
		Speed(135.0)
		SetActorValue("WeaponSpeedMult", 1.4)
		Shield(False)
		Blade(True)
		Hierophant(True)
		LightKeyword()
		LightPower(True)
		NextSummon = now + 3.0
		NextAoe = now + 6.0
		NextEcho = 0.0
		NextBolt = now + 3.0
	EndIf
	NextRush = now + 2.0
	HealPending = 0.0
	BondHinted = False
	KeepStyle()
	LastHp = GetActorValue("Health")              ; a shift's full heal is the stage's new ceiling
	Float pct = GetActorValuePercentage("Health")
	If pct < 0.05
		pct = 0.05
	EndIf
	StageMax = LastHp / pct
EndFunction

Function FullHealth(String asWhy)
	{Curator 2026-12-07: "double Zens current health", then "I did also ask you to double Zen's health ... but it didn't
	 seem changed". His record's HealthOffset (3600) never reaches the game: the 18:26 test measured his full Health at
	 1855 with a base of 1000, so that doubling (base 500 -> 1000, offset 1800 -> 3600) took him from about 1355 to
	 1855 only. Now his maximum is measured (SKSE GetActorValueMax) and set to ZEN_MAX through his base value (saved
	 with him), whatever the engine adds or leaves out; each change traced with its parts.}
	Float most = GetActorValueMax("Health")
	If most > ZEN_MAX - 1.0 && most < ZEN_MAX + 1.0
		Return
	EndIf
	Float base = GetBaseActorValue("Health")
	SetActorValue("Health", base + ZEN_MAX - most)
	Debug.Trace("ZNC Zen: his full Health " + (most as Int) + " -> " + (GetActorValueMax("Health") as Int) + " (" + asWhy + "; base " + (base as Int) + " -> " + (GetBaseActorValue("Health") as Int) + ", now " + (GetActorValue("Health") as Int) + ", level " + GetLevel() + ")")
EndFunction

Function HoldHealth(String asWhere)
	{Only a stage shift heals him: Health above LastHp outside a shift is taken back (a MoveTo refilled it, 2026-12-04)
	 and a gain of 20+ is traced with where it was seen.}
	If Busy || Stage < 1 || Stage > 4 || IsDead() || Utility.GetCurrentRealTime() < HealGrace
		Return
	EndIf
	Float hp = GetActorValue("Health")
	If LastHp <= 0.0                              ; a save from before this build, mid-fight
		LastHp = hp
	ElseIf hp > LastHp + 0.5
		DamageActorValue("Health", hp - LastHp)
		If hp - LastHp >= 20.0
			String seen = asWhere
			If asWhere == "tick" && LastMove != ""
				seen = "tick, " + ((Utility.GetCurrentRealTime() - LastMoveAt) as Int) + " s after " + LastMove
			EndIf
			Debug.Trace("ZNC Zen: +" + ((hp - LastHp) as Int) + " Health taken back (" + (LastHp as Int) + " -> " + (hp as Int) + ", " + seen + ")")
		EndIf
	ElseIf hp < LastHp - 0.5 && (Stage == 3 || Stage == 4) && LivingEchoes() > 0
		EchoBond(asWhere)                         ; a loss the hit event has not reached yet: the bond's, not kept
	Else
		LastHp = hp
	EndIf
	If asWhere != "tick"
		LastMove = asWhere
		LastMoveAt = Utility.GetCurrentRealTime()
	EndIf
EndFunction

Function FightTick(Float afNow)
	HoldHealth("tick")
	HealLinkTick()
	If (Stage == 1 || Stage == 3) && GetActorValuePercentage("Health") <= SHIFT_AT
		Shift()
		Return
	EndIf
	KeepCombat()                                  ; never idle in his own fight (and TrueHUD keeps his bar)
	KeepStyle()
	If Stage == 2
		Stage2Tick(afNow)
		Return
	EndIf
	If WantsBlade()
		Weapon sword = Game.GetFormFromFile(ID_SWORD, SWORD_PLUGIN) as Weapon
		If sword && GetItemCount(sword) == 0
			Rearm("his blade gone from his hands")    ; a disarm no effect event told of
		EndIf
	EndIf
	KeepSpeed()
	If !Rushing
		PoseTick()
	EndIf
	ObjectReference hub = GetLinkedRef(Hub())
	If hub && GetDistance(hub) > LEASH
		Home(hub)
		Return
	EndIf
	If Stage == 4
		Stage4WardTick(afNow)
		If afNow >= NextSummon
			RaiseAsync(RAISE_COUNT, TOTAL_CAP)
			NextSummon = Utility.GetCurrentRealTime() + RAISE_EVERY4
		EndIf
		BoltTick(Utility.GetCurrentRealTime())
	EndIf
	If Stage >= 3
		If Utility.GetCurrentRealTime() >= NextAoe
			AoeAsync()
			If Stage == 3
				NextAoe = Utility.GetCurrentRealTime() + 8.0
			Else
				NextAoe = Utility.GetCurrentRealTime() + 9.0
			EndIf
		EndIf
		; curator 2026-12-07: "clones spawn every 15 seconds", then "15 s after last dies": a full set (2, 3 in stage 4)
		; ECHO_EVERY s after the last one falls; while any stands, or a set is being placed, no clock runs
		If LivingEchoes() > 0 || EchoesRunning
			NextEcho = 0.0
		ElseIf NextEcho <= 0.0
			NextEcho = Utility.GetCurrentRealTime() + ECHO_EVERY
			Debug.Trace("ZNC Zen: no Echo stands: a new set in " + ECHO_EVERY + " s")
		ElseIf Utility.GetCurrentRealTime() >= NextEcho
			NextEcho = 0.0
			EchoesAsync(EchoCount(), True)
		EndIf
	EndIf
	If !IsDead() && !Busy
		RushTick(Utility.GetCurrentRealTime())
	EndIf
	If !IsDead() && !Busy
		PressTick(Utility.GetCurrentRealTime())
	EndIf
EndFunction

Function Stage2Tick(Float afNow)
	{Over his circle, out of reach, casting nothing: the enemies are a Second of the Unsent at a time and the dead every
	 10 s. A Second stands warded but for WARD_WINDOW s after the player touches the mote of night (MoteTouched), which
	 moves to another bowl every MOTE_MOVE_EVERY s while the ward stands (curator 2026-12-06). A Second slain takes
	 SECOND_SHARE of his stage Health (his boss bar stays up: KeepCombat) and moves the mote of night; the
	 SECONDS_TO_FALL-th brings him down into stage 3.}
	If FloatZ > 0.0 && Math.Abs(GetPositionZ() - FloatZ) > 40.0 && afNow - ResumedAt > 3.0
		ResumeHover()                             ; a hover the engine let fall
	ElseIf Hovering
		KeepLevitating(afNow)
	EndIf
	If Second && !Second.IsDead() && !SecondWarded && WardBackAt > 0.0 && afNow >= WardBackAt
		WardBackAt = 0.0
		Ward(Second)                              ; the window is over: the blades return
		Spell gone = Game.GetFormFromFile(ID_NIGHT_SPEL, PLUGIN) as Spell
		If gone
			Game.GetPlayer().RemoveSpell(gone)
		EndIf
		MoveBlack()
		Debug.Notification("The blades of light return to the Second.")
		Debug.Trace("ZNC Zen: the window closes: the Second warded again, the mote of night over bowl " + BlackAt)
	ElseIf SecondWarded && afNow >= NextMoteMove
		MoveBlack()
	EndIf
	If Second && Second.IsDead()
		SecondsDown += 1
		Second = None
		SecondWarded = False
		WardBackAt = 0.0
		Spell night = Game.GetFormFromFile(ID_NIGHT_SPEL, PLUGIN) as Spell
		If night
			Game.GetPlayer().RemoveSpell(night)
		EndIf
		Debug.Trace("ZNC Zen: a Second of the Unsent fell (" + SecondsDown + " of " + SECONDS_TO_FALL + ")")
		If SecondsDown >= SECONDS_TO_FALL
			DamageActorValue("Health", GetActorValue("Health") - 1.0)
			Shift()
			Return
		EndIf
		Float want = StageMax * (1.0 - SECOND_SHARE * SecondsDown)
		Float hp = GetActorValue("Health")
		If hp > want
			DamageActorValue("Health", hp - want)
		EndIf
		LastHp = GetActorValue("Health")
		MoveBlack()
		SayLine(LINE_SECOND)
		NextBark = Utility.GetCurrentRealTime() + BARK_EVERY
		NextSecond = afNow + SECOND_DELAY
	ElseIf !Second && afNow >= NextSecond
		CallSecond()
	EndIf
	If Utility.GetCurrentRealTime() >= NextSummon
		RaiseAsync(RAISE_COUNT, STAGE2_DEAD)
		NextSummon = Utility.GetCurrentRealTime() + RAISE_EVERY2
	EndIf
EndFunction

Function Shift()
	{Curator 2026-12-05: "each stage have him disappear and Rise out of the ground with black magic surrounding the
	 area". Tendrils of black magic ring his circle (BlackMagic) as he says the stage's line and vanishes in ink and a
	 dark burst (Vanish); unseen, he is set on his circle, unarmed, sheathed, his AI held; then he rises out of the floor
	 (RiseFromGround): stages 3 and 4 stand and fight, stage 2 floats on up (Rise). Never out of combat: no StopCombat,
	 restrained only while unseen. Nocturnal's idles and the sheathe need his AI on and his combat over (the 17:48 and
	 18:09 tests: with his AI off his graph took no event, and he stood on thin air); so, vanished, he is unbound
	 (Unbind: AI on, restrained, out of combat, as SureAI's Father fight and the 16:20 build that rose and hovered),
	 rises, his AI goes off to hold the hover (Bind, stage 2), and his combat starts again once TrueHUD's bar has
	 faded (RejoinCombat): TrueHUD drops a boss bar when its combat ends and ignores a restart inside the fade.}
	If Busy || Stage >= 4 || Stage < 1
		Return
	EndIf
	Busy = True
	Int from = Stage
	Int next = Stage + 1
	Float t0 = Utility.GetCurrentRealTime()
	Debug.Trace("ZNC Zen: stage " + from + " -> " + next + " at " + ((GetActorValuePercentage("Health") * 100.0) as Int) + "% Health")
	SetGhost(True)
	If !AiHeld
		SayLine(next)                             ; first: the line runs over the tendrils and the vanish (it came 3-4 s in)
	EndIf
	; his Echoes, and from stage 2 the dead and the motes, go to the cleanup worker: cleared one by one here they held
	; him unseen 9.7 s in the 19:16 test (curator 2026-12-07: "stage 3 he still just stands there static")
	DoomEchoes()                                  ; a worker still placing Echoes or dead drops them (WorkGen)
	If from == 2
		DoomSummons()
		DoomMotes()
	EndIf
	CleanupAsync("the shift to stage " + next)
	ObjectReference hub = GetLinkedRef(Hub())
	ObjectReference[] dark = BlackMagic(hub)
	Vanish()
	Float tVanish = Utility.GetCurrentRealTime()
	Unbind("the shift")                           ; unseen: his graph must take the sheathe and Nocturnal's idles
	If from == 2
		LeaveHover()
	Else
		SettleRagdoll()
	EndIf
	Sheathe()                                     ; before his blade goes: Nocturnal's idles want a sheathed graph
	Hierophant(False)
	Blade(False)
	Shield(False)
	If from == 2
		; out of the hover his graph never rose again (18:35, 19:16, 20:19 tests; at 20:19 it was left in Nocturnal's
		; sunk Sleep pose and he fought stage 3 from 2 m under the floor: curator "after stage 2, Zen does not rise from
		; the ground and is not present on stage 3"): a fresh one (Rebuild3D), then his line (a disable cuts a line)
		Rebuild3D(hub, "out of the hover")
		SayLine(next)                             ; his AI is on now: held for the hover, he never said line 3 (18:35, 19:16)
	EndIf
	If hub
		MoveTo(hub, 0.0, 0.0, 0.0, False)
	EndIf
	SetAngle(0.0, 0.0, FacePlayer())
	RestoreActorValue("Health", 100000.0)
	Utility.Wait(UNSEEN)
	Float tRise = Utility.GetCurrentRealTime()
	RiseFromGround(next)
	DoomDark(dark)
	CleanupAsync("the tendrils")
	If next == 2
		StartStage(2)
		PlaceMotes()
		Rise()                                    ; a ghost over his circle until the Seconds bring him down
		Bind("the hover")
	Else
		SetRestrained(False)
		SetGhost(False)
		StartStage(next)
	EndIf
	RejoinCombat("stage " + next)
	EvaluatePackage()
	PoseTicks = 0
	PoseKicks = 0
	Busy = False
	Rebuilding = False
	Debug.Trace("ZNC Zen: stage " + next + " under way: " + PoseText() + "; the shift took " + ((Utility.GetCurrentRealTime() - t0) as Int) + " s (vanished at +" + ((tVanish - t0) as Int) + ", rose at +" + ((tRise - t0) as Int) + ")")
	If next >= 3
		; his Echoes once he fights again, in their own thread: placing them waits on fades and each one's 3D
		; (ArmEcho), 13 s in the 18:35 test, and inside the shift (2026-12-06) or his tick (2026-12-07) that held him
		; still ("at the start of stage 3 Zen just stands still for quite some time before moving")
		EchoesRunning = False                     ; an old worker (WorkGen moved on) drops what it places and leaves the flag
		EchoesAsync(next - 1, False)
	EndIf
	If next == 4
		Stage4WardTick(Utility.GetCurrentRealTime())  ; the motes and his own ward of blades
	EndIf
	If next >= 3
		; at his foe as the stage starts: the 19:16 test stood 4 s more before the first dash (2026-12-07 night)
		NextRush = 0.0
		RushTick(Utility.GetCurrentRealTime())
	EndIf
EndFunction

Function Vanish()
	{Gone in inky smoke (ShadowmereTransFXS) and a dark burst (the dragon priest's small one: no damage, no screen effect).}
	VanishStart()
	Utility.Wait(VANISH_FADE)
	Debug.Trace("ZNC Zen: vanishes (in combat " + GetCombatState() + ")")
EndFunction

Function VanishStart()
	{Vanish without the wait for its fade: his death starts it first thing.}
	EffectShader ink = Game.GetFormFromFile(ID_INK, "Skyrim.esm") as EffectShader
	If ink
		ink.Play(self, VANISH_FADE + 0.5)
	EndIf
	DarkBurst(self)
	SetAlpha(0.0, True)
EndFunction

Function RiseFromGround(Int aiNext)
	{Up out of the floor at his circle's centre in Nocturnal's rise (the idles SureAI's Father fight levitates the
	 Father with: IdleNocturnalEnter starts the body ~200 under his origin, IdleNocturnal_Rise lifts it), seen from the
	 climb's start: the floor hides the body until it comes up through it (the Fog Wood Lightborn's emergence).
	 Stages 3 and 4 then stand in a dark burst once his feet are out (RISE_MIN-RISE_MAX); stage 2 floats on up (Rise).
	 Checked (2026-12-07 night): RiseStart waits for the body to sink and then climb. A rise that does not come is tried
	 once more on a fresh graph (Rebuild3D); if that one stays in the sunk pose too, a fresh graph again and he stands at
	 once. Never left sunk: the 20:19 test fought all of stage 3 from 2 m under the floor.}
	EffectShader ink = Game.GetFormFromFile(ID_INK, "Skyrim.esm") as EffectShader
	ObjectReference hub = GetLinkedRef(Hub())
	Bool drawn = IsWeaponDrawn()
	If drawn
		Sheathe()                                 ; a drawn weapon's graph never sees the idles (the 17:48 test)
	EndIf
	Int r = RiseStart()
	String tried = RiseText(r) + ":" + RiseCurve
	If r != 0
		Rebuild3D(hub, "the rise " + RiseText(r))
		SetAngle(0.0, 0.0, FacePlayer())
		r = RiseStart()
		tried += "; on a fresh graph " + RiseText(r) + ":" + RiseCurve
		If r == 1
			Rebuild3D(hub, "left in Nocturnal's sunk Sleep")   ; standing on a fresh graph, never under the floor
			SetAngle(0.0, 0.0, FacePlayer())
			tried += "; a fresh graph again, he stands at once"
		ElseIf r == 2
			tried += "; he stands at once"
		EndIf
	EndIf
	Bool rising = r == 0
	LastLevitate = Utility.GetCurrentRealTime()
	LowFootTicks = 0
	SetAlpha(1.0, False)
	If ink
		ink.Play(self, 3.0)
	EndIf
	DarkBurst(self)
	String curve = ""
	Float feet = LowestFootZ() - GetPositionZ()
	Float t = RiseSpent
	Bool standing = !rising && aiNext != 2
	Float until = RISE_MAX
	If aiNext == 2
		until = FLOAT_AFTER
	EndIf
	While t < until && !standing
		Utility.Wait(0.25)
		t += 0.25
		feet = LowestFootZ() - GetPositionZ()
		curve += " " + (feet as Int)
		standing = aiNext != 2 && t >= RISE_MIN && feet >= STAND_FOOT
	EndWhile
	If aiNext != 2
		DarkBurst(self)
		DustAt(self)
		Debug.SendAnimationEvent(self, "IdleForceDefaultState")
		Utility.Wait(0.3)
	EndIf
	Debug.Trace("ZNC Zen: rises out of the ground for stage " + aiNext + " (the rise " + tried + "; then every 0.25 s:" + curve + "; weapon drawn before the idles " + drawn + ", now " + IsWeaponDrawn() + ", AI held " + AiHeld + ", in combat " + GetCombatState() + ")")
EndFunction

Int Function RiseStart()
	{Nocturnal's Enter and Rise (SureAI's Father), checked every 0.1 s. mt_behavior (read 2026-12-07): IdleNocturnalEnter
	 takes the root (MT_RootBehavior) into FurnitureState's Nocturnal sub-machine, which starts in Sleep (the Enter
	 clip held at its first frame, ~200 under his origin); IdleNocturnal_Rise leaves Sleep only (into the Enter clip, then
	 the IdleA hover loop); nothing leads back to Sleep, and IdleNocturnal_Exit goes to a state with no way out. So: under
	 the floor within RISE_SINK_WAIT (the Enter taken), then climbing within RISE_CLIMB_WAIT (the Rise taken), the Rise
	 sent again up to RISE_RESENDS times. Seen (alpha 1) once climbing, still under the floor. Returns 0 rising, 1 sunk
	 but still (the Rise not taken), 2 never sunk (the Enter not taken).}
	Float t0 = Utility.GetCurrentRealTime()
	Debug.SendAnimationEvent(self, "IdleNocturnalEnter")
	Debug.SendAnimationEvent(self, "IdleNocturnal_Rise")
	RiseCurve = ""
	Float low = 10000.0
	Float feet = 0.0
	Float w = 0.0
	While w < RISE_SINK_WAIT && low > RISE_SUNK
		Utility.Wait(0.1)
		w += 0.1
		feet = LowestFootZ() - GetPositionZ()
		RiseCurve += " " + (feet as Int)
		If feet < low
			low = feet
		EndIf
	EndWhile
	Int result = 2
	If low <= RISE_SUNK
		result = 1
		Int sends = 0
		While result == 1 && sends <= RISE_RESENDS
			w = 0.0
			While w < RISE_CLIMB_WAIT && result == 1
				Utility.Wait(0.1)
				w += 0.1
				feet = LowestFootZ() - GetPositionZ()
				RiseCurve += " " + (feet as Int)
				If feet < low
					low = feet
				ElseIf feet > low + RISE_CLIMB
					result = 0
				EndIf
			EndWhile
			If result == 1 && sends < RISE_RESENDS
				Debug.SendAnimationEvent(self, "IdleNocturnal_Rise")
				RiseCurve += " (Rise again)"
			EndIf
			sends += 1
		EndWhile
	EndIf
	RiseFeet = low
	RiseSpent = Utility.GetCurrentRealTime() - t0
	If result == 0
		SetAlpha(1.0, False)                      ; the body still under the floor: seen from the climb's start
	EndIf
	Return result
EndFunction

String Function RiseText(Int aiResult)
	If aiResult == 0
		Return "taken"
	ElseIf aiResult == 1
		Return "sunk but still, the Rise not taken (feet " + (RiseFeet as Int) + ")"
	EndIf
	Return "refused, never sunk (feet " + (RiseFeet as Int) + ")"
EndFunction

Function Rebuild3D(ObjectReference akHub, String asWhy)
	{A fresh animation graph, unseen. Every rise from a graph that had fought on its feet took (stages 2 and 4, five
	 times on 2026-12-07); every rise from a graph a few seconds out of the stage-2 hover failed (18:35, 19:16, 20:19),
	 and the Nocturnal sub-machine has no way back to its Sleep start state (RiseStart). The Fog Wood's Lightborn rise
	 so from a freshly enabled actor. So his 3D, and with it his graph, is rebuilt (disable + enable, the console fix
	 that freed MQ16's Yuslan) under the floor, where a frame of him standing cannot be seen, and he is set on his circle
	 again. His OnUnload (ResetFight) and OnLoad are skipped (InRebuild), his tick and swing events set again here.}
	Rebuilding = True
	RebuildAt = Utility.GetCurrentRealTime()
	Bool ghost = IsGhost()
	StopTranslation()
	Disable(False)
	If akHub
		MoveTo(akHub, 0.0, 0.0, REBUILD_BELOW, False)
	EndIf
	Enable(False)
	Float w = 0.0
	While !Is3DLoaded() && w < 3.0
		Utility.Wait(0.1)
		w += 0.1
	EndWhile
	SetAlpha(0.0, False)
	EnableAI(True)
	SetGhost(ghost)
	SetRestrained(True)
	SetDontMove(False)
	RegisterForAnimationEvent(self, "weaponSwing")
	RegisterForAnimationEvent(self, "weaponLeftSwing")
	NoGlow()
	If akHub
		MoveTo(akHub, 0.0, 0.0, 0.0, False)
	EndIf
	Utility.Wait(REBUILD_SETTLE)                  ; the new graph's first updates before its first event
	If Stage < 5
		RegisterForSingleUpdate(TICK)             ; a tick that found no 3D while he was disabled did not register again
	EndIf
	Debug.Trace("ZNC Zen: a fresh graph (" + asWhy + "): 3D back after " + w + " s, in all " + (Utility.GetCurrentRealTime() - RebuildAt) + " s; feet " + ((LowestFootZ() - GetPositionZ()) as Int) + " over his origin, weapon drawn " + IsWeaponDrawn() + ", in combat " + GetCombatState())
EndFunction

Bool Function InRebuild()
	{Inside Rebuild3D's window this launch (real time restarts at 0 on a new launch, a save keeps the flag).}
	Float now = Utility.GetCurrentRealTime()
	Return Rebuilding && now >= RebuildAt && now - RebuildAt < REBUILD_WINDOW
EndFunction

ObjectReference[] Function BlackMagic(ObjectReference akHub)
	{Tendrils of black magic over his circle: five FXNecroTendrilRings, his centre and four round it at TENDRIL_RING,
	 each on the floor under it.}
	ObjectReference[] made = new ObjectReference[5]
	Form ring = Game.GetFormFromFile(ID_TENDRILS, "Skyrim.esm")
	If !ring || !akHub
		Return made
	EndIf
	Int i = 0
	While i < 5
		Float ox = 0.0
		Float oy = 0.0
		If i > 0
			Float a = 45.0 + 90.0 * (i - 1)
			ox = TENDRIL_RING * Math.Sin(a)
			oy = TENDRIL_RING * Math.Cos(a)
		EndIf
		Float oz = FloorOffset(akHub, ox, oy)
		ObjectReference t = akHub.PlaceAtMe(ring, 1, False, True)
		If t
			t.SetPosition(akHub.GetPositionX() + ox, akHub.GetPositionY() + oy, akHub.GetPositionZ() + oz)
			t.EnableNoWait(True)
			made[i] = t
		EndIf
		i += 1
	EndWhile
	Return made
EndFunction

Function ClearDark(ObjectReference[] akDark)
	Int i = 0
	While i < akDark.Length
		If akDark[i]
			akDark[i].DisableNoWait(True)
			akDark[i].Delete()
		EndIf
		i += 1
	EndWhile
EndFunction

Function DarkBurst(ObjectReference akAt)
	Form burst = Game.GetFormFromFile(ID_DARK_BURST, "Skyrim.esm")
	If burst && akAt
		akAt.PlaceAtMe(burst)
	EndIf
EndFunction

Function HoldAI(Bool abHold, String asWhy)
	{His AI back on for good (the defeat, a reset). Stage 2's hold and release are Bind and Unbind.}
	If abHold == AiHeld
		Return
	EndIf
	AiHeld = abHold
	EnableAI(!abHold)
	Debug.Trace("ZNC Zen: AI held " + abHold + " (" + asWhy + "), in combat " + GetCombatState())
EndFunction

Function KeepCombat()
	{TrueHUD keeps his boss bar only while his combat lasts (it drops the bar the moment combat ends, and a combat start
	 while the old bar fades adds nothing: its source, HUDHandler TESCombatEvent). Combat that lapses is started again
	 BAR_FADE after it ended (RejoinCombat).}
	Int combatNow = GetCombatState()
	If combatNow != LastCombat
		Debug.Trace("ZNC Zen: combat state " + LastCombat + " -> " + combatNow + " (stage " + Stage + ", AI held " + AiHeld + ")")
		If combatNow == 0
			LapseAt = Utility.GetCurrentRealTime()
		EndIf
		LastCombat = combatNow
	EndIf
	Actor p = Game.GetPlayer()
	If combatNow != 0 || IsDead() || IsBleedingOut() || p.IsDead() || GetDistance(p) > 4000.0
		Return
	EndIf
	If Utility.GetCurrentRealTime() - LapseAt < BAR_FADE
		Return                                    ; TrueHUD would ignore it: his old bar is still fading
	EndIf
	CombatDrops += 1
	RejoinCombat("lapsed " + CombatDrops)
EndFunction

Function Sheathe()
	{Nocturnal's idles are a wildcard of the movement graph's root (mt_behavior MT_RootBehavior), which runs only
	 sheathed: a drawn weapon's graph never sees them. Called unbound (Unbind: AI on, out of combat), when
	 SheatheWeapon works (the 16:20 build); with his AI held neither it nor 0_master's own Unequip did anything (the
	 17:48 and 18:09 tests), and in combat his AI keeps the weapon out. Unequip once more if it has not gone.}
	If !IsWeaponDrawn()
		Return
	EndIf
	SheatheWeapon()
	Float w = 0.0
	While IsWeaponDrawn() && w < 2.0
		Utility.Wait(0.2)
		w += 0.2
	EndWhile
	If IsWeaponDrawn()
		Debug.SendAnimationEvent(self, "Unequip")  ; 0_master's own sheathe event
		Utility.Wait(1.0)
		w += 1.0
	EndIf
	Debug.Trace("ZNC Zen: sheathed " + !IsWeaponDrawn() + " after " + w + " s (AI held " + AiHeld + ")")
EndFunction

Function Defeat()
	If Stage >= 5
		Return
	EndIf
	Busy = True
	Stage = 5
	Hovering = False
	; curator 2026-12-07 night: "as soon as Zens health reaches 0 he teleports to the spot to rise up and explode, during
	; this he says his death dialog", "immediately teleports with the black smoke effect already used"; after the 22:08
	; test: "his death animation still plays after dialog I want it at the same time as the nocturnal rise and he still
	; needs to explode". So: the shifts' smoke at once; everything the fight left goes to the cleanup worker (cleared
	; here one by one, with the tendrils' ground probes, they held him 9 s in that test, his words already over); his
	; words start with Nocturnal's rise (DeathRise) and the explosion comes on his last word (DeathBlast).
	Float fell = Utility.GetCurrentRealTime()
	VanishStart()
	SetGhost(True)
	GlobalVariable ready = Game.GetFormFromFile(ID_BARK_READY, PLUGIN) as GlobalVariable
	If ready
		ready.SetValue(0.0)                       ; no combat line from here on (BarkTick, SayLine refuse stage 5 too)
	EndIf
	DoomMotes()                                   ; the ward of blades off him: in the 22:08 test it was back on him
	DoomEchoes()                                  ; in the air (a tick still placing it); WorkGen: a worker drops what
	DoomSummons()                                 ; it places
	CleanupAsync("his death")
	Music(0, False)
	ObjectReference hub = GetLinkedRef(Hub())
	Float left = VANISH_FADE - (Utility.GetCurrentRealTime() - fell)
	If left > 0.0
		Utility.Wait(left)
	EndIf
	Debug.Trace("ZNC Zen: vanishes at 0 Health (" + ((Utility.GetCurrentRealTime() - fell) as Int) + " s)")
	DeathRise(hub, fell)                          ; on his circle, up in the air with his last words, the explosion
	Music(MUSIC_FINALE, False)                    ; the track's last hit, once, as he dies
	SetGhost(False)
	GlobalVariable beaten = Game.GetFormFromFile(ID_DEFEATED, PLUGIN) as GlobalVariable
	If beaten
		beaten.SetValue(1.0)
	EndIf
	GetActorBase().SetEssential(False)
	StopTranslation()                             ; out of the float: gravity back the moment he dies, so he drops
	Hovering = False
	SetDontMove(False)
	SetRestrained(False)
	SetMotionType(1)                              ; Motion_Dynamic (SureAI's Father fight; 7 is refused)
	Kill(Game.GetPlayer())
	Debug.Trace("ZNC Zen: defeated, " + ((Utility.GetCurrentRealTime() - fell) as Int) + " s after his Health ran out")
	If RetiredN > 0
		RegisterForSingleUpdate(TICK * 4.0)       ; the bodies still waiting to be deleted (Retire)
	EndIf
	Utility.Wait(2.5)
	If hub
		Debug.Trace("ZNC Zen: his body lies " + ((GetPositionZ() - hub.GetPositionZ()) as Int) + " over his circle, 2.5 s after the kill (dead " + IsDead() + ")")
	EndIf
EndFunction

Function DeathRise(ObjectReference akHub, Float afFell)
	{Curator 2026-12-07 night: "have him disappear like at the end of stage 1, then rise up in the air and explode in
	 white and black light, then dropping to the floor". Defeat has begun the vanish; here, unseen, out of his
	 bleedout and set on his circle; his last words begin as he comes up out of the floor in Nocturnal's rise (after the
	 22:08 test: "at the same time as the nocturnal rise"), on up under Malphas' arm (stage 2's Rise); the ink gathers
	 on him there, and on his last word he explodes (DeathBlast). Defeat then kills him with gravity back, so his body
	 drops to the floor.}
	SetNoBleedoutRecovery(False)
	RestoreActorValue("Health", 100000.0)         ; a ghost: nothing harms him again
	Unbind("the death")
	Float w = 0.0
	While IsBleedingOut() && w < 1.5
		Utility.Wait(0.2)
		w += 0.2
	EndWhile
	If IsBleedingOut()
		Debug.SendAnimationEvent(self, "bleedOutStop")
		Utility.Wait(0.5)
	EndIf
	Sheathe()                                     ; Nocturnal's idles want a sheathed graph
	If akHub
		MoveTo(akHub, 0.0, 0.0, 0.0, False)
	EndIf
	Utility.Wait(0.5)
	Debug.SendAnimationEvent(self, "IdleForceDefaultState")
	SetAngle(0.0, 0.0, FacePlayer())
	Utility.Wait(UNSEEN)
	Float wordsAt = LastWords()                   ; with the rise
	Float risen = wordsAt - afFell
	RiseFromGround(2)                             ; out of the floor, seen from the clip's first frame
	Rise()                                        ; on up to where Malphas' statue points (no bob after stage 2)
	Float gather = Utility.GetCurrentRealTime()
	EffectShader ink = Game.GetFormFromFile(ID_INK, "Skyrim.esm") as EffectShader
	If ink
		ink.Play(self, DEATH_GATHER + BURST_WORDS_MAX)
	EndIf
	DarkBurst(self)
	Float chest = NetImmerse.GetNodeWorldPositionZ(self, "NPC Spine2 [Spn2]", False) - GetPositionZ()
	If chest < 40.0 || chest > 220.0
		chest = 110.0
	EndIf
	Form marker = Game.GetFormFromFile(0x000034, "Skyrim.esm")                                       ; XMarkerHeading
	ObjectReference at = PlaceAtMe(marker, 1, False, False)
	If at
		at.MoveTo(self, 0.0, 0.0, chest, False)
	EndIf
	; what the fight leaves on him, while the words run on (each call waits on the game: never before the rise)
	SetActorValue("Aggression", 0.0)
	StopCombatAlarm()
	LightPower(False)
	NoGlow()
	DressFirst("defeat")                          ; his loot, whatever a save had him in
	; the explosion on his last word: the ink's gather at least, never more than BURST_WORDS_MAX past it
	Float now = Utility.GetCurrentRealTime()
	Float until = gather + DEATH_GATHER
	Float wordsEnd = wordsAt + FINAL_LINE_LEN
	If wordsEnd > until
		until = wordsEnd
	EndIf
	If until > gather + DEATH_GATHER + BURST_WORDS_MAX
		until = gather + DEATH_GATHER + BURST_WORDS_MAX
	EndIf
	If until > now
		Utility.Wait(until - now)
	EndIf
	If ink
		ink.Stop(self)                            ; the black gathered on him goes up with the explosion
	EndIf
	Int bursts = 0
	If at
		bursts = DeathBlast(at)
	EndIf
	Debug.Trace("ZNC Zen: the death: out of bleedout after " + w + " s, his words and the rise " + risen + " s after his Health ran out, " + ((GetPositionZ() - akHub.GetPositionZ()) as Int) + " over his circle; " + bursts + " bursts (Arcane Cross's from his chest at " + (chest as Int) + ", smoke round it) " + (Utility.GetCurrentRealTime() - wordsAt) + " s after his last words began")
EndFunction

Float Function LastWords()
	{His last words, as the recording itself played on him (the dialogue line came unvoiced in bleedout: the 20:16 and
	 21:36 tests), its text as a notification. Returns when they began.}
	Sound words = Game.GetFormFromFile(ID_FINAL_SOUND, PLUGIN) as Sound
	Int played = 0
	If words
		played = words.Play(self)
	EndIf
	Debug.Notification("When the Keepers smile at you... remember me. I was the First. You will not be the last.")
	Debug.Trace("ZNC Zen: his last words (sound " + words + ", instance " + played + ")")
	Return Utility.GetCurrentRealTime()
EndFunction

Function BurstDir(Int i, Int aiCount)
	{BurstV = point i of aiCount spread over a sphere (a golden-angle spiral).}
	If !BurstV
		BurstV = new Float[3]
	EndIf
	Float z = 1.0 - 2.0 * (i + 0.5) / aiCount
	Float r = Math.Sqrt(1.0 - z * z)
	Float a = i * 137.508
	BurstV[0] = r * Math.Sin(a)
	BurstV[1] = r * Math.Cos(a)
	BurstV[2] = z
EndFunction

Int Function DeathBlast(ObjectReference akAt)
	{His explosion (curator 2026-12-07 night: "explode in white and black light"; after the 23:04 test: "use the spell
	 effect for Arcane Cross"; after the next: "it needs to burst from Zen in the air not on the floor below him"):
	 Arcane Cross's explosion (Ghostlight's _BL_ExpFlare, Grand Cross 0x86C's impact) bursting from his chest where he
	 floats, and the dragon priest's black smoke bursts on a sphere round it. OnZenBurst deletes the marker in its own
	 thread. Before: the same flare on the floor under him (one build); a white flash (LIGH 0xE9F) with Enderal's
	 Shatter Soul burst redrawn in white (EXPL 0xEB0), seen as the room lighting up white (23:04); the fight's motes
	 thrown out (22:08), the same; three explosion copies drawn as purple and blue boxes (21:36).}
	Form cross = Game.GetFormFromFile(ID_CROSS_BURST, HIEROPHANT)
	Form dark = Game.GetFormFromFile(ID_DARK_BURST, "Skyrim.esm")
	Int n = 0
	If cross
		akAt.PlaceAtMe(cross)                     ; at his chest: before the smoke loop moves the marker
		n += 1
	Else
		Debug.Trace("ZNC Zen: no Arcane Cross explosion (" + HIEROPHANT + " not loaded?)")
	EndIf
	Float ax = akAt.GetPositionX()
	Float ay = akAt.GetPositionY()
	Float az = akAt.GetPositionZ()
	Int i = 0
	While i < BLAST_DARK && dark
		BurstDir(i, BLAST_DARK)
		Float dx = BurstV[0] * BLAST_DARK_REACH   ; read before any native call
		Float dy = BurstV[1] * BLAST_DARK_REACH
		Float dz = BurstV[2] * BLAST_DARK_REACH
		akAt.SetPosition(ax + dx, ay + dy, az + dz)
		akAt.PlaceAtMe(dark)
		n += 1
		i += 1
	EndWhile
	BurstMark = akAt
	RegisterForModEvent("ZNC_ZenBurst", "OnZenBurst")
	SendModEvent("ZNC_ZenBurst")
	Return n
EndFunction

Event OnZenBurst(String asEventName, String asStrArg, Float afNumArg, Form akSender)
	{The explosion's marker deleted once its bursts are under way (explosions end by themselves; a marker, no actor:
	 no Retire).}
	ObjectReference mark = BurstMark
	BurstMark = None
	Utility.Wait(5.0)
	If mark
		mark.Delete()
	EndIf
	Debug.Trace("ZNC Zen: his death's explosion marker deleted")
EndEvent

Function ResetFight()
	{The player left mid-fight: everything as it was, and he waits again (no intro the second time).}
	Bool floated = Stage == 2
	Hovering = False
	ClearSummons()
	ClearEchoes()
	ClearMotes()
	HoldAI(False, "reset")
	Stage = 0
	Busy = False
	Rushing = False
	StopTranslation()
	If floated
		Debug.SendAnimationEvent(self, "IdleForceDefaultState")
		SetMotionType(1)                          ; gravity back, as SureAI's Father fight ends its float (7 is refused)
	EndIf
	SetDontMove(False)
	SetRestrained(False)
	SetGhost(False)
	SetAlpha(1.0, False)
	NoGlow()
	StopCombat()
	SetActorValue("Aggression", 0.0)
	RestoreActorValue("Health", 100000.0)
	Hierophant(False)
	LightPower(False)
	Speed(100.0)
	Blade(True)
	Shield(True)
	GetActorBase().SetEssential(True)
	MoveToMyEditorLocation()
	Music(0, False)
	Debug.Trace("ZNC Zen: the fight reset (the player left)")
EndFunction

; ---- stage 2: the float

Function Rise()
	{From the floor (RiseFromGround has him coming out of it in Nocturnal's rise) up to where Malphas' statue points:
	 keyframed (no gravity, as SureAI's Father fight floats the Father), held in place (no walk), one slow TranslateTo,
	 then a gentle bob that keeps a translation running and faces the player. He rises unbound (AI on, restrained);
	 Shift holds his AI once he is up (Bind).}
	ObjectReference hub = GetLinkedRef(Hub())
	If !hub
		Return
	EndIf
	FloatX = hub.GetPositionX()
	FloatY = hub.GetPositionY() + FLOAT_DY
	FloatZ = hub.GetPositionZ() + FLOAT_DZ
	Hovering = False
	SetDontMove(True)                             ; his AI walked him through the air (curator 2026-12-05)
	SetMotionType(4)                              ; Motion_Keyframed
	Float z0 = GetPositionZ()
	TranslateTo(FloatX, FloatY, FloatZ, 0.0, 0.0, FacePlayer(), RISE_SPEED, 90.0)
	Utility.Wait(0.5)
	Float waited = 0.5
	Float need = FLOAT_DZ / RISE_SPEED + 1.5
	While waited < need && GetPositionZ() < FloatZ - 4.0 && !IsDead()
		Utility.Wait(0.25)
		waited += 0.25
	EndWhile
	Float chest = NetImmerse.GetNodeWorldPositionZ(self, "NPC Spine2 [Spn2]", False)
	Debug.Trace("ZNC Zen: floats " + ((GetPositionZ() - hub.GetPositionZ()) as Int) + " over his circle after " + waited + " s; feet " + ((LowestFootZ() - GetPositionZ()) as Int) + " over his origin, chest " + ((chest - ARM_Z) as Int) + " from the arm's line")
	Hovering = True
	BobHigh = False
	BobLeg()
EndFunction

Function Levitate(String asWhy)
	{Nocturnal's hover, the way SureAI's Father fight sends it (IdleNocturnalEnter + IdleNocturnal_Rise): unbound and
	 sheathed first (his graph takes neither with his AI off or a weapon drawn), hidden while the Enter clip has his
	 body under his origin, then seen rising into the hover loop; his AI off again to hold it (Bind), and his combat
	 back for the boss bar (RejoinCombat). Only in the air (a lost hover, a loaded save): the ground rise is
	 RiseFromGround's.}
	LastLevitate = Utility.GetCurrentRealTime()
	LowFootTicks = 0
	Unbind(asWhy)
	Sheathe()
	SetAlpha(0.0, False)
	Debug.SendAnimationEvent(self, "IdleNocturnalEnter")
	Debug.SendAnimationEvent(self, "IdleNocturnal_Rise")
	Utility.Wait(RISE_HIDDEN)
	SetAlpha(1.0, True)
	Utility.Wait(1.5)                             ; into the hover before his AI holds the pose
	Debug.Trace("ZNC Zen: levitates (" + asWhy + "; weapon drawn " + IsWeaponDrawn() + ", feet " + ((LowestFootZ() - GetPositionZ()) as Int) + " over his origin)")
	Bind(asWhy)
	RejoinCombat(asWhy)
	LastLevitate = Utility.GetCurrentRealTime()
EndFunction

Function KeepLevitating(Float afNow)
	{The hover lost (his combat AI drew, which leaves the hover's graph, or the pose fell back to standing): Nocturnal's
	 rise again, at most every RELEVITATE_EVERY seconds. Each one is traced with its reason.}
	If afNow - LastLevitate < RELEVITATE_EVERY
		Return
	EndIf
	String why = ""
	Float feet = LowestFootZ() - GetPositionZ()
	If IsWeaponDrawn()
		why = "his weapon was drawn"
	ElseIf feet < HOVER_MIN_FOOT
		LowFootTicks += 1
		If LowFootTicks >= 2
			why = "standing pose, feet " + (feet as Int) + " over his origin"
		EndIf
	Else
		LowFootTicks = 0
	EndIf
	If why != "" && Relevitations < RELEVITATE_MAX
		Relevitations += 1
		Levitate(why + ", " + Relevitations + " of " + RELEVITATE_MAX)
	ElseIf why != "" && Relevitations == RELEVITATE_MAX
		Relevitations += 1
		Debug.Trace("ZNC Zen: the hover lost again (" + why + "); no more re-levitation this stage")
	EndIf
EndFunction

Float Function LowestFootZ()
	{The lower of his two foot nodes' world Z (SKSE NetImmerse; Fog Wood's helper); his own Z when he has neither. The
	 Nocturnal idles carry the whole skeleton off his origin, so this is where his body really is.}
	Float l = NetImmerse.GetNodeWorldPositionZ(self, "NPC L Foot [Lft ]", False)
	Float r = NetImmerse.GetNodeWorldPositionZ(self, "NPC R Foot [Rft ]", False)
	If l == 0.0 && r == 0.0
		Return GetPositionZ()
	ElseIf l == 0.0
		Return r
	ElseIf r == 0.0 || l < r
		Return l
	EndIf
	Return r
EndFunction

Function BobLeg()
	If !Hovering || Stage != 2 || IsDead()
		Return
	EndIf
	BobHigh = !BobHigh
	Float bz = FloatZ
	If BobHigh
		bz = FloatZ + BOB
	EndIf
	TranslateTo(FloatX, FloatY, bz, 0.0, 0.0, FacePlayer(), BOB_SPEED, 60.0)
EndFunction

Function ResumeHover()
	{A save loaded (or the engine dropped him) mid stage 2: back up to the float point, levitating again (a loaded
	 save's graph stands).}
	If FloatZ <= 0.0
		ObjectReference hub = GetLinkedRef(Hub())
		If !hub
			Return
		EndIf
		FloatX = hub.GetPositionX()
		FloatY = hub.GetPositionY() + FLOAT_DY
		FloatZ = hub.GetPositionZ() + FLOAT_DZ
	EndIf
	ResumedAt = Utility.GetCurrentRealTime()
	SetGhost(True)
	SetDontMove(True)
	SetMotionType(4)
	Hovering = True
	TranslateTo(FloatX, FloatY, FloatZ, 0.0, 0.0, FacePlayer(), 300.0, 180.0)
	Debug.Trace("ZNC Zen: back to his float point")
	Levitate("back to his float point")
EndFunction

Function LeaveHover()
	{Out of the float, unseen (Shift has just vanished him): the pose to standing, gravity back (Motion_Dynamic, as
	 SureAI's Father fight ends its float; 7 is refused as invalid), free to move.}
	Hovering = False
	StopTranslation()
	Debug.SendAnimationEvent(self, "IdleForceDefaultState")  ; never IdleNocturnal_Exit: a state with no way out (RiseStart)
	SetMotionType(1)
	SetDontMove(False)
EndFunction

Function CallSecond()
	ObjectReference hub = GetLinkedRef(Hub())
	ActorBase b = Game.GetFormFromFile(ID_SECOND0 + Utility.RandomInt(0, 1), PLUGIN) as ActorBase
	Actor target = Game.GetPlayer()
	If !hub || !b || Living() >= TOTAL_CAP
		NextSecond = Utility.GetCurrentRealTime() + 2.0
		Return
	EndIf
	PickSpot(hub, target, SECOND_FAR)
	Actor m = hub.PlaceAtMe(b, 1, False, True) as Actor
	If !m
		Return
	EndIf
	m.MoveTo(hub, Spot[0], Spot[1], FloorOffset(hub, Spot[0], Spot[1]) + 10.0, False)
	m.Enable(True)
	Rise_FX(m)
	m.StartCombat(target)
	Second = m
	SecondHeard = False
	WardBackAt = 0.0
	Ward(m)
	Bark(LINE_SUMMON)
	Debug.Trace("ZNC Zen: calls a Second of the Unsent (" + (SecondsDown + 1) + " of " + SECONDS_TO_FALL + "), warded; the mote of night over bowl " + BlackAt)
EndFunction

; ---- stage 2: the motes and the ward

Function PlaceMotes()
	{Curator 2026-12-05: "8 white motes of light", "1 of them ... Black", over the hall's eight fire bowls (the
	 candle pedestals along the carpet; by the nave columns until the 17:48 test). A Second of the Unsent stands
	 warded but for a window after the player touches the mote of night (MoteTouched); it moves to another bowl
	 (MoveBlack). Faded in without waiting: Enable(True) holds the script for each fade (21 s for the sixteen).}
	If Stage >= 5
		Return
	EndIf
	ObjectReference hub = GetLinkedRef(Hub())
	Form white = Game.GetFormFromFile(ID_MOTE_WHITE, PLUGIN)
	Form glow = Game.GetFormFromFile(ID_MOTE_WHITE_LIGHT, PLUGIN)
	If !hub || !white
		Debug.Trace("ZNC Zen: no motes (" + hub + ", " + white + ")")
		Return
	EndIf
	ClearMotes()
	MoteRefs = new ObjectReference[8]
	MoteGlows = new ObjectReference[8]
	Int i = 0
	While i < MOTES
		MoteRefs[i] = PlaceMote(hub, i, white, MOTE_WHITE_SCALE)
		If glow
			MoteGlows[i] = PlaceMote(hub, i, glow, 1.0)
		EndIf
		i += 1
	EndWhile
	BlackAt = -1
	If Stage >= 5
		ClearMotes()                              ; his death came while they were placed
		Return
	EndIf
	MoveBlack()
EndFunction

ObjectReference Function PlaceMote(ObjectReference akHub, Int aiBowl, Form akBase, Float afScale)
	Float dz = MoteSpot(aiBowl)
	Float dx = Spot[0]                            ; read before any native call: PickSpot shares Spot
	Float dy = Spot[1]
	ObjectReference m = akHub.PlaceAtMe(akBase, 1, False, True)
	If m
		m.SetPosition(akHub.GetPositionX() + dx, akHub.GetPositionY() + dy, akHub.GetPositionZ() + dz + MOTE_HEIGHT)
		If afScale != 1.0
			m.SetScale(afScale)
		EndIf
		m.EnableNoWait(True)
	EndIf
	Return m
EndFunction

Float Function MoteSpot(Int aiBowl)
	{Spot = fire bowl aiBowl's (dx, dy) from his hub (2170, -6580, 1482.6); returns the bowl's origin height over the
	 hub. The eight WinterholdPit01 candle pedestals flanking the carpet (the hall's copies FF6-FFD), 0-3 south row
	 and 4-7 north row, each west to east; zen.py check_motes asserts this table against the hall's YAML.}
	If aiBowl == 0
		Spot[0] = -1370.0
		Spot[1] = -148.0
		Return 5.4
	ElseIf aiBowl == 1
		Spot[0] = -1018.0
		Spot[1] = -144.0
		Return -14.6
	ElseIf aiBowl == 2
		Spot[0] = -734.0
		Spot[1] = -144.0
		Return -14.6
	ElseIf aiBowl == 3
		Spot[0] = -442.0
		Spot[1] = -144.0
		Return -14.6
	ElseIf aiBowl == 4
		Spot[0] = -1370.0
		Spot[1] = 160.0
		Return 5.4
	ElseIf aiBowl == 5
		Spot[0] = -1018.0
		Spot[1] = 144.0
		Return -14.6
	ElseIf aiBowl == 6
		Spot[0] = -731.0
		Spot[1] = 147.0
		Return -15.6
	EndIf
	Spot[0] = -441.3
	Spot[1] = 147.7
	Return -15.9
EndFunction

Function MoveBlack()
	{The mote of night to another bowl (each Second slain, each ward's return, and every MOTE_MOVE_EVERY s while the
	 ward stands); the mote of light over that bowl goes out, the one it left comes back. The mote is the activator
	 ID_NIGHT_ACTI (touched with the activate key), bound to him here.}
	ObjectReference hub = GetLinkedRef(Hub())
	Form black = Game.GetFormFromFile(ID_NIGHT_ACTI, PLUGIN)
	Form glow = Game.GetFormFromFile(ID_MOTE_BLACK_LIGHT, PLUGIN)
	NextMoteMove = Utility.GetCurrentRealTime() + MOTE_MOVE_EVERY
	If !hub || !black || !MoteRefs
		Return
	EndIf
	Int was = BlackAt
	Int pick = Utility.RandomInt(0, MOTES - 1)
	If pick == was
		pick = (pick + Utility.RandomInt(1, MOTES - 1)) % MOTES
	EndIf
	If was >= 0
		Shine(was, True)
	EndIf
	DropRef(BlackMote)
	DropRef(BlackLight)
	BlackLight = None
	BlackMote = PlaceMote(hub, pick, black, MOTE_BLACK_SCALE)
	ZNC_NightMoteScript touch = BlackMote as ZNC_NightMoteScript
	If touch
		touch.Bind(self)
	EndIf
	If glow
		BlackLight = PlaceMote(hub, pick, glow, 1.0)
	EndIf
	Shine(pick, False)
	BlackAt = pick
	If was >= 0
		DarkBurst(BlackMote)
	EndIf
	Debug.Trace("ZNC Zen: the mote of night over bowl " + pick + " (was " + was + "), bound " + (touch != None))
EndFunction

Function Shine(Int aiBowl, Bool abOn)
	If MoteRefs && MoteRefs[aiBowl]
		If abOn
			MoteRefs[aiBowl].EnableNoWait(True)
		Else
			MoteRefs[aiBowl].DisableNoWait(True)
		EndIf
	EndIf
	If MoteGlows && MoteGlows[aiBowl]
		If abOn
			MoteGlows[aiBowl].EnableNoWait(True)
		Else
			MoteGlows[aiBowl].DisableNoWait(True)
		EndIf
	EndIf
EndFunction

Function MoteTouched(ObjectReference akMote)
	{The player touched the mote of night with the activate key (ZNC_NightMoteScript; curator 2026-12-06: "properly
	 interacted with not simply walked near"): a warded Second's ward breaks for WARD_WINDOW s (BreakWard).}
	If akMote != BlackMote || (Stage != 2 && Stage != 4) || Busy || IsDead() || akMote.IsDisabled()
		Debug.Trace("ZNC Zen: a mote of night touched that is not the live one (" + akMote + ", live " + BlackMote + ", stage " + Stage + ")")
		Return
	EndIf
	Actor held = WardHolder()
	If !SecondWarded || !held || held.IsDead()
		Debug.Notification("The mote of night stirs. No ward stands.")
		Return
	EndIf
	BreakWard(Game.GetPlayer())
EndFunction

Function Ward(Actor akSecond)
	{Curator 2026-12-05: a Second "is immune to all damage" (a ghost) with Dark Hierophant's swords round it until the
	 player touches the mote of night.}
	If akSecond == self && Stage >= 5
		Return                                    ; his death has begun
	EndIf
	akSecond.SetGhost(True)
	Spell ward = Game.GetFormFromFile(ID_WARD_SPEL, PLUGIN) as Spell
	If ward
		SetWardArt()
		akSecond.AddSpell(ward, False)
	EndIf
	SecondWarded = True
	If akSecond == self
		If !ZenWardHinted
			ZenWardHinted = True
			Debug.Notification("Blades of light ward Zen himself. Touch the mote of night.")
		EndIf
	ElseIf !WardHinted
		WardHinted = True
		Debug.Notification("Blades of light ward the Second of the Unsent. Touch the mote of night.")
	EndIf
EndFunction

Function BreakWard(Actor akPlayer)
	SecondWarded = False
	Spell ward = Game.GetFormFromFile(ID_WARD_SPEL, PLUGIN) as Spell
	Actor held = WardHolder()
	If held
		held.SetGhost(False)
		If ward
			held.RemoveSpell(ward)
		EndIf
	EndIf
	Spell night = Game.GetFormFromFile(ID_NIGHT_SPEL, PLUGIN) as Spell
	If night
		akPlayer.AddSpell(night, False)
	EndIf
	DarkBurst(BlackMote)
	BlackMote.DisableNoWait(True)
	If BlackLight
		BlackLight.DisableNoWait(True)
	EndIf
	WardBackAt = Utility.GetCurrentRealTime() + WARD_WINDOW
	Debug.Notification("The ward of blades breaks. Strike now!")
	Debug.Trace("ZNC Zen: the player touched the mote of night over bowl " + BlackAt + ": the ward of " + held + " (stage " + Stage + ") breaks for " + WARD_WINDOW + " s")
	If !SecondHeard
		SecondHeard = True                        ; his line once per Second, not at every window
		SayLine(LINE_WARD)
		NextBark = Utility.GetCurrentRealTime() + BARK_EVERY
	EndIf
EndFunction

Function SetWardArt()
	{Penance Aura's swords (Ghostlight's _BL_BladesCloakFanInFX 0x85A) on the ward's effect, by SKSE: this plugin does
	 not master Ghostlight, and the swap is not saved (set again on load and before each ward).}
	MagicEffect fx = Game.GetFormFromFile(ID_WARD_MGEF, PLUGIN) as MagicEffect
	Art blades = Game.GetFormFromFile(ID_SWORDS_ART, HIEROPHANT) as Art
	If fx && blades && fx.GetHitEffectArt() != blades
		fx.SetHitEffectArt(blades)
	EndIf
EndFunction

Function ClearMotes()
	Int i = 0
	If MoteRefs
		While i < MoteRefs.Length
			DropRef(MoteRefs[i])
			MoteRefs[i] = None
			i += 1
		EndWhile
	EndIf
	i = 0
	If MoteGlows
		While i < MoteGlows.Length
			DropRef(MoteGlows[i])
			MoteGlows[i] = None
			i += 1
		EndWhile
	EndIf
	DropRef(BlackMote)
	BlackMote = None
	DropRef(BlackLight)
	BlackLight = None
	BlackAt = -1
	SecondWarded = False
	WardBackAt = 0.0
	ZenWardSet = False
	Spell night = Game.GetFormFromFile(ID_NIGHT_SPEL, PLUGIN) as Spell
	If night
		Game.GetPlayer().RemoveSpell(night)
	EndIf
	Spell ownWard = Game.GetFormFromFile(ID_WARD_SPEL, PLUGIN) as Spell
	If ownWard && HasSpell(ownWard)
		RemoveSpell(ownWard)                      ; stage 4's ward on him (the callers set his ghost flag themselves)
	EndIf
EndFunction

Actor Function WardHolder()
	{Who the ward of blades is on: the Second of stage 2, Zen himself in stage 4.}
	If Stage == 4
		Return self
	EndIf
	Return Second
EndFunction

Function Stage4WardTick(Float afNow)
	{Curator 2026-12-07: "also add the mote mechanic to stage 4 and have the shield of swords on Zen". As stage 2's, on
	 him: the eight motes over the fire bowls, his ward of blades (a ghost: nothing harms him) until the player touches
	 the mote of night; WARD_WINDOW s to strike, then the blades return and the mote moves, and every MOTE_MOVE_EVERY s
	 while the ward stands. Placed once per stage 4 (ZenWardSet), so a save from before this build gets them too.}
	If Busy || Stage >= 5 || IsDead() || IsBleedingOut()
		Return
	EndIf
	If Busy || Stage >= 5                         ; again: the calls above wait on the game, and his death came in the
		Return                                    ; 22:08 test while one of them waited (the ward went back on him)
	EndIf
	If !ZenWardSet
		ZenWardSet = True
		SecondHeard = False                       ; his ward line once in stage 4
		PlaceMotes()
		WardBackAt = 0.0
		Ward(self)
		Debug.Trace("ZNC Zen: stage 4: the motes placed and the ward of blades on him; the mote of night over bowl " + BlackAt)
		Return
	EndIf
	If !SecondWarded && WardBackAt > 0.0 && afNow >= WardBackAt && Stage < 5
		WardBackAt = 0.0
		Ward(self)
		Spell gone = Game.GetFormFromFile(ID_NIGHT_SPEL, PLUGIN) as Spell
		If gone
			Game.GetPlayer().RemoveSpell(gone)
		EndIf
		MoveBlack()
		Debug.Notification("The blades of light return to Zen.")
		Debug.Trace("ZNC Zen: the window closes: he is warded again, the mote of night over bowl " + BlackAt)
	ElseIf SecondWarded && afNow >= NextMoteMove
		MoveBlack()
	EndIf
EndFunction

Function DropRef(ObjectReference akRef)
	If akRef as Actor
		Retire(akRef, False)
	ElseIf akRef
		akRef.Disable()
		akRef.Delete()
	EndIf
EndFunction

Function Retire(ObjectReference akRef, Bool abDust)
	{An actor out of the fight: out of combat and disabled now (in dust if it stands), deleted DELETE_GRACE later
	 (PurgeRetired, every tick). Never deleted at once (crash 2026-12-07 21:00:55, stage 2, Hall of the First: a ranged
	 Lost One's combat "find cover" search ran on the pathing thread after its actor was gone; its combat controller
	 looked up its own attacker handle, got nothing and read through it, SkyrimSE.exe+06ADD27, ID 37929 from ID 44397,
	 no null check. FreeSlot deleted a fallen one's body the moment its slot was reused, 3 s before.) A disabled
	 reference keeps its handle, so such a search finds its actor. The list is filled before the first native call:
	 Retire runs on several threads (the tick, the raise and cleanup workers).}
	If !akRef
		Return
	EndIf
	Float now = Utility.GetCurrentRealTime()
	If !Retired
		Retired = new ObjectReference[128]
		RetiredAt = new Float[128]
		RetiredN = 0
	EndIf
	Bool listed = RetiredN < Retired.Length
	If listed
		Retired[RetiredN] = akRef
		RetiredAt[RetiredN] = now
		RetiredN += 1
	EndIf
	Actor a = akRef as Actor
	If a && !a.IsDead()
		If abDust && !a.IsDisabled()
			DustAt(a)
		EndIf
		a.StopCombat()
	EndIf
	akRef.Disable()
	If !listed
		Debug.Trace("ZNC Zen: the retired list is full (" + RetiredN + "): " + akRef + " stays disabled, never deleted")
	EndIf
EndFunction

Function PurgeRetired(Float afNow)
	{Deletes the retired actors whose grace is over (or from an earlier launch: real time starts at 0 again). The list
	 is compacted before the first native call, then the picked ones are deleted.}
	If !Retired || RetiredN <= 0
		Return
	EndIf
	ObjectReference[] due = new ObjectReference[128]
	Int dueN = 0
	Int keep = 0
	Int i = 0
	Int n = RetiredN
	While i < n
		ObjectReference r = Retired[i]
		Float at = RetiredAt[i]
		If r && (afNow - at >= DELETE_GRACE || afNow < at)
			due[dueN] = r
			dueN += 1
		ElseIf r
			Retired[keep] = r
			RetiredAt[keep] = at
			keep += 1
		EndIf
		i += 1
	EndWhile
	i = keep
	While i < n
		Retired[i] = None
		i += 1
	EndWhile
	RetiredN = keep
	i = 0
	While i < dueN
		due[i].Delete()
		i += 1
	EndWhile
EndFunction

; ---- music

Function Music(Int aiWhich, Bool abForce)
	{His boss music (curator 2026-12-05, Synthezx's "Broken Spirit": stage 1 build-up, 2 intense, 3 build-up, 4 intense;
	 the finale's last hit as he falls; zen.py MUSIC, cut by 09-install-zen-music.py). The new type goes on the stack
	 before the old come off (its priority is higher, so it takes over at once); a type is removed before it is added, so
	 a load or a repeat never stacks it twice (Remove on a type not on the stack does nothing). 0 takes them all off.}
	If aiWhich == MusicOn && !abForce
		Return
	EndIf
	If aiWhich > 0
		MusicType mt = Game.GetFormFromFile(ID_MUSIC0 + aiWhich - 1, PLUGIN) as MusicType
		If mt
			mt.Remove()
			mt.Add()
		Else
			Debug.Trace("ZNC Zen: music " + aiWhich + " not found")
		EndIf
	EndIf
	Int i = 1
	While i <= MUSIC_FINALE
		If i != aiWhich
			MusicType old = Game.GetFormFromFile(ID_MUSIC0 + i - 1, PLUGIN) as MusicType
			If old
				old.Remove()
			EndIf
		EndIf
		i += 1
	EndWhile
	MusicOn = aiWhich
	Debug.Trace("ZNC Zen: music " + aiWhich)
EndFunction

; ---- loadout

Function Speed(Float afValue)
	If SpeedBoost != 0.0
		ModActorValue("SpeedMult", -SpeedBoost)       ; KeepSpeed's help off first, whatever ModActorValue modifies
		SpeedBoost = 0.0
	EndIf
	WantSpeed = afValue
	SetActorValue("SpeedMult", afValue)
	ModActorValue("CarryWeight", 1.0)                 ; SpeedMult only takes once the carry weight changes
	ModActorValue("CarryWeight", -1.0)
EndFunction

Function KeepSpeed()
	{No slow holds him (curator 2026-12-07: "can't be ... immobilized"): his SpeedMult never stays under SPEED_FLOOR of
	 his stage's speed. What a slow takes past that is added back (SpeedBoost) and handed back as the slow ends. Not in
	 stage 2 (he hovers).}
	If WantSpeed <= 0.0 || Stage == 2 || IsDead()
		Return
	EndIf
	Float now = GetActorValue("SpeedMult")
	Float raw = now - SpeedBoost                      ; what he would have without the help
	Float least = WantSpeed * SPEED_FLOOR
	Float need = 0.0
	If raw < least
		need = least - raw
	EndIf
	Float change = need - SpeedBoost
	If change > -1.0 && change < 1.0
		Return
	EndIf
	ModActorValue("SpeedMult", change)
	ModActorValue("CarryWeight", 1.0)
	ModActorValue("CarryWeight", -1.0)
	If SpeedBoost == 0.0 || need == 0.0
		Debug.Trace("ZNC Zen: SpeedMult " + (now as Int) + " of " + (WantSpeed as Int) + ": " + (change as Int) + " (held at " + (least as Int) + " at least)")
	EndIf
	SpeedBoost = need
EndFunction

Bool Function WantsBlade()
	Return !Busy && (Stage == 1 || Stage == 3 || Stage == 4)
EndFunction

Function Rearm(String asWhy)
	{A disarm dropped his blade: the dropped one taken back into his hands (never left for the player: Relentless has
	 one source, him), or a new one if none lies near.}
	Weapon sword = Game.GetFormFromFile(ID_SWORD, SWORD_PLUGIN) as Weapon
	If !sword || IsDead() || Stage >= 5
		Return
	EndIf
	String how = "kept"
	If GetItemCount(sword) == 0
		ObjectReference dropped = Game.FindClosestReferenceOfTypeFromRef(sword, self, 3000.0)
		If dropped && !dropped.IsDisabled()
			AddItem(dropped, 1, True)
			how = "picked up from the floor"
		Else
			AddItem(sword, 1, True)
			how = "none on the floor, a new one"
		EndIf
	EndIf
	If WantsBlade() && GetEquippedWeapon(False) != sword
		EquipItem(sword, False, True)
	EndIf
	Debug.Trace("ZNC Zen: rearmed (" + asWhy + "): his blade " + how + ", in his hand " + (GetEquippedWeapon(False) == sword))
EndFunction

Function ShakeOff(MagicEffect akEffect, Int aiKind)
	{A paralysis or grab on him is dispelled (PO3 lists the effect's live instances); tried for 0.3 s, since the event
	 can come before the effect is active.}
	Int n = 0
	Int tries = 0
	While tries < 4
		ActiveMagicEffect[] live = PO3_SKSEFunctions.GetActiveMagicEffects(self, akEffect)
		If live
			Int i = 0
			While i < live.Length
				If live[i]
					live[i].Dispel()
					n += 1
				EndIf
				i += 1
			EndWhile
		EndIf
		If n > 0
			tries = 4
		Else
			Utility.Wait(0.1)
			tries += 1
		EndIf
	EndWhile
	Debug.Trace("ZNC Zen: shook off " + akEffect.GetName() + " (archetype " + aiKind + "): " + n + " dispelled")
EndFunction

Function Blade(Bool abOn)
	Weapon sword = Game.GetFormFromFile(ID_SWORD, SWORD_PLUGIN) as Weapon
	If !sword
		Return
	EndIf
	If abOn
		EquipItem(sword, False, True)
	Else
		UnequipItem(sword, True, True)                ; abPreventEquip: his AI keeps to the spells
	EndIf
EndFunction

Function Shield(Bool abOn)
	Armor sh = Game.GetFormFromFile(ID_SHIELD, PLUGIN) as Armor
	If !sh
		Return
	EndIf
	If abOn
		If GetItemCount(sh) == 0
			AddItem(sh, 1, True)                      ; a save from before the shield was in his inventory
		EndIf
		EquipItem(sh, False, True)
	Else
		UnequipItem(sh, True, True)                   ; and his AI does not take it up again
	EndIf
EndFunction

Function Hierophant(Bool abOn)
	Int i = 0
	While i < 4
		Spell sp = Game.GetFormFromFile(HierophantID(i), HIEROPHANT) as Spell
		If sp
			If abOn
				AddSpell(sp, False)
			Else
				RemoveSpell(sp)
			EndIf
		EndIf
		i += 1
	EndWhile
	DropOrdinance()
EndFunction

Function DropOrdinance()
	{Out of his kit, also off a save's Zen: Ordinance of Light (0x821, its dome crashed the render thread) and Grand Cross
	 (0x86C, curator 2026-12-05).}
	Spell sp = Game.GetFormFromFile(0x821, HIEROPHANT) as Spell
	If sp
		RemoveSpell(sp)
	EndIf
	sp = Game.GetFormFromFile(0x86C, HIEROPHANT) as Spell
	If sp
		RemoveSpell(sp)
	EndIf
EndFunction

Function NoGlow()
	{Curator 2026-12-05: no purple glow on him. ZNC_ZenShader is never played now; this stops a copy a save carries.}
	EffectShader aura = Game.GetFormFromFile(ID_SHADER, PLUGIN) as EffectShader
	If aura
		aura.Stop(self)
	EndIf
EndFunction

Int Function HierophantID(Int aiIndex)
	{Kittytail's Dark Hierophant (Ghostlight.esl): 0-2 thrown, 3 the ward. Grand Cross is out (DropOrdinance).}
	If aiIndex == 0
		Return 0x869                                  ; Penance
	ElseIf aiIndex == 1
		Return 0x86A                                  ; Absolution
	ElseIf aiIndex == 2
		Return ID_RETRIBUTION                         ; Retribution: the light storm
	EndIf
	Return 0x828                                      ; Chains of Light
EndFunction

Function KeepStyle()
	If Stage < 1 || Stage > 4
		Return
	EndIf
	CombatStyle want = Game.GetFormFromFile(ID_STYLE0 + Stage - 1, PLUGIN) as CombatStyle
	ActorBase b = GetActorBase()
	If want && b.GetCombatStyle() != want
		b.SetCombatStyle(want)                        ; SKSE: not saved, so the tick re-applies it after a load
	EndIf
EndFunction

; ---- the dead, the Echoes, the light storms, the bolts

Function RaiseDead(Int aiCount, Int aiCap)
	FormList pool = Game.GetFormFromFile(ID_SUMMONS, PLUGIN) as FormList
	ObjectReference hub = GetLinkedRef(Hub())
	Actor target = GetCombatTarget()
	If !target
		target = Game.GetPlayer()
	EndIf
	If !pool || !hub || target.IsDead()
		Return
	EndIf
	Int made = 0
	Int c = 0
	Int gen = WorkGen
	While c < aiCount && LivingSummons() < aiCap && Living() < TOTAL_CAP && gen == WorkGen && !Busy
		Int slot = FreeSlot(Summons)
		If slot < 0
			c = aiCount
		Else
			ActorBase b = pool.GetAt(Utility.RandomInt(0, pool.GetSize() - 1)) as ActorBase
			Actor m = hub.PlaceAtMe(b, 1, False, True) as Actor
			If m
				PickSpot(hub, target, 200.0)
				m.MoveTo(hub, Spot[0], Spot[1], FloorOffset(hub, Spot[0], Spot[1]) + 20.0, False)
				m.SetDisplayName("Risen Predecessor", True)
				m.Enable(True)
				If gen != WorkGen || IsDead()
					DropRef(m)                        ; a shift or his death came during the fade
					c = aiCount
				Else
					Rise_FX(m)
					m.StartCombat(target)
					Summons[slot] = m
					made += 1
				EndIf
			EndIf
			c += 1
		EndIf
	EndWhile
	If made > 0
		Bark(LINE_SUMMON)
		Debug.Trace("ZNC Zen: raised " + made + " (" + LivingSummons() + " standing, " + Living() + " of his own in all)")
	EndIf
EndFunction

Function Rise_FX(Actor akRisen)
	EffectShader rise = Game.GetFormFromFile(0x075272, "Skyrim.esm") as EffectShader   ; ReanimateFXShader
	Sound riseSound = Game.GetFormFromFile(0x0983AC, "Skyrim.esm") as Sound           ; _00E_MagConjureReanimate (SOUN; 090BA0 is its descriptor)
	If rise
		rise.Play(akRisen, 4.0)
	EndIf
	If riseSound
		riseSound.Play(akRisen)
	EndIf
	DustAt(akRisen)
EndFunction

Function SummonEchoes(Int aiCount, Bool abBark)
	{2026-12-05: stage 3's Echoes never came ("Actor has no AI process" on each). They are now placed the way RaiseDead
	 places the dead, which always arrive (PlaceEcho), and one without 3D after ECHO_WAIT is traced and placed once more.}
	ActorBase eb = Game.GetFormFromFile(ID_ECHO, PLUGIN) as ActorBase
	Weapon blade = Game.GetFormFromFile(ID_ECHO_BLADE, PLUGIN) as Weapon
	ObjectReference hub = GetLinkedRef(Hub())
	Actor target = GetCombatTarget()
	If !target
		target = Game.GetPlayer()
	EndIf
	If !eb || !hub
		Debug.Trace("ZNC Zen: no Echo record or circle (" + eb + ", " + hub + ")")
		Return
	EndIf
	Int c = 0
	Int gen = WorkGen
	While c < aiCount && Living() < TOTAL_CAP
		Int slot = FreeSlot(Echoes)
		If slot >= 0
			Actor placed = PlaceEcho(eb, hub, target)
			If gen != WorkGen || IsDead()
				DropRef(placed)                       ; a shift or his death came during the fade
				Return
			EndIf
			Echoes[slot] = placed
		EndIf
		c += 1
	EndWhile
	Int i = 0
	While i < Echoes.Length
		Actor e2 = Echoes[i]
		If gen != WorkGen || IsDead()
			Return
		EndIf
		If e2 && !e2.IsDead()
			If !ArmEcho(e2, blade, target)
				Actor again = PlaceEcho(eb, hub, target)
				Echoes[i] = again
				If again && !ArmEcho(again, blade, target)
					Echoes[i] = None
				EndIf
			EndIf
		EndIf
		i += 1
	EndWhile
	Debug.Trace("ZNC Zen: " + LivingEchoes() + " Echoes stand")
	If abBark
		Bark(LINE_ECHOES)
	EndIf
EndFunction

Actor Function PlaceEcho(ActorBase akBase, ObjectReference akHub, Actor akTarget)
	Actor e = akHub.PlaceAtMe(akBase, 1, False, True) as Actor
	If !e
		Return None
	EndIf
	ZNC_ZenEchoScript echo = e as ZNC_ZenEchoScript
	If echo
		echo.Bind(self)                           ; it tells him when the player slays it (EchoSlain)
	EndIf
	PickSpot(akHub, akTarget, 200.0)
	e.MoveTo(akHub, Spot[0], Spot[1], FloorOffset(akHub, Spot[0], Spot[1]) + 20.0, False)
	e.Enable(True)
	DustAt(e)
	e.StartCombat(akTarget)
	Return e
EndFunction

Bool Function ArmEcho(Actor akEcho, Weapon akBlade, Actor akTarget)
	{Its blade once its 3D is in (the graph takes the hand type then: the Lightborn's lesson). False, traced and deleted,
	 when no 3D came.}
	Float waited = 0.0
	While !akEcho.Is3DLoaded() && waited < ECHO_WAIT
		Utility.Wait(0.1)
		waited += 0.1
	EndWhile
	If !akEcho.Is3DLoaded()
		Debug.Trace("ZNC Zen: an Echo has no 3D after " + waited + " s (disabled " + akEcho.IsDisabled() + ", dead " + akEcho.IsDead() + ", " + (GetDistance(akEcho) as Int) + " from him, cell " + akEcho.GetParentCell() + ")")
		Retire(akEcho, False)
		Return False
	EndIf
	If akBlade && akEcho.GetEquippedWeapon() != akBlade
		akEcho.EquipItem(akBlade, False, True)
	EndIf
	akEcho.SetActorValue("AttackDamageMult", ECHO_DAMAGE)
	akEcho.SetActorValue("WeaponSpeedMult", 1.3)
	akEcho.StartCombat(akTarget)
	Return True
EndFunction

Function AoeVolley(Int aiCount)
	{Retribution (Dark Hierophant, curator 2026-12-05: "use the AOE from stage 2", never the pentagrams): its rune
	 RemoteCast from AOE_HEIGHT above a spot onto the floor there; its impact leaves the light storm (hazard 000842,
	 8 s). The first lands on his target, the rest AOE_NEAR-AOE_FAR round it.}
	Actor target = GetCombatTarget()
	Spell sp = Game.GetFormFromFile(ID_RETRIBUTION, HIEROPHANT) as Spell
	Form empty = Game.GetFormFromFile(0x0B79FF, "Skyrim.esm")               ; FXEmptyActivator
	If !target || target.IsDead() || !sp || !empty || Busy
		Return
	EndIf
	LightKeyword()                                ; his storms never hurt him or his Echoes
	LightPower(True)
	ObjectReference[] marks = new ObjectReference[6]
	Float tx = target.GetPositionX()
	Float ty = target.GetPositionY()
	Float tz = target.GetPositionZ()
	Int i = 0
	While i < aiCount && i < 3 && Stage < 5
		Float ox = 0.0
		Float oy = 0.0
		If i > 0
			Float a = Utility.RandomFloat(0.0, 360.0)
			Float r = Utility.RandomFloat(AOE_NEAR, AOE_FAR)
			ox = r * Math.Sin(a)
			oy = r * Math.Cos(a)
		EndIf
		Float gz = GroundZ(tx + ox, ty + oy, tz)
		ObjectReference top = PlaceAtMe(empty, 1, False, False)
		ObjectReference ground = PlaceAtMe(empty, 1, False, False)
		If top && ground
			top.SetPosition(tx + ox, ty + oy, gz + AOE_HEIGHT)
			ground.SetPosition(tx + ox, ty + oy, gz)
			sp.RemoteCast(top, self, ground)
			marks[i * 2] = top
			marks[i * 2 + 1] = ground
		EndIf
		i += 1
		Utility.Wait(0.15)
	EndWhile
	Bark(LINE_RUPTURE)
	Utility.Wait(2.0)
	i = 0
	While i < marks.Length
		If marks[i]
			marks[i].Delete()
		EndIf
		i += 1
	EndWhile
EndFunction

Function BoltTick(Float afNow)
	{Stage 4 only (stage 2 casts nothing, curator 2026-12-05): a Dark Hierophant spell thrown by the script at his
	 target (the AI casts its own too), Penance or Retribution. Never Absolution (a beam: a script cast is a flicker).}
	If Stage != 4 || afNow < NextBolt || Rushing || IsBleedingOut()
		Return
	EndIf
	If PO3_SKSEFunctions.GetActorKnockState(self) != 0
		Return
	EndIf
	Actor target = GetCombatTarget()
	If !target
		target = Game.GetPlayer()
	EndIf
	If target.IsDead()
		Return
	EndIf
	Float d = GetDistance(target)
	If d < BOLT_MIN || d > BOLT_MAX || (target == Game.GetPlayer() && !HasLOS(target))
		Return
	EndIf
	Int pick = 0
	NextBolt = afNow + 9.0
	If Utility.RandomInt(0, 1) == 1
		pick = 2
	EndIf
	Spell sp = Game.GetFormFromFile(HierophantID(pick), HIEROPHANT) as Spell
	If sp && !IsDead() && !Busy
		LightKeyword()
		sp.Cast(self, target)
	EndIf
EndFunction

; ---- his own light: never at him, harder at the player

Function LightKeyword()
	{Retribution's rune (Ghostlight 0x805, its stagger 0x814) and the storm's hit (0x806, 0x807) get ZNC_ZenLight (PO3,
	 not saved: set again on load and before each storm), which his temper perk lands at 0 on him and his Echoes
	 (curator 2026-12-06: "THe Aoe on stage 3 also hurts Zen").}
	Keyword k = Game.GetFormFromFile(ID_LIGHT_KYWD, PLUGIN) as Keyword
	If !k
		Return
	EndIf
	LightTag(0x805, k)
	LightTag(0x814, k)
	LightTag(0x806, k)
	LightTag(0x807, k)
EndFunction

Function LightTag(Int aiId, Keyword akKey)
	MagicEffect fx = Game.GetFormFromFile(aiId, HIEROPHANT) as MagicEffect
	If fx && !fx.HasKeyword(akKey)
		PO3_SKSEFunctions.AddKeywordToForm(fx, akKey)
		Debug.Trace("ZNC Zen: " + fx.GetName() + " (Ghostlight " + aiId + ") is his own light now: " + fx.HasKeyword(akKey))
	EndIf
EndFunction

Function LightPower(Bool abOn)
	{The storm's Health damage (Ghostlight's _BL_OppressiveBarrierHazardDamage, effect 0) x LIGHT_MULT while his
	 stages 3 and 4 last, back to the record's LIGHT_HEALTH_BASE after (curator 2026-12-07: "AOE magic do more damage").
	 SKSE, not saved: set again on load. Kittytail's spell is shared, so it is never left raised.}
	Spell sp = Game.GetFormFromFile(LIGHT_SPELL, HIEROPHANT) as Spell
	If !sp
		Return
	EndIf
	MagicEffect hit = Game.GetFormFromFile(0x806, HIEROPHANT) as MagicEffect
	If sp.GetNthEffectMagicEffect(0) != hit
		Debug.Trace("ZNC Zen: the storm's first effect is not its Health damage; left alone")
		Return
	EndIf
	Float want = LIGHT_HEALTH_BASE
	If abOn
		want = LIGHT_HEALTH_BASE * LIGHT_MULT
	EndIf
	If sp.GetNthEffectMagnitude(0) != want
		sp.SetNthEffectMagnitude(0, want)
		Debug.Trace("ZNC Zen: his storm's Health damage " + want)
	EndIf
	LightOn = abOn
EndFunction

Int Function FightStage()
	Return Stage
EndFunction

; ---- the rest pose watchdog

Function PoseTick()
	{Stood in his skeleton's rest pose (the A-pose the curator saw after stage 2, 2026-12-06), held still: after
	 POSE_KICK s his graph's default state again (and his package), 2 s later a MoveTo onto himself, which rebuilds the
	 graph. Each kick traced with the pose.}
	If !Is3DLoaded() || IsBleedingOut() || PO3_SKSEFunctions.GetActorKnockState(self) != 0
		PoseTicks = 0
		Return
	EndIf
	If !PoseLast
		PoseLast = new Float[9]
	EndIf
	Float[] now = PoseNow()
	If !now
		Return
	EndIf
	Bool still = True
	Int i = 0
	While i < 9
		If Math.Abs(now[i] - PoseLast[i]) > POSE_STILL
			still = False
		EndIf
		PoseLast[i] = now[i]
		i += 1
	EndWhile
	If !still || !RestPose(now)
		PoseTicks = 0
		Return
	EndIf
	PoseTicks += 1
	Float held = PoseTicks * TICK
	If held >= POSE_KICK && PoseKicks == 0
		PoseKicks = 1
		Debug.Trace("ZNC Zen: in his rest pose " + held + " s (" + PoseText() + "): his graph's default state again")
		Debug.SendAnimationEvent(self, "IdleForceDefaultState")
		EvaluatePackage()
	ElseIf held >= POSE_KICK + 2.0 && PoseKicks == 1
		PoseKicks = 2
		Debug.Trace("ZNC Zen: still in his rest pose " + held + " s (" + PoseText() + "): a MoveTo onto himself")
		MoveTo(self, 0.0, 0.0, 0.0, False)
		HoldHealth("pose: after MoveTo")
		EvaluatePackage()
	ElseIf held >= POSE_KICK + 6.0 && PoseKicks == 2
		PoseKicks = 3
		Debug.Trace("ZNC Zen: still in his rest pose after both kicks (" + PoseText() + ")")
	EndIf
EndFunction

Float[] Function PoseNow()
	{Hands and head over his feet in his own frame (x right, y forward, z up), in units: [lx ly lz rx ry rz hx hy hz].
	 None without his 3D.}
	Float[] p = new Float[9]
	Float ax = GetPositionX()
	Float ay = GetPositionY()
	Float az = GetPositionZ()
	Float a = GetAngleZ()
	Float c = Math.Cos(a)
	Float s = Math.Sin(a)
	String[] nodes = new String[3]
	nodes[0] = "NPC L Hand [LHnd]"
	nodes[1] = "NPC R Hand [RHnd]"
	nodes[2] = "NPC Head [Head]"
	Int i = 0
	While i < 3
		Float wx = NetImmerse.GetNodeWorldPositionX(self, nodes[i], False)
		Float wy = NetImmerse.GetNodeWorldPositionY(self, nodes[i], False)
		Float wz = NetImmerse.GetNodeWorldPositionZ(self, nodes[i], False)
		If wx == 0.0 && wy == 0.0 && wz == 0.0
			Return None
		EndIf
		Float dx = wx - ax
		Float dy = wy - ay
		p[i * 3] = dx * c - dy * s
		p[i * 3 + 1] = dx * s + dy * c
		p[i * 3 + 2] = wz - az
		i += 1
	EndWhile
	Return p
EndFunction

Bool Function RestPose(Float[] akPose)
	{Both hands where the rest pose holds them, as fractions of the head's height, and the head over his feet.}
	Float h = akPose[8]
	If h < 50.0
		Return False
	EndIf
	Float tol = POSE_TOLERANCE
	If Math.Abs(akPose[0] / h + POSE_HAND_X) > tol || Math.Abs(akPose[3] / h - POSE_HAND_X) > tol
		Return False
	EndIf
	If Math.Abs(akPose[1] / h - POSE_HAND_Y) > tol || Math.Abs(akPose[4] / h - POSE_HAND_Y) > tol
		Return False
	EndIf
	If Math.Abs(akPose[2] / h - POSE_HAND_Z) > tol || Math.Abs(akPose[5] / h - POSE_HAND_Z) > tol
		Return False
	EndIf
	Return Math.Abs(akPose[6] / h) <= tol && Math.Abs(akPose[7] / h) <= tol
EndFunction

String Function PoseText()
	Float[] p = PoseNow()
	If !p
		Return "no 3D"
	EndIf
	Return "hands L " + (p[0] as Int) + "," + (p[1] as Int) + "," + (p[2] as Int) + " R " + (p[3] as Int) + "," + (p[4] as Int) + "," + (p[5] as Int) + ", head " + (p[6] as Int) + "," + (p[7] as Int) + "," + (p[8] as Int) + "; rest pose " + RestPose(p) + ", knock " + PO3_SKSEFunctions.GetActorKnockState(self) + ", weapon drawn " + IsWeaponDrawn() + ", in combat " + GetCombatState()
EndFunction

; ---- moving: dash, blink, flee, press

Function RushTick(Float afNow)
	If afNow < NextRush || Rushing || Stage == 2 || IsBleedingOut() || GetSitState() != 0 || IsInKillMove() || GetCombatState() == 0 || PO3_SKSEFunctions.GetActorKnockState(self) != 0
		Return
	EndIf
	Actor target = GetCombatTarget()
	If !target || target.IsDead()
		Return
	EndIf
	If target == Game.GetPlayer() && !HasLOS(target)
		Return
	EndIf
	Float d = GetDistance(target)
	Float every = 4.0
	If Stage == 3
		every = STAGE3_DASH_EVERY                 ; curator 2026-12-06: "make Zen Dash ... more in stage 3" (was 7 s, no blink)
	EndIf
	If d < RUSH_MIN
		Float chance = BLINK_CHANCE
		If Stage == 3
			chance = STAGE3_CLOSE_DASH
		EndIf
		If Utility.RandomFloat(0.0, 1.0) > chance
			NextRush = afNow + 1.0
			Return
		EndIf
		Float leap = 0.0
		If Stage == 4
			leap = 0.5
		ElseIf Stage == 3
			leap = 0.35
		EndIf
		If Utility.RandomFloat(0.0, 1.0) < leap
			Flee(target)                          ; away, and the next tick dashes back in
			every = 1.0
		Else
			Blink(target)
		EndIf
	Else
		If d > RUSH_MAX
			Return
		EndIf
		Rush(target)
	EndIf
	NextRush = Utility.GetCurrentRealTime() + every
EndFunction

Function Rush(Actor akTarget)
	{The dash: straight at his target, landing RUSH_STOP in front of it, the power attack already swinging.}
	Rushing = True
	Float d0 = GetDistance(akTarget)
	HoldHealth("dash: start")
	SetDontMove(True)
	RushCue()
	Utility.Wait(RUSH_WINDUP)
	Bool swung = False
	If !IsDead() && !Busy
		swung = Glide(akTarget, MODE_FRONT, RUSH_STOP, 1.0, 2)
	EndIf
	SetDontMove(False)
	HoldHealth("dash: landed")
	If !IsDead() && !Busy
		RushLand()
		If GetDistance(akTarget) <= RUSH_SHOCK_RANGE
			Spell shock = Game.GetFormFromFile(ID_RUSH_SPEL, PLUGIN) as Spell
			If shock
				shock.Cast(self, akTarget)
			EndIf
		EndIf
		If !swung
			Debug.SendAnimationEvent(self, "attackPowerStartForward")
			LastSwing = Utility.GetCurrentRealTime()
		EndIf
		Bark(LINE_DASH)
	EndIf
	Debug.Trace("ZNC Zen: dash from " + (d0 as Int) + ", lands " + (GetDistance(akTarget) as Int) + " from his target, swung in flight " + swung + ", weapon drawn " + IsWeaponDrawn())
	Rushing = False
EndFunction

Function Blink(Actor akTarget)
	{Round his target: a glide to its flank, then behind it, swinging as he comes.}
	Rushing = True
	HoldHealth("blink: start")
	SetDontMove(True)
	RushCue()
	Float sign = 1.0
	If Utility.RandomInt(0, 1) == 0
		sign = -1.0
	EndIf
	Bool swung = False
	If !IsDead() && !Busy
		Glide(akTarget, MODE_SIDE, BLINK_SIDE, sign, 0)
	EndIf
	If !IsDead() && !Busy
		swung = Glide(akTarget, MODE_BEHIND, BLINK_BEHIND, 1.0, 1)
	EndIf
	SetDontMove(False)
	HoldHealth("blink: landed")
	If !IsDead() && !Busy
		RushLand()
		If !swung
			Debug.SendAnimationEvent(self, "attackStart")
			LastSwing = Utility.GetCurrentRealTime()
		EndIf
		Bark(LINE_DASH)
	EndIf
	Debug.Trace("ZNC Zen: blink lands " + (GetDistance(akTarget) as Int) + " from his target, weapon drawn " + IsWeaponDrawn())
	Rushing = False
EndFunction

Bool Function Glide(Actor akTarget, Int aiMode, Float afDist, Float afSign, Int aiStrike)
	{Homing: every GLIDE_STEP s a fresh TranslateTo to where the move wants him NOW (the target keeps moving), facing
	 it. MODE_FRONT: afDist short of it on the line from him; MODE_SIDE: afDist to its flank (afSign picks the side);
	 MODE_BEHIND: afDist behind its back. aiStrike 1/2 sends a light/power attack once within STRIKE_LEAD. Never a MoveTo,
	 SetPosition or SetAngle on him: a MoveTo resets an actor's graph (the redrawn weapon the curator saw, 2026-12-05)
	 and refilled his Health. Returns whether it swung.}
	Float t0 = Utility.GetCurrentRealTime()
	Float lift = 0.0
	Bool lifted = False
	Bool swung = False
	Bool there = False
	While !there && !IsDead() && !Busy && !akTarget.IsDead() && Utility.GetCurrentRealTime() - t0 < GLIDE_MAX
		Float mx = GetPositionX()
		Float my = GetPositionY()
		Float tx = akTarget.GetPositionX()
		Float ty = akTarget.GetPositionY()
		Float ex = tx
		Float ey = ty
		If aiMode == MODE_BEHIND
			Float ta = akTarget.GetAngleZ()
			ex = tx - afDist * Math.Sin(ta)
			ey = ty - afDist * Math.Cos(ta)
		Else
			Float dx = tx - mx
			Float dy = ty - my
			Float d = Math.Sqrt(dx * dx + dy * dy)
			If d < 1.0
				d = 1.0
			EndIf
			Float ux = dx / d
			Float uy = dy / d
			If aiMode == MODE_SIDE
				ex = tx - uy * afDist * afSign
				ey = ty + ux * afDist * afSign
			Else
				ex = tx - ux * afDist
				ey = ty - uy * afDist
			EndIf
		EndIf
		If !lifted
			lift = FloorOffset(akTarget, ex - tx, ey - ty)
			lifted = True
		EndIf
		Float rx = ex - mx
		Float ry = ey - my
		Float left = Math.Sqrt(rx * rx + ry * ry)
		If left <= GLIDE_ARRIVE
			there = True
		Else
			If aiStrike > 0 && !swung && left <= STRIKE_LEAD
				If aiStrike == 2
					Debug.SendAnimationEvent(self, "attackPowerStartForward")
				Else
					Debug.SendAnimationEvent(self, "attackStart")
				EndIf
				LastSwing = Utility.GetCurrentRealTime()
				swung = True
			EndIf
			TranslateTo(ex, ey, akTarget.GetPositionZ() + lift, 0.0, 0.0, GetAngleZ() + GetHeadingAngle(akTarget), GLIDE_SPEED, 1440.0)
			Utility.Wait(GLIDE_STEP)
		EndIf
	EndWhile
	StopTranslation()
	Return swung
EndFunction

Function Flee(Actor akTarget)
	{Away from a blade at his throat, FLEE_TO out but never past ARENA from his circle's centre (open floor, 08 asserts
	 it), gliding there.}
	Float px = GetPositionX()
	Float py = GetPositionY()
	Float dx = px - akTarget.GetPositionX()
	Float dy = py - akTarget.GetPositionY()
	Float d = Math.Sqrt(dx * dx + dy * dy)
	Float ux = 1.0
	Float uy = 0.0
	If d > 1.0
		ux = dx / d
		uy = dy / d
	EndIf
	Float ex = px + ux * FLEE_TO
	Float ey = py + uy * FLEE_TO
	ObjectReference hub = GetLinkedRef(Hub())
	If hub
		Float hx = ex - hub.GetPositionX()
		Float hy = ey - hub.GetPositionY()
		Float hd = Math.Sqrt(hx * hx + hy * hy)
		If hd > ARENA
			ex = hub.GetPositionX() + hx * ARENA / hd
			ey = hub.GetPositionY() + hy * ARENA / hd
		EndIf
	EndIf
	Float dist = Math.Sqrt((ex - px) * (ex - px) + (ey - py) * (ey - py))
	If dist < 150.0
		Return
	EndIf
	Rushing = True
	Float ez = GroundZ(ex, ey, GetPositionZ())
	HoldHealth("flee: start")
	SetDontMove(True)
	RushCue()
	Utility.Wait(RUSH_WINDUP)
	If !IsDead() && !Busy
		TranslateTo(ex, ey, ez, 0.0, 0.0, GetAngleZ() + GetHeadingAngle(akTarget), GLIDE_SPEED, 1440.0)
		Float t0 = Utility.GetCurrentRealTime()
		Bool there = False
		While !there && !IsDead() && !Busy && Utility.GetCurrentRealTime() - t0 < GLIDE_MAX
			Utility.Wait(GLIDE_STEP)
			Float lx = ex - GetPositionX()
			Float ly = ey - GetPositionY()
			there = lx * lx + ly * ly <= GLIDE_ARRIVE * GLIDE_ARRIVE
		EndWhile
		StopTranslation()
	EndIf
	SetDontMove(False)
	HoldHealth("flee: landed")
	RushLand()
	Rushing = False
EndFunction

Function PressTick(Float afNow)
	{A dawdling blade swings: within PRESS_RANGE, drawn, no swing of his own for PRESS_IDLE s.}
	If afNow - LastSwing < PRESS_IDLE || Rushing || IsBleedingOut() || IsInKillMove() || GetCombatState() == 0 || !IsWeaponDrawn() || PO3_SKSEFunctions.GetActorKnockState(self) != 0
		Return
	EndIf
	Actor target = GetCombatTarget()
	If !target || target.IsDead() || GetDistance(target) > PRESS_RANGE
		Return
	EndIf
	If GetAnimationVariableBool("IsBlocking")
		Debug.SendAnimationEvent(self, "blockStop")
		Utility.Wait(0.1)
	EndIf
	If Utility.RandomFloat(0.0, 1.0) < PRESS_POWER
		Debug.SendAnimationEvent(self, "attackPowerStartForward")
	Else
		Debug.SendAnimationEvent(self, "attackStart")
	EndIf
	LastSwing = afNow
EndFunction

Function Home(ObjectReference akHub)
	{Dragged past LEASH from his circle: back he goes, in dust.}
	Busy = True
	SettleRagdoll()
	DustAt(self)
	MoveTo(akHub, 0.0, 0.0, 0.0, False)
	DustAt(self)
	Busy = False
	HoldHealth("home: after MoveTo")
EndFunction

; ---- helpers

Function RushCue()
	Sound sprint = Game.GetFormFromFile(0x044681, "Skyrim.esm") as Sound          ; MAGShoutSprintFire
	If sprint
		sprint.Play(self)
	EndIf
	DustAt(self)
EndFunction

Function RushLand()
	DustAt(self)
	Sound gust = Game.GetFormFromFile(0x0A3DBE, "Skyrim.esm") as Sound            ; QSTWindHrothgarPushbackSD
	If gust
		gust.Play(self)
	EndIf
EndFunction

Function DustAt(ObjectReference akAt)
	Form dust = Game.GetFormFromFile(0x0EEFB1, "Skyrim.esm")                      ; _00E_FXDustExplosion
	If dust && akAt
		akAt.PlaceAtMe(dust)
	EndIf
EndFunction

Function SettleRagdoll()
	{A MoveTo on a ragdoll lays the body down where it lands (the Fog Wood Tyr, 2026-11-28): wait for his feet.}
	Int n = 0
	While PO3_SKSEFunctions.GetActorKnockState(self) != 0 && n < 30
		Utility.Wait(0.1)
		n += 1
	EndWhile
EndFunction

Float Function FacePlayer()
	Return GetAngleZ() + GetHeadingAngle(Game.GetPlayer())
EndFunction

Function PickSpot(ObjectReference akHub, ObjectReference akAvoid, Float afFar)
	{Spot = a SpawnSpot offset from his circle at least afFar from akAvoid (any spot if none is, after a few tries).}
	Int tries = 0
	Bool found = False
	While !found && tries < 10
		SpawnSpot(Utility.RandomInt(0, SPOTS - 1))
		Float sx = akHub.GetPositionX() + Spot[0] - akAvoid.GetPositionX()
		Float sy = akHub.GetPositionY() + Spot[1] - akAvoid.GetPositionY()
		found = sx * sx + sy * sy >= afFar * afFar
		tries += 1
	EndWhile
EndFunction

Function SpawnSpot(Int aiIndex)
	{Open floor round his circle (dx, dy from the hub) into Spot: navmesh triangle centres 110-480 out with 25+ units of
	 room. 08-build-hall.py asserts every row against the built navmesh; keep the format.}
	If !Spot
		Spot = new Float[2]
	EndIf
	If aiIndex == 0
		Spot[0] = -101.0
		Spot[1] = -70.0
	ElseIf aiIndex == 1
		Spot[0] = 177.0
		Spot[1] = 56.0
	ElseIf aiIndex == 2
		Spot[0] = 88.0
		Spot[1] = -187.0
	ElseIf aiIndex == 3
		Spot[0] = -57.0
		Spot[1] = 227.0
	ElseIf aiIndex == 4
		Spot[0] = -293.0
		Spot[1] = 51.0
	ElseIf aiIndex == 5
		Spot[0] = 196.0
		Spot[1] = -157.0
	ElseIf aiIndex == 6
		Spot[0] = -101.0
		Spot[1] = -246.0
	ElseIf aiIndex == 7
		Spot[0] = -31.0
		Spot[1] = -316.0
	ElseIf aiIndex == 8
		Spot[0] = 172.0
		Spot[1] = -279.0
	ElseIf aiIndex == 9
		Spot[0] = -269.0
		Spot[1] = 224.0
	ElseIf aiIndex == 10
		Spot[0] = 226.0
		Spot[1] = 324.0
	ElseIf aiIndex == 11
		Spot[0] = -343.0
		Spot[1] = -210.0
	ElseIf aiIndex == 12
		Spot[0] = -277.0
		Spot[1] = -305.0
	ElseIf aiIndex == 13
		Spot[0] = 268.0
		Spot[1] = 281.0
	ElseIf aiIndex == 14
		Spot[0] = 251.0
		Spot[1] = -330.0
	Else
		Spot[0] = -336.0
		Spot[1] = 338.0
	EndIf
EndFunction

Float Function FloorOffset(ObjectReference akFrom, Float afDX, Float afDY)
	{How far the floor at akFrom + (afDX, afDY) lies above akFrom's feet, as a MoveTo's Z offset (his hall has steps:
	 the crossing stands 38 over the nave). 0 when nothing answers or the floor is more than FLOOR_STEP off (a pillar
	 top or a pit).}
	Float fz = akFrom.GetPositionZ()
	Float dz = GroundZ(akFrom.GetPositionX() + afDX, akFrom.GetPositionY() + afDY, fz) - fz
	If dz > FLOOR_STEP || dz < -FLOOR_STEP
		Return 0.0
	EndIf
	Return dz
EndFunction

Float Function GroundZ(Float afX, Float afY, Float afHint)
	{The ground under a point: Prophecy's ZP_Aim.GroundBelow from a marker above it; afHint if nothing answers. The
	 marker: 300 above afHint outdoors; indoors 120 above it (a side corridor's roof is low), but within ARENA of his
	 circle at least HALL_PROBE above the circle: there the floor stays within 38 of it and the crossing's arches come
	 down to 222 above it (08-build-hall.py).}
	Float gz = afHint
	Float top = afHint + 300.0
	Cell here = GetParentCell()
	If here && here.IsInterior()
		top = afHint + 120.0
		ObjectReference hub = GetLinkedRef(Hub())
		If hub
			Float hdx = afX - hub.GetPositionX()
			Float hdy = afY - hub.GetPositionY()
			If hdx * hdx + hdy * hdy <= ARENA * ARENA && hub.GetPositionZ() + HALL_PROBE > top
				top = hub.GetPositionZ() + HALL_PROBE
			EndIf
		EndIf
	EndIf
	Form probeBase = Game.GetFormFromFile(0x000034, "Skyrim.esm")   ; XMarkerHeading
	If probeBase
		ObjectReference probe = PlaceAtMe(probeBase, 1, False, True)
		If probe
			probe.SetPosition(afX, afY, top)
			Float[] ground = ZP_Aim.GroundBelow(probe, 50.0, 1200.0)
			If ground && ground.Length >= 1
				gz = ground[0]
			EndIf
			probe.Delete()
		EndIf
	EndIf
	Return gz
EndFunction

Keyword Function Hub()
	Return Game.GetFormFromFile(ID_HUB_LINK, PLUGIN) as Keyword
EndFunction

Function SayLine(Int aiGate)
	{A scripted line: the gate global opens its INFO (GetIsID Zen + the gate), Say picks it (the Lightborn's SayLine).
	 Never once his death has begun: in the 22:08 test an Echo worker's "We are the Unsent. We are many." ran over it.}
	If Stage >= 5
		Return
	EndIf
	GlobalVariable gate = Game.GetFormFromFile(ID_SAYGATE, PLUGIN) as GlobalVariable
	Topic t = Game.GetFormFromFile(ID_TOPIC0 + aiGate - 1, PLUGIN) as Topic
	If !gate || !t || IsDead() || Stage >= 5
		Return
	EndIf
	gate.SetValue(aiGate)
	Say(t)
	Utility.Wait(0.5)
	gate.SetValue(0.0)
	Float quiet = Utility.GetCurrentRealTime() + COMBAT_BARK_AFTER_LINE
	If NextCombatBark < quiet
		NextCombatBark = quiet
	EndIf
	GlobalVariable ready = Game.GetFormFromFile(ID_BARK_READY, PLUGIN) as GlobalVariable
	If ready
		ready.SetValue(0.0)
	EndIf
EndFunction

Function DressFirst(String asWhen)
	{The Set of the First (his loot), worn. A save from before 2026-12-05 19:18 has him in the Wardens' pieces and the
	 Seconds' crown, and SetOutfit did nothing there (20:16 test: same outfit record, no trace): they are taken off him
	 and the four pieces added and equipped, by hand. Called at his load, the fight's start and his defeat.}
	Int removed = RemoveOld(ID_OLD_PLATE) + RemoveOld(ID_OLD_GAUNTLETS) + RemoveOld(ID_OLD_GREAVES) + RemoveOld(ID_OLD_CROWN)
	Int added = 0
	Int worn = 0
	Int i = 0
	While i < 4
		Armor piece = Game.GetFormFromFile(ID_FIRST0 + i, PLUGIN) as Armor
		If piece
			If GetItemCount(piece) == 0
				AddItem(piece, 1, True)
				added += 1
			EndIf
			If !IsEquipped(piece)
				EquipItem(piece, False, True)
			EndIf
			If IsEquipped(piece)
				worn += 1
			EndIf
		EndIf
		i += 1
	EndWhile
	If removed > 0 || added > 0 || worn < 4
		Debug.Trace("ZNC Zen: the Set of the First (" + asWhen + "): " + worn + " of 4 worn, " + added + " added, " + removed + " old pieces taken off")
	EndIf
EndFunction

Int Function RemoveOld(Int aiId)
	Armor old = Game.GetFormFromFile(aiId, PLUGIN) as Armor
	If !old
		Return 0
	EndIf
	Int n = GetItemCount(old)
	If n > 0
		RemoveItem(old, n, True)
	EndIf
	Return n
EndFunction

Function EchoSlain(Actor akEcho, Actor akKiller)
	{An Echo's death (ZNC_ZenEchoScript, bound in PlaceEcho). It healed him by a quarter of his Health until the
	 curator's 2026-12-07 rework ("make the clones no longer heal Zen though"): cutting them down is now what lets the
	 player's blows hurt him (EchoBond).}
	Int left = 0
	Int i = 0
	While i < Echoes.Length
		If Echoes[i] && Echoes[i] != akEcho && !Echoes[i].IsDead() && !Echoes[i].IsDisabled()
			left += 1
		EndIf
		i += 1
	EndWhile
	Debug.Trace("ZNC Zen: an Echo fell to " + akKiller + "; " + left + " stand")
	If left == 0 && Stage >= 3 && Stage <= 4 && !IsDead()
		Debug.Notification("The Echoes are gone: your blows no longer heal Zen. More come in " + (ECHO_EVERY as Int) + " seconds.")
	EndIf
EndFunction

Function EchoBond(String asWhere)
	{Curator 2026-12-07: "hits against Zen when he has clones active heal him. the goal of stage 3 and 4 is to now kill
	 the clones so you can deal damage properly". While one of his Echoes stands (stages 3-4), the Health he lost since
	 the last look comes back BOND_HEAL times over: each blow heals him by what it cost him. Called on every hit, by
	 HoldHealth on a loss the hit event has not reached yet (and burns), and on a bleedout.}
	If Stage < 3 || Stage > 4 || Busy || IsDead() || LivingEchoes() == 0
		Return
	EndIf
	Float hp = GetActorValue("Health")
	If LastHp <= 0.0
		LastHp = hp
		Return
	EndIf
	Float lost = LastHp - hp
	If lost < 0.5
		Return
	EndIf
	Float pct = GetActorValuePercentage("Health")
	Float full = StageMax
	If pct > 0.01 && hp > 0.0
		full = hp / pct
	EndIf
	Float heal = lost * BOND_HEAL
	If hp + heal > full
		heal = full - hp
	EndIf
	HealGrace = Utility.GetCurrentRealTime() + 1.0
	If heal > 0.0
		RestoreActorValue("Health", heal)
	EndIf
	LastHp = GetActorValue("Health")
	HealGrace = 0.0
	BondHits += 1
	BondSum += lost
	If !BondHinted
		BondHinted = True
		Debug.Notification("While his Echoes stand, your blows heal Zen. Cut the Echoes down.")
	EndIf
	Float now = Utility.GetCurrentRealTime()
	If now >= NextBondTrace
		Debug.Trace("ZNC Zen: an Echo stands (" + LivingEchoes() + "): " + BondHits + " blows healed him, " + (BondSum as Int) + " lost given back x" + BOND_HEAL + " (last by " + asWhere + ", " + (hp as Int) + " -> " + (LastHp as Int) + " of " + (full as Int) + ")")
		BondHits = 0
		BondSum = 0.0
		NextBondTrace = now + 3.0
	EndIf
EndFunction

Int Function EchoCount()
	{The Echoes a stage keeps (Shift places them, FightTick tops them up every ECHO_EVERY s).}
	If Stage == 4
		Return 3
	EndIf
	Return 2
EndFunction

Function HealLinkTick()
	{Curator 2026-12-07: "if the player uses Light magic to heal, it also heals Zen by at a 50% reduced rate", "on stage
	 3 and 4", "actually make it any source of healing", "Half the HP". The heal watch (its own thread) sums the Health
	 the player gets back; each tick passes HEAL_LINK of it on to him. The first build counted only a net gain per 0.5 s
	 tick, which the blows and storms landing on the player in the same tick hid (18:35 test: nothing). Held off
	 HoldHealth as the bond's heal is; the healed Health is his new ceiling. Every pass is traced.}
	Actor player = Game.GetPlayer()
	If Stage < 3 || Stage > 4 || IsDead() || player.IsDead()
		HealPending = 0.0
		Return
	EndIf
	HealWatchKeep()
	Float gain = HealPending
	HealPending = 0.0
	If Busy || IsBleedingOut() || player.GetParentCell() != GetParentCell() || gain < 0.5
		Return
	EndIf
	HealSeenSum += gain
	Float hp = GetActorValue("Health")
	Float pct = GetActorValuePercentage("Health")
	Float full = StageMax
	If pct > 0.01
		full = hp / pct
	EndIf
	Float heal = gain * HEAL_LINK
	If hp + heal > full
		heal = full - hp
	EndIf
	If heal > 0.0
		HealGrace = Utility.GetCurrentRealTime() + 1.0
		RestoreActorValue("Health", heal)
		LastHp = GetActorValue("Health")
		HealGrace = 0.0
		HealLinkSum += heal
	EndIf
	Float now = Utility.GetCurrentRealTime()
	If now >= NextHealTrace
		Debug.Trace("ZNC Zen: the player healed " + (HealSeenSum as Int) + "; it healed him " + (HealLinkSum as Int) + " (now " + (GetActorValue("Health") as Int) + " of " + (full as Int) + ")")
		HealSeenSum = 0.0
		HealLinkSum = 0.0
		NextHealTrace = now + 2.0
	EndIf
EndFunction

Function HealWatchKeep()
	{The heal watch runs while stages 3-4 last; a lost one (a load ends every thread) is started again.}
	Float now = Utility.GetCurrentRealTime()
	If now - HealWatchBeat < 2.0 && now >= HealWatchBeat
		Return
	EndIf
	HealWatchBeat = now
	RegisterForModEvent("ZNC_ZenHealWatch", "OnZenHealWatch")
	SendModEvent("ZNC_ZenHealWatch")
EndFunction

Event OnZenHealWatch(String asEventName, String asStrArg, Float afNumArg, Form akSender)
	{Every HEAL_SAMPLE s the player's Health: a rise beyond any rise of the maximum (Fortify Health) is healing (spells,
	 potions, food, regeneration); a fall of the maximum (Arcane Fever) counts nothing.}
	HealWatchGen += 1
	Int gen = HealWatchGen
	Actor player = Game.GetPlayer()
	Float cur = player.GetActorValue("Health")
	Float most = player.GetActorValueMax("Health")
	Debug.Trace("ZNC Zen: the heal watch starts (stage " + Stage + ", the player " + (cur as Int) + " of " + (most as Int) + ")")
	While gen == HealWatchGen && Stage >= 3 && Stage <= 4 && !IsDead()
		Utility.Wait(HEAL_SAMPLE)
		HealWatchBeat = Utility.GetCurrentRealTime()
		Float c2 = player.GetActorValue("Health")
		Float m2 = player.GetActorValueMax("Health")
		Float raised = m2 - most
		If raised < 0.0
			raised = 0.0
		EndIf
		Float gain = c2 - cur - raised
		If gain > 0.0 && !player.IsDead()
			HealPending += gain
		EndIf
		cur = c2
		most = m2
	EndWhile
EndEvent

; ---- his workers: the Echoes, the dead and the storms are placed in their own threads (mod events to himself). Each
; waits on fades (Enable(True)) and 3D, and inside his tick those waits held him still: the 18:35 test's Echoes took 13 s
; (18:35:43-56) at the start of stage 3, with no rush, press or swing (curator 2026-12-07: "at the start of stage 3 Zen
; just stands still for quite some time before moving"). One of each at a time; ResetClocks frees a lost one.

Function EchoesAsync(Int aiCount, Bool abBark)
	Float now = Utility.GetCurrentRealTime()
	If aiCount <= 0 || (EchoesRunning && now - EchoesSince < WORKER_STALE && now >= EchoesSince)
		Return
	EndIf
	EchoesRunning = True
	EchoesSince = now
	EchoesBark = abBark
	RegisterForModEvent("ZNC_ZenEchoes", "OnZenEchoes")
	SendModEvent("ZNC_ZenEchoes", "", aiCount as Float)
EndFunction

Event OnZenEchoes(String asEventName, String asStrArg, Float afNumArg, Form akSender)
	Int gen = WorkGen
	SummonEchoes(afNumArg as Int, EchoesBark)
	If gen == WorkGen
		EchoesRunning = False
	EndIf
EndEvent

Function RaiseAsync(Int aiCount, Int aiCap)
	Float now = Utility.GetCurrentRealTime()
	If RaiseRunning && now - RaiseSince < WORKER_STALE && now >= RaiseSince
		Return
	EndIf
	RaiseRunning = True
	RaiseSince = now
	RaiseCap = aiCap
	RegisterForModEvent("ZNC_ZenRaise", "OnZenRaise")
	SendModEvent("ZNC_ZenRaise", "", aiCount as Float)
EndFunction

Event OnZenRaise(String asEventName, String asStrArg, Float afNumArg, Form akSender)
	RaiseDead(afNumArg as Int, RaiseCap)
	RaiseRunning = False
EndEvent

Function AoeAsync()
	Float now = Utility.GetCurrentRealTime()
	If AoeRunning && now - AoeSince < WORKER_STALE && now >= AoeSince
		Return
	EndIf
	AoeRunning = True
	AoeSince = now
	RegisterForModEvent("ZNC_ZenAoe", "OnZenAoe")
	SendModEvent("ZNC_ZenAoe", "", 2.0)
EndFunction

Event OnZenAoe(String asEventName, String asStrArg, Float afNumArg, Form akSender)
	AoeVolley(afNumArg as Int)
	AoeRunning = False
EndEvent

Function LineBegan(Int aiGate)
	{A scripted line began: its INFO's fragment (ZNC_ZenLineInfo) calls this with the line's gate (LINE_*).}
	BegunGate = aiGate
	Debug.Trace("ZNC Zen: line " + aiGate + " begins")
EndFunction

Function LineEnded(Int aiGate)
	EndedGate = aiGate
	Debug.Trace("ZNC Zen: line " + aiGate + " ends")
EndFunction

Function CombatBark(Int aiLine)
	{One of his combat lines (attack, power attack, hit) began: its INFO's fragment (ZNC_ZenBarkInfo) calls this. The
	 gate shuts for COMBAT_BARK_MIN-MAX seconds and the line is remembered: the INFOs ask for the gate open and a line
	 other than the last (zen.py dialogue()).}
	GlobalVariable ready = Game.GetFormFromFile(ID_BARK_READY, PLUGIN) as GlobalVariable
	GlobalVariable last = Game.GetFormFromFile(ID_BARK_LAST, PLUGIN) as GlobalVariable
	If ready
		ready.SetValue(0.0)
	EndIf
	If last
		last.SetValue(aiLine)
	EndIf
	Float gap = Utility.RandomFloat(COMBAT_BARK_MIN, COMBAT_BARK_MAX)
	NextCombatBark = Utility.GetCurrentRealTime() + gap
	Debug.Trace("ZNC Zen: combat line " + aiLine + "; the next no sooner than " + (gap as Int) + " s")
EndFunction

Function BarkTick(Float afNow)
	If afNow < NextCombatBark || Stage >= 5 || IsDead()
		Return
	EndIf
	GlobalVariable ready = Game.GetFormFromFile(ID_BARK_READY, PLUGIN) as GlobalVariable
	If ready && ready.GetValue() < 1.0
		ready.SetValue(1.0)
	EndIf
EndFunction

Function Unbind(String asWhy)
	{His AI on and his combat over, so his graph takes events (the sheathe, Nocturnal's idles): restrained, which ends
	 his combat and keeps it ended (the 16:20 build rose and hovered so; SureAI's Father fight stops its Father's combat
	 for the same idles). TrueHUD drops his boss bar here; RejoinCombat brings it back.}
	AiHeld = False
	EnableAI(True)
	SetRestrained(True)
	StopCombat()
	LapseAt = Utility.GetCurrentRealTime()
	Float w = 0.0
	While GetCombatState() != 0 && w < 1.5
		Utility.Wait(0.1)
		w += 0.1
	EndWhile
	Debug.Trace("ZNC Zen: unbound (" + asWhy + "): AI on, restrained, in combat " + GetCombatState() + " after " + w + " s, weapon drawn " + IsWeaponDrawn())
EndFunction

Function Bind(String asWhy)
	{The hover up: his AI off holds the pose (SureAI's Rift holds its lifted enemies with EnableAI(False)), the restraint
	 off (RejoinCombat follows).}
	EnableAI(False)
	AiHeld = True
	SetRestrained(False)
	Debug.Trace("ZNC Zen: bound (" + asWhy + "): AI off, feet " + ((LowestFootZ() - GetPositionZ()) as Int) + " over his origin, weapon drawn " + IsWeaponDrawn())
EndFunction

Function RejoinCombat(String asWhy)
	{Back in combat for TrueHUD's boss bar, BAR_FADE after it ended (a start inside the old bar's fade adds nothing).
	 With his AI held, StartCombat alone first; his AI on for 0.1 s only if that does not take. Traced with what the
	 hover looks like after it.}
	Float since = Utility.GetCurrentRealTime() - LapseAt
	If since >= 0.0 && since < BAR_FADE
		Utility.Wait(BAR_FADE - since)
	EndIf
	Actor p = Game.GetPlayer()
	If IsDead() || p.IsDead()
		Return
	EndIf
	StartCombat(p)
	Utility.Wait(0.3)
	Int alone = GetCombatState()
	If alone == 0 && AiHeld
		EnableAI(True)
		StartCombat(p)
		Utility.Wait(0.1)
		EnableAI(False)
		Utility.Wait(0.2)
	EndIf
	LastCombat = GetCombatState()
	Debug.Trace("ZNC Zen: combat again (" + asWhy + "): " + alone + " by StartCombat alone, now " + LastCombat + "; AI held " + AiHeld + ", weapon drawn " + IsWeaponDrawn() + ", feet " + ((LowestFootZ() - GetPositionZ()) as Int) + " over his origin")
EndFunction

Function Bark(Int aiGate)
	Float now = Utility.GetCurrentRealTime()
	If now < NextBark || Utility.RandomFloat(0.0, 1.0) > 0.5
		Return
	EndIf
	NextBark = now + BARK_EVERY
	SayLine(aiGate)
EndFunction

Function ResetClocks(Float afNow)
	NextRush = afNow + 2.0
	NextSummon = afNow + 3.0
	NextAoe = afNow + 5.0
	If NextEcho > 0.0
		NextEcho = afNow + ECHO_EVERY             ; none stands: a whole wait again after a load
	EndIf
	NextBolt = afNow + 2.0
	NextSecond = afNow + 3.0
	NextBark = afNow
	NextCombatBark = afNow + 3.0
	LapseAt = afNow - BAR_FADE
	LastSwing = afNow
	LastTick = afNow
	NextMoteMove = afNow + MOTE_MOVE_EVERY
	EchoesRunning = False                         ; a load ends every worker thread
	RaiseRunning = False
	AoeRunning = False
	HealWatchBeat = 0.0
	HealWatchGen += 1
	HealPending = 0.0
	NextHealTrace = afNow
	If WardBackAt > 0.0
		WardBackAt = afNow + WARD_WINDOW          ; a save made inside a window: a whole window again
	EndIf
EndFunction

Function MakeLists()
	{Summons holds TOTAL_CAP (a save from before 2026-12-05 holds 12: grown, its dead kept).}
	If !Summons
		Summons = new Actor[20]
	ElseIf Summons.Length < TOTAL_CAP
		Actor[] grown = new Actor[20]
		Int i = 0
		While i < Summons.Length
			grown[i] = Summons[i]
			i += 1
		EndWhile
		Summons = grown
	EndIf
	If !Echoes
		Echoes = new Actor[4]
	EndIf
	If !Spot
		Spot = new Float[2]
	EndIf
EndFunction

Int Function FreeSlot(Actor[] akList)
	Int i = 0
	While i < akList.Length
		Actor a = akList[i]
		If a == None
			Return i
		ElseIf a.IsDead()
			akList[i] = None                               ; a fallen one's body goes when its slot is needed again,
			Retire(a, False)                               ; deleted only DELETE_GRACE later (the 21:00:55 crash)
			Return i
		EndIf
		i += 1
	EndWhile
	Return -1
EndFunction

Int Function Living()
	{All of his own standing: the dead he raised, his Echoes and a Second. Never more than TOTAL_CAP.}
	Int n = LivingSummons() + LivingEchoes()
	If Second && !Second.IsDead()
		n += 1
	EndIf
	Return n
EndFunction

Int Function LivingSummons()
	Int n = 0
	Int i = 0
	While i < Summons.Length
		If Summons[i] && !Summons[i].IsDead()
			n += 1
		EndIf
		i += 1
	EndWhile
	Return n
EndFunction

Int Function LivingEchoes()
	Int n = 0
	Int i = 0
	While i < Echoes.Length
		If Echoes[i] && !Echoes[i].IsDead() && !Echoes[i].IsDisabled()
			n += 1
		EndIf
		i += 1
	EndWhile
	Return n
EndFunction

Function ClearSummons()
	WorkGen += 1
	If Summons
		Int i = 0
		While i < Summons.Length
			If Summons[i]
				Actor fallen = Summons[i]
				Summons[i] = None
				Retire(fallen, True)                     ; the fallen too: twenty bodies a stage would pile up
			EndIf
			i += 1
		EndWhile
	EndIf
	If Second
		Actor s2 = Second
		Second = None
		If !s2.IsDead()
			Retire(s2, True)
		EndIf
	EndIf
EndFunction

Function Doom(ObjectReference akRef)
	{To the cleanup worker (CleanupAsync); a full list (never in practice) drops it here.}
	If !akRef
		Return
	EndIf
	If !Doomed
		Doomed = new ObjectReference[64]
		DoomedN = 0
	EndIf
	If DoomedN < Doomed.Length
		Doomed[DoomedN] = akRef
		DoomedN += 1
	Else
		DropRef(akRef)
	EndIf
EndFunction

Function DoomEchoes()
	WorkGen += 1
	If !Echoes
		Return
	EndIf
	Int i = 0
	While i < Echoes.Length
		Doom(Echoes[i])
		Echoes[i] = None
		i += 1
	EndWhile
EndFunction

Function DoomSummons()
	{ClearSummons for the shift: the dead he raised and a living Second to the worker.}
	WorkGen += 1
	If Summons
		Int i = 0
		While i < Summons.Length
			Doom(Summons[i])
			Summons[i] = None
			i += 1
		EndWhile
	EndIf
	If Second && !Second.IsDead()
		Doom(Second)
	EndIf
	Second = None
EndFunction

Function DoomMotes()
	{ClearMotes for the shift: the motes, their glows, the mote of night and its light to the worker.}
	Int i = 0
	If MoteRefs
		While i < MoteRefs.Length
			Doom(MoteRefs[i])
			MoteRefs[i] = None
			i += 1
		EndWhile
	EndIf
	i = 0
	If MoteGlows
		While i < MoteGlows.Length
			Doom(MoteGlows[i])
			MoteGlows[i] = None
			i += 1
		EndWhile
	EndIf
	Doom(BlackMote)
	BlackMote = None
	Doom(BlackLight)
	BlackLight = None
	BlackAt = -1
	SecondWarded = False
	WardBackAt = 0.0
	ZenWardSet = False
	Spell night = Game.GetFormFromFile(ID_NIGHT_SPEL, PLUGIN) as Spell
	If night
		Game.GetPlayer().RemoveSpell(night)
	EndIf
	Spell ownWard = Game.GetFormFromFile(ID_WARD_SPEL, PLUGIN) as Spell
	If ownWard && HasSpell(ownWard)
		RemoveSpell(ownWard)
	EndIf
EndFunction

Function DoomDark(ObjectReference[] akDark)
	Int i = 0
	While i < akDark.Length
		Doom(akDark[i])
		i += 1
	EndWhile
EndFunction

Function CleanupAsync(String asWhy)
	If DoomedN <= 0
		Return
	EndIf
	RegisterForModEvent("ZNC_ZenCleanup", "OnZenCleanup")
	SendModEvent("ZNC_ZenCleanup", asWhy)
EndFunction

Event OnZenCleanup(String asEventName, String asStrArg, Float afNumArg, Form akSender)
	{Disables and deletes what Doom listed, in its own thread (each call waits on the game; 2026-12-07 night): actors in
	 dust, the rest faded.}
	ObjectReference[] mine = Doomed
	Int n = DoomedN
	Doomed = new ObjectReference[64]
	DoomedN = 0
	If !mine || n <= 0
		Return
	EndIf
	Float t0 = Utility.GetCurrentRealTime()
	Int i = 0
	While i < n
		ObjectReference r = mine[i]
		If r
			Actor a = r as Actor
			If a
				Retire(a, True)                   ; in dust, deleted only DELETE_GRACE later (the 21:00:55 crash)
			Else
				r.DisableNoWait(True)
				r.Delete()
			EndIf
		EndIf
		i += 1
	EndWhile
	Debug.Trace("ZNC Zen: cleared " + n + " (" + asStrArg + ") in " + (Utility.GetCurrentRealTime() - t0) + " s, in their own thread")
EndEvent

Function ClearEchoes()
	WorkGen += 1
	If !Echoes
		Return
	EndIf
	Int i = 0
	While i < Echoes.Length
		If Echoes[i]
			Actor e = Echoes[i]
			Echoes[i] = None
			Retire(e, True)
		EndIf
		i += 1
	EndWhile
EndFunction
