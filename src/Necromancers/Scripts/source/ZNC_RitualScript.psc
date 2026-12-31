Scriptname ZNC_RitualScript extends ObjectReference
{Zenderal - Necromancers: the dead floating over an Unsent ritual circle (tools/build_ritual.py). Its casters link
 to it (ZNC_RitualLink). It hangs and bobs in the reanimation shader; while a caster lives and fights, the rite runs
 RITE_TICKS s and the body rises, then the tier's dead rise in its place. Every caster down = the rite is broken:
 the body drops, the circle's light and its violet flames go out (its glowing pentagram decal from the cell's next
 load: the engine keeps a decal it has painted), and ZNC_Rites counts it. At the last rites ZNC_Rites sends the
 Second of the Unsent to a rite that kindles; the circle's own Second stands down for him (or is him, if fighting).
 The camp's crucified corpse (ZNC_RitualPostScript) breaks and counts the rite once no caster keeps it.}

Int Property Tier Auto
String Property PLUGIN = "Zenderal - Necromancers.esp" AutoReadOnly
Int Property ID_LINK = 0xE00 AutoReadOnly
Int Property ID_RISEN0 = 0xE06 AutoReadOnly
Int Property ID_LIGHT_LIT = 0xE85 AutoReadOnly
Int Property ID_LIGHT_LINK = 0xE86 AutoReadOnly
Int Property ID_SIGIL_LINK = 0xE8C AutoReadOnly  ; the circle's sigil (its violet flames), out with the light
Int Property ID_GLYPH_LINK = 0xE8D AutoReadOnly  ; its glowing pentagram decal: a decal goes at the cell's next load
Int Property ID_QUEST = 0xE87 AutoReadOnly
Int Property RITE_TICKS = 20 AutoReadOnly
Float Property TICK = 1.0 AutoReadOnly
Float Property NOTIFY_RANGE = 3000.0 AutoReadOnly
Float Property LEVITATE = 95.0 AutoReadOnly      ; roster.RITE_LEVITATE: the origin (its feet) above the ground
Float Property BOB = 7.0 AutoReadOnly
Float Property BOB_SPEED = 5.0 AutoReadOnly
Float Property RISE = 45.0 AutoReadOnly          ; how far the body rises over a full rite
Float Property LIE_Z = 10.0 AutoReadOnly         ; fallen: on its back, the origin this far above the ground
Float Property LIE_FORWARD = 71.0 AutoReadOnly   ; fallen: half its height, so it lies across the circle's centre
Int Property NO_CASTERS_TICKS = 15 AutoReadOnly  ; no caster found at all this long (corpses gone) = broken
Float Property KEEP_RANGE = 2500.0 AutoReadOnly  ; a living caster this near still keeps the rite (the post)

ObjectReference LitLight
ObjectReference Tendrils
Int Ticks
Int Missing
Bool Raised
Bool Broken
Bool Counted
Bool HomeSet
Bool Up
Bool Shown
Float HomeX
Float HomeY
Float HomeZ
Float HomeYaw

; ---- for ZNC_RitesQuestScript (the rift opens at a circle)

Float Function CentreX()
	SetHome()
	Return HomeX
EndFunction

Float Function CentreY()
	SetHome()
	Return HomeY
EndFunction

Float Function GroundZ()
	SetHome()
	Return HomeZ - LEVITATE
EndFunction

Float Function FacingYaw()
	SetHome()
	Return HomeYaw
EndFunction

Function SetHome()
	If !HomeSet
		HomeX = GetPositionX()
		HomeY = GetPositionY()
		HomeZ = GetPositionZ()
		HomeYaw = GetAngleZ()
		HomeSet = True
	EndIf
EndFunction

; ---- events

Event OnLoad()
	BlockActivation(True)
	SetHome()
	ZNC_RitesQuestScript rites = Game.GetFormFromFile(ID_QUEST, PLUGIN) as ZNC_RitesQuestScript
	If rites
		rites.CircleLoaded(self)
	EndIf
	Shown = False
	Douse()
	Ticks = 0
	Missing = 0
	If Broken
		Lie(False)
		Return
	EndIf
	If Raised && !AnyFighting()
		Raised = False                      ; a new visit: they have hung up another of their dead
		SetPosition(HomeX, HomeY, HomeZ)
		SetAngle(0.0, 0.0, HomeYaw)
	EndIf
	Hover()
	RegisterForSingleUpdate(2.0)
