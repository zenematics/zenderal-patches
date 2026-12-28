Scriptname ZNC_ZenLineInfo extends TopicInfo Hidden
{Zenderal - Necromancers: Zen's scripted lines (tools/zen.py dialogue()). Tells his script when a line begins and ends
 (ZNC_ZenScript.LineBegan / LineEnded), so his defeat waits for his last words and the log shows every line said.}

Int Property Gate Auto

Function Fragment_0(ObjectReference akSpeakerRef)
	ZNC_ZenScript zen = akSpeakerRef as ZNC_ZenScript
	If zen
		zen.LineBegan(Gate)
	EndIf
EndFunction

Function Fragment_1(ObjectReference akSpeakerRef)
	ZNC_ZenScript zen = akSpeakerRef as ZNC_ZenScript
	If zen
		zen.LineEnded(Gate)
	EndIf
EndFunction
