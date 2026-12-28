"""The Pathless Hand: the Penny Ring, a small fist-fighting club in The Honest Penny's back room (the copied False Dog's
storage room: its clothesline, crates and SureAI's "Bets of the night" board, `_00E_UndercityPromotionPlaylist`).
Curator's request (2026-11-30): "a small boxing fight club with 2 guys brawling and some patrons around, have there be
a ring leader who takes bets and can also sign you up to fist fight"; "keep access to Halfcrown clear still".

Called by 01-build-hideout.py: `penny_refs()` from its cells() (the Penny's cell file is written there), `build()` after
the jobs. Everything here is new: records 0xE00-0xE3F, dialogue 0xE40-0xE7F (the Penny copy's allocator now stops at
0xE00; phase 5 keeps 0x9E0+ and 0xE80+). The ring room's markers, new patrons and their packages: 0xF40-0xF5A (0xF44, the chair, retired)
(ringroom.py has 0xF00-0xF2C).

- The ring (2026-12-04, curator: "the fighters often miss and hit other NPCs watching the fight / Tobin seems to win
  everytime ... a further attaching room from the highlighted area ... a Boxing Ring that has a small step to access
  and has the 2 fighters in ... people watching all around it"): the back room's east wall moved 512 east, a new room
  between, and a raised ring in it, built by tools/ringroom.py (Skyrim's stockade deck, posts and ropes on three
  sides, the open west side reached by a half-height step, its own navmesh). The corners and FIGHT marks stand on the
  deck (CORNERS, FIGHT_GAP), seven patrons on the floor all round it (SPOTS), ghosts like the fighters, so a real
  (Precision) punch that misses passes through them. The first floor ring (2026-11-30, a 100-unit circle beside the
  walk to Halfcrown, LANE) is gone; its markers retired (RETIRED).
- Two brawlers, Hagen "the Anvil" and Little Tobin (Ark harbour workers as Traits templates, Skyrim's Ragged Trousers,
  essential, no weapon, Foolhardy: never flee), wait in their corners and fight bout after bout while the player is in
  the Penny (curator 2026-11-30: "when one gets knocked into downstate they both get up and have a 15 second break and
  then repeat"): PH_RingQuest starts combat between them; when one bleeds out (essential) both are healed at once and
  the next bout's "fight!" comes BREAK s after the knockdown; Wexley Bell, the ring leader, announces it.
- How they fight: a scripted bout, no combat AI. StartCombat had them chase each other round the tavern (third
  test); SureAI's UseWeapon pit-fight package (FS NQR01's `043C0C`) left them standing at full health (fourth test:
  UseWeapon wants a weapon). While PH_RingFighting = 1 (set at the bout's start) each walks to his FIGHT mark, 36 from
  the ring's centre facing the other, on a hold-and-travel package with Weapon Drawn (fists up). Sixth build (fifth
  test, 2026-12-04: single punches, then staring; nobody ever went down; repositioning jumps): PH_RingQuest throws
  COMBOS of 2-4 punches (`attackStart` again just after each hit lands), lands each on the attacker's `HitFrame`
  animation event (a timer if none comes) and only within reach and in front, a quarter of the combos blocked;
  health regeneration is off for the bout (it outhealed 51 punches); the fighters share PH_RingFighterFaction
  (allied to itself) and ignore friendly hits, so no punch starts real combat (eight did), and the mid-bout MoveTo
  snaps are gone (only a fighter more than 400 from his mark is set back). Seventh build (sixth test, 2026-12-04:
  "barely register hits ... use the dodge animation which takes them far out of the fight"): FHR's NPC fist set
  (Brawler - NPC Addon) turns a punch into a side step 25% a side (FHRDirectionalFrequency's rate; FHR's own is 10%)
  and into a back step when the target attacks; the side "light attack" is a feint, a step with a `FakeHit` and no
  swing at all. The script casts FHR's own `NPCDirectionalCooldownSpell 0008B9:For Honor Balance Patch.esp` on the
  attacker before each punch: its cooldown effects are what FHR's side/back submods check, inactive ones included.
  The light punches carry `FakeHit`, not `HitFrame` (only one light clip and the power attacks have it), so a punch
  lands on the swing's `FakeHit`/`HitFrame`; each landed punch plays a punch sound (SOUN PunchSound / PunchHeavy:
  Skyrim's WPNImpactUnarmedVsFlesh / FXMeleePunchLarge) and flinches the victim; a combo starts only with the two
  within 115 and stops when the victim is knocked out of reach.
  Fifteenth build (2026-12-04, curator: "fights are still slow, rigid and not fluid", "the fighters should block when
  they can and combo when attacking"): the combat AI fights the bout (PH_RingQuest `UseCombatAI`), as SureAI's own
  Bash Hole pit fighters do; PH_RingBrawlStyle is a verbatim csHumanMeleeLvl7 and PH_RingFighterFaction is no longer
  allied to itself. The script only scores each man's swings, through the other's guard, and presses combos.
- Wexley stands by the ring's step (curator 2026-12-04, with a screenshot: "Move Wexley to stand up here instead
  of the woman, remove that chair now"): on the step's south side, facing the ring (WEXLEY_SPOT, PatronE's old
  marker; she moved north-west of the ring), on his sandbox in a 32-unit radius. Earlier the same day he sat on a
  common chair at the bar's end (curator: "often gets in the way of the fighters ... sat down near the fighters by
  the end of the bar"; chair 0xF44, then SureAI's `_DefaultSitLinkedRef 0DD723` before his sandbox): gone.
- The fighters fight in F2's fist set (curator 2026-12-04: "give the fighters the F2 stance moveset"): the Stance
  Overlays' Mid-stance gates also take PH_RingFighterFaction members (src/StanceMovesets stance_sources.py
  `npc_factions`), so Hagen and Tobin play Skyrim Martial Arts - Muay Thai (punches, elbows, knees, kicks).
- Bets: Wexley's "I'd like to place a bet." -> a fighter -> 50 / 100 / 250 pennies, any time without a bet on; once the
  talk is over the screen fades to black, a running bout is called off, both are set in their corners healed and the
  bet's match starts as it fades back in (curator: "When you bet on a fight it fades to black and the match starts").
  A winner pays double. "Sign me up for a fight." -> a fighter -> Enderal's own brawl (`_00E_BrawlControl.Brawl`,
  SureAI's DGIntimidateQuest 11A493: our BrawlFixes fork guards its framework-hit teardown), calling off a running
  bout: a 100-penny purse.
- Packages: SureAI's `_DefaultSandboxEditorLocation256 09361E` copied onto each one's spot with a small radius (no
  eating, sleeping, sitting or furniture; low energy). Hold-position packages kept the talk from ever opening: the
  first two tests found Wexley, Hagen and Tobin silent, as the hideout's first tests did with Tilda, Odo and Benno.
- Wexley, Hagen and Tobin carry PH_RingActor, which logs each activation.
- Seven patrons on SureAI's Fat Leoran spectator packages (applause, crossed arms, drinking), each on its own spot
  round the ring (three until the ring room).
All lines are in dialogue/lines.csv (PH08_*), recorded by the curator; tools/03-install-voice.py --silent gives the
unrecorded ones a silent .fuz of their reading time.
"""
import math
import os
import re

