Scriptname ZEN_PO_OilStripSC extends ActiveMagicEffect
{Corrosive and Silver Oil: takes the target's whole armor / magic resistance (never below zero) while the effect lasts, and
gives back exactly what it took.}

String Property Stat Auto               ; "DamageResist" or "MagicResist"

Actor target
Float cut = 0.0
Bool done = False

Event OnEffectStart(Actor akTarget, Actor akCaster)
	target = akTarget
	; a second vial replaces the first one's effect: let that one give its share back before measuring
	Utility.Wait(0.3)
	If done || target.IsDead()
		Return
	EndIf
	Float now = target.GetActorValue(Stat)
	If done || now <= 0.0
		Return
	EndIf
	cut = now
	target.ModActorValue(Stat, -cut)
	Debug.Trace("[ZP Oils] " + target.GetLeveledActorBase().GetName() + ": " + Stat + " " + now + " -> " + target.GetActorValue(Stat))
EndEvent

Event OnEffectFinish(Actor akTarget, Actor akCaster)
	done = True
	If cut > 0.0
		Float back = cut
		cut = 0.0
		akTarget.ModActorValue(Stat, back)
	EndIf
EndEvent
