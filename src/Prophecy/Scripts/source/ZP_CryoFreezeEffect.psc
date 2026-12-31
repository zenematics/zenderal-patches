Scriptname ZP_CryoFreezeEffect extends ActiveMagicEffect
{Prophecy Artificer - the Cryo Grenade's freeze, on the target (curator 2026-12-11: "Freezing weaker enemies and
shattering them if hit while frozen"). Ice Shot's freeze (ZP_IceShotFreezeEffect) with the bow rule dropped: SureAI's
own freeze (_00E_FrozenMEScript: AI off, Paralysis 1) with Enderal's frozen look and Arctic Wind's freeze sound, on
enemies no higher level than the player, never a boss (ActorTypeBoss, added 2026-12-26: 67 of Enderal's 91 bosses are not
flagged unique) and never a unique actor; the others only take the spell's frost
damage. While frozen, ANY hit by the player (after ArmDelay) shatters the target: SureAI's ShatterEnemy, copied, with
only its frost burst. Essential actors freeze but never shatter.}

Keyword Property MagicNoFreeze Auto
Keyword Property ActorTypeBoss Auto           ; 090CA9
Keyword Property ActorTypeNPC Auto
Race Property DraugrRace Auto
EffectShader Property IceShader Auto          ; FrostIceFormFXShader02 0DC20E - _00E_Frozen_ME's look
Sound Property FreezeSound Auto               ; _00E_A1_ArcticWindFreezeM
Explosion Property ShatterExplosion Auto      ; _00E_FrostShatteringExplosion
Explosion Property ShatterExplosion02 Auto    ; _00E_FrostShatteringExplosion02
Explosion Property IceGoreExplosion Auto      ; _00E_FS_MAGIceGoreExplosion
Activator Property ShatteredPile Auto         ; _00E_ShatteredEnemyPile
Sound Property ImpactIce Auto                 ; WPNImpactBladeVsIce
Float Property ArmDelay = 0.5 Auto

Actor target
Actor player
Bool frozen
Bool armed

Event OnEffectStart(Actor akTarget, Actor akCaster)
	target = akTarget
	player = Game.GetPlayer()
	If target.IsDead() || target.HasKeyword(MagicNoFreeze) || target.IsPlayerTeammate()
		Return
	EndIf
	If target.GetLevel() > player.GetLevel() || target.HasKeyword(ActorTypeBoss) || target.GetLeveledActorBase().IsUnique()
		Debug.Trace("[ZP Cryo Grenade] " + target.GetLeveledActorBase().GetName() + " level " + target.GetLevel() + " is no lesser enemy (boss " + target.HasKeyword(ActorTypeBoss) + "): not frozen")
		Return
	EndIf
	frozen = True
	FreezeSound.Play(target)
	IceShader.Play(target)
	target.EnableAI(False)
	target.SetActorValue("Paralysis", 1.0)
	RegisterForSingleUpdate(ArmDelay)
EndEvent

Event OnUpdate()
	armed = frozen
EndEvent

Event OnHit(ObjectReference akAggressor, Form akSource, Projectile akProjectile, Bool abPowerAttack, Bool abSneakAttack, Bool abBashAttack, Bool abHitBlocked)
	If !armed || akAggressor != player || target.IsEssential()
		Return
	EndIf
	armed = False
	frozen = False
	Shatter()
EndEvent

Event OnEffectFinish(Actor akTarget, Actor akCaster)
	armed = False
	If frozen
		frozen = False
		Thaw()
	EndIf
EndEvent

Function Thaw()
	IceShader.Stop(target)
	target.SetActorValue("Paralysis", 0.0)
	target.EnableAI(True)
EndFunction

Function Shatter()
	; SureAI's _00E_FrozenMEScript.ShatterEnemy, as Ice Shot does it (only the frost burst: no debris)
	IceShader.Stop(target)
	target.SetActorValue("Paralysis", 0.0)
	target.EnableAI(True)
	target.Kill(player)
	Utility.Wait(0.1)
	target.PlaceAtMe(ShatterExplosion02)
	target.SetCriticalStage(target.CritStage_DisintegrateStart)
	target.SetAlpha(0.0, True)
	target.AttachAshPile(ShatteredPile)
	ImpactIce.Play(target)
	Game.ShakeCamera(afStrength = 0.3)
	Utility.Wait(0.5)
	target.SetCriticalStage(target.CritStage_DisintegrateEnd)
EndFunction