import phase3_intro as p3
import ringroom

SK = ':Skyrim.esm'
FS = ':Enderal - Forgotten Stories.esm'

ID = dict(Ring=0xE00, Wexley=0xE01, Hagen=0xE02, Tobin=0xE03, PatronA=0xE04, PatronB=0xE05, PatronC=0xE06,
          WexleyRef=0xE08, HagenRef=0xE09, TobinRef=0xE0A, PatronARef=0xE0B, PatronBRef=0xE0C, PatronCRef=0xE0D,
          PkgHagen=0xE20, PkgTobin=0xE21, PkgWexley=0xE22, PkgPatronA=0xE23, PkgPatronB=0xE24, PkgPatronC=0xE25,
          State=0xE28, BetOn=0xE29, Bet=0xE2A, Wins=0xE2B, BrawlStyle=0xE2C, Fighting=0xE2D,
          BattleHagen=0xE2E, BattleTobin=0xE2F, FighterFaction=0xE32, PunchSound=0xE34, PunchHeavy=0xE35,
          # the ring room (2026-12-04): every marker and the chair on new FormIDs (a save keeps a placed ref where an
          # earlier build had it); PH_RingQuest reads 0xF40-0xF43 by FormID
          CornerHagen=0xF40, CornerTobin=0xF41, FightHagen=0xF42, FightTobin=0xF43,
          SpotA=0xF45, SpotB=0xF46, SpotC=0xF47, SpotD=0xF48, SpotE=0xF49, SpotF=0xF4A, SpotG=0xF4B,
          PatronD=0xF4C, PatronE=0xF4D, PatronF=0xF4E, PatronG=0xF4F,
          PatronDRef=0xF50, PatronERef=0xF51, PatronFRef=0xF52, PatronGRef=0xF53,
          PkgPatronD=0xF54, PkgPatronE=0xF55, PkgPatronF=0xF56, PkgPatronG=0xF57, SpotH=0xF58,
          # the fight itself (thirteenth build, 2026-12-04): hold where he stands while PH_RingFighting = 2
          HoldHagen=0xF59, HoldTobin=0xF5A)
# retired with the floor ring (never reuse): corners 0xE10-0xE11, Wexley's spot 0xE12, spots 0xE13-0xE15, rug, light
# and hay 0xE16-0xE18, FIGHT marks 0xE30-0xE31, Wexley's chair 0xE33; with the ring room's chair (2026-12-04,
# curator: Wexley stands by the step) 0xF44
RETIRED = [0xE10, 0xE11, 0xE12, 0xE13, 0xE14, 0xE15, 0xE16, 0xE17, 0xE18, 0xE30, 0xE31, 0xE33, 0xF44]
assert not set(RETIRED) & set(ID.values())
DIALOG = (0xE40, 0xE80)
QUEST_EDID = 'PH08_Ring'

