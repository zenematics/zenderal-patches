Scriptname ZNC_UnsentLineInfo extends TopicInfo Hidden
{Zenderal - Necromancers: the Unsent's lines (tools/build_lore.py dialogue()). Runs as a line begins: nobody says this one
 again for LineDays (GLOB Said), and nobody of the Unsent says another of its group for a few real minutes (GLOB Quiet).
 Both hold the game day the lines' conditions compare GameDaysPassed with. The engine's own reset hours are kept per
 speaker, so they cannot do this. Curator 2026-12-31: "you kill 4 of them and they all say the same thing".}

GlobalVariable Property Said Auto
GlobalVariable Property Quiet Auto
GlobalVariable Property TimeScale Auto
Float Property LineDays Auto
Float Property QuietMin Auto
Float Property QuietMax Auto

Function Fragment_0(ObjectReference akSpeakerRef)
	Float now = Utility.GetCurrentGameTime()
	Said.SetValue(now + LineDays)
	Float minutes = Utility.RandomFloat(QuietMin, QuietMax)
	Quiet.SetValue(now + minutes * TimeScale.GetValue() / 1440.0)
	Debug.Trace("ZNC lore: " + Self + " said by " + akSpeakerRef + "; its group is quiet for " + minutes + " min, the line for " + LineDays + " days")
EndFunction
