"""Faction, outfits, weapon lists and NPC records for `Zenderal - Necromancers.esp` (imported by 01-build-records.py).

  * ZNC_UnsentFaction: BanditFaction's relations (FS's winning record) with BanditFriendFaction dropped and Ally to
    UndeadFaction 005104 added. Every member is ALSO in UndeadFaction, which is Ally to itself: so the undead see
    them as allies without any override of UndeadFaction (FS owns it; nothing in the list overrides it), they inherit
    its Enemy to the player and the town factions, and stay Neutral to bandits. Nothing in Enderal 2.1, EGO or our
    patches reads UndeadFaction membership (grep 2026-11-29: only NPC and faction records name 005104).
  * Every NPC record is a copy of an Enderal enemy of the same archetype and level, as it wins in the load order
    (EGO for most): its stats, skills, class, combat style, perks (EGO's XionNPCHumanoid), keywords, death item,
    loot lists and its _00E_EPOnDeath reward are kept verbatim (guardrail 4: copy, then edit what differs). What
    changes: FormKey, EditorID, name, factions, outfit, spells, AI (Aggressive, Brave, HelpsAllies), and the face,
    which comes from a Traits template (a generic Enderal bandit or mage: race, sex, face, facegen, voice).
    Dropped: the donor's weapon lists (the outfit carries the weapon), its own face data, and
    _00E_CombatSoundtrackScript (a 2.0 script that is not in 2.1's archives).

FormIDs: faction + outfits + item lists 0x860-0x8FF, NPC records 0x900-0x9FF, in roster order (append only).
"""
import os
import re

from common import PLUGIN, read, refs, set_top, top_block, winning, write
import roster

FACTION_FID = 0x860
BLOCK = {'MISC': (0x861, 0x878), 'NPC': (0x900, 0x950)}      # 0x8F0-0x8FF: gear's belt texture sets; 0x950-0x97F, 0x9C0-: build_lore
#   (2026-12-09: 0x878-0x8AF and 0x980-0x9BF went to camp refs, 03's REF_BLOCKS: the cliff-edge re-sites ran out)
UNDEAD_FACTION = '005104:Skyrim.esm'
BANDIT_FACTION_FILE = ('base-2.1.4.4', 'EnderalFS', 'Factions', 'BanditFaction - 014C6F_Skyrim.esm.yaml')
BANDIT_FRIEND = '02F431:Enderal - Forgotten Stories.esm'
DROP_SCRIPT = '_00E_CombatSoundtrackScript'
WEAPON_LIST = re.compile(r'(?i)weapon|waffe|sword|schwert|axe|axt|bow|bogen|dagger|dolch|mace|kolben|hammer|staff|stab|shield|schild')
FACE_KEYS = ('HeadParts', 'HairColor', 'HeadTexture', 'TextureLighting', 'FaceMorph', 'FaceParts', 'TintLayers')


class Ids:
    def __init__(self):
        self.nxt = {k: lo for k, (lo, hi) in BLOCK.items()}

    def take(self, kind):
        v = self.nxt[kind]
        assert v < BLOCK[kind][1], (kind, hex(v))
        self.nxt[kind] += 1
        return v


def build_faction(ref_root):
    t = read(os.path.join(ref_root, *BANDIT_FACTION_FILE))
    rel = top_block(t, 'Relations')
    entries = re.findall(r'^- Target: (.+?)\n  Reaction: (\S+)\n', rel, re.M)
    assert ('014C6F:Skyrim.esm', 'Ally') in entries and (BANDIT_FRIEND, 'Friend') in entries, entries
    own = f'{FACTION_FID:06X}:{PLUGIN}'
    out = [(own if fk == '014C6F:Skyrim.esm' else fk, r) for fk, r in entries if fk != BANDIT_FRIEND]
    out.append((UNDEAD_FACTION, 'Ally'))
    lines = [f'FormKey: {own}', 'EditorID: ZNC_UnsentFaction', 'Name:', '  TargetLanguage: English',
             f'  Value: {roster.CULT}', 'Relations:']
    for fk, r in out:
        lines += [f'- Target: {fk}', f'  Reaction: {r}']
    lines += ['CrimeValues:', '  Arrest: True', '  AttackOnSight: True', 'VendorValues: {}']
    return write('Factions', 'ZNC_UnsentFaction', FACTION_FID, '\n'.join(lines)), out


