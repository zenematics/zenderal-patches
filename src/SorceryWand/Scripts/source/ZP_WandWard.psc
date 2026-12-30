Scriptname ZP_WandWard extends ActiveMagicEffect
{Zenderal - Sorcery Wand: Protego's ward (Reflect 0x848). Smooth's ReflectMech answered every absorbed hostile spell - the
player's OWN charge stagger burst (DiabolicaStaggerArea, centred on the warded player) included - with a bashStart
animation, which cancelled the full charge's release (curator 2026-12-30: "the full charged release AOE gets cancelled
80% of the time"). This one ignores the player's own spells and turns the rest back on their casters without any
animation; it lasts its spell duration (no Attackstop / Blockstop dispel).}

Spell Property ReflectFX Auto

Event OnWardHit(ObjectReference akCaster, Spell akSpell, Int aiStatus)
	Actor player = GetTargetActor()
	Actor caster = akCaster as Actor
	If caster == None || akSpell == None || player == None || caster == player
		Return
	EndIf
	If aiStatus != 1 || !akSpell.IsHostile()
		Return
	EndIf
	If ReflectFX != None
		ReflectFX.Cast(player)
	EndIf
	akSpell.Cast(player, caster)
EndEvent
