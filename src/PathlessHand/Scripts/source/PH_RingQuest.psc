Scriptname PH_RingQuest extends Quest
{Zenderal - Pathless Hand: the Penny Ring (quest PH08_Ring). Hagen and Tobin brawl bout after bout while the player is
 in the Penny, 15 s from each knockdown to the next fight, kept in the ring; a bet fades to black and starts its match;
 the player's own fights go through Enderal's brawl. Log tag [PH ring]. History: arch-docs/patches/PathlessHand.md.}

Actor Property PlayerRef Auto
Cell Property PennyCell Auto
MiscObject Property Gold Auto
Quest Property BrawlQuest Auto           ; DGIntimidateQuest: 15 opponent down, 150 the player cheated, 180 player down
Actor Property Wexley Auto
Actor Property Hagen Auto
Actor Property Tobin Auto
GlobalVariable Property RingFighting Auto ; 1 the countdown: to their FIGHT marks, fists up; 2 the fight: hold where they stand
GlobalVariable Property RingState Auto   ; 0 resting, 1 a bout, 2 the player's fight, 3 just over
GlobalVariable Property BetOn Auto       ; 0 no bet, 1 Hagen, 2 Tobin
GlobalVariable Property Bet Auto         ; the stake
GlobalVariable Property Wins Auto        ; the player's won fights (Wexley's hello)
Topic Property BarkStart Auto
Topic Property BarkWinHagen Auto
Topic Property BarkWinTobin Auto
Topic Property BarkPlayerWon Auto
Topic Property BarkPlayerLost Auto
Topic Property BarkPlayerCheated Auto

