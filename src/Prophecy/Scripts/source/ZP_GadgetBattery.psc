Scriptname ZP_GadgetBattery extends SKI_WidgetBase
{Prophecy Gadgets - the Battery Charge (curator 2026-12-11). One battery pays for every gadget:
  - a gadget spends its cost the moment it is used (TryUse): Explosive Tripwire, Landmines and Cryo Grenade 25% and
    usable from 25% charge (curator, later 2026-12-11: "can all be used with just 25% battery"), Smokescreen 50%,
    Clockwork Turret, Utility Droid and Starling Power Armor 100%: those need a FULL battery (Ready);
  - a hit by the player's lightning damage adds 1% (channelled: 1% a second), a kill by it 5% more
    (ZenProphecyRage.dll 1.43.0 writes the Charge global; Clockwork Thunder's shots and bolts count);
  - it starts recharging at once, from empty to full in RechargeSeconds (180 s);
  - the droid and the armor last their uptime (300 s, timed here), then come apart (TimeUp); the turret and
    Smokescreen end with their own effects.
Until later the same day the cost drained over the uptime and recharging waited for it (curator: "the charge mechanic
should start as soon as you use a skill").
The battery replaces the gadgets' old costs: Spare Parts, the turret item and Smokescreen's once a day.
Gadget scripts reach this quest with Get() (ZP_GadgetGateEffect for the Ordinator powers, the droid's and the armor's
own power scripts). The charge is kept in the global Charge (0-100, saved) as well as here.

Also the HUD gauge (one script: Papyrus sends OnUpdate to every script on a quest, so a second script on this quest
would tick at both rates): interface/exported/widgets/zenderal/batterycharge.swf, built from
src/Prophecy/widget/batterycharge.as. Like the Arcane Fever Gauge (ZFG_ArcaneFeverWidget, whose pattern this copies),
two copies of the movie: one in TrueHUD's movie next to its player widget (the list's visible bars), and SkyUI's HUD
widget as the fallback, hidden while the TrueHUD copy is placed. The movie always sits just right of the Arcane Fever
gauge (or of its slot, if its clip is not found). It shows only once a Gadgets power is learned.

Orphans: every OrphanTicks ticks the quest checks. A droid or armor out with no uptime running (one deployed before
the battery) gets a fresh uptime; an uptime whose gadget is gone ends.}

GlobalVariable Property Charge Auto               ; ZP_GadgetBattery, 0-100
FormList Property DroidList Auto                  ; ZP_Prophecy_UtilityDroid_Current
FormList Property CenturionList Auto              ; ZP_Centurion_List
MagicEffect Property RideEffect Auto              ; piloting the Starling Power Armor
Spell Property RideSpell Auto
Explosion Property ComeApartExplosion Auto        ; the dust burst a droid lands with (_00E_FXDustExplosion)
Perk[] Property GadgetPerks Auto                  ; the gauge shows once any of these is learned
Actor Property PlayerRef Auto

; the gadgets (ZP_GadgetGateEffect's Gadget property, written by tools/01 - keep in step with GADGET_IDS there)
Int Property kTripwire = 1 AutoReadOnly
Int Property kSmokescreen = 2 AutoReadOnly
Int Property kTurret = 3 AutoReadOnly
Int Property kDroid = 4 AutoReadOnly
Int Property kArmor = 5 AutoReadOnly
Int Property kMines = 6 AutoReadOnly                 ; Landmines (2026-12-11): 25% a mine
Int Property kCryo = 7 AutoReadOnly                  ; Cryo Grenade (2026-12-11): 25% a grenade

; tools/01 asserts these match BATTERY there. AutoReadOnly on purpose: a save keeps an Auto property's value.
Float Property RechargeSeconds = 180.0 AutoReadOnly
Float Property DroidSeconds = 300.0 AutoReadOnly     ; an adopted droid's / armor's uptime
Float Property ArmorSeconds = 300.0 AutoReadOnly
Float Property Tick = 0.5 AutoReadOnly
Int Property OrphanTicks = 10 AutoReadOnly           ; 5 s
Int Property MaxWires = 5 AutoReadOnly               ; placed tripwires at once; the oldest goes for a sixth

; gauge layout, as shares of the bar block's height (the fever gauge's numbers, so the two match)
Float Property RadiusK = 0.64 AutoReadOnly
Float Property GapK = 0.15 AutoReadOnly
String Property TRUEHUD_MENU = "TrueHUD" AutoReadOnly
String Property TRUEHUD_HOST = "_root.TrueHUD.TrueHUD_MainVisibilityWidgets" AutoReadOnly
String Property TRUEHUD_CLIP = "ZP_BatteryGauge" AutoReadOnly
String Property WIDGET_FILE = "exported/widgets/zenderal/batterycharge.swf" AutoReadOnly

; uptime of the two gadgets that come apart when it is up (seconds left; 0 = none running)
Float droidLeft = 0.0
Float armorLeft = 0.0
Int droidAge = 0          ; ticks since it was deployed (a thrown droid lands a moment after the power)
Int armorAge = 0
; placed tripwires, a ring of MaxWires
ObjectReference[] wires
Int wireNext = 0
; gauge state
Int _tick = 0
Float _lastSent = -1.0
Int _lastState = -1
Bool _shown = False
Int _thState = 0          ; 0 = not loaded, 1 = load requested, 2 = loaded
Int _thWait = 0
Int _thTries = 0
Bool _hudSuppressed = False


ZP_GadgetBattery Function Get() global
	Return Game.GetFormFromFile(0x000BCF, "Zenderal - Prophecy.esp") as ZP_GadgetBattery
EndFunction

; ---- the battery -------------------------------------------------------------------------------------------------

Float Function Percent()
	Return Charge.GetValue()
EndFunction

Bool Function Ready()
	Return Charge.GetValue() >= 99.95
EndFunction

; aiGadget's uptime is running (the droid and the armor only)
Bool Function IsOut(Int aiGadget)
	Return SecondsLeft(aiGadget) > 0.0
EndFunction

Float Function SecondsLeft(Int aiGadget)
	If aiGadget == kDroid
		Return droidLeft
	ElseIf aiGadget == kArmor
		Return armorLeft
	EndIf
	Return 0.0
EndFunction

; Spends afCost percent for aiGadget at once; the droid and the armor also start an uptime of afSeconds. Refused, with
; a notification naming asLabel, unless the battery holds the cost (a cost under 100) or is full (a cost of 100).
Bool Function TryUse(Int aiGadget, Float afCost, Float afSeconds, String asLabel)
	Int have = Math.Floor(Charge.GetValue()) as Int
	If afCost >= 100.0
		If !Ready()
			Debug.Notification(asLabel + " needs a full Gadget Battery (" + have + "%).")
			Return False
		EndIf
	ElseIf Charge.GetValue() + 0.05 < afCost
		Debug.Notification(asLabel + " needs " + (afCost as Int) + "% of the Gadget Battery (" + have + "%).")
		Return False
	EndIf
	SetCharge(Charge.GetValue() - afCost)
	If aiGadget == kDroid
		droidLeft = afSeconds
		droidAge = 0
	ElseIf aiGadget == kArmor
		armorLeft = afSeconds
		armorAge = 0
	EndIf
	SendGauge(True)
	Return True
EndFunction

; the gadget could not be deployed after all: its cost back, no uptime
Function Refund(Int aiGadget, Float afCost)
	EndUptime(aiGadget)
	SetCharge(Charge.GetValue() + afCost)
	SendGauge(True)
EndFunction

; the gadget is gone before its time (destroyed, dismissed, recalled): its uptime stops; the charge is not touched
Function EndUptime(Int aiGadget)
	If aiGadget == kDroid
		droidLeft = 0.0
	ElseIf aiGadget == kArmor
		armorLeft = 0.0
	EndIf
EndFunction

Function SetCharge(Float afValue)
	If afValue < 0.0
		afValue = 0.0
	ElseIf afValue > 100.0
		afValue = 100.0
	EndIf
	Charge.SetValue(afValue)
EndFunction

Function Step()
	Float c = Charge.GetValue()
	If c < 100.0
		SetCharge(c + 100.0 * Tick / RechargeSeconds)
	EndIf
	If droidLeft > 0.0
		droidAge += 1
		droidLeft -= Tick
		If droidLeft <= 0.0
			droidLeft = 0.0
			TimeUp(kDroid)
		EndIf
	EndIf
	If armorLeft > 0.0
		armorAge += 1
		armorLeft -= Tick
		If armorLeft <= 0.0
			armorLeft = 0.0
			TimeUp(kArmor)
		EndIf
	EndIf
EndFunction

; an uptime ran out: the droid and the armor come apart (the others end with their own effects)
Function TimeUp(Int aiGadget)
	If aiGadget == kDroid
		DroidComesApart("Your Utility Droid winds down and comes apart.")
	ElseIf aiGadget == kArmor
		ArmorComesApart("The Starling Power Armor winds down and comes apart.")
	EndIf
EndFunction

; ---- the droid and the armor -------------------------------------------------------------------------------------

Actor Function LivingDroid()
	Actor d = None
	If DroidList.GetSize() > 0
		d = DroidList.GetAt(0) as Actor
	EndIf
	If d && !d.IsDead() && !d.IsDisabled() && !d.IsDeleted()
		Return d
	EndIf
	Return None
EndFunction

Function DroidComesApart(String asMessage)
	Actor d = LivingDroid()
	If !d
		d = ZP_UtilityDroidPowerEffect.FindLivingDroid(PlayerRef)
	EndIf
	If d
		If ComeApartExplosion
			d.PlaceAtMe(ComeApartExplosion)
		EndIf
		d.Disable(True)
		d.Delete()
		If asMessage != ""
			Debug.Notification(asMessage)
		EndIf
	EndIf
	DroidList.Revert()
EndFunction

Bool Function Piloting()
	Return RideEffect && PlayerRef.HasMagicEffect(RideEffect)
EndFunction

; the companion (enabled), or None; while the player pilots it the companion is disabled and this is None
Actor Function StandingArmor()
	If CenturionList.GetSize() == 0
		Return None
	EndIf
	Actor a = CenturionList.GetAt(0) as Actor
	If a && !a.IsDead() && !a.IsDisabled() && !a.IsDeleted()
		Return a
	EndIf
	Return None
EndFunction

; While piloted, the ride ends first: ZP_CenturionRideOn.OnEffectFinish puts the player back and, seeing the armor's
; uptime over, takes the companion apart itself instead of re-enabling it.
Function ArmorComesApart(String asMessage)
	If Piloting()
		PlayerRef.DispelSpell(RideSpell)
	Else
		Actor a = StandingArmor()
		If a
			If ComeApartExplosion
				a.PlaceAtMe(ComeApartExplosion)
			EndIf
			a.Disable(True)
			a.Delete()
		EndIf
		CenturionList.Revert()
	EndIf
	If asMessage != ""
		Debug.Notification(asMessage)
	EndIf
EndFunction

Function CheckOrphans()
	If LivingDroid()
		If droidLeft <= 0.0                   ; out since before the battery: a fresh uptime
			droidLeft = DroidSeconds
			droidAge = 0
		EndIf
	ElseIf droidLeft > 0.0 && droidAge > 16   ; gone (destroyed) well after the throw landed (8 s)
		EndUptime(kDroid)
	EndIf
	If Piloting() || StandingArmor()
		If armorLeft <= 0.0
			armorLeft = ArmorSeconds
			armorAge = 0
		EndIf
	ElseIf armorLeft > 0.0 && armorAge > 8
		EndUptime(kArmor)
	EndIf
EndFunction

; ---- tripwires: they stay until tripped, MaxWires at most --------------------------------------------------------

Function RegisterWire(ObjectReference akWire)
	If !akWire
		Return
	EndIf
	If !wires
		wires = new ObjectReference[5]
		wireNext = 0
	EndIf
	ObjectReference old = wires[wireNext]
	If old && old != akWire && !old.IsDisabled() && !old.IsDeleted()
		old.Disable(True)
		old.Delete()
	EndIf
	wires[wireNext] = akWire
	wireNext += 1
	If wireNext >= MaxWires
		wireNext = 0
	EndIf
EndFunction

; ---- the loop ----------------------------------------------------------------------------------------------------

Event OnGameReload()
	Parent.OnGameReload()
	; first start and every load (SKI_PlayerLoadGameAlias on the player alias)
	_thState = 0
	_thWait = 0
	_thTries = 0
	_lastSent = -1.0
	_lastState = -1
	RegisterForSingleUpdate(1.0)
EndEvent

Event OnUpdate()
	RegisterForSingleUpdate(Tick)
	Step()
	_tick += 1
	If _tick % OrphanTicks == 0
		CheckOrphans()
	EndIf
	If _tick % 4 == 0
		CheckTrueHUD()
		CheckShown()
	EndIf
	SendGauge(False)
EndEvent

; ---- the gauge -----------------------------------------------------------------------------------------------------

String Function GetWidgetSource()
	Return "zenderal/batterycharge.swf"
EndFunction

Event OnWidgetInit()
	String[] m = new String[5]
	m[0] = "All"
	m[1] = "StealthMode"
	m[2] = "Swimming"
	m[3] = "HorseMode"
	m[4] = "WarHorseMode"
	Modes = m
EndEvent

Event OnWidgetReset()
	Parent.OnWidgetReset()
	UI.InvokeFloatA(HUD_MENU, WidgetRoot + ".setLayout", LayoutArgs())
	UI.InvokeBool(HUD_MENU, WidgetRoot + ".setSuppressed", _hudSuppressed)
	UI.InvokeBool(HUD_MENU, WidgetRoot + ".setWanted", _shown)
	SendGauge(True)
EndEvent

Float[] Function LayoutArgs()
	Float[] a = new Float[2]
	a[0] = RadiusK
	a[1] = GapK
	Return a
EndFunction

String Function TrueHUDRoot()
	Return TRUEHUD_HOST + "." + TRUEHUD_CLIP + ".widget"
EndFunction

; 0 charging, 1 full (the movie's 2, draining, is no longer sent)
Int Function GaugeState()
	If Charge.GetValue() >= 99.95
		Return 1
	EndIf
	Return 0
EndFunction

Function SendGauge(Bool abForce)
	Float c = (Math.Floor(Charge.GetValue() * 10.0 + 0.5) as Float) / 10.0
	Int s = GaugeState()
	If c == _lastSent && s == _lastState && !abForce
		Return
	EndIf
	_lastSent = c
	_lastState = s
	Float[] a = new Float[2]
	a[0] = c
	a[1] = s as Float
	If WidgetRoot != ""
		UI.InvokeFloatA(HUD_MENU, WidgetRoot + ".setCharge", a)
	EndIf
	If _thState == 2
		UI.InvokeFloatA(TRUEHUD_MENU, TrueHUDRoot() + ".setCharge", a)
	EndIf
EndFunction

; the gauge only once a Gadgets power is learned
Function CheckShown()
	Bool want = False
	Int i = 0
	While !want && GadgetPerks && i < GadgetPerks.Length
		If GadgetPerks[i] && PlayerRef.HasPerk(GadgetPerks[i])
			want = True
		EndIf
		i += 1
	EndWhile
	If want != _shown
		_shown = want
		If WidgetRoot != ""
			UI.InvokeBool(HUD_MENU, WidgetRoot + ".setWanted", want)
		EndIf
		If _thState == 2
			UI.InvokeBool(TRUEHUD_MENU, TrueHUDRoot() + ".setWanted", want)
		EndIf
	EndIf
EndFunction

; Loads the TrueHUD copy when TrueHUD's menu is open, and keeps the HUD copy hidden while that one is placed.
Function CheckTrueHUD()
	If !UI.IsMenuOpen(TRUEHUD_MENU)
		_thState = 0
		SetHudSuppressed(False)
		Return
	EndIf
	String root = TrueHUDRoot()
	If UI.GetBool(TRUEHUD_MENU, root + ".zbgReady")
		If _thState != 2
			_thState = 2
			UI.InvokeFloatA(TRUEHUD_MENU, root + ".setLayout", LayoutArgs())
			UI.InvokeBool(TRUEHUD_MENU, root + ".setWanted", _shown)
			SendGauge(True)
		EndIf
		SetHudSuppressed(UI.GetBool(TRUEHUD_MENU, root + ".active"))
		Return
	EndIf
	SetHudSuppressed(False)
	If _thState == 1 && _thWait > 0
		_thWait -= 1
		Return
	EndIf
	If _thTries >= 5
		Return
	EndIf
	If UI.GetString(TRUEHUD_MENU, TRUEHUD_HOST + "._name") != "TrueHUD_MainVisibilityWidgets"
		Return
	EndIf
	String[] args = new String[2]
	args[0] = TRUEHUD_CLIP
	args[1] = "16001"
	UI.InvokeStringA(TRUEHUD_MENU, TRUEHUD_HOST + ".createEmptyMovieClip", args)
	UI.InvokeString(TRUEHUD_MENU, TRUEHUD_HOST + "." + TRUEHUD_CLIP + ".loadMovie", WIDGET_FILE)
	_thState = 1
	_thWait = 3
	_thTries += 1
EndFunction

Function SetHudSuppressed(Bool b)
	If b != _hudSuppressed
		_hudSuppressed = b
		If WidgetRoot != ""
			UI.InvokeBool(HUD_MENU, WidgetRoot + ".setSuppressed", b)
		EndIf
	EndIf
EndFunction
