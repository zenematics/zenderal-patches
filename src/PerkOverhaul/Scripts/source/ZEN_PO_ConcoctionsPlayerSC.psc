Scriptname ZEN_PO_ConcoctionsPlayerSC extends ReferenceAlias
{Wakes the Concoctions quest on a new game, a load, and when the player enters or leaves the meditation.}

Event OnInit()
	RegisterForSingleUpdate(3.0)
EndEvent

Event OnUpdate()
	(GetOwningQuest() as ZEN_PO_ConcoctionsSC).Loaded()
EndEvent

Event OnPlayerLoadGame()
	(GetOwningQuest() as ZEN_PO_ConcoctionsSC).Loaded()
EndEvent

Event OnLocationChange(Location akOldLoc, Location akNewLoc)
	(GetOwningQuest() as ZEN_PO_ConcoctionsSC).Check()
EndEvent
