Scriptname ZP_SecondWindEffect extends ActiveMagicEffect
{Prophecy Glory - Second Wind (ability): while the player is at or below HealthThreshold of their Health, every hit
they take restores Stamina. Combat frameworks report one weapon hit as several OnHit events (the weapon plus their hit
spells - arch-docs/patches/BrawlFixes.md), so hits closer together than 0.25 s count once. Logs [ZP Second Wind]
(2026-11-20, curator: "none of the Glory stamina regen talents work"): the effect's start and each hit it pays for.}

Float Property Stamina = 20.0 Auto
Float Property HealthThreshold = 0.5 Auto

Float lastHit

Event OnEffectStart(Actor akTarget, Actor akCaster)
	Debug.Trace("[ZP Second Wind] ability on " + akTarget + ": +" + Stamina + " Stamina per hit taken at or below " + (HealthThreshold * 100) + "% Health")
EndEvent

Event OnHit(ObjectReference akAggressor, Form akSource, Projectile akProjectile, Bool abPowerAttack, Bool abSneakAttack, Bool abBashAttack, Bool abHitBlocked)
	Actor me = GetTargetActor()
	If !akAggressor || akAggressor == me
		Return
	EndIf
	Float health = me.GetActorValuePercentage("Health")
	If health > HealthThreshold
		Return
	EndIf
	Float now = Utility.GetCurrentRealTime()
	If now - lastHit < 0.25 && now >= lastHit
		Return
	EndIf
	lastHit = now
	Float before = me.GetActorValue("Stamina")
	me.RestoreActorValue("Stamina", Stamina)
	Debug.Trace("[ZP Second Wind] hit by " + akAggressor + " at " + (health * 100) + "% Health: Stamina " + before + " -> " + me.GetActorValue("Stamina"))
EndEvent
