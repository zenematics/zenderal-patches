Scriptname ZP_TwisterGustEffect extends ActiveMagicEffect
{Prophecy Druidic - a Twister gust on the actor it passes through: thrown back from the caster (PushActorAway ragdolls
it away from the player, who stands where the cone opens). Bosses (ActorTypeBoss) only take the damage, the gust spell's
other effect. NoRecast on the effect keeps one gust from throwing the same actor twice while it lasts.}

Keyword Property BossKeyword Auto
Float Property Force = 3.0 Auto

Event OnEffectStart(Actor akTarget, Actor akCaster)
	If !akTarget || akTarget == akCaster || akTarget.IsDead() || akTarget.HasKeyword(BossKeyword)
		Return
	EndIf
	akCaster.PushActorAway(akTarget, Force)
EndEvent
