Scriptname ZP_YeraiWorkshopDoorScript extends ObjectReference
{Clockwork Thunder (Zenderal): the door from Yerai's House to the workshop (14B73D) is locked until
Apotheosis, Part I is done (NQ23 stage 70, set when Yerai takes the steering unit in the house).
Checks when the player enters the house and every 2 seconds while they stay in it, so the door opens right after the
hand-in and is already open on saves that finished the quest before this script existed.}

Quest Property NQ23 Auto
Int Property DoneStage = 70 AutoReadOnly

Event OnInit()
	CheckQuest()
EndEvent

Event OnCellAttach()
	CheckQuest()
EndEvent

Event OnUpdate()
	CheckQuest()
EndEvent

Function CheckQuest()
	If !IsLocked()
		Return
	EndIf
	If NQ23.GetStageDone(DoneStage)
		Lock(False)
	ElseIf GetParentCell() && GetParentCell().IsAttached()
		RegisterForSingleUpdate(2.0)
	EndIf
EndFunction
