Scriptname ZP_CalderaTiersScript extends ActiveMagicEffect
{Caldera (Zenderal): the head shows the charge. Its mesh carries five copies of the head under nodes ZP_CalderaTier0..4
(tools/01-build-mesh.py), each lighting more lava cracks; exactly one is at scale 1 (SKSE NetImmerse.SetNodeScale, both
views): Tier(Charges), so the last lights only at a full charge. The head's flames grow with it (curator 2026-11-19:
"add a flame effect on the hammer like Sunrise as it get more and more charged"): the enchant art CalderaFlames.nif
(81D on 804) keeps its local-space particle system under node ZP_CalderaFlames, set to FlameScale(tier).
This ability (added while the hammer is equipped and by the first charge) sets them on start, when the hammer is
drawn (SKSE actor action 8: the art is attached on the draw) and every Poll seconds: the 3D is rebuilt with the
file's scales on every equip, draw, load and race change. Show() and Tier() are Global (the charge and eruption
scripts call them).
It also starts the eruption on the swing (actor action 0): a swing of Hammer's while Charges is full and the player
is power attacking (PO3 IsPowerAttacking) casts Eruption (81B) on the player, hit or miss. Logs [ZP Caldera flames]
once per draw. Detail: arch-docs/patches/Caldera.md; keep this docstring short (a .pex string over ~4 KB crashes).}

GlobalVariable Property Charges Auto
Weapon Property Hammer Auto                          ; Caldera 800
Spell Property Eruption Auto                         ; ZP_CalderaEruptionSwing 81B
Actor Property PlayerRef Auto
Float Property Poll = 1.0 AutoReadOnly
Int Property Tiers = 5 AutoReadOnly                  ; tools/01-build-mesh.py TIERS
Int Property Hits = 8 AutoReadOnly                   ; 02-build-records.py HITS

Event OnEffectStart(Actor akTarget, Actor akCaster)
	RegisterForActorAction(0)                        ; weapon swings: the eruption
	RegisterForActorAction(8)                        ; the draw's end: the flames
	If Charges && akTarget
		Show(akTarget, Tier(Charges.GetValueInt(), Hits, Tiers), Tiers)
		RegisterForSingleUpdate(Poll)
	EndIf
EndEvent

Event OnUpdate()
	Actor holder = GetTargetActor()
	If Charges && holder
		RegisterForActorAction(0)                    ; (a set: once is kept once) for an effect started by an older build
		RegisterForActorAction(8)
		Show(holder, Tier(Charges.GetValueInt(), Hits, Tiers), Tiers)
		RegisterForSingleUpdate(Poll)
	EndIf
EndEvent

Event OnEffectFinish(Actor akTarget, Actor akCaster)
	UnregisterForActorAction(0)
	UnregisterForActorAction(8)
EndEvent

Event OnActorAction(Int actionType, Actor akActor, Form source, Int slot)
	Actor thePlayer = PlayerRef
	GlobalVariable count = Charges
	If !thePlayer || akActor != thePlayer || !count || !Hammer || source != Hammer
		Return
	EndIf
	If actionType == 8
		; drawn: the flame art was just attached at the file's size; set it now and log whether it can be found
		Int tier = Tier(count.GetValueInt(), Hits, Tiers)
		Show(thePlayer, tier, Tiers)
		Debug.Trace("[ZP Caldera flames] drawn at tier " + tier + " (scale " + FlameScale(tier) + "): node in third person " + NetImmerse.HasNode(thePlayer, "ZP_CalderaFlames", False) + ", first person " + NetImmerse.HasNode(thePlayer, "ZP_CalderaFlames", True))
		Return
	EndIf
	; a power attack with the hammer at a full charge: the eruption at the swing, hit or miss
	Spell release = Eruption
	If actionType != 0 || !release || count.GetValueInt() < Hits || !PO3_SKSEFunctions.IsPowerAttacking(thePlayer)
		Return
	EndIf
	release.Cast(thePlayer, thePlayer)
EndEvent

; The tier aiCharges of aiFull charges light: whole steps only, so the top tier only at a full charge.
Int Function Tier(Int aiCharges, Int aiFull, Int aiTiers) Global
	If aiFull <= 0 || aiCharges <= 0
		Return 0
	EndIf
	If aiCharges >= aiFull
		Return aiTiers - 1
	EndIf
	Return aiCharges * (aiTiers - 1) / aiFull
EndFunction

; The flame node's scale at a tier: no flames as found (tools/01 FLAME_HIDDEN, checked by 02), then growing.
Float Function FlameScale(Int aiTier) Global
	If aiTier <= 0
		Return 0.001
	ElseIf aiTier == 1
		Return 0.35
	ElseIf aiTier == 2
		Return 0.55
	ElseIf aiTier == 3
		Return 0.75
	EndIf
	Return 1.0
EndFunction

; Tier aiTier's head at scale 1, the others at 0, and the flames at that tier's size, in both views.
Function Show(Actor akActor, Int aiTier, Int aiTiers) Global
	Int i = 0
	While i < aiTiers
		Float s = 0.0
		If i == aiTier
			s = 1.0
		EndIf
		String node = "ZP_CalderaTier" + i
		NetImmerse.SetNodeScale(akActor, node, s, False)
		NetImmerse.SetNodeScale(akActor, node, s, True)
		i += 1
	EndWhile
	Float flames = FlameScale(aiTier)
	NetImmerse.SetNodeScale(akActor, "ZP_CalderaFlames", flames, False)
	NetImmerse.SetNodeScale(akActor, "ZP_CalderaFlames", flames, True)
EndFunction
