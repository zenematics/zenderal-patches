Scriptname ZEN_TR_PoolPenaltyEffect extends ActiveMagicEffect
{Zenderal Traits - a trait's percentage cut to a maximum pool (curator 2026-10-25: the cut should apply to every
increase, not once). Every second it compares the cut in force with Fraction of the pool's maximum counted without the
cut itself, so level-ups, gear, potions and buffs are all cut too. GetActorValueMax is the maximum with every buff and
debuff, so the uncut maximum is that plus the cut in force.
Only the DIFFERENCE is applied, in one ModActorValue (curator 2027-01-01: the HUD number flickered between the cut and
the uncut maximum). The cut used to be the ability Penalty, removed and re-added with a new magnitude; RemoveSpell is
queued and AddSpell is not, so each change showed the uncut maximum for some frames. ModActorValue moves the current
value with the maximum, so a change never heals. Penalty is only taken off saves that still have it.}

Spell Property Penalty Auto
String Property PoolName = "Health" Auto
Float Property Fraction = 0.15 Auto

Actor target
Float applied
Bool finished
Bool moved ; the cut in force is ours (ModActorValue), not the old ability's

Event OnEffectStart(Actor akTarget, Actor akCaster)
	target = akTarget
	Refresh()
	If !finished
		RegisterForSingleUpdate(1.0)
	EndIf
EndEvent

Event OnUpdate()
	If finished || !target
		Return
	EndIf
	Refresh()
	If !finished
		RegisterForSingleUpdate(1.0)
	EndIf
EndEvent

Event OnEffectFinish(Actor akTarget, Actor akCaster)
	finished = True
	Float back = applied
	applied = 0.0
	If moved && back != 0.0
		akTarget.ModActorValue(PoolName, back)
	EndIf
	akTarget.RemoveSpell(Penalty)
EndEvent

Function Refresh()
	If !moved
		If target.HasSpell(Penalty)
			target.RemoveSpell(Penalty)
			Utility.Wait(0.5)
		EndIf
		If finished
			Return
		EndIf
		If !moved
			applied = 0.0
			moved = True
		EndIf
	EndIf

	Float most = target.GetActorValueMax(PoolName)
	Float current = target.GetActorValue(PoolName)
	; No calls from here to ModActorValue, so OnEffectFinish can't run in between and leave a cut behind.
	; A Myrad flight adds 1,000,000 Health and takes it off with ForceActorValue: leave the cut alone meanwhile.
	If finished || most > 50000.0
		Return
	EndIf
	Float want = ((most + applied) * Fraction + 0.5) as Int
	Float more = want - applied
	; a deeper cut waits while it would take all that is left (it would kill)
	If (more < 1.0 && more > -1.0) || more >= current
		Return
	EndIf
	applied = want
	target.ModActorValue(PoolName, -more)
EndFunction
