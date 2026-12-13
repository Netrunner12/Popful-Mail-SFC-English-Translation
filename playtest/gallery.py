"""One searchable page of the real in-game screens made by scenes.py:  python playtest/gallery.py RUNDIR   [--all] -> RUNDIR/index.html
RUNDIR holds one folder per tour (log.json + shots/). Prints how much of the dialogue has a real screen."""
import sys, os, json, glob, re, hashlib, html, contextlib, io
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..'))
run = os.path.abspath(sys.argv[1]); os.chdir(ROOT); sys.path.insert(0, ROOT + '/patch')
with contextlib.redirect_stdout(io.StringIO()): import dryrun as D
sys.path.insert(0, HERE); import readbox as RB; WANT = RB.script(); ALL = "--all" in sys.argv          # --all: every picture under the message it was filmed for, no text check
AREA = ['Port Meene', 'Elven Jungle', 'Ancient Caves', 'Gades Ruins', 'Hagel Island', 'Castle Alcazar']; HERO = ['Mail', 'Tatto', 'Gaw']
def plain(t):
    t = re.sub(r'\{\[=?([^\]]*)\]\}|〔[=+]?([^〕]*)〕|【\+?([^】]*)】', lambda m: '' if 'NARR' in m.group(0) else (m.group(1) or m.group(2) or m.group(3)) + ': ', t)
    t = re.sub(r'<[^>]*>|⟨[^⟩]*⟩|[«»‹⟪⟫¦§⇥⏸⏹■]', '', t).replace('◖◗', '--')
    return re.sub(r'\s+', ' ', re.sub('[⏎▼▽]', ' ', t)).strip()
def blank(f):
    """no letters in the box (caught while the frame was still opening)"""
    a = np.asarray(Image.open(f).convert('RGB'), np.int16)[10:76, 6:250]; bright = a.min(2) > 200; gold = (a[..., 0] > 200) & (a[..., 1] > 130) & (a[..., 2] < 110); green = (a[..., 1] > 150) & (a[..., 0] < 110)
    red = (a[..., 0] > 215) & (a[..., 1] < 12) & (a[..., 2] < 12)
    return (bright | gold | green | red).sum() < 5
ORDER = {}                                                    # message -> (scene, place in the scene)
for s, k, o, ms in D.stream_jobs():
    for i, (a, b, m) in enumerate(ms):
        if m: ORDER.setdefault(m, ((s, k), i))
NAMES = WANT.get('names', set()); IDX = {}
for m, ls in WANT.items():
    if m != 'names':
        for l in ls: IDX.setdefault(l, set()).add(m)
def file_under(lines, mid):
    """the message whose text the picture shows (the scene tour sometimes files a box one talk early or late);
    None for a frame with no text box at all"""
    if not re.sub(r'[?/\s]', '', ''.join(lines)): return None
    got = [g for g in (RB.norm(x) for x in lines) if g and g not in NAMES]
    if not got or RB.shows(lines, WANT.get(mid, ())): return mid
    hits = {}
    for g in got:
        for l, ms in IDX.items():
            if g == l or (len(l) >= 4 and l in g) or (len(g) >= 4 and g in l):
                for m in ms: hits[m] = hits.get(m, 0) + (2 if g == l else 1)      # a whole line beats part of one
    if not hits: return mid                                       # posters, big letters: nothing to compare
    sc, at = ORDER.get(mid, (None, 0))
    return max(hits, key=lambda m: (hits[m], ORDER.get(m, (0,))[0] == sc, -abs(ORDER.get(m, (0, 10 ** 6))[1] - at)))
import branches; B = branches.branches(); PARENT, HEROES, MIDBOX = B       # parts of a talk that only follow another message
cards = {}; seen = set(); moved = empty = partial = 0
for lg in sorted(glob.glob(run + '/*/log.json')):
    d = json.load(open(lg)); name = os.path.basename(os.path.dirname(lg))
    for r in d['log']:
        p = '%s/shots/%s' % (name, r['file']); h = hashlib.md5(open(os.path.join(run, p), 'rb').read()).hexdigest()
        if (r['id'], h) in seen: continue
        seen.add((r['id'], h))
        if blank(os.path.join(run, p)): continue
        mid = r['id']; also = []
        if not ALL:
            if branches.improper(r, d['hero'], B): partial += 1; continue          # started inside a branch: no player sees this box
            L = RB.read(os.path.join(run, p)); mid = file_under(L, mid)
            full = {RB.norm(x) for x in L if RB.norm(x)}                  # one box can hold a message and the branch that ends it
            also = [u for u in MIDBOX if u != mid and PARENT[u] == mid and d['hero'] in HEROES.get(u, {0, 1, 2}) and max(WANT.get(u) or {''}, key=len) in full]
            if mid is None: empty += 1; continue
            if mid != r['id']:
                moved += 1
                if (mid, h) in seen: continue
                seen.add((mid, h))
        for m in [mid] + also: cards.setdefault(m, []).append((r['area'], d['hero'], p, r.get('at') == 'called'))
