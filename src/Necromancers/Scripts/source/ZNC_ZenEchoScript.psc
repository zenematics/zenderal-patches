Scriptname ZNC_ZenEchoScript extends Actor
{Zenderal - Necromancers: an Echo of Zen (zen.py echo_npc). A dark burst and gone when it dies. Never deleted on unload
 (2026-12-05: stage 3's Echoes had no AI process right after their placing; deleting on OnUnload was the suspect).
 Zen's ClearEchoes removes them at a shift, his defeat and a reset. Slain by the player, it heals him by a quarter
 (Zen's EchoSlain, curator 2026-12-05).}

Bool Gone
Bool Told
ZNC_ZenScript Zen               ; who placed it (Bind)

Function Bind(ZNC_ZenScript akZen)
	Zen = akZen
EndFunction

Event OnLoad()
	Debug.Trace("ZNC Echo: " + self + " loaded")
EndEvent

Event OnUnload()
	Debug.Trace("ZNC Echo: " + self + " unloaded (disabled " + IsDisabled() + ", dead " + IsDead() + ")")
EndEvent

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
	Debug.Trace("ZNC Echo: " + self + " vanishes (" + asWhy + ")")
	Form burst = Game.GetFormFromFile(0x02F293, "Enderal - Forgotten Stories.esm")   ; _00E_FS_Entropy_BoneSpirit (no damage)
	If burst && Is3DLoaded()
		PlaceAtMe(burst)
	EndIf
	Disable(True)
	Delete()
EndFunction
