Scriptname ZP_TornadoEffect extends ActiveMagicEffect
{Prophecy Druidic - Tornado (curator 2026-12-27: "1 single large Twister that moves / tracks targets, dealing damage and
knocking them up; can fire elemental spells to empower the Twister with Frost, Shock or Fire"). The effect lasts the
tornado's life on the caster. It places TornadoBase (Aero's tornado hazard mesh at Scale) Ahead units out along the
crosshair, on the ground (ZP_Aim.GroundBelow), and every Tick: picks the nearest living hostile within SeekRange and
sends the tornado at it (TranslateTo at Speed); casts Hit (physical damage) from the player at every hostile within
Radius - or the element's spell once empowered (the same, plus fire / frost / shock: a burn, a slow, a Magicka drain);
every KnockEvery seconds those within Radius that are not ActorTypeBoss are thrown (PushActorAway from the tornado,
then an upward havok impulse: Seismic Stomp's launch). Empowerment: the player's spell casts are heard as animation
events (BeginCast*, *_SpellFire_Event); a cast spell with a MagicDamageFire / Frost / Shock effect, while the player
faces the tornado (within EmpowerArc degrees, EmpowerRange) sets the element, and a light of that colour rides along.
Aero's mesh fades itself out from 9.6 s and is gone at 12 (its own keys), so the spell lasts 12 s; the effect's end
disables and deletes the tornado.}

Activator Property TornadoBase Auto
Activator Property Marker Auto
Spell Property Hit Auto
Spell Property HitFire Auto
Spell Property HitFrost Auto
Spell Property HitShock Auto
Light Property LightFire Auto
Light Property LightFrost Auto
Light Property LightShock Auto
Keyword Property FireKeyword Auto
Keyword Property FrostKeyword Auto
Keyword Property ShockKeyword Auto
Keyword Property BossKeyword Auto
Float Property Radius = 190.0 Auto
Float Property Speed = 350.0 Auto
Float Property SeekRange = 2500.0 Auto
Float Property Ahead = 300.0 Auto
Float Property Tick = 0.5 Auto
Float Property KnockEvery = 3.0 Auto
Float Property KnockForce = 1.0 Auto
Float Property Lift = 90.0 Auto
Float Property Scale = 0.6 Auto
Float Property EmpowerArc = 35.0 Auto
Float Property EmpowerRange = 3000.0 Auto

Int Property kActorCharacter = 62 AutoReadOnly

ObjectReference Tornado
ObjectReference Glow
Actor Player
Int Element = 0
Bool Running = False

Event OnEffectStart(Actor akTarget, Actor akCaster)
	Player = akCaster
	Float heading = Heading(akCaster)
	Float x = akCaster.GetPositionX() + Ahead * Math.Sin(heading)
	Float y = akCaster.GetPositionY() + Ahead * Math.Cos(heading)
	Float z = akCaster.GetPositionZ()
	ObjectReference probe = akCaster.PlaceAtMe(Marker, 1, False, False)
	probe.SetPosition(x, y, z + 100.0)
	Float[] g = ZP_Aim.GroundBelow(probe, 200.0, 1500.0)
	If g && g.Length >= 1
		z = g[0]
	EndIf
	probe.Delete()
	Tornado = akCaster.PlaceAtMe(TornadoBase, 1, False, True)
	Tornado.SetPosition(x, y, z)
	Tornado.SetScale(Scale)
	Tornado.Enable()
	Tornado.PlayAnimation("mIdle")
	RegisterForAnimationEvent(akCaster, "BeginCastRight")
	RegisterForAnimationEvent(akCaster, "BeginCastLeft")
	RegisterForAnimationEvent(akCaster, "MRh_SpellFire_Event")
	RegisterForAnimationEvent(akCaster, "MLh_SpellFire_Event")
	Running = True
	Debug.Trace("[ZP Tornado] rises at " + x + ", " + y + ", " + z + " (ground " + (g && g.Length >= 1) + ")")
	Float sinceKnock = 0.0
	Int ticks = 0
	While Running && Tornado
		sinceKnock += Tick
		Bool knock = sinceKnock >= KnockEvery
		Actor[] thrown = new Actor[16]
		Int n = 0
		Actor nearest = None
		Float nearestD = SeekRange + 1.0
		ObjectReference[] near = PO3_SKSEFunctions.FindAllReferencesOfFormType(Tornado, kActorCharacter, SeekRange)
		Int i = 0
		While near && i < near.Length
			Actor a = near[i] as Actor
			If a && a != Player && !a.IsDead() && !a.IsGhost() && a.IsHostileToActor(Player)
				Float d = Tornado.GetDistance(a)
				If d < nearestD
					nearestD = d
					nearest = a
				EndIf
				If d <= Radius
					Current().Cast(Player, a)
					If knock && n < thrown.Length && !a.HasKeyword(BossKeyword)
						Tornado.PushActorAway(a, KnockForce)
						thrown[n] = a
						n += 1
					EndIf
				EndIf
			EndIf
			i += 1
		EndWhile
		If knock
			sinceKnock = 0.0
		EndIf
		If nearest && Tornado
			Tornado.TranslateTo(nearest.GetPositionX(), nearest.GetPositionY(), nearest.GetPositionZ(), 0.0, 0.0, Tornado.GetAngleZ(), Speed, 0.0)
		EndIf
		If Glow && Tornado
			Glow.MoveTo(Tornado)
		EndIf
		If n > 0
			Utility.Wait(0.1)      ; PushActorAway's ragdoll must exist before the impulse can lift it
			i = 0
			While i < n
				thrown[i].ApplyHavokImpulse(0.0, 0.0, 1.0, Lift)
				i += 1
			EndWhile
			Debug.Trace("[ZP Tornado] threw " + n)
			Utility.Wait(Tick - 0.1)
		Else
			Utility.Wait(Tick)
		EndIf
		ticks += 1
		If ticks % 6 == 0
			Debug.Trace("[ZP Tornado] tick " + ticks + ": nearest " + nearest + " at " + nearestD + ", element " + Element)
		EndIf
	EndWhile
EndEvent

Event OnEffectFinish(Actor akTarget, Actor akCaster)
	Running = False
	UnregisterForAnimationEvent(akCaster, "BeginCastRight")
	UnregisterForAnimationEvent(akCaster, "BeginCastLeft")
	UnregisterForAnimationEvent(akCaster, "MRh_SpellFire_Event")
	UnregisterForAnimationEvent(akCaster, "MLh_SpellFire_Event")
	Utility.Wait(0.2)
	If Tornado
		Tornado.StopTranslation()
		Tornado.Disable(True)
	EndIf
	If Glow
		Glow.Disable(True)
	EndIf
	Utility.Wait(1.5)
	If Tornado
		Tornado.Delete()
		Tornado = None
	EndIf
	If Glow
		Glow.Delete()
		Glow = None
	EndIf
	Debug.Trace("[ZP Tornado] gone")
EndEvent

Event OnAnimationEvent(ObjectReference akSource, String asEventName)
	If akSource != Player || !Running || !Tornado
		Return
	EndIf
	Int hand = 1
	If StringUtil.Find(asEventName, "Left") >= 0 || StringUtil.Find(asEventName, "MLh") >= 0
		hand = 0
	EndIf
	Int el = ElementOf(Player.GetEquippedSpell(hand))
	If el == 0 || el == Element
		Return
	EndIf
	If Math.Abs(Player.GetHeadingAngle(Tornado)) > EmpowerArc || Player.GetDistance(Tornado) > EmpowerRange
		Debug.Trace("[ZP Tornado] " + asEventName + ": element " + el + " cast, but not at the tornado")
		Return
	EndIf
	Element = el
	If Glow
		Glow.Disable()
		Glow.Delete()
		Glow = None
	EndIf
	Light l = LightFire
	String word = "burns"
	If el == 2
		l = LightFrost
		word = "freezes"
	ElseIf el == 3
		l = LightShock
		word = "crackles"
	EndIf
	If l
		Glow = Tornado.PlaceAtMe(l)
	EndIf
	Debug.Notification("The tornado " + word + ".")
	Debug.Trace("[ZP Tornado] empowered: element " + el + " (" + asEventName + ")")
EndEvent

Spell Function Current()
	If Element == 1
		Return HitFire
	ElseIf Element == 2
		Return HitFrost
	ElseIf Element == 3
		Return HitShock
	EndIf
	Return Hit
EndFunction

Int Function ElementOf(Spell akSpell)
	If !akSpell
		Return 0
	EndIf
	Int i = akSpell.GetNumEffects()
	While i > 0
		i -= 1
		MagicEffect me = akSpell.GetNthEffectMagicEffect(i)
		If me
			If me.HasKeyword(FireKeyword)
				Return 1
			ElseIf me.HasKeyword(FrostKeyword)
				Return 2
			ElseIf me.HasKeyword(ShockKeyword)
				Return 3
			EndIf
		EndIf
	EndWhile
	Return 0
EndFunction

Float Function Heading(Actor akCaster)
	Float heading = akCaster.GetAngleZ()
	Float[] aim = ZP_Aim.CameraAim()
	If aim && aim.Length == 6
		Float l = Math.Sqrt(aim[3] * aim[3] + aim[4] * aim[4])
		If l > 0.001
			heading = Math.Acos(aim[4] / l)
			If aim[3] < 0.0
				heading = -heading
			EndIf
		EndIf
	EndIf
	Return heading
EndFunction
