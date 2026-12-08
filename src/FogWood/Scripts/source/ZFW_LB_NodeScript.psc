Scriptname ZFW_LB_NodeScript extends ObjectReference
{Zenderal - Fog Wood: a thing a Lightborn raises and the player must break - Malphas' blessed pillars, Tyr's
 standards, Morala's growths (ACTIs ZFW_LB_Pillar / Standard / Growth). Setup gives it its owner, its hits, a tag and
 (a growth) the glow light placed with it, (a standard) the banner cloth hung on it; every hit from outside the arena faction takes one (a spell or a power attack
 two), and the player's touch (OnActivate) breaks it outright (2026-11-29, curator: the Spore Growths must "actually
 disappear when interacted with / hit with melee / spell" - Morala raises them with one hit); at zero it bursts, tells
 its owner (NodeBroken), takes its glow with it and goes. Remove is the owner's way of clearing the ones still standing.}

ZFW_ArenaQuest Property Arena Auto
ZFW_LightbornScript Property Owner Auto Hidden
Int Property Tag Auto Hidden
ObjectReference Property Glow Auto Hidden
ObjectReference Property Cloth Auto Hidden
Int Hits = 0
Bool Broken = False

Function Setup(ZFW_LightbornScript akOwner, Int aiHits, Int aiTag, ObjectReference akGlow = None, ObjectReference akCloth = None)
	Owner = akOwner
	Hits = aiHits
	Tag = aiTag
	Glow = akGlow
	Cloth = akCloth
	Broken = False
EndFunction

Bool Function Counts(ObjectReference akWho)
	{An actor outside the arena faction (the player, a follower, a summon); the horde and the Lightborn's own never count, and
	 neither does a hit with no actor behind it: a hazard on the ground or an explosion (2026-11-29 evening: two growths died
	 to a hazard and the third to our own burst, ExplosionIllusionMassiveLight01's 5333-unit reach, within a second of the
	 planting).}
	Actor who = akWho as Actor
	If who == None
		Return False
	EndIf
	If who != Arena.PlayerRef && who.IsInFaction(Arena.ArenaFaction)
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
	{The node, its glow light and its cloth gone, no burst, nothing told (the owner's Finish on the ones still standing).}
	Broken = True
	If Glow != None
		Glow.Disable()
		Glow.Delete()
		Glow = None
	EndIf
	If Cloth != None
		Cloth.Disable()
		Cloth.Delete()
		Cloth = None
	EndIf
	Disable()
	Delete()
EndFunction
