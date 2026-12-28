Scriptname ZEN_PO_SpeedRefreshSC extends ActiveMagicEffect
{A SpeedMult change only takes effect once carry weight changes: nudge it when the effect starts and ends.}

Event OnEffectStart(Actor akTarget, Actor akCaster)
	akTarget.ModActorValue("CarryWeight", 0.01)
	akTarget.ModActorValue("CarryWeight", -0.01)
EndEvent

Event OnEffectFinish(Actor akTarget, Actor akCaster)
	akTarget.ModActorValue("CarryWeight", 0.01)
	akTarget.ModActorValue("CarryWeight", -0.01)
EndEvent