EndEvent

Event OnUnload()
	UnregisterForUpdate()
	StopTranslation()
	Douse()
	Ticks = 0
EndEvent

Event OnTranslationComplete()
	Hover()
EndEvent

Event OnUpdate()
	If !Is3DLoaded() || Broken
		Return
	EndIf
	Int alive = 0
	Actor fighter = None
	Actor own = None
	ZNC_RitesQuestScript rites = Game.GetFormFromFile(ID_QUEST, PLUGIN) as ZNC_RitesQuestScript
	Bool comes = rites && rites.SecondComes()
	ObjectReference[] kids = Casters()
	Int i = 0
	While i < kids.Length
		Actor a = kids[i] as Actor
		If a && !a.IsDead() && !a.IsDisabled()
			If comes && rites.IsSecondBase(a)
				If a.IsInCombat()
					own = a                         ; already fighting: he is this rite's Second
				Else
					a.Disable()                     ; stands down: the Second who comes to the last rites takes his place
					Debug.Trace("ZNC ritual: the circle's own Second " + a + " stands down at " + self)
				EndIf
			EndIf
			If !a.IsDisabled()
				alive += 1
				If fighter == None && a.IsInCombat()
					fighter = a
				EndIf
			EndIf
		EndIf
		i += 1
	EndWhile
	If kids.Length == 0
		Missing += 1                        ; not loaded yet, or long gone: only the latter for this long
		If Missing < NO_CASTERS_TICKS
			RegisterForSingleUpdate(TICK)
			Return
		EndIf
	EndIf
	If alive == 0
		Break()
		Return
	EndIf
	Missing = 0
	If fighter && !Raised
		If Ticks == 0
			Kindle(own)
		EndIf
		Ticks += 1
		If Ticks >= RITE_TICKS
			Raise(fighter)
		EndIf
	ElseIf !fighter && Ticks > 0 && !Raised
		Douse()                             ; the fight ended before the dead could rise
		Ticks = 0
	EndIf
	RegisterForSingleUpdate(TICK)
EndEvent

; ---- the casters

ObjectReference[] Function Casters()
	Keyword link = Game.GetFormFromFile(ID_LINK, PLUGIN) as Keyword
	Return PO3_SKSEFunctions.GetLinkedChildren(self, link)
EndFunction

Bool Function AnyFighting()
	ObjectReference[] kids = Casters()
	Int i = 0
	While i < kids.Length
		Actor a = kids[i] as Actor
		If a && !a.IsDead() && a.IsInCombat()
			Return True
		EndIf
		i += 1
	EndWhile
	Return False
EndFunction

Function Notify(String asText)
	If Game.GetPlayer().GetDistance(self) < NOTIFY_RANGE
		Debug.Notification(asText)
	EndIf
EndFunction

; ---- the body

Function Hover()
	If Broken || Raised || !Is3DLoaded()
		Return
	EndIf
	If !Shown
		EffectShader glow = Game.GetFormFromFile(0x075272, "Skyrim.esm") as EffectShader   ; ReanimateFXShader
		If glow
			glow.Play(self, -1.0)
		EndIf
		Shown = True
	EndIf
	Up = !Up
	Float pz = HomeZ + RISE * Ticks / RITE_TICKS
	If Up
		pz += BOB
	Else
		pz -= BOB
	EndIf
	TranslateTo(HomeX, HomeY, pz, 0.0, 0.0, HomeYaw, BOB_SPEED, 0.0)
EndFunction

