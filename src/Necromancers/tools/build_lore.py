"""The Unsent's lore: lines their members say out of and in combat, and the journals in their camps' chests
(2026-12-06, curator: "add some dialog to the other NPCs from the faction to add the factions lore, just clues nothing
fully spelling their intentions out. we could also have journals with lore about the Factions findings and their
goals").

What the player can piece together, never said outright (arch-docs/patches/Necromancers.md, "The name: the Unsent"):
Phasmalists who question the souls of the dead under Vyn; the dead are older than any record and all tell one story
(a dreamer they followed, a madness, a red sky, a climb at the end, never told what came after); there have been
several such turnings, each with its chosen one, each told it was the last; the dead thank the gods; the Keepers burn
the circles; the First walked that road and came back; whoever breaks the last circle is brought to him.

Records (masters only vanilla + FS beyond this plugin):
  * QUST ZNC_UnsentLore 0xEC0, start game enabled, priority 100 (BanditDialogue is 99; every line is conditioned on
    the Unsent faction, so nobody else hears a word of it). Zen and his Echoes are excluded: they have their own lines.
  * 9 DIAL 0xEC1- (one per TOPICS entry; to 0xECC), INFOs 0xED0-0xEFE (one per LINES entry), 0xEFF the hush.
  * How often (2026-12-31, curator: "if one NPC says a line, the other don't repeat it ... you kill 4 of them and they
    all say the same thing ... so lower the frequency by a lot"): GLOB 0x950- (one per INFO slot) = the game day a line
    may be said again, GLOB 0xECD-0xECF (GROUPS) = the game day anyone may say a line of that group again; both set by
    ZNC_UnsentLineInfo as a line begins, both compared with GameDaysPassed; and a roll per moment (CHANCE).
  * 8 BOOK 0x9C0- (DOCS) and 10 CONT 0x9D0- (one per document, then EXTRA_CHESTS: a verbatim copy of the tier's
    camp chest, roster.CHEST, with the document added). assign_chests() gives each camp's chest the copy for its
    document (each personal document in one camp, the tier's CIRCULATED one in the rest), so
    02-plan-camps.py writes them and 13-build-lore.py swaps them in the built cells. 0x9C0-0x9FF was the unused top
    of build_npcs' NPC block (54 NPCs, 0x900-0x935), which now ends at 0x9C0.

Voice: the lines play for the eight bandit voice types the members inherit from their Traits templates
(voice_types(): five male, three female), so every line is recorded twice, by a male and a female voice (VOICES:
casting notes). dialogue/unsent-lines.csv is the recording sheet (one row per take, <INFO>_M / <INFO>_F),
dialogue/recording/Unsent_male.txt and Unsent_female.txt the recording scripts; 14-install-unsent-voice.py installs
each take into every voice type of its sex (silent placeholders until recorded).
The texts are drafts for the curator to change before recording: the lip sync is generated from the record's text, so
rerun 13 before 14 after any change.
"""
import csv
import glob
import json
import os
import re
import shutil

import roster
import zen
from common import BASE21, EGO, PLUGIN, ROOT, name_block, read, top_block, winning, write

ID_FACTION = 0x860                 # ZNC_UnsentFaction (build_npcs.build_faction)
ID_SECONDS = (0x934, 0x935)        # ZNC_LordT4_1/2, the Second of the Unsent (build_npcs, roster order)
ID_QUEST = 0xEC0
ID_TOPIC0 = 0xEC1                  # 0xEC1-0xECF
ID_INFO0 = 0xED0                   # 0xED0-0xEFF
ID_INFO_LAST = 0xEFE
ID_HUSH = 0xEFF                    # the silent answer that keeps an Enderal bandit line out (hush())
ID_QUIET0 = 0xECD                  # 0xECD-0xECF: GLOB, one per GROUPS entry
ID_SAID0 = 0x950                   # 0x950-0x97F: GLOB, one per INFO slot (ID_SAID0 + n for ID_INFO0 + n)
ID_BOOK0 = 0x9C0                   # 0x9C0-0x9CF
ID_CHEST0 = 0x9D0                  # 0x9D0-0x9DF (0x9D0-0x9D7 one per DOCS entry, then EXTRA_CHESTS)
PRIORITY = 100
S = 'Skyrim.esm'
SHEET = os.path.normpath(os.path.join(ROOT, '..', 'dialogue', 'unsent-lines.csv'))
RECORDING = os.path.join(os.path.dirname(SHEET), 'recording')     # gitignored, rewritten by every build

# who records what: the members are men and women (voice_types()), so every line has a male and a female take,
# recorded as <INFO>_M / <INFO>_F. Their grunts and battle cries stay Enderal's bandit voices, so a plain, rough
# voice fits them better than a theatrical one.
VOICES = [('M', 'male', 'Male, 30s to 50s: a Phasmalist or a warden in plate. Low, dry, a little hoarse from nights of '
                        'candle smoke. Calm and certain, never ranting: he has heard the dead and believes them. '
                        'Plain and rough, not theatrical: his grunts and battle cries are Enderal\'s bandit voices.'),
          ('F', 'female', 'Female, 20s to 40s: a Phasmalist or a squire. Low and even, quietly intense, more tired '
                          'than cruel: she has heard the dead and believes them. Plain and rough, not theatrical: '
                          'her grunts and battle cries are Enderal\'s bandit voices.')]

