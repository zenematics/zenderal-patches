Scriptname PH_TIF_Intro extends TopicInfo Hidden
{Zenderal - Pathless Hand: the intro's player choices. Step 1 = "I'll take you." (Ostric hired), 2 = "I'll do it."
 (Halfcrown's job taken).}

Int Property Step Auto

Function Fragment_0(ObjectReference akSpeakerRef)
	PH_IntroQuest intro = GetOwningQuest() as PH_IntroQuest
	If intro == None
		Return
	EndIf
	If Step == 1
		intro.Hire()
	ElseIf Step == 2
		intro.Accept()
	EndIf
EndFunction
