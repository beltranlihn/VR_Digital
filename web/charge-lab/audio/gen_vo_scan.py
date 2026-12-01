# the two new Hall lines for the scan (drafts): Alma's voice and recipe, straight from ElevenLabs, no processing
import json, os, sys, wave
ROOT = r'C:\Users\beltr\Desktop\Alma Digital Studio\Projects\VR Unreal'
sys.path.insert(0, os.path.join(ROOT, 'tools', 'innercanvas'))
import gen_vo_ic as ic
OUT = os.path.join(ROOT, 'web', 'charge-lab', 'audio')
LINES = {
    'VO_SCAN_A': 'Before we begin, rest both hands on the platform in front of you.',
    'VO_SCAN_B': "You've been scanned... Now this place knows you.",
}
only = sys.argv[1:] or list(LINES)
meta = {}
mp = os.path.join(OUT, 'vo_scan.json')
if os.path.exists(mp): meta = json.load(open(mp, encoding='utf-8'))
for k in only:
    out = os.path.join(OUT, k + '.wav')
    r = ic.tts_raw(LINES[k], out)
    if not r: print('FAILED', k); continue
    with wave.open(out) as w: dur = w.getnframes() / w.getframerate()
    meta[k] = {'text': LINES[k], 'dur': round(dur, 3), 'words': r['words']}
    print(k, round(dur, 2), 's')
json.dump(meta, open(mp, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
