Scriptname ZNC_RiftScript extends ObjectReference
{Zenderal - Necromancers: the rift to Zen's hall (tools/build_ritual.py, tools/08-build-hall.py). Outdoors it is the
 way in (ZNC_Rites opens it where the last Second of the Unsent fell); inside the hall it is the way back out, shut
 while Zen lives (2026-12-06). The hall's EXIT before his circle (HALL_EXIT, 2026-12-06) is retired: it took the player
 out as they walked to his body; one a save opened shuts itself and sends nobody. The portal mesh has no collision, so
 the crosshair can never target it: the player walks INTO it instead. While loaded, it checks every TICK s; it arms
 once the player has been farther than ARM away (so arriving beside it never sends them straight back) and sends them
 on within STEP.}

String Property PLUGIN = "Zenderal - Necromancers.esp" AutoReadOnly
String Property HALL_PLUGIN = "Zenderal - Necromancers Hall.esp" AutoReadOnly
Int Property ID_QUEST = 0xE87 AutoReadOnly
Int Property HALL_ENTRY = 0x80B AutoReadOnly
Int Property HALL_EXIT = 0x8F7 AutoReadOnly      ; 08-build-hall.py's exit (asserted there)
Float Property TICK = 0.5 AutoReadOnly
Float Property STEP = 90.0 AutoReadOnly          ; the portal's mouth, measured from its origin at the ground
Float Property ARM = 220.0 AutoReadOnly

Bool Armed
Bool Going
Int Kind                    ; 0 not looked at yet, 1 a rift, 2 the hall's exit
Bool Checked                ; the hall's rift back has asked the quest whether Zen is already dead

Event OnLoad()
	Armed = False
	Going = False
	Checked = False
	RegisterForSingleUpdate(TICK)
EndEvent

Event OnUnload()
	UnregisterForUpdate()
EndEvent

Event OnUpdate()
	If !Is3DLoaded()
		Return
	EndIf
	Bool isExit = IsExit()
	If isExit
		Disable()                       ; retired (ZNC_RitesQuestScript.ShutExit)
		Debug.Trace("ZNC Rift: the retired hall exit shuts itself")
		Return
	EndIf
	If !Checked
		Checked = True
		Cell here = GetParentCell()
		If !isExit && here && here.IsInterior()
			ZNC_RitesQuestScript rites = Game.GetFormFromFile(ID_QUEST, PLUGIN) as ZNC_RitesQuestScript
			If rites
				rites.CheckExit()       ; a save where the retired exit opened: shut it
			EndIf
		EndIf
	EndIf
	Actor player = Game.GetPlayer()
	Float d = player.GetDistance(self)
	If !Armed
		Armed = d > ARM
	ElseIf d < STEP && !Going
		Going = True
		Send()
		Going = False
		Armed = False
	EndIf
	RegisterForSingleUpdate(TICK)
EndEvent

Event OnActivate(ObjectReference akActionRef)
	If akActionRef == Game.GetPlayer()
		Send()                          ; the console's activate, or a later mesh with collision
	EndIf
EndEvent

Function Send()
	ZNC_RitesQuestScript rites = Game.GetFormFromFile(ID_QUEST, PLUGIN) as ZNC_RitesQuestScript
	If !rites
		Return
	EndIf
	If IsExit()
		Return                          ; retired: never a way out again
	EndIf
	Cell here = GetParentCell()
	If here && here.IsInterior()
		If !rites.ZenBeaten()
			Debug.Notification("The rift will not open while Zen lives.")
			Debug.Trace("ZNC Rift: the way back is shut: Zen lives")
			Return
		EndIf
		rites.Leave()
	Else
		rites.Enter(Game.GetFormFromFile(HALL_ENTRY, HALL_PLUGIN) as ObjectReference)
	EndIf
EndFunction

Bool Function IsExit()
	If Kind == 0
		ObjectReference way = Game.GetFormFromFile(HALL_EXIT, HALL_PLUGIN) as ObjectReference
		If way && way == self
			Kind = 2
		Else
			Kind = 1
		EndIf
	EndIf
	Return Kind == 2
EndFunction