Int Property Purse = 100 AutoReadOnly          ; fightclub.PURSE
Float Property Break = 15.0 AutoReadOnly       ; fightclub.BREAK: s from a knockdown to the next "fight!"
Float Property Countdown = 3.0 AutoReadOnly    ; "Ready... fight!" to combat
Float Property GetUp = 2.0 AutoReadOnly        ; the winner's bark, then both are healed and walk to their corners
Float Property FirstBout = 3.0 AutoReadOnly    ; s after the player walks in
Float Property BoutLimit = 90.0 AutoReadOnly   ; then the bout is called on points (health left)
Float Property Lost = 140.0 AutoReadOnly       ; this far from the ring's centre (or below the deck) he is off it: set back
Float Property Reach = 100.0 AutoReadOnly      ; a punch lands only this close and in front (135 until the eleventh build)
Float Property Closing = 85.0 AutoReadOnly     ; a combo starts this close, the defender in front (or after 2 s)
Float Property Gap = 60.0 AutoReadOnly         ; room behind the defender to give ground (RoomBehind)
Float Property MaxTurn = 8.0 AutoReadOnly      ; the facing loop turns a fighter at most this far a pass (a few frames)
Float Property Deadband = 3.0 AutoReadOnly     ; ... and leaves him alone when this close to facing the other
Float Property FacePause = 0.1 AutoReadOnly    ; the loop's wait each pass: without it, it never yielded (fourteenth build)
Float Property Clinch = 55.0 AutoReadOnly      ; closer than this the last punch (or the combo's end) knocks him back
Bool Property UseCombatAI = True AutoReadOnly  ; fifteenth build: the combat AI fights, the script scores (False: builds 5-14)
Int Property ChainChance = 65 AutoReadOnly     ; a counted punch starts a pressed combo of 1-3 more this often (in %)
Float Property GuardBreak = 0.5 AutoReadOnly   ; a power attack on a guard does this share of its damage, and staggers
Float Property PressIdle = 1.5 AutoReadOnly    ; sixteenth build: a fighter this long without a swing of his own...
Float Property PressRange = 140.0 AutoReadOnly ; ...this close to his man and facing him attacks (Press)
Int Property PressPower = 25 AutoReadOnly      ; a press is a power attack this often (in %)
Float Property SpeedMult = 1.35 AutoReadOnly   ; WeaponSpeedMult for the bout: MCO's attacks play at weaponSpeedMult
Float Property MarkShare = 0.6 AutoReadOnly    ; a FIGHT mark's home: fightclub FIGHT_GAP / the corners' distance, 36 / 60
Float Property FightLimit = 15.0 AutoReadOnly  ; a brawl that never got going is called off after this

Int pick
Int fightWith
Float boutAt
Float endedAt
Float lastEnd
Bool fighting
Int restarts
Bool InTick
Bool sawWin
Bool sawLose
Bool sawCheat
Bool wasHere
Bool separating                          ; the referee sent them back to their corners mid-bout
Float sepAt
Bool fadePending                         ; a bet was placed: fade to black once the talk is over
Float lastBoutTrace
Float nextCombo
Int blows
Int misses
Int combos
Int comboLeft
Int eventsTraced
Bool inCombo
Bool awaitingHit
Bool blocked
Float swungAt
Actor attacker
Actor victim
Float hagenHealRate
Float tobinHealRate
Bool swingSeen                           ; this punch's swing event came: a FakeHit/HitFrame after it lands it
Int feints                               ; FHR side steps that still got through (a FakeHit with no swing)
Int flinches
Faction noDirectional                    ; ZEN_FHRNoDirectionalFaction: FHR's NPC side/back attack sets refuse a member
Float hagenHP                            ; health after the last punch: whatever comes back is taken off again
Float tobinHP
Int regenTraced
Sound punchSound
Sound punchHeavy
; RingClock: seconds of play this quest has ticked through (stops in menus, kept in the save). The first build ran on
; Utility.GetCurrentRealTime() with a 30 s "new session" rule, and a 3-minute menu restarted every wait.
Float RingClock
Float NextStep
Float lastReal
; the ring room (ninth build, 2026-12-04: "Tobin seems to win everytime"; the log: Hagen won four, then Tobin four,
; the attacker a coin toss, Hagen drifting 125-155 off his mark and the two stuck 115.5 apart against a 115 closing range):
; the corners and FIGHT marks moved onto the ring's deck under new FormIDs, read here by FormID (a save keeps an Auto
; property's old value); the one who has thrown fewer combos this bout attacks three times in four; per-fighter tallies
; in the log
ObjectReference ringCornerH
ObjectReference ringCornerT
ObjectReference ringMarkH
ObjectReference ringMarkT
Int hagenCombos
Int tobinCombos
Int hagenHits
Int tobinHits
Int hagenWins
Int tobinWins
; eleventh build (curator: "the fighters fubble around too much and often just do single punches, not following up and
; they have very poor tracking of their target"): the next punch is pressed from the attacker's MCO_WinOpen; only the
; last punch of a combo staggers. Twelfth build (eleventh test: "rigid and jittery", "attack faster, track better and
; not teleport / jitter"): the defender keeps Gap in front of the attacker (Guard); no SetAngle snaps, no step-ins.
; Thirteenth build (twelfth test: "the fighters turn away from their opponent, they just seem to rotate 90 degrees
; for no reason"): no Guard; from "fight!" each holds where he stands (Fighting 2) and the facing loop keeps them square
Bool windowOpen                          ; the attacker's combo window opened before his punch was counted
Bool pressQueued                         ; the next punch waits for that window (or the attack's end)
Float queuedAt
Bool picked                              ; the next combo's attacker is chosen; the defender is walking into place
Float waitFrom
Float ringX                              ; the ring's centre, from the two corners (HomeMarks)
Float ringY
Int punchNo                              ; counts punches: a swing's 0.2 s wait checks it is still its own punch
Bool holding                             ; thirteenth build: the fight package (Fighting 2) is on and the facing loop started
Bool facing                              ; the facing loop is running
Int facePasses
Int faceTurns
Float faceMax
; fourteenth build (thirteenth test: "the fighters barely do anything now"): timing, in real seconds
Float traceReal                         ; the last 10 s bout line
Float lastTickReal
Int ticks
Float tickSum
Float tickMax
Float gapMax                            ; the longest time between two bout ticks
Int lags
Float lagSum
Float lagMax                            ; attackStart sent -> its swing event handled
Bool knocked                            ; this combo knocked the defender back
Int clinchBreaks
; fifteenth build: per fighter, index 0 Hagen / 1 Tobin, allocated at each "fight!" (AIReset)
Bool aiReady
Int[] swingNo                           ; his swings so far
Int[] landedNo                          ; the last of them counted
Float[] swingAt
Int[] chainLeft                         ; combo attacks still to press in MCO's window
Float[] chainEnd
Int aiSwings
Int aiBlocked
Int aiPower
Int presses
Int engaged
Float[] idleFrom                        ; sixteenth build: his last swing or press, real seconds
Int nudges
Float hagenSpeed                         ; WeaponSpeedMult before the bout
Float tobinSpeed
Int slowStarts
Int swaps
Int chained
Int refused

Event OnInit()
	Debug.Trace("[PH ring] PH08_Ring started")
	Again(5.0)
EndEvent

Function Again(Float afSeconds)
	NextStep = afSeconds
	RegisterForSingleUpdate(afSeconds)
EndFunction

; PH_HideoutQuest restarts this quest once by script (its dialogue, 2026-11-30): clean slate, the bet kept
Function Restarted()
	InTick = False
	fighting = False
	separating = False
	fadePending = False
	If RingState.GetValueInt() != 0
		StopFighting()
		Recover()
		RingState.SetValue(0)
	EndIf
	lastEnd = RingClock - Break + Countdown + FirstBout
	Debug.Trace("[PH ring] restarted by script: running " + IsRunning())
	Again(1.0)
EndFunction

Event OnUpdate()
	RingClock += NextStep
	Again(2.0)                                    ; first, so an error below never ends the club
	If InTick
		Return
	EndIf
	InTick = True
	Float now = RingClock
	Bool here = PlayerRef.GetParentCell() == PennyCell
	Float real = Utility.GetCurrentRealTime()
	If lastReal == 0.0 || real < lastReal || real - lastReal > 60.0
		TraceState("ticking (a load or a long menu)", here)
	EndIf
	lastReal = real
	If here != wasHere
		wasHere = here
		If here
			lastEnd = now - Break + Countdown + FirstBout   ; the first "fight!" FirstBout + Countdown s after walking in
			TraceState("the player walked into the Penny", here)
		Else
			Debug.Trace("[PH ring] the player left the Penny")
		EndIf
	EndIf
	If fadePending && here && !Wexley.IsInDialogueWithPlayer()
		BetMatch()
	EndIf
	Int ringNow = RingState.GetValueInt()
	If ringNow == 0
		If here && now - lastEnd >= Break - Countdown
			StartBout(now)
		EndIf
	ElseIf ringNow == 1
		Float t0 = Utility.GetCurrentRealTime()
		TickBout(now, here)
		Timed(t0)
	ElseIf ringNow == 2
		TickPlayerFight(now)
	ElseIf ringNow == 3
		If now - endedAt >= GetUp
			Recover()                             ; both get up and walk to their corners
			RingState.SetValue(0)
			lastEnd = endedAt                     ; the break counts from the knockdown
		EndIf
	EndIf
	InTick = False
	If fighting && RingState.GetValueInt() == 1
		Again(0.25)                               ; a bout: the next combo starts within a quarter second
	ElseIf here || RingState.GetValueInt() != 0
		Again(0.5)
	Else
		Again(5.0)
	EndIf
EndEvent

Function TraceState(String asWhy, Bool abHere)
	Debug.Trace("[PH ring] " + asWhy + ": in the Penny " + abHere + ", state " + RingState.GetValueInt() + ", bet " + Bet.GetValueInt() + " on " + BetOn.GetValueInt() + ", clock " + RingClock + ", Hagen " + Hagen.GetDistance(Corner(1)) + " from his corner, Tobin " + Tobin.GetDistance(Corner(2)) + ", Wexley's package " + Wexley.GetCurrentPackage())
EndFunction

ObjectReference Function Corner(Int aiWho)
	If aiWho == 2
		If ringCornerT == None
			ringCornerT = Game.GetFormFromFile(0x000F41, "Zenderal - Pathless Hand.esp") as ObjectReference
		EndIf
		Return ringCornerT
	EndIf
	If ringCornerH == None
		ringCornerH = Game.GetFormFromFile(0x000F40, "Zenderal - Pathless Hand.esp") as ObjectReference
	EndIf
	Return ringCornerH
EndFunction

; Wexley's choices (PH_TIF_Ring): 1/2 bet on Hagen/Tobin, 3/4/5 stake 50/100/250 (fightclub.BETS), 6/7 fight Hagen/Tobin
Function Step(Int aiStep)
	If aiStep == 1 || aiStep == 2
		pick = aiStep
	ElseIf aiStep >= 3 && aiStep <= 5
		Int amount = 50
		If aiStep == 4
			amount = 100
		ElseIf aiStep == 5
			amount = 250
		EndIf
		If pick < 1 || BetOn.GetValueInt() > 0 || RingState.GetValueInt() == 2 || PlayerRef.GetItemCount(Gold) < amount
			Debug.Trace("[PH ring] bet refused: pick " + pick + ", bet already on " + BetOn.GetValueInt() + ", state " + RingState.GetValueInt())
			Return
		EndIf
		PlayerRef.RemoveItem(Gold, amount)
		Bet.SetValue(amount)
		BetOn.SetValue(pick)
		fadePending = True                        ; the match starts after the talk, in a fade to black
		Debug.Trace("[PH ring] bet " + amount + " on " + Opponent(pick).GetDisplayName())
	ElseIf aiStep == 6 || aiStep == 7
		FightPlayer(aiStep - 5)
	EndIf
EndFunction

Actor Function Opponent(Int aiWho)
	If aiWho == 2
		Return Tobin
	EndIf
	Return Hagen
EndFunction

; ---------------------------------------------------------------- a bet's match: fade out, both fresh in their corners, fade in, fight
Function BetMatch()
	fadePending = False
	Debug.Trace("[PH ring] the bet's match: fading out (state " + RingState.GetValueInt() + ")")
	Game.FadeOutGame(True, True, 0.0, 1.0)
	Utility.Wait(1.0)
	StopFighting()
	Recover()
	Hagen.MoveTo(Corner(1))
	Tobin.MoveTo(Corner(2))
	separating = False
	RingState.SetValue(0)
	Utility.Wait(0.5)
	Game.FadeOutGame(False, True, 0.0, 1.0)
	StartBout(RingClock)
EndFunction

; ---------------------------------------------------------------- the bouts
; A bout is scripted, no combat AI: StartCombat had them chase round the tavern (third test), SureAI's UseWeapon
; pit-fight package left them standing (fourth test). While PH_RingFighting = 1 each walks to his FIGHT mark with fists
; up (hold package, Weapon Drawn). Sixth build (fifth test: single punches then staring, nobody ever went down, jumps):
; combos of 2-4 punches, each landing on the attacker's HitFrame event and only within reach; health regeneration off
; for the bout; the two allied and ignoring friendly hits, so no punch starts combat; no mid-bout MoveTo.
; Seventh build (sixth test: "barely register hits", dodges): FHR's NPC fists turned a punch in two into a side-step
; feint (FakeHit, no swing). Light punches carry FakeHit, not HitFrame. Each landed punch is heard and flinches.
; Eighth build (seventh test, "nothing changed": 3 feints in 10 s, Hagen healed back to full): FHR's cooldown spell
; only holds while the NPC carries the side marker of its last side attack, so the fighters now join
; ZEN_FHRNoDirectionalFaction (Zenderal - FHR Directional Frequency.esp), which all of FHR's NPC side/back submods
; refuse (our user.json overrides); health regained between punches is taken off again (HealRate 0 did not stop it).
; Ninth build (eighth test: stray punches hit the crowd, "Tobin seems to win everytime"): the bout moved onto a raised
; ring in its own room east of the back room (tools/ringroom.py), the crowd ghosted round it, the attacker balanced,
; drifted fighters walked back to their marks, a punch scaled to its victim's health.
; Tenth build (curator: "give the fighters the F2 stance moveset"): they box in Muay Thai, the Mid stance's fist set
; (StanceMovesets gates it on PH_RingFighterFaction too). Its clips send preHitFrame, never weaponSwing, so
; preHitFrame counts as the swing; its HitFrame lands the punch 0.06-0.1 s later.
; Eleventh build ("fubble around too much ... single punches, not following up ... very poor tracking"): a combo's next
; punch goes in on the attacker's MCO_WinOpen (it came 0.7-0.9 s after the hit, past Muay Thai's jab window); both
; face each other before every punch; apart beyond Closing the next attacker steps in (StepIn), the FIGHT marks moving
; with the fight; a punch lands within Reach 100 (was 135); only a combo's last punch staggers.
; Twelfth build ("rigid and jittery", "attack faster, track better and not teleport / jitter"): the eleventh build
; snapped both round with SetAngle before every punch (up to 77 degrees) and let the attacker drive into the defender
; (38 apart). Now the defender keeps Gap in front of the attacker by KeepOffsetFromActor (Guard), so nobody is turned by
; script mid-bout and the step-ins are gone; WeaponSpeedMult 1.35; a 0.25 s tick and 0.3-0.8 s between combos.
; Thirteenth build (twelfth test: "the fighters turn away from their opponent, they just seem to rotate 90 degrees for
; no reason"): two things turned them. Their fight package walked each back to his FIGHT mark whenever a punch had
; carried him 16 off it (Muay Thai's clips step 20-130 forward), and he stayed facing the way he walked (every combo
; after the first began 75 apart: both on their marks). And KeepOffsetFromActor (used nowhere in Skyrim or Enderal)
; stood the defender 95 degrees off. Now from "fight!" PH_RingFighting = 2: each holds where he stands (plain
; HoldPosition, fightclub.py), and a facing loop in its own thread (OnRingFace) turns each toward the other, at most
; MaxTurn a pass, for the whole fight.
; Fourteenth build (thirteenth test 13:22: "the fighters barely do anything now"): they faced each other (every angle
; under 4 degrees) but stood clinched 39 apart and punched every 4-6 s. The recording shows Tobin's punch start the
; moment combo 4 was traced (13:22:53.8); the script handled its swing at :00. The facing loop was a busy loop: once
; both faced each other it only made getter calls, which never wait a frame, so it never yielded and the animation
; events and the tick queued behind it (the log comes in 3 s bursts). Now it waits FacePause each pass. And with no
; walk back to the marks nothing parted them: the last punch of a combo inside Clinch knocks the defender back
; (staggerMagnitude 0.5, Skyrim's medium stagger, ~60 back), a combo that ends inside Clinch without one does it
; too, and a combo no longer waits 2 s for a defender nobody moves.
; Fifteenth build (fourteenth test: "fights are still slow, rigid and not fluid", "the fighters should block when they
; can and combo when attacking"): a script cannot give them footwork (an NPC out of combat faces where he walks) and
; a tick takes 0.6 s (up to 1.4). The combat AI fights the bout, as SureAI's own Bash Hole pit fighters do
; (_00E_FS_NQR01_PitFighterSC: StartCombat at the other, ghosts, a dueling style, a navcut pen; the ring is ours):
; StartCombat at "fight!", again whenever one drops his target (Engage). fightclub.py gives them Skyrim's
; csHumanMeleeLvl7 (blocks, circles, falls back) and no longer allies their faction to itself. The script only scores:
; each man's own swing + HitFrame (AIEvent), within Reach and in front, a fraction through his opponent's guard
; (IsBlocking), a power attack breaking it; and it presses 1-3 more attacks in MCO's window after a counted punch
; (ChainChance). UseCombatAI = False brings back the scripted bouts.
; Sixteenth build (fifteenth test: "now they don't fight at all, just move around each other"): three swings in the
; first 5 s, then 25 s of circling 60-128 apart, both still in combat with each other. Skyrim's dueling style holds
; a man at his distance waiting for an opening, and two of them wait for each other (the Fog Wood's gods stalled the
; same way). fightclub.py drops Dueling, circling and fallback; and Press, the Fog Wood's PressTick: a fighter with
; no swing of his own for PressIdle, within PressRange and facing his man, drops his guard and attacks (PressPower %
; a power attack, the event the fist idle sends).
Function StartBout(Float afNow)
	If Wexley.IsInDialogueWithPlayer() || !Hagen.Is3DLoaded() || !Tobin.Is3DLoaded()
		Return                                    ; after the player is done talking to him; only where it can be seen
	EndIf
	If Hagen.IsDead() || Tobin.IsDead()
		Return
	EndIf
	Recover()
	RingState.SetValue(1)
	boutAt = afNow
	lastBoutTrace = afNow
	fighting = False
	inCombo = False
	restarts = 0
	blows = 0
	misses = 0
	combos = 0
	feints = 0
	flinches = 0
	eventsTraced = 0
	hagenHP = 0.0
	tobinHP = 0.0
	regenTraced = 0
	hagenCombos = 0
	tobinCombos = 0
	hagenHits = 0
	tobinHits = 0
	windowOpen = False
	pressQueued = False
	picked = False
	slowStarts = 0
	swaps = 0
	chained = 0
	refused = 0
	holding = False
	ticks = 0
	tickSum = 0.0
	tickMax = 0.0
	gapMax = 0.0
	lastTickReal = 0.0
	lags = 0
	lagSum = 0.0
	lagMax = 0.0
	clinchBreaks = 0
	HomeMarks()                                   ; the FIGHT marks back where fightclub.py put them (the eleventh build moved them)
	UnregisterForModEvent("PH_RingStep")         ; the eleventh build's step-ins
	noDirectional = Game.GetFormFromFile(0x000800, "Zenderal - FHR Directional Frequency.esp") as Faction
	punchSound = Game.GetFormFromFile(0x000E34, "Zenderal - Pathless Hand.esp") as Sound
	punchHeavy = Game.GetFormFromFile(0x000E35, "Zenderal - Pathless Hand.esp") as Sound
	If !noDirectional || !punchSound || !punchHeavy
		Debug.Trace("[PH ring] missing: FHR opt-out faction " + noDirectional + ", punch sounds " + punchSound + "/" + punchHeavy)
	EndIf
	Prepare(Hagen)
	Prepare(Tobin)
	Fighting().SetValue(1)                        ; to their FIGHT marks, fists up, during the countdown
	Hagen.EvaluatePackage()
	Tobin.EvaluatePackage()
	Wexley.Say(BarkStart)
	Debug.Trace("[PH ring] bout starts (bet " + Bet.GetValueInt() + " on " + BetOn.GetValueInt() + "), wins so far Hagen " + hagenWins + " / Tobin " + tobinWins + ", health " + Hagen.GetBaseActorValue("Health") + " / " + Tobin.GetBaseActorValue("Health"))
EndFunction

; for the bout: ghost (no real punch lands), friendly hits ignored (the two are allies), no health regeneration (it
; outhealed 51 punches in the fifth test), and his punches heard
Function Prepare(Actor akWho)
	If noDirectional
		akWho.AddToFaction(noDirectional)         ; no FHR side/back steps: straight punches only
	EndIf
	akWho.SetGhost(True)
	akWho.IgnoreFriendlyHits(True)
	Float rate = akWho.GetBaseActorValue("HealRate")
	If rate > 0.0
		If akWho == Hagen
			hagenHealRate = rate
		Else
			tobinHealRate = rate
		EndIf
	EndIf
	akWho.SetActorValue("HealRate", 0.0)
	Float speed = akWho.GetBaseActorValue("WeaponSpeedMult")
	If speed != SpeedMult                        ; (a second Prepare without a Release keeps the first value)
		If akWho == Hagen
			hagenSpeed = speed
		Else
			tobinSpeed = speed
		EndIf
	EndIf
	akWho.SetActorValue("WeaponSpeedMult", SpeedMult)   ; set before the fight package draws his fists
	RegisterForAnimationEvent(akWho, "HitFrame")
	RegisterForAnimationEvent(akWho, "FakeHit")
	RegisterForAnimationEvent(akWho, "weaponSwing")
	RegisterForAnimationEvent(akWho, "weaponLeftSwing")
	RegisterForAnimationEvent(akWho, "preHitFrame")
	RegisterForAnimationEvent(akWho, "attackStop")
	RegisterForAnimationEvent(akWho, "MCO_WinOpen")
EndFunction

Function Release(Actor akWho)
	If noDirectional
		akWho.RemoveFromFaction(noDirectional)
	EndIf
	akWho.SetGhost(False)
	Float rate = tobinHealRate
	If akWho == Hagen
		rate = hagenHealRate
	EndIf
	If rate > 0.0
		akWho.SetActorValue("HealRate", rate)
	EndIf
	If akWho == Hagen
		akWho.SetActorValue("WeaponSpeedMult", hagenSpeed)
	Else
		akWho.SetActorValue("WeaponSpeedMult", tobinSpeed)
	EndIf
	akWho.ClearKeepOffsetFromActor()
	UnregisterForAnimationEvent(akWho, "HitFrame")
	UnregisterForAnimationEvent(akWho, "FakeHit")
	UnregisterForAnimationEvent(akWho, "weaponSwing")
	UnregisterForAnimationEvent(akWho, "weaponLeftSwing")
	UnregisterForAnimationEvent(akWho, "preHitFrame")
	UnregisterForAnimationEvent(akWho, "attackStop")
	UnregisterForAnimationEvent(akWho, "MCO_WinOpen")
EndFunction

Function TickBout(Float afNow, Bool abHere)
	If !fighting
		Bool ready = Hagen.GetDistance(Mark(1)) < 40.0 && Tobin.GetDistance(Mark(2)) < 40.0
		If afNow - boutAt >= Countdown && (ready || afNow - boutAt >= Countdown + 4.0)
			Hagen.DrawWeapon()
			Tobin.DrawWeapon()
			SmoothFace(Hagen, Tobin)
			SmoothFace(Tobin, Hagen)
			Hagen.SetAnimationVariableFloat("weaponSpeedMult", SpeedMult)
			Tobin.SetAnimationVariableFloat("weaponSpeedMult", SpeedMult)
			fighting = True
			traceReal = Utility.GetCurrentRealTime()
			If UseCombatAI
				HoldStill()
				AIReset()
				Hagen.StartCombat(Tobin)              ; SureAI's pit fighters (_00E_FS_NQR01_PitFighterSC)
				Tobin.StartCombat(Hagen)
			Else
				Hold()
			EndIf
			nextCombo = Utility.GetCurrentRealTime() + 0.4
			Debug.Trace("[PH ring] fight! opt-out " + Hagen.IsInFaction(noDirectional) + "/" + Tobin.IsInFaction(noDirectional) + ", HealRate " + Hagen.GetActorValue("HealRate") + " x " + Hagen.GetActorValue("HealRateMult") + ", on the marks " + ready + ", Hagen on " + Hagen.GetCurrentPackage() + " drawn " + Hagen.IsWeaponDrawn() + ", Tobin on " + Tobin.GetCurrentPackage() + " drawn " + Tobin.IsWeaponDrawn() + ", apart " + Hagen.GetDistance(Tobin))
		EndIf
		Return
	EndIf
	If !holding || (UseCombatAI && !aiReady)    ; a save from an older build, mid-bout
		If UseCombatAI
			HoldStill()
			AIReset()
		Else
			Hold()
		EndIf
	EndIf
	Float realNow = Utility.GetCurrentRealTime()
	If realNow - traceReal >= 10.0                ; real time: the clock only moves with the ticks
		traceReal = realNow
		lastBoutTrace = afNow
		Debug.Trace("[PH ring] timing: " + ticks + " ticks, average " + Avg(tickSum, ticks) + " s, longest " + tickMax + " s, longest gap " + gapMax + " s; swing events " + lags + ", average " + Avg(lagSum, lags) + " s after attackStart, longest " + lagMax + " s; clinch breaks " + clinchBreaks)
		If UseCombatAI
			Debug.Trace("[PH ring] combat AI: swings " + aiSwings + ", hits " + blows + " (power " + aiPower + ", on a guard " + aiBlocked + "), missed " + misses + ", feints " + feints + ", combo presses " + presses + ", pressed " + nudges + ", StartCombat again " + engaged + ", states " + Hagen.GetCombatState() + "/" + Tobin.GetCombatState() + ", guard " + Hagen.GetAnimationVariableBool("IsBlocking") + "/" + Tobin.GetAnimationVariableBool("IsBlocking") + ", stamina " + Hagen.GetActorValue("Stamina") + "/" + Tobin.GetActorValue("Stamina") + ", hostile " + Hagen.IsHostileToActor(Tobin) + "/" + Tobin.IsHostileToActor(Hagen) + ", targets " + Hagen.GetCombatTarget() + " / " + Tobin.GetCombatTarget() + ", apart " + Hagen.GetDistance(Tobin) + ", health " + Hagen.GetActorValue("Health") + " / " + Tobin.GetActorValue("Health"))
		EndIf
		Debug.Trace("[PH ring] bout at " + (afNow - boutAt) + " s: " + combos + " combos, " + blows + " hits, " + misses + " missed, " + feints + " feints, " + flinches + " flinches, " + chained + " follow-ups, " + slowStarts + " slow starts, facing " + facing + " (" + facePasses + " passes, " + faceTurns + " turns, largest " + faceMax + "), Hagen health " + Hagen.GetActorValue("Health") + ", Tobin " + Tobin.GetActorValue("Health") + ", apart " + Hagen.GetDistance(Tobin) + ", combat " + Hagen.IsInCombat() + "/" + Tobin.IsInCombat())
	EndIf
	hagenHP = KeepDown(Hagen, hagenHP)
	tobinHP = KeepDown(Tobin, tobinHP)
	If Down(Hagen)
		EndBout(2, afNow)
	ElseIf Down(Tobin)
		EndBout(1, afNow)
	ElseIf afNow - boutAt > BoutLimit || !abHere
		If Hagen.GetActorValuePercentage("Health") >= Tobin.GetActorValuePercentage("Health")
			EndBout(1, afNow)                     ; on points
		Else
			EndBout(2, afNow)
		EndIf
	Else
		If UseCombatAI
			Engage()
		ElseIf Hagen.IsInCombat() || Tobin.IsInCombat()
			Hagen.StopCombat()
			Tobin.StopCombat()
			Hagen.StopCombatAlarm()
			Tobin.StopCombatAlarm()
			If restarts < 5
				restarts += 1
				Debug.Trace("[PH ring] a fighter went into combat: stopped")
			EndIf
		EndIf
		If OffDeck(Hagen)
			Hagen.MoveTo(HomeMark(1))             ; lost (fell, pushed through a wall): the only snap left
			Debug.Trace("[PH ring] Hagen lost: back on his mark")
		EndIf
		If OffDeck(Tobin)
			Tobin.MoveTo(HomeMark(2))
			Debug.Trace("[PH ring] Tobin lost: back on his mark")
		EndIf
		If UseCombatAI
			Press(Hagen, Tobin)                   ; the combat AI picks every attack, block and step, but holds back
			Press(Tobin, Hagen)
			Return
		EndIf
		If !inCombo
			If !Hagen.IsWeaponDrawn()
				Hagen.DrawWeapon()
			EndIf
			If !Tobin.IsWeaponDrawn()
				Tobin.DrawWeapon()
			EndIf
		EndIf
		Float real = Utility.GetCurrentRealTime()
		If inCombo && awaitingHit && real - swungAt > 1.2
			LandHit("timer")                      ; no swing or hit frame came
		ElseIf inCombo && pressQueued && real - queuedAt > 2.0
			pressQueued = False                   ; neither the window nor the attack's end came for the next punch
			refused += 1
			Debug.Trace("[PH ring] no window for " + attacker.GetDisplayName() + "'s next punch in 2 s: combo over")
			EndCombo()
		ElseIf !inCombo && real >= nextCombo
			If !picked
				PickAttacker()
			EndIf
			Float apart = attacker.GetDistance(victim)
			Float angle = attacker.GetHeadingAngle(victim)
			If angle > -30.0 && angle < 30.0          ; (until the fourteenth build also within Closing, or 2 s: nothing
				StartCombo()                          ; moves either man between combos any more)
			ElseIf real - waitFrom > 0.6
				slowStarts += 1                       ; not square after 0.6 s: go anyway (the loop turns him)
				If slowStarts <= 4
					Debug.Trace("[PH ring] " + attacker.GetDisplayName() + " not square after 0.6 s: apart " + apart + ", angle " + angle)
				EndIf
				StartCombo()
			EndIf
		EndIf
	EndIf
EndFunction

; one bout tick's length and the gap since the last (fourteenth build: the bout line came only every few seconds)
Function Timed(Float afStart)
	Float took = Utility.GetCurrentRealTime() - afStart
	ticks += 1
	tickSum += took
	If took > tickMax
		tickMax = took
	EndIf
	If lastTickReal > 0.0 && afStart - lastTickReal > gapMax
		gapMax = afStart - lastTickReal
	EndIf
	lastTickReal = afStart
EndFunction

; the next combo's attacker: the one who has thrown fewer combos this bout attacks three times in four (a coin toss
; before the ninth build: a run of one man's combos decided bouts), the other way round when the defender has no room
; to give ground and the attacker has
Function PickAttacker()
	Int chanceTobin = 50
	If tobinCombos < hagenCombos
		chanceTobin = 75
	ElseIf tobinCombos > hagenCombos
		chanceTobin = 25
	EndIf
	attacker = Hagen
	victim = Tobin
	If Utility.RandomInt(0, 99) < chanceTobin
		attacker = Tobin
		victim = Hagen
	EndIf
	If !RoomBehind(victim, attacker) && RoomBehind(attacker, victim)
		Actor was = attacker
		attacker = victim
		victim = was
		swaps += 1
	EndIf
	picked = True
	waitFrom = Utility.GetCurrentRealTime()
EndFunction

; "fight!": each holds where he stands (PH_RingFighting = 2: fightclub.py's PH_Ring*Hold, Skyrim's plain HoldPosition,
; which never walks him back to his FIGHT mark) and the facing loop starts in its own thread
Function Hold()
	HoldStill()
	RegisterForModEvent("PH_RingFace", "OnRingFace")
	SendModEvent("PH_RingFace")
EndFunction

; Fighting 2: the plain hold package (under the combat AI, it holds them only when combat lapses)
Function HoldStill()
	holding = True
	Fighting().SetValue(2)
	Hagen.ClearKeepOffsetFromActor()              ; a twelfth-build save mid-bout
	Tobin.ClearKeepOffsetFromActor()
	Hagen.EvaluatePackage()
	Tobin.EvaluatePackage()
EndFunction

; the whole fight: each turned toward the other by at most MaxTurn a pass, a pass every FacePause, so both track each
; other through punches, flinches and staggers without a snap; ends with the fight. The thirteenth build had no wait:
; GetHeadingAngle returns at once, so with both squared up the loop spun without ever yielding the script, and the
; punches' animation events waited seconds for it
Event OnRingFace(String asEventName, String asStrArg, Float afNumArg, Form akSender)
	If facing
		Return
	EndIf
	facing = True
	facePasses = 0
	faceTurns = 0
	faceMax = 0.0
	Float since = Utility.GetCurrentRealTime()
	While fighting && !UseCombatAI                ; (the combat AI faces his man itself)
		Turn(Hagen, Tobin)
		Turn(Tobin, Hagen)
		facePasses += 1
		Utility.Wait(FacePause)                   ; getters never wait a frame: without this the loop never yielded
	EndWhile
	facing = False
	Debug.Trace("[PH ring] facing loop over: " + facePasses + " passes in " + (Utility.GetCurrentRealTime() - since) + " s, " + faceTurns + " turns, largest correction " + faceMax)
EndEvent

Function Turn(Actor akWho, Actor akAt)
	Float t = akWho.GetHeadingAngle(akAt)
	Float size = Math.Abs(t)
	If size < Deadband
		Return
	EndIf
	If size > faceMax
		faceMax = size
	EndIf
	If t > MaxTurn
		t = MaxTurn
	ElseIf t < -MaxTurn
		t = -MaxTurn
	EndIf
	akWho.SetAngle(0.0, 0.0, akWho.GetAngleZ() + t)
	faceTurns += 1
EndFunction

; room to give ground: Gap straight back from akFrom is still inside the posts (+-109 from the centre; 85 leaves room
; for his body)
Float Function Avg(Float afSum, Int aiCount)
	If aiCount <= 0
		Return 0.0
	EndIf
	Return afSum / aiCount
EndFunction

Bool Function RoomBehind(Actor akWho, Actor akFrom)
	Float wx = akWho.GetPositionX()
	Float wy = akWho.GetPositionY()
	Float dx = wx - akFrom.GetPositionX()
	Float dy = wy - akFrom.GetPositionY()
	Float flat = Math.Sqrt(dx * dx + dy * dy)
	If flat < 1.0
		Return True
	EndIf
	Float bx = wx + dx * Gap / flat - ringX
	Float by = wy + dy * Gap / flat - ringY
	Return bx > -85.0 && bx < 85.0 && by > -85.0 && by < 85.0
EndFunction

; one combo: 2-5 punches by the chosen attacker; the other blocks one combo in four
Function StartCombo()
	picked = False
	If attacker == Tobin
		tobinCombos += 1
	Else
		hagenCombos += 1
	EndIf
	comboLeft = Utility.RandomInt(2, 5)
	blocked = Utility.RandomInt(0, 99) < 25
	If blocked
		Debug.SendAnimationEvent(victim, "blockStart")
	EndIf
	combos += 1
	inCombo = True
	knocked = False
	Swing()
	If combos <= 4
		Debug.Trace("[PH ring] combo " + combos + " by " + attacker.GetDisplayName() + ": apart " + attacker.GetDistance(victim) + ", angle " + attacker.GetHeadingAngle(victim) + ", defender's angle " + victim.GetHeadingAngle(attacker))
	EndIf
EndFunction

; the next punch of the combo, the moment it can go in
Function NextPunch()
	chained += 1
	Swing()
EndFunction

Function Swing()
	punchNo += 1                                  ; first: no call yet, so no other thread sees the punch half set up
	swingSeen = False
	windowOpen = False
	pressQueued = False
	awaitingHit = True
	swungAt = Utility.GetCurrentRealTime()
	Debug.SendAnimationEvent(attacker, "attackStart")
EndFunction

; health a fighter got back since the last punch is taken off again: the NPCs' regeneration outhealed the punches in
; the fifth and seventh tests (HealRate 0 for the bout did not stop it). afWas 0 = not set yet (the bout's start)
Float Function KeepDown(Actor akWho, Float afWas)
	Float now = akWho.GetActorValue("Health")
	If afWas > 0.0 && now > afWas + 0.5
		akWho.DamageActorValue("Health", now - afWas)
		If regenTraced < 3
			regenTraced += 1
			Debug.Trace("[PH ring] " + akWho.GetDisplayName() + " got back " + (now - afWas) + " since the last punch: taken off (HealRate " + akWho.GetActorValue("HealRate") + " x " + akWho.GetActorValue("HealRateMult") + ")")
		EndIf
		Return afWas
	EndIf
	Return now
EndFunction

Event OnAnimationEvent(ObjectReference akSource, String asEventName)
	If UseCombatAI
		If fighting && aiReady && (akSource == Hagen || akSource == Tobin)
			AIEvent(akSource as Actor, asEventName)
		EndIf
	ElseIf fighting && inCombo && akSource == attacker
		If asEventName == "MCO_WinOpen"
			If pressQueued
				pressQueued = False
				NextPunch()                       ; the combo window: the next punch now (eleventh build)
			ElseIf awaitingHit
				windowOpen = True                 ; before this punch was counted: LandHit throws the next one
			EndIf
		ElseIf asEventName == "attackStop"
			If pressQueued
				pressQueued = False               ; the attack ended without a window: the next punch as a new attack
				NextPunch()
			EndIf
		ElseIf awaitingHit
			If asEventName == "weaponSwing" || asEventName == "weaponLeftSwing" || asEventName == "preHitFrame" ; Muay Thai: preHitFrame
				swingSeen = True
				NoteLag()
				Int mine = punchNo                ; (was swungAt: Swing sets that after a call, and a waiting swing
				Utility.Wait(0.2)                 ; counted the next punch as refused, nine combos cut in the eleventh test)
				If awaitingHit && punchNo == mine
					LandHit("swing")
				EndIf
			ElseIf asEventName == "HitFrame" || asEventName == "FakeHit"
				If swingSeen
					LandHit(asEventName)
				Else
					feints += 1                   ; a FHR side step: FakeHit with no swing before it
					If feints <= 3
						Debug.Trace("[PH ring] feint " + feints + " by " + attacker.GetDisplayName() + " (" + asEventName + " with no swing): opt-out " + attacker.IsInFaction(noDirectional) + ", apart " + attacker.GetDistance(victim))
					EndIf
				EndIf
			EndIf
		EndIf
	EndIf
	If eventsTraced < 12 && (akSource == Hagen || akSource == Tobin)
		eventsTraced += 1                         ; after the handling: its calls cost frames
		Debug.Trace("[PH ring] event " + asEventName + " from " + (akSource as Actor).GetDisplayName() + " (attacker " + (akSource == attacker) + ", waiting " + awaitingHit + ")")
	EndIf
EndEvent

; ---------------------------------------------------------------- fifteenth build: the combat AI fights, this scores
Function AIReset()
	swingNo = new Int[2]
	landedNo = new Int[2]
	swingAt = new Float[2]
	chainLeft = new Int[2]
	chainEnd = new Float[2]
	aiSwings = 0
	aiBlocked = 0
	aiPower = 0
	presses = 0
	engaged = 0
	nudges = 0
	idleFrom = new Float[2]
	idleFrom[0] = Utility.GetCurrentRealTime()
	idleFrom[1] = idleFrom[0]
	aiReady = True
EndFunction

Int Function Idx(Actor akWho)
	If akWho == Tobin
		Return 1
	EndIf
	Return 0
EndFunction

; both stay at each other: the AI may drop a target it cannot hurt (ghosts), and a save may load out of combat
Function Engage()
	If Hagen.GetCombatTarget() != Tobin
		Hagen.StartCombat(Tobin)
		engaged += 1
	EndIf
	If Tobin.GetCombatTarget() != Hagen
		Tobin.StartCombat(Hagen)
		engaged += 1
	EndIf
EndFunction

; the combat AI holds back (fifteenth test): a fighter with no swing of his own for PressIdle, within PressRange and facing
; his man, attacks; never while staggered, attacking, bleeding out or knocked down. A raised guard is dropped first
; (blockStop). The Fog Wood's PressTick (ZFW_LightbornScript); the power attack is the fist idle's own event
; (MCODirectionalPowerAttacks: H2HRightHandPowerAttack 0E3F3D)
Function Press(Actor akWho, Actor akAt)
	Int i = Idx(akWho)
	Float t = Utility.GetCurrentRealTime()
	If t - idleFrom[i] < PressIdle
		Return
	EndIf
	If akWho.IsBleedingOut() || akWho.GetAnimationVariableBool("IsStaggering") || akWho.GetAnimationVariableBool("IsAttacking") || PO3_SKSEFunctions.GetActorKnockState(akWho) != 0
		Return
	EndIf
	Float apart = akWho.GetDistance(akAt)
	Float angle = akWho.GetHeadingAngle(akAt)
	If apart > PressRange || angle < -45.0 || angle > 45.0
		Return
	EndIf
	Bool guard = akWho.GetAnimationVariableBool("IsBlocking")
	If guard
		Debug.SendAnimationEvent(akWho, "blockStop")
		Utility.Wait(0.1)
	EndIf
	Bool power = Utility.RandomInt(0, 99) < PressPower
	If power
		Debug.SendAnimationEvent(akWho, "attackPowerStartForwardH2HRightHand")
	Else
		Debug.SendAnimationEvent(akWho, "attackStart")
	EndIf
	idleFrom[i] = t
	nudges += 1
	If nudges <= 6
		Debug.Trace("[PH ring] press " + nudges + ": " + akWho.GetDisplayName() + " attacks (" + apart + " apart, angle " + angle + ", was guarding " + guard + ", power " + power + ", state " + akWho.GetCombatState() + ")")
	EndIf
EndFunction

; one fighter's animation event: a swing (Muay Thai: preHitFrame), its HitFrame, or MCO's combo window
Function AIEvent(Actor akWho, String asEvent)
	Float t = Utility.GetCurrentRealTime()
	Int i = Idx(akWho)
	Actor other = Tobin
	If i == 1
		other = Hagen
	EndIf
	If asEvent == "MCO_WinOpen"
		If chainLeft[i] > 0
			chainLeft[i] = chainLeft[i] - 1
			If chainLeft[i] == 0
				chainEnd[i] = t
			EndIf
			presses += 1
			idleFrom[i] = t
			Debug.SendAnimationEvent(akWho, "attackStart")   ; the combo's next attack
		EndIf
	ElseIf asEvent == "weaponSwing" || asEvent == "weaponLeftSwing" || asEvent == "preHitFrame"
		swingNo[i] = swingNo[i] + 1
		swingAt[i] = t
		idleFrom[i] = t
		aiSwings += 1
		Int mine = swingNo[i]
		Utility.Wait(0.25)                        ; its HitFrame counts it; a clip without one is counted here
		If landedNo[i] < mine && swingNo[i] == mine
			AILand(akWho, other, mine, "swing")
		EndIf
	ElseIf asEvent == "HitFrame" || asEvent == "FakeHit"
		If swingNo[i] > landedNo[i] && t - swingAt[i] < 1.0
			AILand(akWho, other, swingNo[i], asEvent)
		Else
			feints += 1                           ; a FHR step: a hit frame with no swing
			If feints <= 3
				Debug.Trace("[PH ring] feint " + feints + " by " + akWho.GetDisplayName() + " (" + asEvent + " with no swing)")
			EndIf
		EndIf
	EndIf
EndFunction

; a punch counts within Reach and in front; on a raised guard it does little unless it is a power attack, which breaks
; the guard; a power attack staggers. A counted punch may start a combo (ChainChance) before any call is made, so his
; own combo window, which comes right after, finds it
Function AILand(Actor akBy, Actor akOn, Int aiSwing, String asHow)
	Int i = Idx(akBy)
	If landedNo[i] >= aiSwing
		Return
	EndIf
	landedNo[i] = aiSwing
	If chainLeft[i] == 0 && swingAt[i] - chainEnd[i] > 1.0 && Utility.RandomInt(0, 99) < ChainChance
		chainLeft[i] = Utility.RandomInt(1, 3)
	EndIf
	Float apart = akBy.GetDistance(akOn)
	Float angle = akBy.GetHeadingAngle(akOn)
	If apart > Reach || angle < -60.0 || angle > 60.0
		misses += 1
		If misses <= 4
			Debug.Trace("[PH ring] miss (" + asHow + ") by " + akBy.GetDisplayName() + ": apart " + apart + ", angle " + angle)
		EndIf
		Return
	EndIf
	Bool power = PO3_SKSEFunctions.IsPowerAttacking(akBy)
	Bool guard = akOn.GetAnimationVariableBool("IsBlocking")
	Float damage = Utility.RandomFloat(8.0, 13.0)
	Float magnitude = -1.0
	If power
		aiPower += 1
		damage += Utility.RandomFloat(6.0, 10.0)
		magnitude = 0.3
		If apart < Clinch
			magnitude = 0.5
		EndIf
	EndIf
	If guard
		aiBlocked += 1
		If power
			damage = damage * GuardBreak
		Else
			damage = Utility.RandomFloat(1.0, 3.0)
		EndIf
	EndIf
	damage = damage * Scale(akOn)
	akOn.DamageActorValue("Health", damage)
	Float left = akOn.GetActorValue("Health")
	If akOn == Hagen
		hagenHP = left
		tobinHits += 1
	Else
		tobinHP = left
		hagenHits += 1
	EndIf
	blows += 1
	If power && punchHeavy
		punchHeavy.Play(akOn)
	ElseIf punchSound
		punchSound.Play(akOn)
	EndIf
	If left <= 0.0
		If !akOn.IsBleedingOut()
			Debug.SendAnimationEvent(akOn, "BleedOutStart")
		EndIf
	ElseIf magnitude >= 0.0
		chainLeft[Idx(akOn)] = 0
		akOn.SetAnimationVariableFloat("staggerMagnitude", magnitude)
		Debug.SendAnimationEvent(akOn, "staggerStart")
		flinches += 1
	EndIf
	If blows <= 6
		Debug.Trace("[PH ring] hit " + blows + " (" + asHow + "): " + akBy.GetDisplayName() + " -" + damage + " to " + akOn.GetDisplayName() + " (" + left + "), apart " + apart + ", power " + power + ", on his guard " + guard + ", stagger " + magnitude + ", combo left " + chainLeft[i])
	EndIf
EndFunction

; attackStart sent -> its swing event handled: the clip's own lead (0.17-0.47 s to preHitFrame) plus any wait
Function NoteLag()
	Float lag = Utility.GetCurrentRealTime() - swungAt
	lags += 1
	lagSum += lag
	If lag > lagMax
		lagMax = lag
	EndIf
	If lags <= 6
		Debug.Trace("[PH ring] punch " + punchNo + ": swing event " + lag + " s after attackStart")
	EndIf
EndFunction

; the punch lands if the victim is within reach and in front of the attacker. The next punch is decided first, before
; any call that costs a frame: until the eleventh build it was pressed after this whole function and a 0.15 s wait,
; 0.7-0.9 s after the hit, which Muay Thai's jabs (window 0.4-1.0 s) had already closed by: single punches
Function LandHit(String asHow)
	If !awaitingHit
		Return
	EndIf
	awaitingHit = False
	Bool seen = swingSeen
	comboLeft -= 1
	Bool last = comboLeft <= 0
	If seen && !last && fighting
		If windowOpen
			windowOpen = False
			NextPunch()                           ; its window opened while this punch was being counted
		Else
			pressQueued = True                    ; MCO_WinOpen (or attackStop) throws it
			queuedAt = Utility.GetCurrentRealTime()
		EndIf
	EndIf
	Float apart = attacker.GetDistance(victim)
	Float angle = attacker.GetHeadingAngle(victim)
	If seen && apart <= Reach && angle > -75.0 && angle < 75.0
		Float damage = Utility.RandomFloat(8.0, 13.0)
		Float magnitude = -1.0                    ; no stagger: every clean punch flinched him until the eleventh build,
		Bool heavy = False                        ; and they stumbled about all bout
		If blocked
			damage = Utility.RandomFloat(2.0, 4.0)
		ElseIf last
			damage += Utility.RandomFloat(6.0, 10.0) ; the last punch of a combo hits hardest, and staggers
			magnitude = 0.3
			If apart < Clinch
				magnitude = 0.5                       ; tangled up: a medium stagger, ~60 back (fourteenth build)
			EndIf
			heavy = True
		EndIf
		damage = damage * Scale(victim)
		victim.DamageActorValue("Health", damage)
		If victim == Hagen
			hagenHP = Hagen.GetActorValue("Health")
			tobinHits += 1
		Else
			tobinHP = Tobin.GetActorValue("Health")
			hagenHits += 1
		EndIf
		blows += 1
		If heavy && punchHeavy
			punchHeavy.Play(victim)
		ElseIf punchSound
			punchSound.Play(victim)
		EndIf
		If victim.GetActorValue("Health") <= 0.0
			If !victim.IsBleedingOut()
				Debug.SendAnimationEvent(victim, "BleedOutStart")   ; essential at 0 Health: down (if the engine has not)
			EndIf
			comboLeft = 0
		ElseIf magnitude >= 0.0
			victim.SetAnimationVariableFloat("staggerMagnitude", magnitude)
			Debug.SendAnimationEvent(victim, "staggerStart")
			flinches += 1
			knocked = True
		EndIf
		If blows <= 4
			Debug.Trace("[PH ring] hit " + blows + " (" + asHow + "): " + attacker.GetDisplayName() + " -" + damage + " to " + victim.GetDisplayName() + " (" + victim.GetActorValue("Health") + "), apart " + apart + ", blocked " + blocked + ", stagger " + magnitude)
		EndIf
	Else
		misses += 1
		If !seen
			refused += 1                          ; the press never started an attack
		EndIf
		If misses <= 4
			Debug.Trace("[PH ring] miss (" + asHow + "): apart " + apart + ", angle " + angle + ", swing seen " + seen)
		EndIf
		If !seen || apart > Reach + 40.0
			comboLeft = 0                         ; refused, or far out of reach: the combo ends here
		EndIf
	EndIf
	If comboLeft <= 0
		EndCombo()
	EndIf
EndFunction

Function EndCombo()
	If blocked && victim
		Debug.SendAnimationEvent(victim, "blockStop")
	EndIf
	blocked = False
	inCombo = False
	awaitingHit = False
	pressQueued = False
	windowOpen = False
	If fighting && !knocked && victim && attacker.GetDistance(victim) < Clinch && !Down(victim)
		victim.SetAnimationVariableFloat("staggerMagnitude", 0.5)   ; the combo ended tangled up: he is knocked
		Debug.SendAnimationEvent(victim, "staggerStart")             ; back all the same (fourteenth build)
		clinchBreaks += 1
	EndIf
	knocked = True
	nextCombo = Utility.GetCurrentRealTime() + Utility.RandomFloat(0.3, 0.8)
EndFunction

; a punch hurts each man by the same share of his health: their bases come from two different Ark templates
Float Function Scale(Actor akWho)
	Float h = Hagen.GetBaseActorValue("Health")
	Float t = Tobin.GetBaseActorValue("Health")
	If h <= 0.0 || t <= 0.0
		Return 1.0
	EndIf
	Return akWho.GetBaseActorValue("Health") * 2.0 / (h + t)
EndFunction

Bool Function Down(Actor akWho)
	Return akWho.IsBleedingOut() || akWho.IsDead() || akWho.GetActorValue("Health") <= 0.0
EndFunction

; turns him to face akAt in steps of at most 6 degrees, one a frame: an instant SetAngle read as a teleport (eleventh test).
; Only at the fight's start, before the facing loop runs
Function SmoothFace(Actor akWho, Actor akAt)
	Float turn = akWho.GetHeadingAngle(akAt)
	If turn > -5.0 && turn < 5.0
		Return
	EndIf
	Float start = akWho.GetAngleZ()
	Int n = Math.Ceiling(Math.Abs(turn) / 6.0)
	Int i = 1
	While i <= n
		akWho.SetAngle(0.0, 0.0, start + turn * i / n)
		i += 1
	EndWhile
EndFunction

; the eleventh build moved the FIGHT marks with the fight; each bout starts them where fightclub.py placed them: MarkShare of the way
; from the ring's centre (between the two corners) to the fighter's corner, facing the centre as the corner does
Function HomeMarks()
	ObjectReference cornerH = Corner(1)
	ObjectReference cornerT = Corner(2)
	ringX = (cornerH.GetPositionX() + cornerT.GetPositionX()) / 2.0
	ringY = (cornerH.GetPositionY() + cornerT.GetPositionY()) / 2.0
	HomeMark(1)
	HomeMark(2)
EndFunction

ObjectReference Function HomeMark(Int aiWho)
	If ringX == 0.0 && ringY == 0.0
		HomeMarks()                               ; a save from before the eleventh build, mid-bout
	EndIf
	ObjectReference c = Corner(aiWho)
	ObjectReference m = Mark(aiWho)
	m.SetPosition(ringX + (c.GetPositionX() - ringX) * MarkShare, ringY + (c.GetPositionY() - ringY) * MarkShare, m.GetPositionZ())
	m.SetAngle(0.0, 0.0, c.GetAngleZ())
	Return m
EndFunction

; off the deck: further than Lost from the ring's centre, or fallen below it
Bool Function OffDeck(Actor akWho)
	If ringX == 0.0 && ringY == 0.0
		HomeMarks()
	EndIf
	Float dx = akWho.GetPositionX() - ringX
	Float dy = akWho.GetPositionY() - ringY
	Return dx * dx + dy * dy > Lost * Lost || akWho.GetPositionZ() < Corner(1).GetPositionZ() - 25.0
EndFunction

ObjectReference Function Mark(Int aiWho)
	If aiWho == 2
		If ringMarkT == None
			ringMarkT = Game.GetFormFromFile(0x000F43, "Zenderal - Pathless Hand.esp") as ObjectReference
		EndIf
		Return ringMarkT
	EndIf
	If ringMarkH == None
		ringMarkH = Game.GetFormFromFile(0x000F42, "Zenderal - Pathless Hand.esp") as ObjectReference
	EndIf
	Return ringMarkH
EndFunction

GlobalVariable Function Fighting()
	If RingFighting == None
		RingFighting = Game.GetFormFromFile(0x000E2D, "Zenderal - Pathless Hand.esp") as GlobalVariable
	EndIf
	Return RingFighting
EndFunction

Function EndBout(Int aiWinner, Float afNow)
	StopFighting()
	If aiWinner == 1
		Wexley.Say(BarkWinHagen)
	Else
		Wexley.Say(BarkWinTobin)
	EndIf
	Int on = BetOn.GetValueInt()
	Int stake = Bet.GetValueInt()
	If on > 0 && !fadePending                     ; a bet still waiting for its fade is on the next match
		If on == aiWinner
			PlayerRef.AddItem(Gold, stake * 2)
		Else
			Debug.Notification("Your bet is lost.")
		EndIf
		BetOn.SetValue(0)
		Bet.SetValue(0)
	EndIf
	RingState.SetValue(3)
	endedAt = afNow
	If aiWinner == 1
		hagenWins += 1
	Else
		tobinWins += 1
	EndIf
	Debug.Trace("[PH ring] bout over after " + (afNow - boutAt) + " s, winner " + aiWinner + " (wins Hagen " + hagenWins + " / Tobin " + tobinWins + "): combos " + hagenCombos + " / " + tobinCombos + ", hits " + hagenHits + " / " + tobinHits + ", " + misses + " missed, " + feints + " feints, " + slowStarts + " slow starts, " + swaps + " swapped for room, " + chained + " follow-ups, " + refused + " refused, bet " + stake + " on " + on)
EndFunction

Function StopFighting()
	If inCombo
		knocked = True                        ; (no clinch break as the bout ends)
		EndCombo()
	EndIf
	fighting = False                              ; (ends the facing loop)
	aiReady = False
	picked = False
	holding = False
	Fighting().SetValue(0)
	Release(Hagen)                                ; (clears a twelfth-build keep-offset)
	Release(Tobin)
	Hagen.EvaluatePackage()
	Tobin.EvaluatePackage()
	Hagen.StopCombat()
	Tobin.StopCombat()
	Hagen.StopCombatAlarm()
	Tobin.StopCombatAlarm()
EndFunction

Function Recover()
	Heal(Hagen)
	Heal(Tobin)
EndFunction

Function Heal(Actor akWho)
	akWho.StopCombat()
	akWho.RestoreActorValue("Health", 10000.0)    ; an essential in bleedout gets up (as DGIntimidateQuestScript)
	If akWho.IsBleedingOut()
		Debug.SendAnimationEvent(akWho, "BleedOutStop")
	EndIf
	akWho.EvaluatePackage()                       ; back to his corner
EndFunction

; ---------------------------------------------------------------- the player's fight
Function FightPlayer(Int aiWho)
	Int ringNow = RingState.GetValueInt()
	If ringNow == 2
		Return
	EndIf
	If ringNow == 1
		StopFighting()                            ; Wexley calls the bout off for the player
		Debug.Trace("[PH ring] the bout is called off for the player's fight")
	EndIf
	Actor opp = Opponent(aiWho)
	Recover()
	fightWith = aiWho
	sawWin = False
	sawLose = False
	sawCheat = False
	separating = False
	boutAt = RingClock
	RingState.SetValue(2)
	_00E_PlayerFunctions.GetBrawlControl().Brawl(opp)   ; Enderal's brawl (SureAI's DGIntimidateQuest)
	Debug.Trace("[PH ring] the player fights " + opp.GetDisplayName())
EndFunction

Function TickPlayerFight(Float afNow)
	Actor opp = Opponent(fightWith)
	If BrawlQuest.IsRunning()
		If BrawlQuest.GetStageDone(150)
			sawCheat = True
		ElseIf BrawlQuest.GetStageDone(15) || opp.IsBleedingOut()
			sawWin = True
		ElseIf BrawlQuest.GetStageDone(180) || PlayerRef.IsBleedingOut()
			sawLose = True
		EndIf
	ElseIf opp.IsBleedingOut()
		sawWin = True
	EndIf
	If !sawWin && !sawLose && !sawCheat
		If afNow - boutAt > FightLimit && !BrawlQuest.IsRunning() && !opp.IsInCombat()
			Debug.Trace("[PH ring] the player's fight ended without a result (brawl running " + BrawlQuest.IsRunning() + ")")
			RingState.SetValue(3)
			endedAt = afNow
		EndIf
		Return
	EndIf
	If sawCheat
		Wexley.Say(BarkPlayerCheated)
	ElseIf sawWin
		PlayerRef.AddItem(Gold, Purse)
		Wins.Mod(1)
		Wexley.Say(BarkPlayerWon)
	Else
		Wexley.Say(BarkPlayerLost)
	EndIf
	Debug.Trace("[PH ring] the player's fight: won " + sawWin + ", lost " + sawLose + ", cheated " + sawCheat)
	RingState.SetValue(3)
	endedAt = afNow
EndFunction
