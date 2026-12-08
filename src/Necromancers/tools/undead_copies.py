"""Our own copies of Enderal undead that carry a unique piece of loot (roster.UNDEAD_COPIES).

Curator, 2026-12-07 night: "the Unsent Skeletons are dropping Selna armor set pieces. stop this." Enderal's Lost One
Lord (_38E_LostOneLord01_Aggressive 04807D) takes its inventory from its template _38E_LostOneLord01_Range1200
(13CA4B), which carries Selna's Vizor (_15E_HSet_SelnasVizor 034920): one piece of Enderal's Selna set, meant to drop
from a Lord or two. The Unsent place that Lord in their tier-4 camps, raise it at the tier-4 rites (ZNC_RisenT4) and in
Zen's waves (ZNC_ZenSummons), so the Vizor dropped again and again. The copy is the winning record (UCR's EGO patch's)
with its own inventory: the template's items minus the stripped ones, no Inventory template flag. Everything else still
comes from the template, as before. Only these records carry Selna's set among the Unsent's undead
(scratchpad selna_scan.py over 01's load-order chain, 2026-12-07)."""
import re

from common import PLUGIN, write


def copy_text(winner, template, local, edid, strip):
    """The copy's YAML: winner (the winning NPC record's text), template (its Template's winning text)."""
    t = winner
    for key, new in (('FormKey', f'{local:06X}:{PLUGIN}'), ('EditorID', edid)):
        t, n = re.subn(rf'^{key}: .*$', f'{key}: {new}', t, count=1, flags=re.M)
        assert n == 1, key
    flags = re.search(r'^  TemplateFlags:\n((?:  - .+\n)+)', t, re.M)
    assert flags and '  - Inventory\n' in flags.group(1), (edid, 'its inventory comes from its template')
    t = t.replace(flags.group(0), flags.group(0).replace('  - Inventory\n', ''), 1)
    tflags = re.search(r'^  TemplateFlags:\n((?:  - .+\n)+)', template, re.M)
    assert not (tflags and '  - Inventory\n' in tflags.group(1)), (edid, 'the template takes its own inventory')
    items = re.search(r'^Items:\n(?:- Item:\n(?:    .+\n)+)+', template, re.M)
    assert items, (edid, 'the template has items')
    kept = [b for b in re.findall(r'^- Item:\n(?:    .+\n)+', items.group(0), re.M)
            if re.search(r'^    Item: (\S+)$', b, re.M).group(1) not in strip]
    gone = len(re.findall(r'^- Item:\n', items.group(0), re.M)) - len(kept)
    assert gone == len(strip), (edid, 'every stripped item was in the template', gone, strip)
    own = re.search(r'^Items:\n(?:- Item:\n(?:    .+\n)+)+', t, re.M)
    block = ('Items:\n' + ''.join(kept)) if kept else ''
    if own:
        t = t.replace(own.group(0), block, 1)
    else:
        t, n = re.subn(r'^(AIData:)', block + r'\1', t, count=1, flags=re.M)
        assert n == 1, edid
    for key in ('DeathItem', 'DefaultOutfit', 'SleepingOutfit'):       # the rest of the inventory, as the template has it
        mine = re.search(rf'^{key}: (\S+)$', t, re.M)
        theirs = re.search(rf'^{key}: (\S+)$', template, re.M)
        assert (mine.group(1) if mine else None) == (theirs.group(1) if theirs else None), (edid, key)
    for s in strip:
        assert s not in t, (edid, s)
    return t


def write_copy(winner, template, local, edid, strip):
    return write('Npcs', edid, local, copy_text(winner, template, local, edid, strip))
