Scriptname TVR_Pull_Script extends ActiveMagicEffect
{Triumvirate's Pull Through Shadows, Zenderal fork: teleports the target in front of the caster.}

; Triumvirate's original slid the target there with TranslateTo at 20000 units/s. An actor's own movement
; and physics fight a translation: it was dropped, crept along with the body stretched, or finished seconds
; later (player report 2026-11-29). Same three properties as Triumvirate's .pex; lines marked ; ZP.

Float Property TVR_Speed Auto
Float Property TVR_DistanceInFront Auto
Sound Property TVR_Hit Auto

Event OnEffectStart(Actor akTarget, Actor akCaster)
	If !akTarget || !akCaster || akTarget == akCaster                                   ; ZP
		Return                                                                          ; ZP
	EndIf                                                                               ; ZP
	Float casterAngle = akCaster.GetAngleZ()
	Float offX = Math.Sin(casterAngle) * TVR_DistanceInFront                            ; ZP
	Float offY = Math.Cos(casterAngle) * TVR_DistanceInFront                            ; ZP
	Float before = akTarget.GetDistance(akCaster)                                       ; ZP
	akTarget.StopTranslation()                                                          ; ZP
	akTarget.MoveTo(akCaster, offX, offY, 0.0, False)                                   ; ZP: was TranslateTo
	akTarget.SetAngle(0.0, 0.0, casterAngle + 180.0)                                    ; ZP: face the caster
	Debug.Trace("[ZP Pull] " + akTarget + " pulled from " + before as Int + " to " + akTarget.GetDistance(akCaster) as Int + " (caster " + akCaster + ")")   ; ZP
	TVR_Hit.Play(akTarget)
EndEvent
