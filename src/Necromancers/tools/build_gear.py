"""Gear records for `Zenderal - Necromancers.esp` (imported by 01-build-records.py).

Every record is the source mod's record text (Ebonwraith or the Eclipse Mage Outfit, gear.MODS) with our
FormKey/EditorID/name, its stats from gear.py, Enderal's keywords, and its armor addons / first-person statics copied
as our own records. Beast-race addons and races Enderal 2.1 does not define are dropped; an assertion refuses any
reference left to a form outside Enderal's 2.1 masters or this plugin. Ebonwraith's robes, gloves, light boots,
crowned hood and mask are the Deathbinder's (Prophecy Armor Sets) and are not in gear.py.

FormIDs: ARMA 0x800-0x81F, ARMO 0x820-0x83F, WEAP 0x840-0x84F, first-person STAT 0x850-0x85F, belt texture sets
0x8F0-0x8FF, in gear.py's order (append new pieces at the end of their table, never reorder: saves keep FormIDs).

Belts: Ebonwraith points every belt at a paid Creation Club texture Enderal lacks (purple in game); 04-build-belts.py
paints one per body piece, and belts.json names the belt shape of every model; the worn models (ARMA) and ground
models (ARMO) of those pieces get that texture set through model alternate textures, for both sexes.
"""
import json
import os
import re

from common import (EGO, PLUGIN, REF, num, read, records, refs, set_top, top_block, write)
import gear

BLOCK = {'ARMA': (0x800, 0x820), 'ARMO': (0x820, 0x840), 'WEAP': (0x840, 0x850), 'STAT': (0x850, 0x860),
         'TXST': (0x8F0, 0x900)}
BELT_OF = {'NecroTunic': 'Tunic', 'DKMail': 'Mail', 'DKHalfPlate': 'HalfPlate', 'DKPlate': 'Plate'}
BELTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'belts.json')
PREFIX = 'ZNC_'
BEAST = re.compile(r'(?i)ARG|KHA|ORC')
KW = {
    'ArmorLight': '06BBD3:Skyrim.esm', 'ArmorHeavy': '06BBD2:Skyrim.esm', 'ArmorShield': '0965B2:Skyrim.esm',
    'ArmorCuirass': '06C0EC:Skyrim.esm', 'ArmorHelmet': '06C0EE:Skyrim.esm', 'ArmorGauntlets': '06C0EF:Skyrim.esm',
    'ArmorBoots': '06C0ED:Skyrim.esm', 'VendorItemArmor': '08F959:Skyrim.esm',
    'ArmorMaterialEbony': '06BBD8:Skyrim.esm', 'ArmorMaterialLeather': '06BBDB:Skyrim.esm',
    'WeapTypeMelee': '06727B:Skyrim.esm', 'WeapMaterialEbony': '01E71E:Skyrim.esm',
    'VendorItemWeapon': '08F958:Skyrim.esm',
    'ArmorClothing': '06BBE8:Skyrim.esm', 'VendorItemClothing': '08F95B:Skyrim.esm',
}
SLOT_KW = {'body': 'ArmorCuirass', 'head': 'ArmorHelmet', 'hands': 'ArmorGauntlets', 'feet': 'ArmorBoots',
           'shield': 'ArmorShield'}
ARMOR_TYPE = {'light': 'LightArmor', 'heavy': 'HeavyArmor', 'cloth': 'Clothing', 'extra': 'Clothing'}
WEAP_TYPE_KW = {'OneHandSword': '01E711:Skyrim.esm', 'OneHandAxe': '01E712:Skyrim.esm',
                'OneHandDagger': '01E713:Skyrim.esm', 'OneHandMace': '01E714:Skyrim.esm'}


class Ids:
    def __init__(self):
        self.nxt = {k: lo for k, (lo, hi) in BLOCK.items()}

    def take(self, kind):
        v = self.nxt[kind]
        assert v < BLOCK[kind][1], (kind, hex(v))
        self.nxt[kind] += 1
        return v


def check(edid, text, defined):
    bad = sorted(r for r in refs(text) if r not in defined and not r.endswith(PLUGIN))
    assert not bad, (edid, bad)
    for plugin in gear.MODS.values():
        assert plugin not in text, (edid, 'still references', plugin)


def own_edid(mod_edid):
    """Our EditorID stem for a mod record: Ebonwraith's 'LEITE' and Eclipse's '000' prefixes dropped."""
    return mod_edid.replace('LEITE', '').lstrip('0')


