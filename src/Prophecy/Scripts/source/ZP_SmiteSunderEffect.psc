Scriptname ZP_SmiteSunderEffect extends ActiveMagicEffect
{Prophecy - Smite's sunder (curator 2026-12-08): an enemy struck by the pillar or a beam loses half its armor and 25
points of magic resistance for the effect's duration. One effect on the pillar's spell, one on the beams' (a magic
effect's delivery must match its spell's); Other is the partner, so a target under both is cut once.}

MagicEffect Property Other Auto
Float Cut = 0.0

Event OnEffectStart(Actor akTarget, Actor akCaster)
	If akTarget && !(Other && akTarget.HasMagicEffect(Other))
		Cut = akTarget.GetActorValue("DamageResist") * 0.5
		If Cut < 0.0
			Cut = 0.0
		EndIf
		akTarget.ModActorValue("DamageResist", -Cut)
		akTarget.ModActorValue("MagicResist", -25.0)
	EndIf
EndEvent

Event OnEffectFinish(Actor akTarget, Actor akCaster)
	If akTarget && (Cut > 0.0)
		akTarget.ModActorValue("DamageResist", Cut)
		akTarget.ModActorValue("MagicResist", 25.0)
		Cut = 0.0
	EndIf
EndEvent
