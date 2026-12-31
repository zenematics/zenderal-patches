Scriptname ZP_CastFromFileEffect extends ActiveMagicEffect
{Prophecy Occult (2026-12-31): a talent whose spell lives in a plugin Prophecy does not master - Marvellite's Forbidden
Witchcraft (MarVell117, Nexus 204590; the curator holds his permission). The talent's Voice spell carries this effect; it
looks the real spell up by FormID in File (nothing happens while that plugin is not loaded, as the menu's gifts) and casts it
on the player. Forbidden Witchcraft's spells are Self-cast triggers: its own DLL does the targeting and the souls, so a
script cast is the same as a hand cast. Cooldown and fever as ZP_LegionEffect: refused while CooldownEffect is on the
player; FeverCost Arcane Fever through Zen Traits' ZenTraits_ArcaneFeverScript (Zen Traits.esp 0x802) when it is
loaded, else a plain ModAV with Mental Expert's x0.67; refused when the cost would reach 100. FeverCost 0 = no fever.}

String Property File = "Marvellite - Forbidden Witchcraft.esp" Auto
Int Property FormID Auto                   ; the spell's object id in File (0x8D5 = Death Pact)
String Property Missing = "That talent needs Forbidden Witchcraft." Auto
Message Property FeverMessage Auto         ; _00E_Player_sArcaneFeverIncreased
ImageSpaceModifier Property FeverImod Auto ; _00E_ArkanistenfieberIMOD
Perk Property MentalExpert Auto            ; _00E_Class_Thaumaturge_P07_MentalExpert
Float Property FeverCost = 0.0 Auto
Spell Property CooldownSpell Auto          ; the talent's own cooldown: the shout's recovery is shared, so
MagicEffect Property CooldownEffect Auto   ; each talent runs its own timer - refused while this effect is on the caster
String Property NotReady = "That talent is not ready yet." Auto
; 2026-12-31 20:45 (curator: "they all have the same cooldown so if I use one i can't use the others"): the talent's own clock,
; independent of the voice recovery and of any magic effect. ReadyAt holds the game time (days) the talent is ready again;
; CooldownSeconds is real seconds, turned into game days through TimeScale (00003A). Empty ReadyAt or 0 = no such clock.
GlobalVariable Property ReadyAt Auto
Float Property CooldownSeconds = 0.0 Auto
GlobalVariable Property TimeScale Auto

Float Function GameDaysFor(Float realSeconds)
	Float scale = 20.0
	If TimeScale
		scale = TimeScale.GetValue()
	EndIf
	If scale < 1.0
		scale = 1.0
	EndIf
	Return realSeconds * scale / 86400.0
EndFunction

Event OnEffectStart(Actor akTarget, Actor akCaster)
	Actor player = akCaster
	If !player
		player = akTarget
	EndIf
	If !player
		Return
	EndIf
	Spell real = Game.GetFormFromFile(FormID, File) as Spell
	If !real
		If player == Game.GetPlayer()
			Debug.Notification(Missing)
		EndIf
		Return
	EndIf
	If CooldownEffect && player.HasMagicEffect(CooldownEffect)
		Debug.Notification(NotReady)
		Return
	EndIf
	If ReadyAt && CooldownSeconds > 0.0
		Float now = Utility.GetCurrentGameTime()
		If now < ReadyAt.GetValue()
			Int left = ((ReadyAt.GetValue() - now) / GameDaysFor(1.0)) as Int
			Debug.Notification(NotReady + " (" + left + " s)")
			Return
		EndIf
	EndIf
	If FeverCost > 0.0
		ZenTraits_ArcaneFeverScript zen = (Game.GetFormFromFile(0x802, "Zen Traits.esp") as Quest) as ZenTraits_ArcaneFeverScript
		Float cost = FeverCost
		If zen
			cost = -zen.ApplyIncreaseFeverMods(-FeverCost)
		ElseIf player.HasPerk(MentalExpert)
			cost = cost * 0.67
		EndIf
		If -player.GetActorValue("LastFlattered") + cost >= 100.0
			Debug.Notification("Your Arcane Fever is too high for that.")
			Return
		EndIf
		If zen
			zen.ModFever(-FeverCost, True)
		Else
			player.ModActorValue("LastFlattered", -cost)
			FeverMessage.Show(cost, -player.GetActorValue("LastFlattered"))
			FeverImod.Apply()
		EndIf
	EndIf
	If CooldownSpell
		CooldownSpell.Cast(player, player)
	EndIf
	If ReadyAt && CooldownSeconds > 0.0
		ReadyAt.SetValue(Utility.GetCurrentGameTime() + GameDaysFor(CooldownSeconds))
	EndIf
	real.Cast(player, player)
EndEvent