def copy_arma(src, fid, edid, defined):
    t = re.sub(r'^FormKey: .*$', f'FormKey: {fid:06X}:{PLUGIN}', src, count=1, flags=re.M)
    t = re.sub(r'^EditorID: .*$', f'EditorID: {edid}', t, count=1, flags=re.M)
    blk = top_block(t, 'AdditionalRaces')
    if blk:
        keep = [ln for ln in blk.splitlines()[1:] if ln[2:] in defined]
        t = t.replace(blk, ('AdditionalRaces:\n' + ''.join(ln + '\n' for ln in keep)) if keep else '')
    check(edid, t, defined)
    return t


def alt_textures(block, belt, txst_fk):
    """Add the belt's AlternateTextures under every model File of a WorldModel block that belts.json names."""
    out, lines = [], block.split('\n')
    i = 0
    while i < len(lines):
        ln = lines[i]
        out.append(ln)
        m = re.match(r'^(\s*)File: (.+)$', ln)
        shape = belt['models'].get(m.group(2).strip().lower()) if m else None
        if shape:
            ind = m.group(1)
            assert i + 1 < len(lines) and lines[i + 1].startswith(ind + 'Data: '), ('model without Data line', ln)
            out.append(lines[i + 1])
            out += [f'{ind}AlternateTextures:', f'{ind}- Name: {shape["name"]}', f'{ind}  NewTexture: {txst_fk}',
                    f'{ind}  Index: {shape["index"]}']
            i += 1
        i += 1
    return '\n'.join(out)


def belt_textures(ids, counts):
    belts = json.load(open(BELTS, encoding='utf-8'))
    out = {}
    for piece, b in belts.items():
        fid = ids.take('TXST')
        edid = f'{PREFIX}TexBelt{piece}'
        out[piece] = (b, write('TextureSets', edid, fid, '\n'.join([
            f'FormKey: {fid:06X}:{PLUGIN}', f'EditorID: {edid}', f'Diffuse: {b["diffuse"]}',
            f'NormalOrGloss: {b["normal"]}', f'EnvironmentMaskOrSubsurfaceTint: {b["envmask"]}',
            f'Environment: {b["env"]}', 'Flags: []'])))
        counts['TXST'] += 1
    return out


def swap_belt(text, key, belt_tx, what):
    if key not in BELT_OF:
        return text
    belt, txfk = belt_tx[BELT_OF[key]]
    wm = top_block(text, 'WorldModel')
    wm2 = alt_textures(wm, belt, txfk)
    assert wm2.count('AlternateTextures:') == 2, (key, what, 'belt swap on both sexes')
    return text.replace(wm, wm2, 1)


