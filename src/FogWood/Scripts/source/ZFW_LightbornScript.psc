Scriptname ZFW_LightbornScript extends Actor
{Zenderal - Fog Wood: a Lightborn's fight (one script on each of the seven NPC records, Kind 0-6 in wave order:
 Tyr, Esara, Morala, Irlanda, Saldrin, Erodan, Malphas). ZFW_ArenaQuest.SpawnLightborn calls Begin; a 2 s tick runs the
 kind's mechanic; the nodes it raises (ZFW_LB_NodeScript) report back through NodeBroken; Finish cleans up.
 Curator's table (2026-11-20): Tyr calls formations under standards and bends time (2026-11-28: the world at half
 speed for 4 s while he moves and swings at full pace), Esara drags and rewinds and marks a strike,
 Morala plants growths that feed her, Irlanda judges sins (the quest), Saldrin doubles himself and raises memories,
 Erodan steps through shadow and bursts, Malphas stands behind blessed pillars.}

ZFW_ArenaQuest Property Arena Auto
Int Property Kind Auto
Float Property TICK = 2.0 AutoReadOnly
Int Property LOG_SIZE = 6 AutoReadOnly
{Esara: Health samples kept, one a tick: the rewind returns to the oldest (12 s ago).}
Float Property BEND_SCALE = 0.5 AutoReadOnly
{Tyr's Time Bend: the global time multiplier while it lasts; Tyr's SpeedMult and WeaponSpeedMult are divided by it, so
 he alone keeps his pace. Script-driven: the engine's SlowTime archetype serves the player as caster only.}
Float Property BEND_SECONDS = 4.0 AutoReadOnly
{Real seconds a bend lasts (GetCurrentRealTime; Utility.Wait runs at the bent pace).}
Float Property BEND_EVERY = 20.0 AutoReadOnly
Float Property BEND_FIRST = 12.0 AutoReadOnly
Float Property BEND_RANGE = 700.0 AutoReadOnly
{A bend only while the player is this close: it is for the hammer, not the spells.}

Bool Active = False
ObjectReference[] Nodes
Actor[] Minions
Int[] MinionTag
Int NodeCount = 0
Int MinionCount = 0
Int Calls = 0
Float NextDrag = 0.0
Float NextStrike = 0.0
Float[] HealthLog
Int LogIndex = 0
Int RewindHits = 0
Bool Rewinding = False
Float NextGrowth = 0.0
Float NextDrain = 0.0
Float NextStep = 0.0
Float NextBlast = 0.0
Float NextBless = 0.0
Float NextCue = 0.0
Float NextBend = 0.0
Bool TimeBent = False
Float BendWeaponSpeedBase = 0.0
Bool WardOn = False
Spell Drain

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
	NextDrag = now + 12.0
	NextStrike = now + 9.0
	NextGrowth = now + 6.0
	NextDrain = now + 10.0
	NextStep = now + 8.0
	NextBlast = now + 14.0
	NextBless = now + 20.0
	NextCue = now + 4.0
	NextBend = now + BEND_FIRST
	If Kind == 2
		Drain = Game.GetFormFromFile(0x27F3B2, "Triumvirate - Mage Archetypes.esp") as Spell   ; Parasitic Growth
		If Drain == None
			Drain = Game.GetFormFromFile(0x869, "Aero.esl") as Spell                           ; Noxious Stings
		EndIf
	ElseIf Kind == 4
		Doubles(2)
	ElseIf Kind == 6
		Int p = 0
		While p < 3
			Raise(Arena.PillarBase, 320.0, 8, 0, 2.2)
			p += 1
		EndWhile
		AddSpell(Arena.PillarWard, False)
		WardOn = True
	EndIf
	RegisterForSingleUpdate(TICK)
EndFunction

Event OnUpdate()
	If !Active || IsDead() || !Arena.Running
		Return
	EndIf
	Float now = Utility.GetCurrentRealTime()
	Float pct = GetActorValuePercentage("Health")
	If Kind == 0
		TyrTick(now, pct)
	ElseIf Kind == 1
		EonTick(now, pct)
	ElseIf Kind == 2
		MoralaTick(now)
	ElseIf Kind == 4
		QyraTick(now, pct)
	ElseIf Kind == 5
		LethaniTick(now, pct)
	ElseIf Kind == 6
		MalphasTick(now)
	EndIf
	If Active
		RegisterForSingleUpdate(TICK)
	EndIf
EndEvent

Event OnHit(ObjectReference akAggressor, Form akSource, Projectile akProjectile, Bool abPowerAttack, Bool abSneakAttack, Bool abBashAttack, Bool abHitBlocked)
	If Rewinding && akAggressor == Arena.PlayerRef
		RewindHits += 1
	EndIf
EndEvent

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
	BendOff()
	Int i = 0
	While i < NodeCount
		If Nodes[i] != None
			Nodes[i].Disable()
			Nodes[i].Delete()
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
EndFunction

; ---- shared

ObjectReference Function Raise(Activator akBase, Float afDistance, Int aiHits, Int aiTag, Float afScale)
	If NodeCount >= Nodes.Length
		Return None
	EndIf
	ObjectReference n = PlaceAtMe(akBase, 1, False, True)
	If n == None
		Return None
	EndIf
	Float a = Utility.RandomFloat(0.0, 360.0)
	n.SetPosition(GetPositionX() + afDistance * Math.Sin(a), GetPositionY() + afDistance * Math.Cos(a), GetPositionZ())
	n.SetAngle(0.0, 0.0, Utility.RandomFloat(0.0, 360.0))
	(n as ZFW_LB_NodeScript).Setup(self, aiHits, aiTag)
	If afScale != 1.0
		n.SetScale(afScale)
	EndIf
	n.Enable()
	Nodes[NodeCount] = n
	NodeCount += 1
	Return n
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
		Debug.Notification("The standard falls. Tyr's soldiers fade with it.")
	ElseIf Kind == 6 && WardOn && AliveNodes() == 0
		RemoveSpell(Arena.PillarWard)
		WardOn = False
		Debug.Notification("The last pillar falls silent. Malphas is open to your blade.")
	ElseIf Kind == 2
		Debug.Notification("The growth withers.")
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

; ---- Tyr: shield wall, archer volley, cavalry charge, each under a standard; the time bend

Function TyrTick(Float afNow, Float afPct)
	If (Calls == 0 && afPct < 0.75) || (Calls == 1 && afPct < 0.5) || (Calls == 2 && afPct < 0.25)
		Calls += 1
		Raise(Arena.StandardBase, 240.0, 10, Calls, 1.0)
		If Calls == 1
			Summon(Arena.SpectralWarrior, 3, Calls, 1.2, 100.0, False)
			Debug.Notification("Tyr: Shield wall! Break the standard to break the line.")
		ElseIf Calls == 2
			Summon(Arena.SpectralArcher, 3, Calls, 1.0, 100.0, False)
			Debug.Notification("Tyr: Archers, loose! Break the standard to silence them.")
		Else
			Summon(Arena.SpectralChampion, 2, Calls, 1.5, 160.0, False)
			Debug.Notification("Tyr: Champions, charge! Break the standard to stop them.")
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
	{Tyr's Time Bend (curator, 2026-11-28: "Tyr should slow time and melee as well as spells"): the world runs at
	 BEND_SCALE for BEND_SECONDS real seconds while Tyr's SpeedMult and WeaponSpeedMult are divided by it, so the Father
	 alone keeps his pace and closes with the hammer. Cued by the Slow Time shout's in/out sounds and the gold shader; no
	 image space modifier (the curator's taste). An NPC's WeaponSpeedMult reads 0 and counts as 1: set, never modded.
	 Time through ConsoleUtil's sgtm: vanilla Papyrus has no global time multiplier, and Dismembering Framework's own
	 native is guarded by ZenDFSlowTimeGuard. DF's slow-mo on a kill may end a bend early.
	 Finish ends a bend the run or his death cuts short.}
	Debug.Notification("Tyr: Time bends to the Father.")
	Sound bendIn = Game.GetFormFromFile(0x0ADE24, "Skyrim.esm") as Sound       ; VOCShoutFXSlowTimeIn
	If bendIn != None
		bendIn.Play(self)
	EndIf
	Arena.ManifestShader.Play(self, BEND_SECONDS + 0.5)
	BendWeaponSpeedBase = GetActorValue("WeaponSpeedMult")
	Float base = BendWeaponSpeedBase
	If base <= 0.0
		base = 1.0
	EndIf
	TimeBent = True
	ConsoleUtil.ExecuteCommand("sgtm " + BEND_SCALE)
	SetActorValue("SpeedMult", 100.0 / BEND_SCALE)
	ModActorValue("CarryWeight", 1.0)
	ModActorValue("CarryWeight", -1.0)
	SetActorValue("WeaponSpeedMult", base / BEND_SCALE)
	Debug.Trace("ZFW: Tyr bends time to " + BEND_SCALE + " for " + BEND_SECONDS + " s (player " + (Arena.PlayerRef.GetDistance(self) as Int) + " away)")
	Float until = Utility.GetCurrentRealTime() + BEND_SECONDS
	While Utility.GetCurrentRealTime() < until && Active && !IsDead() && Arena.Running
		Utility.Wait(0.1)
	EndWhile
	BendOff()
EndFunction

Function BendOff()
	{Time and Tyr's pace back to normal; nothing if no bend is on.}
	If !TimeBent
		Return
	EndIf
	TimeBent = False
	ConsoleUtil.ExecuteCommand("sgtm 1")
	SetActorValue("SpeedMult", 100.0)
	ModActorValue("CarryWeight", 1.0)
	ModActorValue("CarryWeight", -1.0)
	SetActorValue("WeaponSpeedMult", BendWeaponSpeedBase)
	Sound bendOut = Game.GetFormFromFile(0x03F594, "Skyrim.esm") as Sound      ; VOCShoutFXSlowTimeOutSD
	If bendOut != None
		bendOut.Play(self)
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
	If afNow >= NextDrag
		Arena.ChronalDrag.Cast(self, Arena.PlayerRef)
		Debug.Notification("Esara drags your hour: you move slower.")
		NextDrag = afNow + 15.0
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
	Debug.Notification("Esara turns back the hour. Strike her three times to break it!")
	Arena.ManifestShader.Play(self, 3.0)
	RewindHits = 0
	Rewinding = True
	Utility.Wait(3.0)
	Rewinding = False
	If IsDead() || !Active
		Return
	EndIf
	If RewindHits >= 3
		Debug.Notification("Esara's rewind breaks. She reels.")
		Arena.StaggerSpell.Cast(self, self)
	Else
		Float heal = past - GetActorValue("Health")
		If heal > 0.0
			RestoreActorValue("Health", heal)
		EndIf
		Debug.Notification("Esara: The hour returns to me.")
	EndIf
EndFunction

Function FutureStrike()
	ObjectReference mark = Arena.PlayerRef.PlaceAtMe(Arena.MarkLight)
	If mark == None
		Return
	EndIf
	Debug.Notification("Esara marks where you stand. Move!")
	Utility.Wait(2.5)
	mark.PlaceAtMe(Arena.FutureStrike)
	If Arena.PlayerRef.GetDistance(mark) < 220.0 && Active
		Arena.PlayerRef.DamageActorValue("Health", 0.3 * Arena.PlayerRef.GetBaseActorValue("Health"))
	EndIf
	mark.Disable()
	mark.Delete()
EndFunction

; ---- Morala: growths that feed her, a drain on the player

Function MoralaTick(Float afNow)
	If afNow >= NextGrowth && AliveNodes() < 4
		Raise(Arena.GrowthBase, 260.0, 6, 0, 1.0)
		Debug.Notification("Morala plants a growth. Cut it down before it feeds her.")
		NextGrowth = afNow + 18.0
	EndIf
	Int n = AliveNodes()
	If n > 0
		RestoreActorValue("Health", 0.02 * n * GetBaseActorValue("Health"))
	EndIf
	If afNow >= NextDrain && Drain != None
		Drain.Cast(self, Arena.PlayerRef)
		NextDrain = afNow + 12.0
	EndIf
EndFunction

; ---- Saldrin: the doubles, the memories, the cue

Function QyraTick(Float afNow, Float afPct)
	If afNow >= NextCue
		Arena.ManifestSound.Play(self)                    ; the real Saldrin chimes; the doubles never do
		NextCue = afNow + 8.0
	EndIf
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

Function Doubles(Int aiCount)
	Int before = MinionCount
	Summon(Arena.SaldrinDouble, aiCount, 9, 1.0, 100.0, False)
	Int i = before
	While i < MinionCount
		Actor m = Minions[i]
		If m != None
			Arena.LightbornGear(Kind, m)
			m.SetActorValue("AttackDamageMult", 0.4)
		EndIf
		i += 1
	EndWhile
	Debug.Notification("Saldrin splits. Only the true one chimes.")
EndFunction

Function Memories(Int aiCount)
	ActorBase b = Arena.MemoryBase()
	If b == None
		Doubles(1)
		Return
	EndIf
	Summon(b, aiCount, 8, 0.4, 100.0, True)
	Debug.Notification("Saldrin turns your memories against you.")
EndFunction

; ---- Erodan: the shadow step, the unstable blast

Function LethaniTick(Float afNow, Float afPct)
	If afNow >= NextStep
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
	Debug.Notification("Erodan: Behind you.")
EndFunction

Function Blast()
	PlaceAtMe(Arena.UnstableBlast)
	DamageActorValue("Health", 0.03 * GetBaseActorValue("Health"))
	If Arena.PlayerRef.GetDistance(self) < 350.0
		Arena.PlayerRef.DamageActorValue("Health", 0.15 * Arena.PlayerRef.GetBaseActorValue("Health"))
	EndIf
	Debug.Notification("Erodan's power slips. He is spent for a moment.")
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
		Debug.Notification("The last pillar falls silent. Malphas is open to your blade.")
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
		Debug.Notification("Malphas blesses a pillar. You kept your distance: he mends the more.")
	Else
		Debug.Notification("Malphas blesses a pillar and mends.")
	EndIf
	RestoreActorValue("Health", frac * GetBaseActorValue("Health"))
EndFunction
