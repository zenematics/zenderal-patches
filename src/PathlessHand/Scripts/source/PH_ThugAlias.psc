Scriptname PH_ThugAlias extends ReferenceAlias
{Zenderal - Pathless Hand: the intro's ambush thug. Tells the intro who killed him (Ostric has a line for himself).}

Event OnDeath(Actor akKiller)
	PH_IntroQuest intro = GetOwningQuest() as PH_IntroQuest
	If intro != None
		intro.ThugDied(akKiller)
	EndIf
EndEvent
