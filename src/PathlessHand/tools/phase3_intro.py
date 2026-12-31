"""The Pathless Hand, phase 3: the intro (PH01_Intro, "A Nervous Patron") and the trial job (PH02_Trial, "One Last
Contract"). Called by 01-build-hideout.py after the hideout (it owns the plugin folder and its helpers: `g`).

PH01: Ostric Dal'Penn waits at a corner table in The Fat Leoran (Nobles Quarter) and calls out once. Hire him
(topic) -> he follows the player as a teammate (alias package), barks on the way; in the Undercity's Old Marketplace a
thug and two more wait (scene), Ostric's mask slips; past Brakk in the archway and down the steps -> The Honest Penny (Ostric
moved in by script: that door has no navmesh link; the gates open for the appointment); Brakk at the door (scene),
then the booth (scene: Bram, Ostric, Halfcrown); Halfcrown's offer (topics). "I'll do it." -> PH02.
PH02: the sealed casket is put in Gabor Gaboff's top-floor chest (Gaboff's Premium Wares, Nobles Quarter; Adept lock);
Benno briefs; "I have the casket." (seen / unseen by Ark's crime gold) -> Ostric comes to the booth (scene), asks if
the player looked (topics), farewell (scene) -> fee, membership, the guild's penny; Ostric walks out and is gone.
"""
import csv
import math
import os
import re

SK = ':Skyrim.esm'
FS = ':Enderal - Forgotten Stories.esm'

ID = dict(Ostric=0x980, ThugFaction=0x981, Thug=0x982, Thug2=0x98E, Thug3=0x98F,Casket=0x983, Token=0x984, Appointment=0x985,
          TrialSeen=0x986, Intro=0x987, Trial=0x988,
          PkgFollow=0x989, PkgSitBooth1=0x98A, PkgSitBar=0x98B, PkgSitBooth2=0x98C, PkgLeave=0x98D,
          SceneAmbush=0x990, SceneDoor=0x991, SceneBooth=0x992, SceneReturn=0x993, SceneFarewell=0x994,
          OstricRef=0x998, GuestChair=0x999, SceneBram=0x995, PkgToBram=0x996, TableCandle=0x99A, TableLight=0x99B,
          SceneBoothSeated=0x997, PkgStandBooth=0x99C, Bard=0x99D, DancerA=0x99E, DancerB=0x99F)
DIALOG = (0xA00, 0xB00)

PLAYER_NPC = '000007' + SK
GOLD = '00000F' + SK
ARK_CRIME = '08D90C' + SK                  # A_CrimeFaction
PLAYER_FACTION = '000DB1' + SK
OSTRIC_TEMPLATE = '0A1A26' + SK            # _00E_CapitalCityCitizen02 (Breton, VT_Male_Nobleman01): placeholder face
# curator 2026-11-21: Ostric with grey hair. A Traits template lends the face AND its baked head mesh, whose hair colour
# is fixed in the mesh, so Ostric owns the citizen's face data instead (no template) with this colour, and
# tools/04-ostric-face.py ships the citizen's winning head mesh (Enderal NPC Overhaul's) recoloured as his facegen
OSTRIC_HAIR = '0A0438' + SK               # HairColor13BrightGrey
# and a fuller moustache over his short beard (curator: "Bigger, keep beard"): HumanBeard33 -> HumanBeard34 (Medium07 +
# Short10 as its extra part); tools/04 fits Medium07 into his head mesh
OSTRIC_PARTS = {'01750B' + SK: '0CDCBE' + SK}
THUG_TEMPLATE = '014F7A' + SK              # _05E_Bandit02_Aggressive (melee)
# the gang's other two (2026-11-21, curator: his "Get him! The pretty one too!" calls to more than him); each base bandit
# has its own fixed face, so other templates, not copies of the leader's
THUG2_TEMPLATE = '04C407' + SK             # _05E_Bandit08_Aggressive (melee, Imperial man)
THUG3_TEMPLATE = '014F82' + SK             # _05E_Bandit05_Range0800 (melee, Breton woman)
PKG_LOITER = '09361E' + SK                 # _DefaultSandboxEditorLocation256: they wait at their spot, not across the market
# the Penny's show (ninth round, curator: "a Bard playing in the Honest Penny and some dancing girls"): Enderal's own
# tavern entertainers as Traits templates, each on the one package Enderal's dancers run, "use the idle marker my
# placed ref links to" (the markers, the music and the placing: 01-build-hideout PENNY_SHOW)
BARD_TEMPLATE = '147DE0' + SK              # _00E_Undercity0TavernBarde02: one of the False Dog's own bards
DANCER_TEMPLATES = ('137873' + SK,         # _00E_Undercity0Dancer01: the False Dog's own dancer
                    '037A55' + SK)         # _00E_CapitalCity_StrangerArea_Gispy_Dancer: Ark's gypsy dancer
PKG_USE_MARKER = '0590F8' + SK             # _DefaultUseIdleMarkerLinkedRefSkipFallout (Enderal's tavern dancers')
OSTRIC_SWORD = '02EE3E' + SK               # _01E_07_DunevilleSteelSword
PKG_SIT_LINKED = '0DD723' + SK                 # Skyrim's; the cast uses its calm copy PH_CastSit
PKG_SANDBOX = '01B217' + SK               # _DefaultSandboxEditorLocation512 (the thug's template's own)             # _DefaultSitLinkedRef: Ostric's own package (his Fat Leoran chair)
SIT_SRC = '_DefaultSitLinkedRef - 0DD723_Skyrim.esm.yaml'
FOLLOW_SRC = 'A2_EldritchBlood_FollowPackage - 0EEF92_Skyrim.esm.yaml'
# Ark's plain Travel package (template Travel 016FAA). Until the ninth round this was A2_Starlingdummy_MoveToSpider,
# whose copies carried its Weapon Drawn flag and its script fragment (SureAI's spider-dummy code, run on package end)
TRAVEL_SRC = 'Ark_CityGuardTemple_Travel - 0CAF91_Skyrim.esm.yaml'

