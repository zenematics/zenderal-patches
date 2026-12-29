Scriptname ZP_FullMoonEffect extends ActiveMagicEffect
{Prophecy Druidic - Full Moon, the capstone (2026-12-26; a shout talent with its own cooldown, Legion of the Damned's
pattern, no Arcane Fever). Howls and places Count werewolves (Werewolf) in an arc in front of the player with Enderal's
summon portal art: placed actors, not summons, so they do not count against the summon limit - in the player's faction,
teammates, following on SureAI's _DefaultFollowPlayer. Each has BaseHealth + HealthPerLevel per player level. Their own
ability (ZP_LegionSkeletonEffect on PackList) ends them when their time is up or when they die. A new pack replaces the
old one. Refused while CooldownEffect is on the player; casts CooldownSpell when it fires. Needs powerofthree's
Papyrus Extender (MoveToNearestNavmeshLocation).}

ActorBase Property Werewolf Auto
Int Property Count = 3 Auto
FormList Property PackList Auto
VisualEffect Property SummonArt Auto      ; DA07SummonTargetFX: the summon portal art as a VFX
Sound Property Howl Auto                  ; The Hunt's wolf howl marker
Float Property BaseHealth = 200.0 Auto
Float Property HealthPerLevel = 10.0 Auto
Float Property SpawnDistance = 160.0 Auto
Spell Property CooldownSpell Auto         ; the talent's own cooldown: the shout's recovery is shared, so each talent
MagicEffect Property CooldownEffect Auto  ; runs its own timer - refused while this effect is on the caster
String Property NotReady = "That talent is not ready yet." Auto

Event OnEffectStart(Actor akTarget, Actor akCaster)
	Actor player = akCaster
	If !player || !Werewolf
		Return
	EndIf
	If CooldownEffect && player.HasMagicEffect(CooldownEffect)
		Debug.Notification(NotReady)
		Return
	EndIf
	If CooldownSpell
		CooldownSpell.Cast(player, player)
	EndIf
	; the old pack leaves (its werewolves leave the list as they die)
	Int i = PackList.GetSize()
	While i > 0
		i -= 1
		Actor old = PackList.GetAt(i) as Actor
		If old && !old.IsDead()
			old.Kill(old)
		EndIf
	EndWhile
	PackList.Revert()
	Float health = BaseHealth + HealthPerLevel * player.GetLevel()
	Float a = player.GetAngleZ()
	If Howl
		Howl.Play(player)
	EndIf
	Float step = 40.0
	Float first = a - step * (Count - 1) / 2.0
	i = 0
	While i < Count
		Float ang = first + step * i
		Actor s = player.PlaceActorAtMe(Werewolf)
		If s
			s.MoveTo(player, SpawnDistance * Math.Sin(ang), SpawnDistance * Math.Cos(ang), 0.0, False)
			PO3_SKSEFunctions.MoveToNearestNavmeshLocation(s)
			s.SetAngle(0.0, 0.0, a)
			s.SetActorValue("Health", health)
			s.RestoreActorValue("Health", 100000.0)
			s.SetPlayerTeammate(true)
			SummonArt.Play(s, 2.0)
			PackList.AddForm(s)
		EndIf
		i += 1
	EndWhile
	Debug.Trace("[ZP Full Moon] " + Count + " werewolves at Health " + health)
EndEvent
