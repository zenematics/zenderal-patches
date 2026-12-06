Scriptname ZMP_HealingAuraScript extends ActiveMagicEffect
{EGO's Healing Aura: restores magnitude / 100 percent of max Health a second, out of combat. See arch-docs/patches/MagicPatches.md.}

Actor Target

Event OnEffectStart(Actor akTarget, Actor akCaster)
	Target = akTarget
	RegisterForSingleUpdate(1.0)
EndEvent

Event OnUpdate()
	If !Target || Target.IsDead()
		Return
	EndIf
	If !Target.IsInCombat()
		Float maxHealth = Target.GetActorValueMax("Health")
		Float missing = maxHealth - Target.GetActorValue("Health")
		If missing > 0.0
			Float amount = maxHealth * GetMagnitude() / 10000.0
			If amount > missing
				amount = missing
			EndIf
			Target.RestoreActorValue("Health", amount)
		EndIf
	EndIf
	RegisterForSingleUpdate(1.0)
EndEvent
