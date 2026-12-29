Scriptname ZP_CryoSunderEffect extends ActiveMagicEffect
{Prophecy Artificer - the Cryo Grenade primes its targets (curator 2026-12-26: "it also should prime enemies by reducing
armor and lightning resistance"). Rides on ZP_Prophecy_CryoGrenade_Sunder, whose own value modifier takes the Shock
Resistance; this takes ArmorFraction of the target's armor for as long and gives back exactly what it took.}

Float Property ArmorFraction = 0.5 Auto

Actor target
Float cut = 0.0
Bool done = False

Event OnEffectStart(Actor akTarget, Actor akCaster)
	target = akTarget
	; a second grenade replaces the first one's effect: let that one give its armor back before measuring
	Utility.Wait(0.3)
	If done || target.IsDead()
		Return
	EndIf
	Float rating = target.GetActorValue("DamageResist")
	If done || rating <= 0.0
		Return
	EndIf
	cut = rating * ArmorFraction
	target.ModActorValue("DamageResist", -cut)
	Debug.Trace("[ZP Cryo Grenade] " + target.GetLeveledActorBase().GetName() + ": armor " + rating + " -> " + target.GetActorValue("DamageResist") + ", shock resistance " + target.GetActorValue("ElectricResist"))
EndEvent

Event OnEffectFinish(Actor akTarget, Actor akCaster)
	done = True
	If cut > 0.0
		Float back = cut
		cut = 0.0
		akTarget.ModActorValue("DamageResist", back)
	EndIf
EndEvent
