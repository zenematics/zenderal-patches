Scriptname ZP_WandBasicRegen extends ActiveMagicEffect
{Zenderal - Sorcery Wand: the wand's light swing (Flipendo, Hogwarts in Skyrim) gives Magicka back. Smooth's StupefyScript on
BasicMGFX restores a twentieth of the caster's base Magicka (5%) per hit; the curator (2026-12-29: "reduce the mana gained from
the basic wand attack by 40%") wants 3%, so the divisor is a property: 33.333 = 3%.}

Float Property Divisor = 33.333 Auto

Event OnEffectStart(Actor akTarget, Actor akCaster)
	If akCaster
		akCaster.RestoreActorValue("Magicka", akCaster.GetBaseActorValue("Magicka") / Divisor)
	EndIf
EndEvent
