"""The Pathless Hand, phase 4: Halfcrown's radiant jobs. Called by 01-build-hideout.py after phase 3 (it owns the plugin
folder and its helpers: `g`; phase 3's dialogue/NPC/package writers are reused through a subclass).

PH03_Jobs (start-game enabled, script PH_JobsQuest) is the job board: every job line of lines.csv (PH03, PH04) lives in
it, and its script picks each job's target from the curated tables below, restarts that job's own quest (one per type:
PH03_Heirloom, PH03_Evidence, PH03_Contract, PH03_Panic, PH03_JailBreak; aliases + objectives + log only, no script),
watches the jobs every 2 s and pays on report. Since 2026-11-22 (curator) the player picks the type at Halfcrown's
("Got any work for me?" -> one choice per free type, each offering the others), may hold one job of each type at once,
and there is no daily wait: per type a state global PH_JobState<t> (0x8D0-0x8D4: 0 offerable, 1 running, 2 done,
3 failed, 4 not offerable now) and PH_JobSeen<t> (0x8D5-0x8D9) drive the dialogue. Heat = Ark + Undercity crime gold above
its value when that job started (paid off bounty lowers the baseline); caught at an evidence or panic job fails it.

Every target is a place or person checked by hand (survey 2026-11-20, reference/base-2.1.4.4): containers and NPCs no
quest, scene or package names and no list mod in reference/mods edits; spots on SureAI's navmesh far from doors and
people. Voiced lines never name a person or a place: the objective does.

Jail break (curator, 2026-11-20): instead of escorting, the player can hand the prisoner a Scroll: Teleport to the
Honest Penny. Odo sells one per jail break for 35% of that job's reward (the price is in the prompt).
"""
import math
import os
import re

import phase3_intro as p3

SK = ':Skyrim.esm'
FS = ':Enderal - Forgotten Stories.esm'

ID = dict(Jobs=0x9A0, Heirloom=0x9A1, Evidence=0x9A2, Contract=0x9A3, Panic=0x9A4, Jail=0x9A5,
          JobsDone=0x9A6, JobActive=0x9A7, JobResult=0x9A8, JobReady=0x9A9, NextJob=0x9AA, NextVariant=0x9AB,
          PanicCount=0x9AC, PanicGoal=0x9AD, ScrollPrice=0x9AE, JobSeen=0x9AF,
          Scroll=0x9BD, ScrollEffect=0x9BE,
          HeirloomList=0x9B9, ScrollSold=0x9BA, MarkFaction=0x9BB, ClientFaction=0x9BC,
          PkgClientFollow=0x9C8, PkgClientPenny=0x9C9, RecallSpell=0x9CA, RecallEffect=0x9CB,
          ClientMark=0x9D0, CellKey=0x9DA, EscapeeFaction=0x9DB, KeyedDoor=0x9DC)
# per-type job state globals (2026-11-22: one job of each type at once), in the hideout's free block 0x8D0-0x8D9
ID.update({f'JobState{t}': 0x8CF + t for t in range(1, 6)})
ID.update({f'JobSeen{t}': 0x8D4 + t for t in range(1, 6)})
HEIRLOOM_IDS = range(0x9B0, 0x9B5)
EVIDENCE_IDS = range(0x9B5, 0x9B8)
SPOT_IDS = range(0x9D1, 0x9D5)
JAIL_SPOT_IDS = range(0x9D5, 0x9DA)
DIALOG = (0xB00, 0xC00)

PLAYER_NPC = '000007' + SK
GOLD = '00000F' + SK
GAME_DAYS = '000039' + SK
ARK_CRIME = '08D90C' + SK
UC_CRIME = '137A04' + SK
PKG_HOLD = '0B8178' + SK                   # _DefaultHoldPositionEditorLoc128: the prisoner stays in the cell
PKG_SANDBOX = '01B217' + SK                # _DefaultSandboxEditorLocation512: the marks
SANDBOX_SRC = '_DefaultSandboxEditorLocation512 - 01B217_Skyrim.esm.yaml'
TELEPORT_MGEF_SRC = '_00E_Teleport_Undercity - 01E8FB_Enderal - Forgotten Stories.esm.yaml'   # Enderal's own scroll
# The Scroll: Teleport to the Honest Penny (2026-11-28, curator: it was a misc item, so it could not be read, and Odo's
# shop had none). Now a real scroll (0x9BD; the misc item 0x9B8 is retired, never reuse it) on FS's Scroll: Teleport to
# the Undercity (EGO's value and weight), whose effect (0x9BE) is FS's Undercity teleport with our own script
# (PH_PennyScrollEffect): Enderal's TeleportPlayer to the Penny's landing (the marker Ostric is set down on), refused
# and the scroll given back as Enderal's own scrolls do. Handed to a jail-break prisoner it still runs PH_PennyRecall.
TELEPORT_SCROLL_SRC = '_01E_FS_TeleportrolleUnterstadt - 01E8FC_Enderal - Forgotten Stories.esm.yaml'
SCROLL_VALUE, SCROLL_WEIGHT = 40, 0.2      # EGO's copy of that scroll
# _00E_TeleportationMEScript's own properties (FS's Undercity teleport effect), for the refusal
TELEPORT_REFUSAL = [('Akropolis', '0A7FB9'), ('MAGVampireSunlight', '0FF9EB'), ('NoTeleportCompanions', '0493E2'),
                    ('PlayerRef', '000014'), ('TeleportGlobal', '07B8B3'), ('TeleportNotPossible', '042B15')]
# Ninth round (curator): the cell has a key, carried by the prison guard who patrols the lower floor 300 units from the
# east cell. No script can give a lock a key, and a save keeps the keyless lock our script put on SureAI's door, so the
# job swaps in its own copy of that door (KeyedDoor, initially disabled, Adept lock opened by CellKey)
KEY_SRC = '13FA1D'                         # _00E_NQ_G_07_DijaamCellKey: SureAI's key to a cell in this prison
KEY_GUARD = '14C08C' + SK                  # _30E_CityGuardOutsidePatrol06 (Aggressive, lower floor)
# guards attack the freed prisoner (curator: they did not react): PH_EscapeeFaction is set hostile to Ark's guards at
# runtime when the prisoner is freed (Faction.SetEnemy writes both sides, so ArkGuardFaction is not overridden)
ARK_GUARD_FACTION = '09B715' + SK          # ArkGuardFaction: the three prison guards, Aggressive
# Enderal's teleport (_00E_TeleportControl's own forms, TeleportControl 0493C3), played on the prisoner by the recall
TELEPORT_FX = [('AscendMale', '0F3A9A'), ('AscendFemale', '0F3A99'), ('ProtectionSound', '0AC853'),
               ('FadeOutShader', '0EC355'), ('TeleportFlash', '0963A8'), ('DoneSound', '069541')]

