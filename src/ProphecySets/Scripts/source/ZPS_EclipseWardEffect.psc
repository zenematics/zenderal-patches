Scriptname ZPS_EclipseWardEffect extends ActiveMagicEffect
{Prophecy Armor Sets - Set of the Eclipse, bonus III. While the wearer attacks or power attacks with the Arcane
Bladestaff (Prophecy's ZP_Bladestaff, right hand, attuned), Ward (Spell Ward Rank IV: the Spell Ward Rework's bubble)
surrounds them (curator 2026-12-11: "Ward should only be active while left clicking or power attacking"). While the
staff is drawn the script polls the graph every 0.1 s: IsAttacking on (not a bash) raises the ward when none is up,
IsAttacking off dispels it, and so do sheathing or the staff leaving the hand. A ward that breaks mid-combo stays down
until the attacks stop. Only a ward this script cast is dispelled. The poll starts at the end of a draw (SKSE action
8), at a swing (0), at effect start and on load; it stops itself once the staff is not drawn and attuned. Animation
events are not used: other mods' idle and movement clips send PIE events too (the 10:19 test raised it while idle).
Since 2026-12-30 a wand in the right hand works the same (Hogwarts in Skyrim's keyword, with the talent Sorcerer's Wand).
A wand's held power attack releases from an MCO state that does not hold IsAttacking, so for a wand the graph's attack tag
(iState 12, every right-hand attack of the player) counts as attacking too. Both forms are looked up in game: this plugin
does not master Dovapotter.esp, and a save would not fill properties added to an effect that already runs.}

Spell Property Ward Auto                 ; _30E_SpellSpellWard 0F858C (Spell Ward, Rank IV)
Keyword Property MagicWard Auto          ; any ward already on the wearer
Keyword Property Bladestaff Auto         ; ZP_Bladestaff
GlobalVariable Property Attunement Auto  ; 0 none, 1 flame, 2 frost, 3 storm, 4 starlight
Perk Property FlamePerk Auto
Perk Property FrostPerk Auto
Perk Property StormPerk Auto

Float Property kPollSeconds = 0.1 AutoReadOnly
Int Property kAttackState = 12 AutoReadOnly    ; iState of the player's right-hand attacks, charge and release included

Actor me
Bool ours
Bool watching
Bool wand               ; the drawn implement is a wand
Bool wandResolved
Keyword wandKeyword     ; 0_WarpTypeMagicWand, None without Hogwarts in Skyrim
Perk wandPerk           ; ZP_Prophecy_SorcerersWand

Event OnEffectStart(Actor akTarget, Actor akCaster)
	me = akTarget
	RegisterForActorAction(0)
	RegisterForActorAction(8)
	RegisterForActorAction(9)
	Watch()
EndEvent

Event OnEffectFinish(Actor akTarget, Actor akCaster)
	DropWard()
	me = None
EndEvent

Event OnPlayerLoadGame()
	watching = False
	wandResolved = False
	Watch()
EndEvent

Event OnActorAction(Int actionType, Actor akActor, Form source, Int slot)
	If akActor != me
		Return
	EndIf
	If actionType == 9
		DropWard()
	Else
		Watch()
	EndIf
EndEvent

Function Watch()
	If !watching && ImplementReady()
		watching = True
		RegisterForSingleUpdate(kPollSeconds)
	EndIf
EndFunction

Event OnUpdate()
	If !ImplementReady()
		DropWard()
		watching = False
		Return
	EndIf
	If Attacking()
		If !ours && !me.HasMagicEffectWithKeyword(MagicWard)
			Ward.Cast(me, me)
			ours = True
			If wand
				Debug.Trace("[ZPS Eclipse ward] raised (wand)")
			Else
				Debug.Trace("[ZPS Eclipse ward] raised (attunement " + Attunement.GetValueInt() + ")")
			EndIf
		EndIf
	Else
		DropWard()
	EndIf
	RegisterForSingleUpdate(kPollSeconds)
EndEvent

Function DropWard()
	If ours
		ours = False
		If me
			me.DispelSpell(Ward)
		EndIf
		Debug.Trace("[ZPS Eclipse ward] dropped")
	EndIf
EndFunction

Bool Function Attacking()
	If me.GetAnimationVariableBool("IsBashing")
		Return False
	EndIf
	If me.GetAnimationVariableBool("IsAttacking")
		Return True
	EndIf
	Return wand && me.GetAnimationVariableInt("iState") == kAttackState
EndFunction

Bool Function ImplementReady()
	wand = False
	If !me || !me.IsWeaponDrawn()
		Return False
	EndIf
	Weapon held = me.GetEquippedWeapon(False)
	If !held
		Return False
	EndIf
	If held.HasKeyword(Bladestaff)
		Return StaffAttuned()
	EndIf
	If !wandResolved
		ResolveWand()
	EndIf
	If wandKeyword && wandPerk && held.HasKeyword(wandKeyword) && me.HasPerk(wandPerk)
		wand = True
	EndIf
	Return wand
EndFunction

Function ResolveWand()
	wandResolved = True
	wandKeyword = None
	wandPerk = None
	If Game.IsPluginInstalled("Dovapotter.esp")
		wandKeyword = Game.GetFormFromFile(0x892, "Dovapotter.esp") as Keyword
		wandPerk = Game.GetFormFromFile(0xC6D, "Zenderal - Prophecy.esp") as Perk
	EndIf
EndFunction

Bool Function StaffAttuned()
	Int element = Attunement.GetValueInt()
	If element == 1
		Return me.HasPerk(FlamePerk)
	ElseIf element == 2
		Return me.HasPerk(FrostPerk)
	ElseIf element == 3
		Return me.HasPerk(StormPerk)
	EndIf
	Return element == 4
EndFunction
