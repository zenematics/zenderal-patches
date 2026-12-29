Scriptname ZP_CryoBurstScript extends ObjectReference
{Prophecy Artificer - the Cryo Grenade's burst (curator 2026-12-11): placed by the grenade's explosion where it lands.
Casts Freeze (ZP_Prophecy_CryoGrenade_FreezeSpell: frost damage + ZP_CryoFreezeEffect) on every living enemy of the
player within Radius, blamed on the player, then removes itself. The freeze effect itself decides who freezes (no
higher level than the player, not unique) and who only takes the frost.
The frost is the spell record's flat 25: scaled by level it killed the enemies it should freeze (curator 2026-12-26).}

Spell Property Freeze Auto
Float Property Radius = 250.0 Auto
Int Property kActorCharacter = 62 AutoReadOnly

Event OnInit()
	Actor player = Game.GetPlayer()
	ObjectReference[] near = PO3_SKSEFunctions.FindAllReferencesOfFormType(self, kActorCharacter, Radius)
	Int n = 0
	Int i = 0
	While near && i < near.Length
		Actor a = near[i] as Actor
		If a && a != player && !a.IsDead() && !a.IsPlayerTeammate() && a.IsHostileToActor(player)
			Float before = a.GetActorValue("Health")
			Freeze.Cast(player, a)
			Debug.Trace("[ZP Cryo Grenade] " + a.GetLeveledActorBase().GetName() + " level " + a.GetLevel() + ": Health " + before + " -> " + a.GetActorValue("Health"))
			n += 1
		EndIf
		i += 1
	EndWhile
	Debug.Trace("[ZP Cryo Grenade] burst: " + n + " enemies in the frost")
	Disable()
	Delete()
EndEvent
