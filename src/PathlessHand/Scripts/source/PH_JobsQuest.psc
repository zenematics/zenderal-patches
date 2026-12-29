Scriptname PH_JobsQuest extends Quest
{Zenderal - Pathless Hand: Halfcrown's radiant jobs (quest PH03_Jobs). Types: 1 heirloom, 2 evidence, 3 contract,
 4 panic, 5 jail break; each is its own quest, restarted per job. Since 2026-11-22 (curator) the player picks the type
 at Halfcrown's, may hold one job of each type at once, and there is no daily wait. Per type: JobStates[t] (0 offerable,
 1 running, 2 done: report it, 3 failed: report it, 4 not offerable now) and JobSeens[t] (crime gold rose while it ran:
 half pay), read by the dialogue. Running jobs are watched every 2 s (tools/phase4_jobs.py has the tables).
 Testing: cqf PH03_Jobs Assign <1-5>.}

Actor Property PlayerRef Auto
Actor Property HalfcrownRef Auto
Faction Property GuildFaction Auto
Faction Property ArkCrime Auto
Faction Property UCCrime Auto
MiscObject Property Gold Auto
GlobalVariable Property GameDaysPassed Auto
GlobalVariable Property TrialDone Auto
GlobalVariable Property JobsDone Auto
; one job at a time until 2026-11-22: read once to carry a running job over (Ensure), then left at 0
GlobalVariable Property JobActive Auto
GlobalVariable Property JobResult Auto
GlobalVariable Property JobReady Auto
GlobalVariable Property NextJob Auto
GlobalVariable Property NextVariant Auto
GlobalVariable Property JobSeen Auto
GlobalVariable[] Property JobStates Auto    ; [1..5] by type ([0] is a placeholder)
GlobalVariable[] Property JobSeens Auto     ; [1..5] by type
GlobalVariable Property PanicCount Auto
GlobalVariable Property PanicGoal Auto
GlobalVariable Property ScrollPrice Auto    ; 35% of the jail break's reward (Odo's prompt shows it)
GlobalVariable Property ScrollSold Auto
Quest[] Property JobQuests Auto             ; [1..5] by type
Topic[] Property RankLines Auto             ; Cutpurse, Shadow, Fingers
Int[] Property RankAt Auto
Int[] Property RankPay Auto
Float[] Property TypePay Auto
ObjectReference[] Property HeirloomChests Auto
MiscObject[] Property Heirlooms Auto
Actor[] Property EvidenceTargets Auto
MiscObject[] Property EvidenceItems Auto
ObjectReference[] Property ContractSpots Auto
ActorBase[] Property ContractMarks Auto
Int[] Property ContractGuards Auto
ActorBase Property ThugBase Auto
WorldSpace[] Property Quarters Auto
ObjectReference[] Property JailSpots Auto
ActorBase[] Property Clients Auto
Cell Property PrisonCell Auto
; renamed 2026-11-20 (was PennyCell): a save keeps an Auto property's value, so saves from the first build held the
; old wing here, never saw the player arrive and never opened the gates
Cell Property HonestPennyCell Auto
ObjectReference Property PennyMark Auto
ObjectReference Property JailDoor Auto      ; SureAI's east cell door: off while a jail break runs
; 2026-11-22 (curator): the cell takes a key, which the lower floor's patrolling guard carries. No script can give a lock
; a key and a save keeps the keyless lock this script once put on JailDoor, so a jail break swaps in our own copy of the
; door (initially disabled, Adept lock that CellKey opens) and puts SureAI's back afterwards.
ObjectReference Property KeyedCellDoor Auto
Key Property CellKey Auto
Actor Property KeyGuard Auto
; guards attack the freed prisoner (curator: they did not react): set hostile to Ark's guards when the prisoner is freed
Faction Property EscapeeFaction Auto
Faction Property GuardFaction Auto
ObjectReference Property SecretLever Auto   ; SureAI's NQ_G_07 escape lever (initially disabled)
ObjectReference Property SecretDoor Auto
Quest Property NQMael Auto
Quest Property NQDijaam Auto
; 2026-11-28: a real scroll now (0x9BD; it was a misc item 0x9B8, which could not be read). New name: a save keeps
; an Auto property's old value
Scroll Property PennyTeleportScroll Auto
Spell Property RecallSpell Auto
Topic Property BarkGreet Auto
Topic Property BarkSlow Auto
Topic Property BarkGuards Auto
Topic Property BarkSeen Auto
Topic Property BarkHome Auto

