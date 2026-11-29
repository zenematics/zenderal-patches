Scriptname PH_TIF_Jobs extends TopicInfo Hidden
{Zenderal - Pathless Hand: the job board's player choices (quest PH03_Jobs). Step 1-5 = a job of that type taken,
 31-35 = that type's job reported and paid, 41-45 = that type's job failed, dropped or given up (since 2026-11-22: one
 job of each type at once; was 10 / 11 for the one job), 20 = Odo's scroll bought, 21 = the prisoner follows ("The
 Pathless Hand."), 22 = the prisoner is handed a Penny scroll.}

Int Property Step Auto

Function Fragment_0(ObjectReference akSpeakerRef)
	PH_JobsQuest jobs = GetOwningQuest() as PH_JobsQuest
	If jobs == None
		Return
	EndIf
	If Step >= 1 && Step <= 5
		jobs.Assign(Step)
	ElseIf Step >= 31 && Step <= 35
		jobs.Report(Step - 30, True)
	ElseIf Step >= 41 && Step <= 45
		jobs.Report(Step - 40, False)
	ElseIf Step == 20
		jobs.BuyScroll()
	ElseIf Step == 21
		jobs.FreeClient()
	ElseIf Step == 22
		jobs.GiveScroll()
	EndIf
EndFunction
