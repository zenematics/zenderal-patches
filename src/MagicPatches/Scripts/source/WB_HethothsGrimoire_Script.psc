;-----------------------------------------------------------------------------
; Zenderal - Magic Patches: Apocalypse's Eventuality Grimoire no longer hurts its caster.
; Fork of WB_HethothsGrimoire_Script (Apocalypse - Magic of Skyrim, decompiled with
; Champollion from its BSA; no source ships). ONE change, in OnUpdate: the recast is
; fired from the caster instead of from the floating book. RemoteCast from the book made
; the book the spell's source, so the engine's own-spells-don't-hit-you rule did not
; cover the player; now it does. The book is still placed, moved and removed as before.
;-----------------------------------------------------------------------------
scriptName WB_HethothsGrimoire_Script extends activemagiceffect

;-- Properties --------------------------------------
Float property WB_DistanceInFront auto
message property WB_AlterationAlt_Message_HethothsGrimoire_Fail auto
Float property WB_UpdateRate auto
spell property WB_D100_ForbiddenSun_Spell_PC auto
activator property WB_AlterationAlt_Activator_HethothsGrimoire auto
spell property WB_D100_StaticDome_Spell_PC auto
activator property FXEmptyActivator auto
Float property WB_DistanceInFrontSpawn auto
Float property WB_Height auto
explosion property WB_AlterationAlt_Explosion_CreateLodeOrb auto

;-- Variables ---------------------------------------
Actor TargetActor
ObjectReference CreatedBook
Actor NearestActor
Int CurrentCharges
spell TriggeredSpell
Actor CasterActor
ObjectReference FinisherBox

;-- Functions ---------------------------------------

; Skipped compiler generated GotoState

function OnEffectFinish(Actor akTarget, Actor akCaster)

	CreatedBook.PlaceAtMe(WB_AlterationAlt_Explosion_CreateLodeOrb as form, 1, false, false)
	CreatedBook.SetPosition(0 as Float, 0 as Float, 20000 as Float)
	utility.Wait(2.00000)
	CreatedBook.Delete()
	FinisherBox.Delete()
endFunction

; Skipped compiler generated GetState

function OnUpdate()

	if !utility.IsInMenuMode()
		FinisherBox.MoveTo(CreatedBook, WB_DistanceInFront * math.Sin(TargetActor.GetAngleZ()), WB_DistanceInFront * math.Cos(TargetActor.GetAngleZ()), WB_DistanceInFront * math.Tan(-TargetActor.GetAngleX()) + 0 as Float, true)
		TriggeredSpell.RemoteCast(CasterActor, CasterActor, FinisherBox) ; ZP: was RemoteCast(CreatedBook, ...)
	endIf
endFunction

function OnEffectStart(Actor akTarget, Actor akCaster)

	TriggeredSpell = akCaster.GetEquippedSpell(0)
	if TriggeredSpell as Bool && TriggeredSpell != WB_D100_ForbiddenSun_Spell_PC && TriggeredSpell != WB_D100_StaticDome_Spell_PC
		CasterActor = akCaster
		TargetActor = akTarget
		CreatedBook = akTarget.PlaceAtMe(WB_AlterationAlt_Activator_HethothsGrimoire as form, 1, false, false)
		CreatedBook.MoveTo(akTarget as ObjectReference, WB_DistanceInFrontSpawn * math.Sin(akTarget.GetAngleZ()), WB_DistanceInFrontSpawn * math.Cos(akTarget.GetAngleZ()), WB_Height, true)
		CreatedBook.SetAngle(0 as Float, 0 as Float, akTarget.GetAngleZ())
		FinisherBox = CreatedBook.PlaceAtMe(FXEmptyActivator as form, 1, false, false)
		self.RegisterForUpdate(WB_UpdateRate)
	else
		WB_AlterationAlt_Message_HethothsGrimoire_Fail.Show(0.000000, 0.000000, 0.000000, 0.000000, 0.000000, 0.000000, 0.000000, 0.000000, 0.000000)
		self.Dispel()
	endIf
endFunction
