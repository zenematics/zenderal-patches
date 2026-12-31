Scriptname ZP_ShadowClonePlayerEffect extends ActiveMagicEffect
{Prophecy Shadow - Shadow Clone, the capstone's constant ability on the player (2026-12-27 01:00). The Darkness DLL (1.8.0)
knows the real Nightblade dash (full meter, power attack, Darkness spent) and whether the player was crouched; when the
player's weapon blow then lands on the dashed-to enemy within its window it sends the mod event ZP_ShadowCloneHit (sender =
the enemy, numArg 1 = the blow killed it). On it: a dead enemy returns Refund Darkness (ZP_DarknessAdd); else ONE faceless
shadow (ShadowBase: a 2.1 Half Arazealean in Triumvirate's Shadowform silhouette shader, the Set of the Veilwalker by file,
an iron dagger, Health 30) rises behind the enemy, swings, and the Strike spell hits it for the player's weapon damage x
DamageMult, blamed on the player (its own blows are nothing: ClonePerk); it then fights as the player's teammate until its
own ability (ZP_ShadowCloneAbilityEffect) fades it or an enemy kills it (refund there). Never more than Max living
(CloneList). Replaces ZP_ShadowCloneEffect, the proc's effect on the enemy: the proc is re-cast on every attack start and
each cast replaced the armed instance before the blow landed (the "inconsistent" spawns of the first night).}

ActorBase Property ShadowBase Auto       ; ZP_Prophecy_ShadowClone_Shadow
Weapon Property Dagger Auto              ; _01E_02_IronDagger
Spell Property Strike Auto               ; ZP_Prophecy_ShadowClone_Strike (TargetActor, its magnitude set here)
EffectShader Property Mist Auto          ; TVR_Walk_FXS_Shadowform
Explosion Property Smoke Auto            ; FXDragonPriestSmallExplosion: the puff of black smoke it appears in
VisualEffect Property Rift Auto          ; TVR_Rift_Art_Buff as a visual effect
Sound Property DashSound Auto            ; TVR_Shadow_Descriptor_Release
Perk Property ClonePerk Auto
FormList Property CloneList Auto         ; the living shadows (never more than Max at once)
Int Property Count = 1 Auto
Int Property Max = 3 Auto                ; living shadows at most
Float Property DamageMult = 1.0 Auto
Float Property UnarmedDamage = 15.0 Auto
Float Property Refund = 5.0 Auto
Float Property Health = 30.0 Auto
Float Property HealthPerLevel = 0.0 Auto
Float Property Beside = 110.0 Auto       ; the shadows rise this far from the enemy
String Property ArmorPlugin = "Zenderal - Prophecy Armor Sets.esp" Auto   ; the Set of the Veilwalker lives there

Actor player
Actor enemy
Bool busy = False

Event OnEffectStart(Actor akTarget, Actor akCaster)
	player = Game.GetPlayer()
	RegisterForModEvent("ZP_ShadowCloneHit", "OnShadowCloneHit")
	Debug.Trace("[ZP Shadow Clone] listening for the blow")
EndEvent

Event OnShadowCloneHit(String eventName, String strArg, Float numArg, Form sender)
	Actor hit = sender as Actor
	If !hit || !ShadowBase || !Strike
		Debug.Trace("[ZP Shadow Clone] hit event without an enemy or properties")
		Return
	EndIf
	If busy
		Debug.Trace("[ZP Shadow Clone] a shadow is still rising: this blow passes")
		Return
	EndIf
	busy = True
	enemy = hit
	Utility.Wait(0.1)
	If numArg >= 1.0 || enemy.IsDead()      ; the blade killed it: no shadow, the Darkness back
		Debug.Trace("[ZP Shadow Clone] the blade killed " + enemy.GetDisplayName() + ": " + Refund + " Darkness back")
		Replenish()
	Else
		Rise()
	EndIf
	busy = False
EndEvent

