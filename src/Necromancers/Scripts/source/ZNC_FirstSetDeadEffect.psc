Scriptname ZNC_FirstSetDeadEffect extends ActiveMagicEffect
{Zenderal - Necromancers: the Set of the First, four pieces (tools/zen.py first_set): "The dead remember". An enemy the
 player slays rises and fights for them for 60 s (ZNC_FirstSetRaise, Enderal's reanimate corpse on the slain). Needs
 powerofthree's Papyrus Extender (OnActorKilled). Not in the Fog Wood: its arena counts and clears its own dead.}

Int Property ID_RAISE = 0xEAF AutoReadOnly
String Property PLUGIN = "Zenderal - Necromancers.esp" AutoReadOnly
Int Property ID_FOGWOOD = 0x800 AutoReadOnly          ; WRLD ZFW_FogWood
String Property FOGWOOD_PLUGIN = "Zenderal - Fog Wood.esp" AutoReadOnly
Float Property SETTLE = 0.75 AutoReadOnly              ; the corpse comes to rest before it is raised

Event OnEffectStart(Actor akTarget, Actor akCaster)
	PO3_Events_AME.RegisterForActorKilled(self)
	Debug.Trace("ZNC First: the dead remember (four pieces of the Set of the First)")
EndEvent

Event OnEffectFinish(Actor akTarget, Actor akCaster)
	PO3_Events_AME.UnregisterForActorKilled(self)
EndEvent

Event OnActorKilled(Actor akVictim, Actor akKiller)
	Actor p = Game.GetPlayer()
	If !akVictim || akKiller != p || akVictim == p || akVictim.IsCommandedActor() || akVictim.IsPlayerTeammate()
		Return
	EndIf
	WorldSpace wood = Game.GetFormFromFile(ID_FOGWOOD, FOGWOOD_PLUGIN) as WorldSpace
	If wood && p.GetWorldSpace() == wood
		Return
	EndIf
	Spell raise = Game.GetFormFromFile(ID_RAISE, PLUGIN) as Spell
	If !raise
		Return
	EndIf
	Utility.Wait(SETTLE)
	If akVictim.IsDisabled() || akVictim.IsDeleted() || !akVictim.Is3DLoaded()
		Return
	EndIf
	raise.Cast(p, akVictim)
	Utility.Wait(0.5)
	Debug.Trace("ZNC First: " + akVictim + " slain; risen " + !akVictim.IsDead())
EndEvent
