Scriptname ZP_EntangleSlowEffect extends ActiveMagicEffect
{Prophecy Druidic - Entangle's slow (curator 2026-12-27: "the slow from entangle doesn't seem to actually apply"). A
SpeedMult change made by a magic effect is not felt until the engine recomputes the actor's movement speed, which an
InventoryWeight nudge forces - the engine's own frost slow uses the same trick (FrostSlowFix, Enderal 2.1.4.4 source).
So the vine effects are script effects: Slow percent off SpeedMult on start, back on finish, a nudge each time.}

Float Property Slow = 50.0 Auto

Bool Applied = False

Event OnEffectStart(Actor akTarget, Actor akCaster)
	If akTarget && !akTarget.IsDead()
		Float before = akTarget.GetActorValue("SpeedMult")
		akTarget.ModActorValue("SpeedMult", -Slow)
		Applied = True
		Nudge(akTarget)
		Debug.Trace("[ZP Entangle] slow on " + akTarget.GetDisplayName() + ": SpeedMult " + before + " -> " + akTarget.GetActorValue("SpeedMult"))
	EndIf
EndEvent

Event OnEffectFinish(Actor akTarget, Actor akCaster)
	If Applied && akTarget
		Applied = False
		akTarget.ModActorValue("SpeedMult", Slow)
		Nudge(akTarget)
		Debug.Trace("[ZP Entangle] slow off " + akTarget.GetDisplayName() + ": SpeedMult " + akTarget.GetActorValue("SpeedMult"))
	EndIf
EndEvent

Function Nudge(Actor akOn)
	akOn.ModActorValue("InventoryWeight", -0.1)
	Utility.Wait(0.01)
	akOn.ModActorValue("InventoryWeight", 0.1)
EndFunction