# (type, key, quest EditorID, journal name)
JOBS = [(1, 'Heirloom', 'PH03_Heirloom', 'A Family Matter'),
        (2, 'Evidence', 'PH03_Evidence', 'Pocket Justice'),
        (3, 'Contract', 'PH03_Contract', 'Closing Accounts'),
        (4, 'Panic', 'PH03_Panic', 'Light Fingers'),
        (5, 'Jail', 'PH03_JailBreak', 'The Old Way Out')]
RANK_PAY = [100, 150, 200, 250]            # gold per job by guild rank (Footpad, Cutpurse, Shadow, Fingers)
TYPE_PAY = [0.0, 1.0, 0.8, 1.5, 1.0, 1.3]  # by job type (index 0 unused); seen / heat = half
RANK_AT = [3, 8, 14]                       # Cutpurse, Shadow, Fingers (Ghost comes with the pardon)
SCROLL_SHARE = 0.35                        # the scroll costs 35% of the jail break's reward (curator)

# Heirloom: (cell EditorID, cell ID, container ref ID, where, as the objective names it). All base Enderal cells no list
# mod in reference/mods edits; containers unused by any quest/scene/package (grepped 2026-11-20); quarter traced from the
# cell's outer door.
HOUSES = [
    ('CapitalCitySchneider', '085A73', '085C31', "Elumund's Tailoring in the Marketplace"),           # jewel box, Apprentice
    ('CapitalCityGallerie', '09B70E', '09CBA1', 'Lateral View in the South Quarter'),                 # jewel box, Expert
    ('CapitalCityAlchemiehaendler', '08D791', '090566', "Graybeard's Potion Palor in the Foreign Quarter"),  # (game's spelling)
    ('CapitalCityBakery', '070799', '0709C9', "Rotang's Bakery in the Foreign Quarter"),              # chest, Apprentice
    ('CapitalCityStarWarehouse', '0848D4', '085868', "Fitzai's Puzzle Box in the Nobles Quarter"),    # noble wardrobe
    ('CapitalCityMirellasAlchemy', '082432', '09B753', "Mirella's Miraculous Mixtures in the Nobles Quarter"),  # top-floor chest
]
HEIRLOOMS = [  # (EditorID, name, model)
    ('PH_HeirloomRing', 'Family Signet Ring', r'Armor\AmuletsandRings\GoldRingGO.nif'),
    ('PH_HeirloomLocket', "Mother's Locket", r'Armor\AmuletsandRings\SilverAmuletGemsGO.nif'),
    ('PH_HeirloomGoblet', 'Engraved Golden Goblet', r'Clutter\Quest\TGGoldenGoblet01.nif'),
    ('PH_HeirloomMedal', "Grandfather's War Medal", r'Clutter\dominioncoin.nif'),
    ('PH_HeirloomChalice', 'Jewelled Silver Chalice', r'LilaMue\Clutter\Dishes\Silver\LMSilverGoblet03.nif'),
]
# Evidence: persistent named Ark merchants (ACHR, cell, name)
TARGETS = [('0A8959', 'CapitalCitySchneider', 'Elumund Nobleyarn'),
           ('0A861D', 'CapitalCityLederwaren', 'Calicia Erbgoth'),
           ('0B5782', 'CapitalCitySchraubeHutPfuschAGVerwaltung', 'Accountant Tiwon'),
           ('0A1E1B', 'CapitalCityMirellasAlchemy', 'Mirella Godshand'),
           ('0709DB', 'CapitalCityBakery', 'Bawyn Rotang'),
           ('0B532E', 'CapitalCitySchmelzerhaus', 'Porim Ironhoof')]
EVIDENCE = [('PH_EvidenceLetter', 'Forged Letter', r'Clutter\Books\NoteBorder11.nif'),
            ('PH_EvidenceCoin', 'Rhalâta Blood Coin', r'Enderal\TESA\ResourceKit\Clutter\Ayleid\AyleidCoin01.nif'),
            ('PH_EvidencePage', 'Torn Ledger Page', r'Clutter\Books\NoteTornPaper.nif')]
# Contract: (cell EditorID, cell ID, spot, mark key, guards, place in the objective). The spot is the navmesh triangle
# centroid farthest from every door and placed NPC (tools: survey 2026-11-20); the header is the cell's winner.
SPOTS = [('UndercityBarracks4OldWaterwork', '0E495B', (-1099.0, -1272.0, 78.0), 'Smuggler', 2, 'the Old Waterworks'),
         ('UndercityBarracks1', '07FBF0', (-1790.0, 196.0, -333.0), 'Cutthroat', 1, "the Undercity's Barracks"),
         # was The False Dog until 2026-11-21: the Penny is a copy of it now, so its fence moved to Pit Ore
         ('UndercityBarracks2BarrackA', '0E4960', (-400.0, -1043.0, -10.0), 'Fence', 0, 'the Pit Ore barrack'),
         ('UndercityBarracks1SilverCloud', '0CBEA4', (516.0, 1799.0, -172.0), 'Fence', 0, 'The Silver Cloud')]
# NPCs: key -> (EditorID, name, Traits template, outfit or None)
MARKS = {'Fence': ('PH_MarkFence', 'Unsworn Fence', '06C046' + SK),          # _00E_Undercity1_BC1
         'Smuggler': ('PH_MarkSmuggler', 'Unsworn Smuggler', '103563' + SK),  # _00E_Undercity1_BDGuardian
         'Cutthroat': ('PH_MarkCutthroat', 'Unsworn Cutthroat', '13D0C5' + SK),   # _00E_Undercity2Dummy07
         'Thug': ('PH_MarkThug', 'Unsworn Thug', '014F7A' + SK)}             # _05E_Bandit02_Aggressive (phase 3's thug)
MARK_IDS = {'Fence': 0x9C0, 'Smuggler': 0x9C1, 'Cutthroat': 0x9C2, 'Thug': 0x9C3}
# the prisoners: men share voice 14CE4F, women 14CE50, so each client line is recorded once per sex
CLIENTS = [('PH_ClientMale1', 0x9C4, '15035C' + SK, 'Male'),     # _00E_CapitalCityJail_Prisoner_01 (2.1's Ark prisoner)
           ('PH_ClientMale2', 0x9C5, '10D2E5' + SK, 'Male'),     # _00E_Undercity0Dummy01
           ('PH_ClientFemale1', 0x9C6, '150360' + SK, 'Female'),  # _00E_CapitalCity_Jail_Prisoner_03
           ('PH_ClientFemale2', 0x9C7, '0EEE49' + SK, 'Female')]  # _00E_Undercity0Dummy04F
QUARTERS = [('07072B', "Ark's Nobles Quarter"), ('07072A', "Ark's Marketplace"), ('06C943', "Ark's Foreign Quarter"),
            ('09B6B5', "Ark's South Quarter")]
CLIENT_MARK = (250.0, 20.0, -200.0)         # in The Honest Penny, the common room: where prisoners come home to

