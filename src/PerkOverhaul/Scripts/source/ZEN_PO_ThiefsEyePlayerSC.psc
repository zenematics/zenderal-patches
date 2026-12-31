Scriptname ZEN_PO_ThiefsEyePlayerSC extends ReferenceAlias
{Thief's Eye: asks the quest for a mark on each location change and every 45 s, since a town's
streets are one location (walking the Ark never changes it).}

ZEN_PO_ThiefsEyeSC Property Owner Auto

Event OnInit()
	RegisterForSingleUpdate(10.0)
EndEvent

Event OnPlayerLoadGame()
	RegisterForSingleUpdate(10.0)
EndEvent

Event OnLocationChange(Location akOldLoc, Location akNewLoc)
	Owner.OnTownEntered(akNewLoc)
EndEvent

Event OnUpdate()
	RegisterForSingleUpdate(45.0)
	Owner.OnTownEntered(Game.GetPlayer().GetCurrentLocation())
EndEvent
