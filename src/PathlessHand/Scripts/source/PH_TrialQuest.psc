Scriptname PH_TrialQuest extends Quest
{Zenderal - Pathless Hand: "One Last Contract" (quest PH02_Trial), started by PH_IntroQuest.Accept.
 10 the casket is in Gabor Gaboff's top-floor chest; 20 the player has it; 30 Ostric comes to the booth; 32 his
 scene; 35 "You didn't look?"; 40 the farewell scene; 50 fee, membership, the guild's penny, Ostric leaves; 100 gone.
 The guild sees whether Ark's crime gold rose during the job (PH_TrialSeen picks Halfcrown's line).}

ReferenceAlias Property OstricAlias Auto
Actor Property PlayerRef Auto
ObjectReference Property CasketChest Auto
MiscObject Property Casket Auto
MiscObject Property Token Auto
MiscObject Property Gold Auto
Faction Property ArkCrime Auto
GlobalVariable Property TrialSeen Auto
GlobalVariable Property TrialDone Auto
GlobalVariable Property Appointment Auto
Quest Property HideoutQuest Auto
Scene Property ReturnScene Auto
Scene Property FarewellScene Auto
ObjectReference Property OstricChair Auto      ; his booth seat (0x8BF since the ninth round; BoothSeat held the retired 0x8B5 in saves)
; renamed 2026-11-20 (was WingDoor, the old wing's door): a save keeps an Auto property's value
ObjectReference Property PennyDoor Auto
ObjectReference Property OstricStand Auto      ; behind his booth seat (the intro's standing spot, 0x8B9): his sit works from here

Int Property Fee = 250 AutoReadOnly
Int Property ExtraForNotLooking = 50 AutoReadOnly

Int crimeAtStart
Float since
Float lastNow
Bool returnStarted
Bool looked
Bool begun
Bool seatPlaced
Int seatTries
Float seatWait
Int casketMissing
Bool casketBack
Bool outOfBooth
Float upSince

; Utility.GetCurrentRealTime() starts again from 0 at every game launch while `since` is saved: a wait saved in another
; session could hold for as long as that session had run. Clock() notices the jump (time going back, or 30 s without a
; tick) and restarts the running wait from now (2026-11-21, same fix as PH_IntroQuest).
Float Function Clock()
	Float now = Utility.GetCurrentRealTime()
	If (lastNow == 0.0 || now < lastNow || now - lastNow > 30.0) && since > 0.0
		since = now
	EndIf
	lastNow = now
	Return now
EndFunction

Function Begin()
	If begun
		Return
	EndIf
	begun = True
	If !IsRunning()
		Start()
	EndIf
	CasketChest.AddItem(Casket, 1, True)
	crimeAtStart = ArkCrime.GetCrimeGold()
	TrialSeen.SetValue(0)
	SetStage(10)
	SetObjectiveDisplayed(10)
	RegisterForSingleUpdate(2.0)
	Debug.Trace("[PH trial] casket placed, Ark crime gold " + crimeAtStart)
EndFunction

Event OnUpdate()
	Int s = GetStage()
	If s >= 100
		Return
	EndIf
	RegisterForSingleUpdate(1.0)
	Actor ostric = OstricAlias.GetActorRef()
	Float now = Clock()
	If s < 30 && TrialSeen.GetValue() == 0 && ArkCrime.GetCrimeGold() > crimeAtStart
		TrialSeen.SetValue(1)
	EndIf
	If (s == 10 || s == 50) && !outOfBooth && ostric != None
		WatchLeave(ostric, now)
	EndIf
	If s == 10
		If PlayerRef.GetItemCount(Casket) > 0
			SetObjectiveCompleted(10)
			SetStage(20)
			SetObjectiveDisplayed(20)
		EndIf
	ElseIf s == 20
		WatchCasket()
		If ostric != None
			SeatForReturn(ostric, now)
		EndIf
	ElseIf s == 30 && ostric != None
		If !returnStarted && (ostric.GetDistance(OstricChair) < 160.0 || now - since > 25.0)
			If ostric.GetDistance(OstricChair) >= 160.0
				ostric.MoveTo(OstricStand)              ; he took too long or got stuck: behind the seat, not into it
				ostric.EvaluatePackage()
			EndIf
			returnStarted = True
			since = now
			SetStage(32)
			ReturnScene.Start()
		EndIf
	ElseIf s == 32
		If !ReturnScene.IsPlaying() && now - since > 2.0
			SetStage(35)
		EndIf
	ElseIf s == 40
		If !FarewellScene.IsPlaying() && now - since > 2.0
			Finish(ostric)
		EndIf
	ElseIf s == 50 && ostric != None
		If ostric.GetDistance(PennyDoor) < 220.0 || now - since > 40.0
			ostric.Disable(True)
			SetStage(100)
			Debug.Trace("[PH trial] Ostric gone")
		EndIf
	EndIf
EndEvent

; 2026-12-27 (curator: getting up after the talk with Halfcrown he got caught on his chair). The wall shelf beside the
; chair, which left him exactly his own width, has been moved; this logs how long he takes to get clear, and if he is
; still beside the chair 8 s after standing up, sets him down behind it, in the open. For both times he leaves the booth.
Function WatchLeave(Actor akOstric, Float afNow)
	If !akOstric.Is3DLoaded() || akOstric.GetParentCell() != OstricChair.GetParentCell()
		upSince = 0.0
		Return
	EndIf
	If akOstric.GetDistance(OstricChair) > 160.0
		outOfBooth = True
		If upSince > 0.0
			Debug.Trace("[PH trial] Ostric is clear of his booth seat " + (afNow - upSince) + " s after getting up")
		EndIf
	ElseIf akOstric.GetSitState() != 0 || upSince == 0.0 || afNow < upSince
		upSince = afNow
	ElseIf afNow - upSince > 8.0
		Debug.Trace("[PH trial] Ostric still beside his booth seat at " + akOstric.GetPositionX() + ", " + akOstric.GetPositionY() + ": set down behind it")
		akOstric.MoveTo(OstricStand)
		akOstric.EvaluatePackage()
		upSince = afNow
	EndIf
EndFunction

; 2026-11-30 (curator: bringing the casket back, Ostric got stuck trying to sit): from the moment the player has the
; casket he waits in his booth seat (package PH_OstricSitBooth2 from stage 20), so he is sitting with Halfcrown when
; the player walks in. While the player is elsewhere he is set behind the seat, where the intro's sit works from; the
; old stage-30 fallback MoveTo'd him onto the chair itself, which leaves an actor standing inside the furniture. If he
; is still not seated 6 s after the player is in the room, he is set there again (3 tries, each logged).
Function SeatForReturn(Actor akOstric, Float afNow)
	Bool here = PlayerRef.GetParentCell() == akOstric.GetParentCell() && akOstric.Is3DLoaded()
	If !seatPlaced
		seatPlaced = True
		If !here
			akOstric.MoveTo(OstricStand)
		EndIf
		akOstric.EvaluatePackage()
		Debug.Trace("[PH trial] casket taken: Ostric to his booth seat (player in the Penny: " + here + ")")
		Return
	EndIf
	If !here || akOstric.GetSitState() == 3
		seatWait = 0.0
		Return
	EndIf
	If seatWait == 0.0 || afNow < seatWait
		seatWait = afNow
	ElseIf afNow - seatWait > 6.0 && seatTries < 3
		seatTries += 1
		seatWait = afNow
		Debug.Trace("[PH trial] Ostric not seated 6 s after the player came in (sit state " + akOstric.GetSitState() + "): set behind his seat, try " + seatTries)
		akOstric.MoveTo(OstricStand)
		akOstric.EvaluatePackage()
	EndIf
EndFunction

; 2026-12-26: the casket could be sold or dropped, and the trial has no way to give up, so the guild was closed for good
; (a player's report on the heirloom job, which had the same hole). Held, it is exchanged for a reference in alias 5
; (Quest Object), which the game refuses to sell, drop or store. Gone all the same (3 ticks, a save made before this),
; another lies in Gaboff's chest and its objective is back.
Function WatchCasket()
	If UI.IsMenuOpen("Dialogue Menu") || GetStage() != 20
		casketMissing = 0
		Return
	EndIf
	If PlayerRef.GetItemCount(Casket) < 1
		casketMissing += 1
		If casketMissing >= 3 && !casketBack
			casketBack = True
			ReferenceAlias lost = GetAlias(5) as ReferenceAlias
			If lost != None
				lost.Clear()
			EndIf
			If CasketChest.GetItemCount(Casket) < 1
				CasketChest.AddItem(Casket, 1, True)
			EndIf
			SetObjectiveDisplayed(20, False)
			SetObjectiveCompleted(10, False)
			SetObjectiveDisplayed(10, True, True)
			Debug.Trace("[PH trial] the casket is gone: another is in the chest")
		EndIf
		Return
	EndIf
	casketMissing = 0
	If casketBack
		casketBack = False
		SetObjectiveCompleted(10)
		SetObjectiveDisplayed(20, True, True)
	EndIf
	ReferenceAlias slot = GetAlias(5) as ReferenceAlias
	If slot == None || slot.GetReference() != None
		Return
	EndIf
	ObjectReference one = OstricStand.PlaceAtMe(Casket, 1, True)
	If one == None
		Return
	EndIf
	slot.ForceRefTo(one)
	PlayerRef.RemoveItem(Casket, 1, True)
	PlayerRef.AddItem(one, 1, True)
	If PlayerRef.GetItemCount(Casket) < 1
		slot.Clear()
		PlayerRef.AddItem(Casket, 1, True)
		Debug.Trace("[PH trial] the casket could not be made a quest item, the plain one is back")
	Else
		Debug.Trace("[PH trial] the casket is a quest item now: " + slot.GetReference())
	EndIf
EndFunction

; "I have the casket." (PH_TIF_Trial step 1)
Function ReturnCasket()
	If GetStage() != 20
		Return
	EndIf
	SetObjectiveCompleted(20)
	since = Clock()                             ; before the stage: OnUpdate times stage 30 by it
	SetStage(30)
	ReferenceAlias slot = GetAlias(5) as ReferenceAlias
	If slot != None
		If slot.GetReference() != None
			PlayerRef.RemoveItem(slot.GetReference(), 1, True)
		EndIf
		slot.Clear()
	EndIf
	Int n = PlayerRef.GetItemCount(Casket)
	If n > 0
		PlayerRef.RemoveItem(Casket, n, True)
	EndIf
	since = Clock()
	Actor ostric = OstricAlias.GetActorRef()
	If ostric != None
		ostric.EvaluatePackage()
	EndIf
EndFunction

; "I didn't look." (step 2) / "Maybe I did." (step 3)
Function Answer(Bool abLooked)
	If GetStage() != 35
		Return
	EndIf
	looked = abLooked
	SetStage(40)
	since = Clock()
	FarewellScene.Start()
EndFunction

Function Finish(Actor ostric)
	PlayerRef.AddItem(Gold, Fee)
	If !looked
		PlayerRef.AddItem(Gold, ExtraForNotLooking)
	EndIf
	(HideoutQuest as PH_HideoutQuest).JoinGuild()
	PlayerRef.AddItem(Token, 1)
	TrialDone.SetValue(1)
	Appointment.SetValue(0)
	outOfBooth = False                         ; he gets up from the booth a second time
	upSince = 0.0
	SetStage(50)
	since = Clock()
	If ostric != None
		ostric.EvaluatePackage()
	EndIf
EndFunction
