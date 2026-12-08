Scriptname ZFW_LB_BlightEffect extends ActiveMagicEffect
{Malphas' Blight (2026-12-08 night; curator: "When fighting Malphas have all player healing reduced by 60%"). On the player:
 ZFW_LB_AbMalphasBlight, the constant ability ZFW_LightbornScript.Blight adds at Malphas' Begin and takes off at his Finish. The
 reduction itself is data: this effect's PerkToApply (ZFW_LB_BlightPerk: Mod Incoming Spell Magnitude x0.4 on restore-health
 effects) and the spell's second effect (HealRateMult -60). This script only watches: a tick with the arena not running or the
 player outside the Fog Wood (a save loaded elsewhere) takes the spell off, which ends the effect and the perk with it.}

Float Property TICK = 2.0 AutoReadOnly
Int Property SPELL_ID = 0x4322 AutoReadOnly
Int Property QUEST_ID = 0x804 AutoReadOnly
Int Property WORLD_ID = 0x800 AutoReadOnly
String Property PLUGIN_FILE = "Zenderal - Fog Wood.esp" AutoReadOnly

Actor Target

Event OnEffectStart(Actor akTarget, Actor akCaster)
	Target = akTarget
	Debug.Trace("ZFW: Malphas' Blight begins on " + Target + ": heals at 40%, Health regeneration -60")
	RegisterForSingleUpdate(TICK)
EndEvent

Event OnUpdate()
	If Target == None
		Return
	EndIf
	If !Standing()
		Spell sp = Game.GetFormFromFile(SPELL_ID, PLUGIN_FILE) as Spell
		If sp != None && Target.RemoveSpell(sp)
			Debug.Trace("ZFW: Malphas' Blight leaves the player: no fight here")
			Return
		EndIf
	EndIf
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

Event OnEffectFinish(Actor akTarget, Actor akCaster)
	UnregisterForUpdate()
	Debug.Trace("ZFW: Malphas' Blight ends: the player's healing returns")
EndEvent