# (key, EditorID, category, subtype, subtype name): codes read from Enderal's own topics (BanditDialogue_AlertIdle,
# _LostIdle, _LostToNormal, _NormalToCombat; CrimeQuest_CombatToLost; CaliaDialogue_CombatToNormal; ArkGenericDialogue_Death)
TOPICS = [('idle', 'ZNC_UL_Idle', 'Misc', 'Idle', 'IDLE'),
          ('alert', 'ZNC_UL_Alert', 'Detection', 'NormalToAlert', 'NOTA'),
          ('search', 'ZNC_UL_Search', 'Detection', 'AlertIdle', 'ALIL'),
          ('lost', 'ZNC_UL_Lost', 'Detection', 'CombatToLost', 'COLO'),
          ('hunt', 'ZNC_UL_Hunt', 'Detection', 'LostIdle', 'LOIL'),
          ('giveup', 'ZNC_UL_GiveUp', 'Detection', 'LostToNormal', 'LOTN'),
          ('fight', 'ZNC_UL_Fight', 'Detection', 'NormalToCombat', 'NOTC'),
          ('won', 'ZNC_UL_Won', 'Detection', 'CombatToNormal', 'COTN'),
          ('death', 'ZNC_UL_Death', 'Combat', 'Death', 'DETH')]

# (recording / INFO EditorID suffix, topic key, text, direction, extra conditions). Extra: 'player' = only at the
# player (combat target), 'notsecond' = never the Second of the Unsent himself.
LINES = [
    ('Idle01', 'idle', "The one in the coffin said the same thing as the last one. Word for word.",
     'weary, to a fellow member at the circle', ()),
    ('Idle02', 'idle', "Keep the candles lit. They don't come back the same in the dark.", 'practical, low', ()),
    ('Idle03', 'idle', "Write it down before it fades. They never say it twice.", 'hurried, a scribe', ()),
    ('Idle04', 'idle', "Every one of them thought they were the last.", 'to themselves, quiet', ()),
    ('Idle05', 'idle', "No one sent us. Say it when you're afraid.", 'a creed, said softly', ()),
    ('Idle06', 'idle', "If they were heroes, why are they all so afraid?", 'troubled, half a question to nobody', ()),
    ('Idle07', 'idle', "The First walked where they walked. He came back. That's enough for me.", 'conviction', ()),
    ('Idle08', 'idle', "The Second says listen first and judge later. The dead don't lie. They're only late.",
     'passing on advice', ('notsecond',)),
    ('Idle09', 'idle', "Keep your voice down. The Keepers know what our candles look like.", 'nervous, a whisper', ()),
    ('Idle10', 'idle', "They all dreamt before it started. Every last one of them.", 'uneasy', ()),
    ('Idle11', 'idle', "Asked one what the sky looked like at the end. It just said 'red' until the candle went out.",
     'hollow, almost a laugh', ()),
    ('Idle12', 'idle', "Somewhere out there, someone's having the dream right now. Poor soul.", 'pity', ()),
    ('Idle13', 'idle', "They never curse the gods. Have you noticed? Not once.", 'low, suspicious', ()),
    ('Idle14', 'idle', "Same story every time. Only the name changes.", 'flat, tired', ()),
    ('Alert01', 'alert', "Something's out there. The dead don't walk like that.", 'alert, listening', ()),
    ('Alert02', 'alert', "Did you hear that? Not one of ours.", 'sharp', ()),
    ('Alert03', 'alert', "Who's there? Speak, or be spoken for.", 'calling out, cold', ()),
    ('Search01', 'search', "Show yourself. We've questioned worse than you.", 'searching, contemptuous', ()),
    ('Search02', 'search', "Come out. We only want to talk. At first.", 'searching, mock-friendly', ()),
    ('Lost01', 'lost', "Hide, then. They all hid, in the end.", 'calling after the one who got away', ()),
    ('Lost02', 'lost', "Run while it's still your choice.", 'calling after, quiet threat', ()),
    ('Hunt01', 'hunt', "We'll find you. We found the others.", 'hunting, patient', ()),
    ('Hunt02', 'hunt', "The dead will tell us where you went.", 'hunting, certain', ()),
    ('GiveUp01', 'giveup', "Back to the circle. The night is short.", 'giving up the search', ()),
    ('GiveUp02', 'giveup', "Gone. Or not arrived yet.", 'giving up, uneasy', ()),
    ('Fight01', 'fight', "You. The dead described you well.", 'recognition, cold', ('player',)),
    ('Fight02', 'fight', "Not yet! Not before it speaks!", 'desperate, guarding the rite', ()),
    ('Fight03', 'fight', "Whoever sent you never told you the end.", 'bitter', ('player',)),
    ('Fight04', 'fight', "Another one, walking the same road.", 'grim, almost sad', ('player',)),
    ('Fight05', 'fight', "Get away from the circle!", 'shouted', ()),
    ('Won01', 'won', "Lay them by the circle. Everyone gets asked.", 'after a fight, matter of fact', ()),
    ('Won02', 'won', "Another one for the coffin. Maybe this one will answer.", 'after a fight, tired', ()),
    ('Death01', 'death', "Tell the First... we listened...", 'dying', ()),
    ('Death02', 'death', "So that's how... it ends...", 'dying, wondering', ()),
    ('Death03', 'death', "Now I'll... ask them myself...", 'dying, almost relieved', ()),
    ('Death04', 'death', "It's still... turning...", 'dying, afraid', ()),
]
# Lines taken out of the game: no INFO, no sheet row, no voice file. They keep their place in LINES, because an INFO's
# FormID is its position (ID_INFO0 + n) and the installed .fuz names carry it: deleting the entry would renumber every
# later line. Never reuse their IDs. Empty since 2026-12-31: Death02 (0xEF1) and Death03 (0xEF2), out since 2026-12-10
# because the first AI voice did not work, came back with the re-voicing (curator).
RETIRED = set()

