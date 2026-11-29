"""Voice The Pathless Hand from the curator's recordings (Motion Array, 2026-11-20).

Reads dialogue/voice-manifest.json (written by tools/01: recording name -> quest, topic, INFO, response number) and
the plugin YAML (the quest/topic EditorIDs, the INFO's own text, each speaker's voice type), finds <name>.mp3 / .wav
in --src and builds each line's .fuz with Fog Wood's pipeline (src/FogWood/tools/03-install-rogue-voice.py, imported:
the recording to 44.1 kHz mono, LipGenerator with the record's exact text, xwmaencode, LIPFuzer) into

    <target>\\Sound\\Voice\\Zenderal - Pathless Hand.esp\\<voice type>\\<quest>_<topic>_<00 + ID>_<n>.fuz

with quest and topic cut only when together they pass 25 characters (Fog Wood's voice_name; arch-docs/workspace/
voice-files.md). Until 2026-11-21 the quest was always cut to 10, so every PH00_Hideout line went in as
ph00_hideo_..., which the game never asks for: Tilda, Odo and Benno (all their lines are PH00's) and the hideout
lines of Halfcrown and the twins played silent, the subtitle flashing by. --rename-old renames such files in place.
Audio is not committed.

Voice type: every cast NPC is Traits-templated, and Traits carries the voice type, so the game reads the TEMPLATE's
winning voice type, not the record's own Voice field. They agree for everyone but Tilda: her template
_00E_Undercity3Dummy03 103256 is overridden by Forgotten Stories with VT_FS_Female_Generic_05 02E7E3, while her record
copies base Enderal's VT_Female_Generic_Int_HotBlooded 146530. Each line goes under both folders (the record's and the
template's winner, read from reference/base-2.1.4.4 with FS over Skyrim.esm; EGO changes none of these voices), so
it plays whichever the game resolves and keeps playing once the cast gets voice types of their own.

Recordings for lines not in the plugin yet (PH03 radiant jobs on) have no INFO: they are listed and skipped. Rerun
after each phase is built (and after tools/01 changes a line's text: the lip sync is generated from it).

    python src/PathlessHand/tools/03-install-voice.py --src "<folder of PH00_HAL_001_1.mp3 ...>"
        [--only PH00_HAL_001_1,PH01_OST_002_1]   just these recordings
        [--target <MO2 mod folder>]              default <modlistRoot>/mods/Zenderal - Pathless Hand
"""
import argparse
import csv
import glob
import importlib.util
import io
import json
import os
import shutil
import sys
import tempfile

import numpy as np

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
ESP_DIR = os.path.join(ROOT, 'src', 'PathlessHand', 'PathlessHandESP')
MANIFEST = os.path.join(ROOT, 'src', 'PathlessHand', 'dialogue', 'voice-manifest.json')
SHEET = os.path.join(ROOT, 'src', 'PathlessHand', 'dialogue', 'lines.csv')
REF = os.path.join(ROOT, 'reference', 'base-2.1.4.4')
PLUGIN = 'Zenderal - Pathless Hand.esp'
TOOLS = json.load(open(os.path.join(ROOT, '.claude', 'config', 'tools.json'), encoding='utf-8-sig'))


