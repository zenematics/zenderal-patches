Scriptname PH_TIF_Trial extends TopicInfo Hidden
{Zenderal - Pathless Hand: the trial job's player choices. Step 1 = "I have the casket.", 2 = "I didn't look.",
 3 = "Maybe I did."}

Int Property Step Auto

Function Fragment_0(ObjectReference akSpeakerRef)
	PH_TrialQuest trial = GetOwningQuest() as PH_TrialQuest
	If trial == None
		Return
	EndIf
	If Step == 1
		trial.ReturnCasket()
	ElseIf Step == 2
		trial.Answer(False)
	ElseIf Step == 3
		trial.Answer(True)
	EndIf
EndFunction