def strip_script(t, name):
    vm = top_block(t, 'VirtualMachineAdapter')
    if not vm:
        return t
    blocks = re.split(r'(?m)^(?=  - Name: )', vm)
    keep = [b for b in blocks if not b.startswith(f'  - Name: {name}\n')]
    return t.replace(vm, ''.join(keep), 1)


def build_npc(fid, edid, donor_text, name, face_fk, outfit_fk, spells, defined, kind_of):
    t = donor_text
    for k in ('IsCompressed', 'MajorRecordFlagsRaw', 'SkyrimMajorRecordFlags'):
        blk = top_block(t, k)
        if blk:
            t = t.replace(blk, '', 1)
    t = re.sub(r'^FormKey: .*$', f'FormKey: {fid:06X}:{PLUGIN}', t, count=1, flags=re.M)
    t = re.sub(r'^EditorID: .*$', f'EditorID: {edid}', t, count=1, flags=re.M)
    t = strip_script(t, DROP_SCRIPT)
    assert '_00E_EPOnDeath' in t, (edid, 'donor without an EP reward')
    # faces from the Traits template
    for k in FACE_KEYS:
        blk = top_block(t, k)
        if blk:
            t = t.replace(blk, '', 1)
    cfg = top_block(t, 'Configuration')
    cfg2 = re.sub(r'^  TemplateFlags:\n(?:  - .*\n)*', '', cfg, flags=re.M)
    cfg2 = re.sub(r'^  - Female\n', '', cfg2, flags=re.M)
    cfg2 = re.sub(r'^  Flags:\n(?=  [A-Z])', '', cfg2, flags=re.M)        # an emptied flag list
    cfg2 = cfg2.rstrip('\n') + '\n  TemplateFlags:\n  - Traits\n'
    t = t.replace(cfg, cfg2, 1)
    t = re.sub(r'^Template: .*\n', '', t, flags=re.M)
    t = re.sub(r'^(Race: .*\n)', rf'Template: {face_fk}\n\1', t, count=1, flags=re.M)
    # factions, name, outfit, spells, AI
    t = set_top(t, 'Factions', 'Factions:\n' + ''.join(
        f'- Faction: {fk}\n  Fluff: 0x000000\n' for fk in (f'{FACTION_FID:06X}:{PLUGIN}', UNDEAD_FACTION)))
    t = set_top(t, 'Name', f'Name:\n  TargetLanguage: English\n  Value: {name}\n')
    if re.search(r'^DefaultOutfit: ', t, re.M):
        t = re.sub(r'^DefaultOutfit: .*$', f'DefaultOutfit: {outfit_fk}', t, count=1, flags=re.M)
    else:
        t = t.rstrip('\n') + f'\nDefaultOutfit: {outfit_fk}\n'
    eff = top_block(t, 'ActorEffect')
    new_eff = ('ActorEffect:\n' + ''.join(f'- {s}\n' for s in spells)) if spells else ''
    if eff:
        t = t.replace(eff, new_eff, 1)
    elif spells:
        t = re.sub(r'^(Race: .*\n)', rf'\1{new_eff}', t, count=1, flags=re.M)
    items = top_block(t, 'Items')
    if items:
        kept = []
        for blk in re.findall(r'^- Item:\n(?:    .*\n)+', items, re.M):
            fk = re.search(r'Item: (\S+)', blk.split('\n', 1)[1]).group(1)
            kind, ie = kind_of(fk)
            if fk.endswith(PLUGIN):
                pass                                  # our own loot (the Second of the Unsent's crown)
            elif kind in ('Weapons', 'Armors', 'Ammunitions') or (kind == 'LeveledItems' and WEAPON_LIST.search(ie)):
                continue
            kept.append(blk)
        t = t.replace(items, ('Items:\n' + ''.join(kept)) if kept else '', 1)
    ai = top_block(t, 'AIData')
    ai2 = re.sub(r'^  Aggression: .*\n', '', ai, flags=re.M)
    ai2 = re.sub(r'^  Confidence: .*\n', '', ai2, flags=re.M)
    ai2 = re.sub(r'^  Assistance: .*\n', '', ai2, flags=re.M)
    ai2 = ai2.replace('AIData:\n', 'AIData:\n  Aggression: Aggressive\n  Confidence: Brave\n', 1)
    ai2 = ai2.rstrip('\n') + '\n  Assistance: HelpsAllies\n'
    t = t.replace(ai, ai2, 1)
    bad = sorted(r for r in refs(t) if r not in defined and not r.endswith(PLUGIN) and r not in PLACED_REFS)
    assert not bad, (edid, bad)
    return write('Npcs', edid, fid, t)


