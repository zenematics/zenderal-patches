Scriptname ZP_GadgetThrow Hidden
{Prophecy Gadgets: Landmines and the Cryo Grenade are thrown (curator 2026-12-26). The throw plays on the overlay state of
Offset Movement Animation (Helmet Toggle 2's), so it shows over any drawn weapon, stance or movement; the clips are
src/Prophecy/tools/14-build-throw-anims.py's, picked by ZP_Aim.ThrowVariant. Log lines: [ZP Throw].}

; Throws akDeploy (the gadget's throw spell). Where the overlay cannot play, the object is thrown without it.
Function Run(Actor akPlayer, Spell akDeploy, String asLabel) Global
	String why = Blocked(akPlayer)
	Bool left = LeftHand(akPlayer)
	Int code = 0
	If why == ""
		code = ZP_Aim.ThrowVariant(akPlayer, left)
		If code == 0
			why = "no clip table (ZenProphecyRage.dll 1.46.0)"
		EndIf
	EndIf
	If why != ""
		Debug.Trace("[ZP Throw] " + asLabel + " without the animation: " + why)
		akDeploy.Cast(akPlayer, akPlayer)
		Return
	EndIf
	Int arm = 1
	If left
		arm = 2
	EndIf
	akPlayer.SetAnimationVariableInt("iGPMAOffsetType", arm)
	akPlayer.SetAnimationVariableInt("iGPMAAnimationType", code)
	Debug.SendAnimationEvent(akPlayer, "OffsetGPMA")
	; the clips let go at 0.45 s; the calls after the wait take the rest of a frame or two
	Utility.Wait(0.4)
	Debug.Trace("[ZP Throw] " + asLabel + ": clip " + code + ", overlay on " + akPlayer.GetAnimationVariableBool("bOffsetGPMA") + ", type " + akPlayer.GetAnimationVariableInt("iGPMAAnimationType"))
	akDeploy.Cast(akPlayer, akPlayer)
	Utility.Wait(0.5)
	; the clips end the overlay themselves at 0.8 s (their OffsetGPMAStop); this is for one that did not
	Debug.SendAnimationEvent(akPlayer, "OffsetGPMAStop")
	Utility.Wait(0.1)
	If akPlayer.GetAnimationVariableInt("iGPMAAnimationType") == code
		akPlayer.SetAnimationVariableInt("iGPMAAnimationType", 0)
		akPlayer.SetAnimationVariableInt("iGPMAOffsetType", 0)
	EndIf
EndFunction

; The hand that throws: the one without the weapon. A bow is held in the left; with both hands full the left throws.
Bool Function LeftHand(Actor akPlayer) Global
	If !akPlayer.IsWeaponDrawn()
		Return False
	EndIf
	Int right = akPlayer.GetEquippedItemType(1)
	Return right != 0 && right != 7 && right != 9
EndFunction

; Why the overlay cannot play now ("" = it can): the cases Helmet Toggle 2 leaves out, plus its own animation running.
String Function Blocked(Actor akPlayer) Global
	If akPlayer.GetAnimationVariableBool("bOffsetGPMA")
		Return "another arm animation is playing"
	ElseIf akPlayer.GetAnimationVariableBool("bInJumpState")
		Return "in the air"
	ElseIf akPlayer.GetAnimationVariableInt("SkyparkourOngoing") == 1
		Return "climbing"
	ElseIf akPlayer.IsOnMount()
		Return "mounted"
	ElseIf akPlayer.GetSitState() != 0 || akPlayer.GetSleepState() != 0
		Return "sitting or sleeping"
	EndIf
	Return ""
EndFunction
