Scriptname SF_ORD_Tripwire_Quest_Scene__010379A9 extends Scene Hidden
{The tripwire's kneel scene. Ordinator's fragment called Game.ForceThirdPerson() and never gave first person back;
Improved Camera turns a scripted third person into its head camera (own body and neck in view) and it stayed up after
the scene. The call
is gone: first person stays first person, and third person no longer gets a one-frame field of view jump from it.}

Idle Property IdleStop_Loose Auto

Bool bZenWasFirstPerson = False

Function Fragment_0()
	bZenWasFirstPerson = Game.GetCameraState() == 0
	Game.SetPlayerAIDriven(True)
EndFunction

Function Fragment_1()
	Game.SetPlayerAIDriven(False)
	Game.GetPlayer().PlayIdle(IdleStop_Loose)
	If bZenWasFirstPerson && Game.GetCameraState() != 0
		Game.ForceFirstPerson()
	EndIf
	bZenWasFirstPerson = False
EndFunction
