Scriptname ZP_TripwireWire extends ObjectReference
{Prophecy Gadgets - Explosive Tripwire's wire, in place of Ordinator's ORD_Tripwire_Script (same properties). When the
wire snaps (vanilla's Tripwire script, here ZP_TripwireTrigger, activates it), the knock-down spell is cast from the
wire, blamed on the player, as Ordinator did. Ordinator then dispelled the power from the player, which ended the
placing effect, which deleted the wire - and with it EVERY wire the player had out, since all were that one spell.
Wires stay until tripped now (curator 2026-12-11), so each one removes only itself.}

Actor Property PlayerRef Auto
Spell Property ORD_Sne_Tripwire_Spell_Proc Auto
Spell Property ORD_Sne_Tripwire_Spell Auto          ; unused since 2026-12-11; kept for the record's VMAD

Bool snapped

Event OnActivate(ObjectReference akActivator)
	If snapped
		Return
	EndIf
	snapped = True
	ORD_Sne_Tripwire_Spell_Proc.RemoteCast(Self, PlayerRef, None)
	Utility.Wait(1.5)          ; the snap plays out
	Disable(True)
	Delete()
EndEvent
