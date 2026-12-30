Scriptname ZP_WandFreezeChance extends ActiveMagicEffect
{Zenderal - Sorcery Wand: Gelida Tempore's full charge freezes a LESSER target with a Chance percent roll - never a boss,
never one above the player's level (curator 2026-12-29: "a 25% chance to freeze lesser targets (never bosses or enemies
higher level than you)"). The freeze is FreezeSpell, Smooth's Glacius paralysis copied onto a TargetActor spell.}

Spell Property FreezeSpell Auto
Keyword Property BossKeyword Auto
Int Property Chance = 25 Auto

Event OnEffectStart(Actor akTarget, Actor akCaster)
	Actor player = Game.GetPlayer()
	If akTarget == None || akTarget == player || akTarget.IsDead()
		Return
	EndIf
	If BossKeyword != None && akTarget.HasKeyword(BossKeyword)
		Return
	EndIf
	If akTarget.GetLevel() > player.GetLevel()
		Return
	EndIf
	If Utility.RandomInt(0, 99) < Chance
		FreezeSpell.Cast(akCaster, akTarget)
	EndIf
EndEvent