FAT_LEORAN = 'CapitalCityBar01'            # 009906, Nobles Quarter
FAT_LEORAN_FK = '009906' + SK
OSTRIC_CHAIR = '00CE5B' + SK               # NobleChair02Front at the far-west corner table (no quest uses it)
# A seat for the player across his table: his "Sit, if you must" had no chair to offer (curator 2026-11-21). The
# table's north side (two place settings laid there, the spot on SureAI's navmesh), the same chair facing the table:
# its sit marker faces local +Y (heading 0; Skyrim 3D Furniture's mesh), so rotation = direction to the table centre
# (NobleTableSquare01 at -1124.4, -943.7). Ostric's own chair is turned 65 degrees off the table, so it is not mirrored.
GUEST_CHAIR = ('0C2A01' + SK, (-1116.2, -857.6, 0.99), math.atan2(-1124.4 - -1116.2, -943.7 - -857.6) % (2 * math.pi))
OSTRIC_AT = (-1090.0, -1000.0, 1.0)
# A candle on his table, the corner of the table farthest from its plates and cutlery (curator 2026-11-21: "a little
# dark"). NobleTableSquare01 at z -1.0, scale 0.9, bounds z 0..63: top 55.7; the lantern's bounds start at z -1.
# The light is the booth's (_00E_CandleWarmFlickerNS), the same 107 units above the candle.
TABLE_CANDLE = ('02D847' + SK, (-1095.0, -972.0, 56.7))     # CandleLanternwithCandle01
TABLE_LIGHT = ('07B8C5' + SK, (-1095.0, -972.0, 163.7))     # _00E_CandleWarmFlickerNS
GABOFF = 'CapitalCityGaborsWarenhaus'      # 09710B, Gaboff's Premium Wares (Nobles Quarter)
GABOFF_FK = '09710B' + SK
CASKET_CHEST = '09878F' + SK               # 03E_ChestSmall02Gold, Adept lock, top floor (z 512)
MAIN_CAVERN = '0813CB' + SK                # Undercity, Main Cavern (the first Undercity cell)
CASKET_MODEL = r'Clutter\Common\StrongBox01.nif'      # Enderal's jewel box container model (_03E_SchatulleSchmuck)
TOKEN_MODEL = r'Clutter\Coin01.nif'                   # Enderal's penny
# VendorNoSale, as SureAI's own quest items carry it: no merchant takes the casket, the heirlooms or the evidence
NO_SALE = ['Keywords:', f'- 0FF9FB{SK}']

INTRO_STAGES = [  # (index, log entry or None, flags)
    (0, None, ['StartUpStage']),
    (20, "Mysir Ostric Dal'Penn, a jumpy Sublime in The Fat Leoran, has hired me to walk him down to the "
         "Undercity's Old Marketplace. It lies beyond the Town Hall Square, whose door is near The False Dog. Fifty now, "
         "fifty when we arrive.", []),
    (22, 'A thug stepped out of the dark in the Old Marketplace. Ostric said something I was not meant to hear.', []),
    (25, 'Ostric wants to go through the archway in the Old Marketplace, to the door at the bottom of the steps.', []),
    (30, "Behind the door: a bar called The Honest Penny, and a doorman who knows Ostric by name.", []),
    (33, None, []),                                   # Ostric stops to speak to Bram, then goes on to the booth
    (35, 'Ostric has business in the booth at the back of the bar.', []),
    (36, None, []),                                   # "Sit, both of you": they wait for the player to sit
    (40, "The woman in the booth, Halfcrown, runs the Pathless Hand. Ostric wants one last contract from them: a sealed "
         "casket, carried by someone with no ties. Me.", []),
    (50, "I took the job. If I do it clean, there is a seat for me at the Pathless Hand's table.", ['CompleteQuest']),
]
INTRO_OBJECTIVES = [  # (index, text, target alias id)
    (20, "Escort Ostric Dal'Penn to the Undercity's Old Marketplace", 2),
    (25, 'Take Ostric to the door below the archway', 2),
    (35, 'Follow Ostric to the booth at the back of The Honest Penny', 5),
    (36, "Take a seat at Halfcrown's table", 5),
    (40, "Hear Halfcrown's offer", 5),
]
TRIAL_STAGES = [
    (10, "Halfcrown wants Ostric's sealed casket brought out of Gaboff's Premium Wares in the Nobles Quarter. Unopened, "
         "and unseen. Benno knows the house.", []),
    (20, 'I have the casket. It is to go to Halfcrown sealed.', []),
    (30, None, []), (32, None, []), (35, None, []), (40, None, []),
    (50, "Ostric has his casket and has settled his accounts with the Pathless Hand. I am one of them now.",
     ['CompleteQuest']),
    (100, None, []),
]
TRIAL_OBJECTIVES = [
    (10, "Steal the sealed casket from Gaboff's Premium Wares", 2),
    (20, 'Bring the casket to Halfcrown, unopened', 3),
]

# line sheet rows (file id without the _N response suffix) -> how they are used
FAT_HELLOS = ['PH01_OST_002', 'PH01_OST_003']
PENNY_HELLOS = ['PH01_OST_060', 'PH01_OST_061']
OSTRIC_TOPICS = ['PH01_OST_004', 'PH01_OST_005', 'PH01_OST_006', 'PH01_OST_007', 'PH01_OST_008', 'PH01_OST_009',
                 'PH01_OST_010', 'PH01_OST_011']
HIRE = 'PH01_OST_010'
# (opener, follow-ups its pitch offers, {follow-up: what it opens in turn}, decisions that end the list)
OSTRIC_FLOW = ('PH01_OST_004',
               ['PH01_OST_005', 'PH01_OST_006', 'PH01_OST_008', 'PH01_OST_009', 'PH01_OST_010', 'PH01_OST_011'],
               {'PH01_OST_006': ['PH01_OST_007']},
               ['PH01_OST_010', 'PH01_OST_011'])
BARKS = {'Greet': ['PH01_OST_001'], 'Leave': ['PH01_OST_020'],
         'Streets': ['PH01_OST_021', 'PH01_OST_022', 'PH01_OST_023'], 'Gate': ['PH01_OST_024'],
         'Enter': ['PH01_OST_025'], 'Wander': ['PH01_OST_026', 'PH01_OST_027'], 'Knock': ['PH01_OST_040'],
         'AfterFight': ['PH01_OST_032'], 'OstricKill': ['PH01_OST_033'], 'Wait': ['PH01_OST_050']}