# ---------------------------------------------------------------- the room (Penny coordinates, floor -200)
RING = ringroom.RING                      # the ring's centre on its deck (tools/ringroom.py)
RING_TOP = ringroom.RING_TOP              # the deck's top
# the walk to Halfcrown: the room's west opening from the common room -> Bram's antechamber door (navmesh 96-99)
LANE = ((1080.0, -300.0), (1235.0, -576.0))
LANE_CLEAR = 60.0          # nothing of ours nearer the walk than this (people)
CORNERS = {'Hagen': (315.0, 60.0), 'Tobin': (135.0, 60.0)}   # on the deck: (angle from the centre, 0 = +Y; distance)
# the crowd all round the ring, on the floor, facing it (patron, spot): west either side of the step, two on the north
# and two on the south side, one on the east between the stacked chairs and the crates
SPOTS = [('PatronA', 'SpotA', (1400.0, -195.0)), ('PatronE', 'SpotH', (1505.0, -125.0)),
         ('PatronB', 'SpotB', (1625.0, -125.0)), ('PatronF', 'SpotF', (1745.0, -125.0)),
         ('PatronC', 'SpotC', (1625.0, -515.0)), ('PatronG', 'SpotG', (1745.0, -515.0)),
         ('PatronD', 'SpotD', (1895.0, -312.0))]
# Wexley stands by the step's south side, facing the ring (curator 2026-12-04, with a screenshot: "Move Wexley to stand
# up here instead of the woman, remove that chair now"): PatronE's old spot and marker; she moved to SpotH, north-west
# of the ring. He sandboxes in a small radius round it: a HoldPosition package would stop the talk (second test).
WEXLEY_SPOT = ('SpotE', (1400.0, -445.0))
WEXLEY_RADIUS = 32
XMARKER = '000034' + SK                   # XMarkerHeading

# ---------------------------------------------------------------- the cast (Enderal's own Ark NPCs as Traits templates)
WEXLEY_TEMPLATE = '0C2E28' + SK           # _00E_CapitalCityHerold: Ark's town crier, for a ring announcer
HAGEN_TEMPLATE = '0C68BC' + SK            # _00E_CapitalCityHarbourWorker01
TOBIN_TEMPLATE = '0C68C0' + SK            # _00E_CapitalCityHarbourWorker02
PATRONS = [('PatronA', '0B5773' + SK, 'Applaud'),        # CapitalCitySHUPAGWorker02
           ('PatronB', '0B5778' + SK, 'CrossedArms'),    # CapitalCitySHUPAGWorker04
           ('PatronC', '148903' + SK, 'Drinking'),       # _00E_CapitalCityHarbourWorker05 (a woman)
           ('PatronD', '0B5771' + SK, 'Applaud'),        # CapitalCitySHUPAGWorker01 (2026-12-04: the ring room)
           ('PatronE', '0B577A' + SK, 'CrossedArms'),    # CapitalCitySHUPAGWorker05 (a woman)
           ('PatronF', '0B5776' + SK, 'Drinking'),       # CapitalCitySHUPAGWorker03
           ('PatronG', '148906' + SK, 'Applaud')]        # _00E_CapitalCityHarbourWorker03
FIGHTER_OUTFIT = '0A1984' + SK            # PrisonerPantsOutfit: Skyrim's Ragged Trousers 08F19A, bare-chested
SPECTATE_SRC = {'Applaud': 'Ark_FatLeoranSpectators_Applaud - 002D53_Enderal - Forgotten Stories.esm.yaml',
                'CrossedArms': 'Ark_FatLeoranSpectators_ListenCrossedArms - 002D55_Enderal - Forgotten Stories.esm.yaml',
                'Drinking': 'Ark_FatLeoranSpectators_ListenDrinking - 002D56_Enderal - Forgotten Stories.esm.yaml'}

GOLD = '00000F' + SK
BRAWL_QUEST = '11A493' + SK               # DGIntimidateQuest: Enderal's brawl (stage 15 opponent down, 180 player down)
BETS = [(3, 50), (4, 100), (5, 250)]      # (PH_TIF_Ring step, pennies)
PURSE = 100
BREAK = 15                                # s from a knockdown to the next bout's "fight!"; PH_RingQuest.Break
LEASH = 250                               # a fighter this far from his corner mid-bout is sent back; PH_RingQuest.Leash
SANDBOX_SRC = '_DefaultSandboxEditorLocation256 - 09361E_Skyrim.esm.yaml'
FIGHT_GAP = 36.0                          # each fighter's FIGHT mark this far from the ring's centre, facing the other
STYLE_SRC = 'csHumanMeleeLvl7 - 0E6C50_Skyrim.esm.yaml'   # fifteenth build (was csHumanMeleeLvl1, stripped)


def spot(angle, dist):
    a = math.radians(angle)
    return RING[0] + dist * math.sin(a), RING[1] + dist * math.cos(a)


def lane_distance(x, y):
    (ax, ay), (bx, by) = LANE
    dx, dy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)))
    return math.dist((x, y), (ax + t * dx, ay + t * dy))


