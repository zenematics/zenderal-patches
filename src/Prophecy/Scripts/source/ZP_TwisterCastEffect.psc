Scriptname ZP_TwisterCastEffect extends ActiveMagicEffect
{Prophecy Druidic - Twister (curator 2026-12-27: "fires several small Twisters in a cone outward from the caster, knocking
back enemies and dealing physical damage"). Gusts small twisters leave the caster at chest height Ahead units out, fanned
Spread degrees apart round the crosshair's heading (ZP_Aim.CameraAim; the player's own angle without the DLL), each a
RemoteCast of the Gust spell blamed on the player (a Cone projectile, Whisper's Soul Cleave pattern: it passes through
every actor on its way; the gust spell's effects knock each back and hurt it). The markers are deleted afterwards.}

Spell Property Gust Auto
Activator Property Marker Auto
Int Property Gusts = 5 Auto
Float Property Spread = 14.0 Auto
Float Property Ahead = 90.0 Auto      ; more than RemoteCastAimFix's 64 from the player's magic nodes: HWYA leaves the aim alone
Float Property Far = 1100.0 Auto
Float Property Height = 64.0 Auto

Event OnEffectStart(Actor akTarget, Actor akCaster)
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
	Float cx = akCaster.GetPositionX()
	Float cy = akCaster.GetPositionY()
	Float cz = akCaster.GetPositionZ() + Height
	ObjectReference[] marks = new ObjectReference[16]
	Int i = 0
	While i < Gusts && i * 2 + 1 < marks.Length
		Float a = heading + (i - (Gusts - 1) * 0.5) * Spread
		Float dx = Math.Sin(a)
		Float dy = Math.Cos(a)
		ObjectReference from = akCaster.PlaceAtMe(Marker, 1, False, False)
		from.SetPosition(cx + Ahead * dx, cy + Ahead * dy, cz)
		ObjectReference into = akCaster.PlaceAtMe(Marker, 1, False, False)
		into.SetPosition(cx + (Ahead + Far) * dx, cy + (Ahead + Far) * dy, cz)
		Gust.RemoteCast(from, akCaster, into)
		marks[i * 2] = from
		marks[i * 2 + 1] = into
		i += 1
	EndWhile
	Debug.Trace("[ZP Twister] " + Gusts + " gusts round heading " + heading)
	Utility.Wait(3.0)
	i = 0
	While i < marks.Length
		If marks[i]
			marks[i].Delete()
		EndIf
		i += 1
	EndWhile
EndEvent