# alias ids: PH01 0 Ostric, 1 Player, 2 MarketDoor, 3 Brakk, 4 Bram, 5 Halfcrown, 6 Thug
#            (2 is the Penny's entrance: PH_IntroQuest puts the new door in it on saves made before it moved)
#            PH02 0 Ostric, 1 Player, 2 CasketChest, 3 Halfcrown, 4 Benno
INTRO_ALIAS = {'Ostric': 0, 'Brakk': 3, 'Bram': 4, 'Halfcrown': 5, 'Thug': 6}
TRIAL_ALIAS = {'Ostric': 0, 'Halfcrown': 3, 'Benno': 4}
SCENES = {
    'Ambush': ('Intro', ['PH01_THG_001', 'PH01_OST_030', 'PH01_OST_031', 'PH01_THG_002']),
    'Door': ('Intro', ['PH01_BRK_001', 'PH01_OST_041', 'PH01_BRK_002', 'PH01_BRK_003', 'PH01_OST_042',
                       'PH01_BRK_004']),
    'Booth': ('Intro', ['PH01_BRM_001', 'PH01_OST_043', 'PH01_BRM_002', 'PH01_HAL_001', 'PH01_OST_044', 'PH01_HAL_002',
                        'PH01_BRM_003', 'PH01_OST_045', 'PH01_HAL_003', 'PH01_OST_046', 'PH01_HAL_004', 'PH01_OST_047',
                        'PH01_HAL_005', 'PH01_OST_048', 'PH01_HAL_006', 'PH01_OST_049', 'PH01_HAL_007']),
    'Return': ('Trial', ['PH02_OST_001', 'PH02_OST_002']),
    'Farewell': ('Trial', ['PH02_OST_005', 'PH02_HAL_003', 'PH02_OST_006', 'PH02_HAL_004', 'PH02_HAL_005']),
}
# who each scene line is said to (the speaker turns to them: FaceTarget + head track), from the line's text and
# direction; lines not listed face the previous other speaker (curator 2026-11-21: NPCs did not face the person
# they talked to; every scene action had HeadtrackActorID -1 and no FaceTarget, unlike SureAI's)
SCENE_PLAYER = 1      # the Player alias in PH01_Intro and PH02_Trial
# A scene record per part: Ostric speaks to Bram where Bram stands, then walks to the booth for Halfcrown's lines
# (curator 2026-11-21: in one booth scene he walked past Bram into his seat while their lines played). The topics keep
# their one-list EditorIDs (PH1Booth01..17), which the installed voice files are named after.
# Ninth round: the booth part splits again after Halfcrown's "Sit, both of you" and Bram's "Mm.": the business
# (BoothSeated) waits for the player to sit (curator)
SCENE_PARTS = {'Booth': [('Bram', 0, 3), ('Booth', 3, 7), ('BoothSeated', 7, None)]}
LOOK_AT = {'PH01_THG_001': 'Ostric', 'PH01_OST_031': 'Player', 'PH01_THG_002': 'Player',
           'PH01_BRK_003': 'Player', 'PH01_BRK_004': 'Player',
           'PH01_HAL_002': 'Ostric', 'PH01_BRM_003': 'Halfcrown', 'PH01_OST_049': 'Player', 'PH01_HAL_007': 'Player',
           'PH02_OST_001': 'Player', 'PH02_OST_002': 'Player', 'PH02_HAL_004': 'Player', 'PH02_HAL_005': 'Player'}
HALF_OFFER = ['PH01_HAL_010', 'PH01_HAL_011', 'PH01_HAL_012', 'PH01_HAL_013']
ACCEPT = 'PH01_HAL_012'
BENNO_BRIEF = [('PH02_BEN_001', 20), ('PH02_BEN_002', 20), ('PH02_BEN_003', 30)]   # (row, offered while stage <)
TRIAL_RETURN = [('PH02_HAL_001', 0), ('PH02_HAL_002', 1)]                          # (row, PH_TrialSeen)
OSTRIC_ANSWER = [('PH02_OST_003', 2), ('PH02_OST_004', 3)]                         # (row, PH_TIF_Trial action)
DIALOGUE_QUEST = {'Intro': 'PH01_Intro', 'Trial': 'PH02_Trial'}
OPS = {'==': None, '!=': 'NotEqualTo', '>': 'GreaterThan', '>=': 'GreaterThanOrEqualTo', '<': 'LessThan',
       '<=': 'LessThanOrEqualTo'}


def english_name(header):
    """A copied cell header's localized Name reduced to its English string (this plugin is not localized)."""
    m = re.search(r'^Name:\n  TargetLanguage: English\n  Values:\n((?:  - .*\n|    .*\n)+)', header, re.M)
    if not m:
        return header
    eng = re.search(r'  - Language: English\n    String: (.*)\n', m.group(1))
    assert eng, 'no English cell name'
    return header.replace(m.group(0), 'Name:\n  TargetLanguage: English\n  Value: ' + eng.group(1) + '\n', 1)