Function Rise()
	Int living = Living()
	If living >= Max
		Debug.Trace("[ZP Shadow Clone] " + living + " shadows already stand: no new one")
		Return
	EndIf
	Actor[] clones = new Actor[3]
	Int made = 0
	Float ta = enemy.GetAngleZ()
	Int i = 0
	While i < Count && i < clones.Length && living + made < Max
		Actor c = enemy.PlaceActorAtMe(ShadowBase)
		If c
			c.BlockActivation(True)
			c.SetActorValue("Health", Health + HealthPerLevel * player.GetLevel())
			c.SetPlayerTeammate(True, False)
			c.SetAlpha(0.0, False)
			; 110 units from the enemy: the first behind it, the next ones behind-left / behind-right
			Float side = ta + 180.0
			Int slot = living + made
			If slot == 1
				side = ta + 140.0
			ElseIf slot == 2
				side = ta - 140.0
			EndIf
			c.MoveTo(enemy, Math.Sin(side) * Beside, Math.Cos(side) * Beside, 0.0, False)
			c.SetAngle(0.0, 0.0, enemy.GetAngleZ() + 180.0 - (side - ta))
			If ClonePerk
				c.AddPerk(ClonePerk)
			EndIf
			DressVeilwalker(c)
			If Dagger
				If c.GetItemCount(Dagger) == 0
					c.AddItem(Dagger, 1, True)
				EndIf
				c.EquipItem(Dagger, True, True)
			EndIf
			c.SetDontMove(True)
			c.SetAlpha(1.0, False)
			; the shroud here too, once the 3D is there (the ability's own play can come before it)
			Int tries = 0
			While !c.Is3DLoaded() && tries < 10
				Utility.Wait(0.1)
				tries += 1
			EndWhile
			If Mist
				Mist.Play(c, 25.0)
			EndIf
			If Smoke
				c.PlaceAtMe(Smoke)
			EndIf
			If Rift
				Rift.Play(c, 1.0)
			EndIf
			c.DrawWeapon()
			If CloneList
				CloneList.AddForm(c)
			EndIf
			clones[i] = c
			made += 1
		EndIf
		i += 1
	EndWhile
	Debug.Trace("[ZP Shadow Clone] " + made + " shadows beside " + enemy.GetDisplayName())
	If made == 0
		Return
	EndIf
	Float dmg = StrikeDamage(player)
	; the swings, then the strikes together
	i = 0
	While i < made
		Actor c = clones[i]
		If c
			c.SetLookAt(enemy, False)
			Debug.SendAnimationEvent(c, "attackPowerStartInPlace")
			If DashSound
				DashSound.Play(c)
			EndIf
		EndIf
		i += 1
	EndWhile
	Utility.Wait(0.3)
	If !enemy.IsDead()
		Strike.SetNthEffectMagnitude(0, dmg)
		i = 0
		While i < made
			Actor c = clones[i]
			If c
				Strike.RemoteCast(c, player, enemy)
			EndIf
			i += 1
		EndWhile
		Debug.Trace("[ZP Shadow Clone] " + made + " strikes of " + dmg + " on " + enemy.GetDisplayName())
	EndIf
	; the shadows stay and fight (their own ability fades them and refunds a kill)
	i = 0
	While i < made
		Actor c = clones[i]
		If c
			c.SetDontMove(False)
			If !enemy.IsDead()
				c.StartCombat(enemy)
			EndIf
		EndIf
		i += 1
	EndWhile
EndFunction

; the shadows still standing (CloneList minus the dead and the gone, which are dropped)
Int Function Living()
	If !CloneList
		Return 0
	EndIf
	Int alive = 0
	Int n = CloneList.GetSize()
	While n > 0
		n -= 1
		Actor old = CloneList.GetAt(n) as Actor
		If old && !old.IsDisabled() && !old.IsDead()
			alive += 1
		Else
			CloneList.RemoveAddedForm(CloneList.GetAt(n))
		EndIf
	EndWhile
	Return alive
EndFunction

; the Set of the Veilwalker (ZPS_Veilwalker_* 0x990-0x997 of Prophecy Armor Sets): hood, leathers, gloves, boots, mantle,
; belt, scabbard, knife sheath; a missing plugin leaves the shadow bare
Function DressVeilwalker(Actor c)
	Int id = 0x990
	While id <= 0x997
		Armor a = Game.GetFormFromFile(id, ArmorPlugin) as Armor
		If a
			c.AddItem(a, 1, True)
			c.EquipItem(a, True, True)
		EndIf
		id += 1
	EndWhile
EndFunction

; the player's weapon damage x DamageMult; fists UnarmedDamage x DamageMult
Float Function StrikeDamage(Actor p)
	Weapon w = p.GetEquippedWeapon(False)
	If !w
		w = p.GetEquippedWeapon(True)
	EndIf
	Float base = UnarmedDamage
	If w
		base = w.GetBaseDamage() as Float
	EndIf
	Return base * DamageMult
EndFunction

Function Replenish()
	Int h = ModEvent.Create("ZP_DarknessAdd")
	If h
		ModEvent.PushFloat(h, Refund)
		ModEvent.Send(h)
	EndIf
EndFunction
