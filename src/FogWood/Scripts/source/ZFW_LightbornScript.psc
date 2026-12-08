Scriptname ZFW_LightbornScript extends Actor
{Zenderal - Fog Wood: a Lightborn's fight (one script on each of the seven NPC records, Kind 0-6 in wave order:
 Tyr, Esara, Morala, Irlanda, Saldrin, Erodan, Malphas). ZFW_ArenaQuest.SpawnLightborn calls Begin; a 2 s tick runs the
 kind's mechanic; the nodes it raises (ZFW_LB_NodeScript) report back through NodeBroken; Finish cleans up.
 Curator's table (2026-11-20): Tyr calls formations under standards and bends time (2026-11-28: the player at half
 speed and half swing for 4 s; the world and Tyr run on), Esara drags and rewinds and marks a strike,
 Morala plants growths that feed her (one planting a quarter of her Health since 2026-11-29), Irlanda judges sins (the quest), Saldrin doubles himself and raises memories,
 Erodan steps through shadow and bursts, Malphas stands behind blessed pillars. Every god rushes (2026-11-28, curator:
 "Rush forward like Whirlwind Sprint... Gods with inhuman speed and strength"; RushTick): the melee gods onto their
 target with a shock and a power attack, Morala to casting range, Esara away from a blade at her throat. Tyr's spells
 are the script's since 2026-11-29 (BoltTick): his AI learns none, so the hammer never leaves his hands for a cast.
 The melee gods press the attack (PressTick, 2026-11-29): one within reach of its target with no swing of its own for
 PRESS_IDLE s drops any block and swings, a backstop for a dawdling AI. Tyr's fists-up fight of 16:15 was his graph in
 the unarmed stance with the hammer in his hand (ZFW_ArenaQuest.SyncHands), not the AI.}

ZFW_ArenaQuest Property Arena Auto
Int Property Kind Auto
Float Property TICK = 2.0 AutoReadOnly
Int Property LOG_SIZE = 6 AutoReadOnly
{Esara: Health samples kept, one a tick: the rewind returns to the oldest (12 s ago).}
Int Property ID_TIMEBEND = 0x42F6 AutoReadOnly
{Tyr's Time Bend: SPEL ZFW_LB_TimeBend (tools/07) on the player alone - SpeedMult -50 and both hands' weapon speed -0.5
 for BEND_SECONDS; the world and Tyr run on. The first build (same day) slowed the world with sgtm and sped Tyr up to
 match, and the curator saw Tyr slowed too: his AI, casts and projectiles ran at the bent pace. The engine's own
 SlowTime archetype serves the player as caster only.}
Float Property BEND_SECONDS = 3.0 AutoReadOnly
{Must equal tools/07's TIMEBEND_SECONDS (the SPEL's duration): the out-sound plays when this wait ends. 3 s every BEND_EVERY 40 s
 since 2026-12-08 (was 4 s every 20 s): the curator asked for the Lightborn to slow the player less often.}
Float Property BEND_EVERY = 40.0 AutoReadOnly
Float Property BEND_FIRST = 20.0 AutoReadOnly
Float Property BEND_RANGE = 700.0 AutoReadOnly
Float Property CLOTH_HEIGHT = 390.0 AutoReadOnly
{Where Tyr's standard's cloth hangs: CivilWarBanner02's crossbar runs at z 387-399 (Prophecy's War Banner measured it).}
Float Property DRAG_FIRST = 25.0 AutoReadOnly
{Esara's Chronal Drag (SPEL ZFW_LB_ChronalDrag, tools/07: -30% SpeedMult for 3 s since 2026-12-08, was -40% for 5 s): the first
 this long after her landing, then one every DRAG_EVERY s (was 12 s, then every 15 s), and never while she leaps or within
 DRAG_AFTER_LEAP s of a leap - curator, 2026-12-08: 'Esara especially is very frustrating to fight ... she plays from range and
 dashes away. the slow makes it almost impossible to get to her in time to deal damage.' A leap and a drag together left
 the player 700 away at -40%.}
Float Property DRAG_EVERY = 45.0 AutoReadOnly
Float Property DRAG_AFTER_LEAP = 8.0 AutoReadOnly
{A bend only while the player is this close: it is for the hammer, not the spells.}
Int Property ID_RUSH = 0x42F8 AutoReadOnly
{The rush's shock: SPEL ZFW_LB_RushShock (tools/07), a Stagger on the one a melee god lands beside (ZFW_LB_Mechanic: whole
 under the spell temper). The rush itself is a TranslateTo at RUSH_SPEED with the god restrained and half-seen, landed
 with MoveTo on the target's bearing (the manifest's own pattern); a forward power attack follows. Whirlwind Sprint is
 not in Enderal's Skyrim.esm (no SHOU, SPEL or MGEF survive; only MAGShoutSprintFire, its sound, does).}
