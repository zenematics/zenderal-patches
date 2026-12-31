Scriptname ZP_EntangleEffect extends ActiveMagicEffect
{Prophecy Druidic - Entangle (2026-12-27, curator: "Have vines wrap around enemies, slowing them by 25% for 5 seconds"): the
talent's constant ability on the player. A weapon hit or harmful spell of the player's that lands on a living enemy casts one
of four vine spells on it (the same slow, the vines in four sizes: by the enemy's own bounds). An enemy already held is left
alone until its vines fall. PO3's OnWeaponHit / OnMagicHit report the hits, so no perk hit-spell slot is taken. A spell only
counts on an enemy already in combat, so cloaks and clouds do not give the player away.}

Spell Property VinesSmall Auto        ; rats, small animals
Spell Property VinesPerson Auto       ; people and the like
Spell Property VinesWide Auto         ; low and wide: wolves, bears, spiders
Spell Property VinesLarge Auto        ; trolls, giants
Keyword Property Entangled Auto       ; on all four slow effects

Actor player
Actor lastFoe                         ; a cheap way out for spells that hit many times a second
Float lastTime = -100.0

Event OnEffectStart(Actor akTarget, Actor akCaster)
	player = akTarget
	PO3_Events_AME.RegisterForWeaponHit(Self)
	PO3_Events_AME.RegisterForMagicHit(Self)
EndEvent

Event OnWeaponHit(ObjectReference akTarget, Form akSource, Projectile akProjectile, Int aiHitFlagMask)
	Entangle(akTarget as Actor, True)
EndEvent

Event OnMagicHit(ObjectReference akTarget, Form akSource, Projectile akProjectile)
	If akSource != VinesSmall && akSource != VinesPerson && akSource != VinesWide && akSource != VinesLarge
		Entangle(akTarget as Actor, False)
	EndIf
EndEvent

Function Entangle(Actor akFoe, Bool abWeapon)
	If !akFoe || akFoe == player || akFoe.IsDead()
		Return
	EndIf
	Float now = Utility.GetCurrentRealTime()
	If akFoe == lastFoe && now >= lastTime && now - lastTime < 1.0
		Return
	EndIf
	If !akFoe.IsHostileToActor(player) || akFoe.IsPlayerTeammate() || akFoe.IsGhost()
		Return
	EndIf
	If (!abWeapon && !akFoe.IsInCombat()) || akFoe.HasMagicEffectWithKeyword(Entangled)
		Return
	EndIf
	lastFoe = akFoe
	lastTime = now
	Float tall = akFoe.GetHeight()
	Float wide = akFoe.GetWidth()
	If akFoe.GetLength() > wide
		wide = akFoe.GetLength()
	EndIf
	Spell vines = VinesPerson
	If tall > 180.0
		vines = VinesLarge
	ElseIf tall > 0.0 && tall < 45.0 && wide < 60.0
		vines = VinesSmall
	ElseIf tall > 0.0 && tall < 95.0
		vines = VinesWide
	EndIf
	vines.RemoteCast(player, player, akFoe)
	Utility.Wait(0.25)
	Bool held = akFoe.HasMagicEffectWithKeyword(Entangled)
	If !held && !akFoe.IsDead()                      ; the remote cast did not take: apply it as a hit's spell
		player.DoCombatSpellApply(vines, akFoe)
	EndIf
	Debug.Trace("[ZP Entangle] " + akFoe.GetDisplayName() + " " + (tall as Int) + " tall, " + (wide as Int) + " wide: " + vines + ", held at once " + held)
EndFunction
