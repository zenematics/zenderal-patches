Scriptname ZNC_RitualPostScript extends ObjectReference
{Zenderal - Necromancers: the crucified corpse at each Unsent camp (03-build-camps.py: our activator on Enderal's
 model, its linked ref = the camp's floating dead). The player examines it: ZNC_RitualScript.PostActivated breaks and
 counts the rite once no caster still keeps it (curator 2026-12-08).}

Event OnActivate(ObjectReference akActionRef)
	If akActionRef != Game.GetPlayer()
		Return
	EndIf
	ZNC_RitualScript circle = GetLinkedRef() as ZNC_RitualScript
	If !circle
		Debug.Trace("ZNC ritual: the post " + self + " has no circle", 2)
		Return
	EndIf
	circle.PostActivated(self)
EndEvent
