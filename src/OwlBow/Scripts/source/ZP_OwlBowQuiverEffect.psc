Scriptname ZP_OwlBowQuiverEffect extends ActiveMagicEffect
{Owl Bow (Zenderal): on the player while the bow is equipped. The endless quiver (Refill); the draw sound, one of
three air swells in turn, started on arrowAttach (cut to peak at BowDrawn), stopped on a cancelled draw or the next
draw; on the shot a wing beat, or on every 5th shot the owl's hoot and a guaranteed critical hit (CritReady = 1
until the next shot; perk CritPerk reads it); the arrow right after it, fired SkyPitch degrees or more up, rains ice
on the nearest enemy (IceRain; skyReady), each shard RainBase + RainPerPoint per point of Elementalism. Setup() repairs an effect carried over in a save from an older build.}

Ammo Property IceArrow Auto
Sound Property ReleaseHoot Auto
Sound Property DrawAir1 Auto
Sound Property DrawAir2 Auto
Sound Property DrawAir3 Auto
Sound Property ShotFlap Auto
GlobalVariable Property CritReady Auto
Perk Property CritPerk Auto
Spell Property IceShard Auto
Activator Property EmptyActivator Auto
Float Property SkyPitch = -40.0 AutoReadOnly       ; GetAngleX: negative is up
Float Property RainRange = 4000.0 AutoReadOnly
Float Property RainRadius = 300.0 AutoReadOnly
Float Property RainSeconds = 4.0 AutoReadOnly
Float Property RainEvery = 0.12 AutoReadOnly
Float Property RainHeight = 700.0 AutoReadOnly
Float Property RainAimed = 0.7 AutoReadOnly          ; share of shards aimed at a hostile in the storm
Int Property RainRefresh = 4 AutoReadOnly             ; shards between rescans of who is in the storm
Float Property RainBase = 15.0 AutoReadOnly          ; damage per shard at Elementalism 0 (02 RAIN_DAMAGE = the value at 50)
Float Property RainPerPoint = 0.3 AutoReadOnly       ; + per point of Elementalism: 30 at 50, 45 at 100
Float Property SkillCap = 100.0 AutoReadOnly
Int Property CritEvery = 5 AutoReadOnly
Int Property Stock = 50 AutoReadOnly

Actor wielder
Int setupVersion = 0
Int airID = 0
Int airNext = 0
Bool drawing = False
Int shots = 0
Bool skyReady = False

Event OnEffectStart(Actor akTarget, Actor akCaster)
	wielder = akTarget
	Setup()
	Refill()
EndEvent

; an effect already running when a save was made keeps that build's registrations and property values
; (2026-11-17: every Sound was None), so every event checks this first
Function Setup()
	If setupVersion >= 6
		Return
	EndIf
	setupVersion = 6
	If !wielder
		wielder = GetTargetActor()
	EndIf
	UnregisterForAnimationEvent(wielder, "bowDrawStart")
	UnregisterForAnimationEvent(wielder, "bowDrawn")
	RegisterForAnimationEvent(wielder, "arrowRelease")
	RegisterForAnimationEvent(wielder, "BowDraw")
	RegisterForAnimationEvent(wielder, "arrowAttach")
	RegisterForAnimationEvent(wielder, "bowReset")
	If !ReleaseHoot
		ReleaseHoot = Game.GetFormFromFile(0x811, "Zenderal - Owl Bow.esp") as Sound
	EndIf
	If !DrawAir1
		DrawAir1 = Game.GetFormFromFile(0x813, "Zenderal - Owl Bow.esp") as Sound
	EndIf
	If !DrawAir2
		DrawAir2 = Game.GetFormFromFile(0x815, "Zenderal - Owl Bow.esp") as Sound
	EndIf
	If !DrawAir3
		DrawAir3 = Game.GetFormFromFile(0x817, "Zenderal - Owl Bow.esp") as Sound
	EndIf
	If !ShotFlap
		ShotFlap = Game.GetFormFromFile(0x819, "Zenderal - Owl Bow.esp") as Sound
	EndIf
	If !CritReady
		CritReady = Game.GetFormFromFile(0x81A, "Zenderal - Owl Bow.esp") as GlobalVariable
	EndIf
	If !CritPerk
		CritPerk = Game.GetFormFromFile(0x81B, "Zenderal - Owl Bow.esp") as Perk
	EndIf
	If !IceShard
		IceShard = Game.GetFormFromFile(0x81D, "Zenderal - Owl Bow.esp") as Spell
	EndIf
	If !EmptyActivator
		EmptyActivator = Game.GetFormFromFile(0x0B79FF, "Skyrim.esm") as Activator
	EndIf
	If CritPerk && !wielder.HasPerk(CritPerk)
		wielder.AddPerk(CritPerk)
	EndIf