# How often they speak. A line said by anyone is out for LINE_DAYS game days, for every Unsent. GROUPS: after a line,
# nobody says another of its group for that many real minutes. CHANCE: how likely one moment (one member dying, one
# member noticing something, one idle tick) gets a line at all, in percent; before 2026-12-31 it was always.
# A whole camp notices the player within a second, before the script can shut the group, hence the low figures.
LINE_DAYS = 3
GROUPS = [('Idle', ('idle',), 3, 6),
          ('Fight', ('alert', 'search', 'lost', 'hunt', 'giveup', 'fight', 'won'), 3, 6),
          ('Death', ('death',), 5, 10)]
CHANCE = {'idle': 20, 'alert': 12, 'search': 12, 'lost': 12, 'hunt': 12, 'giveup': 12, 'fight': 12, 'won': 12,
          'death': 20}
IDLE_RANGE = 2500                  # an idle line is only said with the player this near: not used up unheard
LINE_SCRIPT = 'ZNC_UnsentLineInfo'
DAYS_PASSED = '000039:Skyrim.esm'
TIMESCALE = '00003A:Skyrim.esm'
PLAYER_REF = '000014:Skyrim.esm'
HUSHED_VOICE = '13743A:Skyrim.esm' # VT_Female_Bandit_02: see hush()

