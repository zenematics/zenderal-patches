Scriptname ZP_UtilityDroidEffect extends ActiveMagicEffect
{Prophecy Gadgets - Utility Droid's ability (on the droid). Once a second it counts up two timers:
  - every HealInterval seconds, if the player is within HealRadius and hurt, it restores HealAmount Health to them;
  - every StaggerInterval seconds, while the droid is in combat, it casts StaggerSpell on each living actor hostile to
    the player within StaggerRadius of the droid (powerofthree's Papyrus Extender FindAllReferencesOfFormType, as
    Seismic Stomp does).
One droid at a time, from the droid's side (2026-11-05, curator: the fix must reach existing saves): every tick the
droid checks DroidList (0x946, looked up by ID - no property reaches a running effect). If the list names another
living droid, this one is a duplicate and removes itself (Disable + Delete); if it names none, this one claims the
list. Two droids that both claim converge: the later claim wins, the other sees it next tick. Runs wherever the droid
is, so a save that already holds two or more is cleaned the moment they tick, whatever cell they are in.
  - every ScavengeInterval seconds, out of combat and within HealRadius of the player, it has a ScavengeChance % roll
    to find ScavengeCount Spare Parts for them, at most once every ScavengeHours game hours (curator 2026-11-05:
    "find spare parts ... random but limited to only 1 per 3 hours"; SpareParts looked up by ID on a droid that
    predates the property; the last find is kept as a game-time day in the save).
Existing saves (curator 2026-11-05): a droid placed before a property existed has it at 0 / None in its running
effect (only the record's values at the first apply reach an instance), so Defaults() fills every tunable that reads
as unset with the shipped number, each tick - the scavenging and the one-droid check then work on old droids too.
The two droid talents (curator 2026-12-11, the player learns one of them; ApplyVariant, checked each tick):
  - Juggernaut Chassis: JuggernautScale (3x) the size, JuggernautHealthMult times the Health, JuggernautAbility (a
    shock cloak that only harms the player's enemies, armor, shock resistance), and in combat a Shock Nova every
    NovaEvery s while an enemy is within NovaRadius and chain lightning at its foe every ChainEvery s (JuggernautFight;
    both records only harm the player's enemies) - a frontline tank;
  - Silent Mender: SilentAbility (Invisibility, so enemies never detect it), it never fights (no stagger pulses,
    unaggressive, helps nobody, any combat stopped) and heals SilentHealMult times as much.
How long the droid lasts is the battery's business (ZP_GadgetBattery: 5 minutes of uptime, then it comes apart).
Stops when the droid dies.}

Spell Property StaggerSpell Auto
Spell Property HealSpell Auto              ; ZP_Prophecy_UtilityDroid_Heal: HealAmount through Enderal's heal-other effect, for its look
Float Property HealAmount = 15.0 Auto
Int Property HealInterval = 4 Auto
Float Property HealRadius = 640.0 Auto
Int Property StaggerInterval = 6 Auto
Float Property StaggerRadius = 300.0 Auto
MiscObject Property SpareParts Auto        ; _00E_CraftingPieces 0773ED
Int Property ScavengeInterval = 60 Auto      ; seconds between rolls
Float Property ScavengeChance = 15.0 Auto     ; % per roll
Float Property ScavengeHours = 3.0 Auto       ; game hours between finds, at least
Int Property ScavengeCount = 1 Auto
Perk Property JuggernautPerk Auto          ; Juggernaut Chassis (gad8)
Perk Property SilentPerk Auto              ; Silent Mender (gad9)
Spell Property JuggernautAbility Auto
Spell Property SilentAbility Auto
Float Property JuggernautScale = 3.0 Auto
Float Property JuggernautHealthMult = 3.0 Auto
Float Property SilentHealMult = 2.0 Auto
; Juggernaut Chassis / Silent Mender heal this often instead of HealInterval (curator 2026-12-11)
Int Property VariantHealInterval = 2 Auto
; the Juggernaut's Shock Nova (Flow State's explosion) and chain lightning (Twin Effigies' bolt); the bolt leaves
; ChainSource (FXEmptyActivator) at the droid's chest, since an actor source fires along its facing
Explosion Property JuggernautNova Auto
Spell Property JuggernautChain Auto
Activator Property ChainSource Auto
Int Property NovaEvery = 10 Auto
Float Property NovaRadius = 300.0 Auto
Int Property ChainEvery = 6 Auto
Float Property ChainRange = 2000.0 Auto

Int Property kActorCharacter = 62 AutoReadOnly
; the talents' records, for a droid whose effect predates the properties (tools/01 asserts these IDs)
Int Property kJuggernautPerk = 0x000BDC AutoReadOnly
Int Property kSilentPerk = 0x000BDD AutoReadOnly
Int Property kJuggernautAbility = 0x000BD7 AutoReadOnly
Int Property kSilentAbility = 0x000BDA AutoReadOnly
Int Property kJuggernautNova = 0x00093D AutoReadOnly
Int Property kJuggernautChain = 0x000B86 AutoReadOnly

Actor me
Int healTick
Int staggerTick
Int scavengeTick
Float lastFindDay = -1000.0   ; game time (days) of the last find
FormList droidList      ; ZP_Prophecy_UtilityDroid_Current, looked up by ID (see the top)
Int variant = -1        ; 0 plain, 1 Juggernaut Chassis, 2 Silent Mender (-1 = not applied yet)
Float plainHealth       ; the droid's Health before the Juggernaut's multiplier
Int novaTick
Int chainTick
ObjectReference chainSrc

Event OnEffectStart(Actor akTarget, Actor akCaster)
	me = akTarget
	RegisterForSingleUpdate(1.0)
EndEvent

Event OnEffectFinish(Actor akTarget, Actor akCaster)
	me = None
	If chainSrc
		chainSrc.Delete()
		chainSrc = None
	EndIf
EndEvent

Event OnUpdate()
	If !me || me.IsDead()
		Return
	EndIf
	Defaults()
	If IsDuplicate()
		Debug.Trace("ZP_UtilityDroidEffect: duplicate droid " + me + " removed; keeping " + droidList.GetAt(0))
		me.Disable()
		me.Delete()
		me = None
		Return
	EndIf
	Actor player = Game.GetPlayer()
	ApplyVariant(player)
	If variant == 2 && me.IsInCombat()
		me.StopCombat()          ; the Silent Mender never fights
	EndIf
	healTick += 1
	Int healEvery = HealInterval
	If variant > 0 && VariantHealInterval > 0
		healEvery = VariantHealInterval   ; Juggernaut Chassis / Silent Mender: more often (curator 2026-12-11)
	EndIf
	If healTick >= healEvery
		healTick = 0
		If me.GetDistance(player) <= HealRadius && player.GetActorValuePercentage("Health") < 1.0
			Heal(player)
			If variant == 2 && SilentHealMult > 1.0
				player.RestoreActorValue("Health", HealAmount * (SilentHealMult - 1.0))
			EndIf
		EndIf
	EndIf
	scavengeTick += 1
	If scavengeTick >= ScavengeInterval
		scavengeTick = 0
		If !me.IsInCombat() && me.GetDistance(player) <= HealRadius && (Utility.GetCurrentGameTime() - lastFindDay) * 24.0 >= ScavengeHours
			If Utility.RandomFloat(0.0, 100.0) < ScavengeChance
				Scavenge(player)
			EndIf
		EndIf
	EndIf
	staggerTick += 1
	If staggerTick >= StaggerInterval && me.IsInCombat() && variant != 2
		staggerTick = 0
		ObjectReference[] near = PO3_SKSEFunctions.FindAllReferencesOfFormType(me, kActorCharacter, StaggerRadius)
		Int i = 0
		While near && i < near.Length
			Actor a = near[i] as Actor
			If a && a != me && a != player && !a.IsDead() && a.IsHostileToActor(player)
				StaggerSpell.Cast(me, a)
			EndIf
			i += 1
		EndWhile
	EndIf
	If variant == 1 && me.IsInCombat()
		JuggernautFight(player)
	EndIf
	RegisterForSingleUpdate(1.0)
EndEvent

; the Juggernaut Chassis in combat (curator 2026-12-11): a Shock Nova when an enemy is close, chain lightning at its foe
Function JuggernautFight(Actor akPlayer)
	novaTick += 1
	chainTick += 1
	If novaTick >= NovaEvery && JuggernautNova && EnemyWithin(akPlayer, NovaRadius)
		novaTick = 0
		me.PlaceAtMe(JuggernautNova)
	EndIf
	If chainTick >= ChainEvery && JuggernautChain
		Actor t = me.GetCombatTarget()
		If t && !t.IsDead() && t.IsHostileToActor(akPlayer) && me.GetDistance(t) <= ChainRange
			chainTick = 0
			If !chainSrc && ChainSource
				chainSrc = me.PlaceAtMe(ChainSource, 1, False, False)
			EndIf
			If chainSrc
				chainSrc.MoveTo(me, 0.0, 0.0, 40.0 * me.GetScale())
				JuggernautChain.RemoteCast(chainSrc, me, t)
			Else
				JuggernautChain.Cast(me, t)
			EndIf
		EndIf
	EndIf
EndFunction

Bool Function EnemyWithin(Actor akPlayer, Float afRadius)
	ObjectReference[] near = PO3_SKSEFunctions.FindAllReferencesOfFormType(me, kActorCharacter, afRadius)
	Int i = 0
	While near && i < near.Length
		Actor a = near[i] as Actor
		If a && a != me && a != akPlayer && !a.IsDead() && a.IsHostileToActor(akPlayer)
			Return True
		EndIf
		i += 1
	EndWhile
	Return False
EndFunction

; the shipped values for anything a pre-property droid's effect holds as unset (0 / None / 0.0)
Function Defaults()
	If HealInterval <= 0
		HealInterval = 4
	EndIf
	If HealRadius <= 0.0
		HealRadius = 640.0
	EndIf
	If HealAmount <= 0.0
		HealAmount = 15.0
	EndIf
	If StaggerInterval <= 0
		StaggerInterval = 6
	EndIf
	If StaggerRadius <= 0.0
		StaggerRadius = 300.0
	EndIf
	If ScavengeInterval <= 0
		ScavengeInterval = 60
	EndIf
	If ScavengeChance <= 0.0
		ScavengeChance = 15.0
	EndIf
	If ScavengeHours <= 0.0
		ScavengeHours = 3.0
	EndIf
	If ScavengeCount < 1
		ScavengeCount = 1
	EndIf
	If !SpareParts
		SpareParts = Game.GetFormFromFile(0x0773ED, "Skyrim.esm") as MiscObject
	EndIf
	If !StaggerSpell
		StaggerSpell = Game.GetFormFromFile(0x000943, "Zenderal - Prophecy.esp") as Spell
	EndIf
	If !JuggernautPerk
		JuggernautPerk = Game.GetFormFromFile(kJuggernautPerk, "Zenderal - Prophecy.esp") as Perk
	EndIf
	If !SilentPerk
		SilentPerk = Game.GetFormFromFile(kSilentPerk, "Zenderal - Prophecy.esp") as Perk
	EndIf
	If !JuggernautAbility
		JuggernautAbility = Game.GetFormFromFile(kJuggernautAbility, "Zenderal - Prophecy.esp") as Spell
	EndIf
	If !SilentAbility
		SilentAbility = Game.GetFormFromFile(kSilentAbility, "Zenderal - Prophecy.esp") as Spell
	EndIf
	If JuggernautScale <= 0.0
		JuggernautScale = 3.0
	EndIf
	If !JuggernautNova
		JuggernautNova = Game.GetFormFromFile(kJuggernautNova, "Zenderal - Prophecy.esp") as Explosion
	EndIf
	If !JuggernautChain
		JuggernautChain = Game.GetFormFromFile(kJuggernautChain, "Zenderal - Prophecy.esp") as Spell
	EndIf
	If !ChainSource
		ChainSource = Game.GetFormFromFile(0x0B79FF, "Skyrim.esm") as Activator
	EndIf
	If NovaEvery <= 0
		NovaEvery = 10
	EndIf
	If NovaRadius <= 0.0
		NovaRadius = 300.0
	EndIf
	If ChainEvery <= 0
		ChainEvery = 6
	EndIf
	If ChainRange <= 0.0
		ChainRange = 2000.0
	EndIf
	If JuggernautHealthMult <= 0.0
		JuggernautHealthMult = 3.0
	EndIf
	If SilentHealMult <= 0.0
		SilentHealMult = 2.0
	EndIf
	If VariantHealInterval <= 0
		VariantHealInterval = 2
	EndIf
EndFunction

; The droid talent the player has learned decides what this droid is (they are exclusive; a Respec can change it).
Function ApplyVariant(Actor akPlayer)
	Int want = 0
	If JuggernautPerk && akPlayer.HasPerk(JuggernautPerk)
		want = 1
	ElseIf SilentPerk && akPlayer.HasPerk(SilentPerk)
		want = 2
	EndIf
	If variant == -1
		; this effect instance is new (placed, or restarted on a cell reload): read what the droid already is, so the
		; Health multiplier is never applied twice (SetScale and SetActorValue stay on the droid)
		variant = 0
		If JuggernautAbility && me.HasSpell(JuggernautAbility)
			variant = 1
			plainHealth = me.GetBaseActorValue("Health") / JuggernautHealthMult
		ElseIf SilentAbility && me.HasSpell(SilentAbility)
			variant = 2
		EndIf
	EndIf
	If want == variant
		Return
	EndIf
	If variant == 1                    ; undo the Juggernaut
		me.SetScale(1.0)
		If plainHealth > 0.0
			me.SetActorValue("Health", plainHealth)
		EndIf
		me.RemoveSpell(JuggernautAbility)
	ElseIf variant == 2                ; undo the Silent Mender
		me.RemoveSpell(SilentAbility)
		me.SetActorValue("Aggression", 1.0)
		me.SetActorValue("Assistance", 2.0)
	EndIf
	variant = want
	If want == 1
		plainHealth = me.GetBaseActorValue("Health")
		me.SetScale(JuggernautScale)
		me.SetActorValue("Health", plainHealth * JuggernautHealthMult)
		me.RestoreActorValue("Health", 100000.0)
		me.AddSpell(JuggernautAbility, False)
	ElseIf want == 2
		me.AddSpell(SilentAbility, False)
		me.SetActorValue("Aggression", 0.0)        ; unaggressive
		me.SetActorValue("Assistance", 0.0)        ; helps nobody
		me.StopCombat()
	EndIf
EndFunction

; True when DroidList names another living droid (this one must go); claims the list when it names none.
Bool Function IsDuplicate()
	If !droidList
		droidList = Game.GetFormFromFile(0x000946, "Zenderal - Prophecy.esp") as FormList
		If !droidList
			Return False
		EndIf
	EndIf
	Actor keeper = None
	If droidList.GetSize() > 0
		keeper = droidList.GetAt(0) as Actor
	EndIf
	If keeper == me
		Return False
	EndIf
	If keeper && !keeper.IsDead() && !keeper.IsDisabled()
		Return True
	EndIf
	droidList.Revert()
	droidList.AddForm(me)
	Return False
EndFunction

Function Scavenge(Actor akPlayer)
	If !SpareParts
		SpareParts = Game.GetFormFromFile(0x0773ED, "Skyrim.esm") as MiscObject
	EndIf
	If !SpareParts || ScavengeCount < 1
		Return
	EndIf
	lastFindDay = Utility.GetCurrentGameTime()
	akPlayer.AddItem(SpareParts, ScavengeCount, true)
	If ScavengeCount == 1
		Debug.Notification("Your Utility Droid found a Spare Part.")
	Else
		Debug.Notification("Your Utility Droid found " + ScavengeCount + " Spare Parts.")
	EndIf
EndFunction

Function Heal(Actor akPlayer)
	; the heal is a spell cast at the player (curator 2026-10-23: "an effect for when the droid heals me"): Enderal's
	; RestoreHealthFFActor shows its healing shimmer on them. A droid already out when this shipped has no HealSpell
	; (a property added to a running effect stays None in the save), so it is looked up, and the bare heal is the fallback.
	If !HealSpell
		HealSpell = Game.GetFormFromFile(0x0009AF, "Zenderal - Prophecy.esp") as Spell
	EndIf
	If HealSpell
		HealSpell.RemoteCast(me, me, akPlayer)
	Else
		akPlayer.RestoreActorValue("Health", HealAmount)
	EndIf
EndFunction