def build(defined, counts):
    """Write the gear; returns {gear key: our FormKey}."""
    armos, armas = {}, {}
    for mod in gear.MODS:
        root = os.path.join(REF, 'mods', mod)
        for dst, folder in ((armos, 'Armors'), (armas, 'ArmorAddons')):
            got = records(root, folder)
            assert not set(got) & set(dst), ('EditorID in two source mods', set(got) & set(dst))
            dst.update(got)
    mod_root = os.path.join(REF, 'mods', gear.MOD)
    weaps, stats = records(mod_root, 'Weapons'), records(mod_root, 'Statics')
    arma_by_fk = {fk: (e, f) for e, (fk, f) in armas.items()}
    stat_by_fk = {fk: (e, f) for e, (fk, f) in stats.items()}
    ego_weaps = records(EGO, 'Weapons')
    ids, out, arma_new = Ids(), {}, {}
    belt_tx = belt_textures(ids, counts)

    for key, (src_edid, name, typ, slot, ar, wt, val) in gear.ARMOR.items():
        fk_src, f = armos[src_edid]
        t = read(f)
        addons = []
        for a in re.findall(r'^- (.+?)\s*$', top_block(t, 'Armature'), re.M):     # plugin names have spaces
            ae, af = arma_by_fk[a]
            if BEAST.search(own_edid(ae)):
                continue
            if a not in arma_new:
                fid = ids.take('ARMA')
                edid = f'{PREFIX}{own_edid(ae)}'
                arma_new[a] = write('ArmorAddons', edid, fid,
                                    swap_belt(copy_arma(read(af), fid, edid, defined), key, belt_tx, 'worn model'))
                counts['ARMA'] += 1
            addons.append(arma_new[a])
        assert addons, key
        fid = ids.take('ARMO')
        edid = PREFIX + key
        t = re.sub(r'^FormKey: .*$', f'FormKey: {fid:06X}:{PLUGIN}', t, count=1, flags=re.M)
        t = re.sub(r'^EditorID: .*$', f'EditorID: {edid}', t, count=1, flags=re.M)
        t = set_top(t, 'Name', f"Name:\n  TargetLanguage: English\n  Value: \"{name}\"\n")
        t = swap_belt(t, key, belt_tx, 'ground model')
        bt = top_block(t, 'BodyTemplate')
        bt2 = re.sub(r'^  ArmorType: .*\n', '', bt, flags=re.M).rstrip('\n') + f'\n  ArmorType: {ARMOR_TYPE[typ]}\n'
        # the mod writes ActsLike44 after ArmorType: keep that order
        if '  ActsLike44:' in bt2:
            bt2 = bt2.replace('  ActsLike44: True\n', '') + '  ActsLike44: True\n'
        t = t.replace(bt, bt2, 1)
        if typ == 'cloth':
            kws = re.findall(r'^- (\S+)\s*$', top_block(t, 'Keywords'), re.M)   # the crown keeps the mod's set
        elif typ == 'extra':                                                     # cosmetic: clothing, no armor
            kws = [KW['ArmorClothing'], KW['VendorItemClothing']]
        else:
            kws = [KW['ArmorLight' if typ == 'light' else 'ArmorHeavy'], KW[SLOT_KW[slot]],
                   KW['ArmorMaterialLeather' if typ == 'light' else 'ArmorMaterialEbony'], KW['VendorItemArmor']]
        t = set_top(t, 'Keywords', 'Keywords:\n' + ''.join(f'- {k}\n' for k in kws))
        t = set_top(t, 'Armature', 'Armature:\n' + ''.join(f'- {a}\n' for a in addons))
        t = re.sub(r'^Value: .*$', f'Value: {val}', t, count=1, flags=re.M)
        t = re.sub(r'^Weight: .*$', f'Weight: {num(wt)}', t, count=1, flags=re.M)
        if not ar:
            t = re.sub(r'^ArmorRating: .*\n', '', t, flags=re.M)
        elif re.search(r'^ArmorRating: ', t, re.M):
            t = re.sub(r'^ArmorRating: .*$', f'ArmorRating: {num(ar)}', t, count=1, flags=re.M)
        elif ar:
            t = re.sub(r'^(Weight: .*\n)', rf'\1ArmorRating: {num(ar)}\n', t, count=1, flags=re.M)
        check(edid, t, defined)
        out[key] = write('Armors', edid, fid, t)
        counts['ARMO'] += 1

    for key, (src_edid, name, dmg, crit, val, wt, ego_edid) in gear.WEAPON.items():
        fk_src, f = weaps[src_edid]
        t = read(f)
        p1 = re.search(r'^FirstPersonModel: (\S+)$', t, re.M).group(1)
        se, sf = stat_by_fk[p1]
        sid = ids.take('STAT')
        sedid = f'{PREFIX}{key}1P'
        st = re.sub(r'^FormKey: .*$', f'FormKey: {sid:06X}:{PLUGIN}', read(sf), count=1, flags=re.M)
        st = re.sub(r'^EditorID: .*$', f'EditorID: {sedid}', st, count=1, flags=re.M)
        check(sedid, st, defined)
        stat_fk = write('Statics', sedid, sid, st)
        counts['STAT'] += 1
        fid = ids.take('WEAP')
        edid = PREFIX + key
        t = re.sub(r'^FormKey: .*$', f'FormKey: {fid:06X}:{PLUGIN}', t, count=1, flags=re.M)
        t = re.sub(r'^EditorID: .*$', f'EditorID: {edid}', t, count=1, flags=re.M)
        t = set_top(t, 'Name', f"Name:\n  TargetLanguage: English\n  Value: \"{name}\"\n")
        t = t.replace(f'FirstPersonModel: {p1}', f'FirstPersonModel: {stat_fk}', 1)
        kws = re.findall(r'^- (\S+)\s*$', top_block(t, 'Keywords'), re.M)
        if KW['WeapTypeMelee'] not in kws:
            kws.insert(-1, KW['WeapTypeMelee'])
        t = set_top(t, 'Keywords', 'Keywords:\n' + ''.join(f'- {k}\n' for k in kws))
        bs = top_block(t, 'BasicStats')
        t = t.replace(bs, f'BasicStats:\n  Value: {val}\n  Weight: {num(wt)}\n  Damage: {dmg}\n', 1)
        cr = top_block(t, 'Critical')
        t = t.replace(cr, re.sub(r'^  Damage: .*$', f'  Damage: {crit}', cr, count=1, flags=re.M), 1)
        if ego_edid:
            et = read(ego_weaps[ego_edid][1])
            dt = top_block(t, 'Data')
            for fld in ('Speed', 'Reach', 'Stagger'):
                m = re.search(rf'^  {fld}: (\S+)$', top_block(et, 'Data'), re.M)
                if m:
                    assert re.search(rf'^  {fld}: ', dt, re.M), (key, fld)
                    dt2 = re.sub(rf'^  {fld}: .*$', f'  {fld}: {m.group(1)}', dt, count=1, flags=re.M)
                    t, dt = t.replace(dt, dt2, 1), dt2
        check(edid, t, defined)
        out[key] = write('Weapons', edid, fid, t)
        counts['WEAP'] += 1
    return out
