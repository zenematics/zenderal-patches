Scriptname PH_PennyRecallEffect extends ActiveMagicEffect
{Zenderal - Pathless Hand: a Scroll: Teleport to the Honest Penny read by a jail-break prisoner, then set down by the
 round table in The Honest Penny. Ninth round: the prisoner plays Enderal's own teleport (_00E_TeleportControl's
 TeleportIn on the player: the ascend idle, the protection-spell sound, the time-fade shader, then the blue NPC teleport
 flash where they stood); the first build only waited and moved them, so they blinked out with no effect. The job is told
 before and after (RecallBegin/Recalled): it used to read the arrival from the prisoner's cell, which is nothing while
 the Penny is unloaded, and its follow catch-up set them back next to the player.}

ObjectReference Property PennyMark Auto
Quest Property JobsQuest Auto
Idle Property AscendMale Auto              ; IdleT02AscendMale
Idle Property AscendFemale Auto            ; IdleT02AscendFemale
Sound Property ProtectionSound Auto        ; _00E_MagicProtectionSpellM
EffectShader Property FadeOutShader Auto   ; TimeFadeOut01FXS
Explosion Property TeleportFlash Auto      ; _00E_NPCOorbayaTeleportExplosionBlue
Sound Property DoneSound Auto              ; _00E_A2_Ghostwalk_TeleportDoneSound

Event OnEffectStart(Actor akTarget, Actor akCaster)
	PH_JobsQuest jobs = JobsQuest as PH_JobsQuest
	If jobs != None
		jobs.RecallBegin(akTarget)
	EndIf
	akTarget.SetDontMove(True)
	If akTarget.GetLeveledActorBase().GetSex() == 1
		akTarget.PlayIdle(AscendFemale)
	Else
		akTarget.PlayIdle(AscendMale)
	EndIf
	ProtectionSound.Play(akTarget)
	Utility.Wait(2.7)
	FadeOutShader.Play(akTarget)
	Utility.Wait(1.3)
	akTarget.PlaceAtMe(TeleportFlash)
	DoneSound.Play(akTarget)
	FadeOutShader.Stop(akTarget)
	akTarget.SetDontMove(False)
	akTarget.MoveTo(PennyMark)
	Debug.SendAnimationEvent(akTarget, "IdleForceDefaultState")
	akTarget.EvaluatePackage()
	Debug.Trace("[PH jobs] prisoner recalled to the Penny")
	If jobs != None
		jobs.Recalled(akTarget)
	EndIf
EndEvent