PLACED_REFS = {'000014:Skyrim.esm'}          # PlayerRef: a placed ref, not a record file (CLAUDE.md guardrail 11)


# ---------------------------------------------------------------------------------------------------------------
# weapon lists and outfits
STEEL_1H = ['019E82:Skyrim.esm', '06C936:Skyrim.esm', '019E81:Skyrim.esm']      # EGO's steel sword / war axe / mace
STEEL_2H = ['019E80:Skyrim.esm', '019E7E:Skyrim.esm', '019E7D:Skyrim.esm']      # greatsword / battleaxe / warhammer
STEEL_SHIELD = '02AFB4:Skyrim.esm'
DK_1H = ['DKLongsword', 'DKBlade', 'DKWarAxe', 'DKMace']
DK_2H = ['DKGreatsword', 'DKClaymore', 'DKPike', 'DKHalberd', 'DKWarhammer', 'DKGreatMace']


def lvli(ids, edid, entries):
    fid = ids.take('MISC')
    lines = [f'FormKey: {fid:06X}:{PLUGIN}', f'EditorID: {edid}', 'Entries:']
    for fk in entries:
        lines += ['- Data:', '    Level: 1', f'    Reference: {fk}', '    Count: 1']
    return write('LeveledItems', edid, fid, '\n'.join(lines))


def outfit(ids, edid, items):
    fid = ids.take('MISC')
    return write('Outfits', edid, fid, '\n'.join([f'FormKey: {fid:06X}:{PLUGIN}', f'EditorID: {edid}', 'Items:'] +
                                                 [f'- {i}' for i in items]))


def build_outfits(ids, gear_fk, counts):
    """{role: [(variant name, outfit FormKey)]}: every helmet alternative x weapon style of the role."""
    lists = {
        'Steel1H': lvli(ids, 'ZNC_LItemSteel1H', STEEL_1H), 'Steel2H': lvli(ids, 'ZNC_LItemSteel2H', STEEL_2H),
        'DK1H': lvli(ids, 'ZNC_LItemDeathKnight1H', [gear_fk[k] for k in DK_1H]),
        'DK2H': lvli(ids, 'ZNC_LItemDeathKnight2H', [gear_fk[k] for k in DK_2H]),
    }
    counts['LVLI'] += len(lists)
    out = {}
    for role, spec in roster.ROLES.items():
        heads = [()]
        for piece in spec['outfit']:
            alts = piece if isinstance(piece, tuple) else (piece,)
            heads = [h + (a,) for h in heads for a in alts]
        if spec['kind'] == 'necro':
            styles = {'': [] if role == 'Acolyte' else [gear_fk['DKDagger']]}
        elif spec.get('steel'):
            styles = {'1H': [lists['Steel1H'], STEEL_SHIELD], '2H': [lists['Steel2H']]}
        elif spec['kind'] == 'lord':
            styles = {'2H': [lists['DK2H']]}
        else:
            styles = {'1H': [lists['DK1H'], gear_fk['DKShield']], '2H': [lists['DK2H']]}
        out[role] = []
        for pieces in heads:
            for style, weapons in styles.items():
                tag = ''.join(p.replace('DK', '').replace('Necro', '') for p in pieces if 'Helm' in p or 'Hood' in p)
                edid = f'ZNC_Outfit{role}{tag if len(heads) > 1 else ""}{style}'
                out[role].append((edid, outfit(ids, edid, [gear_fk[p] for p in pieces] + weapons)))
                counts['OTFT'] += 1
    return out


# ---------------------------------------------------------------------------------------------------------------
TYPE_HUMANOID = '03C700:Skyrim.esm'
ACTOR_TYPE_BOSS = '090CA9:Skyrim.esm'
CAMP_PACKAGE = None          # set by 01-build-records.py from roster.CAMP_PACKAGE
DROP_LOOT = re.compile(r'(?i)Arp|Sunborn|Sonnen|Goblin|Vatyr')


