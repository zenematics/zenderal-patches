Scriptname ZEN_PO_ThiefsEyeSC extends Quest
{Infiltrator: Pickpocket - Ordinator's Thief's Eye and Crime Wave. See arch-docs/patches/PerkOverhaul.md.}

Actor Property PlayerRef Auto
Perk Property PickpocketPerk Auto
Keyword Property TownKeywordA Auto
Keyword Property TownKeywordB Auto
Keyword Property ActorTypeNPC Auto
EffectShader Property MarkShader Auto
MiscObject Property Gold Auto
FormList[] Property JewelTiers Auto
FormList Property GemsLow Auto
FormList Property GemsHigh Auto
ReferenceAlias Property MarkAlias Auto
ReferenceAlias Property PrevAlias Auto

Float Property MarkSeconds = 300.0 AutoReadOnly
Int Property CrimeWaveMarks = 4 AutoReadOnly
Float Property SearchRadius = 3000.0 AutoReadOnly

Float NextAllowed = 0.0
Bool WaveActive = False
Int SearchTries = 0
Int ChainLeft = 0
Float ChainDelay = 0.0
Bool ChainedFromCurrent = False
Bool InTick = False

; slot 0 = current mark, slot 1 = previous mark (keeps its valuables until its own time is up)
Actor CurActor
Float CurLeft
Int CurGold
Form CurJewel
Form CurGem
Actor PrevActor
Float PrevLeft
Int PrevGold
Form PrevJewel
Form PrevGem

Function OnTownEntered(Location akLoc)
	If !PlayerRef.HasPerk(PickpocketPerk) || WaveActive || SearchTries > 0
		Return
	EndIf
	If Utility.GetCurrentGameTime() < NextAllowed || !IsTown(akLoc)
		Return
	EndIf
	Debug.Trace("[ZP Thief's Eye] in town " + akLoc + ", looking for a mark")
	SearchTries = 6
	RegisterForSingleUpdate(4.0)
EndFunction

Bool Function IsTown(Location akLoc)
	Int i = 0
	While akLoc && i < 6
		If akLoc.HasKeyword(TownKeywordA) || akLoc.HasKeyword(TownKeywordB)
			Return True
		EndIf
		akLoc = PO3_SKSEFunctions.GetParentLocation(akLoc)
		i += 1
	EndWhile
	Return False
EndFunction

Event OnUpdate()
	If InTick
		Return
	EndIf
	InTick = True
	If SearchTries > 0
		Search()
	Else
		Tick()
	EndIf
	InTick = False
EndEvent

Function Search()
	If !IsTown(PlayerRef.GetCurrentLocation())
		SearchTries = 0
		Return
	EndIf
	Actor a = PickTarget()
	If a
		SearchTries = 0
		WaveActive = True
		ChainLeft = CrimeWaveMarks
		NextAllowed = Utility.GetCurrentGameTime() + Utility.RandomFloat(0.5, 2.5)
		MarkActor(a)
		RegisterForSingleUpdate(1.0)
		Return
	EndIf
	SearchTries -= 1
	Debug.Trace("[ZP Thief's Eye] no one fit to mark, " + SearchTries + " tries left")
	If SearchTries > 0
		RegisterForSingleUpdate(5.0)
	EndIf
EndFunction

Function Tick()
	If ChainDelay > 0.0
		ChainDelay -= 1.0
		If ChainDelay <= 0.0
			ChainDelay = 0.0
			Actor a = PickTarget()
			If a
				ChainLeft -= 1
				MarkActor(a)
			EndIf
		EndIf
	EndIf
	If CurActor
		CurLeft -= 1.0
		If CurLeft <= 0.0
			ExpireCurrent()
		EndIf
	EndIf
	If PrevActor
		PrevLeft -= 1.0
		If PrevLeft <= 0.0
			ExpirePrevious()
		EndIf
	EndIf
	If CurActor || PrevActor || ChainDelay > 0.0
		RegisterForSingleUpdate(1.0)
	Else
		WaveActive = False
	EndIf
EndFunction

Actor Function PickTarget()
	Int tries = 0
	While tries < 15
		Actor a = Game.FindRandomActorFromRef(PlayerRef, SearchRadius)
		If IsValidMark(a)
			Return a
		EndIf
		tries += 1
	EndWhile
	Return None
EndFunction

