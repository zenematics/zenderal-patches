Scriptname ZP_ShadowCloneAbilityEffect extends ActiveMagicEffect
{Prophecy Shadow - a Shadow Clone's own ability (ActorEffect on ZP_Prophecy_ShadowClone_Shadow, round 3, 2026-12-26:
"have the clones linger, if they get destroyed by enemies who are aggroed on them, they refund Darkness back to the
player"). Wears the Shadowform silhouette shader for its life; LifeSeconds after it rose it fades (no refund); killed
by anyone but the player, it sends the mod event ZP_DarknessAdd (Darkness DLL 1.7.0) for DeathRefund Darkness. The
corpse goes 3 s after death. No inventory call on the dying actor (the Legion's UnequipAll crash).}

EffectShader Property Mist Auto          ; TVR_Walk_FXS_Shadowform
Explosion Property Smoke Auto            ; FXDragonPriestSmallExplosion: the puff of black smoke it leaves in
FormList Property CloneList Auto      ; the living shadows
Float Property LifeSeconds = 20.0 Auto
Float Property DeathRefund = 2.0 Auto

Actor me
Bool done = False

Event OnEffectStart(Actor akTarget, Actor akCaster)
	me = akTarget
	If !me || me.IsDead()
		Return
	EndIf
	RegisterForSingleUpdate(LifeSeconds)
	; 01:30 (curator: "just a dude in the armor now, no shadowy veil"): the ability starts before the actor has its 3D,
	; and an effect shader played then attaches to nothing - wait for the 3D (up to 3 s), then shroud it
	Int tries = 0
	While !me.Is3DLoaded() && tries < 30
		Utility.Wait(0.1)
		tries += 1
	EndWhile
	If Mist && !done
		Mist.Play(me, LifeSeconds + 3.0)
		Debug.Trace("[ZP Shadow Clone] shroud on (3D after " + tries + " tenths)")
	EndIf
EndEvent

Event OnUpdate()
	If done || !me || me.IsDead() || me.IsDisabled()
		Return
	EndIf
	done = True
	Debug.Trace("[ZP Shadow Clone] a shadow fades at its time")
	If CloneList
		CloneList.RemoveAddedForm(me)
	EndIf
	Puff()
	me.Disable(True)
	me.Delete()
EndEvent

Event OnDying(Actor akKiller)
	If done
		Return
	EndIf
	done = True
	If CloneList
		CloneList.RemoveAddedForm(me)
	EndIf
	Actor player = Game.GetPlayer()
	If akKiller != player && akKiller != me
		Int h = ModEvent.Create("ZP_DarknessAdd")
		If h
			ModEvent.PushFloat(h, DeathRefund)
			ModEvent.Send(h)
		EndIf
		Debug.Trace("[ZP Shadow Clone] a shadow destroyed by " + akKiller + ": " + DeathRefund + " Darkness back")
	Else
		Debug.Trace("[ZP Shadow Clone] a shadow died by the player's or its own hand: no refund")
	EndIf
	Puff()
	Utility.Wait(3.0)
	If !me.IsDisabled()
		me.Disable(True)
	EndIf
	me.Delete()
EndEvent

; gone in a puff of black smoke (curator 01:40): the burst at the body, the shroud off, the body faded out
Function Puff()
	If Smoke
		me.PlaceAtMe(Smoke)
	EndIf
	If Mist
		Mist.Stop(me)
	EndIf
	me.SetAlpha(0.0, True)
EndFunction
