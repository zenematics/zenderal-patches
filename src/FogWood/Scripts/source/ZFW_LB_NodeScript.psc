Scriptname ZFW_LB_NodeScript extends ObjectReference
{Zenderal - Fog Wood: a thing a Lightborn raises and the player must break - Malphas' blessed pillars, Tyr's
 standards, Morala's growths (ACTIs ZFW_LB_Pillar / Standard / Growth). Setup gives it its owner, its hits and a
 tag; every hit from outside the arena faction takes one (a spell or a power attack two); at zero it bursts, tells
 its owner (NodeBroken) and goes.}

ZFW_ArenaQuest Property Arena Auto
ZFW_LightbornScript Property Owner Auto Hidden
Int Property Tag Auto Hidden
Int Hits = 0
Bool Broken = False

Function Setup(ZFW_LightbornScript akOwner, Int aiHits, Int aiTag)
	Owner = akOwner
	Hits = aiHits
	Tag = aiTag
	Broken = False
EndFunction

Event OnHit(ObjectReference akAggressor, Form akSource, Projectile akProjectile, Bool abPowerAttack, Bool abSneakAttack, Bool abBashAttack, Bool abHitBlocked)
	If Broken
		Return
	EndIf
	Actor who = akAggressor as Actor
	If who != None && who != Arena.PlayerRef && who.IsInFaction(Arena.ArenaFaction)
		Return                                  ; the horde and the Lightborn's own hits never count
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
	Broken = True
	PlaceAtMe(Arena.ManifestBurst)
	If Owner != None
		Owner.NodeBroken(self, Tag)
	EndIf
	Disable()
	Delete()
EndEvent
