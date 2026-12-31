Scriptname ZP_GadgetGateEffect extends ActiveMagicEffect
{Prophecy Gadgets - the battery gate on Explosive Tripwire, Smokescreen and Clockwork Turret (curator 2026-12-11).
The power itself carries only this instant effect. With a full battery (ZP_GadgetBattery.TryUse) it spends Cost
percent at once and casts Deploy, a spell holding the gadget's original effects; otherwise it says how far the battery
is charged and nothing deploys.
A relay rather than a condition on the gadget's own effects: the engine re-checks a running effect's conditions, so a
battery condition would switch a 30-second turret off the moment its cost was spent (the trap Bleeding Shot's relay and
Wrath's fever gate document in arch-docs/patches/Prophecy.md).}

Spell Property Deploy Auto
Int Property Gadget Auto
Float Property Cost Auto
String Property Label Auto

Event OnEffectStart(Actor akTarget, Actor akCaster)
	ZP_GadgetBattery battery = ZP_GadgetBattery.Get()
	If !battery || !Deploy
		Debug.Trace("[ZP Battery] gate without battery or deploy spell: " + Label, 1)
		Return
	EndIf
	Spell deploySpell = Deploy		; locals: this instant effect may be gone before a throw is over
	String gadgetName = Label
	Bool thrown = Gadget == battery.kMines || Gadget == battery.kCryo
	If battery.TryUse(Gadget, Cost, 0.0, Label)
		If thrown
			ZP_GadgetThrow.Run(akCaster, deploySpell, gadgetName)
		Else
			deploySpell.Cast(akCaster, akCaster)
		EndIf
	EndIf
EndEvent
