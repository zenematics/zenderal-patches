Scriptname ZNC_RitesQuestScript extends Quest
{Zenderal - Necromancers: ZNC_Rites (tools/build_ritual.py). Counts the Unsent's broken rites. Once SECOND_FROM or
 fewer are left, the Second of the Unsent comes through the conjuration portal to each rite that kindles; beaten
 (alias 1 keeps him essential) he goes the way he came. At the last rite he is mortal (alias 2), and once he and the
 rite are both down a rift to Zen's hall opens behind his body. ZNC_RiftScript sends the player through and back;
 ZNC_ZenScript reports Zen's death, which opens the hall's exit to the real Sun Temple.}

String Property PLUGIN = "Zenderal - Necromancers.esp" AutoReadOnly
Int Property ID_BROKEN = 0xE88 AutoReadOnly
Int Property ID_TOTAL = 0xE89 AutoReadOnly
Int Property ID_RIFT = 0xE8A AutoReadOnly
Int Property ID_LIGHT_LIT = 0xE85 AutoReadOnly
Int Property RITES = 31 AutoReadOnly             ; the camps (build_ritual.py asserts it against camps.json)
Int Property SECOND_TIER = 4 AutoReadOnly        ; the circles a Second of the Unsent holds
Float Property RIFT_SCALE = 1.6 AutoReadOnly
Float Property RIFT_BACK = 140.0 AutoReadOnly    ; the rift stands this far behind the fallen body