def fogwood_voice():
    """Fog Wood's .fuz pipeline (decode, lip, xWMA, fuze, file name), one implementation for both voice tools."""
    path = os.path.join(ROOT, 'src', 'FogWood', 'tools', '03-install-rogue-voice.py')
    spec = importlib.util.spec_from_file_location('zfw_voice', path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


GAIN = 1.2     # curator 2026-11-20: the cast 20% louder than the recordings
KNEE = 0.9     # peaks above this are bent softly toward 0.99 instead of clipping (max peak 0.91 x 1.2)


def louder(data, gain):
    """data x gain; samples past KNEE squeezed smoothly into KNEE..0.99 (a tanh limiter), so nothing clips."""
    out = data * gain
    a = np.abs(out)
    over = a > KNEE
    span = 0.99 - KNEE
    out[over] = np.sign(out[over]) * (KNEE + span * np.tanh((a[over] - KNEE) / span))
    assert float(np.abs(out).max()) < 0.995
    return out.astype(np.float32)


def load(path):
    with open(path, encoding='utf-8') as fh:
        return yaml.safe_load(fh)


def ref_record(folder, formkey):
    """The winning 2.1 record of a Skyrim.esm / FS form in reference/base-2.1.4.4 (FS overrides Skyrim.esm)."""
    local, plugin = formkey.split(':')
    for master in ('EnderalFS', 'Skyrim'):
        hits = glob.glob(os.path.join(REF, master, folder, '* - %s_%s.yaml' % (local, plugin)))
        if hits:
            return load(hits[0])
    raise SystemExit('%s not found in %s/*/%s' % (formkey, REF, folder))


def voice_type_name(formkey):
    local, plugin = formkey.split(':')
    for master in ('EnderalFS', 'Skyrim'):
        hits = glob.glob(os.path.join(REF, master, 'VoiceTypes', '* - %s_%s.yaml' % (local, plugin)))
        if hits:
            return load(hits[0])['EditorID']
    raise SystemExit('voice type %s not found under %s' % (formkey, REF))


def speaker_voices():
    """NPC EditorID -> voice type folder names: the record's own Voice and, for Traits templates, the template's."""
    out = {}
    for f in glob.glob(os.path.join(ESP_DIR, 'Npcs', '*.yaml')):
        npc = load(f)
        voices = [npc['Voice']]
        if 'Traits' in (npc.get('Configuration', {}).get('TemplateFlags') or []) and npc.get('Template'):
            template = ref_record('Npcs', npc['Template'])
            assert not template.get('Template'), '%s: its template %s is templated itself' % (npc['EditorID'], npc['Template'])
            voices.append(template['Voice'])
        out[npc['EditorID']] = sorted({voice_type_name(v) for v in voices})
    return out


def plugin_lines():
    """INFO local ID -> (quest EditorID, topic EditorID, {response number: text})."""
    quests = {load(f)['FormKey']: load(f)['EditorID'] for f in glob.glob(os.path.join(ESP_DIR, 'Quests', '*.yaml'))}
    infos = {}
    for d in glob.glob(os.path.join(ESP_DIR, 'DialogTopics', '*')):
        topic = load(os.path.join(d, 'RecordData.yaml'))
        for r in glob.glob(os.path.join(d, 'Responses', '*.yaml')):
            info = load(r)
            local = int(info['FormKey'].split(':')[0], 16)
            texts = {resp['ResponseNumber']: resp['Text']['Value'] for resp in info.get('Responses') or []}
            infos[local] = (quests[topic['Quest']], topic['EditorID'], texts)
    return infos


def rename_old(fw, out_root):
    """Rename every .fuz installed under the old name rule to the engine's name; asserts nothing is left behind."""
    moved = 0
    for local, (quest, topic, texts) in sorted(plugin_lines().items()):
        for n in texts:
            old = fw.old_voice_name(quest, topic, local, n) + '.fuz'
            new = fw.voice_name(quest, topic, local, n) + '.fuz'
            if old == new:
                continue
            for vt in sorted(os.listdir(out_root)):
                src = os.path.join(out_root, vt, old)
                if os.path.isfile(src):
                    dst = os.path.join(out_root, vt, new)
                    if os.path.isfile(dst):
                        os.remove(dst)
                    os.rename(src, dst)
                    moved += 1
                    print('%s\\%s -> %s' % (vt, old, new))
    olds = {fw.old_voice_name(q, t, local, n) + '.fuz' for local, (q, t, texts) in plugin_lines().items() for n in texts
            if fw.old_voice_name(q, t, local, n) != fw.voice_name(q, t, local, n)}
    left = [os.path.join(vt, f) for vt in os.listdir(out_root) for f in os.listdir(os.path.join(out_root, vt)) if f in olds]
    assert not left, 'still under the old name: %s' % left
    print('\n%d files renamed under %s' % (moved, out_root))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--src', help='folder with <recording name>.mp3 / .wav')
    ap.add_argument('--only', help='comma-separated recording names')
    ap.add_argument('--gain', type=float, default=GAIN, help='volume factor (default %(default)s)')
    ap.add_argument('--target', default=os.path.join(TOOLS['modlistRoot'], 'mods', 'Zenderal - Pathless Hand'))
    ap.add_argument('--rename-old', action='store_true',
                    help='rename files installed under the old name rule (quest always cut to 10), then stop')
    args = ap.parse_args()
    fw = fogwood_voice()
    if args.rename_old:
        rename_old(fw, os.path.join(args.target, 'Sound', 'Voice', PLUGIN))
        return
    assert args.src, '--src is required'
    for exe in (fw.LIPGEN, fw.LIPFUZER, fw.XWMAENCODE):
        assert os.path.isfile(exe), 'missing ' + exe
    assert os.path.isfile(os.path.join(args.target, PLUGIN)), 'no %s in %s' % (PLUGIN, args.target)

    # one recording may answer several INFOs (2026-11-22: Halfcrown's "drop the job" line answers one topic per job
    # type): it is built once and installed under each INFO's name
    manifest = {}
    for e in json.load(open(MANIFEST, encoding='utf-8')):
        manifest.setdefault(e['file'], []).append(e)
    sheet = {r['file']: r for r in csv.DictReader(io.open(SHEET, encoding='utf-8-sig'))}
    infos = plugin_lines()
    voices = speaker_voices()
    for name in voices:
        print('%-14s voice %s' % (name, ', '.join(voices[name])))

    recordings = {}
    for f in sorted(os.listdir(args.src)):
        stem, ext = os.path.splitext(f)
        if ext.lower() in fw.SOURCE_EXTS:
            assert stem not in recordings, 'two recordings named %s' % stem
            recordings[stem] = os.path.join(args.src, f)
    if args.only:
        wanted = set(args.only.split(','))
        assert wanted <= set(recordings), 'no recording for %s' % sorted(wanted - set(recordings))
        recordings = {k: v for k, v in recordings.items() if k in wanted}
    unknown = sorted(set(recordings) - set(sheet))
    assert not unknown, 'recordings not in lines.csv (renamed?): %s' % unknown

    out_root = os.path.join(args.target, 'Sound', 'Voice', PLUGIN)
    work = tempfile.mkdtemp(prefix='pathless_voice_')
    done, not_built = 0, []
    for name, src in recordings.items():
        entries = manifest.get(name)
        if not entries:
            not_built.append(name)
            continue
        targets = []
        for entry in entries:
            quest, topic, texts = infos[int(entry['info'], 16)]
            n = entry['response']
            text = texts[n]
            assert (quest, topic) == (entry['quest'], entry['topic']), '%s: manifest says %s/%s, plugin %s/%s' % (
                name, entry['quest'], entry['topic'], quest, topic)
            assert text == entry['text'] == sheet[name]['text'], '%s: text differs between plugin, manifest and sheet:\n  %r\n  %r\n  %r' % (
                name, text, entry['text'], sheet[name]['text'])
            targets.append((quest, topic, int(entry['info'], 16), n))
        entry = entries[0]
        npc = 'PH_' + entry['npc']
        # a speaker with several bodies (the jail-break prisoners PH_ClientMale1, PH_ClientMale2...) speaks every one's voice
        speakers = [k for k in voices if k == npc or (k.startswith(npc) and k[len(npc):].isdigit())]
        assert speakers, '%s: no NPC %s in the plugin' % (name, npc)
        vts = sorted({vt for k in speakers for vt in voices[k]})
        wav = src if src.lower().endswith('.wav') else fw.decode_to_wav(src, os.path.join(work, name + '_src.wav'))
        data, fmt = fw.load_wav_mono_44k(wav)
        data = louder(data, args.gain)
        assert len(data) > fw.RATE * 0.2, '%s: %.2f s of audio' % (name, len(data) / float(fw.RATE))
        fuz = fw.build_fuz(work, name, data, text)
        for quest, topic, info, n in targets:
            file_name = fw.voice_name(quest, topic, info, n) + '.fuz'
            old_name = fw.old_voice_name(quest, topic, info, n) + '.fuz'
            for vt in vts:
                os.makedirs(os.path.join(out_root, vt), exist_ok=True)
                shutil.copyfile(fuz, os.path.join(out_root, vt, file_name))
                if old_name != file_name and os.path.isfile(os.path.join(out_root, vt, old_name)):
                    os.remove(os.path.join(out_root, vt, old_name))     # the old rule's copy, never read by the game
            print('%-16s %5.1f s  %s -> %s\\%s' % (name, len(data) / float(fw.RATE), entry['npc'], '+'.join(vts), file_name))
        done += 1
    shutil.rmtree(work, ignore_errors=True)
    print('\n%d recordings installed into %s' % (done, out_root))
    if not_built:
        print('%d recordings wait for their quest to be built (no INFO yet): %s' % (len(not_built), ', '.join(not_built)))
    silent = sorted(set(manifest) - set(recordings)) if not args.only else []
    if silent:
        print('%d lines in the plugin have no recording yet (silent): %s' % (len(silent), ', '.join(silent)))


if __name__ == '__main__':
    main()
