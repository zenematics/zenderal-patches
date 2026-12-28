Scriptname ZNC_NightMoteScript extends ObjectReference
{Zenderal - Necromancers: the mote of night in Zen's stage 2 (zen.py motes(), ACTI ZNC_MoteOfNightTouch; curator
 2026-12-06: "the dark mote needs to properly interacted with not simply walked near"). Its mesh carries a layer-15
 pick sphere (10-build-night-mote.py), so the crosshair finds it and the player walks through it; the activate key
 tells Zen (MoteTouched), who opens the Second's ward for a while. Zen binds each one he places (MoveBlack).}

ZNC_ZenScript Zen

Function Bind(ZNC_ZenScript akZen)
	Zen = akZen
EndFunction

Event OnActivate(ObjectReference akActionRef)
	If akActionRef != Game.GetPlayer()
		Return
	EndIf
	If Zen
		Zen.MoteTouched(self)
	Else
		Debug.Trace("ZNC night mote: " + self + " touched with no Zen bound")
	EndIf
EndEvent
