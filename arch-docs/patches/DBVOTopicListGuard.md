# DBVOTopicListGuard

## Current summary

- **Ships:** `ZenDBVOTopicListGuard.dll`
- **Block:** none

The player's voice line no longer plays twice. While DBVO 2 holds a clicked topic back until the player's line
ends, the topic list is kept from coming back and being clicked again. Hooks `DialogueMenu::AdvanceMovie` (vfunc 5)
and reads two globals in DBVO.dll, pinned to 2.0.2.2 (TimeDateStamp `0x6AB06DCE`). **1.0.0 (2026-12-29): built
clean, live copy in Patch Collection, confirmed in game once (log, 2026-12-29).**

- **Source:** `src/DBVOTopicListGuard/` (C++ in `src/`, build with `build.cmd`, which finds Visual Studio by vswhere)
- **Ships:** **no plugin**: `SKSE/Plugins/ZenDBVOTopicListGuard.dll`
- **FormID block:** none

## The report

Discord `zenderal-bug-reports`, "Doubled speech lines" (2026-12-12): "my characters voice lines are duplicated or
repeated twice before the npc responds". A second player: the option is spoken but "still available to choose in
the dialogue menu. So if you press on the option again, your character speaks again".

## Cause

Needs a topic picked **while the NPC is still finishing the previous line**:

1. The click puts `dialoguemenu.swf` in `TOPIC_CLICKED` and calls `TopicClicked`. DBVO catches that call, plays the
   player's line and only then passes it on. Until then the engine does not know a topic was picked. **[verified by
   disassembly]**
2. The NPC's old line ends, and the engine calls `ShowDialogueList`. The SWF accepts it in `TOPIC_CLICKED` (that is how
   it shows the list after an answer), so the old list comes back. **[verified in the decompiled SWF; Vel'dun's and
   SkyUI's are the same here]**
3. DBVO passes the click on and the NPC answers, but the list stays up. The next press is a new click: the line is
   spoken again and the NPC starts the answer again.

DBVO swallows clicks *during* the line (`[click] swallowed re-entrant click during player voice window`), so only the
press after it doubles. A longer hold makes it likelier: long lines, or the female profile's `npc_response_delay` 1000.

It is in the curator's `SceneDirector.previous.log` (2026-12-28, Magister Adrian): **[verified]**

```
23:22:26.577 Menu phase: topic clicked          "Who are you?"
23:22:27.443 Line 1 end                         (the greeting)
23:22:27.443 Menu phase: transitioning          <- the list comes back
23:22:27.657 Menu phase: topic list
23:22:27.816 Line 2 start  FE105A46             (DBVO let the click through)
23:22:29.121 Menu phase: topic clicked          "Who are you?" again
23:22:30.158 Line 3 start  FE105A46             (the same answer again)
```

The next session's log has the same topic picked after the greeting had ended: no doubling.

## Fix

Before and after each dialogue menu tick, if DBVO holds a click for this movie (`+0x1645A0` set, `+0x1645C8` = this
`GFxMovieView`) and the menu is in `TOPIC_LIST_SHOWN` or `TRANSITIONING`, the list is put away: state back to
`TOPIC_CLICKED`, `topicClicked` animation, Vel'dun's fade-in stopped, list alpha 0 if `bHideTopics` (the list's
setting) or 100. After the release the engine shows the list itself when the answer ends.

The menu is only ever put back into the state the click had left it in, so the list cannot get stuck hidden by a state
of ours. Not handled: the old line ending in the same frame DBVO releases the click.

On any other DBVO build the plugin hooks nothing and logs a warning. **Re-check the addresses after every DBVO update**
(as for `DBVOSexDefaults`).

## Test

Greet an NPC and pick a **voiced** topic while the greeting is still being spoken, choosing one whose player line
outlasts the greeting (Magister Adrian, "Who are you?"). The list must stay away until the NPC has answered.
`Documents/My Games/Skyrim Special Edition/SKSE/ZenDBVOTopicListGuard.log` gets `topic list came back ... put away
again` each time it steps in. Then check that the list returns after the answer.

**Result (curator, 2026-12-29):** works. Myrthe Eagleeye, "Show me what you're selling." picked during "Greetings.":
the guard logged `topic list came back (state 3) ... put away again (HIDE_TOPICS true)` at 21:43:34.751, as the greeting
ended (`Line 1 end` 34.762). CCC's log stays on `topic clicked` until the answer (35.192) has ended, the line is spoken
once, and the list returns at 36.834. The guard stepped in this one time; the session's other topics never needed it.
