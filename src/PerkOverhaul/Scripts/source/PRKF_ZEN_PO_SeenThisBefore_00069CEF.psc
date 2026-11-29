;BEGIN FRAGMENT CODE - Do not edit anything between this and the end comment
Scriptname PRKF_ZEN_PO_SeenThisBefore_00069CEF Extends Perk Hidden

;BEGIN FRAGMENT Fragment_0
Function Fragment_0(ObjectReference akTargetRef, Actor akActor)
;BEGIN CODE
; Master Thief: Seen This Before (Ordinator) - open an Expert-or-easier lock without picking it
akTargetRef.Lock(False)
akTargetRef.Activate(akActor)
;END CODE
EndFunction
;END FRAGMENT

;END FRAGMENT CODE - Do not edit anything between this and the begin comment