# Ark Prison (CapitalCityJail01, base Enderal only: no FS or list-mod override; survey 2026-11-20). Every occupied
# cell door is lock 255 (needs a key that does not exist); the east cell is empty and has no lock: the prisoner goes
# there and the job locks its door at Adept while it runs. Benno's "old way" is SureAI's NQ_G_07 escape: lever 13F9C5
# (initially disabled) opens secret door 13F9B2 (its activate parent), behind it trapdoor 13F9B6 -> NQG07Sewer ->
# House of the Actors -> Nobles Quarter. SureAI's trapdoor script lets the player through only once NQ_G_07Mael >= 50
# or NQ_G_07Dijaam >= 72; the job enables the lever and passes the player through (alias script PH_TrapdoorAlias)
# while no NQ_G_07 quest is in progress, and puts both back after.
PRISON = 'CapitalCityJail01'
PRISON_FK = '0098FC' + SK
JAIL_SPOTS = [(1948.0, 1889.1, -575.9)]      # inside the east cell, on NAVM 00E0EE
JAIL_DOOR = '00E2C4'                         # the east cell's SDoorJail01 (temporary in base: made persistent here)
SECRET_LEVER = '13F9C5' + SK                 # _00E_NQ_G_07Mael_PrisonOpenSecretDoorLeverREF
SECRET_DOOR = '13F9B2' + SK                  # _00E_NQ_G_07Mael_JailDoor
TRAPDOOR = '13F9B6' + SK                     # FarmBTrapdoor02 -> NQG07Sewer
NQ_MAEL = '13C2E4' + SK
NQ_DIJAAM = '13FA27' + SK

# ------------------------------------------------------------------ the lines (lines.csv file ids without _N)
# the player's choice of job (2026-11-22, curator): one prompt per type, answered by that type's two offer lines
TYPE_PROMPTS = {1: 'Something that needs stealing back.', 2: 'Someone who needs framing.',
                3: 'Someone who needs to disappear.', 4: 'Pockets that need emptying.',
                5: 'Someone who needs breaking out.'}
DROPPABLE = (2, 3, 4)                      # the heirloom and the jail break have their own give-up lines
DROP_PROMPTS = {2: "I'm dropping the evidence job.", 3: "I'm dropping the contract.",
                4: "I'm dropping the pocket-picking job."}
OFFERS = {1: ['PH03_HAL_010', 'PH03_HAL_011'], 2: ['PH03_HAL_020', 'PH03_HAL_021'], 3: ['PH03_HAL_030', 'PH03_HAL_031'],
          4: ['PH03_HAL_040', 'PH03_HAL_041'], 5: ['PH03_HAL_050', 'PH03_HAL_051']}
RANK_LINES = ['PH04_HAL_001', 'PH04_HAL_002', 'PH04_HAL_003']
# Story hooks off (2026-12-06, curator: 'dial back ... to just the intro and the radiant quests', the questline and
# Ostric come in a later update). These hellos and the two topics foreshadow the purge (PH05), which is not built,
# so infinite jobs would promise a payoff that never comes. They are the LAST IDs this pool takes, so switching them
# off shifts no other FormID, and switching them back on restores the same IDs. Their recordings stay installed.
STORY_RUMOURS = False
RUMOUR_HELLOS = [('PH04_TIL_001', 5), ('PH04_TIL_002', 14), ('PH04_BRK_001', 8), ('PH04_BRM_001', 15),
                 ('PH04_ODO_001', 12), ('PH04_BEN_001', 10), ('PH04_HAL_011', 18)]
CLIENT_BARKS = {'Greet': '001', 'Slow': '003', 'Guards': '004', 'Seen': '005', 'Home': '006'}

STAGES = {  # per job: (index, log, flags)
    'Heirloom': [(10, 'Halfcrown has a job: a family heirloom to bring home from a house up top. Bring the heirloom, '
                      'not the guard.', []),
                 (20, 'I have the heirloom. Halfcrown is waiting for it.', [])],
    'Evidence': [(10, 'Halfcrown wants evidence planted on someone in Ark: into their pocket, and nobody feels a thing.', []),
                 (20, 'The evidence is planted. Halfcrown will want to hear it.', []),
                 (30, 'I was caught. The job is dead, and Halfcrown should hear it from me.', [])],
    'Contract': [(10, "Halfcrown has a name for me: someone working the Hand's streets without paying the Hand. Quietly.",
                  []),
                 (20, 'The competition is closed for good. Halfcrown will want to know.', [])],
    'Panic': [(10, 'Halfcrown wants a whole quarter of Ark patting its pockets: purses lifted, and not once caught.', []),
              (20, "The quarter's in a panic. Back to Halfcrown.", []),
              (30, 'I was caught. The job is off, and Halfcrown should hear it from me.', [])],
    'Jail': [(10, "A friend of the Hand sits in Ark's prison. Halfcrown wants them brought to The Honest Penny, "
                  'quietly. Benno knows the old way in.', []),
             (15, 'The prisoner is with me.', []),
             (20, 'The prisoner is home at The Honest Penny.', []),
             (30, 'The prisoner is dead.', [])],
}
for k in STAGES:
    STAGES[k] = [(0, None, ['StartUpStage'])] + STAGES[k] + [
        (100, 'Halfcrown has paid me for the job.', ['CompleteQuest']), (110, 'The job is off.', [])]


def objectives():
    o = {'Heirloom': [(10 + i, f'Steal the family heirloom from {h[3]}', 0) for i, h in enumerate(HOUSES)],
         'Evidence': [(10 + i, f'Plant the evidence on {t[2]}, unseen', 0) for i, t in enumerate(TARGETS)],
         'Contract': [(10 + i, f'Kill the {MARKS[s[3]][1]} in {s[5]}', 0) for i, s in enumerate(SPOTS)],
         'Panic': [(10 + i, f'Pick <Global=PH_PanicGoal> pockets in {q[1]} without being caught '
                            '(<Global=PH_PanicCount>/<Global=PH_PanicGoal>)', None) for i, q in enumerate(QUARTERS)],
         'Jail': [(10, "Free the prisoner from Ark's prison", 0),
                  (11, 'Bring the prisoner to The Honest Penny without raising the alarm', 0),
                  (12, 'Or hand them a Scroll: Teleport to the Honest Penny (Odo sells them)', 0)]}
    report = {'Heirloom': 'Bring the heirloom to Halfcrown', 'Evidence': "Tell Halfcrown it's planted",
              'Contract': "Tell Halfcrown it's done", 'Panic': "Tell Halfcrown the quarter's in a panic",
              'Jail': 'Tell Halfcrown the prisoner is home'}
    failed = {'Evidence': 'Tell Halfcrown you were caught', 'Panic': 'Tell Halfcrown you were caught',
              'Jail': 'Tell Halfcrown the prisoner is lost'}
    for k in o:
        o[k].append((90, report[k], 1))
        if k in failed:
            o[k].append((91, failed[k], 1))
    return o


