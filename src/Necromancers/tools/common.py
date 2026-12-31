"""Shared helpers for the Necromancers generators (Spriggit YAML text, FormIDs, Enderal 2.1 lookups)."""
import glob
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
ROOT = os.path.normpath(os.path.join(HERE, '..', 'NecromancersESP'))
PLUGIN = 'Zenderal - Necromancers.esp'
REF = os.path.join(REPO, 'reference')
BASE21 = [os.path.join(REF, 'base-2.1.4.4', p) for p in ('Skyrim', 'Update', 'EnderalFS')]
EGO = os.path.join(REF, 'mods', 'EGO - Enderal Gameplay Overhaul')
NAME = re.compile(r'^(.+) - ([0-9A-F]{6})_(.+)\.yaml$')
SKIP_DIRS = {'Worldspaces', 'Cells', 'DialogTopics', 'Quests', 'Scenes', 'NavigationMeshInfoMaps'}


SEQ = os.path.normpath(os.path.join(HERE, '..', 'data', 'SEQ', 'Zenderal - Necromancers.seq'))   # ships as SEQ/<plugin>.seq


def write_seq():
    """SEQ/<plugin>.seq: every start-game-enabled quest that owns dialogue, as the plugin's own FormIDs (index = number
    of masters), what xEdit's "Create SEQ File" writes. Without it a save that already had the plugin never loads those
    quests' dialogue: the Unsent said nothing on existing saves (2026-12-08; Zen's lines worked from coc, a new game).
    01-build-records.py and 13-build-lore.py write it."""
    import struct
    head = read(os.path.join(ROOT, 'RecordData.yaml'))
    masters = len(re.findall(r'^  - Master: ', head, re.M))
    owners = set()
    for f in glob.glob(os.path.join(ROOT, 'DialogTopics', '*', 'RecordData.yaml')):
        m = re.search(r'^Quest: ([0-9A-F]{6}):' + re.escape(PLUGIN) + '$', read(f), re.M)
        if m:
            owners.add(int(m.group(1), 16))
    ids = []
    for f in glob.glob(os.path.join(ROOT, 'Quests', '*.yaml')):
        t = read(f)
        m = re.search(r'^FormKey: ([0-9A-F]{6}):' + re.escape(PLUGIN) + '$', t, re.M)
        if m and re.search(r'^Flags:\n(?:- .*\n)*- StartGameEnabled$', t, re.M) and int(m.group(1), 16) in owners:
            ids.append(int(m.group(1), 16))
    assert ids, 'no start-game quest with dialogue'
    os.makedirs(os.path.dirname(SEQ), exist_ok=True)
    with open(SEQ, 'wb') as out:
        for i in sorted(ids):
            out.write(struct.pack('<I', (masters << 24) | i))
    print('SEQ: ' + ', '.join('%03X' % i for i in sorted(ids)) + f' (master index {masters:02X}) -> {SEQ}')
    return sorted(ids)


def read(f):
    with open(f, encoding='utf-8') as fh:
        return fh.read().replace('\r\n', '\n')


def write(folder, edid, fid, text):
    d = os.path.join(ROOT, folder)
    os.makedirs(d, exist_ok=True)
    fk = f'{fid:06X}:{PLUGIN}'
    with open(os.path.join(d, f'{edid} - {fid:06X}_{PLUGIN}.yaml'), 'w', encoding='utf-8', newline='\r\n') as fh:
        fh.write(text.rstrip('\n') + '\n')
    return fk


def refs(t):
    return set(re.findall(r'([0-9A-F]{6}:[^\n"]+?\.es[mpl])\b', t))


def top_block(t, key):
    """The text of a top-level YAML key: its line and every indented/list line after it."""
    m = re.search(rf'^{key}:.*\n(?:(?:  |- ).*\n)*', t, re.M)
    return m.group(0) if m else ''


def set_top(t, key, new_block):
    """Replace a top-level key's block (or drop it when new_block is ''); asserts the key is there."""
    blk = top_block(t, key)
    assert blk, key
    return t.replace(blk, new_block, 1)


def name_block(value, key='Name'):
    v = value.replace("'", "''")
    return f"{key}:\n  TargetLanguage: English\n  Value: '{v}'\n"


def num(v):
    return str(int(v)) if float(v).is_integer() else repr(float(v))


def index_defined():
    """Every FormKey Enderal 2.1's masters define (record files outside cells/worldspaces/dialogue)."""
    out = {}
    for root in BASE21:
        for d in os.listdir(root):
            if d in SKIP_DIRS or not os.path.isdir(os.path.join(root, d)):
                continue
            for f in os.listdir(os.path.join(root, d)):
                m = NAME.match(f)
                if m:
                    out[f'{m.group(2)}:{m.group(3)}'] = (d, m.group(1), os.path.join(root, d, f))
    return out


def records(root, folder):
    """EditorID -> (FormKey, path) for one record folder of a serialized plugin."""
    out = {}
    for f in glob.glob(os.path.join(root, folder, '*.yaml')):
        m = NAME.match(os.path.basename(f))
        if m:
            out[m.group(1)] = (f'{m.group(2)}:{m.group(3)}', f)
    return out


def winning(fk, folder, chain):
    """The winning copy of a record among `chain` (list of serialized plugin roots, load order), else None."""
    fid, plugin = fk.split(':', 1)
    tail = f' - {fid}_{plugin}.yaml'
    hit = None
    for root in chain:
        d = os.path.join(root, folder)
        if os.path.isdir(d):
            for f in os.listdir(d):
                if f.endswith(tail):
                    hit = os.path.join(d, f)
    return hit
