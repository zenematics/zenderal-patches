Scriptname PH_TrapdoorAlias extends ReferenceAlias
{Zenderal - Pathless Hand: the Ark Prison trapdoor down to the sewer (13F9B6, Benno's "old way"). SureAI's own script
 blocks it until NQ_G_07 reaches its escape; while a jail break runs, the job lets the player through it too.}

Event OnActivate(ObjectReference akActionRef)
	PH_JobsQuest jobs = GetOwningQuest() as PH_JobsQuest
	If jobs == None || !jobs.RouteOpen || akActionRef != Game.GetPlayer() || jobs.QuestOpensTrapdoor()
		Return
	EndIf
	GetReference().Activate(akActionRef, True)
EndEvent