used = {m for s, k, o, ms in D.stream_jobs() for a, b, m in ms if m and not D.wrapped.get(m, '=').startswith('=')}
got = used & set(cards); miss = sorted(used - got)
out = []
for m in sorted(cards):
    t = plain(D.wrapped.get(m, '')); L = sorted(cards[m], key=lambda c: c[3])
    first = {}; [first.setdefault(c[1], c) for c in L]; L = (list(first.values()) + [c for c in L if c not in first.values()])[:6]
    ar = ' '.join(sorted({'a%d' % c[0] for c in cards[m]})); he = ' '.join(sorted({'h%d' % c[1] for c in cards[m]}))
    s = D.wrapped.get(m, ''); co = {x for c in cards[m] for x in RB.colours(os.path.join(run, c[2]))}
    co |= {'red'} if re.search('‹(?!»)', s) else set(); co = ' '.join(sorted(co | ({'green'} if 'NARR' in s else set())))      # the script knows red lines of dots
    out.append('<article class="%s %s %s" data-t="%s"><h2>%s</h2><p>%s</p>%s</article>' % (ar, he, co, html.escape((m + ' ' + t).lower(), True), m, html.escape(t),
               ''.join('<figure><img loading="lazy" src="%s" alt=""><figcaption>%s, leading with %s%s</figcaption></figure>' % (c[2], AREA[c[0]], HERO[c[1]], ' (called up)' if c[3] else ' (played)') for c in L)))
page = '''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Popful Mail: real screens</title><style>
body{font:16px/1.5 system-ui,sans-serif;margin:0;background:#14161a;color:#e8e8e6}header{position:sticky;top:0;background:#1d2026;padding:12px 20px;display:flex;gap:12px;flex-wrap:wrap;align-items:center}
h1{font-size:18px;margin:0 12px 0 0}input,select{font:inherit;padding:6px 10px;border:1px solid #555;border-radius:6px;background:#111;color:inherit}input{flex:1;min-width:200px}
main{padding:20px}article{margin:0 0 32px;content-visibility:auto;contain-intrinsic-size:auto 580px}h2{font-size:16px;margin:0;color:#f0b040}p{margin:2px 0 8px;max-width:80ch}figure{display:inline-block;margin:0 12px 12px 0}
img{width:512px;max-width:100%%;image-rendering:pixelated;display:block}figcaption{font-size:13px;color:#aaa}</style>
<header><h1>Popful Mail: real screens</h1><input id="q" type="search" placeholder="Search text or message number" aria-label="Search"><select id="a" aria-label="Place"><option value="">Every place</option>%s</select>
<select id="h" aria-label="Lead character"><option value="">Every lead character</option>%s</select><select id="c" aria-label="Text colour"><option value="">Every text colour</option><option value="green">Green text</option><option value="red">Red text</option></select><span id="n"></span></header><main><p>Every picture is the running game. "Played" means the hero walked up and triggered it. "Called up" means the game was told to start that talk in its own place, so the people around may differ from that moment of the story.</p>%s</main>
<script>const A=[...document.querySelectorAll('article')],$=i=>document.getElementById(i);function f(){let n=0;for(const e of A){const s=e.dataset.t.includes($('q').value.toLowerCase())&&(!$('a').value||e.classList.contains($('a').value))&&(!$('h').value||e.classList.contains($('h').value))&&(!$('c').value||e.classList.contains($('c').value));e.hidden=!s;n+=s}$('n').textContent=n+' messages'}
for(const i of['q','a','h','c'])$(i).oninput=f;f()</script></html>''' % (''.join('<option value="a%d">%s</option>' % x for x in enumerate(AREA)), ''.join('<option value="h%d">%s</option>' % x for x in enumerate(HERO)), '\n'.join(out))
open(run + '/index.html', 'w', encoding='utf-8').write(page)
json.dump(miss, open(run + '/missing.json', 'w'))
by = {}
for m in used: a, b = by.get(D._SK.get(m), (0, 0)); by[D._SK.get(m)] = (a + (m in got), b + 1)
print('real screens: %d of %d messages (%d%%); still missing: missing.json; %d pictures filed under the message they show; %d frames with no text box and %d boxes started partway left out' % (len(got), len(used), 100 * len(got) // len(used), moved, empty, partial))
print('  '.join('%s %d/%d' % (k, *v) for k, v in sorted(by.items(), key=lambda t: str(t[0]))))
