Scriptname ZP_GustStaggerEffect extends ActiveMagicEffect
{Prophecy Druidic - Gust (curator 2026-12-27: "channel streams of wind and rocks, dealing physical damage with a chance to
stagger every 5 seconds"). Rides on the Gust stream's target with NoRecast, so it lives as long as the stream is held on
that enemy: every Every seconds it rolls Chance percent and, on a hit, staggers the enemy (not a boss) with the game's own
stagger event at Magnitude. Ends with the stream.}

Keyword Property BossKeyword Auto
Float Property Every = 5.0 Auto
Float Property Chance = 50.0 Auto
Float Property Magnitude = 0.5 Auto

Bool Running = False

Event OnEffectStart(Actor akTarget, Actor akCaster)
	Running = True
	While Running
		Utility.Wait(Every)
		If Running && akTarget && !akTarget.IsDead() && !akTarget.HasKeyword(BossKeyword) && Utility.RandomFloat(0.0, 100.0) < Chance
			akTarget.SetAnimationVariableFloat("staggerMagnitude", Magnitude)
			Debug.SendAnimationEvent(akTarget, "staggerStart")
			Debug.Trace("[ZP Gust] staggers " + akTarget)
		EndIf
	EndWhile
EndEvent

Event OnEffectFinish(Actor akTarget, Actor akCaster)
	Running = False
EndEvent