def penny_refs(g, nav):
    """The ring's people and marks for The Honest Penny's cell file (persistent blocks), checked against its navmesh:
    the fighters' corners and FIGHT marks on the deck (tools/ringroom.py builds the ring and its navmesh), the crowd
    on the floor round it, Wexley standing by the step."""
    fk = g.fk
    floor = g.FLOOR

    def stands(x, y, z, room=25):          # on the navmesh with room to stand (25 all round)
        return all(g.on_navmesh(nav, x + room * math.cos(k * math.pi / 4), y + room * math.sin(k * math.pi / 4), z,
                                dz=15) for k in range(8)) and g.on_navmesh(nav, x, y, z, dz=15)

    def facing(x, y):
        return math.atan2(RING[0] - x, RING[1] - y) % (2 * math.pi)

    out, taken = [], []
    # the fighters: their corners on the deck, their FIGHT marks FIGHT_GAP either side of its centre
    for who, (angle, dist) in CORNERS.items():
        x, y = spot(angle, dist)
        assert stands(x, y, RING_TOP, 20), ('corner off the deck', who)
        face = facing(x, y)
        out.append(g.placed(ID[f'Corner{who}'], XMARKER, round(x, 2), round(y, 2), RING_TOP, math.degrees(face), True,
                            '  IsIgnoredBySandbox: True\n'))
        out.append(f'- MutagenObjectType: PlacedNpc\n  FormKey: {fk(ID[who + "Ref"])}\n  MajorRecordFlagsRaw: 1024\n'
                   f'  SkyrimMajorRecordFlags:\n  - 0x400\n'
                   f'  VirtualMachineAdapter:\n    Scripts:\n    - Name: PH_RingActor\n  Base: {fk(ID[who])}\n'
                   f'  Placement:\n    Position: {x:.2f}, {y:.2f}, {RING_TOP}\n    Rotation: 0, 0, {face:.6f}\n')
        mx, my = spot(angle, FIGHT_GAP)
        assert stands(mx, my, RING_TOP, 20), ('FIGHT mark off the deck', who)
        out.append(g.placed(ID[f'Fight{who}'], XMARKER, round(mx, 2), round(my, 2), RING_TOP,
                            math.degrees(facing(mx, my)), True, '  IsIgnoredBySandbox: True\n'))
        taken.append((x, y))
        print(f'  Penny Ring: {who}\'s corner at {x:.0f}, {y:.0f} on the deck, his FIGHT mark at {mx:.0f}, {my:.0f}')
    # the crowd
    deck = (RING[0] + ringroom.DECK_X[0], RING[0] + ringroom.DECK_X[1], RING[1] - ringroom.DECK_Y,
            RING[1] + ringroom.DECK_Y)
    for npc_key, spot_key, (x, y) in SPOTS:
        assert stands(x, y, floor), ('no room to stand', npc_key)
        assert lane_distance(x, y) >= LANE_CLEAR, ('in the walk to Halfcrown', npc_key)
        edge = math.hypot(max(deck[0] - x, 0, x - deck[1]), max(deck[2] - y, 0, y - deck[3]))
        assert edge >= 40, ('too near the ring for a stray punch', npc_key, edge)
        assert all(math.dist((x, y), t) >= 60 for t in taken), ('crowded', npc_key)
        taken.append((x, y))
        face = facing(x, y)
        out.append(g.placed(ID[spot_key], XMARKER, x, y, floor, math.degrees(face), True,
                            '  IsIgnoredBySandbox: True\n'))
        out.append(f'- MutagenObjectType: PlacedNpc\n  FormKey: {fk(ID[npc_key + "Ref"])}\n  MajorRecordFlagsRaw: 1024\n'
                   f'  SkyrimMajorRecordFlags:\n  - 0x400\n  Base: {fk(ID[npc_key])}\n'
                   f'  Placement:\n    Position: {x:.2f}, {y:.2f}, {floor}\n    Rotation: 0, 0, {face:.6f}\n')
        print(f'  Penny Ring: {npc_key} at {x:.0f}, {y:.0f}, {edge:.0f} from the ring\'s deck')
    # Wexley: standing by the step's south side, facing the ring (no chair since 2026-12-04)
    spot_key, (wx, wy) = WEXLEY_SPOT
    assert stands(wx, wy, floor, WEXLEY_RADIUS) and lane_distance(wx, wy) >= LANE_CLEAR, 'Wexley\'s spot'
    edge = math.hypot(max(deck[0] - wx, 0, wx - deck[1]), max(deck[2] - wy, 0, wy - deck[3]))
    assert edge >= 40 and all(math.dist((wx, wy), t) >= 60 for t in taken), ('Wexley\'s spot', edge)
    face = facing(wx, wy)
    out.append(g.placed(ID[spot_key], XMARKER, wx, wy, floor, math.degrees(face), True,
                        '  IsIgnoredBySandbox: True\n'))
    out.append(f'- MutagenObjectType: PlacedNpc\n  FormKey: {fk(ID["WexleyRef"])}\n  MajorRecordFlagsRaw: 1024\n'
               f'  SkyrimMajorRecordFlags:\n  - 0x400\n'
               f'  VirtualMachineAdapter:\n    Scripts:\n    - Name: PH_RingActor\n'
               f'  Base: {fk(ID["Wexley"])}\n'
               f'  Placement:\n    Position: {wx:.2f}, {wy:.2f}, {floor}\n    Rotation: 0, 0, {face:.6f}\n')
    print(f'  Penny Ring: Wexley stands at {wx:.0f}, {wy:.0f}, {edge:.0f} from the ring\'s deck')
    return out