EndFunction

Event OnAnimationEvent(ObjectReference akSource, String asEventName)
	Setup()
	If asEventName == "arrowAttach"
		StopAir()
		drawing = True
		Sound s = DrawAir1
		If airNext == 1
			s = DrawAir2
		ElseIf airNext == 2
			s = DrawAir3
		EndIf
		airNext = (airNext + 1) % 3
		airID = s.Play(wielder)
	ElseIf asEventName == "bowReset"
		If drawing
			StopAir()
		EndIf
		drawing = False
	ElseIf asEventName == "arrowRelease"
		drawing = False
		shots += 1
		If shots >= CritEvery
			shots = 0
			CritReady.SetValue(1)
			ReleaseHoot.Play(wielder)
			skyReady = True                            ; the hoot readies the next arrow's sky shot
		Else
			CritReady.SetValue(0)
			ShotFlap.Play(wielder)
			If skyReady
				skyReady = False
				Float pitch = wielder.GetAngleX()
				If pitch <= SkyPitch
					RegisterForSingleUpdate(0.25)      ; the refill first: the rain takes ~5 s on this thread
					IceRain(pitch)
				EndIf
			EndIf
		EndIf
		RegisterForSingleUpdate(0.25)
	ElseIf asEventName == "BowDraw"
		RegisterForSingleUpdate(0.25)
	EndIf
EndEvent

; the sky shot: for RainSeconds, one shard each RainEvery around the nearest hostile actor within RainRange (none:
; nothing), following it while it lives. RainAimed of them aim at a hostile inside the storm (the target or any other
; within RainRadius + 100, refreshed every RainRefresh shards), the rest at a random spot within RainRadius (looks).
; Each is RemoteCast, blamed on the wielder, from an empty activator RainHeight above (never from an actor: an
; actor casts along its facing); its markers go once the next ten have fallen.
Function IceRain(Float afPitch)
	Actor target = NearestHostile(wielder, RainRange)
	If !target || !IceShard || !EmptyActivator
		Debug.Trace("[ZP Snowveil rain] sky shot at pitch " + afPitch + ", target " + target + ": nothing to rain on")
		Return
	EndIf
	; the shard's damage by the wielder's Elementalism (Destruction), set on the spell before the first cast
	Float skill = wielder.GetActorValue("Destruction")
	If skill > SkillCap
		skill = SkillCap
	ElseIf skill < 0.0
		skill = 0.0
	EndIf
	Float damage = RainBase + RainPerPoint * skill
	IceShard.SetNthEffectMagnitude(0, damage)
	Debug.Trace("[ZP Snowveil rain] sky shot at pitch " + afPitch + ", target " + target + ", Elementalism " + skill + ": " + damage + " a shard")
	ObjectReference[] marks = new ObjectReference[22]
	Actor[] inStorm = new Actor[16]
	Float cx = target.GetPositionX()
	Float cy = target.GetPositionY()
	Float cz = target.GetPositionZ()
	Int count = (RainSeconds / RainEvery) as Int
	Int k = 0
	Int nIn = 0
	While k < count
		If !target.IsDead()
			cx = target.GetPositionX()
			cy = target.GetPositionY()
			cz = target.GetPositionZ()
		EndIf
		If k % RainRefresh == 0
			nIn = HostilesNear(target, RainRadius + 100.0, inStorm)
		EndIf
		Int slot = (k % 11) * 2
		If marks[slot]
			marks[slot].Delete()
			marks[slot + 1].Delete()
		EndIf
		ObjectReference top = wielder.PlaceAtMe(EmptyActivator, 1, False, False)
		ObjectReference ground = wielder.PlaceAtMe(EmptyActivator, 1, False, False)
		marks[slot] = top
		marks[slot + 1] = ground
		Actor victim = None
		If nIn > 0 && Utility.RandomFloat(0.0, 1.0) < RainAimed
			victim = inStorm[Utility.RandomInt(0, nIn - 1)]
			If victim.IsDead() || victim.IsDisabled()
				victim = None
			EndIf
		EndIf
		If victim
			top.SetPosition(victim.GetPositionX() + Utility.RandomFloat(-60.0, 60.0), victim.GetPositionY() + Utility.RandomFloat(-60.0, 60.0), victim.GetPositionZ() + RainHeight)
			IceShard.RemoteCast(top, wielder, victim)
		Else
			Float r = RainRadius * Math.Sqrt(Utility.RandomFloat(0.0, 1.0))
			Float ang = Utility.RandomFloat(0.0, 360.0)
			Float px = cx + r * Math.Cos(ang)
			Float py = cy + r * Math.Sin(ang)
			top.SetPosition(px + Utility.RandomFloat(-40.0, 40.0), py + Utility.RandomFloat(-40.0, 40.0), cz + RainHeight)
			ground.SetPosition(px, py, cz)
			IceShard.RemoteCast(top, wielder, ground)
		EndIf
		Utility.Wait(RainEvery)
		k += 1
	EndWhile
	Utility.Wait(1.5)
	Int i = 0
	While i < marks.Length
		If marks[i]
			marks[i].Delete()
		EndIf
		i += 1
	EndWhile