Bool Function IsValidMark(Actor a)
	If !a || a == PlayerRef || a == CurActor || a == PrevActor
		Return False
	EndIf
	If a.IsDead() || a.IsDisabled() || !a.Is3DLoaded() || !a.HasKeyword(ActorTypeNPC)
		Return False
	EndIf
	If a.IsChild() || a.IsGuard() || a.IsPlayerTeammate() || a.IsInCombat() || a.IsHostileToActor(PlayerRef)
		Return False
	EndIf
	Return True
EndFunction

Function MarkActor(Actor a)
	If CurActor
		If PrevActor
			ExpirePrevious()
		EndIf
		MarkShader.Stop(CurActor)
		PrevActor = CurActor
		PrevLeft = CurLeft
		PrevGold = CurGold
		PrevJewel = CurJewel
		PrevGem = CurGem
		PrevAlias.ForceRefTo(PrevActor)
		MarkAlias.Clear()
	EndIf
	Float skill = PlayerRef.GetActorValue("Pickpocket")
	CurActor = a
	CurLeft = MarkSeconds
	CurGold = Utility.RandomInt(20, 40) + (skill * 2.0) as Int
	Int tier = (skill / 25.0) as Int
	If tier > 3
		tier = 3
	ElseIf tier < 0
		tier = 0
	EndIf
	FormList jewels = JewelTiers[tier]
	CurJewel = jewels.GetAt(Utility.RandomInt(0, jewels.GetSize() - 1))
	CurGem = None
	If skill >= 40.0
		FormList gems = GemsLow
		If skill >= 75.0
			gems = GemsHigh
		EndIf
		CurGem = gems.GetAt(Utility.RandomInt(0, gems.GetSize() - 1))
	EndIf
	a.AddItem(Gold, CurGold, True)
	If CurJewel
		a.AddItem(CurJewel, 1, True)
	EndIf
	If CurGem
		a.AddItem(CurGem, 1, True)
	EndIf
	ChainedFromCurrent = False
	MarkAlias.ForceRefTo(a)
	MarkShader.Play(a, -1.0)
	Debug.Trace("[ZP Thief's Eye] marked " + a + " (gold " + CurGold + ", jewel " + CurJewel + ", gem " + CurGem + "); next allowed day " + NextAllowed)
	Debug.Notification(a.GetDisplayName() + " catches your eye. They carry something valuable.")
EndFunction

Function ExpireCurrent()
	MarkShader.Stop(CurActor)
	TakeBack(CurActor, CurGold, CurJewel, CurGem)
	CurActor = None
	MarkAlias.Clear()
EndFunction

Function ExpirePrevious()
	TakeBack(PrevActor, PrevGold, PrevJewel, PrevGem)
	PrevActor = None
	PrevAlias.Clear()
EndFunction

Function TakeBack(Actor a, Int aiGold, Form akJewel, Form akGem)
	If !a || a.IsDead()
		Return
	EndIf
	Int have = a.GetItemCount(Gold)
	If aiGold > have
		aiGold = have
	EndIf
	If aiGold > 0
		a.RemoveItem(Gold, aiGold, True)
	EndIf
	If akJewel && a.GetItemCount(akJewel) > 0
		a.RemoveItem(akJewel, 1, True)
	EndIf
	If akGem && a.GetItemCount(akGem) > 0
		a.RemoveItem(akGem, 1, True)
	EndIf
EndFunction

; from ZEN_PO_ThiefsEyeMarkSC: the player robbed or spoke to a mark
Function OnMarkTouched(Int aiSlot)
	If aiSlot != 0 || !CurActor || ChainedFromCurrent || ChainLeft <= 0
		Return
	EndIf
	ChainedFromCurrent = True
	ChainDelay = 4.0
	RegisterForSingleUpdate(1.0)
EndFunction

Function OnLootTaken(Int aiSlot, Form akItem, Int aiCount)
	If aiSlot == 0
		If akItem == Gold
			CurGold -= aiCount
			If CurGold < 0
				CurGold = 0
			EndIf
		ElseIf akItem == CurJewel
			CurJewel = None
		ElseIf akItem == CurGem
			CurGem = None
		EndIf
		OnMarkTouched(0)
	Else
		If akItem == Gold
			PrevGold -= aiCount
			If PrevGold < 0
				PrevGold = 0
			EndIf
		ElseIf akItem == PrevJewel
			PrevJewel = None
		ElseIf akItem == PrevGem
			PrevGem = None
		EndIf
	EndIf
EndFunction
