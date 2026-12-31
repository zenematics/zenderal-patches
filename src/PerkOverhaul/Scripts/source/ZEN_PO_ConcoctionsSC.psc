Scriptname ZEN_PO_ConcoctionsSC extends Quest
{Concoctions, part of the Vagrant's Experimenter memory (curator, 2026-12-27): gives and takes the power Throw Concoction,
and throws the brewed vials. Tap the power = throw the readied oil, hold it = choose another.
src/PerkOverhaul/tools/06-build-concoctions.py. Log: [ZP Oils].}

Actor Property PlayerRef Auto
Perk Property Experimenter Auto                 ; 069D16
Spell Property ThrowPower Auto
Message Property Picker Auto                    ; one button per oil carried, then Cancel
MiscObject[] Property Vials Auto
Spell[] Property Throws Auto
Location Property MeditationLocation Auto       ; 05BD1F
Float Property HoldSeconds = 0.4 AutoReadOnly

Int ready = -1
Bool busy = False

Function Loaded()
	busy = False
	Check()
EndFunction

; The power follows the memory: also for a save that learned Experimenter before this existed, and after a memory reset.
Function Check()
	Bool learned = PlayerRef.HasPerk(Experimenter)
	If learned != PlayerRef.HasSpell(ThrowPower)
		If learned
			PlayerRef.AddSpell(ThrowPower, True)
		Else
			PlayerRef.RemoveSpell(ThrowPower)
		EndIf
		Debug.Trace("[ZP Oils] Experimenter " + learned + ": Throw Concoction " + PlayerRef.HasSpell(ThrowPower))
	EndIf
	If PlayerRef.IsInLocation(MeditationLocation)
		RegisterForSingleUpdate(2.0)
	EndIf
EndFunction

Event OnUpdate()
	Check()
EndEvent

Function Use()
	If busy
		Return
	EndIf
	busy = True
	Bool held = Held()
	Int kinds = 0
	Int only = -1
	Int i = 0
	While i < Vials.Length
		If PlayerRef.GetItemCount(Vials[i]) > 0
			kinds += 1
			only = i
		EndIf
		i += 1
	EndWhile
	If kinds == 0
		Debug.Notification("You carry no concoctions. Brew some at an alchemy bench.")
	Else
		Bool empty = ready < 0 || PlayerRef.GetItemCount(Vials[ready]) == 0
		If kinds == 1
			ready = only
		ElseIf held || empty
			Int pick = Pick()
			If pick < 0
				busy = False
				Return
			EndIf
			ready = pick
		EndIf
		If held
			Debug.Notification(Vials[ready].GetName() + " readied.")
		Else
			Throw(ready)
		EndIf
	EndIf
	busy = False
EndFunction

Function Throw(Int aiOil)
	String vialName = Vials[aiOil].GetName()
	PlayerRef.RemoveItem(Vials[aiOil], 1, True)
	Int left = PlayerRef.GetItemCount(Vials[aiOil])
	Debug.Trace("[ZP Oils] throws " + vialName + ", " + left + " left")
	Debug.Notification(vialName + ": " + left + " left")
	ZP_GadgetThrow.Run(PlayerRef, Throws[aiOil], vialName)
EndFunction

; The button's place in the whole list, hidden buttons counted (Enderal's memory stars rely on the same)
Int Function Pick()
	Int b = Picker.Show(PlayerRef.GetItemCount(Vials[0]), PlayerRef.GetItemCount(Vials[1]), PlayerRef.GetItemCount(Vials[2]), PlayerRef.GetItemCount(Vials[3]), PlayerRef.GetItemCount(Vials[4]), PlayerRef.GetItemCount(Vials[5]))
	If b < 0 || b >= Vials.Length || PlayerRef.GetItemCount(Vials[b]) == 0
		Return -1
	EndIf
	Return b
EndFunction

; Is the shout key, on the keyboard, mouse or pad, still down after HoldSeconds?
Bool Function Held()
	Int shoutKey = Input.GetMappedKey("Shout")
	Int button = Input.GetMappedKey("Shout", 2)
	Float t = 0.0
	While t < HoldSeconds
		If !((shoutKey > 0 && Input.IsKeyPressed(shoutKey)) || (button > 0 && Input.IsKeyPressed(button)))
			Return False
		EndIf
		Utility.Wait(0.05)
		t += 0.05
	EndWhile
	Return True
EndFunction