# the documents: (key, EditorID suffix, name, tier, model, journal?, text). One per camp chest, by tier (assign_chests).
HAND = "<font face='$HandwrittenFont'>"
DOCS = [
    ('letter', 'LetterNeverSent', 'Letter, Never Sent', 1, 'NoteBloodstained01', False,
     "Tamsin,\n\n"
     "You'll have heard I left the farm. Don't believe what Father tells the neighbours. I'm not dead and I haven't "
     "gone mad, though some nights I wonder about the second.\n\n"
     "They found me after the fever took Grandmother. I sat by her grave three nights running, and on the third she "
     "answered. Not in words. In cold. The Phasmalists felt it from a hill away. They said I had the ear for it.\n\n"
     "I've learned to listen properly now. The dead out here are old, Tamsin. Older than the farm, older than Ark's "
     "walls. And they all tell the same story, as if they had learned it by heart.\n\n"
     "I can't write you what the story is. The Second reads our letters before they leave camp, and anyway I don't "
     "think you would sleep.\n\n"
     "Only this: if you ever start dreaming of a place you have never been, don't tell the priests. Come and find us.\n\n"
     "I don't think this letter will be sent either.\n\n"
     "Your brother"),
    ('rules', 'RulesOfTheCircle', 'Rules of the Circle', 1, 'NotePlain07', False,
     "RULES OF THE CIRCLE\n"
     "learn them before your first night, not after\n\n"
     "1. Light every candle before the first word. Put none out until the last answer is written.\n\n"
     "2. Ask their name last. It is the first thing they lose.\n\n"
     "3. Write down every word, even the ones that make no sense. Those most of all. They will not say it twice.\n\n"
     "4. Never ask who sent them. They will tell you.\n\n"
     "5. If one asks you whether it is over, tell it no. It will not rest otherwise, and neither will you.\n\n"
     "6. If one begins to speak of a light, a stair, or a sky gone red, fetch a Soulspeaker. Do not keep listening "
     "alone.\n\n"
     "7. Never question the dead within sight of a road. The Keepers have learned what our candles look like.\n\n"
     "8. When it is done, thank them. Nobody else ever did."),
    ('notes', 'NotesOnTheDead', 'Notes on the Questioned Dead', 2, 'JournalMiner', True,
     "Notes on the Questioned Dead\n\n"
     "The bones under the old fields are older than any record in Ark's archives. The archivists would call that "
     "impossible. The bones do not care.\n\n"
     "Eleven questioned so far this season. Soldiers, mostly. A smith. A girl who carried water for an army. "
     "Different centuries, if their clothes and their teeth are anything to go by.\n\n"
     "What they share:\n\n"
     "- Every one followed someone. Never a king or a lord. Someone who \"heard them in sleep\".\n\n"
     "- Every one speaks of a sickness of the mind before the end. Neighbour against neighbour. Red.\n\n"
     "- Every one stops talking at the same point in the story, as though a door closes on it.\n\n"
     "- Not one of them knows what came after. They were never told. I do not think anyone is ever told.\n\n"
     "The Soulspeaker says the pattern is the point. I say a pattern needs a hand to draw it. She told me to keep that "
     "thought in camp, where it belongs.\n\n"
     "For the next night: who did the one they followed answer to?"),
    ('transcript', 'TranscriptFord', 'Transcript of a Questioning', 2, 'NoteTornPaper', False,
     "Transcript, third night at the ford.\n"
     "The speaker raised from the eastern barrow.\n\n"
     "Q: Who were you?\n"
     "A: I carried the standard. Sixth of the column. My hands still ache.\n\n"
     "Q: Whose standard?\n"
     "A: Hers. She dreamt before any of us. She told us where the road went before we saw it.\n\n"
     "Q: Where did it go?\n"
     "A: Up. Always up. The towns burned behind us, and they cheered her anyway.\n\n"
     "Q: How did it end?\n"
     "A: The sky went red. She climbed the last of it alone. We waited at the bottom. We waited a long time.\n\n"
     "Q: Did she come down?\n"
     "A: ...\n\n"
     "Q: Did she come down?\n"
     "A: Is it over now? Tell me it is over.\n\n"
     "(Answered as the rules say. The candles went out on their own after that.)\n\n"
     "Scribe's note: nearly the same words as the woman from the Ark barrow and the old man at the pass. Three "
     "centuries apart. One story. Only the name of the one they followed changes."),
    ('soulspeaker', 'SoulspeakerJournal', 'Journal of a Soulspeaker', 3, 'TatteredDiary', True,
     "I.\n"
     "I used to think the Phasmalists' great sin was asking. Now I think it was the answers.\n\n"
     "II.\n"
     "Questioned a woman tonight who swore she was the last. Not the last of her family. The last. That nothing would "
     "ever need doing again, because she had done it. She was very calm about it. She has been dead longer than Ark "
     "has had a name.\n\n"
     "III.\n"
     "They are not all from one turning. I have counted three at least. Perhaps more; the oldest no longer remember "
     "enough to be counted. Each turning has its one. Each one was told the same thing. Each one believed it.\n\n"
     "IV.\n"
     "The Keepers burned a circle two valleys over. No questioning first, no trial, no record. They did not want to "
     "know what we had heard. Or they knew it already.\n\n"
     "V.\n"
     "The Second asked me today whether I would stop it, if I could. I asked him which part he meant. He said that "
     "was the right answer, and walked off before I could ask what the wrong one was.\n\n"
     "VI.\n"
     "The First is not like us. He does not question the dead. They come to him and wait, as though he were one of "
     "them who forgot to stay down. I asked him once where he had been. He said: \"Up.\" Nothing else."),
    ('light', 'OnTheLight', 'On the Light', 3, 'NoteBorder06', False,
     "Something I cannot put to the others yet.\n\n"
     "The dead curse many things. Their officers, the weather, their wives. Never once have I heard one curse the "
     "gods. They thank them. Every one, in the same words, as if reading from the same page.\n\n"
     "A man does not thank the fire that burned his house down.\n\n"
     "Unless he was taught to, a long time before the fire.\n\n"
     "Burn this when you have read it. Or don't. I find I am past being careful."),
    ('orders', 'OrdersOfTheSecond', 'Orders of the Second', 4, 'NoteBorder11', False,
     "To every circle of the Unsent:\n\n"
     "1. No circle within a day's walk of Ark until the Keepers' patrols thin out. Two circles were lost this month "
     "for the sake of a shorter road.\n\n"
     "2. Keep the old dead in their graves until they are called. We question them. We do not spend them on spite.\n\n"
     "3. Some of you have asked what to do if the one the dead describe walks into your circle. Nothing different. "
     "Let them see. Let them hear. If they will not listen, they will not listen. The ones before did not either, "
     "and we have the graves to prove it.\n\n"
     "4. Whoever breaks the last of our circles is to come before the First, living or otherwise. He has waited long "
     "enough to say what he has to say.\n\n"
     "5. We are not sent. Remember it when you are afraid.\n\n"
     "The Second"),
    ('first', 'LetterFromTheFirst', 'Letter from the First', 4, 'NotePlain07', False,
     "To those who keep the circles,\n\n"
     "You call me the First as though it were an honour. It is only an order of arrival.\n\n"
     "I walked the road they walk now. I heard the call in my sleep and thought it was meant for me alone. I climbed "
     "where they will climb. I was told what they will be told, and I believed it, as they will.\n\n"
     "I came back. None of the others did. I am not certain I came back whole.\n\n"
     "Do not pity the one the dead describe. Do not hate them either. They are doing exactly what they were made to "
     "do, as I did.\n\n"
     "Keep my hall dark. The sun has seen enough of me.\n\n"
     "Z."),
]
# Each personal document lies in ONE camp's chest; a circulated one fills the tier's other chests (2026-12-08,
# curator: "repeat copies of 'letter never sent' which makes no sense"). A circulated document in another tier's
# camps needs that tier's chest copy too: (key, tier, chest local ID).
CIRCULATED = {1: 'rules', 2: 'rules', 3: 'rules', 4: 'orders'}
EXTRA_CHESTS = [('rules', 2, 0x9D8), ('rules', 3, 0x9D9)]
# per model: bounds, inventory art, note (NoteOrScroll + paper sounds) or journal (value 24, weight 1); read from
# Enderal's own books on these models
MODELS = {'NoteBloodstained01': ('-8, -5, 0', '8, 5, 0', '01541C:' + S, True),
          'NotePlain07': ('-8, -5, 0', '8, 5, 0', '01541C:' + S, True),
          'NoteTornPaper': ('-8, -11, 0', '8, 11, 0', '01541B:' + S, True),
          'NoteBorder06': ('-8, -5, 0', '8, 5, 0', '01541C:' + S, True),
          'NoteBorder11': ('-8, -5, 0', '8, 5, 0', '01541C:' + S, True),
          'JournalMiner': ('-6, -9, 0', '6, 8, 1', '01542E:' + S, False),
          'TatteredDiary': ('-11, -15, -3', '11, 15, 3', '08ADAF:' + S, False)}