Float Property RUSH_EVERY = 8.0 AutoReadOnly
Float Property RUSH_FIRST = 3.0 AutoReadOnly
Float Property RUSH_MIN = 300.0 AutoReadOnly
{A melee god rushes a target between RUSH_MIN and RUSH_MAX away (and in sight, when it is the player).}
Float Property RUSH_MAX = 1600.0 AutoReadOnly
Float Property RUSH_STOP = 110.0 AutoReadOnly
{Where a melee god lands: a step out of reach; the forward power attack covers it.}
Float Property RUSH_MAGE_FROM = 800.0 AutoReadOnly
{Morala rushes from this far to RUSH_MAGE_STOP, her casting range.}
Float Property RUSH_MAGE_STOP = 400.0 AutoReadOnly
Float Property RUSH_FLEE_FROM = 280.0 AutoReadOnly
{Esara, the archer, rushes AWAY from a target this close, RUSH_FLEE_TO out, onto a lattice cell centre (128 clear of every trunk).}
Float Property RUSH_FLEE_TO = 700.0 AutoReadOnly
Float Property RUSH_SPEED = 4000.0 AutoReadOnly
{Units a second: 1200 units in 0.3 s.}
Float Property RUSH_WINDUP = 0.25 AutoReadOnly
{Seconds the god gathers itself (sound, shader, dust) before it moves.}
Float Property RUSH_ALPHA = 0.3 AutoReadOnly
Float Property RUSH_SHOCK_RANGE = 220.0 AutoReadOnly
{The shock lands only if the target is still this close when the god does.}
Float Property BOLT_FIRST = 5.0 AutoReadOnly
{A kind with a bolt of its own (Arena.LightbornBolt; Tyr's Railbolt, 2026-11-29) throws it this long after the landing, then
 every BOLT_EVERY s, at a target BOLT_MIN-BOLT_MAX away and in sight, after a BOLT_TELL gold flare. The curator's recording
 of 2026-11-28 16:37: with Railbolt, Flare Storm and Diamond Wall in his spell list Tyr's combat AI sheathed the hammer to
 cast, backed off to casting range and parked there (three traces of three at 290-330 units): a reluctant caster, not the
 relentless hammer the curator asked for. His AI learns no spell now; the script throws the bolt with the hammer in hand,
 as Esara's drag and Erodan's blast are cast. Spells cast this way still carry the spell temper (the caster's perk).}
Float Property BOLT_EVERY = 9.0 AutoReadOnly
Float Property BOLT_MIN = 160.0 AutoReadOnly
Float Property BOLT_MAX = 1400.0 AutoReadOnly
Float Property BOLT_TELL = 0.8 AutoReadOnly
Float Property PRESS_RANGE = 200.0 AutoReadOnly
{The melee gods press the attack: a backstop for a god whose AI dawdles in reach (built on the curator's recording of
 2026-11-29 16:15, "Tyr now does nothing but hold his fists up", first read as a block; the curator's correction: the
 hammer was in his hand and his graph in the unarmed stance, fixed by ZFW_ArenaQuest.SyncHands). Every tick a melee god
 on its feet, weapon out, its target within PRESS_RANGE and no swing of its own for PRESS_IDLE s drops any block and
 attacks: a forward power attack PRESS_POWER of the time (the rush's own event), a standard attack otherwise. LastSwing
 is kept by OnAnimationEvent (weaponSwing / HitFrame), so a god already swinging is left alone.}
Float Property PRESS_IDLE = 3.0 AutoReadOnly
Float Property PRESS_POWER = 0.35 AutoReadOnly
Float Property GROWTH_AT = 0.25 AutoReadOnly
{Morala plants her Spore Growths once per GROWTH_AT of her Health lost: at 75%, 50% and 25% (curator, 2026-11-29,
 recording 17:39: "the 3rd Lightborn is overpowered the healing is too aggressive with the Spore Growths ... only
 triggers the Spore Growths once every 25% health" - until then one grew every 18 s, up to four at a time, each
 healing her 1% a second, and six hits took one down). The curator's design of the same evening ("Add 4 Spores in
 proximity to where she is ... if the player doesn't remove all 4 spores within 10 seconds she heals 25% of her
 health"): a planting is GROWTH_COUNT growths GROWTH_FROM-GROWTH_TO from HER, a quarter of a circle apart give or take
 GROWTH_JITTER (280-420 since the curator's note of 20:40 the same evening, "more spread out, not all next to each other":
 the 150-260 ring of the 19:40 build put them ~280 apart), each gone at
 one hit by an actor or a touch (ZFW_LB_NodeScript; hazards and explosions do not count), each lit by Arena.GrowthLight
 (her manifest green) on tools/08's re-lit mesh; GROWTH_WINDOW s after the planting any growth still standing feeds
 her GROWTH_FEED of her base Health at once and the rest wither (GrowthsFeed); all four torn out in time = nothing.
 The per-tick heal of the earlier builds is gone. Calls counts the plantings. (An intermediate build planted them round
 the player and had two of three die to a hazard and the third to our own burst explosion within a second: Counts.)}
Int Property GROWTH_COUNT = 4 AutoReadOnly
Float Property GROWTH_FROM = 280.0 AutoReadOnly
Float Property GROWTH_TO = 420.0 AutoReadOnly
Float Property GROWTH_JITTER = 25.0 AutoReadOnly
Float Property GROWTH_WINDOW = 10.0 AutoReadOnly
Float Property GROWTH_FEED = 0.25 AutoReadOnly
Float Property GROVE_FIRST = 8.0 AutoReadOnly
{Morala's grove (curator, same evening: "have her attack more and summon spriggans periodically" - "wood elementals"):
 GROVE_COUNT Wood Elementals (Arena.WoodElemental, Enderal's _26E_ForestElemental) GROVE_FIRST s after the landing and
 every GROVE_EVERY s after, while fewer than GROVE_MAX of her minions live, at GROVE_HEALTH of their Health (Summon's
 ring round her). Her own bolt (Arena.LightbornBolt: ZFW_LB_SporeBolt, the Myrad's poison ball under the Mechanic
 keyword, so the spell temper leaves it whole) goes with BoltTick, BOLT_EVERY s, on top of her AI's spells.}
Float Property GROVE_EVERY = 25.0 AutoReadOnly
Int Property GROVE_COUNT = 2 AutoReadOnly
Int Property GROVE_MAX = 4 AutoReadOnly
Float Property GROVE_HEALTH = 1.5 AutoReadOnly
{Irlanda's Ward of Judgement (2026-12-08 evening, curator: "reflect all damage mechanic when her ward is up, the ward
 lasts 10 seconds and then goes on cooldown for 20 seconds"): JUDGE_WARD_FIRST s after the landing and every
 JUDGE_WARD_COOLDOWN s after it falls, she wears Arena.JudgementWard (the vanilla ward look) and Arena.ReflectPerk for
 JUDGE_WARD_SECONDS; the Rage DLL deals every weapon hit and hostile magic Health loss on a perk holder to the attacker
 instead (she takes nothing). Both come off at Finish.}
Float Property JUDGE_WARD_FIRST = 8.0 AutoReadOnly
Float Property JUDGE_WARD_SECONDS = 10.0 AutoReadOnly
Float Property JUDGE_WARD_COOLDOWN = 20.0 AutoReadOnly
Float Property DOUBLE_EVERY = 10.0 AutoReadOnly
{Saldrin's buff (2026-12-08 night, curator: "Saldrin needs a buff, give him an aura that strips the players resistances by 75%
 while his clones are active spawn new clones every 10 seconds ... if all clones are removed your resistances return"): two
 doubles at the landing and two more at 50% as before, and one more every DOUBLE_EVERY s while fewer than DOUBLE_MAX stand
 (CompactMinions drops the dead from the books first, so the 16 slots last the fight; the periodic one comes without the
 banner). While any double stands the player carries DISSECTION_SPELL (ZFW_LB_AbDissection, by file; Dissect): its
 ZFW_LB_DissectionEffect damages every resistance above zero to a quarter each second and restores it on finish. Dissect
 takes it off the moment none stands and at Finish; the effect leaves by itself on a tick outside the run or the wood.}
Int Property DOUBLE_MAX = 6 AutoReadOnly
Int Property DISSECTION_SPELL = 0x4319 AutoReadOnly
Int Property BLIGHT_SPELL = 0x4322 AutoReadOnly
{Malphas' Blight (2026-12-08 night, curator: "When fighting Malphas have all player healing reduced by 60%"): ZFW_LB_AbMalphasBlight,
 by file, on the player from his Begin to his Finish (Blight): hidden perk ZFW_LB_BlightPerk through its effect's PerkToApply
 (Mod Incoming Spell Magnitude x0.4 on every incoming restore-health spell, potion or enchantment: MagicRestoreHealth /
 MagicAlchRestoreHealth on an effect) and HealRateMult -60; ZFW_LB_BlightEffect takes it off by itself outside the run.}

Bool Active = False
ObjectReference[] Nodes
Actor[] Minions
Int[] MinionTag
Int NodeCount = 0
Int MinionCount = 0
Int Calls = 0
Float NextDrag = 0.0
Float LastLeap = 0.0
Float NextStrike = 0.0
Float[] HealthLog
Int LogIndex = 0
Int RewindHits = 0
Bool Rewinding = False
Float NextDrain = 0.0
Float NextStep = 0.0
Float NextBlast = 0.0
Float NextBless = 0.0
Float NextCue = 0.0
Float NextDouble = 0.0
Bool Dissecting = False
Bool Blighting = False
Float NextBend = 0.0
Float NextRush = 0.0
Bool Rushing = False
Bool WardOn = False
Bool JudgeWardOn = False
Float JudgeWardUntil = 0.0
Float NextJudgeWard = 0.0
Spell Drain
Spell Bolt
Float NextBolt = 0.0
Float LastSwing = 0.0
Int Presses = 0
Bool Unlearned = False
Bool Audited = False
Float LastHealth = -1.0
Float LastHitLog = 0.0
Float GrowthDeadline = 0.0
Float NextGrove = 0.0

Function Begin(ZFW_ArenaQuest akArena, Int aiKind)
	Arena = akArena
	Kind = aiKind
	Nodes = new ObjectReference[8]
	Minions = new Actor[16]
	MinionTag = new Int[16]
	NodeCount = 0
	MinionCount = 0
	Calls = 0
	Active = True
	Float now = Utility.GetCurrentRealTime()
	HealthLog = new Float[6]
	Int i = 0
	While i < LOG_SIZE
		HealthLog[i] = GetActorValue("Health")
		i += 1
	EndWhile
	LogIndex = 0
	NextDrag = now + DRAG_FIRST
	LastLeap = now - DRAG_AFTER_LEAP
	NextStrike = now + 9.0
	NextDrain = now + 10.0
	NextStep = now + 8.0
	NextBlast = now + 14.0
	NextBless = now + 20.0
	NextCue = now + 4.0
	NextBend = now + BEND_FIRST
	NextRush = now + RUSH_FIRST
	NextBolt = now + BOLT_FIRST
	NextGrove = now + GROVE_FIRST
	Bolt = Arena.LightbornBolt(Kind)
	LastSwing = now
	RegisterForAnimationEvent(self, "weaponSwing")      ; PressTick: a swing of the god's own resets its idle clock
	RegisterForAnimationEvent(self, "weaponLeftSwing")
	RegisterForAnimationEvent(self, "HitFrame")
	If Kind == 2
		Drain = Game.GetFormFromFile(0x27F3B2, "Triumvirate - Mage Archetypes.esp") as Spell   ; Parasitic Growth
		If Drain == None
			Drain = Game.GetFormFromFile(0x869, "Aero.esl") as Spell                           ; Noxious Stings
		EndIf
	ElseIf Kind == 3
		NextJudgeWard = now + JUDGE_WARD_FIRST
	ElseIf Kind == 4
		Doubles(2)
		NextDouble = now + DOUBLE_EVERY
	ElseIf Kind == 6
		Int p = 0
		While p < 3
			Raise(Arena.PillarBase, 320.0, 8, 0, 2.2)
			p += 1
		EndWhile
		AddSpell(Arena.PillarWard, False)
		WardOn = True
		Arena.AbilityBanner("malphas_pillars")
		Blight(True)
	EndIf
	RegisterForSingleUpdate(TICK)
EndFunction

Event OnUpdate()
	If !Active || IsDead() || !Arena.Running
		Return
	EndIf
	If !Unlearned
		Arena.LightbornUnlearn(Kind, self)      ; spells this kind's AI no longer holds, off a save-loaded god too (2026-11-29: Morala's heals)
		Unlearned = True
	EndIf
	If !Audited
		AuditNodes()                            ; the nodes a save brought along (2026-11-29 evening: four old growths fed Morala from the fog)
		Audited = True
	EndIf
	Float now = Utility.GetCurrentRealTime()
	Float pct = GetActorValuePercentage("Health")
	If Kind == 0
		TyrTick(now, pct)
	ElseIf Kind == 1
		EonTick(now, pct)
	ElseIf Kind == 2
		MoralaTick(now, pct)
	ElseIf Kind == 3
		IrlandaTick(now)
	ElseIf Kind == 4
		QyraTick(now, pct)
	ElseIf Kind == 5
		LethaniTick(now, pct)
	ElseIf Kind == 6
		MalphasTick(now)
	EndIf
	If Active && !IsDead()
		BoltTick(Utility.GetCurrentRealTime())   ; fresh: a kind's tick may have waited (the bend, the rewind)
	EndIf
	If Active && !IsDead()
		RushTick(Utility.GetCurrentRealTime())
	EndIf
	If Active && !IsDead()
		PressTick(Utility.GetCurrentRealTime())
	EndIf
	If Active
		Float next = TICK
		If Kind == 2 && GrowthDeadline > 0.0
			Float left = GrowthDeadline - Utility.GetCurrentRealTime()
			If left < next
				next = left
			EndIf
			If next < 0.25
				next = 0.25
			EndIf
		EndIf
		RegisterForSingleUpdate(next)
	EndIf
EndEvent

Event OnAnimationEvent(ObjectReference akSource, String asEventName)
	If akSource == self
		LastSwing = Utility.GetCurrentRealTime()
	EndIf
EndEvent

Event OnHit(ObjectReference akAggressor, Form akSource, Projectile akProjectile, Bool abPowerAttack, Bool abSneakAttack, Bool abBashAttack, Bool abHitBlocked)
	If Rewinding && akAggressor == Arena.PlayerRef
		RewindHits += 1
	EndIf
	If Kind == 2
		Float t = Utility.GetCurrentRealTime()
		If t - LastHitLog >= 1.0                 ; at most one line a second: what lands on her and what it leaves
			LastHitLog = t
			Debug.Trace("ZFW: Morala hit by " + akAggressor + " with " + akSource + " (power attack " + abPowerAttack + ", blocked " + abHitBlocked + "), Health " + (GetActorValue("Health") as Int))
		EndIf
	EndIf
EndEvent

Function AuditNodes()
	{Once per instance, on its first tick after Begin or after a save made by an older build: every node still on the books is
	 logged (what, where, 3D, enabled, how far from the player) and Morala's are removed - an older build raised six-hit
	 growths round her, up to four, and the 17:39 recording of 2026-11-29 left four standing in the fog for its last 110 s,
	 unhit, after she had rushed across the wood; Save95 kept them and they healed her 2% a second through two more loads
	 ("she still just infinitely heals", nothing planted in either session). A Morala of this build starts with none, so the
	 removal costs her nothing; the quarters rule plants afresh.}
	Int i = 0
	While i < NodeCount
		ObjectReference n = Nodes[i]
		If n != None
			Debug.Trace("ZFW: " + GetDisplayName() + " node " + i + ": " + n.GetBaseObject().GetName() + " " + n + " at (" + (n.GetPositionX() as Int) + ", " + (n.GetPositionY() as Int) + ", " + (n.GetPositionZ() as Int) + "), 3D " + n.Is3DLoaded() + ", enabled " + !n.IsDisabled() + ", deleted " + n.IsDeleted() + ", " + (n.GetDistance(Arena.PlayerRef) as Int) + " from the player")
			If Kind == 2
				ZFW_LB_NodeScript node = n as ZFW_LB_NodeScript
				If node != None
					node.Remove()
				Else
					n.Disable()
					n.Delete()
				EndIf
				Nodes[i] = None
				Debug.Trace("ZFW: Morala's growth " + i + " removed at the audit (an older build's)")
			EndIf
		EndIf
		i += 1
	EndWhile
EndFunction

Event OnDeath(Actor akKiller)
	Finish()
EndEvent

Int Function LivingMinions()
	{How many minions still stand: the arena's gather (GatherAll) sizes its ring by it.}
	Int n = 0
	Int i = 0
	While i < MinionCount
		Actor m = Minions[i]
		If m != None && !m.IsDead()
			n += 1
		EndIf
		i += 1
	EndWhile
	Return n
EndFunction

Function GatherMinions(ObjectReference akStone, Int aiFirst, Int aiTotal)
	{The stone's gather (curator, 2026-11-20): every living minion (soldiers, doubles, memories) takes the next spot
	 on the arena's ring round the stone, after the wave's spawns. Nodes stay: a standard, growth or pillar is a place.}
	Int k = aiFirst
	Int i = 0
	While i < MinionCount
		Actor m = Minions[i]
		If m != None && !m.IsDead()
			Arena.GatherOne(m, akStone, k, aiTotal)
			k += 1
		EndIf
		i += 1
	EndWhile
EndFunction

Function Finish()
	{Nodes and minions gone; the ward off. Called on death and on the run's end (the stone's gather moves the minions,
	 GatherMinions, it never ends the fight).}
	Active = False
	UnregisterForUpdate()
	UnregisterForAnimationEvent(self, "weaponSwing")
	UnregisterForAnimationEvent(self, "weaponLeftSwing")
	UnregisterForAnimationEvent(self, "HitFrame")
	BendOff()
	Int i = 0
	While i < NodeCount
		If Nodes[i] != None
			ZFW_LB_NodeScript node = Nodes[i] as ZFW_LB_NodeScript
			If node != None
				node.Remove()                            ; the node and its glow light
			Else
				Nodes[i].Disable()
				Nodes[i].Delete()
			EndIf
			Nodes[i] = None
		EndIf
		i += 1
	EndWhile
	NodeCount = 0
	i = 0
	While i < MinionCount
		Actor m = Minions[i]
		If m != None
			If !m.IsDead()
				m.Kill()
			EndIf
			m.Disable()
			m.Delete()
			Minions[i] = None
		EndIf
		i += 1
	EndWhile
	MinionCount = 0
	If WardOn
		RemoveSpell(Arena.PillarWard)
		WardOn = False
	EndIf
	If JudgeWardOn
		JudgeWard(False)
	EndIf
	If Dissecting
		Dissect(False)
	EndIf
	If Blighting
		Blight(False)
	EndIf
EndFunction

; ---- Irlanda

Function IrlandaTick(Float afNow)
	{The Ward of Judgement's clock: up for JUDGE_WARD_SECONDS, then JUDGE_WARD_COOLDOWN off (the tick is TICK s, so each
	 edge lands within that of its time).}
	If JudgeWardOn
		If afNow >= JudgeWardUntil
			JudgeWard(False)
			NextJudgeWard = afNow + JUDGE_WARD_COOLDOWN
		EndIf
	ElseIf afNow >= NextJudgeWard && !Rushing && !IsBleedingOut()
		JudgeWard(True)
		JudgeWardUntil = afNow + JUDGE_WARD_SECONDS
	EndIf
EndFunction

Function JudgeWard(Bool abUp)
	If abUp
		AddPerk(Arena.ReflectPerk)
		AddSpell(Arena.JudgementWard, False)
		JudgeWardOn = True
		Arena.AbilityBanner("irlanda_ward")
		Debug.Trace("ZFW: Irlanda's Ward of Judgement up for " + JUDGE_WARD_SECONDS + " s (reflect perk " + HasPerk(Arena.ReflectPerk) + ")")
	Else
		RemovePerk(Arena.ReflectPerk)
		RemoveSpell(Arena.JudgementWard)
		JudgeWardOn = False
		If Active && !IsDead()
			Arena.AbilityBanner("irlanda_ward_down")
		EndIf
		Debug.Trace("ZFW: Irlanda's Ward of Judgement down; next in " + JUDGE_WARD_COOLDOWN + " s")
	EndIf
EndFunction

; ---- shared

ObjectReference Function Raise(Activator akBase, Float afDistance, Int aiHits, Int aiTag, Float afScale, Float afAngle = -1.0, Light akGlow = None, ObjectReference akAround = None)
	{A node afDistance from the god - or from akAround when given (Morala's growths round the player since 2026-11-29 evening) -
	 on bearing afAngle (random below 0), set down on the ground under it (ZP_Aim.GroundBelow, as the lantern posts: the god's
	 own height put a growth on a slope in the air or the earth), with akGlow placed 40 above its base when given (the node
	 owns the light and takes it away).}
	Int slot = FreeNodeSlot()
	If slot < 0
		Debug.Trace("ZFW: " + GetDisplayName() + " raises nothing: all " + Nodes.Length + " node slots stand")
		Return None
	EndIf
	ObjectReference n = PlaceAtMe(akBase, 1, False, True)
	If n == None
		Return None
	EndIf
	ObjectReference centre = akAround
	If centre == None
		centre = self
	EndIf
	Float a = afAngle
	If a < 0.0
		a = Utility.RandomFloat(0.0, 360.0)
	EndIf
	Float px = centre.GetPositionX() + afDistance * Math.Sin(a)      ; never x / y / z: the compiler reads those as the actor's own (CLAUDE.md)
	Float py = centre.GetPositionY() + afDistance * Math.Cos(a)
	Float pz = centre.GetPositionZ()
	n.SetPosition(px, py, pz + 300.0)
	Float[] ground = ZP_Aim.GroundBelow(n, 50.0, 1200.0)
	If ground && ground.Length >= 1
		pz = ground[0]
	EndIf
	n.SetPosition(px, py, pz)
	Float heading = Utility.RandomFloat(0.0, 360.0)
	n.SetAngle(0.0, 0.0, heading)
	ObjectReference glow = None
	If akGlow != None
		glow = PlaceAtMe(akGlow, 1, False, True)
		If glow != None
			glow.SetPosition(px, py, pz + 40.0)
		EndIf
	EndIf
	ObjectReference cloth = None
	If akBase == Arena.StandardBase && Arena.StandardCloth != None
		; 2026-12-08 (curator: "Tyr's banners have no banners on them, it's just the post"): CivilWarBanner02 is a bare frame, two
		; uprights and a crossbar, so Enderal's Nehrimese cloth (_00E_BannerNehrimesian, a wind-blown MoveableStatic hung from its
		; origin) goes on the crossbar, turned with the frame - as Prophecy's War Banner hangs it (ZP_WarBannerEffect)
		cloth = PlaceAtMe(Arena.StandardCloth, 1, False, True)
		If cloth != None
			cloth.SetPosition(px, py, pz + CLOTH_HEIGHT * afScale)
			cloth.SetAngle(0.0, 0.0, heading)
			If afScale != 1.0
				cloth.SetScale(afScale)
			EndIf
		EndIf
	EndIf
	(n as ZFW_LB_NodeScript).Setup(self, aiHits, aiTag, glow, cloth)
	If afScale != 1.0
		n.SetScale(afScale)
	EndIf
	n.Enable()
	If glow != None
		glow.Enable()
	EndIf
	If cloth != None
		cloth.Enable()
	EndIf
	Nodes[slot] = n
	If slot >= NodeCount
		NodeCount = slot + 1
	EndIf
	Return n
EndFunction

Int Function FreeNodeSlot()
	{The first empty slot of Nodes (a broken node leaves None behind). Until 2026-11-29 evening Raise only appended, so after
	 eight raises a god raised nothing more: Morala's second and third plantings of that evening's test raised 0 of 3.}
	Int i = 0
	While i < Nodes.Length
		If Nodes[i] == None
			Return i
		EndIf
		i += 1
	EndWhile
	Return -1
EndFunction

Function NodeBroken(ObjectReference akNode, Int aiTag)
	Int i = 0
	While i < NodeCount
		If Nodes[i] == akNode
			Nodes[i] = None
		EndIf
		i += 1
	EndWhile
	If Kind == 0
		i = 0
		While i < MinionCount
			Actor m = Minions[i]
			If m != None && MinionTag[i] == aiTag && !m.IsDead()
				m.Kill()
			EndIf
			i += 1
		EndWhile
		Arena.AbilityBanner("tyr_standard")
	ElseIf Kind == 6 && WardOn && AliveNodes() == 0
		RemoveSpell(Arena.PillarWard)
		WardOn = False
		Arena.AbilityBanner("malphas_open")
	ElseIf Kind == 2
		Debug.Notification("A growth withers.")
		If GrowthDeadline > 0.0 && AliveNodes() == 0
			GrowthDeadline = 0.0
			Arena.AbilityBanner("morala_withered")
			Debug.Trace("ZFW: Morala's growths all torn out in time; no feeding")
		EndIf
	EndIf
EndFunction

Int Function AliveNodes()
	Int n = 0
	Int i = 0
	While i < NodeCount
		If Nodes[i] != None
			n += 1
		EndIf
		i += 1
	EndWhile
	Return n
EndFunction

Function Summon(ActorBase akBase, Int aiCount, Int aiTag, Float afHealth, Float afSpeed, Bool abGhost)
	Int c = 0
	While c < aiCount && MinionCount < Minions.Length
		Actor m = PlaceAtMe(akBase, 1, False, True) as Actor
		If m != None
			Float a = Utility.RandomFloat(0.0, 360.0)
			m.SetPosition(GetPositionX() + 180.0 * Math.Sin(a), GetPositionY() + 180.0 * Math.Cos(a), GetPositionZ())
			Arena.PrepareMinion(m, afHealth, abGhost)
			If afSpeed != 100.0
				m.SetActorValue("SpeedMult", afSpeed)
			EndIf
			m.Enable()
			m.StartCombat(Arena.PlayerRef)
			Minions[MinionCount] = m
			MinionTag[MinionCount] = aiTag
			MinionCount += 1
		EndIf
		c += 1
	EndWhile
EndFunction

; ---- a god with a bolt of its own: Tyr (2026-11-29)

Function BoltTick(Float afNow)
	{The kind's bolt (BOLT_FIRST): thrown by the script at the combat target, so the god's AI needs no spell and keeps its
	 weapon out. Never mid-rush, bleeding out or knocked down; the player must be in sight (HasLOS answers only with the
	 player on one end). A gold flare BOLT_TELL s before it leaves is the tell.}
	If Bolt == None || afNow < NextBolt || Rushing || IsBleedingOut() || PO3_SKSEFunctions.GetActorKnockState(self) != 0
		Return
	EndIf
	Actor target = GetCombatTarget()
	If target == None || target.IsDead()
		Return
	EndIf
	Float d = GetDistance(target)
	If d < BOLT_MIN || d > BOLT_MAX || (target == Arena.PlayerRef && !HasLOS(target))
		Return
	EndIf
	NextBolt = afNow + BOLT_EVERY
	Arena.ManifestShader.Play(self, BOLT_TELL + 0.4)
	Utility.Wait(BOLT_TELL)
	If IsDead() || !Active || Rushing || target.IsDead()
		Return
	EndIf
	Bolt.Cast(self, target)
	Debug.Trace("ZFW: " + GetDisplayName() + " throws " + Bolt.GetName() + " at " + target.GetDisplayName() + " (" + (d as Int) + " away)")
EndFunction

; ---- every god: the rush (2026-11-28)

Function PressTick(Float afNow)
	{The melee gods press the attack (PRESS_RANGE): Tyr, Irlanda, Saldrin, Erodan, Malphas - never Esara (the archer) or
	 Morala (the caster), never mid-rush, bleeding out, in a kill move, knocked down, sheathed or out of combat. A block
	 is dropped first (blockStop), then the attack event the graph takes from any stance. The press counts as the swing,
	 so a graph that reports none still gets a tick's pace at most.}
	If Kind == 1 || Kind == 2 || afNow - LastSwing < PRESS_IDLE || Rushing || IsBleedingOut() || IsInKillMove() || GetCombatState() == 0 || !IsWeaponDrawn() || PO3_SKSEFunctions.GetActorKnockState(self) != 0
		Return
	EndIf
	Actor target = GetCombatTarget()
	If target == None || target.IsDead()
		Return
	EndIf
	Float d = GetDistance(target)
	If d > PRESS_RANGE
		Return
	EndIf
	Bool blocking = GetAnimationVariableBool("IsBlocking")
	If blocking
		Debug.SendAnimationEvent(self, "blockStop")
		Utility.Wait(0.1)
		If IsDead() || !Active
			Return
		EndIf
	EndIf
	Bool power = Utility.RandomFloat(0.0, 1.0) < PRESS_POWER
	If power
		Debug.SendAnimationEvent(self, "attackPowerStartForward")
	Else
		Debug.SendAnimationEvent(self, "attackStart")
	EndIf
	LastSwing = afNow
	Presses += 1
	Debug.Trace("ZFW: " + GetDisplayName() + " presses the attack (" + (d as Int) + " from " + target.GetDisplayName() + ", was blocking " + blocking + ", power " + power + "; press " + Presses + ")")
EndFunction

Function RushTick(Float afNow)
	{Curator: "Rush forward like Whirlwind Sprint... I want them to feel like Gods with inhuman speed and strength."
	 Every RUSH_EVERY s at most (the first RUSH_FIRST s after the landing), a god in combat with a target it can reach
	 crosses the ground to it in a breath: the melee gods (Tyr, Irlanda, Saldrin, Erodan, Malphas) land RUSH_STOP out,
	 stagger it (ZFW_LB_RushShock) and power-attack; Morala closes to casting range; Esara leaps away from a target at
	 her throat. Never while bleeding out, sitting, in a kill move, mid-rush, or knocked down (PO3's knock state, 0 =
	 on its feet; 2026-11-28 14:42: a rush fired on Tyr's ragdoll and its MoveTo laid the body down beside the player,
	 where it stayed 20 s - the seven are knockdown-immune since, this is the belt to those braces).}
	If afNow < NextRush || Rushing || IsBleedingOut() || GetSitState() != 0 || IsInKillMove() || GetCombatState() == 0 || PO3_SKSEFunctions.GetActorKnockState(self) != 0
		Return
	EndIf
	Actor target = GetCombatTarget()
	If target == None || target.IsDead()
		Return
	EndIf
	Float d = GetDistance(target)
	If Kind == 1
		If d > RUSH_FLEE_FROM
			Return
		EndIf
		Flee(target)
	Else
		If target == Arena.PlayerRef && !HasLOS(target)   ; HasLOS only answers with the player on one end
			Return
		EndIf
		If Kind == 2
			If d < RUSH_MAGE_FROM || d > RUSH_MAX
				Return
			EndIf
			Rush(target, RUSH_MAGE_STOP, False)
		Else
			If d < RUSH_MIN || d > RUSH_MAX
				Return
			EndIf
			Rush(target, RUSH_STOP, True)
		EndIf
	EndIf
	NextRush = Utility.GetCurrentRealTime() + RUSH_EVERY
EndFunction

Function Rush(Actor akTarget, Float afStop, Bool abStrike)
	{The ground between the god and its target, crossed at RUSH_SPEED: restrained (its AI cannot fight the translation),
	 half-seen, the sprint shout's sound and the gold shader, dust where it stood; landed with MoveTo afStop out on the
	 target's current bearing (the translation's end is not trusted: the manifest's lesson), facing it, dust and a gust.
	 abStrike: the shock on the target if it is still within RUSH_SHOCK_RANGE, then a forward power attack.}
	Rushing = True
	Float dx = akTarget.GetPositionX() - GetPositionX()
	Float dy = akTarget.GetPositionY() - GetPositionY()
	Float d = Math.Sqrt(dx * dx + dy * dy)
	If d <= afStop + 1.0
		Rushing = False
		Return
	EndIf
	Float ux = dx / d
	Float uy = dy / d
	Float ex = akTarget.GetPositionX() - ux * afStop
	Float ey = akTarget.GetPositionY() - uy * afStop
	Float ez = akTarget.GetPositionZ()
	Float travel = (d - afStop) / RUSH_SPEED
	If travel < 0.12
		travel = 0.12
	ElseIf travel > 0.6
		travel = 0.6
	EndIf
	Float yaw = GetAngleZ() + GetHeadingAngle(akTarget)
	SetRestrained(True)
	RushCue(travel)
	Utility.Wait(RUSH_WINDUP)
	If IsDead() || !Active
		SetAlpha(1.0, True)
		SetRestrained(False)
		Rushing = False
		Return
	EndIf
	SetAlpha(RUSH_ALPHA)
	TranslateTo(ex, ey, ez, 0.0, 0.0, yaw, RUSH_SPEED, 1080.0)
	Utility.Wait(travel + 0.05)
	StopTranslation()
	If IsDead() || !Active
		SetAlpha(1.0, True)
		SetRestrained(False)
		Rushing = False
		Return
	EndIf
	MoveTo(akTarget, -ux * afStop, -uy * afStop, 0.0, False)
	SetAngle(0.0, 0.0, GetAngleZ() + GetHeadingAngle(akTarget))
	SetAlpha(1.0, True)
	SetRestrained(False)
	RushLand()
	If abStrike
		If GetDistance(akTarget) <= RUSH_SHOCK_RANGE
			Spell shock = Game.GetFormFromFile(ID_RUSH, Arena.PLUGIN_FILE) as Spell
			If shock != None
				shock.Cast(self, akTarget)
			EndIf
		EndIf
		Debug.SendAnimationEvent(self, "attackPowerStartForward")
	EndIf
	Debug.Trace("ZFW: " + GetDisplayName() + " rushes " + (d as Int) + " units in " + travel + " s, lands " + (GetDistance(akTarget) as Int) + " from " + akTarget.GetDisplayName() + " (strike " + abStrike + ")")
	Rushing = False
EndFunction

Function Flee(Actor akTarget)
	{Esara's rush: away from the target, RUSH_FLEE_TO out onto a lattice cell centre (tools/01 puts the trunks on the
	 vertices, so a centre is 128 clear of every tree), inside the wood; a leap to the side when the way out leaves it;
	 the ground there by Prophecy's ZP_Aim.GroundBelow (GroundZ). She lands facing the target, bow up.}
	Float x = GetPositionX()
	Float y = GetPositionY()
	Float dx = x - akTarget.GetPositionX()
	Float dy = y - akTarget.GetPositionY()
	Float d = Math.Sqrt(dx * dx + dy * dy)
	Float ux = 1.0
	Float uy = 0.0
	If d > 1.0
		ux = dx / d
		uy = dy / d
	EndIf
	Float limit = Arena.BOUND - 400.0
	Float ex = Arena.CellCentre(x + ux * RUSH_FLEE_TO)
	Float ey = Arena.CellCentre(y + uy * RUSH_FLEE_TO)
	If Math.Abs(ex) > limit || Math.Abs(ey) > limit
		ex = Arena.CellCentre(x + uy * RUSH_FLEE_TO)
		ey = Arena.CellCentre(y - ux * RUSH_FLEE_TO)
	EndIf
	If Math.Abs(ex) > limit || Math.Abs(ey) > limit
		Return
	EndIf
	Rushing = True
	Float ez = GroundZ(ex, ey, GetPositionZ())
	Float dist = Math.Sqrt((ex - x) * (ex - x) + (ey - y) * (ey - y))
	Float travel = dist / RUSH_SPEED
	If travel < 0.12
		travel = 0.12
	ElseIf travel > 0.6
		travel = 0.6
	EndIf
	SetRestrained(True)
	RushCue(travel)
	Utility.Wait(RUSH_WINDUP)
	If IsDead() || !Active
		SetAlpha(1.0, True)
		SetRestrained(False)
		Rushing = False
		Return
	EndIf
	SetAlpha(RUSH_ALPHA)
	TranslateTo(ex, ey, ez, 0.0, 0.0, GetAngleZ(), RUSH_SPEED, 1080.0)
	Utility.Wait(travel + 0.05)
	StopTranslation()
	If !IsDead() && Active
		SetPosition(ex, ey, ez)
		SetAngle(0.0, 0.0, GetAngleZ() + GetHeadingAngle(akTarget))
	EndIf
	SetAlpha(1.0, True)
	SetRestrained(False)
	RushLand()
	LastLeap = Utility.GetCurrentRealTime()
	Debug.Trace("ZFW: " + GetDisplayName() + " leaps " + (dist as Int) + " units away from " + akTarget.GetDisplayName() + " to " + (ex as Int) + ", " + (ey as Int) + ", " + (ez as Int))
	Rushing = False
EndFunction

Function RushCue(Float afTravel)
	{Whirlwind Sprint's own fire sound (MAGShoutSprintFire, the one record of the shout Enderal kept), the gold shader for
	 the dash, Enderal's dust burst where the god stood.}
	Sound sprint = Game.GetFormFromFile(0x044681, "Skyrim.esm") as Sound      ; MAGShoutSprintFire
	If sprint != None
		sprint.Play(self)
	EndIf
	Arena.ManifestShader.Play(self, RUSH_WINDUP + afTravel + 0.8)
	Explosion dust = Game.GetFormFromFile(0x0EEFB1, "Skyrim.esm") as Explosion   ; _00E_FXDustExplosion
	If dust != None
		PlaceAtMe(dust)
	EndIf
EndFunction

Function RushLand()
	{Dust and a gust where the god lands (High Hrothgar's pushback wind).}
	Explosion dust = Game.GetFormFromFile(0x0EEFB1, "Skyrim.esm") as Explosion   ; _00E_FXDustExplosion
	If dust != None
		PlaceAtMe(dust)
	EndIf
	Sound gust = Game.GetFormFromFile(0x0A3DBE, "Skyrim.esm") as Sound          ; QSTWindHrothgarPushbackSD
	If gust != None
		gust.Play(self)
	EndIf
EndFunction

Float Function GroundZ(Float afX, Float afY, Float afHint)
	{The ground under a point: Prophecy's ZP_Aim.GroundBelow ray from a placed XMarkerHeading 300 above afHint (no collision
	 of its own; the lantern posts' pattern); afHint when nothing answers.}
	Float gz = afHint
	Form probeBase = Game.GetFormFromFile(0x000034, "Skyrim.esm")   ; XMarkerHeading
	If probeBase != None
		ObjectReference probe = PlaceAtMe(probeBase, 1, False, True)
		If probe != None
			probe.SetPosition(afX, afY, afHint + 300.0)
			Float[] ground = ZP_Aim.GroundBelow(probe, 50.0, 1200.0)
			If ground && ground.Length >= 1
				gz = ground[0]
			EndIf
			probe.Delete()
		EndIf
	EndIf
	Return gz
EndFunction

; ---- Tyr: shield wall, archer volley, cavalry charge, each under a standard; the time bend

Function TyrTick(Float afNow, Float afPct)
	If (Calls == 0 && afPct < 0.75) || (Calls == 1 && afPct < 0.5) || (Calls == 2 && afPct < 0.25)
		Calls += 1
		Raise(Arena.StandardBase, 240.0, 10, Calls, 1.0)
		If Calls == 1
			Summon(Arena.SpectralWarrior, 3, Calls, 1.2, 100.0, False)
			Arena.AbilityBanner("tyr_shieldwall")
		ElseIf Calls == 2
			Summon(Arena.SpectralArcher, 3, Calls, 1.0, 100.0, False)
			Arena.AbilityBanner("tyr_archers")
		Else
			Summon(Arena.SpectralChampion, 2, Calls, 1.5, 160.0, False)
			Arena.AbilityBanner("tyr_champions")
		EndIf
	EndIf
	Int i = 0
	While i < MinionCount
		Actor m = Minions[i]
		If m != None && !m.IsDead() && StandardStands(MinionTag[i])
			m.RestoreActorValue("Health", 0.06 * m.GetBaseActorValue("Health"))
		EndIf
		i += 1
	EndWhile
	If afNow >= NextBend && Arena.PlayerRef.GetDistance(self) < BEND_RANGE
		TimeBend()
		NextBend = Utility.GetCurrentRealTime() + BEND_EVERY
	EndIf
EndFunction

Function TimeBend()
	{Tyr's Time Bend (curator, 2026-11-28: "Tyr should slow time and melee as well as spells", then "his time stop
	 shouldn't affect his speed, only ours"): ZFW_LB_TimeBend on the player - half speed and half swing for BEND_SECONDS -
	 while Tyr and the world run on. Cued by the Slow Time shout's in/out sounds and the gold shader, no image space
	 modifier (the curator's taste). The effects carry ZFW_LB_Mechanic, so the spell temper leaves them whole.}
	Spell bend = Game.GetFormFromFile(ID_TIMEBEND, Arena.PLUGIN_FILE) as Spell
	If bend == None
		Debug.Trace("ZFW: Tyr's time bend spell is missing")
		Return
	EndIf
	Arena.AbilityBanner("tyr_timebend")
	Sound bendIn = Game.GetFormFromFile(0x4302, Arena.PLUGIN_FILE) as Sound    ; ZFW_LB_TimeBendIn: SOUN of VOCShoutFXSlowTimeIn 0ADE24 (an SNDR is no Sound)
	If bendIn != None
		bendIn.Play(Arena.PlayerRef)
	EndIf
	Arena.ManifestShader.Play(self, BEND_SECONDS + 0.5)
	bend.Cast(self, Arena.PlayerRef)
	Debug.Trace("ZFW: Tyr bends the player's time for " + BEND_SECONDS + " s (player " + (Arena.PlayerRef.GetDistance(self) as Int) + " away)")
	Utility.Wait(BEND_SECONDS)
	Sound bendOut = Game.GetFormFromFile(0x03966B, "Skyrim.esm") as Sound      ; MAGCloakOut: the shout's out-sound file; its own SOUN 049503 plays only under FS's slow-motion spell (RAO's condition)
	If bendOut != None
		bendOut.Play(Arena.PlayerRef)
	EndIf
EndFunction

Function BendOff()
	{A bend his death or the run's end cuts short comes off the player at once.}
	Spell bend = Game.GetFormFromFile(ID_TIMEBEND, Arena.PLUGIN_FILE) as Spell
	If bend != None && Arena != None
		Arena.PlayerRef.DispelSpell(bend)
	EndIf
EndFunction

Bool Function StandardStands(Int aiTag)
	Int i = 0
	While i < NodeCount
		ObjectReference n = Nodes[i]
		If n != None && (n as ZFW_LB_NodeScript).Tag == aiTag
			Return True
		EndIf
		i += 1
	EndWhile
	Return False
EndFunction

; ---- Esara: chronal drag, the rewind, the marked strike

Function EonTick(Float afNow, Float afPct)
	HealthLog[LogIndex] = GetActorValue("Health")
	LogIndex = (LogIndex + 1) % LOG_SIZE
	If afNow >= NextDrag && !Rushing && afNow - LastLeap >= DRAG_AFTER_LEAP
		Arena.ChronalDrag.Cast(self, Arena.PlayerRef)
		Arena.AbilityBanner("esara_drag")
		NextDrag = afNow + DRAG_EVERY
		Debug.Trace("ZFW: Esara drags the player's hour (player " + (Arena.PlayerRef.GetDistance(self) as Int) + " away; next in " + DRAG_EVERY + " s)")
	EndIf
	If (Calls == 0 && afPct < 0.6) || (Calls == 1 && afPct < 0.3)
		Calls += 1
		Rewind()
	ElseIf afNow >= NextStrike
		FutureStrike()
		NextStrike = Utility.GetCurrentRealTime() + 14.0
	EndIf
EndFunction

Function Rewind()
	Float past = HealthLog[LogIndex]
	Arena.AbilityBanner("esara_rewind")
	Arena.ManifestShader.Play(self, 3.0)
	RewindHits = 0
	Rewinding = True
	Utility.Wait(3.0)
	Rewinding = False
	If IsDead() || !Active
		Return
	EndIf
	If RewindHits >= 3
		Arena.AbilityBanner("esara_rewind_broken")
		Arena.StaggerSpell.Cast(self, self)
	Else
		Float heal = past - GetActorValue("Health")
		If heal > 0.0
			RestoreActorValue("Health", heal)
		EndIf
		Arena.AbilityBanner("esara_rewind_done")
	EndIf
EndFunction

Function FutureStrike()
	ObjectReference mark = Arena.PlayerRef.PlaceAtMe(Arena.MarkLight)
	If mark == None
		Return
	EndIf
	Arena.AbilityBanner("esara_mark")
	Utility.Wait(2.5)
	mark.PlaceAtMe(Arena.FutureStrike)
	If Arena.PlayerRef.GetDistance(mark) < 220.0 && Active
		Arena.PlayerRef.DamageActorValue("Health", 0.3 * Arena.PlayerRef.GetBaseActorValue("Health"))
	EndIf
	mark.Disable()
	mark.Delete()
EndFunction

; ---- Morala: growths that feed her, a drain on the player

Function MoralaTick(Float afNow, Float afPct)
	{A planting of growths once per GROWTH_AT of Health lost (Calls: 1 below 75%, 2 below 50%, 3 below 25%; one planting a
	 tick, so a fall through two quarters plants twice), the feed GROWTH_WINDOW s later if any growth stands; wood
	 elementals every GROVE_EVERY s; every 12 s Parasitic Growth at the player.}
	Int due = ((1.0 - afPct) / GROWTH_AT) as Int
	If due > 3
		due = 3
	EndIf
	If GrowthDeadline > 0.0 && afNow >= GrowthDeadline
		GrowthsFeed()
	ElseIf Calls < due && GrowthDeadline <= 0.0
		Calls += 1
		PlantGrowths(afNow)
	EndIf
	Int n = AliveNodes()
	Float h = GetActorValue("Health")
	If LastHealth >= 0.0
		Debug.Trace("ZFW: Morala Health " + (h as Int) + " (" + ((h - LastHealth) as Int) + " this tick), " + n + " growths standing, planting " + Calls + " of 3, " + ((afPct * 100.0) as Int) + "%, " + LivingMinions() + " elementals")
	EndIf
	LastHealth = h
	If afNow >= NextGrove && LivingMinions() < GROVE_MAX && !IsBleedingOut()
		NextGrove = afNow + GROVE_EVERY
		Int before = MinionCount
		Summon(Arena.WoodElemental, GROVE_COUNT, 2, GROVE_HEALTH, 100.0, False)
		Arena.AbilityBanner("morala_elementals")
		Debug.Trace("ZFW: Morala calls " + (MinionCount - before) + " wood elementals (" + LivingMinions() + " of her minions live)")
	EndIf
	If afNow >= NextDrain && Drain != None
		Drain.Cast(self, Arena.PlayerRef)
		NextDrain = afNow + 12.0
	EndIf
EndFunction

Function GrowthsFeed()
	{The window closed with a growth standing: she mends GROWTH_FEED of her base Health at once and the rest wither.}
	GrowthDeadline = 0.0
	Int standing = AliveNodes()
	If standing <= 0
		Return
	EndIf
	Float before = GetActorValue("Health")
	RestoreActorValue("Health", GROWTH_FEED * GetBaseActorValue("Health"))
	Arena.AbilityBanner("morala_feeds")
	Debug.Trace("ZFW: " + standing + " growths feed Morala: Health " + (before as Int) + " -> " + (GetActorValue("Health") as Int))
	Int i = 0
	While i < NodeCount
		ObjectReference n = Nodes[i]
		If n != None
			ZFW_LB_NodeScript node = n as ZFW_LB_NodeScript
			If node != None
				node.Remove()
			Else
				n.Disable()
				n.Delete()
			EndIf
			Nodes[i] = None
		EndIf
		i += 1
	EndWhile
EndFunction

Function PlantGrowths(Float afNow)
	{GROWTH_COUNT Spore Growths round HER, the first bearing random and the rest a quarter of a circle on, each bearing
	 jittered by up to GROWTH_JITTER degrees, each with its glow light; one hit by an actor or a touch takes one; the window
	 closes GROWTH_WINDOW s from now (GrowthsFeed).}
	Float a = Utility.RandomFloat(0.0, 360.0)
	Int planted = 0
	Int i = 0
	While i < GROWTH_COUNT
		If Raise(Arena.GrowthBase, Utility.RandomFloat(GROWTH_FROM, GROWTH_TO), 1, 0, 1.0, a + i * (360.0 / GROWTH_COUNT) + Utility.RandomFloat(-GROWTH_JITTER, GROWTH_JITTER), Arena.GrowthLight) != None
			planted += 1
		EndIf
		i += 1
	EndWhile
	If planted > 0
		GrowthDeadline = afNow + GROWTH_WINDOW
	EndIf
	Arena.AbilityBanner("morala_growths")
	Debug.Trace("ZFW: Morala plants " + planted + " growths at " + ((GetActorValuePercentage("Health") * 100.0) as Int) + "% Health (planting " + Calls + "); the window closes in " + GROWTH_WINDOW + " s")
	Utility.Wait(0.5)
	i = 0
	While i < NodeCount
		ObjectReference g = Nodes[i]
		If g != None
			Debug.Trace("ZFW: growth " + g + " at (" + (g.GetPositionX() as Int) + ", " + (g.GetPositionY() as Int) + ", " + (g.GetPositionZ() as Int) + "), 3D " + g.Is3DLoaded() + ", enabled " + !g.IsDisabled() + ", " + (g.GetDistance(Arena.PlayerRef) as Int) + " from the player, " + (g.GetDistance(self) as Int) + " from Morala")
		EndIf
		i += 1
	EndWhile
EndFunction

; ---- Saldrin: the doubles, the memories, the cue

Function QyraTick(Float afNow, Float afPct)
	If afNow >= NextCue
		Arena.ManifestSound.Play(self)                    ; the real Saldrin chimes; the doubles never do
		NextCue = afNow + 8.0
	EndIf
	If afNow >= NextDouble
		NextDouble = afNow + DOUBLE_EVERY
		CompactMinions()
		Int standing = LivingDoubles()
		If standing < DOUBLE_MAX && !IsBleedingOut()
			Doubles(1, False)
			Debug.Trace("ZFW: Saldrin splits again (" + LivingDoubles() + " doubles stand; next in " + DOUBLE_EVERY + " s)")
		Else
			Debug.Trace("ZFW: Saldrin holds at " + standing + " doubles")
		EndIf
	EndIf
	Dissect(LivingDoubles() > 0)
	If Calls == 0 && afPct < 0.7
		Calls = 1
		Memories(3)
	ElseIf Calls == 1 && afPct < 0.5
		Calls = 2
		Doubles(2)
	ElseIf Calls == 2 && afPct < 0.3
		Calls = 3
		Memories(3)
	EndIf
EndFunction

Function Doubles(Int aiCount, Bool abBanner = True)
	Int before = MinionCount
	Summon(Arena.SaldrinDouble, aiCount, 9, 1.0, 100.0, False)
	Int i = before
	While i < MinionCount
		Actor m = Minions[i]
		If m != None
			Arena.LightbornGear(Kind, m)
			Arena.SyncHands(m, "Saldrin's double")
			m.SetActorValue("AttackDamageMult", 0.4)
			m.SetActorValue("WeaponSpeedMult", Arena.LB_WEAPON_SPEED)   ; an NPC's reads 0 (= 1): set, never modded
			m.SetActorValue("LeftWeaponSpeedMult", Arena.LB_WEAPON_SPEED)
		EndIf
		i += 1
	EndWhile
	If abBanner
		Arena.AbilityBanner("saldrin_doubles")
	EndIf
	Dissect(LivingDoubles() > 0)
EndFunction

Function Memories(Int aiCount)
	ActorBase b = Arena.MemoryBase()
	If b == None
		Doubles(1)
		Return
	EndIf
	Summon(b, aiCount, 8, 0.4, 100.0, True)
	Arena.AbilityBanner("saldrin_memories")
EndFunction

Int Function LivingDoubles()
	{How many of Saldrin's doubles (tag 9) still stand; the memories (tag 8) are not clones.}
	Int n = 0
	Int i = 0
	While i < MinionCount
		Actor m = Minions[i]
		If m != None && MinionTag[i] == 9 && !m.IsDead()
			n += 1
		EndIf
		i += 1
	EndWhile
	Return n
EndFunction

Function CompactMinions()
	{Dead minions leave the books (their bodies stay for the arena's corpse sweep, never deleted here), so Summon has room: Saldrin's
	 doubles come every DOUBLE_EVERY s for the whole fight.}
	Int w = 0
	Int i = 0
	While i < MinionCount
		Actor m = Minions[i]
		If m != None && !m.IsDead()
			Minions[w] = m
			MinionTag[w] = MinionTag[i]
			w += 1
		EndIf
		i += 1
	EndWhile
	i = w
	While i < MinionCount
		Minions[i] = None
		i += 1
	EndWhile
	MinionCount = w
EndFunction

Function Dissect(Bool abOn)
	{Saldrin's aura on the player: ZFW_LB_AbDissection while a double stands, off the moment none does (curator: "if all clones
	 are removed your resistances return"). The effect's own script does the damaging and the restoring.}
	If abOn == Dissecting
		Return
	EndIf
	Spell sp = Game.GetFormFromFile(DISSECTION_SPELL, Arena.PLUGIN_FILE) as Spell
	If sp == None
		Debug.Trace("ZFW: no Dissection spell 0x" + DISSECTION_SPELL + " in " + Arena.PLUGIN_FILE)
		Return
	EndIf
	If abOn
		Arena.PlayerRef.AddSpell(sp, False)
		Arena.AbilityBanner("saldrin_dissect")
		Debug.Trace("ZFW: Saldrin's Dissection on: the player's resistances fall to a quarter while a double stands")
	Else
		Arena.PlayerRef.RemoveSpell(sp)
		If Active && !IsDead()
			Arena.AbilityBanner("saldrin_mend")
		EndIf
		Debug.Trace("ZFW: Saldrin's Dissection off: no double stands")
	EndIf
	Dissecting = abOn
EndFunction

Function Blight(Bool abOn)
	{Malphas' Blight on the player: BLIGHT_SPELL from his Begin to his Finish (curator: "When fighting Malphas have all player
	 healing reduced by 60%"). The spell's own effect script leaves by itself outside the run.}
	If abOn == Blighting
		Return
	EndIf
	Spell sp = Game.GetFormFromFile(BLIGHT_SPELL, Arena.PLUGIN_FILE) as Spell
	If sp == None
		Debug.Trace("ZFW: no Blight spell 0x" + BLIGHT_SPELL + " in " + Arena.PLUGIN_FILE)
		Return
	EndIf
	If abOn
		Arena.PlayerRef.AddSpell(sp, False)
		Arena.AbilityBanner("malphas_blight")
		Debug.Trace("ZFW: Malphas' Blight on: the player's healing at 40% while he stands")
	Else
		Arena.PlayerRef.RemoveSpell(sp)
		Debug.Trace("ZFW: Malphas' Blight off")
	EndIf
	Blighting = abOn
EndFunction

; ---- Erodan: the shadow step, the unstable blast

Function LethaniTick(Float afNow, Float afPct)
	If afNow >= NextStep && PO3_SKSEFunctions.GetActorKnockState(self) == 0   ; never from a ragdoll (2026-11-28): a MoveTo lays the body down
		ShadowStep()
		NextStep = afNow + 10.0
	EndIf
	If afNow >= NextBlast
		Blast()
		NextBlast = Utility.GetCurrentRealTime() + 6.0 + 10.0 * afPct
	EndIf
EndFunction

Function ShadowStep()
	Actor p = Arena.PlayerRef
	Float a = p.GetAngleZ()
	MoveTo(p, -150.0 * Math.Sin(a), -150.0 * Math.Cos(a), 0.0, False)
	SetAngle(0.0, 0.0, a)
	Arena.ManifestShader.Play(self, 1.5)
	Arena.ManifestSound.Play(self)
	Arena.AbilityBanner("erodan_behind")
EndFunction

Function Blast()
	PlaceAtMe(Arena.UnstableBlast)
	DamageActorValue("Health", 0.03 * GetBaseActorValue("Health"))
	If Arena.PlayerRef.GetDistance(self) < 350.0
		Arena.PlayerRef.DamageActorValue("Health", 0.15 * Arena.PlayerRef.GetBaseActorValue("Health"))
	EndIf
	Arena.AbilityBanner("erodan_spent")
	Arena.StaggerSpell.Cast(self, self)
	SetActorValue("SpeedMult", 40.0)
	ModActorValue("CarryWeight", 1.0)
	ModActorValue("CarryWeight", -1.0)
	Utility.Wait(3.0)
	SetActorValue("SpeedMult", 100.0)
	ModActorValue("CarryWeight", 1.0)
	ModActorValue("CarryWeight", -1.0)
EndFunction

; ---- Malphas: the pillars

Function MalphasTick(Float afNow)
	If WardOn && AliveNodes() == 0
		RemoveSpell(Arena.PillarWard)
		WardOn = False
		Arena.AbilityBanner("malphas_open")
	EndIf
	If afNow >= NextBless && AliveNodes() > 0
		Bless()
		NextBless = afNow + 25.0
	EndIf
EndFunction

Function Bless()
	Int i = 0
	ObjectReference pillar = None
	While i < NodeCount && pillar == None
		pillar = Nodes[i]
		i += 1
	EndWhile
	If pillar != None
		pillar.PlaceAtMe(Arena.ManifestBurst)
	EndIf
	Float frac = 0.12
	If Arena.PlayerRef.GetDistance(self) > 600.0
		frac = 0.22
		Arena.AbilityBanner("malphas_bless_far")
	Else
		Arena.AbilityBanner("malphas_bless")
	EndIf
	RestoreActorValue("Health", frac * GetBaseActorValue("Health"))
EndFunction
