ScriptName NASC_Spell extends ActiveMagicEffect
{Zenderal fork (2026-12-29) of SGC's NASC_Spell (Normal Attack Stamina Consumption): SGC's script drains the MCM's flat
Stamina cost (default 20) on every weaponSwing. The Arcane Bladestaff's combos already pay Mana for their casts (Rage
DLL), so a swing with the bladestaff in the right hand costs BladestaffFraction of that instead (curator: "a very
small" Stamina cost). The keyword is fetched by file, not a property: the VMAD keeps SGC's two properties exactly.
Everything else is SGC's. Live copy in Patch Collection (above NASC). Credit: SGC.}
GlobalVariable Property Staminacostglobal Auto
Actor PlayerRef
NASC_MCM Property MCMpropertyaccess auto

Keyword BladestaffKeyword
Float BladestaffFraction = 0.15

Event OnEffectStart(Actor akTarget, Actor akCaster)
	PlayerRef=Game.GetPlayer()
	BladestaffKeyword = Game.GetFormFromFile(0x000B95, "Zenderal - Prophecy.esp") as Keyword
	RegisterForAnimationEvent(PlayerRef, "weaponSwing")
	RegisterForAnimationEvent(PlayerRef, "weaponLeftSwing")
EndEvent

Event OnPlayerLoadGame()
	RegisterForAnimationEvent(PlayerRef, "weaponSwing")
	RegisterForAnimationEvent(PlayerRef, "weaponLeftSwing")
EndEvent

Event OnRaceSwitchComplete()
	Actor Actorref = GetTargetActor()
	RegisterForAnimationEvent(PlayerRef, "weaponSwing")
	RegisterForAnimationEvent(PlayerRef, "weaponLeftSwing")
EndEvent


Event OnAnimationEvent(ObjectReference akSource, string asEventName)
	If (asEventName == "WeaponSwing" || asEventName == "WeaponLeftSwing")
		Float cost = MCMpropertyaccess.staminacostproperty
		If !BladestaffKeyword
			BladestaffKeyword = Game.GetFormFromFile(0x000B95, "Zenderal - Prophecy.esp") as Keyword
		EndIf
		If BladestaffKeyword
			Weapon right = PlayerRef.GetEquippedWeapon(False)
			If right && right.HasKeyword(BladestaffKeyword)
				cost = cost * BladestaffFraction
			EndIf
		EndIf
		PlayerRef.DamageActorValue("Stamina", cost)
	EndIf
EndEvent
