;BEGIN FRAGMENT CODE - Do not edit anything between this and the end comment
Scriptname PRKF_ZEN_PO_Experimenter_00069D16 Extends Perk Hidden

;BEGIN FRAGMENT Fragment_0
Function Fragment_0(ObjectReference akTargetRef, Actor akActor)
;BEGIN CODE
; Brew potions: the alchemy bench itself
akTargetRef.Activate(akActor, True)
;END CODE
EndFunction
;END FRAGMENT

;BEGIN FRAGMENT Fragment_1
Function Fragment_1(ObjectReference akTargetRef, Actor akActor)
;BEGIN CODE
; Brew concoctions: SureAI's smelter pattern (_00E_SE_DismantlePerk), a bench of our own in the ability cell
Debug.Trace("[ZP Oils] concoction bench opens from " + akTargetRef)
Game.DisablePlayerControls(True, True, True, True, True, True, True, True)
Game.EnablePlayerControls()
ConcoctionBench.Activate(akActor, True)
;END CODE
EndFunction
;END FRAGMENT

;BEGIN FRAGMENT Fragment_2
Function Fragment_2(ObjectReference akTargetRef, Actor akActor)
;BEGIN CODE
; Return
;END CODE
EndFunction
;END FRAGMENT

;END FRAGMENT CODE - Do not edit anything between this and the begin comment

ObjectReference Property ConcoctionBench Auto
