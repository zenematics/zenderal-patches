Scriptname ZFW_LB_DissectionEffect extends ActiveMagicEffect
{Saldrin's Dissection (2026-12-08 night; curator: "give him an aura that strips the players resistances by 75% while his clones
 are active ... if all clones are removed your resistances return"). On the player: ZFW_LB_AbDissection, the constant ability
 ZFW_LightbornScript.Dissect adds while one of Saldrin's doubles stands and takes off when none does. Every TICK s each
 resistance above zero (magic, fire, frost, shock, poison) is damaged down to a quarter of what it would be without us
 (DamageActorValue, so RestoreActorValue gives exactly it back); a buff gained or lost mid-fight is followed on the next tick;
 a weakness below zero is left alone. OnEffectFinish restores all of it. A tick with the arena not running or the player
 outside the Fog Wood (a save loaded elsewhere) takes the spell off itself, which finishes the effect.}

Float Property STRIP = 0.75 AutoReadOnly
Float Property TICK = 1.0 AutoReadOnly
Int Property SPELL_ID = 0x4319 AutoReadOnly
Int Property QUEST_ID = 0x804 AutoReadOnly
Int Property WORLD_ID = 0x800 AutoReadOnly
String Property PLUGIN_FILE = "Zenderal - Fog Wood.esp" AutoReadOnly

Actor Target
String[] Names
Float[] Applied

Event OnEffectStart(Actor akTarget, Actor akCaster)
	Target = akTarget
	Names = new String[5]
	Names[0] = "MagicResist"
	Names[1] = "FireResist"
	Names[2] = "FrostResist"
	Names[3] = "ElectricResist"
	Names[4] = "PoisonResist"
	Applied = new Float[5]
	Follow()
	Debug.Trace("ZFW: Saldrin's Dissection begins: magic " + Target.GetActorValue("MagicResist") + ", fire " + Target.GetActorValue("FireResist") + ", frost " + Target.GetActorValue("FrostResist") + ", shock " + Target.GetActorValue("ElectricResist") + ", poison " + Target.GetActorValue("PoisonResist") + " after the cut")
	RegisterForSingleUpdate(TICK)
EndEvent

Event OnUpdate()
	If Target == None
		Return
	EndIf
	If !Standing()
		Spell sp = Game.GetFormFromFile(SPELL_ID, PLUGIN_FILE) as Spell
		If sp != None && Target.RemoveSpell(sp)
			Debug.Trace("ZFW: Saldrin's Dissection leaves the player: no fight here")
			Return
		EndIf
	EndIf
	Follow()
	RegisterForSingleUpdate(TICK)
EndEvent

Bool Function Standing()
	{Whether the fight that put us here can still be on: the arena running and the player in the Fog Wood.}
	ZFW_ArenaQuest arena = Game.GetFormFromFile(QUEST_ID, PLUGIN_FILE) as ZFW_ArenaQuest
	If arena == None || !arena.Running
		Return False
	EndIf
	Return (Target.GetWorldSpace() as Form) == Game.GetFormFromFile(WORLD_ID, PLUGIN_FILE)
EndFunction

Function Follow()
	{Each resistance to STRIP of its natural value: natural = what it reads now + what we have taken off it.}
	Int i = 0
	While i < Names.Length
		Float natural = Target.GetActorValue(Names[i]) + Applied[i]
		Float want = 0.0
		If natural > 0.0
			want = natural * STRIP
		EndIf
		Float delta = want - Applied[i]
		If delta > 0.01
			Target.DamageActorValue(Names[i], delta)
		ElseIf delta < -0.01
			Target.RestoreActorValue(Names[i], -delta)
		EndIf
		Applied[i] = want
		i += 1
	EndWhile
EndFunction

Event OnEffectFinish(Actor akTarget, Actor akCaster)
	UnregisterForUpdate()
	If Target == None || !Applied
		Return
	EndIf
	Int i = 0
	While i < Names.Length
		If Applied[i] > 0.0
			Target.RestoreActorValue(Names[i], Applied[i])
			Applied[i] = 0.0
		EndIf
		i += 1
	EndWhile
	Debug.Trace("ZFW: Saldrin's Dissection ends: the player's resistances return")
EndEvent
