Scriptname ZP_DarkEffigyEffect extends ActiveMagicEffect
{Prophecy Necromancy - Dark Effigy (a spell, effect lasts Duration on the player). Plants a dark totem in front of the
player (a hagraven's goat pole, War Banner's placing pattern) with an eldritch puff. Once a second, while the effect
lasts, for every living actor within Radius of the totem:
  - each ally (the player, a teammate, a summon or raised corpse the player commands, a Legion of the Damned skeleton)
    carries ArmorSpell (+250 armor, an ability added while near the totem and removed when not: a 2 s spell re-cast
    every second stacked, AmiableGlobe 2026-11-20);
  - each of those that is undead (ActorTypeUndead, or a raised corpse: its reanimate effect carries MagicSummonUndead)
    and is the player's own (commanded or Legion) also heals HealPerSecond, and so does the player (2026-10-26).
Casting it again replaces the totem (the old effect ends and takes its totem with it).
Needs powerofthree's Papyrus Extender (FindAllReferencesOfFormType, GetCommandingActor).}

Static Property Totem Auto                ; HagravenDeadGoatPole01
Explosion Property PlantVisual Auto       ; Willing Sacrifice's eldritch puff, no damage
Spell Property ArmorSpell Auto
Keyword Property ActorTypeUndead Auto
Keyword Property MagicSummonUndead Auto
FormList Property LegionList Auto
Float Property Radius = 512.0 Auto
Float Property HealPerSecond = 2.0 Auto
Float Property PlantDistance = 150.0 Auto
Float Property TotemScale = 1.4 Auto

Int Property kActorCharacter = 62 AutoReadOnly

Actor player
ObjectReference totemRef
Bool finished
Actor[] buffed                             ; allies carrying ArmorSpell right now (at most 32)

Event OnEffectStart(Actor akTarget, Actor akCaster)
	player = akCaster
	Form xmarker = Game.GetForm(0x34)                      ; XMarker 000034:Skyrim.esm
	Float a = player.GetAngleZ()
	ObjectReference spot = player.PlaceAtMe(xmarker)
	spot.MoveTo(player, PlantDistance * Math.Sin(a), PlantDistance * Math.Cos(a), 0.0, False)
	spot.SetAngle(0.0, 0.0, a + 180.0)                     ; facing the player
	totemRef = spot.PlaceAtMe(Totem)
	totemRef.SetScale(TotemScale)
	spot.PlaceAtMe(PlantVisual)
	spot.Delete()
	If finished
		Cleanup()
		Return
	EndIf
	RegisterForSingleUpdate(0.1)
EndEvent

Event OnUpdate()
	If !totemRef || finished
		Return
	EndIf
	ObjectReference[] near = PO3_SKSEFunctions.FindAllReferencesOfFormType(totemRef, kActorCharacter, Radius)
	Actor[] stillNear = new Actor[32]
	Int n = 0
	Int i = 0
	While near && i < near.Length
		Actor a = near[i] as Actor
		If a && !a.IsDead()
			Bool own = PO3_SKSEFunctions.GetCommandingActor(a) == player || LegionList.HasForm(a)
			If a == player || own || a.IsPlayerTeammate()
				If !a.HasSpell(ArmorSpell)
					a.AddSpell(ArmorSpell, False)
				EndIf
				If n < 32
					stillNear[n] = a
					n += 1
				EndIf
				; the player heals too (curator 2026-10-26), at the same rate as their undead
				If a == player || (own && (a.HasKeyword(ActorTypeUndead) || a.HasEffectKeyword(MagicSummonUndead)))
					a.RestoreActorValue("Health", HealPerSecond)
				EndIf
			EndIf
		EndIf
		i += 1
	EndWhile
	; allies that left the totem's reach lose the armor
	i = 0
	While buffed && i < buffed.Length
		Actor b = buffed[i]
		If b && stillNear.Find(b) < 0
			b.RemoveSpell(ArmorSpell)
		EndIf
		i += 1
	EndWhile
	buffed = stillNear
	RegisterForSingleUpdate(1.0)
EndEvent

Function DropArmor()
	Int i = 0
	While buffed && i < buffed.Length
		If buffed[i]
			buffed[i].RemoveSpell(ArmorSpell)
		EndIf
		i += 1
	EndWhile
	buffed = None
EndFunction

Event OnEffectFinish(Actor akTarget, Actor akCaster)
	DropArmor()
	finished = True                       ; OnUpdate stops on it (UnregisterForUpdate here only errors: the effect is gone)
	Cleanup()
EndEvent

Function Cleanup()
	If totemRef
		totemRef.Disable(True)
		totemRef.Delete()
		totemRef = None
	EndIf
EndFunction
