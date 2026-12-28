Scriptname ZPS_BannerRallyEffect extends ActiveMagicEffect
{Prophecy Armor Sets - Set of the Banner-Bearer, bonus III. Once a second, while the wearer is in combat, counts the
living actors hostile to them within Radius; at MinEnemies or more RallyActive is 1, else 0. The bonus perk's
ModAttackDamage entry tests RallyActive. The count is Prophecy's Surrounded (ZP_SurroundedEffect) search.}

GlobalVariable Property RallyActive Auto
Float Property Radius = 400.0 Auto
Int Property MinEnemies = 3 Auto

Int Property kActorCharacter = 62 AutoReadOnly

Actor me

Event OnEffectStart(Actor akTarget, Actor akCaster)
	me = akTarget
	RegisterForSingleUpdate(1.0)
EndEvent

Event OnEffectFinish(Actor akTarget, Actor akCaster)
	me = None
	RallyActive.SetValueInt(0)
EndEvent

Event OnUpdate()
	If !me
		Return
	EndIf
	Int on = 0
	If me.IsInCombat() && CountEnemies() >= MinEnemies
		on = 1
	EndIf
	If RallyActive.GetValueInt() != on
		RallyActive.SetValueInt(on)
	EndIf
	RegisterForSingleUpdate(1.0)
EndEvent

Int Function CountEnemies()
	ObjectReference[] near = PO3_SKSEFunctions.FindAllReferencesOfFormType(me, kActorCharacter, Radius)
	Int n = 0
	Int i = 0
	While near && i < near.Length && n < MinEnemies
		Actor a = near[i] as Actor
		If a && a != me && !a.IsDead() && a.IsHostileToActor(me)
			n += 1
		EndIf
		i += 1
	EndWhile
	Return n
EndFunction
