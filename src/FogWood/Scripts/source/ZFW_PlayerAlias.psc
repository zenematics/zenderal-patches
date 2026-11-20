Scriptname ZFW_PlayerAlias extends ReferenceAlias
{Zenderal - Fog Wood: the player alias of ZFW_Arena. Bleedout during a run (the player is essential for it)
 ends the run as a practice death; every game load re-checks the Fogbound Stone and the run's timer. Since
 2026-11-20 it also reports the player's spells and potions to the quest: Cuthbert's sins (PlayerSinned).}

ZFW_ArenaQuest Property Arena Auto

Event OnPlayerLoadGame()
	Arena.OnGameLoaded()
EndEvent

Event OnEnterBleedout()
	If Arena.Running
		Arena.EndRun(True)
	EndIf
EndEvent

Event OnSpellCast(Form akSpell)
	If Arena.Running
		Arena.PlayerCastSpell(akSpell)
	EndIf
EndEvent

Event OnObjectEquipped(Form akBaseObject, ObjectReference akReference)
	If Arena.Running
		Potion p = akBaseObject as Potion
		If p != None && !p.IsFood()
			Arena.PlayerDrankPotion()
		EndIf
	EndIf
EndEvent
