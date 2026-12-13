"""Read the letters of the message window off a screenshot (the patch's own 5x9 font on its 8x16 grid).
  python playtest/readbox.py RUNDIR    compare every picture of scenes.py with the script"""
import sys, os, re, json, glob, io, contextlib, collections
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..')); sys.path.insert(0, ROOT + '/patch')
import font_en
COL = np.array([(248, 252, 248), (0, 220, 56), (232, 180, 0), (224, 0, 0), (248, 56, 56), (248, 136, 0), (248, 180, 0)])
GL = {}
for c, rows in font_en.G.items():
    if len(c) == 1 and any('#' in r for r in rows): GL.setdefault(tuple(''.join('#' if x == '#' else '.' for x in r.ljust(5, '.')[:5]) for r in (list(rows) + ['.....'] * 9)[:9]), c)
KEY = np.array([[[x == '#' for x in r] for r in k] for k in GL]); CH = list(GL.values())

def read(path):
    """the window's text lines ('' for an empty row); letters it cannot make out are '?'"""
    a = np.asarray(Image.open(path).convert('RGB')).astype(int) if isinstance(path, str) else path.astype(int)
    m = (np.abs(a[:, :, None, :] - COL[None, None]).max(3) <= 12).any(2); out = []
    for r in range(4):
        s = ''
        for k in range(30):
            g = m[25 + 16 * r:34 + 16 * r, 9 + 8 * k:14 + 8 * k]
            if not g.any(): s += ' '; continue
            d = (KEY != g).sum((1, 2)); i = int(d.argmin()); s += CH[i] if d[i] <= 1 else '?'
        out.append(s.rstrip())
    return out

def colours(path):
    """which letter colours the window shows: {'green', 'red'} (two letters or more, so scenery behind the box does not count)"""
    a = np.asarray(Image.open(path).convert('RGB')).astype(int); out = set()
    for name, cs in (('green', [(0, 220, 56)]), ('red', [(224, 0, 0), (248, 56, 56)])):
        m = (np.abs(a[:, :, None, :] - np.array(cs)[None, None]).max(3) <= 12).any(2); n = 0
        for r in range(4):
            for k in range(30):
                g = m[25 + 16 * r:34 + 16 * r, 9 + 8 * k:14 + 8 * k]
                if g.sum() >= 5 and (KEY != g).sum((1, 2)).min() <= 1: n += 1
        if n >= 2: out.add(name)
    return out

norm = lambda t: re.sub(r"[^A-Za-z0-9!]", '', t)
def script():
    """{message id: its lines as they should appear}, letters only"""
    with contextlib.redirect_stdout(io.StringIO()): import dryrun as D
    out = {}
    for m, t in D.wrapped.items():
        t = re.sub(r'\{\[=?([^\]]*)\]\}|〔[=+]?([^〕]*)〕|【\+?([^】]*)】', '\n', t)
        out[m] = {x for x in (norm(re.sub(r'⟨[^⟩]*⟩|⏸\d?', '', q)) for q in re.split(r'[⏎▼▽■⏹\n]|<0D:[^>]*>|<10:[^>]*>|<14:[^>]*>|<1C:[^>]*>|<1A>|<1B>|<1[0-9D]:[^>]*>', t)) if x}
    for x in open(ROOT + '/patch/names.tsv', encoding='utf-8').read().splitlines()[1:]:
        out.setdefault('names', set()).add(norm(x.split('	')[-1]))
    for t in D.wrapped.values():
        for a in re.findall(r'\{\[=?([^\]]*)\]\}|〔[=+]?([^〕]*)〕|【\+?([^】]*)】', t): out.setdefault('names', set()).add(norm(''.join(a)))
    return out

def shows(lines, want):
    """does the window show part of this message?"""
    got = [norm(x) for x in lines if norm(x)]
    if not want: return True                                   # nothing but dots: nothing to compare
    return any(g == w or (len(w) >= 4 and w in g) or (len(g) >= 4 and g in w) for g in got for w in want)

if __name__ == '__main__':
    run = os.path.abspath(sys.argv[1]); os.chdir(ROOT); S = script(); every = set().union(*S.values()); ok = collections.Counter(); odd = collections.Counter(); ex = {}; n = 0; cannot = 0
    for lg in sorted(glob.glob(run + '/*/log.json')):
        for r in json.load(open(lg))['log']:
            p = os.path.join(os.path.dirname(lg), 'shots', r['file']); L = read(p); n += 1; ok[r['id']] += shows(L, S.get(r['id'], ())); cannot += any('?' in x for x in L)
            for x in L[0:]:
                g = norm(x)
                if len(g) > 5 and g not in every and not any(g in w for w in every): odd[x.strip()] += 1; ex[x.strip()] = p
    bad = sorted(m for m in ok if not ok[m]); print('%d pictures, %d with a letter that cannot be read; %d messages with no picture that shows them: %s' % (n, cannot, len(bad), ' '.join(bad[:80])))
    print('%d lines on screen that are in no message:' % len(odd))
    for x, c in odd.most_common(60): print('  %3d  %-32s %s' % (c, x, os.path.relpath(ex[x], run)))
