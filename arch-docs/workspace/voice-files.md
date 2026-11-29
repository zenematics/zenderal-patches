# Voice files for new dialogue (`.fuz`)

A response (INFO) with no voice file plays silent and its subtitle flashes by in a moment: the list has **no Fuz Ro
D'oh** (FLICK, despite the name, is a console kit). A `.fuz` = xWMA audio + FaceFX `.lip`, and with one the line plays
for its length and the mouth moves. Everything needed ships with the Creation Kit install (`tools.json`
`papyrusCompiler`'s `Root/Tools`): `LipGen/LipGenerator/LipGenerator.exe` (+ `FonixData.cdf`), `Audio/xwmaencode.exe`,
`LipGen/LipFuzer/LIPFuzer.exe`. No xVASynth; ffmpeg only as `imageio_ffmpeg.get_ffmpeg_exe()` (2026-11-19).

A line whose text is not read from a condition function (god mode, for one) can still branch: a GLOB the script sets
when the `Dialogue Menu` opens (`RegisterForMenu` + `OnMenuOpen`), with `GetGlobalValue` on the INFOs. An INFO's
conditions are evaluated when the player picks the topic, after the menu has opened, so the value is fresh.

## Where the engine looks **[verified]**

```
Sound\Voice\<plugin file name>\<voice type EditorID>\<quest>_<topic>_<FormID>_<n>.fuz
```

- `<quest>_<topic>` = the INFO's quest EditorID and its topic's EditorID, **cut only when together they pass 25
  characters**: then the quest to **10** and the topic to fill 25 (`topic[:25 - len(quest[:10])]`). Uncut otherwise,
  even when the quest is longer than 10.
  Measured 2026-11-21 on all 8,046 voiced lines in `L - Voices.bsa` (the 27 misses are topics renamed after
  recording): `BanditDialogue` + `TargetLost` (24) -> `banditdialogue_targetlost_`, but `BanditDialogue` + a long topic
  -> `banditdial_` + 15 topic characters; `FS_NQ01` (7) -> 18, `MQ05` (4) -> 21.
  **The first rule here always cut the quest to 10** (219 files measured, none with a long quest and a short topic).
  It wrote every line of the Pathless Hand's `PH00_Hideout` (12) as `ph00_hideo_...`: 82 files the game never read, so
  Tilda, Odo and Benno, and the hideout lines of Halfcrown and the twins, flashed by silent through three tests.
  `voice_name` in `src/FogWood/tools/03-install-rogue-voice.py` is the one implementation; both install tools use it.
- `<FormID>` = the INFO's FormID, 8 hex digits, **plugin index as 00** (an ESL's local ID padded likewise).
- `<n>` = the response number inside the INFO (1-based). Case does not matter.
- Keep quest and topic EditorIDs short enough that nothing is cut, or compute the cut exactly as above.
- **A missing voice file does not stop a line**: its subtitle flashes by and the dialogue goes on, so a misnamed file
  reads in game as "this NPC has no dialogue". Check the deployed names against the plugin
  (`03-install-voice.py --rename-old` asserts none is left under the old rule).

## Recipe (what `src/FogWood/tools/03-install-rogue-voice.py` does)

1. The recording as 44.1 kHz 16-bit mono PCM WAV (the tool converts any PCM WAV with numpy; MP3 and the rest go
   through the ffmpeg that the installed `imageio-ffmpeg` Python package bundles - the only decoder on this machine).
2. `LipGenerator.exe <wav> "<the record's exact text>"` writes `<wav>.lip` beside it (and a `tmp16khz.wav` in the
   working directory). The text must be the INFO's text, or the lip sync drifts.
3. `xwmaencode.exe <wav> <xwm>`.
4. `LIPFuzer.exe -s <dir> -d <dir> --norec` fuzes every `<name>.xwm` + `<name>.lip` in the folder into `<name>.fuz`.
   Its `-i` include filter matched nothing in our runs: give each line its own folder instead.
5. Copy to the path above inside the MO2 mod that ships the plugin (Patch Collection for the Rogue). Audio is not
   committed.

Reusing an NPC's own recordings instead (Clockwork Thunder's Yerai, `src/ClockworkThunder/tools/06`): copy the
existing `.fuz` under the new name and give the INFO the recorded line's exact text.
