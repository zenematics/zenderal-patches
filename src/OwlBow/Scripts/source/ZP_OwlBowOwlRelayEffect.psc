Scriptname ZP_OwlBowOwlRelayEffect extends ActiveMagicEffect
{Snowfall's enchantment calls Prophecy's Andrasta's Owl (2026-12-06). The owl normally rides Prophecy's shared bow-hit
spell (ApplyCombatHitSpell, one spell per hit), which did not bring it with Snowfall; the weapon enchantment is cast
apart from that slot. Same rules as Prophecy's ZP_SendRavenEffect: one owl, stamped, redirected by later hits. Forms by
GetFormFromFile, so Owl Bow keeps no Prophecy master. Logs [ZP Snowfall owl].}

String Property ProphecyFile = "Zenderal - Prophecy.esp" AutoReadOnly
Int Property OwlPerkID = 0x951 AutoReadOnly        ; ZP_Prophecy_SendaRaven (Andrasta's Owl talent)
Int Property RavensID = 0x968 AutoReadOnly         ; the owl list
Int Property RavenBrainID = 0x97D AutoReadOnly     ; ZP_Prophecy_SendRaven_RavenAbility
Int Property BirdBaseID = 0x97F AutoReadOnly       ; ZP_Prophecy_SendOwl_Owl
Int Property SpawnSoundID = 0x981 AutoReadOnly     ; ZP_Prophecy_SendOwl_SpawnMarker
String Property MarkerAV = "Variable08" AutoReadOnly
Float Property MarkerValue = 7.0 AutoReadOnly
Float Property HealthBase = 50.0 AutoReadOnly
Float Property HealthPerLevel = 5.0 AutoReadOnly
Float Property FetchDistance = 3000.0 AutoReadOnly
Float Property Settle = 0.4 AutoReadOnly           ; let Prophecy's own effect go first when the hit spell does bring it

Event OnEffectStart(Actor akTarget, Actor akCaster)
	Actor player = Game.GetPlayer()
	If akCaster != player || !akTarget || akTarget.IsDead() || akTarget.IsPlayerTeammate()
		Return
	EndIf
	Perk owlPerk = Game.GetFormFromFile(OwlPerkID, ProphecyFile) as Perk
	If !owlPerk || !player.HasPerk(owlPerk)
		Return
	EndIf
	FormList ravens = Game.GetFormFromFile(RavensID, ProphecyFile) as FormList
	Spell brain = Game.GetFormFromFile(RavenBrainID, ProphecyFile) as Spell
	ActorBase birdBase = Game.GetFormFromFile(BirdBaseID, ProphecyFile) as ActorBase
	If !ravens || !brain || !birdBase
		Debug.Trace("[ZP Snowfall owl] Prophecy forms missing: list " + ravens + ", brain " + brain + ", bird " + birdBase)
		Return
	EndIf
	Utility.Wait(Settle)
	Actor current = None
	If ravens.GetSize() > 0
		current = ravens.GetAt(0) as Actor
	EndIf
	If current && current.GetActorValue(MarkerAV) == MarkerValue && !current.IsDead() && !current.IsDisabled()
		If !current.Is3DLoaded() || current.GetDistance(player) > FetchDistance
			current.StopTranslation()
			current.MoveTo(player, 0.0, 0.0, 150.0)
		EndIf
		If !akTarget.IsDead()
			current.StartCombat(akTarget)
		EndIf
		Debug.Trace("[ZP Snowfall owl] hit " + akTarget + ": owl " + current + " sent after it")
		Return
	EndIf
	If current && current.GetActorValue(MarkerAV) != MarkerValue
		current.StopTranslation()
		current.Disable(True)                   ; an older build's raven: replace it (Prophecy's rule)
		current.Delete()
	EndIf
	ravens.Revert()
	Actor bird = player.PlaceActorAtMe(birdBase)
	If !bird
		Debug.Trace("[ZP Snowfall owl] hit " + akTarget + ": placing the owl failed")
		Return
	EndIf
	bird.SetActorValue(MarkerAV, MarkerValue)
	ravens.AddForm(bird)
	bird.RemoveFromAllFactions()
	bird.AddToFaction(Game.GetFormFromFile(0x000DB1, "Skyrim.esm") as Faction)
	bird.SetPlayerTeammate(True, False)
	bird.IgnoreFriendlyHits(True)
	bird.SetActorValue("Health", HealthBase + HealthPerLevel * player.GetLevel())
	bird.MoveTo(player, 0.0, 0.0, 150.0)
	bird.AddSpell(brain, False)
	Sound caw = Game.GetFormFromFile(SpawnSoundID, ProphecyFile) as Sound
	If caw
		caw.Play(bird)
	EndIf
	If !akTarget.IsDead()
		bird.StartCombat(akTarget)
	EndIf
	Debug.Trace("[ZP Snowfall owl] hit " + akTarget + ": owl " + bird + " called")
EndEvent