Bool Property RouteOpen Auto Hidden         ; Benno's old way (the prison trapdoor) passes the player

; per type, [1..5] (created by Ensure: a save from the one-job build has none)
Int[] TIndex                                ; the chosen chest / target / spot / quarter
Int[] TReward
Int[] TCrimeBase
MiscObject[] TItem                          ; the heirloom, the evidence
Actor[] TActor                              ; the evidence target, the contract mark, the prisoner
; the one-job build's state, read once by Ensure
Int CurType
Int CurIndex
Int Reward
Int CrimeBase
MiscObject CurItem
Actor CurActor

Int PocketsBase
Actor[] Spawned                             ; the contract's mark and guards
Actor Leftover                              ; a freed prisoner, removed once the player leaves the bar
Topic PendingRankLine
Bool PendingRecall
Bool Recalling                              ; the recall's teleport is playing: the follow catch-up keeps out
Bool LeverEnabledByUs
Bool InTick
Float NextBark
Float AwaySince
Float LastNow

; Utility.GetCurrentRealTime() starts again from 0 at every game launch while NextBark/AwaySince are saved: after a load
; they belonged to another session. Clock() notices the jump and restarts them from now (2026-11-21, as PH_IntroQuest).
Float Function Clock()
	Float now = Utility.GetCurrentRealTime()
	If LastNow == 0.0 || now < LastNow || now - LastNow > 30.0
		If NextBark > 0.0
			NextBark = now + 10.0
		EndIf
		If AwaySince > 0.0
			AwaySince = now
		EndIf
	EndIf
	LastNow = now
	Return now
EndFunction

Event OnInit()
	Ensure()
	RegisterForSingleUpdate(5.0)
EndEvent

