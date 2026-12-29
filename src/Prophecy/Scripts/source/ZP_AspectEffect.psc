Scriptname ZP_AspectEffect extends ActiveMagicEffect
{Prophecy Druidic - an Aspect talent's constant ability (2026-12-26). While the player is in combat within Radius of one of
their standing totems (TotemBases: Triumvirate's three totem actors, summons the player commands) and no living creature of
CreatureRace is commanded by them, it casts AspectSpell on the player: the Aspect's creatures, summons for the spell's
duration (a scripted cast ignores the summon limit - The Hunt's lesson). Every PollSeconds each creature is pointed at the
enemy its Kind prefers among the player's combat targets: 0 ravens - enemies with a bow, crossbow, staff or spell in hand;
1 snakes - people (ActorTypeNPC) and animals (ActorTypeAnimal); 2 and 3 (snow leopard, bear) - enemies fighting up close.
The nearest wins ties, any enemy when none fits. Needs powerofthree's Papyrus Extender.
2026-12-27 (curator: "the animals don't aggro / attack / move"): Direct called StartCombat on every creature whose combat
target was not the pick, every second - a combat restart each poll, so they stood. Now a creature is sent at the pick only
when it is not in combat at all, or its target differs AND RedirectSeconds have passed since it was last sent (the stamp
in its Variable08, real time).}

Spell Property AspectSpell Auto
Race Property CreatureRace Auto
FormList Property TotemBases Auto
Keyword Property NPCKeyword Auto
Keyword Property AnimalKeyword Auto
Int Property Kind = 0 Auto
Float Property Radius = 512.0 Auto
Float Property PollSeconds = 1.0 Auto
Float Property RedirectSeconds = 6.0 Auto   ; a creature already fighting is re-aimed at most this often
String Property AspectName = "Aspect" Auto

Actor player
Float lastCall = -100.0

Event OnEffectStart(Actor akTarget, Actor akCaster)
	player = akTarget
	RegisterForSingleUpdate(PollSeconds)
EndEvent

Event OnUpdate()
	If !player
		Return
	EndIf
	If player.IsInCombat() && TotemNear()
		Actor[] cmd = PO3_SKSEFunctions.GetCommandedActors(player)
		If CountOurs(cmd) == 0
			Float now = Utility.GetCurrentRealTime()        ; restarts at 0 each launch: a saved stamp can lie ahead
			If now < lastCall || now - lastCall > 4.0        ; the portal takes a moment - no second call meanwhile
				lastCall = now
				AspectSpell.Cast(player, player)
				Debug.Trace("[ZP Aspect] " + AspectName + ": called")
			EndIf
		Else
			Direct(cmd)
		EndIf
	EndIf
	RegisterForSingleUpdate(PollSeconds)
EndEvent

; a standing totem of the player's within Radius
Bool Function TotemNear()
	Actor[] cmd = PO3_SKSEFunctions.GetCommandedActors(player)
	Int i = 0
	While i < cmd.Length
		Actor a = cmd[i]
		If a && !a.IsDead() && !a.IsDisabled() && (TotemBases.HasForm(a.GetLeveledActorBase()) || TotemBases.HasForm(a.GetActorBase())) && a.GetDistance(player) <= Radius
			Return True
		EndIf
		i += 1
	EndWhile
	Return False
EndFunction

; the Aspect's living creatures among the player's commanded actors
Int Function CountOurs(Actor[] cmd)
	Int n = 0
	Int i = 0
	While i < cmd.Length
		If IsOurs(cmd[i])
			n += 1
		EndIf
		i += 1
	EndWhile
	Return n
EndFunction

Bool Function IsOurs(Actor akActor)
	Return akActor && !akActor.IsDead() && !akActor.IsDisabled() && akActor.GetRace() == CreatureRace
EndFunction

; every creature of ours onto the enemy the Aspect prefers
Function Direct(Actor[] cmd)
	Actor t = Pick(PO3_SKSEFunctions.GetCombatTargets(player))
	If !t
		t = player.GetCombatTarget()
	EndIf
	If !t || t.IsDead()
		Return
	EndIf
	Float now = Utility.GetCurrentRealTime()
	Int i = 0
	While i < cmd.Length
		Actor c = cmd[i]
		If IsOurs(c)
			Float stamp = c.GetActorValue("Variable08")
			Bool outOfCombat = !c.IsInCombat()
			Bool due = stamp <= 0.0 || now < stamp || now - stamp >= RedirectSeconds
			If !t.IsDead() && (outOfCombat || (c.GetCombatTarget() != t && due))      ; the enemy may have died since the pick
				c.SetActorValue("Variable08", now)
				c.StartCombat(t)
				Debug.Trace("[ZP Aspect] " + AspectName + ": sent at " + t.GetDisplayName() + " (idle " + outOfCombat + ")")
			EndIf
		EndIf
		i += 1
	EndWhile
EndFunction

Actor Function Pick(Actor[] foes)
	Actor best = None
	Float bestScore = -1.0
	Int i = 0
	While i < foes.Length
		Actor f = foes[i]
		If f && !f.IsDead() && !f.IsDisabled() && f != player
			Float score = 0.0
			If Kind == 0
				If IsRanged(f)
					score = 2.0
				EndIf
			ElseIf Kind == 1
				If f.HasKeyword(NPCKeyword) || f.HasKeyword(AnimalKeyword)
					score = 2.0
				EndIf
			Else
				If !IsRanged(f)
					score = 2.0
				EndIf
			EndIf
			score += 1.0 / (1.0 + player.GetDistance(f) / 1000.0)      ; the nearer, the better, within a rule
			If score > bestScore
				bestScore = score
				best = f
			EndIf
		EndIf
		i += 1
	EndWhile
	Return best
EndFunction

; a bow (7), staff or pistol (8), spell (9) or crossbow / musket (12) in a hand
Bool Function IsRanged(Actor akActor)
	Int r = akActor.GetEquippedItemType(1)
	Int l = akActor.GetEquippedItemType(0)
	Return r == 7 || r == 8 || r == 9 || r == 12 || l == 8 || l == 9
EndFunction