class Phase3:
    def __init__(self, g, refs, npc_refs):
        self.g, self.refs, self.npc_refs = g, refs, npc_refs
        self.fk = g.fk
        self.ids = g.Ids(*DIALOG)
        self.rows = {}
        for r in csv.DictReader(open(g.LINES, encoding='utf-8-sig')):
            key = r['file'].rsplit('_', 1)[0]
            self.rows.setdefault(key, []).append(r)
        self.topics = {}          # row key -> topic FormKey
        self.topic_fk = {}        # player topic EditorID -> FormKey (link targets)
        self.topic_infos = {}     # player topic EditorID -> its response files (rel. to ESP), for LinkTo
        self.manifest = []

    def F(self, name):
        return self.fk(ID[name])

    def npc_fk(self, who):
        return {'Ostric': self.F('Ostric'), 'Thug': self.F('Thug')}.get(who) or self.fk(self.g.NPC_IDS[who])

    # ---------------------------------------------------------------- conditions
    def cond(self, data_lines, value, op='=='):
        out = ['- MutagenObjectType: ConditionFloat']
        if OPS[op]:
            out.append(f'  CompareOperator: {OPS[op]}')
        return out + ['  Data:'] + ['    ' + ln for ln in data_lines] + [f'  ComparisonValue: {value}']

    def is_npc(self, who):
        """The speaker: its placed reference (GetIsReference), or the thug's alias (he is spawned); see
        01-build-hideout.cond_is for why not GetIsID (no real reason: either works)."""
        ref = self.F('OstricRef') if who == 'Ostric' else self.npc_refs.get(who)
        if ref:
            return self.cond(['MutagenObjectType: GetIsReferenceConditionData', f'Target: {ref}'], 1)
        assert who == 'Thug', who
        return self.cond(['MutagenObjectType: GetIsAliasRefConditionData', f'ReferenceAliasIndex: {INTRO_ALIAS["Thug"]}'], 1)

    def stage(self, quest, op, value):
        return self.cond(['MutagenObjectType: GetStageConditionData', f'Quest: {self.F(quest)}'], value, op)

    def glob(self, local, value):
        return self.cond(['MutagenObjectType: GetGlobalValueConditionData', f'Global: {self.fk(local)}'], value)

    def has_casket(self):
        return self.cond(['MutagenObjectType: GetItemCountConditionData', 'RunOnType: Reference',
                          f'Reference: {self.g.PLAYER_REF}', f'ItemOrList: {self.F("Casket")}'], 1, '>=')

    # ---------------------------------------------------------------- dialogue
    def info(self, local, edid, texts, conds, flags=(), fragment=None, action=None, quest_label=None):
        out = [f'FormKey: {self.fk(local)}', f'EditorID: {edid}']
        if fragment:
            out += ['VirtualMachineAdapter:', '  Scripts:', f'  - Name: {fragment}', '    Properties:',
                    '    - MutagenObjectType: ScriptIntProperty', '      Name: Step', f'      Data: {action}',
                    '  ScriptFragments:', '    MutagenObjectType: ScriptFragments', f'    FileName: {fragment}',
                    '    OnEnd:', '      ExtraBindDataVersion: 1', f'      ScriptName: {fragment}',
                    '      FragmentName: Fragment_0']
        out += (['Flags:', '  Flags:'] + [f'  - {f}' for f in flags]) if flags else ['Flags: {}']
        out += ['PreviousDialog: Null', 'FavorLevel: None', 'Responses:']
        for n, text in enumerate(texts, 1):
            out += ['- EmotionValue: 50', f'  ResponseNumber: {n}', '  Unknown2: 0x000000', '  Flags:',
                    '  - UseEmotionAnimation', '  Unknown3: 0x000000', '  Text:', '    TargetLanguage: English',
                    f'    Value: {self.g.quoted(text)}', "  ScriptNotes: ''", "  Edits: ''"]
        out += ['Conditions:'] + conds
        return '\n'.join(out)

    def row(self, key):
        rows = self.rows[key]
        return rows[0], [r['text'] for r in rows], [r['file'] for r in rows]

    def note(self, files, texts, quest, topic_edid, info_local, npc):
        for n, (f, t) in enumerate(zip(files, texts), 1):
            self.manifest.append({'file': f, 'npc': npc, 'quest': DIALOGUE_QUEST[quest], 'topic': topic_edid,
                                  'info': '%08X' % info_local, 'response': n, 'text': t})

    def scene_topic(self, quest, key, edid):
        """A Scene-category topic with one INFO (used by scenes and by Say barks)."""
        r, texts, files = self.row(key)
        local, ilocal = self.ids.take(), self.ids.take()
        tdir = f'DialogTopics/{self.g.fname(edid, self.fk(local))}'
        self.g.write(f'{tdir}/RecordData.yaml', '\n'.join([
            f'FormKey: {self.fk(local)}', f'EditorID: {edid}', f'Quest: {self.F(quest)}', 'Category: Scene',
            'Subtype: Scene', 'SubtypeName: SCEN']))
        self.g.write(f'{tdir}/Responses/{self.g.fname(edid + "I", self.fk(ilocal))}.yaml',
                     self.info(ilocal, edid + 'I', texts, self.is_npc(r['npc'])))
        self.note(files, texts, quest, edid, ilocal, r['npc'])
        self.topics[key] = self.fk(local)
        return self.fk(local)

    def misc_topic(self, quest, edid, subtype, subname, entries):
        """Hello/Goodbye: entries = [(row key, extra conditions)], one random group."""
        local = self.ids.take()
        tdir = f'DialogTopics/{self.g.fname(edid, self.fk(local))}'
        self.g.write(f'{tdir}/RecordData.yaml', '\n'.join([
            f'FormKey: {self.fk(local)}', f'EditorID: {edid}', self.g.name_block(edid).rstrip('\n'),
            f'Quest: {self.F(quest)}', 'Category: Misc', f'Subtype: {subtype}', f'SubtypeName: {subname}']))
        for i, (key, extra) in enumerate(entries):
            r, texts, files = self.row(key)
            ilocal = self.ids.take()
            flags = ['Random'] + (['RandomEnd'] if i == len(entries) - 1 else [])
            iedid = f'{edid}I{i + 1}'
            self.g.write(f'{tdir}/Responses/{self.g.fname(iedid, self.fk(ilocal))}.yaml',
                         self.info(ilocal, iedid, texts, self.is_npc(r['npc']) + extra, flags))
            self.note(files, texts, quest, edid, ilocal, r['npc'])

    def player_topic(self, quest, edid, prompt, variants, top=True):
        """A player topic: variants = [(row key, extra conditions, fragment, action)]. top=False: a follow-up, offered
        only through another response's LinkTo (its branch without TopLevel, Enderal's own shape: BardDialogue_Request
        149585 links its song topics, each in a non-top-level branch). Every topic keeps its IDs either way."""
        branch, local = self.ids.take(), self.ids.take()
        self.g.write(f'DialogBranches/{self.g.fname(edid + "B", self.fk(branch))}.yaml', '\n'.join([
            f'FormKey: {self.fk(branch)}', f'EditorID: {edid}B', f'Quest: {self.F(quest)}', 'Category: Player']
            + (['Flags:', '- TopLevel'] if top else ['Flags: []']) + [f'StartingTopic: {self.fk(local)}']))
        self.topic_fk[edid] = self.fk(local)
        self.topic_infos[edid] = []
        tdir = f'DialogTopics/{self.g.fname(edid, self.fk(local))}'
        self.g.write(f'{tdir}/RecordData.yaml', '\n'.join([
            f'FormKey: {self.fk(local)}', f'EditorID: {edid}', self.g.name_block(prompt).rstrip('\n'),
            f'Branch: {self.fk(branch)}', f'Quest: {self.F(quest)}', 'SubtypeName: CUST']))
        for i, (key, extra, fragment, action) in enumerate(variants):
            r, texts, files = self.row(key)
            ilocal = self.ids.take()
            iedid = f'{edid}I{i + 1}'
            path = f'{tdir}/Responses/{self.g.fname(iedid, self.fk(ilocal))}.yaml'
            self.g.write(path, self.info(ilocal, iedid, texts, self.is_npc(r['npc']) + extra, (), fragment, action))
            self.topic_infos[edid].append(path)
            self.note(files, texts, quest, edid, ilocal, r['npc'])

    def link(self, parent, children):
        """Every response of `parent` offers `children` next (INFO LinkTo, written after FavorLevel as Enderal's)."""
        assert self.topic_infos[parent] and all(c in self.topic_fk for c in children), (parent, children)
        block = 'LinkTo:\n' + ''.join(f'- {self.topic_fk[c]}\n' for c in children)
        for path in self.topic_infos[parent]:
            full = os.path.join(self.g.ESP, path)
            s = self.g.read(full)
            assert 'LinkTo:' not in s and s.count('FavorLevel: None\n') == 1, path
            self.g.write(path, s.replace('FavorLevel: None\n', 'FavorLevel: None\n' + block, 1))

    def flow(self, opener, children, nested=None, exits=()):
        """`opener` (top-level) offers `children`; each child offers its siblings (and `nested` extras), so the
        player can go on asking; `exits` (a decision) end the list."""
        self.link(opener, children)
        for c in children:
            if c in exits:
                continue
            self.link(c, list((nested or {}).get(c, [])) + [s for s in children if s != c])

    def dialogue(self):
        lt20 = self.stage('Intro', '<', 20)
        self.misc_topic('Intro', 'PH1Hello', 'Hello', 'HELO',
                        [(k, lt20) for k in FAT_HELLOS]
                        + [(k, self.stage('Intro', '>=', 50) + self.stage('Trial', '<', 30)) for k in PENNY_HELLOS])
        # curator 2026-11-21: "you should need to ask what he wants" - only "What do you want?" is top level; his
        # pitch opens the rest (OSTRIC_FLOW), "Who are you?" opens the armor question
        for n, key in enumerate(OSTRIC_TOPICS, 1):
            r = self.rows[key][0]
            frag = ('PH_TIF_Intro', 1) if key == HIRE else (None, None)
            self.player_topic('Intro', f'PH1Ost{n:02d}', r['prompt'], [(key, lt20, frag[0], frag[1])],
                              top=(key == OSTRIC_FLOW[0]))
        ed = {key: f'PH1Ost{n:02d}' for n, key in enumerate(OSTRIC_TOPICS, 1)}
        opener, children, nested, exits = OSTRIC_FLOW
        self.flow(ed[opener], [ed[k] for k in children], {ed[a]: [ed[b] for b in bs] for a, bs in nested.items()},
                  [ed[k] for k in exits])
        for a, bs in nested.items():
            for b in bs:
                self.link(ed[b], [ed[k] for k in children if k != b])
        for n, key in enumerate(HALF_OFFER, 1):
            r = self.rows[key][0]
            frag = ('PH_TIF_Intro', 2) if key == ACCEPT else (None, None)
            self.player_topic('Intro', f'PH1Hal{n:02d}', r['prompt'], [(key, self.stage('Intro', '==', 40), *frag)])
        for name, keys in BARKS.items():
            for i, key in enumerate(keys):
                self.scene_topic('Intro', key, f'PH1Bark{name}{i + 1 if len(keys) > 1 else ""}')
        for n, (key, below) in enumerate(BENNO_BRIEF, 1):
            r = self.rows[key][0]
            self.player_topic('Trial', f'PH2Ben{n:02d}', r['prompt'],
                              [(key, self.stage('Trial', '>=', 10) + self.stage('Trial', '<', below), None, None)],
                              top=(n == 1))
        self.flow('PH2Ben01', [f'PH2Ben{n:02d}' for n in range(2, len(BENNO_BRIEF) + 1)])   # the brief opens the rest
        r = self.rows[TRIAL_RETURN[0][0]][0]
        self.player_topic('Trial', 'PH2HalCasket', r['prompt'],
                          [(key, self.stage('Trial', '==', 20) + self.has_casket() + self.glob(ID['TrialSeen'], seen),
                            'PH_TIF_Trial', 1) for key, seen in TRIAL_RETURN])
        for n, (key, action) in enumerate(OSTRIC_ANSWER, 1):
            r = self.rows[key][0]
            self.player_topic('Trial', f'PH2Ost{n:02d}', r['prompt'],
                              [(key, self.stage('Trial', '==', 35), 'PH_TIF_Trial', action)])
        for name, (quest, keys) in SCENES.items():
            for i, key in enumerate(keys):
                self.scene_topic(quest, key, f'PH{"1" if quest == "Intro" else "2"}{name}{i + 1:02d}')

    # ---------------------------------------------------------------- scenes
    def scenes(self):
        for whole, (quest, all_keys) in SCENES.items():
            for name, a, b in SCENE_PARTS.get(whole, [(whole, 0, None)]):
                self.scene(name, quest, all_keys[a:b])

    def scene(self, name, quest, keys):
        alias = INTRO_ALIAS if quest == 'Intro' else TRIAL_ALIAS
        lines = [(alias[self.rows[k][0]['npc']], self.topics[k]) for k in keys]
        looks = []
        for i, (k, (a, _)) in enumerate(zip(keys, lines)):
            who = LOOK_AT.get(k)
            if who:
                looks.append(SCENE_PLAYER if who == 'Player' else alias[who])
                continue
            others = [b for b, _ in reversed(lines[:i]) if b != a] or [b for b, _ in lines[i + 1:] if b != a]
            assert others, (name, k)
            looks.append(others[0])
        actors = sorted(set(a for a, _ in lines) | set(looks))
        local = ID['Scene' + name]
        edid = f'PH{"01" if quest == "Intro" else "02"}_{name}Scene'
        out = [f'FormKey: {self.fk(local)}', f'EditorID: {edid}', 'Flags: []', 'Phases:']
        for _ in lines:
            out += ["- Name: ''", '  Unused2: {}', '  EditorWidth: 200']
        out += ['Actors:']
        for a in actors:
            out += [f'- ID: {a}', '  Flags: []', '  BehaviorFlags: []']
        out += ['Actions:']
        for i, ((a, t), look) in enumerate(zip(lines, looks)):
            out += ["- Name: ''", f'  ActorID: {a}', f'  Index: {i + 1}', '  Flags:', '  - FaceTarget',
                    f'  StartPhase: {i}', f'  EndPhase: {i}', f'  Topic: {t}', f'  HeadtrackActorID: {look}',
                    '  LoopingMax: 10', '  LoopingMin: 1', '  Emotion: Neutral', '  EmotionValue: 0']
        out += ['Unused2: {}', f'Quest: {self.F(quest)}', f'LastActionIndex: {len(lines)}',
                'VNAM: 0x03000000030000000300000003000000']
        self.g.write(f'Scenes/{self.g.fname(edid, self.fk(local))}.yaml', '\n'.join(out))

    # ---------------------------------------------------------------- packages
    def package(self, key, edid, src, target_ref, conds, radius=128):
        s = self.g.read(os.path.join(self.g.BASE, 'Skyrim', 'Packages', src))
        s = re.sub(r'^FormKey: .*$', f'FormKey: {self.F(key)}', s, count=1, flags=re.M)
        s = re.sub(r'^EditorID: .*$', f'EditorID: {edid}', s, count=1, flags=re.M)
        s = re.sub(r'^Version2: .*\n', '', s, flags=re.M)
        if target_ref is not None:
            if 'PackageTargetLinkedReference' in s:
                s, n = re.subn(r'      MutagenObjectType: PackageTargetLinkedReference\n',
                               '      MutagenObjectType: PackageTargetSpecificReference\n'
                               f'      Reference: {target_ref}\n', s)
                assert n == 1, edid
            elif 'PackageDataLocation' in s:          # travel: near a reference, within `radius`
                s, n = re.subn(r'^      Target:\n(?:        .*\n)+(?:      Radius: \d+\n)?',
                               '      Target:\n        MutagenObjectType: LocationTarget\n'
                               f'        Link: {target_ref}\n      Radius: {radius}\n', s, flags=re.M)
                assert n == 1, edid
            else:
                raise AssertionError(edid)
        assert '\nConditions:' not in s
        assert 'VirtualMachineAdapter' not in s and 'WeaponDrawn' not in s, (edid, 'a quest package\'s script or flag')
        s = s.rstrip('\n') + '\nConditions:\n' + '\n'.join(conds) + '\n'
        # 2026-12-08: never stand up to watch the Penny Ring's bouts (01-build-hideout.no_spectate)
        self.g.write(f'Packages/{self.g.fname(edid, self.F(key))}.yaml', self.g.no_spectate(s))

    def packages(self):
        booth = self.refs['guestchair1']
        self.package('PkgFollow', 'PH_OstricFollow', FOLLOW_SRC, None,
                     self.stage('Intro', '>=', 20) + self.stage('Intro', '<', 33))
        self.package('PkgToBram', 'PH_OstricToBram', TRAVEL_SRC, self.refs['brammeet'],
                     self.stage('Intro', '>=', 33) + self.stage('Intro', '<', 35), radius=24)
        # ninth round (curator): he walks into the booth room and stands behind his chair; he sits only after
        # Halfcrown's "Sit, both of you" (stage 36, set when the greeting scene ends)
        self.g.write(f'Packages/{self.g.fname("PH_OstricStandBooth", self.F("PkgStandBooth"))}.yaml',
                     self.g.no_spectate(self.g.hold_at_package(
                         self.F('PkgStandBooth'), 'PH_OstricStandBooth', self.refs['boothstand'],
                         self.stage('Intro', '>=', 35) + self.stage('Intro', '<', 36))))
        self.package('PkgSitBooth1', 'PH_OstricSitBooth1', SIT_SRC, booth,
                     self.stage('Intro', '>=', 36) + self.stage('Intro', '<', 50))
        # 2026-11-30 (curator: bringing the casket back he got stuck trying to sit): he leaves the bar for his booth
        # seat once the player HAS the casket (stage 20, the player away in the Nobles Quarter), set behind the seat
        # by PH_TrialQuest.SeatForReturn, so he is seated with Halfcrown before the player walks in; it was stage 30
        # (the casket handed over), a walk from the bar with a MoveTo onto the chair itself after 25 s
        self.package('PkgSitBar', 'PH_OstricSitBar', SIT_SRC, self.refs['table1'],
                     self.stage('Intro', '>=', 50) + self.stage('Trial', '<', 20))
        self.package('PkgSitBooth2', 'PH_OstricSitBooth2', SIT_SRC, booth,
                     self.stage('Trial', '>=', 20) + self.stage('Trial', '<', 50))
        self.package('PkgLeave', 'PH_OstricLeave', TRAVEL_SRC, self.g.PENNY_DOOR, self.stage('Trial', '>=', 50))

    # ---------------------------------------------------------------- npcs, items, globals
    def npc_copy(self, template, key, edid, display, factions, packages, outfit, confidence, aggression,
                 essential, keep_items, extra_items=(), crime=None, own_face_hair=None, own_face_parts=None,
                 no_respawn=False):
        """own_face_hair: no Traits template, the copied face is the NPC's own, with this hair colour (it then needs
        its own facegen files, or the engine builds a dark, mismatched head: tools/04-ostric-face.py)."""
        g = self.g
        s = g.read(g.find(os.path.join(g.BASE, 'Skyrim', 'Npcs', f'* - {template.replace(":", "_")}.yaml')))

        def sub(pattern, repl, required=True):
            nonlocal s
            s2, n = re.subn(pattern, repl, s, count=1, flags=re.M)
            assert n or not required, (edid, pattern)
            s = s2
        sub(r'^FormKey: .*$', f'FormKey: {self.F(key)}')
        sub(r'^EditorID: .*$', f'EditorID: {edid}')
        sub(r'^Version2: .*\n', '', required=False)
        sub(r'^VirtualMachineAdapter:\n(?:  .*\n)+', '', required=False)
        sub(r'^  TemplateFlags:\n(?:  - .*\n)+', '', required=False)
        sub(r'^Template: .*\n', '', required=False)
        if no_respawn:
            sub(r'^  - Respawn\n', '', required=False)
        flags = (['Essential'] if essential else []) + ['Unique']
        if re.search(r'^Configuration:\n  Flags:\n', s, re.M):
            sub(r'^Configuration:\n  Flags:\n', 'Configuration:\n  Flags:\n' + ''.join(f'  - {f}\n' for f in flags))
        else:
            sub(r'^Configuration:\n', 'Configuration:\n  Flags:\n' + ''.join(f'  - {f}\n' for f in flags))
        blk = re.search(r'^Configuration:\n  Flags:\n((?:  - .*\n)+)', s, re.M)
        s = s.replace(blk.group(0), 'Configuration:\n  Flags:\n'
                      + ''.join(dict.fromkeys(blk.group(1).splitlines(keepends=True))), 1)
        if not own_face_hair:
            sub(r'^Configuration:\n((?:  .*\n)+)', lambda m: 'Configuration:\n' + m.group(1) + '  TemplateFlags:\n  - Traits\n')
        else:
            sub(r'^HairColor: .*$', f'HairColor: {own_face_hair}')
            for old_part, new_part in (own_face_parts or {}).items():
                sub(r'^- ' + re.escape(old_part) + r'$', f'- {new_part}')
        fac = 'Factions:\n' + ''.join(f'- Faction: {f}\n  Fluff: 0x000000\n' for f in factions) if factions else ''
        if re.search(r'^Factions:\n', s, re.M):
            sub(r'^Factions:\n(?:- .*\n|  .*\n)*', fac)
        elif fac:
            sub(r'^Voice: ', fac + 'Voice: ')
        sub(r'^CrimeFaction: .*\n', '', required=False)
        if crime:
            sub(r'^Voice: ', f'CrimeFaction: {crime}\nVoice: ')
        sub(r'^DeathItem: .*\n', '', required=False)
        if not keep_items:
            sub(r'^Items:\n(?:- .*\n|  .*\n)+', '', required=False)
        if extra_items:
            items = ''.join(f'- Item:\n    Item: {i}\n    Count: 1\n' for i in extra_items)
            if re.search(r'^Items:\n', s, re.M):
                sub(r'^Items:\n', 'Items:\n' + items)
            else:
                sub(r'^AIData:', 'Items:\n' + items + 'AIData:')
        sub(r'^AIData:\n(?:  .*\n)+', f'AIData:\n  Aggression: {aggression}\n  Confidence: {confidence}\n'
            '  EnergyLevel: 50\n  Mood: Neutral\n  Assistance: HelpsAllies\n  AggroRadiusBehavior: False\n'
            '  Warn: 1300\n  WarnOrAttack: 800\n  Attack: 800\n')
        pk = 'Packages:\n' + ''.join(f'- {p}\n' for p in packages)
        if re.search(r'^Packages:', s, re.M):
            sub(r'^Packages:.*\n(?:- .*\n)*', pk)
        else:
            sub(r'^Class: ', pk + 'Class: ')
        sub(r'^Name:\n  TargetLanguage: English\n(?:  Value: .*\n|  Values:\n(?:  - .*\n|    .*\n)+)', g.name_block(display))
        if outfit:
            sub(r'^DefaultOutfit: .*$', f'DefaultOutfit: {outfit}')
        if not own_face_hair:
            sub(r'^Race: ', f'Template: {template}\nRace: ')
        g.write(f'Npcs/{g.fname(edid, self.F(key))}.yaml', s)

    def records(self, ostric_outfit):
        g = self.g
        self.npc_copy(OSTRIC_TEMPLATE, 'Ostric', 'PH_Ostric', "Ostric Dal'Penn", [], [self.g.fk(self.g.ID['PkgCastSit'])], ostric_outfit,
                      'Brave', 'Unaggressive', True, False, [OSTRIC_SWORD], crime=ARK_CRIME, own_face_hair=OSTRIC_HAIR,
                      own_face_parts=OSTRIC_PARTS)
        for key, edid, template in (('Thug', 'PH_Thug', THUG_TEMPLATE), ('Thug2', 'PH_Thug2', THUG2_TEMPLATE),
                                    ('Thug3', 'PH_Thug3', THUG3_TEMPLATE)):
            self.npc_copy(template, key, edid, 'Undercity Thug', [self.F('ThugFaction')], [PKG_LOITER], None,
                          'Foolhardy', 'Unaggressive', False, True, no_respawn=True)     # placed: never back
        self.npc_copy(BARD_TEMPLATE, 'Bard', 'PH_Bard', 'Bard', [], [PKG_USE_MARKER], None,
                      'Cowardly', 'Unaggressive', False, True, no_respawn=True)
        for key, template in zip(('DancerA', 'DancerB'), DANCER_TEMPLATES):
            self.npc_copy(template, key, f'PH_{key}', 'Dancer', [], [PKG_USE_MARKER], None,
                          'Cowardly', 'Unaggressive', False, True, no_respawn=True)
        # Ally to itself: a faction's members are not allies by default (Fog Wood, 2026-11-06), so a stray blow
        # between two of the gang would turn them on each other
        g.write(f'Factions/{g.fname("PH_ThugFaction", self.F("ThugFaction"))}.yaml', '\n'.join([
            f'FormKey: {self.F("ThugFaction")}', 'EditorID: PH_ThugFaction', 'Relations:', f'- Target: {PLAYER_FACTION}',
            '  Reaction: Enemy', f'- Target: {self.F("ThugFaction")}', '  Reaction: Ally', 'Flags: []',
            'VendorValues: {}']))
        for key, edid, name, model, value, weight in (
                ('Casket', 'PH_SealedCasket', 'Sealed Casket', CASKET_MODEL, 0, 3),
                ('Token', 'PH_HandPenny', 'Pathless Hand Penny', TOKEN_MODEL, 1, 0)):
            g.write(f'MiscItems/{g.fname(edid, self.F(key))}.yaml', '\n'.join([
                f'FormKey: {self.F(key)}', f'EditorID: {edid}', g.name_block(name).rstrip('\n'), 'Model:',
                f'  File: {model}', *(NO_SALE if key == 'Casket' else ()), f'Value: {value}', f'Weight: {weight}']))
        for key, edid in (('Appointment', 'PH_Appointment'), ('TrialSeen', 'PH_TrialSeen')):
            g.write(f'Globals/{g.fname(edid, self.F(key))}.yaml', '\n'.join([
                'MutagenObjectType: GlobalShort', f'FormKey: {self.F(key)}', f'EditorID: {edid}', 'Data: 0']))

    # ---------------------------------------------------------------- cells
    def cells(self):
        g = self.g
        sk, fsroot = os.path.join(g.BASE, 'Skyrim'), os.path.join(g.BASE, 'EnderalFS')
        # The Fat Leoran: FS's header (the winner; no list mod in reference/mods edits it), Ostric at his table
        text, src = g.winner_cell_text(FAT_LEORAN, [sk, fsroot])
        assert 'EnderalFS' in src, src
        for root in [os.path.join(g.MODS, m) for m in os.listdir(g.MODS)]:
            assert not g.cell_file(root, FAT_LEORAN), ('a list mod edits The Fat Leoran', root)
        hdr = english_name(g.cell_header(text))
        x, y, z = OSTRIC_AT
        ostric = (f'- MutagenObjectType: PlacedNpc\n  FormKey: {self.F("OstricRef")}\n  MajorRecordFlagsRaw: 1024\n'
                  f'  SkyrimMajorRecordFlags:\n  - 0x400\n  Base: {self.F("Ostric")}\n'
                  f'  LinkedReferences:\n  - Reference: {OSTRIC_CHAIR}\n'
                  f'  Placement:\n    Position: {x}, {y}, {z}\n    Rotation: 0, 0, {math.radians(90):.6f}\n')
        m = re.search(r'Cells[\\/](\d+)[\\/](\d+)[\\/]', src)
        g.group_files(m.group(1), m.group(2))
        base, (cx, cy, cz), crot = GUEST_CHAIR
        guest = (f'- MutagenObjectType: PlacedObject\n  FormKey: {self.F("GuestChair")}\n  Base: {base}\n'
                 f'  Placement:\n    Position: {cx}, {cy}, {cz}\n    Rotation: 0, 0, {crot:.6f}\n')
        for key, (lbase, (lx, ly, lz)) in (('TableCandle', TABLE_CANDLE), ('TableLight', TABLE_LIGHT)):
            guest += (f'- MutagenObjectType: PlacedObject\n  FormKey: {self.F(key)}\n  Base: {lbase}\n'
                      f'  Placement:\n    Position: {lx}, {ly}, {lz}\n    Rotation: 0, 0, 0\n')
        g.write(f'Cells/{m.group(1)}/{m.group(2)}/{g.fname(FAT_LEORAN, FAT_LEORAN_FK)}/RecordData.yaml',
                hdr + 'Persistent:\n' + ostric + 'Temporary:\n' + guest)
        # Gaboff's Premium Wares: the casket chest made persistent (its quest alias and script property need it)
        text, src = g.winner_cell_text(GABOFF, [sk, fsroot])
        for root in [os.path.join(g.MODS, m) for m in os.listdir(g.MODS)]:
            assert not g.cell_file(root, GABOFF), ('a list mod edits Gaboff\'s', root)
        base_text = g.read(g.cell_file(sk, GABOFF))
        chest = g.ref_block(base_text, CASKET_CHEST)
        assert 'MajorRecordFlagsRaw' not in chest and 'Lock:' in chest, chest
        chest = chest.replace('  Base: ', '  MajorRecordFlagsRaw: 1024\n  SkyrimMajorRecordFlags:\n  - 0x400\n  Base: ', 1)
        m = re.search(r'Cells[\\/](\d+)[\\/](\d+)[\\/]', src)
        g.group_files(m.group(1), m.group(2))
        g.write(f'Cells/{m.group(1)}/{m.group(2)}/{g.fname(GABOFF, GABOFF_FK)}/RecordData.yaml',
                english_name(g.cell_header(text)) + 'Persistent:\n' + chest)

    # ---------------------------------------------------------------- quests
    def prop(self, name, obj, alias=None):
        out = ['    - MutagenObjectType: ScriptObjectProperty', f'      Name: {name}', f'      Object: {obj}']
        return out + ([f'      Alias: {alias}'] if alias is not None else [])

    def props_list(self, name, objs):
        out = ['    - MutagenObjectType: ScriptObjectListProperty', f'      Name: {name}', '      Objects:']
        for o in objs:
            out += ["      - Name: ''", f'        Object: {o}']
        return out

    def quest(self, key, edid, name, flags, script, props, alias_scripts, stages, objectives, aliases):
        q = self.F(key)
        t = [f'FormKey: {q}', f'EditorID: {edid}', 'VirtualMachineAdapter:', '  Scripts:', f'  - Name: {script}',
             '    Properties:'] + props + ["  FileName: ''"]
        if alias_scripts:
            t += ['  Aliases:']
            for aid, sname in alias_scripts:
                t += ['  - Property:', "      Name: ''", f'      Object: {q}', f'      Alias: {aid}', '    Scripts:',
                      f'    - Name: {sname}']
        t += [self.g.name_block(name).rstrip('\n'), 'Flags:' + ('' if flags else ' []')] + [f'- {f}' for f in flags]
        t += ['Priority: 70', 'Type: SideQuest', 'Stages:']
        for idx, log, sflags in stages:
            t += [f'- Index: {idx}'] + (['  Flags:'] + [f'  - {f}' for f in sflags if f != 'CompleteQuest']
                                        if any(f != 'CompleteQuest' for f in sflags) else [])
            if log:
                t += ['  LogEntries:', '  - Flags:' + (' []' if 'CompleteQuest' not in sflags else ''),
                      *(['    - CompleteQuest'] if 'CompleteQuest' in sflags else []),
                      '    Entry:', '      TargetLanguage: English', f'      Value: {self.g.quoted(log)}']
        t += ['Objectives:']
        for idx, text, target in objectives:
            t += [f'- Index: {idx}', '  Flags: []', '  DisplayText:', '    TargetLanguage: English',
                  f'    Value: {self.g.quoted(text)}', '  Targets:', f'  - AliasID: {target}', '    Flags: []']
        t += [f'NextAliasID: {len(aliases)}', 'Aliases:']
        for a in aliases:
            t += a
        self.g.write(f'Quests/{self.g.fname(edid, q)}.yaml', '\n'.join(t))

    def alias(self, aid, name, forced=None, unique=None, packages=(), optional=False, quest_object=False):
        """quest_object: the reference a script forces in cannot be sold, dropped or stored (optional: starts empty)."""
        flags = ['Optional'] * (optional or quest_object) + ['QuestObject'] * quest_object
        out = [f'- ID: {aid}', f'  Name: {name}', '  Flags:' + ('' if flags else ' []')]
        out += [f'  - {f}' for f in flags]
        if forced:
            out.append(f'  ForcedReference: {forced}')
        if unique:
            out.append(f'  UniqueActor: {unique}')
        if packages:
            out += ['  PackageData:'] + [f'  - {p}' for p in packages]
        return out + ['  VoiceTypes: Null']

    def quests(self):
        g, refs, nr = self.g, self.refs, self.npc_refs
        intro, trial = self.F('Intro'), self.F('Trial')
        T = self.topics
        props = (self.prop('OstricAlias', intro, 0) + self.prop('ThugAlias', intro, 6)
                 + self.prop('PlayerRef', g.PLAYER_REF) + self.prop('PennyEntrance', g.MARKET_DOOR)
                 + self.prop('DoorAlias', intro, 2) + self.prop('PennyFront', g.fk(g.ID['BrakkFront']))
                 + self.prop('HalfcrownRef', nr['Halfcrown']) + self.prop('BrakkRef', nr['Brakk'])
                 + self.prop('OstricChair', refs['guestchair1']) + self.prop('BoothStand', refs['boothstand'])
                 + self.prop('PennySetDown', refs['pennysetdown'])
                 + self.prop('BoothSeatedScene', self.F('SceneBoothSeated'))
                 + self.prop('BramRef', nr['Bram']) + self.prop('BramMeet', refs['brammeet'])
                 + self.prop('BramScene', self.F('SceneBram'))
                 + self.prop('FatLeoranCell', FAT_LEORAN_FK) + self.prop('MainCavernCell', MAIN_CAVERN)
                 + self.prop('OldMarketCell', g.MARKET_FK) + self.prop('HonestPennyCell', g.PENNY_CELL_FK)
                 + self.prop('ThugBase', self.F('Thug'))
                 + self.prop('AmbushSpot', g.fk(g.ID['AmbushMarker']))
                 + self.props_list('OldMarketGang', [g.fk(g.ID[k]) for k in ('ThugRef1', 'ThugRef2', 'ThugRef3')])
                 + self.prop('DoorScene', self.F('SceneDoor')) + self.prop('BoothScene', self.F('SceneBooth'))
                 + self.prop('AmbushScene', self.F('SceneAmbush'))
                 + self.prop('BarkGreet', T['PH01_OST_001']) + self.prop('BarkLeave', T['PH01_OST_020'])
                 + self.props_list('BarkStreets', [T[k] for k in BARKS['Streets']])
                 + self.prop('BarkGate', T['PH01_OST_024']) + self.prop('BarkEnter', T['PH01_OST_025'])
                 + self.props_list('BarkWander', [T[k] for k in BARKS['Wander']])
                 + self.prop('BarkKnock', T['PH01_OST_040']) + self.prop('BarkAfterFight', T['PH01_OST_032'])
                 + self.prop('BarkOstricKill', T['PH01_OST_033']) + self.prop('BarkWait', T['PH01_OST_050'])
                 + self.prop('Appointment', self.F('Appointment')) + self.prop('Gold', GOLD)
                 + self.prop('TrialQuest', trial) + self.prop('HideoutQuest', g.fk(g.ID['Quest'])))
        self.quest('Intro', 'PH01_Intro', 'A Nervous Patron', ['StartGameEnabled'], 'PH_IntroQuest', props,
                   [(6, 'PH_ThugAlias')], INTRO_STAGES, INTRO_OBJECTIVES, [
                       self.alias(0, 'Ostric', forced=self.F('OstricRef'),
                                  packages=[self.F('PkgFollow'), self.F('PkgToBram'), self.F('PkgStandBooth'), self.F('PkgSitBooth1'),
                                            self.F('PkgSitBar')]),
                       self.alias(1, 'Player', unique=PLAYER_NPC),
                       self.alias(2, 'MarketDoor', forced=g.MARKET_DOOR),
                       self.alias(3, 'Brakk', forced=nr['Brakk']),
                       self.alias(4, 'Bram', forced=nr['Bram']),
                       self.alias(5, 'Halfcrown', forced=nr['Halfcrown']),
                       self.alias(6, 'Thug', optional=True)])
        props = (self.prop('OstricAlias', trial, 0) + self.prop('PlayerRef', g.PLAYER_REF)
                 + self.prop('CasketChest', CASKET_CHEST) + self.prop('Casket', self.F('Casket'))
                 + self.prop('Token', self.F('Token')) + self.prop('Gold', GOLD) + self.prop('ArkCrime', ARK_CRIME)
                 + self.prop('TrialSeen', self.F('TrialSeen')) + self.prop('TrialDone', g.fk(g.ID['TrialDone']))
                 + self.prop('Appointment', self.F('Appointment')) + self.prop('HideoutQuest', g.fk(g.ID['Quest']))
                 + self.prop('ReturnScene', self.F('SceneReturn')) + self.prop('FarewellScene', self.F('SceneFarewell'))
                 + self.prop('OstricChair', refs['guestchair1']) + self.prop('PennyDoor', g.PENNY_DOOR)
                 + self.prop('OstricStand', refs['boothstand']))
        self.quest('Trial', 'PH02_Trial', 'One Last Contract', [], 'PH_TrialQuest', props, [], TRIAL_STAGES,
                   TRIAL_OBJECTIVES, [
                       self.alias(0, 'Ostric', forced=self.F('OstricRef'),
                                  packages=[self.F('PkgSitBooth2'), self.F('PkgLeave')]),
                       self.alias(1, 'Player', unique=PLAYER_NPC),
                       self.alias(2, 'CasketChest', forced=CASKET_CHEST),
                       self.alias(3, 'Halfcrown', forced=nr['Halfcrown']),
                       self.alias(4, 'Benno', forced=nr['Benno']),
                       self.alias(5, 'Casket', quest_object=True)])


def build(g, refs, npc_refs, ostric_outfit):
    p = Phase3(g, refs, npc_refs)
    p.records(ostric_outfit)
    p.dialogue()
    p.scenes()
    p.packages()
    p.cells()
    p.quests()
    return p.manifest