; the per-type arrays, and a job a one-job save has running moved into them (2026-11-22)
; 2026-11-30: never compare an array with None. The game fails that cast ("Cannot cast from None to Int[]") and the
; temp it used stays broken, so the next creates into it failed too ("Cannot create an array into a non-array
; variable"): TIndex was never made, Ensure ran again every tick and remade TItem/TActor, wiping a running job's item
; and target. An array cast to Bool is the safe test.
Function Ensure()
	If TIndex
		Return
	EndIf
	TIndex = new Int[6]
	TReward = new Int[6]
	TCrimeBase = new Int[6]
	TItem = new MiscObject[6]
	TActor = new Actor[6]
	If !Spawned
		Spawned = new Actor[4]
	EndIf
	Int t = JobActive.GetValueInt()
	If t >= 1 && t <= 5
		TIndex[t] = CurIndex
		TReward[t] = Reward
		TCrimeBase[t] = CrimeBase
		TItem[t] = CurItem
		TActor[t] = CurActor
		Int r = JobResult.GetValueInt()
		If r == 1
			SetJobState(t, 2)
		ElseIf r == 3
			SetJobState(t, 3)
		Else
			SetJobState(t, 1)
		EndIf
		JobSeens[t].SetValue(JobSeen.GetValue())
		If t == 5 && Spawned[0] == CurActor
			Spawned[0] = None                       ; the prisoner is TActor[5] now; Spawned is the contract's
		EndIf
		Debug.Trace("[PH jobs] a running job carried over from the one-job build: type " + t)
	EndIf
	JobActive.SetValue(0)
	JobResult.SetValue(0)
	CurActor = None
	CurItem = None
	UpdateOffers()
EndFunction

Int Function JobStateOf(Int t)
	Return JobStates[t].GetValueInt()
EndFunction

Function SetJobState(Int t, Int value)
	JobStates[t].SetValue(value)
EndFunction

Bool Function Busy(Int t)
	Int s = JobStateOf(t)
	Return s == 1 || s == 2 || s == 3
EndFunction

Event OnUpdate()
	If InTick
		RegisterForSingleUpdate(2.0)
		Return
	EndIf
	InTick = True
	Ensure()
	Bool running = False
	Int t = 1
	While t <= 5
		If JobStateOf(t) == 1
			Tick(t)
			running = True
		EndIf
		t += 1
	EndWhile
	UpdateOffers()
	If Leftover != None && !Busy(5) && PlayerRef.GetParentCell() != HonestPennyCell
		Leftover.Disable()
		Leftover.Delete()
		Leftover = None
	EndIf
	Bool talking = UI.IsMenuOpen("Dialogue Menu")
	If JobStateOf(1) == 2 && !talking
		ProtectHeirloom()
	EndIf
	If PendingRankLine != None && !talking
		HalfcrownRef.Say(PendingRankLine)
		PendingRankLine = None
	EndIf
	If PendingRecall && !talking
		PendingRecall = False
		If TActor[5] != None
			RecallSpell.Cast(TActor[5], TActor[5])
		EndIf
	EndIf
	InTick = False
	If running || PendingRankLine != None || PendingRecall || Leftover != None
		RegisterForSingleUpdate(2.0)
	Else
		RegisterForSingleUpdate(10.0)
	EndIf
EndEvent

; ------------------------------------------------------------------ offers
; a type not running is offered when it can be: 0, else 4 (the dialogue lists only 0)
Function UpdateOffers()
	Int t = 1
	While t <= 5
		If !Busy(t)
			If Available(t)
				SetJobState(t, 0)
			Else
				SetJobState(t, 4)
			EndIf
		EndIf
		t += 1
	EndWhile
EndFunction

Bool Function Available(Int t)
	If t == 2
		Return PickEvidence() >= 0
	ElseIf t == 5
		Return !InProgress(NQMael) && !InProgress(NQDijaam)
	EndIf
	Return True
EndFunction

Bool Function InProgress(Quest q)
	Return q != None && q.IsRunning() && !q.IsCompleted()
EndFunction

Int Function PickEvidence()
	Int n = EvidenceTargets.Length
	Int start = Utility.RandomInt(0, n - 1)
	Int i = 0
	While i < n
		Int k = (start + i) % n
		Actor a = EvidenceTargets[k]
		If a != None && !a.IsDead() && !a.IsDisabled()
			Return k
		EndIf
		i += 1
	EndWhile
	Return -1
EndFunction

; ------------------------------------------------------------------ a new job (the player's choice, PH_TIF_Jobs 1-5)
Function Assign(Int t)
	Ensure()
	If t < 1 || t > 5 || Busy(t)
		Return
	EndIf
	If !Available(t)
		SetJobState(t, 4)
		Debug.Notification("Halfcrown thinks better of it.")
		Return
	EndIf
	Quest q = JobQuests[t]
	If q.IsRunning()
		q.Stop()
	EndIf
	q.Reset()
	TActor[t] = None
	TItem[t] = None
	JobSeens[t].SetValue(0)
	Int rank = PlayerRef.GetFactionRank(GuildFaction)
	If rank < 0
		rank = 0
	ElseIf rank > RankPay.Length - 1
		rank = RankPay.Length - 1
	EndIf
	TReward[t] = (RankPay[rank] * TypePay[t]) as Int
	q.Start()
	ReferenceAlias target = q.GetAlias(0) as ReferenceAlias
	Int idx = 0
	If t == 1
		idx = Utility.RandomInt(0, HeirloomChests.Length - 1)
		TItem[1] = Heirlooms[Utility.RandomInt(0, Heirlooms.Length - 1)]
		HeirloomChests[idx].AddItem(TItem[1], 1, True)
		target.ForceRefTo(HeirloomChests[idx])
	ElseIf t == 2
		idx = PickEvidence()
		TActor[2] = EvidenceTargets[idx]
		TItem[2] = EvidenceItems[Utility.RandomInt(0, EvidenceItems.Length - 1)]
		PlayerRef.AddItem(TItem[2], 1)
		target.ForceRefTo(TActor[2])
	ElseIf t == 3
		idx = Utility.RandomInt(0, ContractSpots.Length - 1)
		SpawnMark(idx)
		target.ForceRefTo(TActor[3])
	ElseIf t == 4
		idx = Utility.RandomInt(0, Quarters.Length - 1)
		PanicGoal.SetValue(3 + rank)
		PanicCount.SetValue(0)
		PocketsBase = Game.QueryStat("Pockets Picked")
		q.UpdateCurrentInstanceGlobal(PanicGoal)
		q.UpdateCurrentInstanceGlobal(PanicCount)
	Else
		SpawnClient()
		target.ForceRefTo(TActor[5])
		ScrollSold.SetValue(0)
		ScrollPrice.SetValue(Math.Floor(TReward[5] * 0.35 + 0.5))
		UpdateCurrentInstanceGlobal(ScrollPrice)
		OpenRoute()
		NextBark = 0.0
		AwaySince = 0.0
		Recalling = False
	EndIf
	TIndex[t] = idx
	TCrimeBase[t] = Heat()
	SetJobState(t, 1)
	q.SetStage(10)
	If t == 5
		q.SetObjectiveDisplayed(10)
		q.SetObjectiveDisplayed(12)
	Else
		q.SetObjectiveDisplayed(10 + idx)
	EndIf
	Debug.Trace("[PH jobs] assigned type " + t + ", target " + idx + ", reward " + TReward[t] + ", heat " + TCrimeBase[t])
	RegisterForSingleUpdate(2.0)
EndFunction

Function SpawnMark(Int i)
	ObjectReference spot = ContractSpots[i]
	TActor[3] = spot.PlaceAtMe(ContractMarks[i], 1, True, False) as Actor
	Spawned[0] = TActor[3]
	Int n = 0
	While n < ContractGuards[i] && n < 3
		Spawned[n + 1] = spot.PlaceAtMe(ThugBase, 1, True, False) as Actor
		n += 1
	EndWhile
EndFunction

Function SpawnClient()
	TActor[5] = JailSpots[0].PlaceAtMe(Clients[Utility.RandomInt(0, Clients.Length - 1)], 1, True, False) as Actor
	If KeyedCellDoor != None && CellKey != None
		JailDoor.Disable()
		KeyedCellDoor.Enable()
		KeyedCellDoor.SetOpen(False)
		KeyedCellDoor.Lock(True)
		If KeyGuard != None && !KeyGuard.IsDead()
			KeyGuard.AddItem(CellKey, 1, True)
		EndIf
		Debug.Trace("[PH jobs] jail break: our cell door in, the key on " + KeyGuard)
	Else
		JailDoor.SetOpen(False)
		JailDoor.SetLockLevel(50)
		JailDoor.Lock(True)
	EndIf
EndFunction

Int Function Heat()
	Return ArkCrime.GetCrimeGold() + UCCrime.GetCrimeGold()
EndFunction

; ------------------------------------------------------------------ watching a running job
Function Tick(Int t)
	Quest q = JobQuests[t]
	Int heat = Heat()
	If heat < TCrimeBase[t]
		TCrimeBase[t] = heat
	ElseIf heat > TCrimeBase[t] && JobSeens[t].GetValueInt() == 0
		JobSeens[t].SetValue(1)
		Debug.Trace("[PH jobs] type " + t + " seen: crime gold " + TCrimeBase[t] + " -> " + heat)
		TCrimeBase[t] = heat
		; caught at the job itself fails it: by the evidence target, or picking pockets in the panic's quarter (with
		; several jobs at once, a crime elsewhere only halves the pay)
		If t == 2 && TActor[2] != None && PlayerRef.GetParentCell() == TActor[2].GetParentCell()
			Failed(t)
			Return
		ElseIf t == 4 && PlayerRef.GetWorldSpace() == Quarters[TIndex[4]]
			Failed(t)
			Return
		ElseIf t == 5 && q.GetStage() == 15 && TActor[5] != None
			TActor[5].Say(BarkSeen)
		EndIf
	EndIf
	If t == 1
		If TItem[1] == None
			TItem[1] = HeldHeirloom()
		EndIf
		If TItem[1] != None && PlayerRef.GetItemCount(TItem[1]) > 0
			Done(t)
		EndIf
	ElseIf t == 2
		If TActor[2] != None && TActor[2].GetItemCount(TItem[2]) > 0
			Done(t)
		EndIf
	ElseIf t == 3
		If TActor[3] == None || TActor[3].IsDead()
			Done(t)
		EndIf
	ElseIf t == 4
		Int now = Game.QueryStat("Pockets Picked")
		If now > PocketsBase
			If PlayerRef.GetWorldSpace() == Quarters[TIndex[4]]
				PanicCount.Mod(now - PocketsBase)
				q.UpdateCurrentInstanceGlobal(PanicCount)
				q.SetObjectiveDisplayed(10 + TIndex[4], True, True)
				If PanicCount.GetValue() >= PanicGoal.GetValue()
					Done(t)
				EndIf
			EndIf
			PocketsBase = now
		EndIf
	Else
		TickJail(q)
	EndIf
EndFunction

Function TickJail(Quest q)
	Actor p = TActor[5]
	If p == None
		Return
	EndIf
	If p.IsDead()
		Failed(5)
		Return
	EndIf
	If Recalling || q.GetStage() >= 20
		Return
	EndIf
	Cell here = p.GetParentCell()
	If here == HonestPennyCell
		p.SetPlayerTeammate(False)
		q.SetObjectiveCompleted(10)
		q.SetObjectiveCompleted(11)
		q.SetObjectiveCompleted(12)
		Done(5)
		p.EvaluatePackage()
		If PlayerRef.GetParentCell() == HonestPennyCell
			p.Say(BarkHome)
		EndIf
		Return
	EndIf
	Float now = Clock()
	Int s = q.GetStage()
	If s < 15
		If NextBark == 0.0 && here == PlayerRef.GetParentCell() && PlayerRef.GetDistance(p) < 450.0
			p.Say(BarkGreet)
			NextBark = now + 30.0
		EndIf
		Return
	EndIf
	; following: keep them with the player through doors (the sewer trapdoor is a scripted teleport)
	If here != PlayerRef.GetParentCell()
		If PlayerRef.IsInCombat()
			Return
		EndIf
		If AwaySince == 0.0
			AwaySince = now
		ElseIf now - AwaySince > 3.0
			; in FRONT of the player (80): behind a player who just came through a load door is the door, and past the
			; Penny's door is wall, off the navmesh (Ostric stood frozen there, 2026-11-21)
			Float heading = PlayerRef.GetAngleZ()
			p.MoveTo(PlayerRef, 80.0 * Math.Sin(heading), 80.0 * Math.Cos(heading), 0.0)
			p.EvaluatePackage()
			AwaySince = 0.0
		EndIf
		Return
	EndIf
	AwaySince = 0.0
	If now < NextBark
		Return
	EndIf
	Actor near = Game.FindRandomActorFromRef(p, 1000.0)
	If near != None && near != PlayerRef && near.IsGuard() && !near.IsDead() && !near.IsInCombat()
		p.Say(BarkGuards)
		NextBark = now + 30.0
	ElseIf PlayerRef.GetDistance(p) > 700.0
		p.Say(BarkSlow)
		NextBark = now + 40.0
	EndIf
EndFunction

Function Done(Int t)
	Quest q = JobQuests[t]
	SetJobState(t, 2)
	If t != 5
		q.SetObjectiveCompleted(10 + TIndex[t])
	EndIf
	q.SetStage(20)
	q.SetObjectiveDisplayed(90)
	Debug.Trace("[PH jobs] type " + t + " done, seen " + JobSeens[t].GetValueInt())
EndFunction

Function Failed(Int t)
	Quest q = JobQuests[t]
	SetJobState(t, 3)
	If t == 5
		q.SetObjectiveFailed(10)
		q.SetObjectiveFailed(11)
	Else
		q.SetObjectiveFailed(10 + TIndex[t])
	EndIf
	q.SetStage(30)
	q.SetObjectiveDisplayed(91)
	Debug.Trace("[PH jobs] type " + t + " failed")
EndFunction

; ------------------------------------------------------------------ the heirloom as a quest item (2026-12-26)
; A player sold it by mistake and was stuck: the job was already "done", so Halfcrown only took the heirloom, and giving
; up was only offered before it was found (now it is whenever the player has none: tools/phase4_jobs.py). Once the player
; holds it, the plain item is exchanged for a reference in the job's alias 2 (Quest Object): the game refuses to sell,
; drop or store it. Runs every tick while the job waits for its report, so a save made before this is covered too.
Function ProtectHeirloom()
	ReferenceAlias slot = JobQuests[1].GetAlias(2) as ReferenceAlias
	If slot == None || slot.GetReference() != None
		Return
	EndIf
	If TItem[1] == None
		TItem[1] = HeldHeirloom()
	EndIf
	If TItem[1] == None || PlayerRef.GetItemCount(TItem[1]) < 1
		Return
	EndIf
	ObjectReference one = PennyMark.PlaceAtMe(TItem[1], 1, True)
	If one == None
		Return
	EndIf
	slot.ForceRefTo(one)
	PlayerRef.RemoveItem(TItem[1], 1, True)
	PlayerRef.AddItem(one, 1, True)
	If PlayerRef.GetItemCount(TItem[1]) < 1
		slot.Clear()
		PlayerRef.AddItem(TItem[1], 1, True)
		Debug.Trace("[PH jobs] the heirloom could not be made a quest item, the plain one is back")
	Else
		Debug.Trace("[PH jobs] the heirloom is a quest item now: " + slot.GetReference())
	EndIf
EndFunction

MiscObject Function HeldHeirloom()
	Int i = 0
	While i < Heirlooms.Length
		If PlayerRef.GetItemCount(Heirlooms[i]) > 0
			Return Heirlooms[i]
		EndIf
		i += 1
	EndWhile
	Return None
EndFunction

; out of the player's inventory, quest item or not
Function TakeHeirloom()
	ReferenceAlias slot = JobQuests[1].GetAlias(2) as ReferenceAlias
	If slot != None
		ObjectReference one = slot.GetReference()
		If one != None && PlayerRef.GetItemCount(TItem[1]) > 0
			PlayerRef.RemoveItem(one, 1, True)
		EndIf
		slot.Clear()
	EndIf
	Int n = PlayerRef.GetItemCount(TItem[1])
	If n > 0
		PlayerRef.RemoveItem(TItem[1], n, True)
	EndIf
EndFunction

; ------------------------------------------------------------------ the jail break
Function FreeClient()
	Quest q = JobQuests[5]
	Actor p = TActor[5]
	If p == None || q.GetStage() >= 15
		Return
	EndIf
	q.SetStage(15)
	q.SetObjectiveCompleted(10)
	q.SetObjectiveDisplayed(11)
	p.SetPlayerTeammate(True)
	p.IgnoreFriendlyHits(True)
	; out of the cell, an escapee: the prison's guards attack on sight (Faction.SetEnemy writes both sides at runtime)
	If EscapeeFaction != None && GuardFaction != None
		EscapeeFaction.SetEnemy(GuardFaction)
		p.AddToFaction(EscapeeFaction)
	EndIf
	p.EvaluatePackage()
	NextBark = Clock() + 20.0
EndFunction

; PH_PennyRecallEffect: the prisoner read the Penny scroll. Until 2026-11-22 the job only noticed the arrival by the
; prisoner's cell, which reads as nothing while the Penny is not loaded, so the follow catch-up set them back in front of
; the player 3 s later (curator: "they disappear for a second and reappear next to the player still in the prison")
Function RecallBegin(Actor akPrisoner)
	If akPrisoner != TActor[5]
		Return
	EndIf
	Recalling = True
	AwaySince = 0.0
	akPrisoner.SetPlayerTeammate(False)
	Debug.Trace("[PH jobs] recall: the teleport begins")
EndFunction

Function Recalled(Actor akPrisoner)
	Quest q = JobQuests[5]
	If akPrisoner != TActor[5] || q.GetStage() >= 20
		Recalling = False
		Return
	EndIf
	q.SetObjectiveCompleted(10)
	q.SetObjectiveCompleted(11)
	q.SetObjectiveCompleted(12)
	Done(5)
	akPrisoner.EvaluatePackage()
	Recalling = False
	Debug.Trace("[PH jobs] recall: the prisoner is in the Penny, job done")
EndFunction

Function GiveScroll()
	If TActor[5] == None || PlayerRef.GetItemCount(PennyTeleportScroll) < 1
		Return
	EndIf
	PlayerRef.RemoveItem(PennyTeleportScroll, 1, True)
	PendingRecall = True
	RegisterForSingleUpdate(0.5)
EndFunction

Function BuyScroll()
	Int price = ScrollPrice.GetValueInt()
	If PlayerRef.GetItemCount(Gold) < price || ScrollSold.GetValueInt() != 0
		Return
	EndIf
	PlayerRef.RemoveItem(Gold, price)
	PlayerRef.AddItem(PennyTeleportScroll, 1)
	ScrollSold.SetValue(1)
EndFunction

Bool Function QuestUsesLever()
	Int m = NQMael.GetCurrentStageID()
	Int d = NQDijaam.GetCurrentStageID()
	Return (m >= 45 && m < 70) || (d >= 70 && d < 100)
EndFunction

Bool Function QuestOpensTrapdoor()
	Return NQDijaam.GetCurrentStageID() >= 72 || NQMael.GetCurrentStageID() >= 50
EndFunction

Function OpenRoute()
	If QuestUsesLever()
		Return
	EndIf
	If SecretLever.IsDisabled()
		SecretLever.Enable()
		LeverEnabledByUs = True
	EndIf
	RouteOpen = True
EndFunction

Function CloseRoute()
	RouteOpen = False
	If LeverEnabledByUs && !QuestUsesLever()
		SecretDoor.SetOpen(False)
		SecretLever.Disable()
	EndIf
	LeverEnabledByUs = False
EndFunction

; ------------------------------------------------------------------ the report (PH_TIF_Jobs 30 + type = paid, 40 + type =
; failed / dropped / given up)
Function Report(Int t, Bool ok)
	Ensure()
	If t < 1 || t > 5 || !Busy(t)
		Return
	EndIf
	Quest q = JobQuests[t]
	If ok
		Int pay = TReward[t]
		If JobSeens[t].GetValueInt() != 0
			pay = pay / 2
		EndIf
		If t == 1
			If TItem[1] == None
				TItem[1] = HeldHeirloom()
			EndIf
			If TItem[1] != None
				TakeHeirloom()
			EndIf
		EndIf
		PlayerRef.AddItem(Gold, pay)
		JobsDone.Mod(1)
		q.SetObjectiveCompleted(90)
		q.SetStage(100)
		CheckRank()
		Debug.Trace("[PH jobs] type " + t + " paid " + pay + ", jobs done " + JobsDone.GetValueInt())
	Else
		q.SetStage(110)
		q.FailAllObjectives()
		Debug.Trace("[PH jobs] type " + t + " given up / failed")
	EndIf
	Cleanup(t, ok)
	q.Stop()
	JobSeens[t].SetValue(0)
	SetJobState(t, 0)
	UpdateOffers()
EndFunction

Function Cleanup(Int t, Bool ok)
	If t == 1 && TItem[1] != None
		HeirloomChests[TIndex[1]].RemoveItem(TItem[1], 1, True)
		If !ok
			TakeHeirloom()
		EndIf
	ElseIf t == 2 && !ok && TItem[2] != None
		PlayerRef.RemoveItem(TItem[2], PlayerRef.GetItemCount(TItem[2]), True)
	ElseIf t == 3
		Int i = 0
		While i < Spawned.Length
			If Spawned[i] != None
				Spawned[i].Disable()
				Spawned[i].Delete()
				Spawned[i] = None
			EndIf
			i += 1
		EndWhile
	ElseIf t == 5
		CloseRoute()
		If KeyedCellDoor != None
			KeyedCellDoor.Disable()
			JailDoor.Enable()
		EndIf
		JailDoor.Lock(False)
		If CellKey != None
			If KeyGuard != None
				KeyGuard.RemoveItem(CellKey, KeyGuard.GetItemCount(CellKey), True)
			EndIf
			PlayerRef.RemoveItem(CellKey, PlayerRef.GetItemCount(CellKey), True)
		EndIf
		Actor p = TActor[5]
		If p != None
			If EscapeeFaction != None
				p.RemoveFromFaction(EscapeeFaction)
			EndIf
			If ok
				Leftover = p                        ; stays in the Penny until the player leaves it
			Else
				p.Disable()
				p.Delete()
			EndIf
		EndIf
		Recalling = False
		PendingRecall = False
	EndIf
	TActor[t] = None
	TItem[t] = None
EndFunction

Function CheckRank()
	Int done = JobsDone.GetValueInt()
	Int r = PlayerRef.GetFactionRank(GuildFaction)
	Int i = 0
	While i < RankAt.Length
		If done >= RankAt[i] && r < i + 1
			PlayerRef.SetFactionRank(GuildFaction, i + 1)
			PendingRankLine = RankLines[i]
			r = i + 1
		EndIf
		i += 1
	EndWhile
EndFunction