def hold_still_package(g, form_key, edid, marker, conds):
    """Stand still where he is, fists up, while `conds` hold: Skyrim's MQ07a_SC9_ShootHoldPosition (template
    HoldPosition 0503D0, one HoldPosition procedure, no travel) with its keyword location on `marker` (512), walking
    speed, no Combat override, Weapon Drawn. An NPC on it cannot be talked to (the hideout's first cast): only the
    fight uses it."""
    a = g.read(os.path.join(g.BASE, 'Skyrim', 'Packages', 'MQ07a_SC9_ShootHoldPosition - 10A6D5_Skyrim.esm.yaml'))
    for pat, rep in ((r'^FormKey: .*$', f'FormKey: {form_key}'),
                     (r'^EditorID: .*\n', f'EditorID: {edid}\nFlags:\n- WeaponDrawn\n'),
                     (r'^InterruptOverride: Combat\n', ''), (r'^PreferredSpeed: Run$', 'PreferredSpeed: Walk'),
                     (r'^      Target:\n        MutagenObjectType: LocationKeyword\n      Radius: 64\n',
                      f'      Target:\n        MutagenObjectType: LocationTarget\n        Link: {marker}\n      Radius: 512\n')):
        a, n = re.subn(pat, rep, a, count=1, flags=re.M)
        assert n == 1, (edid, pat)
    assert 'PackageTemplate: 0503D0:Skyrim.esm' in a and '\nConditions:' not in a and a.count('\nFlags:\n') == 1
    return a.rstrip('\n') + '\nConditions:\n' + '\n'.join(conds) + '\n'