Function Lie(Bool abFall)
	; on its back across the circle's centre, feet towards where it faced
	Float px = HomeX + LIE_FORWARD * Math.Sin(HomeYaw)
	Float py = HomeY + LIE_FORWARD * Math.Cos(HomeYaw)
	Float pz = HomeZ - LEVITATE + LIE_Z
	If abFall
		TranslateTo(px, py, pz, -90.0, 0.0, HomeYaw, 450.0, 300.0)
	ElseIf !LiesAt(px, py, pz)
		; only when it is not there yet: SetPosition/SetAngle reload the 3D, and OnLoad lays a broken rite's body
		; down again (2026-12-08: the Vatyr Encampment's circle looped OnLoad -> Lie -> OnLoad, thousands of
		; suspended stacks in the Papyrus log every visit, starving every other script)
		SetPosition(px, py, pz)
		SetAngle(-90.0, 0.0, HomeYaw)
	EndIf
	ObjectReference lamp = GetLinkedRef(Game.GetFormFromFile(ID_LIGHT_LINK, PLUGIN) as Keyword)
	If lamp && lamp.IsEnabled()
		lamp.Disable(True)
	EndIf
	ObjectReference sigil = GetLinkedRef(Game.GetFormFromFile(ID_SIGIL_LINK, PLUGIN) as Keyword)
	If sigil && sigil.IsEnabled()
		sigil.Disable(True)
	EndIf
	ObjectReference glyph = GetLinkedRef(Game.GetFormFromFile(ID_GLYPH_LINK, PLUGIN) as Keyword)
	If glyph && glyph.IsEnabled()
		glyph.Disable()
	EndIf
EndFunction

Bool Function LiesAt(Float afX, Float afY, Float afZ)
	If Math.Abs(GetPositionX() - afX) > 2.0 || Math.Abs(GetPositionY() - afY) > 2.0 || Math.Abs(GetPositionZ() - afZ) > 2.0
		Return False
	EndIf
	Return AngleNear(GetAngleX(), -90.0) && AngleNear(GetAngleZ(), HomeYaw)
EndFunction

Bool Function AngleNear(Float afA, Float afB)
	Float d = Math.Abs(afA - afB)
	d -= 360.0 * Math.Floor(d / 360.0)
	If d > 180.0
		d = 360.0 - d
	EndIf
	Return d < 2.0
EndFunction

; ---- the camp's crucified corpse (ZNC_RitualPostScript; curator 2026-12-08: "make it an interactable that ticks off
;      the Ritual site for the quest", a site had not counted itself, which would leave the quest unfinishable)

Function PostActivated(ObjectReference akPost)
	SetHome()
	If Counted
		Debug.Notification("This rite is already broken.")
		Return
	EndIf
	Int keeping = 0
	ObjectReference[] kids = Casters()
	Int i = 0
	While i < kids.Length
		Actor a = kids[i] as Actor
		If a && !a.IsDead() && !a.IsDisabled() && a.GetDistance(akPost) < KEEP_RANGE
			keeping += 1
			Debug.Trace("ZNC ritual: " + a + " still keeps the rite at " + self + " (" + a.GetDistance(akPost) + " from the post)")
		EndIf
		i += 1
	EndWhile
	If keeping == 1
		Debug.Notification("One of the Unsent still keeps this rite.")
	ElseIf keeping > 1
		Debug.Notification(keeping + " of the Unsent still keep this rite.")
	Else
		Debug.Trace("ZNC ritual: the player breaks the rite at " + self + " from its post " + akPost + " (" + kids.Length + " casters linked)")
		Break()
	EndIf
EndFunction

; ---- the rite

Function Kindle(Actor akOwn)
	Form litBase = Game.GetFormFromFile(ID_LIGHT_LIT, PLUGIN)
	If litBase && !LitLight
		LitLight = PlaceAtMe(litBase)
		LitLight.MoveTo(self, 0.0, 0.0, 30.0)
	EndIf
	Form ring = Game.GetFormFromFile(0x0EBEB5, "Skyrim.esm")        ; FXNecroTendrilRing
	If ring && !Tendrils
		Tendrils = PlaceAtMe(ring, 1, False, True)
		Tendrils.SetPosition(HomeX, HomeY, HomeZ - LEVITATE)
		Tendrils.Enable()
	EndIf
	VisualEffect reanim = Game.GetFormFromFile(0x107D9B, "Skyrim.esm") as VisualEffect  ; DA10ReanimateTargetFX
	If reanim
		reanim.Play(self, -1.0)
	EndIf
	Sound cast = Game.GetFormFromFile(0x0983AC, "Skyrim.esm") as Sound              ; _00E_MagConjureReanimate (SOUN; 090BA0 is its descriptor)
	If cast
		cast.Play(self)
	EndIf
	Notify("The Unsent begin a rite. Kill the casters before the dead rise.")
	Debug.Trace("ZNC ritual: kindled at " + self + " (tier " + Tier + ")")
	ZNC_RitesQuestScript rites = Game.GetFormFromFile(ID_QUEST, PLUGIN) as ZNC_RitesQuestScript
	If rites
		rites.RiteKindled(self, akOwn)             ; the last rites: the Second of the Unsent comes
	EndIf
