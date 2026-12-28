Scriptname PH_TIF_Ring extends TopicInfo Hidden
{Zenderal - Pathless Hand: Wexley Bell's choices (PH_RingQuest.Step): 1/2 bet on Hagen/Tobin, 3/4/5 stake 50/100/250,
 6/7 fight Hagen/Tobin.}

Int Property Step Auto

Function Fragment_0(ObjectReference akSpeakerRef)
	PH_RingQuest ring = GetOwningQuest() as PH_RingQuest
	If ring != None
		ring.Step(Step)
	EndIf
EndFunction