VENDOR_ITEM_BOOK = '0937A2:' + S
BOOK_SOUNDS = ('0C7A54:' + S, '0C7A56:' + S)     # the notes' pick-up / put-down
B = chr(92)


def fk(local):
    return f'{local:06X}:{PLUGIN}'


def q(text):
    return json.dumps(text, ensure_ascii=False)      # a JSON string is a YAML double-quoted scalar


def info_edid(suffix):
    return 'ZNC_Unsent_' + suffix


def cond(kind, value, operator=None, run_on=None, **data):
    out = ['- MutagenObjectType: ConditionFloat']
    if operator:
        out.append('  CompareOperator: ' + operator)
    out += ['  Data:', '    MutagenObjectType: ' + kind]
    if run_on:
        out.append('    RunOnType: ' + run_on)
    out += [f'    {k}: {v}' for k, v in data.items()] + [f'  ComparisonValue: {value}']
    return out


def after(local):
    """GameDaysPassed >= the global (Enderal's own conversations wait this way: ArkBadegast_StartConversation)."""
    return ['- MutagenObjectType: ConditionGlobal', '  CompareOperator: GreaterThanOrEqualTo', '  Data:',
            '    MutagenObjectType: GetGlobalValueConditionData', '    Global: ' + DAYS_PASSED,
            '  ComparisonValue: ' + fk(local)]


def roll(key, members):
    """The percent each line of a kind asks. Every line rolls for itself, so n lines at p give 1 - (1 - p)^n."""
    return max(1, round(100 * (1 - (1 - CHANCE[key] / 100) ** (1 / members))))


def own_files():
    """Every file this module writes (13-build-lore.py removes them before writing again)."""
    out = glob.glob(os.path.join(ROOT, 'Quests', f'* - {ID_QUEST:06X}_{PLUGIN}.yaml'))
    for n in range(len(TOPICS)):
        out += glob.glob(os.path.join(ROOT, 'DialogTopics', f'* - {ID_TOPIC0 + n:06X}_{PLUGIN}'))
    for n in range(len(DOCS)):
        out += glob.glob(os.path.join(ROOT, 'Books', f'* - {ID_BOOK0 + n:06X}_{PLUGIN}.yaml'))
        out += glob.glob(os.path.join(ROOT, 'Containers', f'* - {ID_CHEST0 + n:06X}_{PLUGIN}.yaml'))
    for _, _, local in EXTRA_CHESTS:
        out += glob.glob(os.path.join(ROOT, 'Containers', f'* - {local:06X}_{PLUGIN}.yaml'))
    for local in list(range(ID_QUIET0, ID_QUIET0 + len(GROUPS))) + list(range(ID_SAID0, ID_SAID0 + len(LINES))):
        out += glob.glob(os.path.join(ROOT, 'Globals', f'* - {local:06X}_{PLUGIN}.yaml'))
    return out


def clean():
    for p in own_files():
        if os.path.isdir(p):
            shutil.rmtree(p)
        else:
            os.remove(p)


