Scriptname ZEN_PO_ThiefPlayerSC extends ReferenceAlias
{Infiltrator thief add-ons from Ordinator: On the Run, Dodge Roll + Dynamic Entry, Death's Emperor coin, Lawless World.}

Actor Property PlayerRef Auto
Perk Property BloodlustPerk Auto
Perk Property RollPerk Auto
Perk Property ShadowsPerk Auto
Perk Property FencePerk Auto
Spell Property OnTheRunSpell Auto
Spell Property DodgeRollSpell Auto
Spell Property DynamicEntrySpell Auto
MiscObject Property CursedCoin Auto
FormList Property CrimeFactions Auto

Bool CoinGiven = False
Float LastRun = 0.0

Event OnInit()
	Setup()
	RegisterForSingleUpdateGameTime(24.0)
EndEvent

Event OnPlayerLoadGame()
	Setup()
EndEvent

Function Setup()
	RegisterForAnimationEvent(PlayerRef, "tailSprint")
	GiveCoin()
EndFunction

Event OnLocationChange(Location akOldLoc, Location akNewLoc)
	GiveCoin()
EndEvent

; Death's Emperor: one cursed coin, once
Function GiveCoin()
	If !CoinGiven && PlayerRef.HasPerk(ShadowsPerk)
		CoinGiven = True
		PlayerRef.AddItem(CursedCoin, 1)
	EndIf
EndFunction

; Dodge Roll + Dynamic Entry: a sprint start while sneaking is the roll
Event OnAnimationEvent(ObjectReference akSource, String asEventName)
	If asEventName == "tailSprint" && PlayerRef.IsSneaking() && PlayerRef.HasPerk(RollPerk)
		DodgeRollSpell.Cast(PlayerRef, PlayerRef)
		DynamicEntrySpell.Cast(PlayerRef, PlayerRef)
	EndIf
EndEvent

; On the Run: an item taken from a living actor while sneaking is a successful pickpocket
Event OnItemAdded(Form akBaseItem, Int aiItemCount, ObjectReference akItemReference, ObjectReference akSourceContainer)
	Actor a = akSourceContainer as Actor
	If !a || a == PlayerRef || a.IsDead() || a.IsPlayerTeammate() || !PlayerRef.IsSneaking()
		Return
	EndIf
	If !PlayerRef.HasPerk(BloodlustPerk)
		Return
	EndIf
	Float now = Utility.GetCurrentRealTime()
	If now < LastRun || now - LastRun > 1.0
		LastRun = now
		OnTheRunSpell.Cast(PlayerRef, PlayerRef)
	EndIf
EndEvent

; Lawless World: once a day, non-violent bounties shrink by half the Pickpocket skill in percent
Event OnUpdateGameTime()
	RegisterForSingleUpdateGameTime(24.0)
	If !PlayerRef.HasPerk(FencePerk)
		Return
	EndIf
	Float share = PlayerRef.GetActorValue("Pickpocket") * 0.005
	If share > 1.0
		share = 1.0
	EndIf
	Bool faded = False
	Int i = CrimeFactions.GetSize()
	While i > 0
		i -= 1
		Faction f = CrimeFactions.GetAt(i) as Faction
		If f
			Int bounty = f.GetCrimeGoldNonViolent()
			If bounty > 0 && share > 0.0
				Int cut = Math.Ceiling(bounty * share)
				If cut > bounty
					cut = bounty
				EndIf
				f.SetCrimeGold(bounty - cut)
				faded = True
			EndIf
		EndIf
	EndWhile
	If faded
		Debug.Notification("Your petty crimes are slowly forgotten.")
	EndIf
EndEvent
