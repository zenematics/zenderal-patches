Scriptname ZP_StormCloudEffect extends ActiveMagicEffect
{Prophecy Druidic - Storm Cloud (curator 2026-12-27: "a storm cloud in the air above the player with large enough radius
for lightning to strike from it on enemies that are within range of it"). The effect lasts the storm on the caster. It
places CloudBase (Storm Call's StormHazard.nif with its sheets baked visible by tools/18, the shout's sky-wide cloud, at
Scale: its cloud sheets hang ~1000 units up and ~3000 wide) on the player's position and plays the mesh's mBegin / mLoop / mEnd sequences; every Tick the
cloud is sent after the player (TranslateTo), and every StrikeEvery seconds one living hostile within Radius, picked at
random, that would fight the player or is fighting them (Threatens), is struck: Bolt (Storm Call's own sky bolt: a beam from BoltHeight above it, blamed on the player) is RemoteCast
from a marker over its head, with StrikeLight flashed there for a moment.}

Activator Property CloudBase Auto
Activator Property Marker Auto
Spell Property Bolt Auto
Light Property StrikeLight Auto
Float Property Radius = 1800.0 Auto
Float Property Scale = 1.0 Auto
Float Property StrikeEvery = 1.5 Auto
Float Property Tick = 0.5 Auto
Float Property BoltHeight = 330.0 Auto
Float Property FollowSpeed = 900.0 Auto
Float Property Scatter = 60.0 Auto

Int Property kActorCharacter = 62 AutoReadOnly

ObjectReference Cloud
Actor Player
Bool Running = False

Event OnEffectStart(Actor akTarget, Actor akCaster)
	Player = akCaster
	Cloud = akCaster.PlaceAtMe(CloudBase, 1, False, True)
	Cloud.SetPosition(akCaster.GetPositionX(), akCaster.GetPositionY(), akCaster.GetPositionZ())
	Cloud.SetScale(Scale)
	Cloud.Enable()
	Cloud.PlayAnimation("mBegin")
	Running = True
	Utility.Wait(0.2)
	Debug.Trace("[ZP Storm Cloud] gathers over the player: 3D loaded " + Cloud.Is3DLoaded() + ", scale " + Cloud.GetScale() + ", " + (Cloud.GetPositionZ() - akCaster.GetPositionZ()) + " above the feet")
	Float since = 0.0
	Float age = 0.0
	Bool looping = False
	Int strikes = 0
	While Running && Cloud
		age += Tick
		since += Tick
		If !looping && age >= 2.0
			Cloud.PlayAnimation("mLoop")
			looping = True
		EndIf
		Float px = Player.GetPositionX()
		Float py = Player.GetPositionY()
		Float pz = Player.GetPositionZ()
		Float dx = px - Cloud.GetPositionX()
		Float dy = py - Cloud.GetPositionY()
		If dx * dx + dy * dy > 40.0 * 40.0
			Cloud.TranslateTo(px, py, pz, 0.0, 0.0, 0.0, FollowSpeed, 0.0)
		EndIf
		If since >= StrikeEvery
			since = 0.0
			Actor a = Pick()
			If a
				Strike(a)
				strikes += 1
			EndIf
		EndIf
		Utility.Wait(Tick)
	EndWhile
	Debug.Trace("[ZP Storm Cloud] " + strikes + " strikes")
EndEvent

Event OnEffectFinish(Actor akTarget, Actor akCaster)
	Running = False
	If Cloud
		Cloud.StopTranslation()
		Cloud.PlayAnimation("mEnd")
		Utility.Wait(0.5)   ; the sheets' alpha is baked (tools/18), mEnd does not fade them: a short tail only
		Cloud.Disable()
		Cloud.Delete()
		Cloud = None
	EndIf
	Debug.Trace("[ZP Storm Cloud] gone")
EndEvent

Actor Function Pick()
	ObjectReference[] near = PO3_SKSEFunctions.FindAllReferencesOfFormType(Player, kActorCharacter, Radius)
	Actor[] found = new Actor[32]
	Int n = 0
	Int i = 0
	While near && i < near.Length && n < found.Length
		Actor a = near[i] as Actor
		If a && a != Player && !a.IsDead() && !a.IsGhost() && a.IsHostileToActor(Player) && Threatens(a)
			found[n] = a
			n += 1
		EndIf
		i += 1
	EndWhile
	If n == 0
		Return None
	EndIf
	Return found[Utility.RandomInt(0, n - 1)]
EndFunction

; 2026-12-30 (curator: "Storm cloud does not target non-aggressive animals, anything not hostile to the player it doesn't
; automatically strike"): a faction enemy that never attacks (Aggression 0: deer, most animals, the skittish) is not a
; threat; something is struck only when it would fight the player (Aggression >= 1, Aggressive) or is already fighting them.
Bool Function Threatens(Actor a)
	If a.GetCombatTarget() == Player
		Return True
	EndIf
	Return a.GetActorValue("Aggression") >= 1.0
EndFunction

Function Strike(Actor akVictim)
	ObjectReference m = akVictim.PlaceAtMe(Marker, 1, False, False)
	m.SetPosition(akVictim.GetPositionX() + Utility.RandomFloat(-Scatter, Scatter), akVictim.GetPositionY() + Utility.RandomFloat(-Scatter, Scatter), akVictim.GetPositionZ() + BoltHeight)
	Bolt.RemoteCast(m, Player, akVictim)
	ObjectReference flash = None
	If StrikeLight
		flash = m.PlaceAtMe(StrikeLight)
	EndIf
	Debug.Trace("[ZP Storm Cloud] bolt on " + akVictim)
	Utility.Wait(0.25)
	If flash
		flash.Disable()
		flash.Delete()
	EndIf
	m.Delete()
EndFunction
