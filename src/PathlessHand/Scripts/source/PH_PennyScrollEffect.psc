Scriptname PH_PennyScrollEffect extends ActiveMagicEffect
{Zenderal - Pathless Hand: the player's Scroll: Teleport to the Honest Penny (2026-11-28). Enderal's own teleport scroll
 (_00E_TeleportationMEScript): TeleportControl's TeleportPlayer to the Penny's stair landing; refused as Enderal refuses
 (a story companion along, a scene's teleport lock, the meditation), and the scroll is given back. A prisoner handed one
 runs PH_PennyRecallEffect instead.}

Actor Property PlayerRef Auto
ObjectReference Property TeleportTarget Auto   ; the Penny's landing (the marker Ostric is set down on)
Scroll Property PennyScroll Auto
WorldSpace Property Akropolis Auto
Sound Property MAGVampireSunlight Auto
FormList Property NoTeleportCompanions Auto
GlobalVariable Property TeleportGlobal Auto    ; _00E_TeleportGlobal: 1 while a scene forbids teleports
Message Property TeleportNotPossible Auto      ; _00E_Teleport_sTeleportNotPossible

Event OnEffectStart(Actor akTarget, Actor akCaster)
	If akTarget != PlayerRef
		Return
	EndIf
	Bool companion = False
	Int i = NoTeleportCompanions.GetSize()
	While i > 0 && !companion
		i -= 1
		Actor a = NoTeleportCompanions.GetAt(i) as Actor
		companion = a != None && a.IsPlayerTeammate()
	EndWhile
	If companion || TeleportGlobal.GetValueInt() == 1 || PlayerRef.GetWorldSpace() == Akropolis
		TeleportNotPossible.Show()
		MAGVampireSunlight.Play(PlayerRef)
		PlayerRef.AddItem(PennyScroll, 1, True)
		Debug.Trace("[PH scroll] teleport refused (companion " + companion + "), scroll given back")
		Return
	EndIf
	Debug.Trace("[PH scroll] teleport to the Honest Penny")
	_00E_PlayerFunctions.GetTeleportControl().TeleportPlayer(TeleportTarget)
EndEvent
