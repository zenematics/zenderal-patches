Scriptname ZP_AttuneBladestaffEffect extends ActiveMagicEffect
{Attune Bladestaff (Sorcery's root): the lesser power asks which element the Arcane Bladestaff carries and stores it in
Attunement (0 none = plain melee, 1 flame, 2 frost, 3 storm); only a learned attunement talent's element is accepted.
The OAR overlay picks the staff's moveset by the global; the clips cast the element's spells. Also gives the hidden
perk that frees the staff's power attacks of Stamina.}

Message Property Menu Auto
GlobalVariable Property Attunement Auto
Perk Property NoStaminaPerk Auto
Perk Property FlamePerk Auto
Perk Property FrostPerk Auto
Perk Property StormPerk Auto

Event OnEffectStart(Actor akTarget, Actor akCaster)
	Actor player = Game.GetPlayer()
	If !player.HasPerk(NoStaminaPerk)
		player.AddPerk(NoStaminaPerk)
	EndIf
	Int choice = Menu.Show()        ; Flame, Frost, Storm, None
	Debug.Trace("[ZP Bladestaff] attune menu choice " + choice + " (flame " + player.HasPerk(FlamePerk) + " frost " + player.HasPerk(FrostPerk) + " storm " + player.HasPerk(StormPerk) + ")")
	If choice == 0
		Attune(player, FlamePerk, 1, "The bladestaff burns with flame.", "Flame")
	ElseIf choice == 1
		Attune(player, FrostPerk, 2, "The bladestaff rimes with frost.", "Frost")
	ElseIf choice == 2
		Attune(player, StormPerk, 3, "The bladestaff crackles with storm.", "Storm")
	ElseIf choice == 3
		Attunement.SetValue(0)
		Debug.Notification("The bladestaff carries no element.")
	EndIf
EndEvent

Function Attune(Actor player, Perk akTalent, Int aiValue, String asDone, String asElement)
	If akTalent && !player.HasPerk(akTalent)
		Debug.Notification("You have not learned the " + asElement + " Attunement.")
		Return
	EndIf
	Attunement.SetValue(aiValue)
	Debug.Trace("[ZP Bladestaff] attunement = " + Attunement.GetValue())
	Debug.Notification(asDone)
EndFunction
