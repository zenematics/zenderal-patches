Scriptname ZEN_PO_OilRampSC extends ActiveMagicEffect
{Poison Oil ramps up: every Interval seconds another layer of the same poison is added, each lasting to the common end.}

Spell[] Property Layers Auto
Float Property Interval = 3.0 Auto

Actor target
Actor caster
Int next = 0

Event OnEffectStart(Actor akTarget, Actor akCaster)
	target = akTarget
	caster = akCaster
	RegisterForSingleUpdate(Interval)
EndEvent

Event OnUpdate()
	If next >= Layers.Length || target.IsDead()
		Return
	EndIf
	Layers[next].Cast(caster, target)
	next += 1
	If next < Layers.Length
		RegisterForSingleUpdate(Interval)
	EndIf
EndEvent