EndFunction

; the living hostiles within afRange of akCentre into akOut (at most its length); returns how many
Int Function HostilesNear(Actor akCentre, Float afRange, Actor[] akOut)
	ObjectReference[] near = PO3_SKSEFunctions.FindAllReferencesOfFormType(akCentre, 62, afRange)   ; 62 = Character
	Int n = 0
	Int i = 0
	While near && i < near.Length && n < akOut.Length
		Actor a = near[i] as Actor
		If a && a != wielder && !a.IsDead() && !a.IsDisabled() && !a.IsPlayerTeammate() && a.IsHostileToActor(wielder)
			akOut[n] = a
			n += 1
		EndIf
		i += 1
	EndWhile
	Return n
EndFunction

Actor Function NearestHostile(Actor akFrom, Float afRange)
	ObjectReference[] near = PO3_SKSEFunctions.FindAllReferencesOfFormType(akFrom, 62, afRange)   ; 62 = Character
	Actor best = None
	Float bestDistance = afRange + 1.0
	Int i = 0
	While near && i < near.Length
		Actor a = near[i] as Actor
		If a && a != wielder && !a.IsDead() && !a.IsDisabled() && !a.IsPlayerTeammate() && a.IsHostileToActor(wielder)
			Float d = a.GetDistance(akFrom)
			If d < bestDistance
				best = a
				bestDistance = d
			EndIf
		EndIf
		i += 1
	EndWhile
	Return best
EndFunction

Function StopAir()
	If airID
		Sound.StopInstance(airID)
		airID = 0
	EndIf
EndFunction

Event OnEffectFinish(Actor akTarget, Actor akCaster)
	StopAir()
	If CritReady
		CritReady.SetValue(0)
	EndIf
EndEvent

Event OnUpdate()
	Refill()
EndEvent

Function Refill()
	If !wielder
		Return
	EndIf
	Int n = wielder.GetItemCount(IceArrow)
	If n < Stock
		wielder.AddItem(IceArrow, Stock - n, True)
	EndIf
	If !wielder.IsEquipped(IceArrow)
		wielder.EquipItem(IceArrow, False, True)
	EndIf
EndFunction
