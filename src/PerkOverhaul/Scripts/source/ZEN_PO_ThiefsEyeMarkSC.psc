Scriptname ZEN_PO_ThiefsEyeMarkSC extends ReferenceAlias
{Thief's Eye: a marked citizen. Slot 0 = current mark, 1 = previous mark.}

ZEN_PO_ThiefsEyeSC Property Owner Auto
Int Property Slot Auto

Event OnActivate(ObjectReference akActionRef)
	If akActionRef == Game.GetPlayer()
		Owner.OnMarkTouched(Slot)
	EndIf
EndEvent

Event OnItemRemoved(Form akBaseItem, Int aiItemCount, ObjectReference akItemReference, ObjectReference akDestContainer)
	If akDestContainer == Game.GetPlayer()
		Owner.OnLootTaken(Slot, akBaseItem, aiItemCount)
	EndIf
EndEvent
