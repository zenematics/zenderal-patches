Scriptname ZP_TripwireSpawner extends ActiveMagicEffect
{Prophecy Gadgets - Explosive Tripwire's placing effect, in place of Ordinator's ORD_Tripwire_Spawner_Script (same
properties). The wire now stays until it is tripped (curator 2026-12-11), so it no longer lives and dies with this
effect: Ordinator deleted the wire in OnEffectFinish, at the end of the power's 120 seconds. As Ordinator: start the
kneel scene's quest, wait ORD_SpawnDelay, place the wire ORD_DistanceInFront ahead of the player, facing their way.
The battery remembers it (ZP_GadgetBattery.RegisterWire): at most MaxWires stand at once, the oldest goes for a new
one, so wires left all over Vyn never pile up in the save. The wire removes itself once tripped (ZP_TripwireWire).}

Float Property ORD_DistanceInFront Auto
Activator Property ORD_Sne_Tripwire_Activator Auto
Float Property ORD_DistanceZ Auto
Quest Property ORD_Tripwire_Quest Auto
Actor Property PlayerRef Auto
Float Property ORD_SpawnDelay Auto

Event OnEffectStart(Actor akTarget, Actor akCaster)
	RegisterForSingleUpdate(ORD_SpawnDelay)
	ORD_Tripwire_Quest.Start()
EndEvent

Event OnUpdate()
	ObjectReference wire = PlayerRef.PlaceAtMe(ORD_Sne_Tripwire_Activator, 1, False, True)
	Float angle = PlayerRef.GetAngleZ()
	wire.MoveTo(PlayerRef, ORD_DistanceInFront * Math.Sin(angle), ORD_DistanceInFront * Math.Cos(angle), ORD_DistanceZ, True)
	wire.SetAngle(0.0, 0.0, angle)
	wire.Enable(False)
	ZP_GadgetBattery battery = ZP_GadgetBattery.Get()
	If battery
		battery.RegisterWire(wire)
	EndIf
EndEvent
