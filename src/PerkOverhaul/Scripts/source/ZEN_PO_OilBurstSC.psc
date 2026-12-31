Scriptname ZEN_PO_OilBurstSC extends ObjectReference
{Where a Concoction's vial breaks: its explosion places this. Glass shards, then the oil's spell on every living enemy of
the player within Radius, blamed on the player, its damage set from the player's Alchemy. Log: [ZP Oils].}

String Property Label Auto
Spell Property Main Auto                ; every enemy
Spell Property Lesser Auto              ; also on lesser enemies: no higher level than the player, no boss, not unique
Spell[] Property Ramp Auto              ; Poison: the later layers, cast by ZEN_PO_OilRampSC; their damage is set here
Float Property DamageBase = 0.0 Auto    ; 0 = the oil deals no damage
Float Property DamagePerSkill = 0.0 Auto
Bool Property UndeadOnly = False Auto
Float Property Radius = 250.0 Auto
Explosion Property Shards Auto          ; 147206 _00E_BottleExplosionNoSound
Keyword Property ActorTypeBoss Auto     ; 090CA9
Keyword Property ActorTypeUndead Auto   ; 013796
Keyword Property ActorTypeGhost Auto    ; 0D205E
Int Property kActorCharacter = 62 AutoReadOnly

Event OnInit()
	Actor player = Game.GetPlayer()
	If Shards
		PlaceAtMe(Shards)
	EndIf
	Float dmg = 0.0
	If DamageBase > 0.0
		dmg = DamageBase + DamagePerSkill * player.GetActorValue("Alchemy")
		Main.SetNthEffectMagnitude(0, dmg)
		If Ramp
			Int r = 0
			While r < Ramp.Length
				Ramp[r].SetNthEffectMagnitude(0, dmg)
				r += 1
			EndWhile
		EndIf
	EndIf
	ObjectReference[] near = PO3_SKSEFunctions.FindAllReferencesOfFormType(self, kActorCharacter, Radius)
	Int n = 0
	Int i = 0
	While near && i < near.Length
		Actor a = near[i] as Actor
		If a && a != player && !a.IsDead() && !a.IsPlayerTeammate() && a.IsHostileToActor(player)
			If !UndeadOnly || a.HasKeyword(ActorTypeUndead) || a.HasKeyword(ActorTypeGhost)
				Main.Cast(player, a)
				Bool weak = a.GetLevel() <= player.GetLevel() && !a.HasKeyword(ActorTypeBoss) && !a.GetLeveledActorBase().IsUnique()
				If Lesser && weak
					Lesser.Cast(player, a)
				EndIf
				Debug.Trace("[ZP Oils] " + Label + ": " + a.GetLeveledActorBase().GetName() + " level " + a.GetLevel() + ", lesser " + weak + ", damage a second " + dmg)
				n += 1
			EndIf
		EndIf
		i += 1
	EndWhile
	Debug.Trace("[ZP Oils] " + Label + " burst: " + n + " enemies")
	Disable()
	Delete()
EndEvent
