Scriptname PH_IntroQuest extends Quest
{Zenderal - Pathless Hand: "A Nervous Patron" (quest PH01_Intro). Polls once a second until the job is taken.
 0 Ostric waits in The Fat Leoran (calls out once); 20 the escort; 22 the ambush in the Old Marketplace;
 35 Ostric stands behind his chair through Halfcrown's greeting; 36 "Sit, both of you": he sits, and the business
 waits for the player to sit at her table;
 25 to Brakk in the archway (his scene opens the door below); 30 inside The Honest Penny; 33 a word with Bram;
 35 to the booth; 40 Halfcrown's offer; 50 taken.}

ReferenceAlias Property OstricAlias Auto
ReferenceAlias Property ThugAlias Auto
Actor Property PlayerRef Auto
; 2026-12-27: the way in moved from the Marketplace to the Old Marketplace (Undercity Cut Content). Everything about it
; has a new property name, because a save keeps an Auto property's value (were MarketDoor, MarketCell, AmbushMarker,
; AmbushGang and the variable gangReady)
ObjectReference Property PennyEntrance Auto      ; 002C83: the door below the archway
ObjectReference Property PennyFront Auto         ; Brakk's marker in the archway (0x8EA), 900 out from the door
ReferenceAlias Property DoorAlias Auto           ; the objective's target: old saves hold the old door in it
ObjectReference Property HalfcrownRef Auto
ObjectReference Property BrakkRef Auto
; ninth round: the booth moved 120 further back under new FormIDs, so his chair is a new property (BoothSeat held
; 0x8B5 in saves: a save keeps an Auto property's value)
ObjectReference Property OstricChair Auto      ; Ostric's booth seat (0x8BF): he sits there after "Sit, both of you"
ObjectReference Property BoothStand Auto       ; behind his chair (0x8B9): he stands there through Halfcrown's greeting
ObjectReference Property PennySetDown Auto     ; on the stair landing at the navmesh's height (0x8B8): BringOstric's spot
Scene Property BoothSeatedScene Auto           ; the business, once the player sits (PH01_BoothSeatedScene)
ObjectReference Property BramRef Auto
ObjectReference Property BramMeet Auto         ; the marker in front of Bram (0x8B7) where Ostric stops to speak
Scene Property BramScene Auto
Cell Property FatLeoranCell Auto
Cell Property MainCavernCell Auto
Cell Property OldMarketCell Auto
; renamed 2026-11-20 (was PennyCell): a save keeps an Auto property's value, so saves from the first build held the
; old wing here, never saw the player arrive and never opened the gates
Cell Property HonestPennyCell Auto
ActorBase Property ThugBase Auto
Scene Property DoorScene Auto
Scene Property BoothScene Auto
Scene Property AmbushScene Auto
Topic Property BarkGreet Auto
Topic Property BarkLeave Auto
Topic[] Property BarkStreets Auto
Topic Property BarkGate Auto
Topic Property BarkEnter Auto
Topic[] Property BarkWander Auto
Topic Property BarkKnock Auto
Topic Property BarkAfterFight Auto
Topic Property BarkOstricKill Auto
Topic Property BarkWait Auto
GlobalVariable Property Appointment Auto
MiscObject Property Gold Auto
Quest Property TrialQuest Auto
Quest Property HideoutQuest Auto

; The ambush: a gang of three waits in the Old Marketplace, on the way from the Town Hall Square to the archway (marker
; 0x8EC; placed, initially disabled, leader first), enabled when Ostric is hired (the player is in The Fat Leoran then);
; spawning one in sight read as jarring. ThugBase (the spawned thug's NPC) is no longer used.
ObjectReference Property AmbushSpot Auto
Actor[] Property OldMarketGang Auto

Bool greeted
Bool leftTavern
Int streetBarks
Float nextStreetBark
Float nextWanderBark
Bool gateBark
Float enterBarkAt
Bool knocked
Float awaySince
Bool fightStarted
Float ambushAt
Bool thugDead
Bool oldMarketReady
Actor lastThugKiller
Bool stuckNudged
Bool seatedSceneStarted
Float seatedSceneAt
Float seatWaitSince
Bool doorSceneStarted
Float doorSceneAt
Float knockAt
Bool doorOpen
Bool bramSceneStarted
Float bramWaitSince
Float bramSceneAt
Bool boothArrived
Float boothWaitSince
Bool boothSceneStarted
Float boothSceneAt
Float lastNow
Float stuckSince
Float lastPosX
Float lastPosY

; Utility.GetCurrentRealTime() starts again from 0 at every game launch, while the timestamps above are saved: after a
; load they belonged to another session, and a wait saved at 3000 s held for 50 minutes (2026-11-21: a save from an
; older build knew Ostric had knocked but not when, and opened the door 2 s after loading, before Brakk's scene).
; Clock() notices the jump (time going back, or 30 s without a tick) and restarts every running wait from now.
Float Function Clock()
	Float now = Utility.GetCurrentRealTime()
	If lastNow == 0.0 || now < lastNow || now - lastNow > 30.0
		RestartTimers(now)
	EndIf
	lastNow = now
	Return now
EndFunction

Function RestartTimers(Float now)
	If nextStreetBark > 0.0
		nextStreetBark = now + 15.0
	EndIf
	If nextWanderBark > 0.0
		nextWanderBark = now + 10.0
	EndIf
	If enterBarkAt > 0.0
		enterBarkAt = now + 3.0
	EndIf
	If awaySince > 0.0
		awaySince = now
	EndIf
	If ambushAt > 0.0
		ambushAt = now
	EndIf
	If knocked && !doorOpen
		knockAt = now
	EndIf
	If doorSceneAt > 0.0
		doorSceneAt = now
	EndIf
	If bramWaitSince > 0.0
		bramWaitSince = now
	EndIf
	If bramSceneAt > 0.0
		bramSceneAt = now
	EndIf
	If boothWaitSince > 0.0
		boothWaitSince = now
	EndIf
	If boothSceneAt > 0.0
		boothSceneAt = now
	EndIf
	If seatedSceneAt > 0.0
		seatedSceneAt = now
	EndIf
	If seatWaitSince > 0.0
		seatWaitSince = now
	EndIf
	stuckSince = 0.0
	If lastNow > 0.0 || knocked
		Debug.Trace("[PH intro] new session (real time " + now + ", last tick " + lastNow + "): running waits restart")
	EndIf
EndFunction

Event OnInit()
	RegisterForSingleUpdate(2.0)
EndEvent

Event OnUpdate()
	Int s = GetStage()
	If s >= 50
		Return
	EndIf
	RegisterForSingleUpdate(1.0)          ; first: an error below must not end the loop
	Actor ostric = OstricAlias.GetActorRef()
	If ostric == None
		Return
	EndIf
	If DoorAlias != None && PennyEntrance != None && DoorAlias.GetReference() != PennyEntrance
		DoorAlias.ForceRefTo(PennyEntrance)
		Debug.Trace("[PH intro] the objective points at the Old Marketplace's door now")
	EndIf
	If s < 20
		TickTavern(ostric)
	ElseIf s < 30
		TickEscort(ostric, s)
	Else
		TickPenny(ostric, s)
	EndIf
EndEvent

Function TickTavern(Actor ostric)
	If !greeted && PlayerRef.GetParentCell() == FatLeoranCell && PlayerRef.GetDistance(ostric) < 450.0
		greeted = True
		ostric.Say(BarkGreet)
	EndIf
EndFunction

; "I'll take you." (PH_TIF_Intro step 1)
Function Hire()
	If GetStage() >= 20
		Return
	EndIf
	Actor ostric = OstricAlias.GetActorRef()
	PlayerRef.AddItem(Gold, 50)
	ostric.SetPlayerTeammate(True, False)
	ReadyThugs()                            ; the gang takes its place in the Old Marketplace, far from the player
	SetStage(20)
	SetObjectiveDisplayed(20)
	nextStreetBark = Clock() + 30.0
	ostric.EvaluatePackage()
EndFunction

Function TickEscort(Actor ostric, Int s)
	Float now = Clock()
	Cell here = PlayerRef.GetParentCell()
	If here == HonestPennyCell
		EnterPenny(ostric)
		Return
	EndIf
	; a save made after the hiring by an earlier build: set the gang out of the player's sight
	If s == 20 && !oldMarketReady && (here != OldMarketCell || AmbushSpot == None || PlayerRef.GetDistance(AmbushSpot) > 1500.0)
		ReadyThugs()
	EndIf
	If s == 22
		CheckThugs()
	EndIf
	; keep him with the player through every door
	If ostric.GetParentCell() != here
		If PlayerRef.IsInCombat()
			Return
		EndIf
		If awaySince == 0.0
			awaySince = now
		ElseIf now - awaySince > 3.0
			BringOstric(ostric)
			awaySince = 0.0
		EndIf
		Return
	EndIf
	awaySince = 0.0
	If s == 22
		If !fightStarted && !AmbushScene.IsPlaying() && now - ambushAt > 2.0
			fightStarted = True
			Int i = 0
			While i < OldMarketGang.Length
				Actor t = OldMarketGang[i]
				If t != None && !t.IsDisabled() && !t.IsDead()
					t.StartCombat(PlayerRef)
				EndIf
				i += 1
			EndWhile
			Actor spawned = ThugAlias.GetActorRef()      ; a save from before the ninth round: the thug it spawned
			If spawned != None && !spawned.IsDead() && OldMarketGang.Find(spawned) < 0
				spawned.StartCombat(PlayerRef)
			EndIf
			; Brakk holds the archway, 1100 away: no StartCombat on him
		EndIf
		Return
	EndIf
	If !leftTavern && here != FatLeoranCell
		leftTavern = True
		ostric.Say(BarkLeave)
		Return
	EndIf
	If here == MainCavernCell && !gateBark
		gateBark = True
		ostric.Say(BarkGate)
		enterBarkAt = now + 7.0
		Return
	EndIf
	If enterBarkAt > 0.0 && now > enterBarkAt
		enterBarkAt = 0.0
		ostric.Say(BarkEnter)
		Return
	EndIf
	; the leader's scene once the player is within 700 of him; straight to the fight if the player struck first, or
	; reached the archway without passing them (they come to him)
	If s == 20 && here == OldMarketCell
		Actor leader = Leader()
		If leader != None && GangInCombat()
			StartAmbush(ostric, True)
			Return
		ElseIf leader != None && PlayerRef.GetDistance(leader) < 700.0
			StartAmbush(ostric, False)
			Return
		ElseIf PlayerRef.GetDistance(PennyFront) < 600.0
			StartAmbush(ostric, True)
			Return
		EndIf
	EndIf
	If s == 25
		TickDoor(ostric, now)
		Return
	EndIf
	If here != None && !here.IsInterior() && streetBarks < BarkStreets.Length && now > nextStreetBark
		ostric.Say(BarkStreets[streetBarks])
		streetBarks += 1
		nextStreetBark = now + 45.0
		Return
	EndIf
	If PlayerRef.GetDistance(ostric) > 900.0 && now > nextWanderBark
		ostric.Say(BarkWander[Utility.RandomInt(0, BarkWander.Length - 1)])
		nextWanderBark = now + 25.0
	EndIf
EndFunction

; stage 25 at the archway: Ostric's "Here we are", Brakk's scene where he stands (in the archway, 900 out from the
; door), and his "Inside." unlocks the door for the visit (PH_Appointment). If the scene cannot run (Brakk not loaded),
; the door opens 30 s after Ostric's line anyway.
Function TickDoor(Actor ostric, Float now)
	If doorOpen
		Return
	EndIf
	If PlayerRef.GetParentCell() != OldMarketCell
		If knocked && !doorSceneStarted
			knocked = False                  ; a save made at the old door: he says it again at the new one
		EndIf
		Return
	EndIf
	If !knocked
		If PlayerRef.GetDistance(PennyFront) < 350.0
			knocked = True
			knockAt = now
			ostric.Say(BarkKnock)
		EndIf
		Return
	EndIf
	If !doorSceneStarted
		If now - knockAt > 4.0 && BrakkRef.Is3DLoaded() && ostric.GetDistance(BrakkRef) < 900.0
			doorSceneStarted = True
			doorSceneAt = now
			DoorScene.Start()
			Debug.Trace("[PH intro] door scene started, playing " + DoorScene.IsPlaying())
		ElseIf now - knockAt > 30.0
			OpenDoor("no door scene (Brakk not loaded or Ostric too far)")
		EndIf
	ElseIf !DoorScene.IsPlaying() && now - doorSceneAt > 2.0
		OpenDoor("door scene done")
	EndIf
EndFunction

Function OpenDoor(String why)
	doorOpen = True
	Appointment.SetValue(1)
	(HideoutQuest as PH_HideoutQuest).UpdateGates()
	Actor brakk = BrakkRef as Actor
	If brakk != None
		brakk.EvaluatePackage()                 ; PH_BrakkAside (Appointment 1): he steps out beside the archway now
	EndIf
	Debug.Trace("[PH intro] the door opens: " + why)
EndFunction

; set Ostric down 80 units IN FRONT of the player. Until 2026-11-21 it was 120 behind: the player comes out of a load door
; facing away from it, so behind was the door - in the Penny past the door (x -620; the navmesh ends at -540), inside
; the wall, where he never took a step (fifth and sixth tests: "stands at the top doing nothing")
; Ninth round: in the Penny, onto PennySetDown instead, a marker on the stair landing at the navmesh's height. Set down
; at the player's height (z 10.9, the floor under a navmesh at 17.6) his travel package found no path and the AI fell
; back to his own sit package: he stood at the stairs until the watchdog teleported him to Bram (test 9).
Function BringOstric(Actor ostric)
	If PennySetDown != None && PlayerRef.GetParentCell() == HonestPennyCell
		ostric.MoveTo(PennySetDown)
	Else
		Float heading = PlayerRef.GetAngleZ()
		ostric.MoveTo(PlayerRef, 80.0 * Math.Sin(heading), 80.0 * Math.Cos(heading), 0.0)
	EndIf
	ostric.EvaluatePackage()
	Debug.Trace("[PH intro] Ostric set down by the player at " + ostric.GetPositionX() + ", " + ostric.GetPositionY() + ", " + ostric.GetPositionZ())
EndFunction

; the gang takes its place: enabled where the plugin stands them (the player is elsewhere: see Hire / TickEscort)
Function ReadyThugs()
	If oldMarketReady
		Return
	EndIf
	oldMarketReady = True
	Int i = 0
	While i < OldMarketGang.Length
		Actor t = OldMarketGang[i]
		If t != None && t.IsDisabled() && !t.IsDead()
			t.Enable()
			t.EvaluatePackage()
		EndIf
		i += 1
	EndWhile
	Debug.Trace("[PH intro] the gang waits in the Old Marketplace (" + OldMarketGang.Length + "), the player in " + PlayerRef.GetParentCell())
EndFunction

; the first of the gang still standing (the leader speaks the scene: his alias is the scene's thug)
Actor Function Leader()
	Int i = 0
	While i < OldMarketGang.Length
		Actor t = OldMarketGang[i]
		If t != None && !t.IsDisabled() && !t.IsDead()
			Return t
		EndIf
		i += 1
	EndWhile
	Return None
EndFunction

Bool Function GangInCombat()
	Int i = 0
	While i < OldMarketGang.Length
		Actor t = OldMarketGang[i]
		If t != None && !t.IsDisabled() && !t.IsDead() && t.IsInCombat()
			Return True
		EndIf
		i += 1
	EndWhile
	Return False
EndFunction

Int Function ThugsAlive()
	Int n = 0
	Int i = 0
	While i < OldMarketGang.Length
		Actor t = OldMarketGang[i]
		If t != None && !t.IsDisabled() && !t.IsDead()
			n += 1
		EndIf
		i += 1
	EndWhile
	Actor spawned = ThugAlias.GetActorRef()
	If spawned != None && !spawned.IsDead() && OldMarketGang.Find(spawned) < 0
		n += 1
	EndIf
	Return n
EndFunction

; abNoScene: the player reached the archway without passing the gang, or struck first: no scene, they come to the fight
Function StartAmbush(Actor ostric, Bool abNoScene)
	ReadyThugs()
	Actor leader = Leader()
	If leader == None
		SetStage(25)
		SetObjectiveDisplayed(25)
		Return
	EndIf
	ThugAlias.ForceRefTo(leader)
	ambushAt = Clock()
	SetObjectiveCompleted(20)
	SetStage(22)
	If abNoScene
		Debug.Trace("[PH intro] ambush without the scene: the player " + PlayerRef.GetDistance(leader) + " from the leader, gang in combat " + GangInCombat())
	Else
		AmbushScene.Start()
		Debug.Trace("[PH intro] ambush: the leader's scene, the player " + PlayerRef.GetDistance(leader) + " away")
	EndIf
EndFunction

; PH_ThugAlias.OnDeath (the leader); the others are counted by CheckThugs each tick
Function ThugDied(Actor akKiller)
	lastThugKiller = akKiller
	CheckThugs()
EndFunction

; the whole gang down: Ostric's line (his own if he killed the leader), then on to the door
Function CheckThugs()
	If thugDead || GetStage() >= 25 || ThugsAlive() > 0
		Return
	EndIf
	thugDead = True
	Actor ostric = OstricAlias.GetActorRef()
	If ostric != None
		If lastThugKiller == ostric
			ostric.Say(BarkOstricKill)
		Else
			ostric.Say(BarkAfterFight)
		EndIf
	EndIf
	Debug.Trace("[PH intro] the gang is down")
	SetStage(25)
	SetObjectiveDisplayed(25)
EndFunction

; once the player is inside the Penny, the gang (dead or not) is taken out of the Old Marketplace
Function TidyThugs()
	Int i = 0
	While i < OldMarketGang.Length
		Actor t = OldMarketGang[i]
		If t != None && !t.IsDisabled()
			t.Disable()
		EndIf
		i += 1
	EndWhile
EndFunction

Function EnterPenny(Actor ostric)
	If GetStage() >= 30
		Return
	EndIf
	Appointment.SetValue(1)
	(HideoutQuest as PH_HideoutQuest).UpdateGates()
	(HideoutQuest as PH_HideoutQuest).Migrate()     ; the cast of a first-build save still stands in the old wing
	(HideoutQuest as PH_HideoutQuest).StartTicking()
	If ostric.GetParentCell() != HonestPennyCell
		BringOstric(ostric)
	EndIf
	PlayerRef.AddItem(Gold, 50)
	TidyThugs()
	SetObjectiveCompleted(20)
	SetObjectiveCompleted(25)
	SetStage(30)
	Debug.Trace("[PH intro] inside The Honest Penny")
EndFunction

Function TickPenny(Actor ostric, Int s)
	Float now = Clock()
	If s == 30
		; Brakk's scene played outside the door (stage 25): Ostric walks to Bram first (PH_OstricToBram)
		SetStage(33)
		SetObjectiveDisplayed(35)
		ostric.EvaluatePackage()
		bramWaitSince = 0.0
		Debug.Trace("[PH intro] stage 33: Ostric to Bram, from " + ostric.GetPositionX() + ", " + ostric.GetPositionY() + ", " + ostric.GetPositionZ() + ", package " + ostric.GetCurrentPackage())
	ElseIf s == 33
		; their three lines play where Bram stands (curator 2026-11-21: in one booth scene Ostric walked past Bram and
		; sat down while they spoke): once Ostric is at the marker and the player close, or 20 s after he arrived
		WatchStuck(ostric, now, BramMeet, 120.0)
		If !bramSceneStarted
			If ostric.GetDistance(BramMeet) < 120.0
				If bramWaitSince == 0.0
					bramWaitSince = now
				EndIf
				If PlayerRef.GetDistance(BramRef) < 600.0 || now - bramWaitSince > 20.0
					bramSceneStarted = True
					bramSceneAt = now
					BramScene.Start()
					Debug.Trace("[PH intro] Bram scene started, playing " + BramScene.IsPlaying())
				EndIf
			EndIf
		ElseIf !BramScene.IsPlaying() && now - bramSceneAt > 2.0
			SetStage(35)
			ostric.EvaluatePackage()
			Debug.Trace("[PH intro] stage 35: Ostric to the booth, from " + ostric.GetPositionX() + ", " + ostric.GetPositionY() + ", " + ostric.GetPositionZ() + ", package " + ostric.GetCurrentPackage())
		EndIf
	ElseIf s == 35
		; ninth round (curator): he walks into the booth room and stands behind his chair (PH_OstricStandBooth) for
		; Halfcrown's greeting, which ends on her "Sit, both of you" and Bram's "Mm."
		WatchStuck(ostric, now, BoothStand, 150.0)
		If !boothArrived
			If PlayerRef.GetDistance(HalfcrownRef) < 500.0
				boothArrived = True
				boothWaitSince = now
			EndIf
		ElseIf !boothSceneStarted
			; wait for Ostric to reach his spot (25 s at most)
			If ostric.GetDistance(BoothStand) < 150.0 || now - boothWaitSince > 25.0
				boothSceneStarted = True
				boothSceneAt = now
				BoothScene.Start()
				Debug.Trace("[PH intro] booth greeting started, playing " + BoothScene.IsPlaying() + ", Ostric " + ostric.GetDistance(BoothStand) + " from his spot")
			EndIf
		ElseIf !BoothScene.IsPlaying() && now - boothSceneAt > 1.0
			SetStage(36)                            ; PH_OstricSitBooth1: he sits now
			SetObjectiveDisplayed(36)
			ostric.EvaluatePackage()
			seatWaitSince = now
			Debug.Trace("[PH intro] stage 36: Sit, both of you. Ostric's package " + ostric.GetCurrentPackage())
		EndIf
	ElseIf s == 36
		; the business waits for the player to sit at her table (curator), and for Ostric (20 s at most)
		WatchStuck(ostric, now, OstricChair, 150.0)
		If !seatedSceneStarted
			Bool playerSat = PlayerRef.GetSitState() == 3 && PlayerRef.GetDistance(HalfcrownRef) < 350.0
			If playerSat && (ostric.GetSitState() == 3 || now - seatWaitSince > 20.0)
				seatedSceneStarted = True
				seatedSceneAt = now
				SetObjectiveCompleted(36)
				BoothSeatedScene.Start()
				Debug.Trace("[PH intro] the player sat: business scene started, playing " + BoothSeatedScene.IsPlaying() + ", Ostric sitting " + ostric.GetSitState())
			EndIf
		ElseIf !BoothSeatedScene.IsPlaying() && now - seatedSceneAt > 2.0
			SetObjectiveCompleted(35)
			SetStage(40)
			SetObjectiveDisplayed(40)
			Debug.Trace("[PH intro] stage 40: Halfcrown's offer")
		EndIf
	EndIf
EndFunction

; stage 35: Ostric walks to the booth. If he has not moved 16 units in 6 s and is still far from it, he is stuck (the
; first False Dog build set arrivals 23 units under the stair landing, and saves keep him standing there below the
; navmesh, 2026-11-21): log it and move him onto his goal (stage 33 the marker in front of Bram, 35 his booth seat),
; as PH_TrialQuest does when he gets stuck.
Function WatchStuck(Actor ostric, Float now, ObjectReference goal, Float near)
	If goal == None || ostric.GetDistance(goal) < near || ostric.GetSitState() != 0
		stuckSince = 0.0
		Return
	EndIf
	Float dx = ostric.GetPositionX() - lastPosX
	Float dy = ostric.GetPositionY() - lastPosY
	lastPosX = ostric.GetPositionX()
	lastPosY = ostric.GetPositionY()
	If dx * dx + dy * dy > 256.0
		stuckSince = 0.0
		stuckNudged = False
	ElseIf stuckSince == 0.0
		stuckSince = now
	ElseIf now - stuckSince > 6.0 && !stuckNudged
		; ninth round: first ask his AI again (a package that found no path stays dropped until re-evaluated)
		stuckNudged = True
		ostric.EvaluatePackage()
		Debug.Trace("[PH intro] Ostric still at " + ostric.GetPositionX() + ", " + ostric.GetPositionY() + ", " + ostric.GetPositionZ() + ", package " + ostric.GetCurrentPackage() + ": packages re-evaluated, now " + ostric.GetCurrentPackage())
	ElseIf now - stuckSince > 18.0
		Debug.Trace("[PH intro] Ostric stuck at " + ostric.GetPositionX() + ", " + ostric.GetPositionY() + ", " + ostric.GetPositionZ() + ", package " + ostric.GetCurrentPackage() + ": moved to " + goal)
		ostric.MoveTo(goal)
		ostric.EvaluatePackage()
		stuckSince = 0.0
		stuckNudged = False
	EndIf
EndFunction

; "I'll do it." (PH_TIF_Intro step 2)
Function Accept()
	If GetStage() >= 50
		Return
	EndIf
	Actor ostric = OstricAlias.GetActorRef()
	ostric.SetPlayerTeammate(False, False)
	SetObjectiveCompleted(40)
	SetStage(50)
	ostric.EvaluatePackage()
	ostric.Say(BarkWait)
	(TrialQuest as PH_TrialQuest).Begin()
EndFunction
