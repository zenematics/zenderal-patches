Scriptname ZMP_ResistDepletionScript extends ReferenceAlias
{Spells that land on the player wear down the resistance they are resisted by; it comes back once they stop. See arch-docs/patches/MagicPatches.md.}

; Curator (2026-12-08): "make it so resistances deplete but a small percentage per hit from said element / magic ...
; let it drop in 5% for single cast spells, for channeled spells have it drop by 1% per second they hit you."
; Elements: 0 fire, 1 frost, 2 shock, 3 magic (the effect's own resistance; poison and disease are left alone).

Actor Property PlayerRef Auto

Float Property HitStep = 5.0 AutoReadOnly       ; points per single-cast spell
Float Property ChannelStep = 1.0 AutoReadOnly   ; points per second of a channelled spell
Float Property CastWindow = 0.3 AutoReadOnly    ; one caster's effects of one element this close together = one cast
Float Property RepeatWindow = 1.25 AutoReadOnly ; the same effect from the same caster again this soon = a channel tick
Float Property ChannelGap = 1.5 AutoReadOnly    ; contacts this close together are one channel
Float Property RecoverDelay = 6.0 AutoReadOnly  ; seconds after the last hit of an element before it comes back
Float Property RecoverRate = 2.0 AutoReadOnly   ; points a second once it does
Int Property RingSize = 8 AutoReadOnly

Float[] Taken                 ; points taken off each resistance and not yet given back
Float[] LastHit               ; real time of the last hit or contact of each element
Float[] CastTime              ; real time of each element's last counted cast
ObjectReference[] CastCaster
Float[] ChanLast              ; real time of each element's last channel contact
Float[] ChanAcc               ; contact seconds not yet charged
MagicEffect[] ChanEffect      ; the concentration effect a channel is using (checked by the tick)
MagicEffect[] RingEffect      ; recent single-cast landings, to tell a re-applied effect from a new cast
ObjectReference[] RingCaster
Float[] RingTime
Int RingNext
Float Cap = 85.0
Bool Busy
Bool Ticking

Event OnInit()
	Setup()
EndEvent

Event OnPlayerLoadGame()
	Setup()
	; Utility.GetCurrentRealTime() starts again at 0 every launch: no saved timestamp means anything now.
	Float now = Utility.GetCurrentRealTime()
	Int i = 0
	While i < 4
		LastHit[i] = now
		CastTime[i] = -100.0
		CastCaster[i] = None
		ChanLast[i] = -100.0
		ChanAcc[i] = 0.0
		ChanEffect[i] = None
		i += 1
	EndWhile
	i = 0
	While i < RingSize
		RingTime[i] = -100.0
		i += 1
	EndWhile
	Busy = False
	Ticking = False
	If Pending()
		StartTick()
	EndIf
EndEvent

Function Setup()
	If !Taken
		Taken = new Float[4]
		LastHit = new Float[4]
		CastTime = new Float[4]
		CastCaster = new ObjectReference[4]
		ChanLast = new Float[4]
		ChanAcc = new Float[4]
		ChanEffect = new MagicEffect[4]
		RingEffect = new MagicEffect[8]
		RingCaster = new ObjectReference[8]
		RingTime = new Float[8]
	EndIf
	Float c = Game.GetGameSettingFloat("fPlayerMaxResistance")
	If c > 0.0
		Cap = c
	EndIf
EndFunction

Event OnMagicEffectApply(ObjectReference akCaster, MagicEffect akEffect)
	If !akEffect || akCaster == PlayerRef
		Return
	EndIf
	Int i = Element(akEffect.GetResistance())
	If i < 0
		Return
	EndIf
	If !akEffect.IsEffectFlagSet(0x00000001) && !akEffect.IsEffectFlagSet(0x00000004)
		Return ; neither hostile nor detrimental
	EndIf
	If akEffect.GetDeliveryType() == 1
		Return ; contact: enchanted weapons, creature claws and bites, ground hazards
	EndIf
	Int cast = akEffect.GetCastingType()
	If cast == 0
		Return ; constant effect
	EndIf
	If !Taken
		Setup()
	EndIf
	Float now = Utility.GetCurrentRealTime()
	If cast == 2
		Contact(i, now, akEffect)
	ElseIf Repeat(akEffect, akCaster, now)
		Contact(i, now, None)
	ElseIf now - CastTime[i] >= CastWindow || akCaster != CastCaster[i]
		CastTime[i] = now
		CastCaster[i] = akCaster
		Wear(i, HitStep, now, "cast")
	EndIf
EndEvent

; True when this effect already landed from this caster within RepeatWindow (a cloak or a re-applying spell);
; otherwise remembers it and returns False.
Bool Function Repeat(MagicEffect akEffect, ObjectReference akCaster, Float afNow)
	Int n = 0
	While n < RingSize
		If RingEffect[n] == akEffect && RingCaster[n] == akCaster && afNow - RingTime[n] < RepeatWindow
			RingTime[n] = afNow
			Return True
		EndIf
		n += 1
	EndWhile
	RingEffect[RingNext] = akEffect
	RingCaster[RingNext] = akCaster
	RingTime[RingNext] = afNow
	RingNext = (RingNext + 1) % RingSize
	Return False
EndFunction

; Channel time is counted between contacts, so several effects of one spell (or several casters) never charge twice.
Function Contact(Int i, Float afNow, MagicEffect akConc)
	If akConc
		ChanEffect[i] = akConc
	EndIf
	Float gap = afNow - ChanLast[i]
	ChanLast[i] = afNow
	LastHit[i] = afNow
	If gap >= ChannelGap
		ChanAcc[i] = 0.0
	ElseIf gap > 0.0
		ChanAcc[i] = ChanAcc[i] + gap
	EndIf
	If ChanAcc[i] >= 1.0
		ChanAcc[i] = ChanAcc[i] - 1.0
		Wear(i, ChannelStep, afNow, "channel")
	Else
		StartTick()
	EndIf
EndFunction

; Takes afPoints off the resistance as it counts (over the cap counts as the cap), never below 0.
Function Wear(Int i, Float afPoints, Float afNow, String asWhy)
	LastHit[i] = afNow
	Lock()
	String av = AVName(i)
	Float cur = PlayerRef.GetActorValue(av)
	Float counted = cur
	If counted > Cap
		counted = Cap
	EndIf
	Float down = counted - afPoints
	If down < 0.0
		down = 0.0
	EndIf
	Float amount = cur - down
	If amount > 0.0
		PlayerRef.ModActorValue(av, -amount)
		Taken[i] = Taken[i] + amount
	EndIf
	Busy = False
	If amount > 0.0
		Debug.Trace("[ZMP resist] " + av + " " + cur + " -> " + down + " (" + asWhy + ")")
	EndIf
	StartTick()
EndFunction

Function Recover(Int i, Float afPoints)
	Lock()
	Float amount = afPoints
	If amount > Taken[i]
		amount = Taken[i]
	EndIf
	If amount > 0.0
		PlayerRef.ModActorValue(AVName(i), amount)
		Taken[i] = Taken[i] - amount
	EndIf
	Busy = False
	If Taken[i] <= 0.0 && amount > 0.0
		Taken[i] = 0.0
		Debug.Trace("[ZMP resist] " + AVName(i) + " back in full")
	EndIf
EndFunction

Function Lock()
	Int spins = 0
	While Busy && spins < 50
		Utility.WaitMenuMode(0.02)
		spins += 1
	EndWhile
	Busy = True
EndFunction

Function StartTick()
	If !Ticking
		Ticking = True
		RegisterForSingleUpdate(1.0)
	EndIf
EndFunction

Bool Function Pending()
	Int i = 0
	While i < 4
		If Taken[i] > 0.0 || ChanEffect[i]
			Return True
		EndIf
		i += 1
	EndWhile
	Return False
EndFunction

Event OnUpdate()
	Float now = Utility.GetCurrentRealTime()
	Int i = 0
	While i < 4
		If ChanEffect[i]
			If PlayerRef.HasMagicEffect(ChanEffect[i])
				Contact(i, now, None) ; the channel goes on even if the engine sends no further apply events
			Else
				ChanEffect[i] = None
			EndIf
		EndIf
		If Taken[i] > 0.0 && now - LastHit[i] >= RecoverDelay
			Recover(i, RecoverRate)
		EndIf
		i += 1
	EndWhile
	If Pending()
		RegisterForSingleUpdate(1.0)
	Else
		Ticking = False
		If Pending() ; a hit that landed while this tick ran
			StartTick()
		EndIf
	EndIf
EndEvent

Int Function Element(String asAV)
	If asAV == "FireResist"
		Return 0
	ElseIf asAV == "FrostResist"
		Return 1
	ElseIf asAV == "ElectricResist"
		Return 2
	ElseIf asAV == "MagicResist"
		Return 3
	EndIf
	Return -1
EndFunction

String Function AVName(Int i)
	If i == 0
		Return "FireResist"
	ElseIf i == 1
		Return "FrostResist"
	ElseIf i == 2
		Return "ElectricResist"
	EndIf
	Return "MagicResist"
EndFunction
