Scriptname ZP_SurroundedEffect extends ActiveMagicEffect
{Prophecy Glory - Surrounded (ability, perk 0x93A). Since 2026-11-20 (curator: "regen the stamina immediately instead of
when the regen decay is ready") the Stamina is paid by ZenProphecyRage.dll 1.15.1's main-thread tick (perk + in combat +
MinEnemies living hostiles within Radius, 2/s restored into the damage pool every 250 ms); this script only logs
[ZP Surrounded] when the ability starts and ends, so a Papyrus log shows whether the talent granted it. The properties
stay for saves that hold the older script, which paid once a second from OnUpdate.}

Float Property Radius = 400.0 Auto
Int Property MinEnemies = 3 Auto
Float Property StaminaPerSecond = 2.0 Auto

Int Property kActorCharacter = 62 AutoReadOnly

Event OnEffectStart(Actor akTarget, Actor akCaster)
	Debug.Trace("[ZP Surrounded] ability on " + akTarget + " (the Rage DLL pays " + StaminaPerSecond + " Stamina/s at " + MinEnemies + "+ enemies within " + Radius + ")")
EndEvent

Event OnEffectFinish(Actor akTarget, Actor akCaster)
	Debug.Trace("[ZP Surrounded] ability ended on " + akTarget)
EndEvent

Event OnUpdate()
	; an older save's pending update: nothing to do, the DLL pays
EndEvent
