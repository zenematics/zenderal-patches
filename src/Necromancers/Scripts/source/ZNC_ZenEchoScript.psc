Scriptname ZNC_ZenEchoScript extends Actor
{Zenderal - Necromancers: an Echo of Zen (zen.py echo_npc). A dark burst and gone when it dies. Never deleted on unload
 (2026-12-05: stage 3's Echoes had no AI process right after their placing; deleting on OnUnload was the suspect).
 Zen's ClearEchoes removes them at a shift, his defeat and a reset. Slain by the player, it heals him by a quarter
 (Zen's EchoSlain, curator 2026-12-05). It dashes at its target as he does (curator 2026-12-06: "make Zen Dash and his
 clones dash more in stage 3"): a homing glide every DASH_EVERY_MIN-MAX s, swinging as it lands.}

Float Property DASH_MIN = 260.0 AutoReadOnly
Float Property DASH_MAX = 1400.0 AutoReadOnly
Float Property DASH_STOP = 110.0 AutoReadOnly
Float Property DASH_SPEED = 2400.0 AutoReadOnly
Float Property DASH_STEP = 0.05 AutoReadOnly
Float Property DASH_TIME = 1.0 AutoReadOnly
Float Property DASH_ARRIVE = 24.0 AutoReadOnly
Float Property STRIKE_LEAD = 240.0 AutoReadOnly
Float Property DASH_EVERY_MIN = 4.0 AutoReadOnly
Float Property DASH_EVERY_MAX = 6.0 AutoReadOnly
Float Property TICK = 0.5 AutoReadOnly
Float Property DELETE_GRACE = 20.0 AutoReadOnly

Bool Gone
Bool Told
Bool Dashing
Float NextDash
Float LastTick
ZNC_ZenScript Zen               ; who placed it (Bind)

Function Bind(ZNC_ZenScript akZen)
	Zen = akZen
	NextDash = Utility.GetCurrentRealTime() + Utility.RandomFloat(2.0, 4.0)
	RegisterForSingleUpdate(1.0)
EndFunction

Event OnLoad()
	Debug.Trace("ZNC Echo: " + self + " loaded")
	If Zen && !Gone
		RegisterForSingleUpdate(1.0)
	EndIf
EndEvent

Event OnUnload()
	Debug.Trace("ZNC Echo: " + self + " unloaded (disabled " + IsDisabled() + ", dead " + IsDead() + ")")
EndEvent

Event OnUpdate()
	If Gone || IsDead() || IsDisabled() || !Zen
		Return
	EndIf
	Float now = Utility.GetCurrentRealTime()
	If now < LastTick
		NextDash = now + 2.0                      ; a new launch: real time starts again at 0
	EndIf
	LastTick = now
	If now >= NextDash && Is3DLoaded() && !Dashing
		Int st = Zen.FightStage()
		If st >= 3 && st <= 4
			Dash()
		EndIf
		NextDash = Utility.GetCurrentRealTime() + Utility.RandomFloat(DASH_EVERY_MIN, DASH_EVERY_MAX)
	EndIf
	If Is3DLoaded()
		RegisterForSingleUpdate(TICK)
	EndIf
EndEvent

Function Dash()
	{Zen's Rush, smaller: straight at its target, landing DASH_STOP in front of it, the power attack swinging as it
	 comes; a homing TranslateTo (never a MoveTo: it resets the graph). The landing's floor is Zen's FloorOffset.}
	Actor t = GetCombatTarget()
	If !t || t.IsDead() || IsBleedingOut() || GetCombatState() == 0 || IsInKillMove() || PO3_SKSEFunctions.GetActorKnockState(self) != 0
		Return
	EndIf
	Float d = GetDistance(t)
	If d < DASH_MIN || d > DASH_MAX || !HasLOS(t)
		Return
	EndIf
	Dashing = True
	Float ux = GetPositionX() - t.GetPositionX()   ; the landing, seen from the target: DASH_STOP back toward the Echo
	Float uy = GetPositionY() - t.GetPositionY()
	Float lift = Zen.FloorOffset(t, ux / d * DASH_STOP, uy / d * DASH_STOP)
	SetDontMove(True)
	Sound sprint = Game.GetFormFromFile(0x044681, "Skyrim.esm") as Sound          ; MAGShoutSprintFire
	If sprint
		sprint.Play(self)
	EndIf
	Dust()
	Float t0 = Utility.GetCurrentRealTime()
	Bool swung = False
	Bool there = False
	While !there && !IsDead() && !t.IsDead() && Utility.GetCurrentRealTime() - t0 < DASH_TIME
		Float mx = GetPositionX()
		Float my = GetPositionY()
		Float tx = t.GetPositionX()
		Float ty = t.GetPositionY()
		Float dx = tx - mx
		Float dy = ty - my
		Float dd = Math.Sqrt(dx * dx + dy * dy)
		If dd < 1.0
			dd = 1.0
		EndIf
		Float ex = tx - dx / dd * DASH_STOP
		Float ey = ty - dy / dd * DASH_STOP
		Float rx = ex - mx
		Float ry = ey - my
		Float left = Math.Sqrt(rx * rx + ry * ry)
		If left <= DASH_ARRIVE
			there = True
		Else
			If !swung && left <= STRIKE_LEAD
				Debug.SendAnimationEvent(self, "attackPowerStartForward")
				swung = True
			EndIf
			TranslateTo(ex, ey, t.GetPositionZ() + lift, 0.0, 0.0, GetAngleZ() + GetHeadingAngle(t), DASH_SPEED, 1440.0)
			Utility.Wait(DASH_STEP)
		EndIf
	EndWhile
	StopTranslation()
	SetDontMove(False)
	Dust()
	If !swung && !IsDead()
		Debug.SendAnimationEvent(self, "attackStart")
	EndIf
	Debug.Trace("ZNC Echo: " + self + " dashes from " + (d as Int) + ", lands " + (GetDistance(t) as Int) + " from its target, swung " + swung)
	Dashing = False
EndFunction

Function Dust()
	Form dust = Game.GetFormFromFile(0x0EEFB1, "Skyrim.esm")                      ; _00E_FXDustExplosion
	If dust
		PlaceAtMe(dust)
	EndIf
EndFunction

Event OnDying(Actor akKiller)
	Slain(akKiller)
	Vanish("dying")
EndEvent

Event OnDeath(Actor akKiller)
	Slain(akKiller)
	Vanish("dead")
EndEvent

Function Slain(Actor akKiller)
	If Told
		Return
	EndIf
	Told = True
	If Zen
		Zen.EchoSlain(self, akKiller)
	Else
		Debug.Trace("ZNC Echo: " + self + " fell to " + akKiller + " with no Zen bound (placed by an older build)")
	EndIf
EndFunction

Function Vanish(String asWhy)
	If Gone
		Return
	EndIf
	Gone = True
	UnregisterForUpdate()
	Debug.Trace("ZNC Echo: " + self + " vanishes (" + asWhy + ")")
	Form burst = Game.GetFormFromFile(0x02F293, "Enderal - Forgotten Stories.esm")   ; _00E_FS_Entropy_BoneSpirit (no damage)
	If burst && Is3DLoaded()
		PlaceAtMe(burst)
	EndIf
	StopCombat()
	Disable(True)
	; deleted only DELETE_GRACE later (2026-12-07 21:00:55 crash: a combat pathing search ran on after its actor was
	; deleted and read through the empty handle); this is the Echo's own death event thread, so it can wait
	Utility.Wait(DELETE_GRACE)
	Delete()
EndFunction