; the Second at the last rites (curator 2026-12-06)
Int Property ID_SECOND = 0x934 AutoReadOnly      ; ZNC_LordT4_1 (+ 1 = ZNC_LordT4_2: a camp's own Second)
Int Property SECOND_FROM = 5 AutoReadOnly        ; he comes once this few rites are left
Int Property ALIAS_SECOND = 1 AutoReadOnly       ; essential: a "kill" is a bleedout, and he leaves
Int Property ALIAS_LAST = 2 AutoReadOnly         ; mortal: objective 15's target
Float Property SECOND_TICK = 0.5 AutoReadOnly
Float Property SECOND_OUT = 150.0 AutoReadOnly   ; he steps out this far from the circle's centre, toward the player
Float Property SECOND_LEAVE = 8000.0 AutoReadOnly ; the player this far off: he leaves (never the last one)
Float Property SECOND_BEATEN = 0.1 AutoReadOnly  ; Health left that counts as beaten (the alias makes it a bleedout)
Int Property ID_PORTAL = 0x107D96 AutoReadOnly   ; DA07SummonTargetFX: the conjuration portal (art SummonTargetFX)
Int Property ID_CONJURE = 0x03ADB5 AutoReadOnly  ; MAGConjureFire: a summon's release
Int Property ID_INK = 0x0F4575 AutoReadOnly      ; ShadowmereTransFXS: inky smoke (Zen's vanish)
Int Property ID_DARK_BURST = 0x0EBB73 AutoReadOnly ; FXDragonPriestSmallExplosion (no damage, no screen effect)
Int Property ID_DUST = 0x0EEFB1 AutoReadOnly     ; _00E_FXDustExplosion
Int Property ID_PROBE = 0x000034 AutoReadOnly    ; XMarkerHeading
Int Property ID_LORE = 0xEC0 AutoReadOnly         ; ZNC_UnsentLore: the members' lines (build_lore.py)

; the way out of the hall once Zen is dead (curator 2026-12-06)
String Property HALL_PLUGIN = "Zenderal - Necromancers Hall.esp" AutoReadOnly
Int Property HALL_EXIT = 0x8F7 AutoReadOnly      ; = ZNC_RiftScript.HALL_EXIT (08-build-hall.py asserts both)
Int Property ID_DEFEATED = 0xE1E AutoReadOnly    ; ZNC_ZenDefeated, set as he dies (ZNC_ZenScript)
Int Property TEMPLE_DOOR = 0x0BE5DF AutoReadOnly ; SuntempleSanctum 0BCB8C's west door (persistent): the anchor
Float Property TEMPLE_DX = 2048.0 AutoReadOnly   ; from it to (2320, -6580, 1480.8): before the real Malphas statue
Float Property TEMPLE_DY = -12.0 AutoReadOnly    ; (2614, -6587), between the kneeling spot (2228) and the candles
Float Property TEMPLE_DZ = 296.8 AutoReadOnly    ; (2397+); the navmesh's height, clear 60 round (curator 2026-12-06)
Float Property TEMPLE_FACING = 91.4 AutoReadOnly ; degrees: facing the statue

ObjectReference LastCircle
ObjectReference LastSecond
ObjectReference Rift
ObjectReference RiftLight
ObjectReference ReturnPoint

Actor Second                ; the Second now at a rite (None when none is)
ObjectReference SecondCircle
Bool SecondLast             ; he is the last rite's: mortal
Bool SecondSlain            ; the last rite's Second is dead
ObjectReference SecondBody
ObjectReference FledFrom    ; beaten at this circle: he leaves it to its casters until the circle loads again
Bool LoreKicked             ; the lore quest restarted once in this save (KickLore)

Event OnInit()
	Totals()
EndEvent

Function Totals()
	GlobalVariable total = Game.GetFormFromFile(ID_TOTAL, PLUGIN) as GlobalVariable
	If total && total.GetValue() != RITES
		total.SetValue(RITES)                       ; a save keeps a global's value: a later build's count wins
	EndIf
	UpdateCurrentInstanceGlobal(total)
EndFunction

Int Function Left()
	GlobalVariable broken = Game.GetFormFromFile(ID_BROKEN, PLUGIN) as GlobalVariable
	If !broken
		Return RITES
	EndIf
	Return RITES - (broken.GetValue() as Int)
EndFunction

Function RiteBroken(ObjectReference akCircle, Int aiTier)
	GlobalVariable broken = Game.GetFormFromFile(ID_BROKEN, PLUGIN) as GlobalVariable
	Totals()
	broken.Mod(1.0)
	UpdateCurrentInstanceGlobal(broken)
	LastCircle = akCircle
	If aiTier >= SECOND_TIER
		LastSecond = akCircle
	EndIf
	Debug.Trace("ZNC rites: " + broken.GetValue() + "/" + RITES + " broken (" + akCircle + ", tier " + aiTier + ")")
	If GetStage() < 10
		SetStage(10)
	EndIf
	If broken.GetValue() < RITES
		SetObjectiveDisplayed(10, True, True)       ; shows the new count
	ElseIf Rift
		Return
	ElseIf SecondSlain
		OpenRift()                                  ; he fell first: the last caster's death opens it
	ElseIf Second && SecondLast && !Second.IsDead()
		Debug.Notification("The last rite is broken. Its Second still stands.")
		Debug.Trace("ZNC rites: the last rite is broken, its Second still fights (" + Second + ")")
	Else
		Summon(akCircle, None, True)                ; broken before he came (nobody fought): he comes to avenge it
	EndIf
EndFunction

; ---- the Second of the Unsent (curator 2026-12-06: "when the player has only 5 left have the 2nd of the unsent
;      teleport in (use a summon effect) and when you "kill" him he teleports away. on the last Ritual in the quest to
;      complete have the 2nd of the Unsent die and it Opens a portal to the First of the unsent boss room")

Bool Function SecondComes()
	{ZNC_RitualScript: a circle's own Second stands down while this is true (the summoned one takes his place).}
	Int left = Left()
	Return left >= 1 && left <= SECOND_FROM && !SecondSlain && !Rift
EndFunction

Bool Function IsSecondBase(Actor akActor)
	ActorBase b = akActor.GetActorBase()
	Return b == Game.GetFormFromFile(ID_SECOND, PLUGIN) || b == Game.GetFormFromFile(ID_SECOND + 1, PLUGIN)
EndFunction

Function CircleLoaded(ObjectReference akCircle)
	If FledFrom == akCircle
		FledFrom = None                             ; a new visit: he may come back to it
	EndIf
	If !LoreKicked
		KickLore()
	EndIf
EndFunction

; The members' lines are a start-game quest's dialogue, which a save that already had the plugin never loads without
; SEQ/Zenderal - Necromancers.seq (2026-12-08: the Unsent said nothing). Besides the SEQ, the console's cure once per
; save: stop and start the quest (no aliases, no script, nothing lost).
Function KickLore()
	LoreKicked = True
	Quest lore = Game.GetFormFromFile(ID_LORE, PLUGIN) as Quest
	If !lore
		Return
	EndIf
	lore.Stop()
	Int n = 0
	While !lore.IsStopped() && n < 20
		Utility.Wait(0.1)
		n += 1
	EndWhile
	Bool ok = lore.Start()
	Debug.Trace("ZNC rites: the Unsent's lines (" + lore + ") restarted once in this save: " + ok + ", running " + lore.IsRunning())
EndFunction

Function RiteKindled(ObjectReference akCircle, Actor akOwn)
	{A rite starts (ZNC_RitualScript.Kindle). akOwn: the circle's own Second, if he is already fighting.}
	If !SecondComes()
		Return
	EndIf
	If Second && !Second.IsDead() && !Second.IsDisabled()
		If SecondCircle == akCircle
			Return                                  ; already here
		EndIf
		SendAway(False, "called to another rite")
	EndIf
	If akCircle == FledFrom && !akOwn
		Debug.Trace("ZNC rites: the Second was beaten at " + akCircle + " this visit; he leaves it to its casters")
		Return
	EndIf
	Summon(akCircle, akOwn, Left() == 1)
EndFunction

Function Summon(ObjectReference akCircle, Actor akOwn, Bool abLast)
	ZNC_RitualScript c = akCircle as ZNC_RitualScript
	ActorBase b = Game.GetFormFromFile(ID_SECOND, PLUGIN) as ActorBase
	Actor p = Game.GetPlayer()
	If Second && Second != akOwn && !Second.IsDead()
		SendAway(False, "called to another rite")    ; one Second at a time
	EndIf
	Actor m = akOwn
	If !m
		If !c || !b
			Debug.Trace("ZNC rites: no circle or Second record to summon (" + akCircle + ")", 2)
			Return
		EndIf
		; out of the circle's centre toward the player (the body floats over the centre itself)
		Float cx = c.CentreX()
		Float cy = c.CentreY()
		Float dx = p.GetPositionX() - cx
		Float dy = p.GetPositionY() - cy
		Float d = Math.sqrt(dx * dx + dy * dy)
		If d < 1.0
			dx = Math.Sin(c.FacingYaw())
			dy = Math.Cos(c.FacingYaw())
			d = 1.0
		EndIf
		Float sx = cx + SECOND_OUT * dx / d
		Float sy = cy + SECOND_OUT * dy / d
		Float sz = GroundAt(akCircle, sx, sy, c.GroundZ())
		m = akCircle.PlaceAtMe(b, 1, False, True) as Actor      ; placed disabled
		If !m
			Return
		EndIf
		m.MoveTo(akCircle, sx - akCircle.GetPositionX(), sy - akCircle.GetPositionY(), sz + 5.0 - akCircle.GetPositionZ(), False)
		m.SetAngle(0.0, 0.0, HeadingTo(dx, dy))          ; facing the player
		m.SetGhost(True)
		m.Enable(False)
		Int n = 0
		While !m.Is3DLoaded() && n < 30
			Utility.Wait(0.1)
			n += 1
		EndWhile
		m.SetAlpha(0.0, False)
		VisualEffect portal = Game.GetFormFromFile(ID_PORTAL, "Skyrim.esm") as VisualEffect
		If portal
			portal.Play(m, 3.5)
		EndIf
		Sound conjure = Game.GetFormFromFile(ID_CONJURE, "Skyrim.esm") as Sound
		If conjure
			conjure.Play(m)
		EndIf
		Place(ID_DUST, m)
		Utility.Wait(0.7)
		m.SetAlpha(1.0, True)
		Utility.Wait(0.8)
		m.SetGhost(False)
		m.StartCombat(p)
	EndIf
	Second = m
	SecondCircle = akCircle
	SecondLast = abLast
	FledFrom = None
	ReferenceAlias a = GetAlias(ALIAS_SECOND) as ReferenceAlias
	If abLast
		a = GetAlias(ALIAS_LAST) as ReferenceAlias
	EndIf
	If a
		a.ForceRefTo(m)
	EndIf
	If abLast
		SetObjectiveDisplayed(15, True, True)
		Debug.Notification("The Second of the Unsent comes to defend the last rite.")
	ElseIf !akOwn
		Debug.Notification("The Second of the Unsent tears his way through to defend the rite.")
	EndIf
	Debug.Trace("ZNC rites: the Second of the Unsent (" + m + ", own " + (akOwn != None) + ") at " + akCircle + ", " + Left() + " rites left, last " + abLast + ", in alias " + (a && a.GetActorReference() == m))
	RegisterForSingleUpdate(SECOND_TICK)
EndFunction

Event OnUpdate()
	If !Second
		Return
	EndIf
	If Second.IsDead()
		If SecondLast
			Slain()
		Else
			Debug.Trace("ZNC rites: a Second at a rite died, though essential (" + Second + ")", 1)
			SendAway(False, "dead")
		EndIf
		Return
	EndIf
	If !SecondLast
		If Second.IsBleedingOut() || Second.GetActorValuePercentage("Health") < SECOND_BEATEN
			SendAway(True, "beaten")
			Return
		EndIf
		If Game.GetPlayer().GetDistance(Second) > SECOND_LEAVE
			SendAway(False, "the player left")
			Return
		EndIf
		RegisterForSingleUpdate(SECOND_TICK)
	ElseIf Second.Is3DLoaded()
		RegisterForSingleUpdate(SECOND_TICK)
	Else
		RegisterForSingleUpdate(2.0)                ; the last one waits where he is for the player to come back
	EndIf
EndEvent

Function SendAway(Bool abBeaten, String asWhy)
	{He goes the way he came: the portal, ink and a dark burst while he is in sight, then he is gone (a fresh one
	 comes to the next rite).}
	Actor m = Second
	Second = None                                   ; first: a tick must not send him twice
	If !m
		Return
	EndIf
	If abBeaten
		FledFrom = SecondCircle
	EndIf
	ReferenceAlias a = GetAlias(ALIAS_SECOND) as ReferenceAlias
	If !m.IsDead() && m.Is3DLoaded()
		m.SetGhost(True)
		m.StopCombat()
		VisualEffect portal = Game.GetFormFromFile(ID_PORTAL, "Skyrim.esm") as VisualEffect
		If portal
			portal.Play(m, 3.0)
		EndIf
		EffectShader ink = Game.GetFormFromFile(ID_INK, "Skyrim.esm") as EffectShader
		If ink
			ink.Play(m, 2.5)
		EndIf
		Sound conjure = Game.GetFormFromFile(ID_CONJURE, "Skyrim.esm") as Sound
		If conjure
			conjure.Play(m)
		EndIf
		Place(ID_DARK_BURST, m)
		Utility.Wait(0.6)
		m.SetAlpha(0.0, True)
		Utility.Wait(1.4)
	EndIf
	If a && a.GetActorReference() == m
		a.Clear()
	EndIf
	If abBeaten
		Debug.Notification("Beaten, the Second of the Unsent tears a way out. He will be back.")
	EndIf
	Debug.Trace("ZNC rites: the Second leaves " + SecondCircle + " (" + asWhy + ")")
	If !m.IsDead()
		m.Disable()
		m.Delete()
	EndIf
	SecondCircle = None
EndFunction

Function Slain()
	SecondSlain = True
	SecondBody = Second
	Second = None
	ReferenceAlias a = GetAlias(ALIAS_LAST) as ReferenceAlias
	If a
		a.Clear()
	EndIf
	SetObjectiveCompleted(15)
	Debug.Trace("ZNC rites: the last Second of the Unsent is dead (" + SecondBody + "), " + Left() + " rites left")
	If Left() <= 0
		OpenRift()
	Else
		Debug.Notification("The Second of the Unsent is dead. Break the last rite.")
	EndIf
EndFunction

Float Function HeadingTo(Float afX, Float afY)
	{The Z angle (0 = north, +Y; 90 = east, +X) of the vector (afX, afY).}
	If afY == 0.0
		If afX >= 0.0
			Return 90.0
		EndIf
		Return 270.0
	EndIf
	Float a = Math.atan(afX / afY)
	If afY < 0.0
		a += 180.0
	EndIf
	If a < 0.0
		a += 360.0
	EndIf
	Return a
EndFunction

Float Function GroundAt(ObjectReference akNear, Float afX, Float afY, Float afHint)
	{The ground under a point: Prophecy's ZP_Aim.GroundBelow from a marker 300 above afHint; afHint if nothing answers.}
	Float gz = afHint
	Form probeBase = Game.GetFormFromFile(ID_PROBE, "Skyrim.esm")
	If probeBase && akNear
		ObjectReference probe = akNear.PlaceAtMe(probeBase, 1, False, True)
		If probe
			probe.SetPosition(afX, afY, afHint + 300.0)
			Float[] ground = ZP_Aim.GroundBelow(probe, 50.0, 1200.0)
			If ground && ground.Length >= 1
				gz = ground[0]
			EndIf
			probe.Delete()
		EndIf
	EndIf
	Return gz
EndFunction

Function Place(Int aiForm, ObjectReference akAt)
	Form f = Game.GetFormFromFile(aiForm, "Skyrim.esm")
	If f && akAt
		akAt.PlaceAtMe(f)
	EndIf
EndFunction

; ---- the rift

Function OpenRift()
	If Rift
		Return
	EndIf
	Activator base = Game.GetFormFromFile(ID_RIFT, PLUGIN) as Activator
	If !base
		Debug.Trace("ZNC rites: no rift record", 2)
		Return
	EndIf
	Float px
	Float py
	Float pz
	Float yaw
	ObjectReference anchor = SecondBody
	If anchor
		; behind his body as the player sees it, facing them; out of reach of the body, so looting it never sends them
		Actor p = Game.GetPlayer()
		Float dx = anchor.GetPositionX() - p.GetPositionX()
		Float dy = anchor.GetPositionY() - p.GetPositionY()
		Float d = Math.sqrt(dx * dx + dy * dy)
		If d < 1.0
			dx = 0.0
			dy = 1.0
			d = 1.0
		EndIf
		px = anchor.GetPositionX() + RIFT_BACK * dx / d
		py = anchor.GetPositionY() + RIFT_BACK * dy / d
		pz = GroundAt(anchor, px, py, anchor.GetPositionZ())
		yaw = HeadingTo(-dx, -dy)
	Else
		ZNC_RitualScript at = LastSecond as ZNC_RitualScript
		If !at
			at = LastCircle as ZNC_RitualScript
		EndIf
		If !at
			Debug.Trace("ZNC rites: no body and no circle for the rift", 2)
			Return
		EndIf
		anchor = at
		yaw = at.FacingYaw()
		px = at.CentreX() - RIFT_BACK * Math.Sin(yaw)
		py = at.CentreY() - RIFT_BACK * Math.Cos(yaw)
		pz = at.GroundZ()
	EndIf
	Rift = anchor.PlaceAtMe(base, 1, True, True)
	Rift.SetPosition(px, py, pz)
	Rift.SetAngle(0.0, 0.0, yaw)
	Rift.SetScale(RIFT_SCALE)
	Rift.Enable(True)
	Form glow = Game.GetFormFromFile(ID_LIGHT_LIT, PLUGIN)
	If glow
		RiftLight = Rift.PlaceAtMe(glow, 1, True)
		RiftLight.MoveTo(Rift, 0.0, 0.0, 120.0)
	EndIf
	Place(ID_DARK_BURST, Rift)
	(GetAlias(0) as ReferenceAlias).ForceRefTo(Rift)
	SetStage(20)
	SetObjectiveCompleted(10)
	SetObjectiveDisplayed(20)
	Debug.Notification("The last Second of the Unsent is dead. Where he fell, a rift has opened.")
	Debug.Trace("ZNC rites: rift opened by " + anchor + " (" + px + ", " + py + ", " + pz + ")")
EndFunction

; ---- ZNC_RiftScript

Function Enter(ObjectReference akEntry)
	ObjectReference entry = akEntry
	If !entry
		Debug.Notification("The rift will not hold yet.")
		Debug.Trace("ZNC rites: no hall entry (Zenderal - Necromancers Hall.esp not loaded)", 1)
		Return
	EndIf
	If IsObjectiveDisplayed(20) && !IsObjectiveCompleted(20)
		SetObjectiveCompleted(20)
		SetObjectiveDisplayed(30)
	EndIf
	Actor p = Game.GetPlayer()
	Form xmarker = Game.GetFormFromFile(0x00003B, "Skyrim.esm")          ; XMarker
	If !ReturnPoint && xmarker
		ReturnPoint = p.PlaceAtMe(xmarker, 1, True)                     ; where they stood: the way back without a rift
	ElseIf ReturnPoint
		ReturnPoint.MoveTo(p)
	EndIf
	p.MoveTo(entry)
	Debug.Trace("ZNC rites: into the hall (" + entry + ")")
EndFunction

Function Leave()
	Actor p = Game.GetPlayer()
	If Rift
		p.MoveTo(Rift, 160.0 * Math.Sin(Rift.GetAngleZ()), 160.0 * Math.Cos(Rift.GetAngleZ()), 0.0)
	ElseIf ReturnPoint
		p.MoveTo(ReturnPoint)
	Else
		Debug.Trace("ZNC rites: no rift and no return point to go back to: the Sun Temple")   ; came in by the console
		ToTemple()
	EndIf
EndFunction

Function ToTemple()
	ObjectReference sanctum = Game.GetFormFromFile(TEMPLE_DOOR, "Skyrim.esm") as ObjectReference
	If !sanctum
		Debug.Trace("ZNC rites: no Sun Temple door " + TEMPLE_DOOR, 1)
		Return
	EndIf
	Actor p = Game.GetPlayer()
	p.MoveTo(sanctum, TEMPLE_DX, TEMPLE_DY, TEMPLE_DZ, False)
	p.SetAngle(0.0, 0.0, TEMPLE_FACING)
	Debug.Trace("ZNC rites: out of the hall into the Sun Temple (" + sanctum + ")")
EndFunction

; ---- ZNC_ZenScript

Function ZenDead()
	If GetStage() < 30
		SetStage(30)
		SetObjectiveCompleted(30)
	EndIf
	ShutExit()
	Debug.Notification("Zen is dead. The rift on the west stairs will take you back.")
	Debug.Trace("ZNC rites: Zen is dead; the rift back opens")
EndFunction

; The hall's exit before his circle (08-build-hall.py's HALL_EXIT, placed disabled, its gold light following it) is
; retired: it opened as he died and took the player out as they walked to his body (curator 2026-12-07 night: "you
; need to be able to loot the body and leave at your own pace via the portal we had before, it should only be active
; as a portal after you kill Zen"). The rift back, where they came in, is the way out (ZNC_RiftScript asks ZenBeaten).
Function ShutExit()
	ObjectReference way = Game.GetFormFromFile(HALL_EXIT, HALL_PLUGIN) as ObjectReference
	If way && !way.IsDisabled()
		way.Disable()
		Debug.Trace("ZNC rites: the retired hall exit shut (" + way + ")")
	EndIf
EndFunction

; ZNC_RiftScript (the hall's rift back, once a load): a save where the exit opened (the 2026-12-06 build)
Function CheckExit()
	ShutExit()
EndFunction

Bool Function ZenBeaten()
	{Zen is dead: the quest past his fight or his defeated global set. Until then the hall's rift back stays shut
	 (ZNC_RiftScript; curator 2026-12-06: "the portal to leave should only be accessible once Zen is dead").}
	GlobalVariable beaten = Game.GetFormFromFile(ID_DEFEATED, PLUGIN) as GlobalVariable
	Return GetStage() >= 30 || (beaten && beaten.GetValue() >= 1.0)
EndFunction
