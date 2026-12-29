Scriptname PH_HideoutQuest extends Quest
{Zenderal - Pathless Hand: The Honest Penny's housekeeping (quest PH00_Hideout).
 - Odo's and Tilda's stock is thrown out and restocked once a game day (Odo: lockpicks, scrolls, ammo, thief potions
   and books, the guild's armor; Tilda: food, drink, restoratives; since 2026-11-28).
 - The two doors (the way in from the Old Marketplace, Halfcrown's) stay locked until the player is in the guild faction or
   has an appointment (PH_Appointment, set by the intro while Ostric's visit and the trial job are on).
 - Saves from earlier builds keep the cast where those builds stood them (SureAI's Apothecarii wing, the Bee copy,
   Brakk inside or at the drinks stall); Migrate() sends each one home (the Penny, a copy of The False Dog since
   2026-11-21; Brakk's is the Old Marketplace since 2026-12-27, when the way in moved there).
 - Logs ([PH hideout]) each conversation opened with the cast and their state while the player is in the Penny: the
   first test found Tilda, Odo and Benno with no dialogue at all.
 - Starts the Penny Ring (PH08_Ring) if it is not running: its first test (2026-11-30) found it silent.
 Testing: cqf PH00_Hideout JoinGuild / LeaveGuild / RestockFence / Migrate.}

Actor Property PlayerRef Auto
Faction Property GuildFaction Auto
ObjectReference Property GateMarker Auto        ; enable parent of the gates
GlobalVariable Property Appointment Auto        ; PH_Appointment: 1 while Ostric's visit / the trial job is on
ObjectReference Property FenceChest Auto        ; Odo's merchant chest (PH_FenceVendorFaction's container)
ObjectReference Property BarChest Auto          ; Tilda's (PH_BarVendorFaction's)
; 2026-11-28 (curator: the shops were not stocked for them): both restocked daily from a use-all leveled list each
; (PH_StockOdo / PH_StockTilda, = their containers PH_MerchantOdo / PH_MerchantTilda), plus SHOP_EXTRAS, items of plugins
; this one does not master (pistol bullets, musket balls, Apocalypse's stealth scrolls) fetched by Game.GetFormFromFile.
; The first build passed the stock as Form[] / Int[] properties (OdoStock, OdoStockCounts, ...), which a save keeps, so
; the Penny scroll added the same day never reached a save that had run it; a leveled list is read from the plugin.
LeveledItem Property OdoStockList Auto
LeveledItem Property TildaStockList Auto
String[] Property ExtraPlugins Auto
Int[] Property ExtraIds Auto
Int[] Property ExtraCounts Auto
Int[] Property ExtraShops Auto                  ; 0 Odo, 1 Tilda
Int Property StockBuild = 3 AutoReadOnly        ; raise to restock every save once at its next tick
Cell Property PennyCell Auto                    ; The Honest Penny (PH_HonestPenny)
Actor[] Property Cast Auto                      ; Halfcrown, Odo, Benno, Brakk, Bram, Tilda
; the way in moved on 2026-12-27, from a drinks stall in the Marketplace to the Old Marketplace (Undercity Cut Content).
; New property names, because a save keeps an Auto property's value (were CastCells, BrakkPost, MarketCell, MarketDoor)
Cell[] Property HomeCells Auto                  ; each one's home cell (Brakk's: the Old Marketplace, outside the door)
Actor Property BrakkRef Auto
ObjectReference Property BrakkSpot Auto         ; his marker beside the archway (0x8EB)
Cell Property OldMarketCell Auto                ; Undercity, Old Marketplace
ObjectReference Property PennyEntrance Auto     ; 002C83: the way in, locked until the player is a member or expected
ObjectReference Property BoothDoor Auto         ; Halfcrown's door, locked the same way (Bram stands before it)

Float LastRestockDay = -1.0
Int StockVersion
Bool EntranceMoved                              ; this save has been taken over to the Old Marketplace (MoveEntrance)
Int RingRestart                                 ; 1 once EnsureRing restarted PH08_Ring by script (2026-11-30)
Bool Ticking = False
Bool InTick = False
Cell LastCell

Event OnInit()
	EntranceMoved = PennyEntrance != None ; a new game: nothing to take over
	RegisterForSingleUpdateGameTime(1.0)
	UpdateGates()
	StartTicking()
EndEvent

Event OnUpdateGameTime()
	RegisterForSingleUpdateGameTime(1.0)
	If !IsRunning()
		Debug.Trace("[PH hideout] PH00_Hideout found stopped: starting it")
		Start()
	EndIf
	Float today = Math.Floor(Utility.GetCurrentGameTime())
	If today > LastRestockDay || StockVersion < StockBuild
		LastRestockDay = today
		RestockShops()
	EndIf
	UpdateGates()
	StartTicking()
	EnsureRing()
EndEvent

; the Penny Ring's quest is start-game enabled; should a save not have started it, start it here (logged).
; Once per save it is also restarted by script (RingRestart): a start-game quest that a save started on loading ran its
; scripts but had no dialogue in the second test (2026-11-30); a quest started by script loads its dialogue.
Function EnsureRing()
	Quest ring = Game.GetFormFromFile(0x000E00, "Zenderal - Pathless Hand.esp") as Quest
	If ring == None
		Return
	EndIf
	If RingRestart < 1
		RingRestart = 1
		If ring.IsRunning()
			ring.Stop()
			Int n = 0
			While ring.IsRunning() && n < 25
				Utility.Wait(0.2)
				n += 1
			EndWhile
		EndIf
		Bool started = ring.Start()
		Debug.Trace("[PH hideout] PH08_Ring (the Penny Ring) restarted by script for its dialogue: Start() " + started)
		(ring as PH_RingQuest).Restarted()
		Return
	EndIf
	If !ring.IsRunning()
		Bool ok = ring.Start()
		Debug.Trace("[PH hideout] PH08_Ring (the Penny Ring) was not running: Start() " + ok)
	EndIf
EndFunction

Function StartTicking()
	RegisterForMenu("Dialogue Menu")
	If !Ticking
		Ticking = True
		RegisterForSingleUpdate(3.0)
	EndIf
EndFunction

; every 3 s while the player is in the Penny or the Old Marketplace: send any cast member still elsewhere home (on arrival
; everyone; afterwards anyone not in the player's own cell) and, on arriving in the Penny, log their state.
; 2026-11-21: only on arrival before, so a save made in the Marketplace kept Brakk inside the Penny, where an earlier
; build had stood him, until the player walked in (log: "Brakk Ironjaw was not at home" at the Penny's door)
Event OnUpdate()
	RegisterForSingleUpdate(3.0)
	If InTick
		Return
	EndIf
	InTick = True
	If StockVersion < StockBuild
		RestockShops()                    ; an existing save: the new stock now, not at the next game day
	EndIf
	If !EntranceMoved && !PlayerRef.IsInCombat()
		MoveEntrance()
	EndIf
	Cell here = PlayerRef.GetParentCell()
	If here != None && (here == PennyCell || here == OldMarketCell)
		If here == PennyCell
			EnsureRing()
		EndIf
		If here != LastCell
			Migrate()                     ; just arrived: everyone home
			If here == PennyCell
				TraceCast()
			EndIf
		Else
			Migrate(here)                 ; anyone still away, unless they stand in the player's sight
		EndIf
	EndIf
	LastCell = here
	InTick = False
EndEvent

; once per save made before 2026-12-27. The old way in was the back door (0CC545) of a drinks stall in the Marketplace
; whose counter this mod had taken away; the stall is closed again, so a player who saved behind its counter (every walk
; out of the Penny autosaved there) is set down in front of it. The new door gets its lock state now, and a player who
; knows the Penny is told where it is.
Function MoveEntrance()
	EntranceMoved = True
	UpdateGates()
	ObjectReference old = Game.GetFormFromFile(0x0CC545, "Skyrim.esm") as ObjectReference
	If old == None
		Return
	EndIf
	If old.IsLocked()
		old.Lock(False)                   ; it was locked by script; the game's own dead door is not
	EndIf
	If PlayerRef.GetParentCell() == old.GetParentCell() && PlayerRef.GetDistance(old) < 240.0
		Float h = old.GetAngleZ()
		PlayerRef.MoveTo(old, 400.0 * Math.Sin(h), 400.0 * Math.Cos(h), 0.0)
		Debug.Trace("[PH hideout] the player was behind the old stall's counter: set down in front of it")
	EndIf
	Debug.Trace("[PH hideout] the way in is in the Old Marketplace now: " + PennyEntrance)
	If PlayerRef.IsInFaction(GuildFaction) || (Appointment != None && Appointment.GetValue() > 0)
		Debug.MessageBox("The Honest Penny has a new door. It is in the Undercity's Old Marketplace, down the steps behind the archway where Brakk stands. The Old Marketplace lies beyond the Town Hall Square, whose door is near The False Dog.")
	EndIf
EndFunction

; akSkip: leave alone whoever stands in this cell (the player's), so nobody vanishes in front of them
Function Migrate(Cell akSkip = None)
	Int i = 0
	While i < Cast.Length
		Actor a = Cast[i]
		Cell home = PennyCell
		If HomeCells && i < HomeCells.Length && HomeCells[i] != None
			home = HomeCells[i]
		EndIf
		Cell at = None
		If a != None
			at = a.GetParentCell()
		EndIf
		If a != None && !a.IsDead() && at != home && (akSkip == None || at != akSkip)
			Debug.Trace("[PH hideout] " + a.GetDisplayName() + " was not at home: moved to their place")
			If a == BrakkRef && BrakkSpot != None
				a.MoveTo(BrakkSpot)           ; an old save may still hold the stall as his editor location
			Else
				a.MoveToMyEditorLocation()
			EndIf
			a.EvaluatePackage()
		EndIf
		i += 1
	EndWhile
EndFunction

Function TraceCast()
	Int i = 0
	While i < Cast.Length
		Actor a = Cast[i]
		If a != None
			Debug.Trace("[PH hideout] " + a.GetDisplayName() + ": package " + a.GetCurrentPackage() + ", in combat " + a.IsInCombat() + ", weapon drawn " + a.IsWeaponDrawn() + ", voice " + a.GetLeveledActorBase().GetVoiceType() + ", PH00 running " + IsRunning())
			Debug.Trace("[PH hideout]   bases: object " + a.GetBaseObject() + ", actor " + a.GetActorBase() + ", leveled " + a.GetLeveledActorBase())
		EndIf
		i += 1
	EndWhile
EndFunction

Event OnMenuOpen(String menuName)
	If menuName == "Dialogue Menu"
		Actor a = Game.GetCurrentCrosshairRef() as Actor
		If a != None && Cast.Find(a) >= 0
			Debug.Trace("[PH hideout] dialogue opened with " + a.GetDisplayName() + ": package " + a.GetCurrentPackage() + ", voice " + a.GetLeveledActorBase().GetVoiceType() + ", PH00 running " + IsRunning() + ", stage " + GetStage())
		EndIf
	EndIf
EndEvent

; kept for the console (cqf PH00_Hideout RestockFence)
Function RestockFence()
	RestockShops()
EndFunction

Function RestockShops()
	Restock(FenceChest, OdoStockList, 0, "Odo")
	Restock(BarChest, TildaStockList, 1, "Tilda")
	StockVersion = StockBuild
EndFunction

Function Restock(ObjectReference akChest, LeveledItem akList, Int aiShop, String asName)
	If akChest == None || akList == None
		Debug.Trace("[PH hideout] " + asName + "'s stock: no chest or list")
		Return
	EndIf
	akChest.RemoveAllItems()
	akChest.AddItem(akList, 1, True)
	Int extras = 0
	Int i = 0
	While ExtraShops && i < ExtraShops.Length       ; never "!= None" on an array: that cast fails in game
		If ExtraShops[i] == aiShop
			Form f = Game.GetFormFromFile(ExtraIds[i], ExtraPlugins[i])
			If f != None
				akChest.AddItem(f, ExtraCounts[i], True)
				extras += 1
			Else
				Debug.Trace("[PH hideout] " + asName + "'s stock: " + ExtraPlugins[i] + " " + ExtraIds[i] + " not loaded, left out")
			EndIf
		EndIf
		i += 1
	EndWhile
	Debug.Trace("[PH hideout] " + asName + " restocked: " + akChest.GetNumItems() + " kinds of item, " + extras + " of them from other plugins")
EndFunction

; since 2026-11-21 the gates are the two doors, locked (requires a key) to anyone not a member and not expected; the
; invisible walls are gone (the GateMarker no longer parents anything)
Function UpdateGates()
	Bool open = PlayerRef.IsInFaction(GuildFaction) || (Appointment != None && Appointment.GetValue() > 0)
	SetDoor(PennyEntrance, open)
	SetDoor(BoothDoor, open)
	If GateMarker != None && open && GateMarker.IsEnabled()
		GateMarker.Disable()
	EndIf
EndFunction

Function SetDoor(ObjectReference akDoor, Bool abOpen)
	If akDoor == None
		Return
	EndIf
	If abOpen
		If akDoor.IsLocked()
			akDoor.Lock(False)
		EndIf
	ElseIf !akDoor.IsLocked()
		akDoor.SetLockLevel(255)
		akDoor.Lock(True)
	EndIf
EndFunction

Function JoinGuild()
	PlayerRef.AddToFaction(GuildFaction)
	UpdateGates()
	Debug.Notification("You are a member of the Pathless Hand.")
EndFunction

Function LeaveGuild()
	PlayerRef.RemoveFromFaction(GuildFaction)
	UpdateGates()
EndFunction