def build_all(ids, gear_fk, outfits, defined, kind_of, winner_text, edid_fk, counts):
    """Every (role, tier) x face record. Returns {(role, tier): [NPC FormKeys]}."""
    out = {}
    cursor = {'M': 0, 'F': 0}
    faces = {'M': [edid_fk(e) for e in roster.FACES_M], 'F': [edid_fk(e) for e in roster.FACES_F]}
    for role, spec in roster.ROLES.items():
        pattern, n = roster.FACES[spec['kind']]
        for tier in spec['tiers']:
            donor = roster.DONORS[(role, tier)]
            src, text = winner_text(donor)
            recs = []
            for k in range(n):
                sex = pattern[k % len(pattern)]
                face = faces[sex][cursor[sex] % len(faces[sex])]
                cursor[sex] += 1
                ofit = outfits[role][k % len(outfits[role])][1]
                fid = ids.take('NPC')
                edid = f'ZNC_{role}T{tier}_{k + 1}'
                t = text
                if spec['kind'] == 'necro':
                    t = re.sub(r'^CombatStyle: .*$', f'CombatStyle: {roster.CASTER_COMBAT_STYLE}', t, count=1, flags=re.M)
                if spec['kind'] == 'lord':
                    t = re.sub(r'^(    Level: )\d+', rf'\g<1>{roster.LORD_LEVEL}', t, count=1, flags=re.M)
                    t = re.sub(r'^(  HealthOffset: )(\d+)',
                               lambda m: m.group(1) + str(int(int(m.group(2)) * roster.LORD_HEALTH_MULT)), t, count=1,
                               flags=re.M)
                if spec['kind'] == 'lord':
                    t = re.sub(r'^(      Name: RewardExp\n      Data: )\d+', rf'\g<1>{roster.LORD_EP}', t, count=1,
                               flags=re.M)
                # keywords: TypeHumanoid always (a donor that took it from its template lacks it); ActorTypeBoss
                # only on the Second of the Unsent (the Entropist donors are named bosses)
                kw = top_block(t, 'Keywords')
                kws = re.findall(r'^- (\S+)', kw, re.M) if kw else []
                kws = [k for k in kws if k != ACTOR_TYPE_BOSS]
                for k in [TYPE_HUMANOID] + ([ACTOR_TYPE_BOSS] if spec['kind'] == 'lord' else []):
                    if k not in kws:
                        kws.append(k)
                new_kw = 'Keywords:\n' + ''.join(f'- {k}\n' for k in kws)
                t = t.replace(kw, new_kw, 1) if kw else re.sub(r'^(Class: .*\n)', new_kw + r'\1', t, count=1,
                                                               flags=re.M)
                t = re.sub(r'^MajorFlags:\n- 0x40000\n', '', t, flags=re.M)      # the donor's compression flag
                # one camp package (sandbox at the editor location), replacing the donor's
                pk = top_block(t, 'Packages')
                new_pk = f'Packages:\n- {CAMP_PACKAGE}\n'
                t = t.replace(pk, new_pk, 1) if pk else re.sub(r'^(Class: .*\n)', new_pk + r'\1', t, count=1, flags=re.M)
                t = re.sub(r'^DefaultPackageList: .*\n', '', t, flags=re.M)
                # loot: drop region-specific lists (Arp/Sunborn loot on a Sunborn donor)
                items = top_block(t, 'Items')
                if items:
                    kept = [b for b in re.findall(r'^- Item:\n(?:    .*\n)+', items, re.M)
                            if not DROP_LOOT.search(kind_of(re.search(r'Item: (\S+)', b.split('\n', 1)[1]).group(1))[1])]
                    t = t.replace(items, ('Items:\n' + ''.join(kept)) if kept else '', 1)
                if spec.get('loot'):
                    blk = ''.join(f'- Item:\n    Item: {gear_fk[g]}\n    Count: 1\n' for g in spec['loot'])
                    items = top_block(t, 'Items')
                    t = t.replace(items, items + blk, 1) if items else re.sub(r'^(AIData:\n)', 'Items:\n' + blk + r'\1', t,
                                                                            count=1, flags=re.M)
                recs.append(build_npc(fid, edid, t, spec['name'], face, ofit, roster.SPELLS.get((role, tier), []),
                                      defined, kind_of))
                counts['NPC_'] += 1
            out[(role, tier)] = recs
            print(f'  {role:12} T{tier}: {n} records from {donor} ({src})')
    return out
