Scriptname ZenTraits_AeternaVeinsScript extends activemagiceffect
{Zen Traits' Aeterna Veins (shazdeh, MIT), forked by Zenderal - Traits (curator 2026-10-25: the -20% max Health cut
follows every change to max Health, and no full heal).
Upstream added DebuffSpell (a Health debuff sized by its perk's ModSpellMagnitude MultiplyAVMult Health 0.2 entry,
which reads Health as it is, hence its RestoreAV 10000 first) and re-added it on PO3's OnLevelIncrease only. Now the
cut is 20% of the uncut maximum (GetActorValueMax + the cut in force), checked every second, and only the difference is
applied, in one ModActorValue: see ZEN_TR_PoolPenaltyEffect, which does the same for Zenderal's traits (2027-01-01;
before, the ability ZEN_TR_AeternaVeinsPenaltyAb 0x86F was removed and re-added, and the HUD number flickered).
Upstream's debuff and that ability are only taken off saves that have them. Properties unchanged: a script-only
replacement must keep them; the ability is found by FormID.}

Import PO3_Events_AME

Spell Property DebuffSpell Auto
Actor Property PlayerRef Auto

Spell penalty
Float applied
Bool finished
Bool moved ; the cut in force is ours (ModActorValue), not the old ability's

Event OnEffectStart(Actor akTarget, Actor akCaster)
    Begin()
EndEvent

; saves made with upstream's script: drop its debuff and start the live cut
Event OnPlayerLoadGame()
    Begin()
EndEvent

; upstream's level-up registration, still live in older saves
Event OnLevelIncrease(int aiLevel)
    Refresh()
EndEvent

Event OnUpdate()
    If finished
        Return
    EndIf
    Refresh()
    If !finished
        RegisterForSingleUpdate(1.0)
    EndIf
EndEvent

Event OnEffectFinish(Actor akTarget, Actor akCaster)
    finished = True
    Float back = applied
    applied = 0.0
    If moved && back != 0.0
        PlayerRef.ModActorValue("Health", back)
    EndIf
    PlayerRef.RemoveSpell(DebuffSpell)
    If penalty
        PlayerRef.RemoveSpell(penalty)
    EndIf
    UnregisterForLevelIncrease(Self)
EndEvent

Function Begin()
    If finished
        Return
    EndIf
    PlayerRef.RemoveSpell(DebuffSpell)
    UnregisterForLevelIncrease(Self)
    Refresh()
    If !finished
        RegisterForSingleUpdate(1.0)
    EndIf
EndFunction

Function Refresh()
    If !moved
        If !penalty
            penalty = Game.GetFormFromFile(0x00086F, "Zenderal - Traits.esp") as Spell
        EndIf
        If penalty && PlayerRef.HasSpell(penalty)
            PlayerRef.RemoveSpell(penalty)
            Utility.Wait(0.5)
        EndIf
        If finished
            Return
        EndIf
        If !moved
            applied = 0.0
            moved = True
        EndIf
    EndIf

    Float most = PlayerRef.GetActorValueMax("Health")
    Float current = PlayerRef.GetActorValue("Health")
    ; No calls from here to ModActorValue, so OnEffectFinish can't run in between and leave a cut behind.
    ; A Myrad flight adds 1,000,000 Health and takes it off with ForceActorValue: leave the cut alone meanwhile.
    If finished || most > 50000.0
        Return
    EndIf
    Float want = ((most + applied) * 0.2 + 0.5) as Int
    Float more = want - applied
    ; a deeper cut waits while it would take all that is left (it would kill)
    If (more < 1.0 && more > -1.0) || more >= current
        Return
    EndIf
    applied = want
    PlayerRef.ModActorValue("Health", -more)
EndFunction
