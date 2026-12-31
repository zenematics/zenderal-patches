Scriptname ZEN_PO_OilFreezeSC extends ActiveMagicEffect
{Ice Oil on a lesser enemy: frozen solid for the effect's length (the Cryo Grenade's freeze without the shatter).}

Keyword Property MagicNoFreeze Auto     ; 0EEE66
EffectShader Property IceShader Auto    ; 0DC20E
Sound Property FreezeSound Auto         ; 10A6A0

Bool frozen = False

Event OnEffectStart(Actor akTarget, Actor akCaster)
	If akTarget.IsDead() || akTarget.HasKeyword(MagicNoFreeze) || akTarget.GetActorValue("Paralysis") > 0.0
		Return
	EndIf
	frozen = True
	FreezeSound.Play(akTarget)
	IceShader.Play(akTarget)
	akTarget.EnableAI(False)
	akTarget.SetActorValue("Paralysis", 1.0)
EndEvent

Event OnEffectFinish(Actor akTarget, Actor akCaster)
	If frozen
		frozen = False
		IceShader.Stop(akTarget)
		akTarget.SetActorValue("Paralysis", 0.0)
		akTarget.EnableAI(True)
	EndIf
EndEvent
