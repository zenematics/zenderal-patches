Zenderal - Calia Camp Dress Fix
===============================

Two recompiled scripts. No plugin, no records, no ESP.

  Scripts\_00E_MQ11a_Functions.pex          (+ Scripts\Source\ .psc)
  Scripts\_00E_MQ11a_CaliaAliasScript.pex   (+ Scripts\Source\ .psc)

  Base: SureAI's scripts (ScriptsEnderal.zip, Enderal 2.1.4.4), verbatim.
  Change: every line marked "; ZP".

Credit: SureAI (original scripts).

THE BUG
-------
The Black Stone (MQ11a), Castle Dal'Galar: when the player wakes up, Calia lies
wounded on a bedroll, still dressed. After "make a bed and fire for Calia" the
screen fades and she lies by the fire in her underwear. A player found that
backwards: she should be undressed while her wounds are seen to, and dressed
once she is resting by the fire.

SureAI strip her three times: WakeUpPlayer (before the player wakes),
FadeBackEverything (after the camp fade) and the Calia alias's Unconscious
OnLoad. The first call can run before her 3D is in, so it does not stick; the
second runs after MoveCaliaToMadeBed's Reset() has dressed her again.

THE FIX
-------
  - WakeUpPlayer strips her once more after the wake-up wait.
  - FadeBackEverything re-applies her outfit instead of stripping her.
  - The alias's OnLoad strips her only until the camp is made
    (MQ11a_CaliaCamp < 2), so a reload by the fire keeps her dressed.

Each change logs "[ZP Calia camp]" to the Papyrus log with what she wears.
