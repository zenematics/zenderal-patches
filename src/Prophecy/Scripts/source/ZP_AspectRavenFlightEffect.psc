Scriptname ZP_AspectRavenFlightEffect extends ActiveMagicEffect
{Prophecy Druidic - the ravens of Aspect of the Raven and Force of Nature: an ability on our copy of Triumvirate's raven
(2026-12-27, curator: "the ravens don't move still, try applying the same logic and tech as you did with Andrastas owl").
That creature never moves on its own in Enderal, so this flies it the owl's way (ZP_RavenBrainEffect): every PollSeconds
it takes its combat target, else the player's, and TranslateTo's a point StandOff units beside that enemy, HoverHeight
above its feet, until within AttackRange; then it holds still so its own attacks land. Two ravens take one flank each
(the lower FormID the left). Its own strikes are heard through PO3's OnWeaponHit; in reach with none landed for
StrikeWait seconds, it swings and its race's own strike spell (Go for the Eyes!) is applied to the enemy. With no fight
it keeps behind the player's shoulder; left more than LeashDistance behind, it is moved to the player.}

Spell Property Strike Auto                          ; Triumvirate's Go for the Eyes!, the raven race's attack spell

Float Property FlySpeed = 900.0 AutoReadOnly        ; units per second, the owl's
Float Property AttackRange = 180.0 AutoReadOnly
Float Property HoverHeight = 110.0 AutoReadOnly
Float Property StandOff = 70.0 AutoReadOnly
Float Property FlankAngle = 75.0 AutoReadOnly       ; degrees off the enemy's facing
Float Property FollowDistance = 300.0 AutoReadOnly
Float Property LeashDistance = 3000.0 AutoReadOnly
Float Property PollSeconds = 0.5 AutoReadOnly
Float Property StrikeWait = 3.0 AutoReadOnly

Actor raven
Actor player
Float side = 1.0
Float inReach = 0.0          ; seconds in reach since the last strike that landed
Int landed = 0               ; the raven's own hits
Int helped = 0               ; strikes this script applied
Actor lastFoe

Event OnEffectStart(Actor akTarget, Actor akCaster)
	raven = akTarget
	player = Game.GetPlayer()
	If !raven || raven.IsDead()
		Return
	EndIf
	PO3_Events_AME.RegisterForWeaponHit(Self)
	Debug.Trace("[ZP Raven] " + raven + " flies")
	RegisterForSingleUpdate(PollSeconds)
EndEvent

Event OnUpdate()
	If !raven || raven.IsDead() || raven.IsDisabled()
		Return
	EndIf
	If !raven.Is3DLoaded() && raven.GetDistance(player) <= LeashDistance
		RegisterForSingleUpdate(PollSeconds)
		Return
	EndIf
	If raven.GetDistance(player) > LeashDistance || (player.IsInInterior() && raven.GetParentCell() != player.GetParentCell())
		raven.StopTranslation()
		raven.MoveTo(player, 0.0, 0.0, 150.0)
	EndIf
	TakeSide()
	Actor foe = raven.GetCombatTarget()
	If !foe || foe.IsDead()
		foe = player.GetCombatTarget()
		If foe && !foe.IsDead()
			raven.StartCombat(foe)
		EndIf
	EndIf
	If foe && !foe.IsDead() && !foe.IsDisabled()
		If foe != lastFoe
			lastFoe = foe
			inReach = 0.0
			Debug.Trace("[ZP Raven] " + raven + " after " + foe.GetDisplayName() + " at " + (raven.GetDistance(foe) as Int) + " units")
		EndIf
		If raven.GetDistance(foe) > AttackRange
			inReach = 0.0
			Fly(foe, FlankAngle * side, StandOff, HoverHeight)
		Else
			raven.StopTranslation()
			inReach += PollSeconds
			If inReach >= StrikeWait
				inReach = 0.0
				helped += 1
				Debug.SendAnimationEvent(raven, "attackStart_AttackLtoR")
				raven.DoCombatSpellApply(Strike, foe)
				Debug.Trace("[ZP Raven] " + raven + " strikes " + foe.GetDisplayName() + " (own hits " + landed + ", helped " + helped + ")")
			EndIf
		EndIf
	Else
		lastFoe = None
		If raven.GetDistance(player) > FollowDistance
			Fly(player, 180.0 - 40.0 * side, 110.0, 170.0)      ; behind and above one shoulder
		Else
			raven.StopTranslation()
		EndIf
	EndIf
	RegisterForSingleUpdate(PollSeconds)
EndEvent

Event OnWeaponHit(ObjectReference akTarget, Form akSource, Projectile akProjectile, Int aiHitFlagMask)
	landed += 1
	inReach = 0.0
	If landed == 1
		Debug.Trace("[ZP Raven] " + raven + " landed its own strike on " + akTarget)
	EndIf
EndEvent

; one flank each: against another living raven of the player's, the lower FormID goes left; alone, the last side stays
Function TakeSide()
	Actor[] cmd = PO3_SKSEFunctions.GetCommandedActors(player)
	Int i = 0
	While i < cmd.Length
		Actor other = cmd[i]
		If other && other != raven && !other.IsDead() && other.GetRace() == raven.GetRace()
			If raven.GetFormID() < other.GetFormID()
				side = -1.0
			Else
				side = 1.0
			EndIf
			Return
		EndIf
		i += 1
	EndWhile
EndFunction

; to a point afDistance from akRef, afAngle degrees off its facing, afHeight above its feet, turning to face it
Function Fly(Actor akRef, Float afAngle, Float afDistance, Float afHeight)
	Float a = akRef.GetAngleZ() + afAngle
	Float toX = akRef.GetPositionX() + afDistance * Math.Sin(a)
	Float toY = akRef.GetPositionY() + afDistance * Math.Cos(a)
	Float toZ = akRef.GetPositionZ() + afHeight
	Float face = raven.GetAngleZ() + raven.GetHeadingAngle(akRef)
	raven.TranslateTo(toX, toY, toZ, 0.0, 0.0, face, FlySpeed, 0.0)
EndFunction

Event OnDying(Actor akKiller)
	raven.StopTranslation()
	Debug.Trace("[ZP Raven] " + raven + " killed by " + akKiller + " (own hits " + landed + ", helped " + helped + ")")
EndEvent