class Ring(p3.Phase3):
    def __init__(self, g, refs, npc_refs):
        super().__init__(g, refs, npc_refs)
        self.ids = g.Ids(*DIALOG)

    def F(self, name):
        return self.fk(ID[name])

    def npc_fk(self, who):
        return self.F(who)

    def is_npc(self, who):
        return self.cond(['MutagenObjectType: GetIsReferenceConditionData', f'Target: {self.F(who + "Ref")}'], 1)

    def note(self, files, texts, quest, topic_edid, info_local, npc):
        for n, (f, t) in enumerate(zip(files, texts), 1):
            self.manifest.append({'file': f, 'npc': npc, 'quest': QUEST_EDID, 'topic': topic_edid,
                                  'info': '%08X' % info_local, 'response': n, 'text': t})

    def gv(self, key, value, op='=='):
        return self.cond(['MutagenObjectType: GetGlobalValueConditionData', f'Global: {self.F(key)}'], value, op)

    def gold(self, amount):
        return self.cond(['MutagenObjectType: GetItemCountConditionData', 'RunOnType: Reference',
                          f'Reference: {self.g.PLAYER_REF}', f'ItemOrList: {GOLD}'], amount, '>=')

    # ---------------------------------------------------------------- records
    def records(self):
        g = self.g
        self.npc_copy(WEXLEY_TEMPLATE, 'Wexley', 'PH_Wexley', 'Wexley Bell', [], [self.F('PkgWexley')],
                      None, 'Average', 'Unaggressive', True, False, no_respawn=True)
        for key, template in (('Hagen', HAGEN_TEMPLATE), ('Tobin', TOBIN_TEMPLATE)):
            self.npc_copy(template, key, f'PH_{key}', 'Hagen the Anvil' if key == 'Hagen' else 'Little Tobin',
                          [self.F('FighterFaction')],
                          [self.F(f'Hold{key}'), self.F(f'Battle{key}'), self.F(f'Pkg{key}')], FIGHTER_OUTFIT,
                          'Foolhardy', 'Unaggressive',
                          True, False, no_respawn=True)
        for key, template, _ in PATRONS:
            self.npc_copy(template, key, f'PH_Ring{key}', 'Patron', [], [self.F(f'Pkg{key}')], None,
                          'Brave', 'Unaggressive', True, True, no_respawn=True)
        # nobody in the club joins a fight for anyone (npc_copy writes HelpsAllies): a stray blow stays between two
        for key in ['Wexley', 'Hagen', 'Tobin'] + [p[0] for p in PATRONS]:
            path = os.path.join(g.ESP, 'Npcs', g.fname(f'PH_{key}' if key in ('Wexley', 'Hagen', 'Tobin')
                                                         else f'PH_Ring{key}', self.F(key)) + '.yaml')
            s = g.read(path)
            s, n = re.subn(r'^  Assistance: HelpsAllies$', '  Assistance: HelpsNobody', s, flags=re.M)
            assert n == 1, key
            if key == 'Wexley':               # Ark's crier is a ghost (untouchable); the ring leader need not be
                s, n = re.subn(r'^  - IsGhost\n', '', s, flags=re.M)
                assert n == 1, 'Wexley IsGhost'
            if key.startswith('Patron') and not re.search(r'^  - IsGhost$', s, re.M):
                # the crowd is untouchable: a fighter's real (Precision) punch passed into the patrons it missed and
                # hit them (eighth test, 2026-12-04)
                s, n = re.subn(r'^(Configuration:\n  Flags:\n)', r'\1  - IsGhost\n', s, count=1, flags=re.M)
                assert n == 1, (key, 'IsGhost')
            if key in ('Hagen', 'Tobin'):     # the ring's style (a verbatim csHumanMeleeLvl7 since the fifteenth build)
                assert not re.search(r'^CombatStyle: ', s, re.M), key
                s, n = re.subn(r'^(HairColor: .*\n)', r'\1CombatStyle: ' + self.F('BrawlStyle') + '\n', s,
                               count=1, flags=re.M)
                assert n == 1, (key, 'CombatStyle')
            g.write(os.path.relpath(path, g.ESP), s)
        # PH_RingBrawlStyle: Skyrim's csHumanMeleeLvl7 verbatim (offensive 0.92, defensive 0.77, circling, fallback,
        # Dueling). Fifteenth build (2026-12-04, curator: "fights are still slow, rigid and not fluid", "the fighters
        # should block when they can and combo when attacking"): the bout is fought by the combat AI, as SureAI's own
        # Bash Hole pit fighters are (`_00E_FS_NQR01_PitFighterSC`: StartCombat at the other, ghosts, csThalmorMeleeDual,
        # a navcut pen); the ring is the pen. Until then this was csHumanMeleeLvl1 minus blocking, circling and
        # fallback, made for the scripted bouts after the third test's chase round the tavern (no ring then).
        # Sixteenth build (fifteenth test: "now they don't fight at all, just move around each other"; log: three
        # swings in the first 5 s, then 25 s of circling 60-128 apart, both still in combat with each other): no
        # Dueling, no circling or fallback, offensive 1.0, avoid-threat 0 - a duelist holds at his distance waiting for
        # an opening, and two of them wait for each other. The Fog Wood's gods stalled the same way (FogWood tools/07
        # AGGRESSIVE). Defensive stays at 0.6: they still raise a guard (curator: "block when they can")
        s = g.read(os.path.join(g.BASE, 'Skyrim', 'CombatStyles', STYLE_SRC))
        for pat, rep in ((r'^FormKey: .*$', f'FormKey: {self.F("BrawlStyle")}'),
                         (r'^EditorID: .*$', 'EditorID: PH_RingBrawlStyle'),
                         (r'^Version2: .*\n', ''),
                         (r'^OffensiveMult: 0\.92(?=\r?$)', 'OffensiveMult: 1'),
                         (r'^DefensiveMult: 0\.77(?=\r?$)', 'DefensiveMult: 0.6'),
                         (r'^AvoidThreatChance: 0\.2(?=\r?$)', 'AvoidThreatChance: 0'),
                         (r'^  CircleMult: 0\.73(?=\r?$)', '  CircleMult: 0'),
                         (r'^  FallbackMult: 0\.41(?=\r?$)', '  FallbackMult: 0'),
                         (r'^  StalkTime: 0\.2(?=\r?$)', '  StalkTime: 0'),
                         (r'^Flags:\r?\n- Dueling(\r?\n)?', '')):
            s, n = re.subn(pat, rep, s, count=1, flags=re.M)
            assert n == 1, ('PH_RingBrawlStyle', pat)
        assert 'Dueling' not in s and 'PowerAttackBlockingMult: 3.2' in s
        g.write(f'CombatStyles/{g.fname("PH_RingBrawlStyle", self.F("BrawlStyle"))}.yaml', s)
        # the fighters' own faction: the Stance Overlays read its membership (Muay Thai). Not allied to itself since the
        # fifteenth build: the bout is real combat now (SureAI's two pit fighters share no faction at all); the
        # alliance (fifth test) kept stray real punches from starting combat during the scripted bouts
        g.write(f'Factions/{g.fname("PH_RingFighterFaction", self.F("FighterFaction"))}.yaml', '\n'.join([
            f'FormKey: {self.F("FighterFaction")}', 'EditorID: PH_RingFighterFaction', 'Flags: []']))
        # a scripted punch makes no sound of its own (sixth test): Skyrim's fist-on-flesh impact and its large punch
        for key, edid, sndr in (('PunchSound', 'PH_RingPunchSound', '0C190D' + SK),      # WPNImpactUnarmedVsFlesh
                                ('PunchHeavy', 'PH_RingPunchHeavySound', '0AF664' + SK)):  # FXMeleePunchLarge
            g.write(f'SoundMarkers/{g.fname(edid, self.F(key))}.yaml', '\n'.join([
                f'FormKey: {self.F(key)}', f'EditorID: {edid}', 'FormVersion: 43', f'SoundDescriptor: {sndr}']))
        for key, edid in (('State', 'PH_RingState'), ('BetOn', 'PH_RingBetOn'), ('Bet', 'PH_RingBet'),
                          ('Wins', 'PH_RingWins'), ('Fighting', 'PH_RingFighting')):
            g.write(f'Globals/{g.fname(edid, self.F(key))}.yaml', '\n'.join([
                'MutagenObjectType: GlobalShort', f'FormKey: {self.F(key)}', f'EditorID: {edid}', 'Data: 0']))

    def packages(self):
        g = self.g
        # SureAI's sandbox on each one's spot (a hold-position package kept the talk from ever opening, 2026-11-30):
        # no eating, sleeping, sitting or special furniture, low energy, so they mostly stand there
        for key, marker, edid, radius in (('PkgHagen', 'CornerHagen', 'PH_RingHagenCorner', 28),   # on the deck
                                          ('PkgTobin', 'CornerTobin', 'PH_RingTobinCorner', 28),
                                          ('PkgWexley', WEXLEY_SPOT[0], 'PH_RingWexleySpot', WEXLEY_RADIUS)):
            s = g.read(os.path.join(g.BASE, 'Skyrim', 'Packages', SANDBOX_SRC))
            subs = [(r'^FormKey: .*$', f'FormKey: {self.F(key)}'),
                    (r'^EditorID: .*$', f'EditorID: {edid}'),
                    (r'^Version2: .*\n', ''),
                    (r'^      Target:\n        MutagenObjectType: LocationFallback\n        Type: NearEditorLocation\n'
                     r'      Radius: 256\n',
                     f'      Target:\n        MutagenObjectType: LocationTarget\n        Link: {self.F(marker)}\n'
                     f'      Radius: {radius}\n'),
                    (r'^(- Key: 29\n  Value:\n    MutagenObjectType: PackageDataFloat\n    Data: )50$', r'\g<1>10')]
            for k in (1, 3, 6, 31):           # eating, sleeping, sitting, special furniture: off
                subs.append((rf'^(- Key: {k}\n  Value:\n    MutagenObjectType: PackageDataBool\n)    Data: True\n', r'\1'))
            for pat, rep in subs:
                s, n = re.subn(pat, rep, s, count=1, flags=re.M)
                assert n == 1, (edid, pat)
            assert 'Conditions:' not in s and 'HoldPosition' not in s, edid
            g.write(f'Packages/{g.fname(edid, self.F(key))}.yaml', s)
        # the bouts: walk to the FIGHT mark and hold there, fists up (Weapon Drawn), while PH_RingFighting = 1; the blows
        # are the script's (no UseWeapon: it wants a weapon, fourth test)
        for key, mark, edid in (('BattleHagen', 'FightHagen', 'PH_RingHagenBattle'),
                                ('BattleTobin', 'FightTobin', 'PH_RingTobinBattle')):
            a = g.hold_at_package(self.F(key), edid, self.F(mark), self.gv('Fighting', 1))
            a, n = re.subn(r'^(EditorID: .*\n)', r'\1Flags:\n- WeaponDrawn\n', a, count=1, flags=re.M)
            assert n == 1 and a.count('\nFlags:\n') == 1, edid
            g.write(f'Packages/{g.fname(edid, self.F(key))}.yaml', a)
        # the fight (thirteenth build, twelfth test 2026-12-04: "the fighters turn away from their opponent, they
        # just seem to rotate 90 degrees for no reason"): from "fight!" PH_RingQuest sets PH_RingFighting = 2 and
        # each holds where he stands, fists up. On the hold-and-travel package above, a punch's forward motion
        # (Muay Thai's animmotion, 20-130 a clip) carried the attacker more than 16 off his mark and the package
        # walked him back between combos, turned the way he walked (every combo after the first started 75 apart:
        # both on their marks). Skyrim's plain HoldPosition template never travels (Brakk's first step-aside, test 8)
        for key, mark, edid in (('HoldHagen', 'FightHagen', 'PH_RingHagenHold'),
                                ('HoldTobin', 'FightTobin', 'PH_RingTobinHold')):
            a = hold_still_package(g, self.F(key), edid, self.F(mark), self.gv('Fighting', 2))
            g.write(f'Packages/{g.fname(edid, self.F(key))}.yaml', a)
        # the patrons: SureAI's Fat Leoran spectators (Travel to a spot, then their idles), on our spots, unconditioned
        spots = {npc: spot_key for npc, spot_key, _ in SPOTS}
        assert sorted(spots) == sorted(k for k, _, _ in PATRONS)
        for key, _, kind in PATRONS:
            spot_key = spots[key]
            s = g.read(os.path.join(g.BASE, 'EnderalFS', 'Packages', SPECTATE_SRC[kind]))
            edid = f'PH_Ring{key}Watch'
            for pat, rep in ((r'^FormKey: .*$', f'FormKey: {self.F("Pkg" + key)}'),
                             (r'^EditorID: .*$', f'EditorID: {edid}'),
                             (r'^Conditions:\n(?:- .*\n|  .*\n)+', ''),
                             (r'^      Target:\n        MutagenObjectType: Location\w+\n(?:          .*\n|        .*\n)*'
                              r'(?:      Radius: \d+\n)?',
                              f'      Target:\n        MutagenObjectType: LocationTarget\n'
                              f'        Link: {self.F(spot_key)}\n      Radius: 16\n')):
                s, n = re.subn(pat, rep, s, count=1, flags=re.M)
                assert n == 1, (edid, pat)
            s = re.sub(r'^Version2: .*\n', '', s, flags=re.M)
            assert 'Conditions:' not in s and 'VirtualMachineAdapter' not in s and 'OwnerQuest' not in s, edid
            g.write(f'Packages/{g.fname(edid, self.F("Pkg" + key))}.yaml', s)

    # ---------------------------------------------------------------- dialogue
    def dialogue(self):
        no_bet = self.gv('BetOn', 0)
        busy = self.gv('State', 1)
        free = self.gv('State', 2, '!=')           # anything but the player's own fight: bouts run back to back
        self.misc_topic('Ring', 'PH8Hello', 'Hello', 'HELO', [
            ('PH08_WEX_001', self.gv('State', 1, '!=')), ('PH08_WEX_002', self.gv('State', 1, '!=')),
            ('PH08_WEX_003', self.gv('State', 1, '!=') + self.gv('Wins', 1, '>=')), ('PH08_WEX_004', busy),
            ('PH08_HAG_001', []), ('PH08_TOB_001', [])])
        rows = self.rows
        self.player_topic('Ring', 'PH8Place', rows['PH08_WEX_010'][0]['prompt'], [('PH08_WEX_010', [], None, None)])
        self.player_topic('Ring', 'PH8Bet', rows['PH08_WEX_020'][0]['prompt'],
                          [('PH08_WEX_020', free + no_bet + self.gold(BETS[0][1]), None, None)])
        for step, (key, who) in ((1, ('PH08_WEX_021', 'Hagen')), (2, ('PH08_WEX_022', 'Tobin'))):
            self.player_topic('Ring', f'PH8BetOn{who}', rows[key][0]['prompt'], [(key, free, 'PH_TIF_Ring', step)],
                              top=False)
        for step, amount in BETS:
            words = {50: 'Fifty pennies.', 100: 'A hundred pennies.', 250: 'Two hundred and fifty pennies.'}[amount]
            self.player_topic('Ring', f'PH8Bet{amount}', words,
                              [('PH08_WEX_023', free + self.gold(amount), 'PH_TIF_Ring', step)], top=False)
        self.player_topic('Ring', 'PH8Fight', rows['PH08_WEX_030'][0]['prompt'],
                          [('PH08_WEX_030', free + no_bet, None, None)])
        for step, (key, who) in ((6, ('PH08_WEX_031', 'Hagen')), (7, ('PH08_WEX_032', 'Tobin'))):
            self.player_topic('Ring', f'PH8Fight{who}', rows[key][0]['prompt'], [(key, free, 'PH_TIF_Ring', step)],
                              top=False)
        self.link('PH8Bet', ['PH8BetOnHagen', 'PH8BetOnTobin'])
        for who in ('Hagen', 'Tobin'):
            self.link(f'PH8BetOn{who}', [f'PH8Bet{a}' for _, a in BETS])
        self.link('PH8Fight', ['PH8FightHagen', 'PH8FightTobin'])
        # the announcer's lines, said by the script (Say)
        self.barks = {}
        for name, key in (('Start', 'PH08_WEX_040'), ('WinHagen', 'PH08_WEX_041'), ('WinTobin', 'PH08_WEX_042'),
                          ('PlayerWon', 'PH08_WEX_050'), ('PlayerLost', 'PH08_WEX_051'),
                          ('PlayerCheated', 'PH08_WEX_052')):
            self.barks[name] = self.scene_topic('Ring', key, f'PH8Bark{name}')

    # ---------------------------------------------------------------- the quest
    def quests(self):
        g = self.g
        props = [('PlayerRef', g.PLAYER_REF), ('PennyCell', g.fk(g.ID['PennyCell'])), ('Gold', GOLD),
                 ('BrawlQuest', BRAWL_QUEST),
                 ('Wexley', self.F('WexleyRef')), ('Hagen', self.F('HagenRef')), ('Tobin', self.F('TobinRef')),
                 ('RingFighting', self.F('Fighting')),
                 ('RingState', self.F('State')), ('BetOn', self.F('BetOn')), ('Bet', self.F('Bet')),
                 ('Wins', self.F('Wins'))]
        props += [(f'Bark{name}', fk) for name, fk in self.barks.items()]
        t = [f'FormKey: {self.F("Ring")}', f'EditorID: {QUEST_EDID}', 'VirtualMachineAdapter:', '  Scripts:',
             '  - Name: PH_RingQuest', '    Properties:']
        for n, o in props:
            t += ['    - MutagenObjectType: ScriptObjectProperty', f'      Name: {n}', f'      Object: {o}']
        t += ["  FileName: ''", g.name_block('The Penny Ring').rstrip('\n'), 'Flags:', '- StartGameEnabled',
              'Priority: 60', 'Type: Misc', 'Stages:', '- Index: 0', '  Flags:', '  - StartUpStage']
        g.write(f'Quests/{g.fname(QUEST_EDID, self.F("Ring"))}.yaml', '\n'.join(t))


def build(g, refs, npc_refs):
    r = Ring(g, refs, npc_refs)
    r.records()
    r.packages()
    r.dialogue()
    r.quests()
    return r.manifest