def dialogue():
    assert ID_TOPIC0 + len(TOPICS) <= ID_QUIET0 and ID_INFO0 + len(LINES) - 1 <= ID_INFO_LAST
    assert ID_QUIET0 + len(GROUPS) <= ID_INFO0 and ID_SAID0 + len(LINES) <= 0x980
    assert sorted(k for g in GROUPS for k in g[1]) == sorted(CHANCE) == sorted(t[0] for t in TOPICS)
    group = {k: (ID_QUIET0 + n, lo, hi) for n, (_, keys, lo, hi) in enumerate(GROUPS) for k in keys}
    for n, (name, _, _, _) in enumerate(GROUPS):
        glob_float('ZNC_UnsentQuiet' + name, ID_QUIET0 + n)
    for local in (ID_FACTION,) + ID_SECONDS + (zen.ID_ZEN, zen.ID_ECHO):
        assert glob.glob(os.path.join(ROOT, '*', f'* - {local:06X}_{PLUGIN}.yaml')), f'{local:06X} not in the plugin'
    write('Quests', 'ZNC_UnsentLore', ID_QUEST, '\n'.join(
        ['FormKey: ' + fk(ID_QUEST), 'EditorID: ZNC_UnsentLore', 'Flags:', '- StartGameEnabled', f'Priority: {PRIORITY}',
         'Type: Misc', 'Name:', '  TargetLanguage: English', "  Value: 'The Unsent'"]))
    topic = {}
    for n, (key, edid, cat, sub, subname) in enumerate(TOPICS):
        local = ID_TOPIC0 + n
        topic[key] = (local, edid)
        tdir = os.path.join(ROOT, 'DialogTopics', f'{edid} - {local:06X}_{PLUGIN}')
        os.makedirs(os.path.join(tdir, 'Responses'), exist_ok=True)
        with open(os.path.join(tdir, 'RecordData.yaml'), 'w', encoding='utf-8', newline='\r\n') as fh:
            fh.write('\n'.join(['FormKey: ' + fk(local), 'EditorID: ' + edid, 'Name:', '  TargetLanguage: English',
                                '  Value: ' + edid, 'Quest: ' + fk(ID_QUEST), 'Category: ' + cat, 'Subtype: ' + sub,
                                'SubtypeName: ' + subname]) + '\n')
    assert RETIRED <= {line[0] for line in LINES}, RETIRED - {line[0] for line in LINES}
    groups = {}
    for suffix, key, *_ in LINES:
        if suffix not in RETIRED:
            groups.setdefault(key, []).append(suffix)
    assert set(groups) == set(topic), set(topic) ^ set(groups)
    prev, rows = {}, []
    for n, (suffix, key, text, direction, extra) in enumerate(LINES):
        if suffix in RETIRED:
            continue                                       # its ID stays taken: n still counts it
        local = ID_INFO0 + n
        tlocal, tedid = topic[key]
        members = groups[key]
        flags = ['Random'] + (['RandomEnd'] if suffix == members[-1] else []) if len(members) > 1 else []
        edid = info_edid(suffix)
        said = ID_SAID0 + n
        quiet, lo, hi = group[key]
        glob_float('ZNC_UnsentSaid' + suffix, said)
        out = ['FormKey: ' + fk(local), 'EditorID: ' + edid] + line_script(said, quiet, lo, hi)
        out += (['Flags:', '  Flags:'] + ['  - ' + f for f in flags]) if flags else ['Flags: {}']
        out += ['PreviousDialog: ' + (fk(prev[key]) if key in prev else 'Null'), 'FavorLevel: None', 'Responses:',
                '- EmotionValue: 50', '  ResponseNumber: 1', '  Unknown2: 0x000000', '  Flags:',
                '  - UseEmotionAnimation', '  Unknown3: 0x000000', '  Text:', '    TargetLanguage: English',
                '    Value: ' + q(text), "  ScriptNotes: ''", "  Edits: ''", 'Conditions:']
        out += cond('GetInFactionConditionData', 1, Faction=fk(ID_FACTION))
        for who in (zen.ID_ZEN, zen.ID_ECHO) + (ID_SECONDS if 'notsecond' in extra else ()):
            out += cond('GetIsIDConditionData', 1, 'NotEqualTo', Object=fk(who))
        if 'player' in extra:
            out += cond('GetIsIDConditionData', 1, run_on='CombatTarget', Object='000007:' + S)
        assert not set(extra) - {'player', 'notsecond'}, extra
        if key == 'idle':
            out += cond('GetDistanceConditionData', IDLE_RANGE, 'LessThan', Target=PLAYER_REF)
        out += after(quiet) + after(said) + cond('GetRandomPercentConditionData', roll(key, len(members)), 'LessThan')
        prev[key] = local
        tdir = os.path.join(ROOT, 'DialogTopics', f'{tedid} - {tlocal:06X}_{PLUGIN}')
        with open(os.path.join(tdir, 'Responses', f'{edid} - {local:06X}_{PLUGIN}.yaml'), 'w', encoding='utf-8',
                  newline='\r\n') as fh:
            fh.write('\n'.join(out) + '\n')
        when = {'idle': 'out of combat, at the camp', 'alert': 'hears or glimpses something',
                'search': 'searching', 'lost': 'loses sight of the enemy', 'hunt': 'hunting a lost enemy',
                'giveup': 'gives up the search', 'fight': 'a fight starts', 'won': 'the fight is over',
                'death': 'dying'}[key] + (' (at the player)' if 'player' in extra else '')
        rows.append((edid, tedid, key, text, direction, when, f'{local:06X}', ' '.join(extra)))
    hush(topic['lost'], prev['lost'])
    sheet(rows)
    return len(rows)


def glob_float(edid, local):
    write('Globals', edid, local, f'MutagenObjectType: GlobalFloat\nFormKey: {fk(local)}\nEditorID: {edid}\nData: 0')


def line_script(said, quiet, lo, hi):
    out = ['VirtualMachineAdapter:', '  Scripts:', '  - Name: ' + LINE_SCRIPT, '    Properties:']
    for name, form in (('Quiet', fk(quiet)), ('Said', fk(said)), ('TimeScale', TIMESCALE)):
        out += ['    - MutagenObjectType: ScriptObjectProperty', '      Name: ' + name, '      Object: ' + form]
    for name, v in (('LineDays', LINE_DAYS), ('QuietMax', hi), ('QuietMin', lo)):
        out += ['    - MutagenObjectType: ScriptFloatProperty', '      Name: ' + name, f'      Data: {v}']
    return out + ['  ScriptFragments:', '    MutagenObjectType: ScriptFragments', '    FileName: ' + LINE_SCRIPT,
                  '    OnBegin:', '      ExtraBindDataVersion: 1', '      ScriptName: ' + LINE_SCRIPT,
                  '      FragmentName: Fragment_0']