EndFunction

Function Douse()
	VisualEffect reanim = Game.GetFormFromFile(0x107D9B, "Skyrim.esm") as VisualEffect
	If reanim
		reanim.Stop(self)
	EndIf
	If LitLight
		LitLight.Disable()
		LitLight.Delete()
		LitLight = None
	EndIf
	If Tendrils
		Tendrils.Disable()
		Tendrils.Delete()
		Tendrils = None
	EndIf
EndFunction

Function Break()
	Bool running = Ticks > 0
	Broken = True
	Ticks = 0
	StopTranslation()
	Douse()
	EffectShader glow = Game.GetFormFromFile(0x075272, "Skyrim.esm") as EffectShader
	If glow
		glow.Stop(self)
	EndIf
	Lie(!Raised && Is3DLoaded())
	If running || Game.GetPlayer().GetDistance(self) < NOTIFY_RANGE
		Notify("The rite is broken.")
	EndIf
	Debug.Trace("ZNC ritual: broken at " + self + " (tier " + Tier + ", rite running " + running + ", raised " + Raised + ")")
	If !Counted
		Counted = True
		ZNC_RitesQuestScript rites = Game.GetFormFromFile(ID_QUEST, PLUGIN) as ZNC_RitesQuestScript
		If rites
			rites.RiteBroken(self, Tier)
		EndIf
	EndIf
EndFunction

Function Raise(Actor akFighter)
	Raised = True
	Ticks = 0
	FormList pool = Game.GetFormFromFile(ID_RISEN0 + Tier - 1, PLUGIN) as FormList
	EffectShader riseFx = Game.GetFormFromFile(0x075272, "Skyrim.esm") as EffectShader   ; ReanimateFXShader
	Sound riseSound = Game.GetFormFromFile(0x0983AC, "Skyrim.esm") as Sound           ; _00E_MagConjureReanimate (SOUN)
	Actor target = akFighter.GetCombatTarget()
	Float dz = HomeZ - LEVITATE + 10.0 - GetPositionZ()
	Int count = 1
	If Tier >= 3
		count = 2
	EndIf
	Int n = 0
	While pool && n < count
		ActorBase b = pool.GetAt(Utility.RandomInt(0, pool.GetSize() - 1)) as ActorBase
		Actor r = PlaceAtMe(b, 1, False, True) as Actor
		If r
			Float a = Utility.RandomFloat(0.0, 360.0)
			Float off = 0.0
			If n > 0
				off = 70.0
			EndIf
			r.MoveTo(self, off * Math.Sin(a), off * Math.Cos(a), dz, False)
			r.SetDisplayName("Risen Predecessor", True)
			r.Enable(True)
			If riseFx
				riseFx.Play(r, 5.0)
			EndIf
			If riseSound
				riseSound.Play(r)
			EndIf
			If target && !target.IsDead()
				r.StartCombat(target)
			EndIf
		EndIf
		n += 1
	EndWhile
	; the body is gone: it rose
	StopTranslation()
	If riseFx
		riseFx.Stop(self)
	EndIf
	Shown = False
	SetPosition(HomeX, HomeY, HomeZ - 600.0)
	Notify("A predecessor rises.")
	Debug.Trace("ZNC ritual: raised " + count + " at " + self + " (tier " + Tier + ")")
	Utility.Wait(3.0)
	Douse()
EndFunction