class Phase4(p3.Phase3):
    def __init__(self, g, refs, npc_refs):
        super().__init__(g, refs, npc_refs)
        self.ids = g.Ids(*DIALOG)

    def F(self, name):
        return self.fk(ID[name])

    def npc_fk(self, who):
        return self.fk(self.g.NPC_IDS[who])

    def jq(self, t):
        return self.fk(ID[JOBS[t - 1][1]])

    # ---------------------------------------------------------------- conditions
    def is_npc(self, who):
        if who.startswith('Client'):
            sex = 'Female' if 'female' in who else 'Male'
            return (self.cond(['MutagenObjectType: GetInFactionConditionData', f'Faction: {self.F("ClientFaction")}'], 1)
                    + self.cond(['MutagenObjectType: GetIsSexConditionData', f'MaleFemaleGender: {sex}'], 1))
        return super().is_npc(who)

    def g4(self, name, value, op='=='):
        return self.cond(['MutagenObjectType: GetGlobalValueConditionData', f'Global: {self.F(name)}'], value, op)

    def member(self):
        return self.cond(['MutagenObjectType: GetInFactionConditionData', 'RunOnType: Reference',
                          f'Reference: {self.g.PLAYER_REF}', f'Faction: {self.fk(self.g.ID["GuildFaction"])}'], 1)

    def player_has(self, item, op='>=', value=1):
        return self.cond(['MutagenObjectType: GetItemCountConditionData', 'RunOnType: Reference',
                          f'Reference: {self.g.PLAYER_REF}', f'ItemOrList: {item}'], value, op)

    def gold_vs_price(self, op):
        return ['- MutagenObjectType: ConditionGlobal', f'  CompareOperator: {p3.OPS[op]}', '  Data:',
                '    MutagenObjectType: GetItemCountConditionData', '    RunOnType: Reference',
                f'    Reference: {self.g.PLAYER_REF}', f'    ItemOrList: {GOLD}',
                f'  ComparisonValue: {self.F("ScrollPrice")}']

    def random_below(self, pct):
        return self.cond(['MutagenObjectType: GetRandomPercentConditionData'], pct, '<')

    def jail_stage(self, op, value):
        return self.cond(['MutagenObjectType: GetStageConditionData', f'Quest: {self.F("Jail")}'], value, op)

    def note(self, files, texts, quest, topic_edid, info_local, npc):
        who = {'Client (male)': 'ClientMale', 'Client (female)': 'ClientFemale'}.get(npc, npc)
        for n, (f, t) in enumerate(zip(files, texts), 1):
            self.manifest.append({'file': f, 'npc': who, 'quest': 'PH03_Jobs', 'topic': topic_edid,
                                  'info': '%08X' % info_local, 'response': n, 'text': t})

    # ---------------------------------------------------------------- dialogue
    def two_sex_topic(self, edid, prompt, num, extra, step=None, scene=False):
        """One topic, a male and a female client INFO (the same line in two voices)."""
        variants = [(f'PH03_{who}_{num}', extra, 'PH_TIF_Jobs' if step else None, step) for who in ('CLM', 'CLF')]
        if not scene:
            return self.player_topic('Jobs', edid, prompt, variants)
        local = self.ids.take()
        tdir = f'DialogTopics/{self.g.fname(edid, self.fk(local))}'
        self.g.write(f'{tdir}/RecordData.yaml', '\n'.join([
            f'FormKey: {self.fk(local)}', f'EditorID: {edid}', f'Quest: {self.F("Jobs")}', 'Category: Scene',
            'Subtype: Scene', 'SubtypeName: SCEN']))
        for i, (key, ex, _, _) in enumerate(variants):
            r, texts, files = self.row(key)
            ilocal = self.ids.take()
            self.g.write(f'{tdir}/Responses/{self.g.fname(f"{edid}I{i + 1}", self.fk(ilocal))}.yaml',
                         self.info(ilocal, f'{edid}I{i + 1}', texts, self.is_npc(r['npc']) + ex))
            self.note(files, texts, 'Jobs', edid, ilocal, r['npc'])
        return self.fk(local)

    # per-type job state (2026-11-22, curator: choose the type, one job of each type at once, no daily wait):
    # PH_JobState<t> 0 offerable, 1 running, 2 done (report it), 3 failed (report it), 4 not offerable now
    def state(self, t, value, op='=='):
        return self.g4(f'JobState{t}', value, op)

    def seen(self, t, value):
        return self.g4(f'JobSeen{t}', value)

    @staticmethod
    def any_of(groups):
        """OR over condition lists of one line each (Skyrim reads ORs first: A OR B OR C, then AND the rest)."""
        out = []
        for i, c in enumerate(groups):
            if i < len(groups) - 1:
                at = 2 if c[1].startswith('  CompareOperator:') else 1
                c = c[:at] + ['  Flags:', '  - OR'] + c[at:]
            out += c
        return out

    def dialogue(self):
        hal = self.member()
        # "Got any work for me?": Halfcrown asks what kind, then the player picks a type that is free. Each choice offers
        # the other free types again, so several jobs can be taken in one conversation
        free_any = self.any_of([self.state(t, 0) for t in range(1, 6)])
        self.player_topic('Jobs', 'PH3Work', self.rows['PH03_HAL_002'][0]['prompt'],
                          [('PH03_HAL_002', hal + sum((self.state(t, 0, '!=') for t in range(1, 6)), []), None, None),
                           ('PH03_HAL_006', hal + free_any, None, None)])
        choices = []
        for t, keys in OFFERS.items():
            edid = f'PH3Choose{JOBS[t - 1][1]}'
            free = hal + self.state(t, 0)
            self.player_topic('Jobs', edid, TYPE_PROMPTS[t], [(keys[0], free + self.random_below(50), 'PH_TIF_Jobs', t),
                                                              (keys[1], free, 'PH_TIF_Jobs', t)], top=False)
            choices.append(edid)
        self.flow('PH3Work', choices)
        # "About that job...": then drop one of the running jobs you may drop (the heirloom and the jail break have their
        # own give-up lines below)
        running = self.any_of([self.state(t, 1) for t in range(1, 6)])
        self.player_topic('Jobs', 'PH3About', self.rows['PH03_HAL_004'][0]['prompt'],
                          [('PH03_HAL_004', hal + running, None, None)])
        drops = []
        for t in DROPPABLE:
            edid = f'PH3Drop{JOBS[t - 1][1]}'
            self.player_topic('Jobs', edid, DROP_PROMPTS[t],
                              [('PH03_HAL_005', hal + self.state(t, 1), 'PH_TIF_Jobs', 40 + t)], top=False)
            drops.append(edid)
        self.link('PH3About', drops)                  # curator 2026-11-21: dropping is offered once you ask about it
        # the reports, per type. Giving the heirloom job up is offered whenever the player has none, found before or not:
        # until 2026-12-26 only before it was found, so a player who then sold it was stuck with the job for good
        has_heirloom = self.player_has(self.F('HeirloomList'))
        self.player_topic('Jobs', 'PH3HeirDone', self.rows['PH03_HAL_012'][0]['prompt'], [
            ('PH03_HAL_012', hal + self.state(1, 2) + has_heirloom + self.seen(1, 0), 'PH_TIF_Jobs', 31),
            ('PH03_HAL_013', hal + self.state(1, 2) + has_heirloom + self.seen(1, 1), 'PH_TIF_Jobs', 31)])
        self.player_topic('Jobs', 'PH3HeirFail', self.rows['PH03_HAL_014'][0]['prompt'], [
            ('PH03_HAL_014', hal + self.any_of([self.state(1, 1), self.state(1, 2)])
             + self.player_has(self.F('HeirloomList'), '<', 1),
             'PH_TIF_Jobs', 41)])
        self.player_topic('Jobs', 'PH3EvDone', self.rows['PH03_HAL_022'][0]['prompt'],
                          [('PH03_HAL_022', hal + self.state(2, 2), 'PH_TIF_Jobs', 32)])
        self.player_topic('Jobs', 'PH3Caught', self.rows['PH03_HAL_023'][0]['prompt'], [
            ('PH03_HAL_023', hal + self.state(2, 3), 'PH_TIF_Jobs', 42),
            ('PH03_HAL_043', hal + self.state(4, 3), 'PH_TIF_Jobs', 44)])
        self.player_topic('Jobs', 'PH3KillDone', self.rows['PH03_HAL_032'][0]['prompt'], [
            ('PH03_HAL_032', hal + self.state(3, 2) + self.seen(3, 0), 'PH_TIF_Jobs', 33),
            ('PH03_HAL_033', hal + self.state(3, 2) + self.seen(3, 1), 'PH_TIF_Jobs', 33)])
        self.player_topic('Jobs', 'PH3PanicDone', self.rows['PH03_HAL_042'][0]['prompt'],
                          [('PH03_HAL_042', hal + self.state(4, 2), 'PH_TIF_Jobs', 34)])
        self.player_topic('Jobs', 'PH3JailDone', self.rows['PH03_HAL_052'][0]['prompt'], [
            ('PH03_HAL_052', hal + self.state(5, 2) + self.seen(5, 0), 'PH_TIF_Jobs', 35),
            ('PH03_HAL_053', hal + self.state(5, 2) + self.seen(5, 1), 'PH_TIF_Jobs', 35)])
        self.player_topic('Jobs', 'PH3JailFail', self.rows['PH03_HAL_054'][0]['prompt'], [
            ('PH03_HAL_054', hal + self.any_of([self.state(5, 1), self.state(5, 3)]), 'PH_TIF_Jobs', 45)])
        # Benno's prison tip, Odo's scroll
        self.player_topic('Jobs', 'PH3BenPrison', self.rows['PH03_BEN_001'][0]['prompt'],
                          [('PH03_BEN_001', hal + self.state(5, 1), None, None)])
        scroll_ok = hal + self.state(5, 1) + self.g4('ScrollSold', 0)
        prompt = self.rows['PH03_ODO_001'][0]['prompt'] + ' (<Global=PH_ScrollPrice> gold)'
        self.player_topic('Jobs', 'PH3OdoScroll', prompt, [
            ('PH03_ODO_001', scroll_ok + self.gold_vs_price('>='), 'PH_TIF_Jobs', 20),
            ('PH03_ODO_002', scroll_ok + self.gold_vs_price('<'), None, None)])
        # the prisoner
        jail = self.state(5, 1)
        unlocked = self.cond(['MutagenObjectType: GetLockedConditionData', 'RunOnType: Reference',
                              f'Reference: {self.F("KeyedDoor")}'], 0)
        self.two_sex_topic('PH3ClientFree', self.rows['PH03_CLM_002'][0]['prompt'], '002',
                           jail + self.jail_stage('<', 15) + unlocked, step=21)
        self.two_sex_topic('PH3ClientScroll', self.rows['PH03_CLM_007'][0]['prompt'], '007',
                           jail + self.player_has(self.F('Scroll')), step=22)
        self.client_barks = {name: self.two_sex_topic(f'PH3Client{name}', None, num, [], scene=True)
                             for name, num in CLIENT_BARKS.items()}
        # ranks and rumours (PH04)
        self.rank_topics = [self.scene_topic('Jobs', key, f'PH4Rank{i + 1}') for i, key in enumerate(RANK_LINES)]
        if not STORY_RUMOURS:
            return
        self.player_topic('Jobs', 'PH4HalTrouble', self.rows['PH04_HAL_010'][0]['prompt'],
                          [('PH04_HAL_010', hal + self.g4('JobsDone', 15, '>='), None, None)])
        self.player_topic('Jobs', 'PH4BenWrong', self.rows['PH04_BEN_002'][0]['prompt'],
                          [('PH04_BEN_002', hal + self.g4('JobsDone', 17, '>='), None, None)])
        self.misc_topic('Jobs', 'PH4Rumours', 'Hello', 'HELO',
                        [(k, hal + self.g4('JobsDone', n, '>=') + self.random_below(40)) for k, n in RUMOUR_HELLOS])

    # ---------------------------------------------------------------- records
    def records(self):
        g = self.g
        for name in (('JobsDone', 'JobActive', 'JobResult', 'JobReady', 'NextJob', 'NextVariant', 'PanicCount',
                      'PanicGoal', 'ScrollPrice', 'JobSeen', 'ScrollSold')
                     + tuple(f'JobState{t}' for t in range(1, 6)) + tuple(f'JobSeen{t}' for t in range(1, 6))):
            edid = 'PH_' + name
            g.write(f'Globals/{g.fname(edid, self.F(name))}.yaml', '\n'.join([
                'MutagenObjectType: GlobalShort', f'FormKey: {self.F(name)}', f'EditorID: {edid}', 'Data: 0']))
        items = [(i, *h) for i, h in zip(HEIRLOOM_IDS, HEIRLOOMS)] + [(i, *e) for i, e in zip(EVIDENCE_IDS, EVIDENCE)]
        for local, edid, name, model in items:
            g.write(f'MiscItems/{g.fname(edid, self.fk(local))}.yaml', '\n'.join([
                f'FormKey: {self.fk(local)}', f'EditorID: {edid}', g.name_block(name).rstrip('\n'), 'Model:',
                f'  File: {model}', *p3.NO_SALE, 'Value: 0', 'Weight: 0.5']))
        g.write(f'FormLists/{g.fname("PH_Heirlooms", self.F("HeirloomList"))}.yaml', '\n'.join(
            [f'FormKey: {self.F("HeirloomList")}', 'EditorID: PH_Heirlooms', 'Items:']
            + [f'- {self.fk(i)}' for i in HEIRLOOM_IDS]))
        key_src = g.read(os.path.join(g.BASE, 'Skyrim', 'Keys', f'_00E_NQ_G_07_DijaamCellKey - {KEY_SRC}_Skyrim.esm.yaml'))
        key_src = re.sub(r'^FormKey: .*$', f'FormKey: {self.F("CellKey")}', key_src, count=1, flags=re.M)
        key_src = re.sub(r'^EditorID: .*$', 'EditorID: PH_PrisonCellKey', key_src, count=1, flags=re.M)
        key_src, n = re.subn(r'^Name:\n  TargetLanguage: English\n  Values:\n(?:    .*\n|  - .*\n)+',
                             g.name_block('Ark Prison Key, East Cell'), key_src, count=1, flags=re.M)
        assert n == 1
        g.write(f'Keys/{g.fname("PH_PrisonCellKey", self.F("CellKey"))}.yaml', key_src)
        for key, edid in (('MarkFaction', 'PH_MarkFaction'), ('ClientFaction', 'PH_ClientFaction'),
                          ('EscapeeFaction', 'PH_EscapeeFaction')):
            g.write(f'Factions/{g.fname(edid, self.F(key))}.yaml', '\n'.join([
                f'FormKey: {self.F(key)}', f'EditorID: {edid}', 'Flags: []', 'VendorValues: {}']))
        ID.update({k: v for k, v in MARK_IDS.items()})
        for key, (edid, name, template) in MARKS.items():
            self.npc_copy(template, key, edid, name, [self.F('MarkFaction')], [PKG_SANDBOX], None, 'Average',
                          'Unaggressive', False, True, crime=UC_CRIME)
        for edid, local, template, sex in CLIENTS:
            ID[edid] = local
            self.npc_copy(template, edid, edid, 'Pathless Prisoner', [self.F('ClientFaction')], [PKG_HOLD], None,
                          'Cowardly', 'Unaggressive', False, False)
            s = g.read(os.path.join(g.ESP, 'Npcs', f'{g.fname(edid, self.F(edid))}.yaml'))
            assert ('- Female' in s) == (sex == 'Female'), (edid, 'template has the wrong sex')
        # the recall: Enderal's own teleport scroll effect (flash, shader, sound), our script
        s = g.read(os.path.join(g.BASE, 'EnderalFS', 'MagicEffects', TELEPORT_MGEF_SRC))
        s = re.sub(r'^FormKey: .*$', f'FormKey: {self.F("RecallEffect")}', s, count=1, flags=re.M)
        s = re.sub(r'^EditorID: .*$', 'EditorID: PH_PennyRecallEffect', s, count=1, flags=re.M)
        s = re.sub(r'^Version2: .*\n', '', s, flags=re.M)
        s, n = re.subn(r'^VirtualMachineAdapter:\n(?:  .*\n)+', '\n'.join([
            'VirtualMachineAdapter:', '  Scripts:', '  - Name: PH_PennyRecallEffect', '    Properties:',
            '    - MutagenObjectType: ScriptObjectProperty', '      Name: PennyMark',
            f'      Object: {self.F("ClientMark")}', '    - MutagenObjectType: ScriptObjectProperty',
            '      Name: JobsQuest', f'      Object: {self.F("Jobs")}']
            + sum((['    - MutagenObjectType: ScriptObjectProperty', f'      Name: {name}', f'      Object: {fid}{SK}']
                   for name, fid in TELEPORT_FX), [])) + '\n', s, count=1, flags=re.M)
        assert n == 1
        # the source's condition (a stage of one of Enderal's own quests) has nothing to do with the recall
        s, n = re.subn(r'^Conditions:\n(?:- .*\n|  .*\n)+', '', s, count=1, flags=re.M)
        assert n == 1
        for key in ('Name', 'Description'):
            # localized strings may be folded block scalars with blank lines inside: take every indented/empty line
            s, n = re.subn(rf'^{key}:\n  TargetLanguage: English\n  Values:\n(?:(?:  .*)?\n)+',
                           g.name_block('Teleport to the Honest Penny', key), s, count=1, flags=re.M)
            assert n == 1, key
        s, n = re.subn(r'^(?:Keywords|EquipAbility|ImpactData):.*\n(?:- .*\n)*', '', s, flags=re.M)
        assert n == 3, n
        g.write(f'MagicEffects/{g.fname("PH_PennyRecallEffect", self.F("RecallEffect"))}.yaml', s)
        g.write(f'Spells/{g.fname("PH_PennyRecall", self.F("RecallSpell"))}.yaml', '\n'.join([
            f'FormKey: {self.F("RecallSpell")}', 'EditorID: PH_PennyRecall', g.name_block('Teleport to the Honest Penny')
            .rstrip('\n'), 'BaseCost: 0', 'Flags:', '- ManualCostCalc', '- NoAbsorbOrReflect', 'CastType: FireAndForget',
            'TargetType: Self', 'Effects:', f'- BaseEffect: {self.F("RecallEffect")}', '  Data:', '    Duration: 10']))
        self.penny_scroll()

    def penny_scroll(self):
        """The player's Scroll: Teleport to the Honest Penny (see TELEPORT_SCROLL_SRC): FS's Undercity scroll and its
        effect, copied verbatim with only the target, names, script and value changed."""
        g = self.g
        s = g.read(os.path.join(g.BASE, 'EnderalFS', 'MagicEffects', TELEPORT_MGEF_SRC))
        s = re.sub(r'^FormKey: .*$', f'FormKey: {self.F("ScrollEffect")}', s, count=1, flags=re.M)
        s = re.sub(r'^EditorID: .*$', 'EditorID: PH_PennyScrollEffect', s, count=1, flags=re.M)
        s = re.sub(r'^Version2: .*\n', '', s, flags=re.M)

        def prop(name, obj):
            return ['    - MutagenObjectType: ScriptObjectProperty', f'      Name: {name}', f'      Object: {obj}']
        s, n = re.subn(r'^VirtualMachineAdapter:\n(?:  .*\n)+', '\n'.join(
            ['VirtualMachineAdapter:', '  Scripts:', '  - Name: PH_PennyScrollEffect', '    Properties:']
            + prop('PennyScroll', self.F('Scroll'))
            + prop('TeleportTarget', g.fk(g.REF_IDS['pennysetdown']))
            + sum((prop(name, fid + SK) for name, fid in TELEPORT_REFUSAL), [])) + '\n', s, count=1, flags=re.M)
        assert n == 1
        # the source's condition (stage <= 15 of FS's quest 141761) gates the Undercity scroll, not ours
        s, n = re.subn(r'^Conditions:\n(?:- .*\n|  .*\n)+', '', s, count=1, flags=re.M)
        assert n == 1
        s, n = re.subn(r'^Name:\n  TargetLanguage: English\n  Values:\n(?:(?:  .*)?\n)+',
                       g.name_block('Teleport: The Honest Penny', 'Name'), s, count=1, flags=re.M)
        assert n == 1
        # FS's description is blank lines (a round trip drops them): a real one
        s, n = re.subn(r'^Description:\n  TargetLanguage: English\n  Values:\n(?:(?:  .*)?\n)+',
                       g.name_block("Teleports you to The Honest Penny, the Pathless Hand's hideout.", 'Description'),
                       s, count=1, flags=re.M)
        assert n == 1
        g.write(f'MagicEffects/{g.fname("PH_PennyScrollEffect", self.F("ScrollEffect"))}.yaml', s)

        s = g.read(os.path.join(g.BASE, 'EnderalFS', 'Scrolls', TELEPORT_SCROLL_SRC))
        s = re.sub(r'^FormKey: .*$', f'FormKey: {self.F("Scroll")}', s, count=1, flags=re.M)
        s = re.sub(r'^EditorID: .*$', 'EditorID: PH_PennyScroll', s, count=1, flags=re.M)
        s = re.sub(r'^Version2: .*\n', '', s, flags=re.M)
        s, n = re.subn(r'^Name:\n  TargetLanguage: English\n  Values:\n(?:  - .*\n    .*\n)+',
                       g.name_block('Scroll: Teleport to the Honest Penny', 'Name'), s, count=1, flags=re.M)
        assert n == 1
        s, n = re.subn(r'^Description:\n  TargetLanguage: English\n', '', s, count=1, flags=re.M)   # empty
        assert n == 1
        for key, value in (('Value', SCROLL_VALUE), ('Weight', SCROLL_WEIGHT)):
            s, n = re.subn(rf'^{key}: .*$', f'{key}: {value}', s, count=1, flags=re.M)
            assert n == 1, key
        s, n = re.subn(r'^- BaseEffect: 01E8FB:Enderal - Forgotten Stories\.esm$', f'- BaseEffect: {self.F("ScrollEffect")}',
                       s, count=1, flags=re.M)
        assert n == 1
        assert 'Forgotten Stories.esm' not in s.split('Effects:')[-1], 'the scroll still casts FS\'s effect'
        g.write(f'Scrolls/{g.fname("PH_PennyScroll", self.F("Scroll"))}.yaml', s)

    def packages(self):
        self.package('PkgClientFollow', 'PH_ClientFollow', p3.FOLLOW_SRC, None, self.jail_stage('==', 15))
        self.package('PkgClientPenny', 'PH_ClientPenny', SANDBOX_SRC, self.F('ClientMark'), self.jail_stage('>=', 20))

    # ---------------------------------------------------------------- cells
    def override(self, edid, sources, persistent_blocks, label):
        g = self.g
        text, src = g.winner_cell_text(edid, sources)
        for root in [os.path.join(g.MODS, m) for m in os.listdir(g.MODS)]:
            f = g.cell_file(root, edid)
            assert not f or any(os.path.samefile(os.path.dirname(f), os.path.dirname(s)) for s in [src]) or \
                os.path.normpath(root) in [os.path.normpath(x) for x in sources], (label, 'a list mod edits', edid, root)
        m = re.search(r'Cells[\\/](\d+)[\\/](\d+)[\\/]', src)
        g.group_files(m.group(1), m.group(2))
        cell_fk = re.search(r' - ([0-9A-F]{6})_Skyrim\.esm', src).group(1) + SK
        g.write(f'Cells/{m.group(1)}/{m.group(2)}/{g.fname(edid, cell_fk)}/RecordData.yaml',
                p3.english_name(g.cell_header(text)) + 'Persistent:\n' + ''.join(persistent_blocks))
        return src

    def persistent_copy(self, edid, ref):
        g = self.g
        block = g.ref_block(g.read(g.cell_file(os.path.join(g.BASE, 'Skyrim'), edid)), ref + SK)
        assert 'MajorRecordFlagsRaw' not in block, (edid, ref)
        return block.replace('  Base: ', '  MajorRecordFlagsRaw: 1024\n  SkyrimMajorRecordFlags:\n  - 0x400\n  Base: ', 1)

    def marker(self, local, x, y, z):
        return self.g.placed(local, self.g.XMARKER, x, y, z, 0, True)

    def cells(self):
        g = self.g
        sk, fsroot = os.path.join(g.BASE, 'Skyrim'), os.path.join(g.BASE, 'EnderalFS')
        for edid, cid, ref, _ in HOUSES:
            src = self.override(edid, [sk, fsroot], [self.persistent_copy(edid, ref)], 'heirloom')
            assert os.sep + 'Skyrim' + os.sep in src, (edid, 'FS overrides this house: copy its header instead')
        for (edid, cid, (x, y, z), *_), local in zip(SPOTS, SPOT_IDS):
            nav = []
            for root in (sk, fsroot):
                f = g.cell_file(root, edid)
                if f:
                    nav += g.navmesh(g.read(f))
            assert g.on_navmesh(nav, x, y, z, dz=40), ('contract spot off the navmesh', edid)
            self.override(edid, [sk, fsroot, os.path.join(g.MODS, 'RAO')], [self.marker(local, x, y, z)], 'contract')
        if JAIL_SPOTS:
            self.jail_cell()
        # the prisoners' arrival marker in The Honest Penny: appended to the Penny's file tools/01 wrote
        wing = g.glob.glob(os.path.join(g.ESP, 'Cells', '*', '*', f'{g.PENNY_EDID} - *', 'RecordData.yaml'))
        assert len(wing) == 1
        text = g.read(wing[0])
        x, y, z = CLIENT_MARK
        assert g.on_navmesh(g.navmesh(text), x, y, z, dz=40), 'client mark off the navmesh'
        text, n = re.subn(r'^Temporary:\n', self.marker(ID['ClientMark'], x, y, z) + 'Temporary:\n', text, count=1,
                          flags=re.M)
        assert n == 1
        g.write(os.path.relpath(wing[0], g.ESP), text)

    def jail_cell(self):
        g = self.g
        sk = os.path.join(g.BASE, 'Skyrim')
        nav = g.navmesh(g.read(g.cell_file(sk, PRISON)))
        door = self.persistent_copy(PRISON, JAIL_DOOR)
        blocks = [door]
        # the job's own copy of the cell door (see KEY_SRC): disabled until a jail break runs, an Adept lock CellKey opens
        keyed = door.replace(f'  FormKey: {JAIL_DOOR}{SK}\n', f'  FormKey: {self.F("KeyedDoor")}\n', 1)
        keyed = keyed.replace('  MajorRecordFlagsRaw: 1024\n  SkyrimMajorRecordFlags:\n  - 0x400\n',
                              '  MajorRecordFlagsRaw: 3072\n  SkyrimMajorRecordFlags:\n  - 0x400\n  - InitiallyDisabled\n', 1)
        keyed = keyed.replace('  Placement:\n', '  Lock:\n    Level: Adept\n    Unused: 0x000000\n'
                              f'    Key: {self.F("CellKey")}\n    Unused2: 0x0000000000000000000000\n  Placement:\n', 1)
        assert keyed.count(self.F('KeyedDoor')) == 1 and 'InitiallyDisabled' in keyed and '    Key: ' in keyed
        blocks.append(keyed)
        for (x, y, z), local in zip(JAIL_SPOTS, JAIL_SPOT_IDS):
            assert g.on_navmesh(nav, x, y, z, dz=40), 'prison spot off the navmesh'
            blocks.append(self.marker(local, x, y, z))
        assert not g.cell_file(os.path.join(g.BASE, 'EnderalFS'), PRISON)
        self.override(PRISON, [sk], blocks, 'jail')

    # ---------------------------------------------------------------- quests
    def job_quest(self, t, key, edid, name, objs):
        q = self.F(key)
        tt = [f'FormKey: {q}', f'EditorID: {edid}', self.g.name_block(name).rstrip('\n'), 'Flags: []',
              'Priority: 70', 'Type: SideQuest']
        if key == 'Panic':
            tt += ['TextDisplayGlobals:', f'- {self.F("PanicGoal")}', f'- {self.F("PanicCount")}']
        tt += ['Stages:']
        for idx, log, sflags in STAGES[key]:
            other = [f for f in sflags if f != 'CompleteQuest']
            tt += [f'- Index: {idx}'] + (['  Flags:'] + [f'  - {f}' for f in other] if other else [])
            if log:
                tt += ['  LogEntries:', '  - Flags:' + (' []' if 'CompleteQuest' not in sflags else ''),
                       *(['    - CompleteQuest'] if 'CompleteQuest' in sflags else []),
                       '    Entry:', '      TargetLanguage: English', f'      Value: {self.g.quoted(log)}']
        tt += ['Objectives:']
        for idx, text, target in objs:
            tt += [f'- Index: {idx}', '  Flags: []', '  DisplayText:', '    TargetLanguage: English',
                   f'    Value: {self.g.quoted(text)}']
            if target is not None:
                tt += ['  Targets:', f'  - AliasID: {target}', '    Flags: []']
        aliases = [self.alias(0, 'Prisoner' if key == 'Jail' else 'Target', optional=True,
                              packages=[self.F('PkgClientFollow'), self.F('PkgClientPenny')] if key == 'Jail' else ()),
                   self.alias(1, 'Halfcrown', forced=self.npc_refs['Halfcrown'])]
        if key == 'Heirloom':
            aliases.append(self.alias(2, 'Heirloom', quest_object=True))   # PH_JobsQuest.ProtectHeirloom fills it
        tt += [f'NextAliasID: {len(aliases)}', 'Aliases:'] + [ln for a in aliases for ln in a]
        self.g.write(f'Quests/{self.g.fname(edid, q)}.yaml', '\n'.join(tt))

    def props_int(self, name, values):
        return ['    - MutagenObjectType: ScriptIntListProperty', f'      Name: {name}', '      Data:'] + \
               [f'      - {v}' for v in values]

    def props_float(self, name, values):
        return ['    - MutagenObjectType: ScriptFloatListProperty', f'      Name: {name}', '      Data:'] + \
               [f'      - {v}' for v in values]

    def quests(self):
        g, P, L = self.g, self.prop, self.props_list
        objs = objectives()
        for t, key, edid, name in JOBS:
            self.job_quest(t, key, edid, name, objs[key])
        cb = self.client_barks
        props = (P('PlayerRef', g.PLAYER_REF) + P('HalfcrownRef', self.npc_refs['Halfcrown'])
                 + P('GuildFaction', self.fk(g.ID['GuildFaction'])) + P('ArkCrime', ARK_CRIME) + P('UCCrime', UC_CRIME)
                 + P('Gold', GOLD) + P('GameDaysPassed', GAME_DAYS) + P('TrialDone', self.fk(g.ID['TrialDone']))
                 + sum((P(n, self.F(n)) for n in ('JobsDone', 'JobActive', 'JobResult', 'JobReady', 'NextJob',
                                                  'NextVariant', 'JobSeen', 'PanicCount', 'PanicGoal', 'ScrollPrice',
                                                  'ScrollSold')), [])
                 + L('JobQuests', [self.F('Jobs')] + [self.F(j[1]) for j in JOBS])
                 + L('JobStates', [self.F('JobActive')] + [self.F(f'JobState{t}') for t in range(1, 6)])
                 + L('JobSeens', [self.F('JobActive')] + [self.F(f'JobSeen{t}') for t in range(1, 6)])
                 + L('RankLines', self.rank_topics) + self.props_int('RankAt', RANK_AT)
                 + self.props_int('RankPay', RANK_PAY) + self.props_float('TypePay', TYPE_PAY)
                 + L('HeirloomChests', [h[2] + SK for h in HOUSES]) + L('Heirlooms', [self.fk(i) for i in HEIRLOOM_IDS])
                 + L('EvidenceTargets', [t[0] + SK for t in TARGETS])
                 + L('EvidenceItems', [self.fk(i) for i in EVIDENCE_IDS])
                 + L('ContractSpots', [self.fk(i) for i in SPOT_IDS])
                 + L('ContractMarks', [self.fk(MARK_IDS[s[3]]) for s in SPOTS])
                 + self.props_int('ContractGuards', [s[4] for s in SPOTS]) + P('ThugBase', self.fk(MARK_IDS['Thug']))
                 + L('Quarters', [q[0] + SK for q in QUARTERS])
                 + L('JailSpots', [self.fk(i) for i in list(JAIL_SPOT_IDS)[:len(JAIL_SPOTS)]])
                 + L('Clients', [self.fk(c[1]) for c in CLIENTS])
                 + P('PrisonCell', PRISON_FK) + P('HonestPennyCell', g.PENNY_CELL_FK) + P('JailDoor', JAIL_DOOR + SK)
                 + P('KeyedCellDoor', self.F('KeyedDoor')) + P('CellKey', self.F('CellKey')) + P('KeyGuard', KEY_GUARD)
                 + P('EscapeeFaction', self.F('EscapeeFaction')) + P('GuardFaction', ARK_GUARD_FACTION)
                 + P('SecretLever', SECRET_LEVER) + P('SecretDoor', SECRET_DOOR) + P('NQMael', NQ_MAEL)
                 + P('NQDijaam', NQ_DIJAAM)
                 + P('PennyMark', self.F('ClientMark')) + P('PennyTeleportScroll', self.F('Scroll'))
                 + P('RecallSpell', self.F('RecallSpell'))
                 + sum((P('Bark' + n, cb[n]) for n in CLIENT_BARKS), []))
        q = self.F('Jobs')
        t = [f'FormKey: {q}', 'EditorID: PH03_Jobs', 'VirtualMachineAdapter:', '  Scripts:', '  - Name: PH_JobsQuest',
             '    Properties:'] + props + ["  FileName: ''", '  Aliases:', '  - Property:', "      Name: ''",
                                         f'      Object: {q}', '      Alias: 0', '    Scripts:',
                                         '    - Name: PH_TrapdoorAlias',
                                         g.name_block('The Pathless Hand: Jobs').rstrip('\n'),
                                         'Flags:', '- StartGameEnabled', 'Priority: 70', 'Type: Misc',
                                         'TextDisplayGlobals:', f'- {self.F("ScrollPrice")}', 'NextAliasID: 1',
                                         'Aliases:'] + self.alias(0, 'PrisonTrapdoor', forced=TRAPDOOR)
        g.write(f'Quests/{g.fname("PH03_Jobs", q)}.yaml', '\n'.join(t))


REF_CELLS = sorted({h[0] for h in HOUSES} | {t[1] for t in TARGETS} | {s[0] for s in SPOTS} | {PRISON})


def build(g, refs, npc_refs):
    p = Phase4(g, refs, npc_refs)
    p.records()
    p.dialogue()
    p.packages()
    p.cells()
    p.quests()
    return p.manifest