def hush(topic, prev):
    """A line that is not said falls through to BanditDialogue. For the nine topics that is silence (its lines ask for
    voice-actor factions the members are not in), but its CombatToLost asks only for VT_Female_Bandit_02: "By the
    Prophet's ass... Fucking coward." One blank answer behind ours, for that voice, keeps it silent."""
    assert HUSHED_VOICE in voice_types()
    tlocal, tedid = topic
    edid = info_edid('LostHush')
    out = ['FormKey: ' + fk(ID_HUSH), 'EditorID: ' + edid, 'Flags: {}', 'PreviousDialog: ' + fk(prev),
           'FavorLevel: None', 'Responses:', '- EmotionValue: 50', '  ResponseNumber: 1', '  Unknown2: 0x000000',
           '  Unknown3: 0x000000', '  Text:', '    TargetLanguage: English', "    Value: ' '", "  ScriptNotes: ''",
           "  Edits: ''", 'Conditions:']
    out += cond('GetInFactionConditionData', 1, Faction=fk(ID_FACTION))
    out += cond('GetIsVoiceTypeConditionData', 1, VoiceTypeOrList=HUSHED_VOICE)
    with open(os.path.join(ROOT, 'DialogTopics', f'{tedid} - {tlocal:06X}_{PLUGIN}', 'Responses',
                           f'{edid} - {ID_HUSH:06X}_{PLUGIN}.yaml'), 'w', encoding='utf-8', newline='\r\n') as fh:
        fh.write('\n'.join(out) + '\n')


def sheet(rows):
    """The recording sheet (one row per take: every line in a male and a female voice) and one recording script per
    voice in dialogue/recording/, in the Pathless Hand's format."""
    voices = voice_types()
    plays = {sex: ', '.join(sorted(e for e, female in voices.values() if female == (sex == 'F'))) for sex, _, _ in VOICES}
    assert all(plays.values()), plays
    os.makedirs(os.path.dirname(SHEET), exist_ok=True)
    with open(SHEET, 'w', encoding='utf-8-sig', newline='') as fh:
        w = csv.writer(fh, quoting=csv.QUOTE_ALL)
        w.writerow(['file', 'line', 'voice', 'voice folders', 'topic', 'kind', 'text', 'direction', 'when', 'info', 'who'])
        for sex, word, _ in VOICES:
            for edid, tedid, key, text, direction, when, info, who in rows:
                w.writerow([f'{edid}_{sex}', edid, word, plays[sex], tedid, key, text, direction, when, info, who])
    os.makedirs(RECORDING, exist_ok=True)
    for sex, word, casting in VOICES:
        out = [f'Unsent ({word}): {len(rows)} lines', 'Voice: ' + casting,
               f'Plays for every {word} member. Installed into the voice folders {plays[sex]}: Enderal\'s names for '
               'the voice types the members take from their face templates, not a faction.',
               'Save each recording as <file>.wav (or .mp3). Say exactly the TEXT line.', '']
        for edid, tedid, key, text, direction, when, info, who in rows:
            out += [f'--- {edid}_{sex}   [Unsent / {key}]', '    when: ' + when, '    direction: ' + direction,
                    '    TEXT: ' + text, '']
        with open(os.path.join(RECORDING, f'Unsent_{word}.txt'), 'w', encoding='utf-8-sig', newline='\r\n') as fh:
            fh.write('\n'.join(out))


def book(n, doc):
    key, suffix, name, tier, model, journal, text = doc
    lo, hi, art, note = MODELS[model]
    assert note != journal, (key, model)
    lines = ['FormKey: ' + fk(ID_BOOK0 + n), 'EditorID: ZNC_Lore' + suffix, 'ObjectBounds:', '  First: ' + lo,
             '  Second: ' + hi] + name_block(name).rstrip('\n').split('\n') + [
             'Model:', f'  File: Clutter{B}Books{B}{model}.nif', '  Data: 0x020000000000000000000000',
             'BookText:', '  TargetLanguage: English', '  Value: ' + q(HAND + text)]
    if note:
        lines += ['PickUpSound: ' + BOOK_SOUNDS[0], 'PutDownSound: ' + BOOK_SOUNDS[1]]
    lines += ['Keywords:', '- ' + VENDOR_ITEM_BOOK]
    if note:
        lines += ['Type: NoteOrScroll']
    lines += ['Teaches:', '  MutagenObjectType: BookTeachesNothing']
    if journal:
        lines += ['Value: 24', 'Weight: 1']
    lines += ['InventoryArt: ' + art]
    return write('Books', 'ZNC_Lore' + suffix, ID_BOOK0 + n, '\n'.join(lines))


