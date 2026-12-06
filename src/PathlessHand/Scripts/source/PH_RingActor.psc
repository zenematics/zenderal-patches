Scriptname PH_RingActor extends Actor
{Zenderal - Pathless Hand: logs each activation of Wexley, Hagen and Tobin ([PH ring]). The first test (2026-11-30)
 found no dialogue from any of them; this says whether the ring quest ran and the talk opened.}

Event OnActivate(ObjectReference akActionRef)
	Quest ring = Game.GetFormFromFile(0x000E00, "Zenderal - Pathless Hand.esp") as Quest
	GlobalVariable ringState = Game.GetFormFromFile(0x000E28, "Zenderal - Pathless Hand.esp") as GlobalVariable
	Debug.Trace("[PH ring] " + GetDisplayName() + " activated by " + akActionRef + ": PH08_Ring running " + ring.IsRunning() + ", ring state " + ringState.GetValueInt() + ", voice " + GetLeveledActorBase().GetVoiceType() + ", package " + GetCurrentPackage() + ", in combat " + IsInCombat() + ", bleeding out " + IsBleedingOut())
	Utility.Wait(1.0)
	Debug.Trace("[PH ring] " + GetDisplayName() + " a second later: in dialogue with the player " + IsInDialogueWithPlayer())
EndEvent
