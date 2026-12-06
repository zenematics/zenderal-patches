Scriptname ZNC_RiftScript extends ObjectReference
{Zenderal - Necromancers: the rift to Zen's hall (tools/build_ritual.py, tools/08-build-hall.py). Outdoors it is the
 way in (ZNC_Rites opens it where the last Second of the Unsent fell); inside the hall it is the way back out. The
 portal mesh has no collision, so the crosshair can never target it: the player walks INTO it instead. While loaded,
 it checks every TICK s; it arms once the player has been farther than ARM away (so arriving beside it never sends
 them straight back) and sends them on within STEP.}

String Property PLUGIN = "Zenderal - Necromancers.esp" AutoReadOnly
String Property HALL_PLUGIN = "Zenderal - Necromancers Hall.esp" AutoReadOnly
Int Property ID_QUEST = 0xE87 AutoReadOnly
Int Property HALL_ENTRY = 0x80B AutoReadOnly
Float Property TICK = 0.5 AutoReadOnly
Float Property STEP = 90.0 AutoReadOnly          ; the portal's mouth, measured from its origin at the ground
Float Property ARM = 220.0 AutoReadOnly

Bool Armed
Bool Going

Event OnLoad()
	Armed = False
	Going = False
	RegisterForSingleUpdate(TICK)
EndEvent

Event OnUnload()
	UnregisterForUpdate()
EndEvent

Event OnUpdate()
	If !Is3DLoaded()
		Return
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
	Cell here = GetParentCell()
	If here && here.IsInterior()
		rites.Leave()
	Else
		rites.Enter(Game.GetFormFromFile(HALL_ENTRY, HALL_PLUGIN) as ObjectReference)
	EndIf
EndFunction
