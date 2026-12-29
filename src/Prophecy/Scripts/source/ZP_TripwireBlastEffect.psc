Scriptname ZP_TripwireBlastEffect extends ActiveMagicEffect
{Prophecy Tripwire: when an enemy snaps the wire, a fireball explosion goes off at their feet. Rides on Ordinator's
Tripwire Snap spell (remote-cast by the wire on whoever trips it), so Ordinator's own script is untouched. The effect's
condition limits it to actors hostile to the player; the timestamp keeps one snap from setting off several blasts when
it catches more than one actor.
BlastDamage (curator 2026-12-26: "Scale both"): on top of the explosion's 40, DamagePerLevel for each of the player's levels
on every enemy within Radius, as the landmine (its spell; the magnitude set here, SKSE SetNthEffectMagnitude).}

Explosion Property Blast Auto
GlobalVariable Property LastBlast Auto
Spell Property BlastDamage Auto
Float Property DamagePerLevel = 6.0 Auto
Float Property Radius = 300.0 Auto
Int Property kActorCharacter = 62 AutoReadOnly

Event OnEffectStart(Actor akTarget, Actor akCaster)
	Float now = Utility.GetCurrentRealTime()
	If now - LastBlast.GetValue() > 0.5 || now < LastBlast.GetValue()
		LastBlast.SetValue(now)
		akTarget.PlaceAtMe(Blast)
		Spell damageSpell = BlastDamage		; a local: this instant effect may be gone before the loop is over
		If damageSpell
			Actor player = Game.GetPlayer()
			Float damage = DamagePerLevel * player.GetLevel()
			damageSpell.SetNthEffectMagnitude(0, damage)
			ObjectReference[] near = PO3_SKSEFunctions.FindAllReferencesOfFormType(akTarget, kActorCharacter, Radius)
			Int i = 0
			While near && i < near.Length
				Actor a = near[i] as Actor
				If a && a != player && !a.IsDead() && !a.IsPlayerTeammate() && a.IsHostileToActor(player)
					Float before = a.GetActorValue("Health")
					damageSpell.Cast(player, a)
					Debug.Trace("[ZP Tripwire] " + a.GetLeveledActorBase().GetName() + " level " + a.GetLevel() + ": Health " + before + " -> " + a.GetActorValue("Health") + ", damage " + damage)
				EndIf
				i += 1
			EndWhile
		EndIf
	EndIf
EndEvent
