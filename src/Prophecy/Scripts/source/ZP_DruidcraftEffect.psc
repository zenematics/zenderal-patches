Scriptname ZP_DruidcraftEffect extends ActiveMagicEffect
{Prophecy Druid - Druidcraft's corpse effect (2026-12-27), our fork of Triumvirate's TVR_Druidcraft_Script.
Triumvirate attaches its "Remains" ash pile (a fern ground patch that never sits on the floor, curator) and grows a
whole plant on the corpse. This one crumbles the corpse the same way (immunity list, shader, image-space, the
explosion that drops the ground hazard) and leaves ONE bare ingredient instead - the ingredient the random plant
would have been harvested for (Ingredients, built by tools/01 from Triumvirate's plant list) - dropped as a loose
item at the corpse, no pile and no plant. The corpse's own belongings go to the caster before it crumbles, since
there is no pile left to search.}

FormList Property DisintegrationMainImmunityList Auto
Keyword Property MagicNoDistintegrate Auto
EffectShader Property TVR_FXS Auto
ImageSpaceModifier Property TVR_Imod Auto
Explosion Property TVR_Verdant_Explosion_Druidcraft Auto
Hazard Property TVR_Verdant_Hazard_Druidcraft Auto
FormList Property Ingredients Auto
Int Property Count = 1 Auto
Float Property TVR_Delay = 0.75 Auto
Float Property TVR_ShaderDuration = 1.65 Auto
Float Property TVR_DelayEnd = 1.65 Auto

Event OnEffectStart(Actor akTarget, Actor akCaster)
	If !akTarget || !akTarget.IsDead()
		Return
	EndIf
	If DisintegrationMainImmunityList.HasForm(akTarget.GetRace()) || (MagicNoDistintegrate && akTarget.HasKeyword(MagicNoDistintegrate))
		Return
	EndIf
	akTarget.SetActorValue("AlterationPowerMod", 1337.0)   ; Triumvirate's "already reclaimed" mark (the effect's condition)
	TVR_Imod.Apply(1.0)
	akTarget.SetCriticalStage(akTarget.CritStage_DisintegrateStart)
	TVR_FXS.Play(akTarget, TVR_ShaderDuration)
	akTarget.PlaceAtMe(TVR_Verdant_Explosion_Druidcraft)
	Utility.Wait(TVR_Delay)
	; the explosion's hazard drops to the ground: the ingredient lands where the floor is, not where the ragdoll's root is
	ObjectReference HazardRef = Game.FindClosestReferenceOfTypeFromRef(TVR_Verdant_Hazard_Druidcraft, akTarget, 200.0)
	If akCaster
		akTarget.RemoveAllItems(akCaster, False, True)
	EndIf
	If Ingredients && Ingredients.GetSize() > 0 && Count > 0
		Form Ingr = Ingredients.GetAt(Utility.RandomInt(0, Ingredients.GetSize() - 1))
		Int i = 0
		While i < Count
			ObjectReference SpawnRef = akTarget.PlaceAtMe(Ingr)
			If HazardRef
				SpawnRef.MoveTo(HazardRef, 12.0 * i, 0.0, 16.0)
			Else
				SpawnRef.MoveTo(akTarget, 12.0 * i, 0.0, 24.0)
			EndIf
			i += 1
		EndWhile
	EndIf
	Utility.Wait(TVR_DelayEnd)
	TVR_FXS.Stop(akTarget)
	akTarget.SetAlpha(0.0, True)
	akTarget.SetCriticalStage(akTarget.CritStage_DisintegrateEnd)
EndEvent
