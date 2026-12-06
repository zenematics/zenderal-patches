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

## The player's side: DBVO voice packs

The player's dialogue choices are spoken by DBVO 2 (`DBVO.dll` 2.0.2.2), which looks each file up by the choice's
**text**, so a prompt we write is silent in both player voices until each pack has a file for it. No file = the
player says nothing and the NPC answers after DBVO's delay. Nothing patches this for us: the packs only cover
Enderal's own dialogue. The tool is **`tools/dbvo-player-lines.py`** (`sheet`, then `install` per voice).

| Voice | Profile | Pack folder under `Sound\DBVO\` | File name | Copy that plays |
|---|---|---|---|---|
| Gary (male) | `male.json`: `current_pack`, `resolve_alias_dialogue` off | `KicEnderal_Final_Voice_Pack` | XXH64 of the **UTF-8** text, seed 0, upper hex | `VDBVO Enderal` (no-match include): the Nehrimese pack's own `.lip` tracks with other audio |
| Mer (female) | `female.json`: `use_legacy_voice_over`, `legacy_pack`, `resolve_alias_dialogue` **on** | `FearTcbCiri` (DBVO 1.0 pack, Nexus 88908) | the text with spaces and `<>:"/\|?*` as `_` | `Ciri - Enderal Forgotten Stories` + `Dialogue Fixes` |

**[verified 2026-12-04]** against every choice in `reference/base/EnderalFS` + `Skyrim` (3,687 texts): 3,286 hit the
Gary pack with UTF-8 and none with cp1252 (117 of 191 accented ones hit with UTF-8); 3,153 hit the Mer pack by the
legacy rule.

- A choice's text is its CUST topic's `Name`, or a response's own `Prompt` where it has one.
- **Text replacement:** with `resolve_alias_dialogue` off DBVO uses the raw prompt (`<Global=X>` and all), with it on
  the on-screen text. The tool writes the line under both: the raw text and one copy per value the token can show
  (`VALUES` in the tool; the Pathless Hand scroll price is computed from `PH03_Jobs`' pay tables in Papyrus' 32-bit
  floats). The recording leaves the bracketed price out.
- `install` brings each recording to the pack's median speech level (measured from 120 of its own lines), then runs
  the NPC recipe above with the spoken text and copies the `.fuz` under every name. Ship the files in the MO2 mod
  that ships the plugin (`Sound\DBVO\<pack folder>\`).

### Where the audio comes from

**Gary = the Vampire voice** **[verified 2026-12-04]**. `VDBVO Enderal` was installed by hand from
`Vampire DBVO Enderal.7z` (MO2 meta: no Nexus id; nothing named Vampire is on Enderal's Nexus). It is the Nehrimese
pack (Enderal Nexus 1102, AI-generated, v3 uploaded 2026-08-20 20:51 UTC) run through a **speech-to-speech voice
changer**; the archive's files are dated the same evening. Measured on 60 shared lines: length ratio median 1.009
(46/60 within 2%), loudness envelope correlation median 0.97 (same timing and pauses), median pitch 124 Hz against
the Nehrimese 163 Hz. Whoever converted it is not recorded.

The Vampire voice is xXFEARTCBXx's AI voice made in ElevenLabs (Vampire DBVO Pack, SSE Nexus 96150). AuctorLucan
keeps it going (Vampire DBVO Remastered, SSE 120481: assets CC BY-SA 4.0, credit xXFEARTCBXx; new lines by
ElevenLabs text-to-speech, or his own reading through ElevenLabs' voice changer) and publishes a **Vampire Voice
Clone Kit** (one `.wav`, optional file on *DBVO Understudy*, SSE 199750) for an ElevenLabs *Instant Voice Clone*.
The kit's note: ElevenLabs' terms do not allow its output to be used to clone the voice in another engine. Cloning
needs a paid ElevenLabs plan (Starter or higher). New Gary lines therefore = that clone in ElevenLabs, either:

1. text-to-speech of the spoken text (simplest; the timbre matches, the delivery is the clone's own), or
2. a reading of the line (the curator's own) through ElevenLabs' voice changer with the clone (the pack's own recipe,
   and the way to fix a line whose TTS delivery is wrong).

Save each as `<file>.mp3`/`.wav` named by the sheet's `file` column and run `install --voice gary`. All 68 Pathless
Hand lines are ~1,600 characters. Credit xXFEARTCBXx for the voice (and AuctorLucan for the kit) wherever they ship.
*DBVO Understudy* itself (an SKSE plugin + MO2 tool that finds and generates missing lines with the user's own
ElevenLabs key) is not needed: it would make every player pay for their own lines; we ship the files.

The `VDBVO Enderal` pack itself has no source anyone can download, and the list redistributes it (no-match include);
xXFEARTCBXx's own page forbids conversions to other games and asks for permission before asset use. Unresolved.

**Mer = FearTcb's Ciri.** The Enderal files are optional files on Rynfri's *Ciri DBVO Voicepack Patches* (SSE 88908),
which says the voice makes the player "sound just like Ciri from the Witcher 3", made with ElevenLabs, and credits
Jo Wyatt for the voice: an ElevenLabs clone of a real actress. Claude does not generate or set up cloning for new
lines in it (asked again 2026-12-04, still no). **No existing Ciri line can stand in:** none of the 68 Pathless Hand
choices matches an installed Ciri file, even ignoring case and punctuation, as a whole line or as a sentence at
either end of a longer one (`reuse` check). Rynfri's 56 Skyrim patch archives could not be listed: Nexus' file
preview serves nothing without a login. The ways left: Rynfri / FearTcb make patches on request (their Discord, linked
from 88908); `install --voice mer` takes finished files from anyone; or leave Mer's new lines silent (DBVO skips a
missing file). Rynfri's page: asset use and modification need the author's permission.
