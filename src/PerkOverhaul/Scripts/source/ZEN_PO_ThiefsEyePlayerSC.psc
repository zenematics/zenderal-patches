Scriptname ZEN_PO_ThiefsEyePlayerSC extends ReferenceAlias
{Thief's Eye: tells the quest when the player changes location.}

ZEN_PO_ThiefsEyeSC Property Owner Auto

Event OnLocationChange(Location akOldLoc, Location akNewLoc)
	Owner.OnTownEntered(akNewLoc)
EndEvent
