"""Prepare the next day's three picks and their cards.

Usage: python3 makepicks.py YYYY-MM-DD
Writes picks_<date>.json  [{id, home, away, p, ms, league, card, home_hex, away_hex}]
and builds one landscape card per pick at x/<id>.png (also copied to /downloads/).

Pick order: league audience weight first, then how decisive the model is.
Team colours are taken from the crest itself so no colour table is needed.
"""
import json, sys, subprocess, urllib.request, os, datetime
from PIL import Image

WEIGHT = {
    'دوري روشن السعودي': 5.0, 'الدوري الإنجليزي': 4.6, 'الدوري الإسباني': 4.6,
    'دوري أبطال أوروبا': 4.4, 'الدوري الإيطالي': 3.6, 'الدوري الألماني': 3.6,
    'الدوري الفرنسي': 3.0, 'البطولة الاحترافية المغربية': 3.4,
    'دوري أدنوك للمحترفين': 2.6, 'دوري نجوم قطر': 2.6, 'الرابطة المحترفة الجزائرية': 2.4,
    'الدوري الأوروبي': 3.0,
}
DEFAULT = '#1E5AA8'
# clubs whose crest colour is not their club colour
OVERRIDE = {'يوفنتوس': '#111111', 'ريال مدريد': '#FEBE10', 'إنتر': '#0B5CA8',
            'ميلان': '#C8102E', 'نيوكاسل': '#241F20', 'توتنهام': '#0B1B3A',
            'الحزم': '#12335C', 'الأهلي': '#00693E',
            'الفتح': '#0A3A24', 'الشباب': '#111111',
            'الهلال': '#0B1E3F', 'أبها': '#8C1D18',
            'الدرعية': '#3A2A1A', 'الخليج': '#04351F',
            'برشلونة': '#004D98', 'كوفنتري': '#3DAEE9',
            'رايو فاييكانو': '#C8102E',
            'أستون فيلا': '#670E36',
            'الوصل': '#8A6D00', 'يونايتد': '#2B2B2B'}

def dominant(path):
    try:
        im = Image.open(path).convert('RGBA')
    except Exception:
        return DEFAULT
    im.thumbnail((64, 64))
    best, best_score = None, -1
    counts = {}
    for r, g, b, a in im.getdata():
        if a < 200:
            continue
        mx, mn = max(r, g, b), min(r, g, b)
        if mx > 235 and mn > 215:   # near white
            continue
        if mx < 45:                 # near black
            continue
        key = (r // 24, g // 24, b // 24)
        counts[key] = counts.get(key, 0) + 1
        sat = (mx - mn) / max(1, mx)
        score = counts[key] * (0.35 + sat)
        if score > best_score:
            best_score, best = score, (r, g, b)
    if not best:
        return DEFAULT
    return '#%02X%02X%02X' % best

def logo(m, side):
    url = m[side]['l']
    tid = url.split('/')[-1].replace('.png', '')
    p = 'x/logos/t%s.png' % tid
    if not os.path.exists(p):
        os.makedirs('x/logos', exist_ok=True)
        urllib.request.urlretrieve(url, p)
    return p

def main():
    day = sys.argv[1]
    d = json.load(open('data.json'))
    cand = [m for m in d['matches']
            if datetime.datetime.utcfromtimestamp(m['ts']).strftime('%Y-%m-%d') == day]
    if not cand:
        print('no matches for', day)
        sys.exit(1)
    if '--ids' in sys.argv:
        ids = sys.argv[sys.argv.index('--ids') + 1].split(',')
        byid = {m['id']: m for m in cand}
        missing = [i for i in ids if i not in byid]
        if missing:
            print('not on that day:', missing)
            sys.exit(1)
        cand = [byid[i] for i in ids]
    else:
        cand.sort(key=lambda m: -(WEIGHT.get(m['league'], 2.0) + max(m['p']) / 100.0))
    picks = []
    for m in cand[:3]:
        hl, al = logo(m, 'home'), logo(m, 'away')
        hc, ac = OVERRIDE.get(m['home']['n'], dominant(hl)), OVERRIDE.get(m['away']['n'], dominant(al))
        h1, h2 = hc.lstrip('#'), ac.lstrip('#')
        dd = sum(abs(int(h1[i:i+2], 16) - int(h2[i:i+2], 16)) for i in (0, 2, 4))
        if dd < 150:
            rgb = [int(h2[i:i+2], 16) for i in (0, 2, 4)]
            ac = '#%02X%02X%02X' % tuple(max(0, int(c * 0.55)) for c in rgb)
        out = 'x/%s.png' % m['id']
        score = '%d-%d' % tuple(m['ms'])
        subprocess.run([sys.executable, 'x/vs3.py', hl, al, m['home']['n'], m['away']['n'],
                        str(m['p'][0]), str(m['p'][1]), str(m['p'][2]), score,
                        m['league'], hc.lstrip('#'), ac.lstrip('#'), out], check=True)
        subprocess.run(['cp', out, '/downloads/%s.png' % m['id']], check=True)
        picks.append({'id': m['id'], 'home': m['home']['n'], 'away': m['away']['n'],
                      'p': m['p'], 'ms': m['ms'], 'league': m['league'],
                      'card': '/downloads/%s.png' % m['id'],
                      'home_hex': hc, 'away_hex': ac})
        print(m['id'], m['home']['n'], 'x', m['away']['n'], m['p'], score, hc, ac)
    json.dump(picks, open('picks_%s.json' % day, 'w'), ensure_ascii=False, indent=1)
    print('wrote picks_%s.json with %d picks' % (day, len(picks)))

main()
