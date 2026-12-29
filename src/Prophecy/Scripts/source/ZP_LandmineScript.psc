Scriptname ZP_LandmineScript extends ObjectReference
{Prophecy Artificer - a landmine (curator 2026-12-11): placed where the thrown mine lands (the throw explosion's
PlacedObject, the Starling dummy's chain as the Utility Droid uses it). It arms after ArmSeconds and then looks every
Poll seconds for a living enemy of the player within TriggerRadius (PO3 FindAllReferencesOfFormType, as Seismic
Stomp). Set off, it places Blast (Explosive Tripwire's fireball blast, 40 damage, no screen flash) and, on every
enemy within BlastRadius, casts Bleed (Seismic Stomp's target-delivered copy of Bleeding Shot's bleed) and, if the
enemy is no higher level than the player and not unique, knocks it off its feet (PushActorAway from the mine). An
arrow or a swing on the mine sets it off too. MaxMines at once: a new mine retires the oldest (MineList ring).
Sunder (2026-12-26): a Magic Resistance strip (-50 for 120 s) cast on everyone the blast catches, beside the bleed.
BlastDamage (2026-12-26, curator: "its damage needs scaling up"): on top of the blast's 40, DamagePerLevel for each of the
player's levels, cast by the player on everyone caught (its magnitude set here, SKSE SetNthEffectMagnitude).}

Explosion Property Blast Auto
Spell Property Bleed Auto
Spell Property Sunder Auto
Spell Property BlastDamage Auto
Float Property DamagePerLevel = 6.0 Auto
FormList Property MineList Auto
Float Property TriggerRadius = 192.0 Auto
Float Property BlastRadius = 300.0 Auto
Float Property ArmSeconds = 1.0 Auto
Float Property KnockForce = 4.0 Auto
Float Property Poll = 0.4 Auto
Int Property MaxMines = 3 Auto
Int Property kActorCharacter = 62 AutoReadOnly

Bool armed = False
Bool done = False

Event OnInit()
	If MineList
		While MineList.GetSize() >= MaxMines
			ObjectReference old = MineList.GetAt(0) as ObjectReference
			MineList.RemoveAddedForm(old)
			ZP_LandmineScript oldMine = old as ZP_LandmineScript
			If oldMine
				oldMine.Retire()
			ElseIf old
				old.Disable()
				old.Delete()
			EndIf
		EndWhile
		MineList.AddForm(self)
	EndIf
	RegisterForSingleUpdate(ArmSeconds)
EndEvent

Event OnUpdate()
	If done
		Return
	EndIf
	armed = True
	Actor foe = NearestFoe(TriggerRadius)
	If foe
		Detonate()
	Else
		RegisterForSingleUpdate(Poll)
	EndIf
EndEvent

Event OnHit(ObjectReference akAggressor, Form akSource, Projectile akProjectile, Bool abPowerAttack, Bool abSneakAttack, Bool abBashAttack, Bool abHitBlocked)
	If armed && !done
		Detonate()
	EndIf
EndEvent

Bool Function IsFoe(Actor a, Actor player)
	Return a && a != player && !a.IsDead() && !a.IsPlayerTeammate() && a.IsHostileToActor(player)
EndFunction

Actor Function NearestFoe(Float afRadius)
	Actor player = Game.GetPlayer()
	ObjectReference[] near = PO3_SKSEFunctions.FindAllReferencesOfFormType(self, kActorCharacter, afRadius)
	Actor best = None
	Float bestD = afRadius + 1.0
	Int i = 0
	While near && i < near.Length
		Actor a = near[i] as Actor
		If IsFoe(a, player)
			Float d = a.GetDistance(self)
			If d < bestD
				bestD = d
				best = a
			EndIf
		EndIf
		i += 1
	EndWhile
	Return best
EndFunction

Function Detonate()
	done = True
	UnregisterForUpdate()
	Actor player = Game.GetPlayer()
	PlaceAtMe(Blast)
	ObjectReference[] near = PO3_SKSEFunctions.FindAllReferencesOfFormType(self, kActorCharacter, BlastRadius)
	Int level = player.GetLevel()
	Float damage = DamagePerLevel * level
	If BlastDamage
		BlastDamage.SetNthEffectMagnitude(0, damage)
	EndIf
	Int hit = 0
	Int down = 0
	Int i = 0
	While near && i < near.Length
		Actor a = near[i] as Actor
		If IsFoe(a, player)
			Bleed.Cast(player, a)
			If Sunder
				Sunder.Cast(player, a)
			EndIf
			Float before = a.GetActorValue("Health")
			If BlastDamage
				BlastDamage.Cast(player, a)
			EndIf
			Debug.Trace("[ZP Landmine] " + a.GetLeveledActorBase().GetName() + " level " + a.GetLevel() + ": Health " + before + " -> " + a.GetActorValue("Health") + ", damage " + damage)
			hit += 1
			If a.GetLevel() <= level && !a.GetLeveledActorBase().IsUnique()
				PushActorAway(a, KnockForce)
				down += 1
			EndIf
		EndIf
		i += 1
	EndWhile
	Debug.Trace("[ZP Landmine] set off: " + hit + " bleeding, " + down + " knocked down")
	Retire()
EndFunction

Function Retire()
	done = True
	UnregisterForUpdate()
	If MineList
		MineList.RemoveAddedForm(self)
	EndIf
	Disable()
	Delete()
EndFunction
