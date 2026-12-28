Scriptname ZNC_ZenBarkInfo extends TopicInfo Hidden
{Zenderal - Necromancers: Zen's combat lines (attack, power attack, hit; tools/zen.py dialogue()). Runs as the line
 begins: his script shuts the lines' gate for a while and remembers this one (ZNC_ZenScript.CombatBark), so the next
 waits and is another line. Curator 2026-12-05: "Is that all the Cycle gave you?" six times, seconds apart.}

Int Property Line Auto

Function Fragment_0(ObjectReference akSpeakerRef)
	ZNC_ZenScript zen = akSpeakerRef as ZNC_ZenScript
	If zen
		zen.CombatBark(Line)
	EndIf
EndFunction
