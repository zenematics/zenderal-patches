Scriptname ZFW_LB_NodeScript extends ObjectReference
{Zenderal - Fog Wood: a thing a Lightborn raises and the player must break - Malphas' blessed pillars, Tyr's
 standards, Morala's growths (ACTIs ZFW_LB_Pillar / Standard / Growth). Setup gives it its owner, its hits, a tag and
 (a growth) the glow light placed with it; every hit from outside the arena faction takes one (a spell or a power attack
 two), and the player's touch (OnActivate) breaks it outright (2026-11-29, curator: the Spore Growths must "actually
 disappear when interacted with / hit with melee / spell" - Morala raises them with one hit); at zero it bursts, tells
 its owner (NodeBroken), takes its glow with it and goes. Remove is the owner's way of clearing the ones still standing.}

ZFW_ArenaQuest Property Arena Auto
ZFW_LightbornScript Property Owner Auto Hidden
Int Property Tag Auto Hidden
ObjectReference Property Glow Auto Hidden
Int Hits = 0
Bool Broken = False

Function Setup(ZFW_LightbornScript akOwner, Int aiHits, Int aiTag, ObjectReference akGlow = None)
	Owner = akOwner
	Hits = aiHits
	Tag = aiTag
	Glow = akGlow
	Broken = False
EndFunction

Bool Function Counts(ObjectReference akWho)
	{The player and anyone outside the arena faction; the horde and the Lightborn's own never count.}
	Actor who = akWho as Actor
	If who != None && who != Arena.PlayerRef && who.IsInFaction(Arena.ArenaFaction)
		Return False
	EndIf
	Return True
EndFunction

Event OnActivate(ObjectReference akActionRef)
	If Broken || akActionRef == None || !Counts(akActionRef)
		Return
	EndIf
	Debug.Trace("ZFW: " + GetBaseObject().GetName() + " torn out by " + akActionRef)
	Break()
EndEvent

Event OnHit(ObjectReference akAggressor, Form akSource, Projectile akProjectile, Bool abPowerAttack, Bool abSneakAttack, Bool abBashAttack, Bool abHitBlocked)
	If Broken || !Counts(akAggressor)
		Return
	EndIf
	Int taken = 1
	If (akSource as Spell) != None || abPowerAttack
		taken = 2
	EndIf
	Hits -= taken
	If Hits > 0
		Debug.Notification(GetBaseObject().GetName() + ": " + Hits + " more")
		Return
	EndIf
	Debug.Trace("ZFW: " + GetBaseObject().GetName() + " broken by " + akAggressor + " with " + akSource + " (power attack " + abPowerAttack + ")")
	Break()
EndEvent

Function Break()
	{Burst, tell the owner, go.}
	Broken = True
	PlaceAtMe(Arena.ManifestBurst)
	If Owner != None
		Owner.NodeBroken(self, Tag)
	EndIf
	Remove()
EndFunction

Function Remove()
	{The node and its glow light gone, no burst, nothing told (the owner's Finish on the ones still standing).}
	Broken = True
	If Glow != None
		Glow.Disable()
		Glow.Delete()
		Glow = None
	EndIf
	Disable()
	Delete()
EndFunction
