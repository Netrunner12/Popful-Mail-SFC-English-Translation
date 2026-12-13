"""Messages that are really one branch of an earlier message (hero switch <10>, story tests <14>/<1C>).
Started on their own they show a box no player sees: the beginning is missing, or the wrong hero leads.
  branches() -> (PARENT {id: parent id}, HEROES {id: heroes who get it}, MIDBOX {ids whose box begins in the parent})
  python playtest/branches.py RUNDIR ROM OUTPREFIX   films the ones RUNDIR has no proper picture of, from the parent's start"""
import sys, os, re, io, json, glob, contextlib
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..'))
for p in ('tools', 'patch', 'playtest'): sys.path.insert(0, os.path.join(ROOT, p))

def branches():
    with contextlib.redirect_stdout(io.StringIO()): import dryrun as D
    parent, heroes, mid = {}, {}, set()
    for s, k, o, ms in D.stream_jobs():
        at = {a + 0xC000 & 0xFFFF: m for a, b, m in ms if m}
        for a, b, m in ms:
            for q in re.finditer(r'<(10|14|1C):([0-9a-f]+)>', D.wrapped.get(m, '') if m else ''):
                c, h = q.groups(); h = h if c == '10' else h[4:]
                box = re.split(r'<0D:[^>]*>', re.split('[▼▽■⏹]', D.wrapped[m][:q.start()])[-1])[-1]
                seen = re.sub(r'<[^>]*>|⟨[^⟩]*⟩|⏸\d?|[§⇥⏎«»‹⟪⟫¦ ]', '', box)
                ps = [int(h[i + 2:i + 4] + h[i:i + 2], 16) for i in range(0, len(h) - 3, 4)]
                for j, p in enumerate(ps):
                    u = at.get(p)
                    if not u or u == m: continue
                    parent.setdefault(u, m)
                    if seen: mid.add(u)
                    if c == '10' and len(ps) == 3: heroes.setdefault(u, set()).add(j)
    return parent, heroes, mid

def improper(r, hero, B):
    """a called-up picture whose talk was started inside a branch, or with a hero who never gets it"""
    u = r.get('start')
    return r.get('at') == 'called' and not r.get('parent') and (u in B[2] or (u in B[1] and hero not in B[1][u]))

if __name__ == '__main__':
    run, rom, out = (os.path.abspath(x) for x in sys.argv[1:4]); B = branches(); parent, heroes, mid = B; have = set()
    import scenes as S, readbox as R
    W = R.script()
    for lg in glob.glob(run + '/*/log.json'):
        d = json.load(open(lg))
        for r in d['log']:
            if not improper(r, d['hero'], B) and r['id'] in parent | dict.fromkeys(parent.values()):
                L = [R.norm(x) for x in R.read(os.path.join(os.path.dirname(lg), 'shots', r['file']))]
                have |= {u for u in parent if (u == r['id'] or parent[u] == r['id']) and any(x in W.get(u, ()) for x in L if x)}
    need = sorted(u for u in parent if (u in mid or u in heroes) and u not in have)
    print('to film:', ' '.join(need), flush=True)
    S.setup(rom, out + '_tmp'); sw = S.switches; S.switches = lambda m: sw(parent.get(m, m))
    e = S.EMU()
    for u in need:
        p = parent[u]
        while p in parent: p = parent[p]
        S.START[u] = S.G['msgs'][p]
    sc = {'%02X#%d' % k: a for k, a in S.SCENE_AREA.items()}
    for a in range(6):
        for h in range(3):
            todo = [u for u in need if sc.get(S.G['meta'].get(u, {}).get('scene')) == a and h == min(heroes.get(u, {0}))]
            if not todo: continue
            d = '%s_a%d_h%d' % (out, a, h); S.call(a, h, d, todo); f = d + '/log.json'; j = json.load(open(f))
            for r in j['log']: r['parent'] = parent.get(r.get('start'))
            json.dump(j, open(f, 'w'))