def chest(local, tier, suffix, book_fk):
    """A verbatim copy of the tier's camp chest (Enderal 2.1's record: no list plugin overrides the four) with the
    document added."""
    src = winning(roster.CHEST[tier], 'Containers', BASE21 + [EGO])
    assert src and os.sep + 'base-2.1.4.4' + os.sep in src, (roster.CHEST[tier], src)
    t = read(src)
    edid = 'ZNC_LoreChest' + suffix
    t = re.sub(r'^FormKey: .*$', 'FormKey: ' + fk(local), t, count=1, flags=re.M)
    t = re.sub(r'^EditorID: .*$', 'EditorID: ' + edid, t, count=1, flags=re.M)
    t = re.sub(r'^Version2: .*\n', '', t, count=1, flags=re.M)
    t = t.replace(top_block(t, 'Name'), name_block('Chest'), 1)
    items = top_block(t, 'Items')
    assert items.count('- Item:') == 1, items
    t = t.replace(items, items + f'- Item:\n    Item: {book_fk}\n    Count: 1\n', 1)
    return write('Containers', edid, local, t)


def build():
    """Write every lore record (13-build-lore.py; 01-build-records.py after Zen). Returns {(doc key, tier): chest
    FormKey}."""
    clean()
    n_lines = dialogue()
    chests, books = {}, {}
    for n, doc in enumerate(DOCS):
        books[doc[0]] = book(n, doc)
        chests[(doc[0], doc[3])] = chest(ID_CHEST0 + n, doc[3], doc[1], books[doc[0]])
    for key, tier, local in EXTRA_CHESTS:
        assert ID_CHEST0 + len(DOCS) <= local <= ID_CHEST0 + 0xF, hex(local)
        suffix = [d[1] for d in DOCS if d[0] == key][0]
        chests[(key, tier)] = chest(local, tier, f'{suffix}T{tier}', books[key])
    print(f'lore: {len(TOPICS)} topics, {n_lines} lines, {len(DOCS)} documents and {len(chests)} chests -> {SHEET}')
    return chests


def doc_chest(doc_key, tier):
    for n, d in enumerate(DOCS):
        if d[0] == doc_key and d[3] == tier:
            return fk(ID_CHEST0 + n)
    hits = [local for key, t, local in EXTRA_CHESTS if key == doc_key and t == tier]
    assert len(hits) == 1, (doc_key, tier)
    return fk(hits[0])


def assign_chests(plan):
    """Give each camp's chest the copy holding its document (02-plan-camps.py at the end of a new plan;
    13-build-lore.py on a built plan): a tier's personal documents once each, spread over its camps in cell order,
    its CIRCULATED document in every other camp. Returns {camp center: (doc key, tier)}."""
    out = {}
    for tier in sorted({s['tier'] for s in plan}):
        spread = CIRCULATED[tier]
        personal = [d[0] for d in DOCS if d[3] == tier and d[0] != spread]
        camps = sorted((s for s in plan if s['tier'] == tier),
                       key=lambda s: (s['cell'][0], s['cell'][1], s['center'][0], s['center'][1]))
        assert len(camps) >= len(personal), (tier, len(camps), personal)
        at = {(2 * j + 1) * len(camps) // (2 * len(personal)): key for j, key in enumerate(personal)}
        assert len(at) == len(personal), (tier, at)
        for i, s in enumerate(camps):
            key = at.get(i, spread)
            k = [p[0] for p in s['props']].index('chest')
            s['props'][k][1] = doc_chest(key, tier)
            out[tuple(s['center'])] = (key, tier)
    return out


def voice_types():
    """{voice type FormKey: (EditorID, female)} of every Unsent member (Zen and his Echoes have their own): the
    voice of the Traits template, which the members take."""
    chain = BASE21 + [EGO]
    edids = {}
    for root in BASE21:
        for f in glob.glob(os.path.join(root, 'VoiceTypes', '*.yaml')):
            m = re.match(r'^(.+) - ([0-9A-F]{6})_(.+)\.yaml$', os.path.basename(f))
            edids[f'{m.group(2)}:{m.group(3)}'] = m.group(1)

    def resolve(t):
        flags = re.search(r'^  TemplateFlags:\n((?:  - .*\n)+)', t, re.M)
        tm = re.search(r'^Template: (\S+)', t, re.M)
        if flags and '- Traits' in flags.group(1) and tm:
            f = winning(tm.group(1), 'Npcs', chain)
            assert f, ('Traits template not an NPC', tm.group(1))
            return resolve(read(f))
        v = re.search(r'^Voice: (\S+)', t, re.M)
        fl = re.search(r'^  Flags:\n((?:  - .*\n)+)', t, re.M)
        return v.group(1), bool(fl and '- Female' in fl.group(1))

    out = {}
    for f in glob.glob(os.path.join(ROOT, 'Npcs', '*.yaml')):
        t = read(f)
        if fk(ID_FACTION) not in t or os.path.basename(f).startswith(('ZNC_Zen ', 'ZNC_ZenEcho ')):
            continue
        v, female = resolve(t)
        assert v in edids, ('voice type not in Enderal', v, f)
        assert out.get(v, (None, female))[1] == female, ('one voice type, both sexes', v)
        out[v] = (edids[v], female)
    return out
