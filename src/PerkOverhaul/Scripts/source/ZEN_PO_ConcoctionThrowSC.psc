Scriptname ZEN_PO_ConcoctionThrowSC extends ActiveMagicEffect
{The lesser power Throw Concoction: hands over to the quest, since this instant effect may be gone before the throw is over.}

ZEN_PO_ConcoctionsSC Property Owner Auto

Event OnEffectStart(Actor akTarget, Actor akCaster)
	Owner.Use()
EndEvent
