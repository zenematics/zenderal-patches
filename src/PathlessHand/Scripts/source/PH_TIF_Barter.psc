Scriptname PH_TIF_Barter extends TopicInfo Hidden
{Zenderal - Pathless Hand: opens the speaker's trade menu when the line ends (Tilda's bar, Odo's fence). Enderal gives
 every merchant its own barter line with this one call; the vendor faction decides what is sold.}

Function Fragment_0(ObjectReference akSpeakerRef)
	Actor speaker = akSpeakerRef as Actor
	If speaker != None
		speaker.ShowBarterMenu()
	EndIf
EndFunction
