Scriptname ZP_WandSlowEffect extends ActiveMagicEffect
{Zenderal - Sorcery Wand: Glacius / Glacius Maxima slow the target instead of Hogwarts in Skyrim's 3 s Paralysis (curator
2026-12-29: "make the Freeze spell from the wand a slow instead of a freeze, it's far too strong"). The spell's magnitude is the
percent off SpeedMult for its duration. A SpeedMult change is not felt until the engine recomputes movement speed, which an
InventoryWeight nudge forces (Enderal's own FrostSlowFix; Prophecy's ZP_EntangleSlowEffect does the same).}

Float slow
Bool applied

Event OnEffectStart(Actor akTarget, Actor akCaster)
	If akTarget && !akTarget.IsDead() && akTarget != Game.GetPlayer()
		slow = Math.Abs(GetMagnitude())
		akTarget.ModActorValue("SpeedMult", -slow)
		applied = True
		Nudge(akTarget)
		Debug.Trace("[ZP Wand] slow " + slow + "% on " + akTarget.GetDisplayName() + ": SpeedMult " + akTarget.GetActorValue("SpeedMult"))
	EndIf
EndEvent

Event OnEffectFinish(Actor akTarget, Actor akCaster)
	If applied && akTarget
		applied = False
		akTarget.ModActorValue("SpeedMult", slow)
		Nudge(akTarget)
	EndIf
EndEvent

Function Nudge(Actor akOn)
	akOn.ModActorValue("InventoryWeight", -0.1)
	Utility.Wait(0.01)
	akOn.ModActorValue("InventoryWeight", 0.1)
EndFunction
