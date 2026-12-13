"""Bug hunt by playing: every trigger of every location, shops, saving and reloading, on the English build;
anything that goes wrong is replayed on the Japanese original to see whose bug it is.

  python playtest/play.py ROM triggers OUT [AREAS] [WORKERS]    stand in every trigger zone as every hero, press UP, fight, page on, wander
  python playtest/play.py ROM shops OUT SAVESDIR                go into every shop, press everything, leave; save, switch off, load
  python playtest/play.py ROM boot OUT                          title screen left alone, new game played blindly
  python playtest/play.py ROM one OUT AREA LOC ZONE HERO STAGE ROM(en|jp) SEED    one run, picture every 5 s

Flags: CPU outside game code, 10 s of black, 25 s of a frozen picture, and the game starting over by itself (reset).
Needs SNES_CORE, PM_WORLD_STATE, PM_SAVES like scenes.py.  SAVESDIR: made by `scenes.py ROM saves`."""
import sys, os, json, time, random, glob, multiprocessing as mp
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import scenes as S
from scenes import P, G, SNES
from PIL import Image
STAGES = {0: ['POPFUL_MAIL_2.0:1', 'start3'], 1: ['POPFUL_MAIL_2.0:1', 'POPFUL_MAIL_2.0:2'], 2: ['POPFUL_MAIL_2.0:2', 'POPFUL_MAIL (USA):4'],
          3: ['start3', 'POPFUL_MAIL (USA):3'], 4: ['start4', 'POPFUL_MAIL (USA):1'], 5: ['start5']}
_emu, _home, _st = {}, {}, {}

class Watch:
    """crash / black / frozen / reset, one sample per frame"""
    def __init__(self, e, fresh=False):
        self.e = e; self.h = P.detect.Health(P.valid_pc, bad_pc_frames=20, black_frames=600, frozen_frames=1500); e.trace(True, P.valid_pc)
        self.flags = not fresh and any(e.wram(0x300)[0x293:0x2B2]);      # (memory is full of junk right after power-on)
        self.bad = None; self.n = 0; self.heal = True
    def run(self, n, b=()):
        for _ in range(n):
            if self.bad: return False
            self.e.run(1, b); self.n += 1
            self.h.sample(self.e, self.n); w = self.e.wram(0x300)
            if self.h.issues and self.h.issues[0]['kind'] == 'frozen':     # only paused, or a menu waiting?
                f = self.e.frame.copy()
                for b2 in ('START', 'B', 'A', 'Y', 'RIGHT'):
                    self.e.run(5, [b2]); self.e.run(40)
                    if (self.e.frame != f).any(): self.h.issues.clear(); self.h.flagged.clear(); self.h.same_run = 0; break
            if self.h.issues: self.bad = (self.h.issues[0]['kind'], self.h.issues[0]['detail'])
            elif self.flags and not any(w[0x293:0x2B2]): self.bad = ('reset', 'the game started over by itself (frame %d)' % self.n)
            if self.n % 8 == 0 and self.heal and w[0x241] in (5, 0x13, 0x15, 0x17): self.e.poke(P.HP, [99])
        return True

def emu(rk):
    if rk not in _emu: _emu[rk] = SNES(G['roms'][rk])
    return _emu[rk]

def home(rk, area, hero, stage):
    k = (rk, area, hero, stage)
    if k not in _home:
        e = emu(rk); b = _st[stage]; e.trace(False); e.load(G['world']); e.poke(0xB000, G['13#9'][rk])
        if rk == 'en': e.poke(0x769, bytes.fromhex('30ff35ff3bff'))
        for lo, hi in ((0x200, 0x20A), (0x293, 0x2B2), (0x2B6, 0x364)): e.poke(lo, b[lo - 0x200:hi - 0x200])
        e.poke(P.AREA, [area]); e.poke(P.WARP_SUB, [1]); e.poke(P.CHAR, [hero]); e.poke(P.PARTY, [3]); e.run(2); e.run(4, ['START']); e.run(420)
        if len(_home) > 6: _home.clear()
        _home[k] = e.save()
    return _home[k]

def wander(w, rng, frames, talk=0.5):
    """play like an impatient person: run, jump, slash, try doors, page through talks, open the status screen"""
    end = w.n + frames
    while w.n < end and not w.bad:
        if w.e.wram(0x653)[0x652] == 0x20: w.run(4, ['A']); w.run(rng.choice((3, 8, 20))); continue
        a = rng.random()
        if a < .45:
            d = rng.choice(('LEFT', 'RIGHT'))
            for _ in range(rng.randint(2, 8)): w.run(6, [d]); w.run(4, [d, rng.choice(('B', 'Y', 'Y', 'B'))])
        elif a < .65: w.run(5, ['UP']); w.run(30)
        elif a < .8:
            for _ in range(6): w.run(3, ['Y']); w.run(4)
        elif a < .88: w.run(5, ['DOWN', 'B']); w.run(20)
        elif a < .94: w.run(5, [rng.choice(('X', 'L', 'R', 'SELECT', 'A'))]); w.run(20)
        else:                                                      # status screen and back
            w.run(5, ['START']); w.run(60)
            for _ in range(rng.randint(0, 6)): w.run(4, [rng.choice(('UP', 'DOWN', 'LEFT', 'RIGHT', 'A', 'L', 'R', 'Y'))]); w.run(14)
            w.run(5, ['START']); w.run(60)

def job(j):
    area, loc, zi, hero, stage, rk, seed, frames = j; e = emu(rk); h = home(rk, area, hero, stage); e.trace(False); e.load(h); r = dict(job=j, bad=None)
    def there():
        if area == 1 and loc == 3: return S.village(e)
        return S.goto(e, loc, 0x30, 0x10)
    if not there(): r['skip'] = 'cannot get there'; return r
    Z = S.zones(e); w0 = e.wram(0x300); r['scene'] = '%02X#%d' % (w0[0x241], w0[0x240])
    if zi >= len(Z) or Z[zi][0] != loc: r['skip'] = 'no such zone'; return r
    if not S.place(e, loc, Z[zi]): r['skip'] = 'cannot stand there'; return r
    return play(r, e, j, random.Random(seed), frames)

def play(r, e, j, rng, frames, shots=None):
    w = Watch(e); S.release(e); w.run(30); w.run(6, ['UP']); w.run(60); seen = set()
    while w.n < frames and not w.bad:
        wander(w, rng, 240); m = P.owner(P.ptr(e)) if j[5] == 'en' else None; seen.add(m)
        if shots is not None: shots.append(Image.fromarray(e.frame))
    r['bad'] = w.bad; x = e.wram(0x400); r['end'] = '%02X#%d loc %d at %d,%d' % (x[0x241], x[0x240], x[0x20A], x[S.X], x[S.Y])
    if w.bad:
        r['shot'] = os.path.join(G['out'], 'shots', 'play_%s.png' % '_'.join(str(q).replace(':', '-').replace(' ', '') for q in j[:7])); Image.fromarray(e.frame).save(r['shot'])
    e.trace(False); return r

def init(rom, out):
    sys.stdout = sys.stderr = open(os.devnull, 'w') if mp.current_process().name != 'MainProcess' else sys.stdout
    S.setup(rom, out); _st.update(S.stages())

def triggers(rom, out, areas, workers):
    init(rom, out); jobs = []
    for a in areas:
        for loc in range(8):
            if (a == 0 and loc > 1) or (a == 1 and loc > 3): break
            e = emu('en'); e.load(home('en', a, 0, STAGES[a][0]))
            if not (S.village(e) if a == 1 and loc == 3 else S.goto(e, loc, 0x30, 0x10)): print('area %d location %d: cannot get there' % (a, loc)); continue
            for zi, z in enumerate(S.zones(e)):
                if z[0] == loc: jobs += [(a, loc, zi, h, s, 'en', 1, 1800) for s in STAGES[a] for h in range(3)]
    jobs.sort(key=lambda j: (j[0], j[4], j[3])); T = time.time(); f = os.path.join(out, 'triggers.json')
    res = [r for r in json.load(open(f)) if not (r['bad'] and r['bad'][0] == 'hang')] if os.path.exists(f) else []      # carry on where a stopped run left off
    old = {tuple(r['job']) for r in res}; jobs = [j for j in jobs if j not in old]; print('%d runs of 30 s (%d done before)' % (len(jobs), len(res)), flush=True)
    for r in pool_run(rom, out, jobs, workers):
        if r['bad']:                                                # whose bug?  the original, same place, three different plays
            j = list(r['job']); r['jp'] = []
            for s in (1, 2, 3):
                j[5], j[6] = 'jp', s; q = next(pool_run(rom, out, [tuple(j)], 1)); r['jp'].append(q['bad'] or q.get('skip'))
            print('!!', r['job'], r.get('scene'), '->', r.get('end'), r['bad'], '| original:', r['jp'], flush=True)
        res.append(r); k = len(res)
        if k % 100 == 0: print('%d/%d  %.0f s' % (k, len(jobs) + len(old), time.time() - T), flush=True)
        if k % 50 == 0 or k == len(jobs) + len(old): json.dump(res, open(os.path.join(out, 'triggers.json'), 'w'))
    print('triggers: %d runs, %d skipped, %d problems, %.0f s' % (len(res), sum('skip' in r for r in res), sum(bool(r['bad']) for r in res), time.time() - T))

def _worker(conn, rom, out):
    init(rom, out)
    while True:
        j = conn.recv()
        if j is None: return
        _home.clear() if len(_home) > 6 else None
        try: conn.send(job(j))
        except Exception as x: conn.send(dict(job=j, bad=('tool error', repr(x)[:200])))

def pool_run(rom, out, jobs, workers, limit=120):
    """run jobs in worker processes; a run that takes longer than `limit` seconds is killed and reported as a hang
    (the emulator itself stops returning: the game is stuck somewhere no frame ever finishes)"""
    ctx = mp.get_context('spawn'); todo = list(jobs); busy = {}
    def start():
        a, b = ctx.Pipe(); p = ctx.Process(target=_worker, args=(b, rom, out), daemon=True); p.start(); return [p, a, None, 0, 0]
    W = [start() for _ in range(min(workers, len(todo)))]
    while todo or any(w[2] for w in W):
        for w in W:
            if w[2] is None and todo: w[2] = todo.pop(0); w[3] = time.time(); w[1].send(w[2])
        for w in W:
            if w[2] is None: continue
            if w[1].poll(0.05):
                r = w[1].recv(); w[2] = None; w[4] += 1; yield r
            elif time.time() - w[3] > limit + (0 if w[4] else 300):         # (a new worker first builds its ROMs)
                j = w[2]; w[0].kill(); w[:] = start(); yield dict(job=j, bad=('hang', 'no frame finished for %d s: the emulated game stopped' % limit))
    for w in W: w[1].send(None)

# ---------------------------------------------------------------- switch on, load, shop, save, switch off, load again
def boot_slot(rom, sram, slot):
    e = SNES(rom, sram=sram); w = Watch(e, True)
    for i in range(12):
        w.run(50)
        if i > 8: w.run(4, ['START' if i % 3 == 0 else 'A']); w.run(10)
    w.run(260); w.run(8, ['DOWN']); w.run(40); w.run(8, ['START']); w.run(400)
    for _ in range(slot): w.run(3, ['DOWN']); w.run(60)
    w.run(8, ['START']); w.run(100); w.run(8, ['START']); w.run(420); w.flags = any(e.wram(0x300)[0x293:0x2B2]); return e, w

def in_shop(e): return all(abs(e.frame[y, 20].astype(int) - (80, 16, 112)).sum() < 40 for y in (170, 180))

def visit(w, rng, shot):
    """buy every item twice, cash in, heal, save, change the text speed, look at the buttons, then press anything; B = yes, Y = back"""
    e = w.e
    def tap(b, n=1, t=24):
        for _ in range(n): w.run(4, [b]); w.run(t)
    def enter():
        for _ in range(3):
            if in_shop(e): return True
            x = e.wram(0x400)
            if (x[S.X], x[S.Y], x[0x20A]) != door: S.goto(e, door[2], door[0], door[1], 30); S.release(e)
            tap('UP', 1, 300)
        return in_shop(e)
    def menu(k): tap('Y', 4, 60); ok = enter(); tap('LEFT', 5); tap('RIGHT', k); return ok
    w.run(40); x = e.wram(0x400); door = (x[S.X], x[S.Y], x[0x20A]); e.poke(0x206, [0xF4, 1]); tap('UP', 1, 300); inside = in_shop(e)
    if not inside: wander(w, rng, 1800); shot('none'); return False
    for item in range(7):
        for _ in range(2): menu(0); tap('B', 1, 110); tap('DOWN', item); shot('buy%d' % item); tap('B', 1, 110); shot('that%d' % item); tap('B', 3, 130)
    menu(1); tap('B', 1, 130); shot('cash'); tap('B', 3, 130)
    menu(2); w.heal = False; e.poke(P.HP, [5]); tap('B', 1, 130); shot('heal'); tap('B', 3, 130); w.heal = True
    menu(3); tap('B', 1, 130); tap('RIGHT', 1); tap('B', 1, 160); shot('save1'); tap('B', 1, 160); shot('save2'); tap('B', 1, 160); shot('save3'); tap('B', 2, 160)
    w.sram = e.sram()[:0x2000]
    menu(3); tap('B', 1, 130); tap('RIGHT', 2); tap('B', 1, 130); shot('speed'); tap('RIGHT', 1); tap('B', 2, 130)
    menu(3); tap('B', 1, 130); tap('B', 2, 130); shot('keys'); tap('DOWN', 3); tap('START', 1, 130); tap('B', 2, 60)
    for k in range(120):
        if w.bad: break
        tap(rng.choice(('B', 'B', 'B', 'B', 'LEFT', 'RIGHT', 'RIGHT', 'DOWN', 'UP', 'Y', 'L', 'R', 'X', 'A', 'START')), 1, rng.choice((8, 24, 60)))
        if k % 12 == 11: enter()
    shot('end'); return True

def shops(rom, out, folder):
    init(rom, out); os.makedirs(os.path.join(out, 'shots'), exist_ok=True); R = {'en': open(rom, 'rb').read(), 'jp': open(P.JP_ROM, 'rb').read()}; bad = runs = 0; res = []
    for f in sorted(glob.glob(folder + '/*.srm')):
        for slot in range(4):
            for hero in range(3):
                for rk in ('en', 'jp'):
                    if rk == 'jp' and not res[-1]['bad']: continue
                    s = bytearray(open(f, 'rb').read())
                    for c in (0, 0x400):                             # the same save with another hero in front
                        o = slot * 0x800 + c; b = s[o:o + 0x3D5]; b[2] = hero; b[3] = 3; t = sum(b) & 0xFFFF; s[o:o + 0x3D7] = b + bytes([t & 255, t >> 8])
                    e, w = boot_slot(R[rk], bytes(s), slot); x = e.wram(0x400); start = (x[0x200], x[0x20A]); rng = random.Random(hero); inside = False
                    name = '%s_%d_%d_%s' % (os.path.basename(f)[18:19], slot + 1, hero, rk)
                    inside = visit(w, rng, lambda t: Image.fromarray(e.frame).save(os.path.join(out, 'shots', 'shop_%s_%s.png' % (name, t))))
                    sr = getattr(w, 'sram', None) or e.sram()[:0x2000]; saved = [k for k in range(4) if sum(sr[k * 0x800:k * 0x800 + 0x3D5]) & 0xFFFF == sr[k * 0x800 + 0x3D5] | sr[k * 0x800 + 0x3D6] << 8]
                    changed = sr != bytes(s)[:0x2000]; wrote = [k for k in range(4) if sr[k * 0x800:k * 0x800 + 0x3D7] != bytes(s)[k * 0x800:k * 0x800 + 0x3D7]]; again = None
                    if not w.bad and wrote:                            # it saved: power off, load that file
                        e2, w2 = boot_slot(R[rk], sr, wrote[0]); x2 = e2.wram(0x400); again = (x2[0x200], x2[0x20A]); w = w2 if w2.bad else w
                    r = dict(file=os.path.basename(f), slot=slot + 1, hero=hero, rom=rk, start=start, shop=bool(inside), wrote=wrote, again=again, good_slots=saved, bad=w.bad); res.append(r); runs += 1
                    odd = w.bad or (again and again != start) or len(saved) < 4
                    if odd: bad += 1; print('!!', r, flush=True)
            print(os.path.basename(f), 'slot', slot + 1, 'done; shop opened:', [q['shop'] for q in res if q['file'] == os.path.basename(f) and q['slot'] == slot + 1], 'saved:', [q['wrote'] for q in res if q['file'] == os.path.basename(f) and q['slot'] == slot + 1], flush=True)
            json.dump(res, open(os.path.join(out, 'shops.json'), 'w'))
    print('shops: %d runs, %d to look at' % (runs, bad))

def boot(rom, out):
    init(rom, out)
    for rk, R in (('en', open(rom, 'rb').read()), ('jp', open(P.JP_ROM, 'rb').read())):
        e = SNES(R); w = Watch(e, True); w.run(18000); print(rk, 'title left alone 5 minutes:', w.bad, flush=True)
        for seed in (1, 2, 3):
            e = SNES(R); w = Watch(e, True); w.h.black_frames = 900; rng = random.Random(seed); w.run(500)
            for _ in range(40): w.run(4, ['START' if rng.random() < .3 else 'A']); w.run(50)
            wander(w, rng, 12000); x = e.wram(0x400); print(rk, 'new game, play', seed, w.bad, 'ends at %02X#%d' % (x[0x241], x[0x240]), flush=True)
            Image.fromarray(e.frame).save(os.path.join(out, 'shots', 'boot_%s_%d.png' % (rk, seed)))

if __name__ == '__main__':
    rom, cmd, out = os.path.abspath(sys.argv[1]), sys.argv[2], os.path.abspath(sys.argv[3]); os.makedirs(os.path.join(out, 'shots'), exist_ok=True)
    if cmd == 'triggers': triggers(rom, out, [int(c) for c in (sys.argv[4] if len(sys.argv) > 4 else '012345')], int(sys.argv[5]) if len(sys.argv) > 5 else 2)
    elif cmd == 'shops': shops(rom, out, sys.argv[4])
    elif cmd == 'boot': boot(rom, out)
    elif cmd == 'one':
        init(rom, out); a = sys.argv[4:]; j = (int(a[0]), int(a[1]), int(a[2]), int(a[3]), a[4], a[5], int(a[6]), 1800); sh = []
        _play = play; globals()['play'] = lambda *q: _play(*q, shots=sh); print(job(j))
        im = Image.new('RGB', (4 * 256, (len(sh) + 3) // 4 * 224))
        for i, f in enumerate(sh): im.paste(f, (i % 4 * 256, i // 4 * 224))
        im.save(os.path.join(out, 'one.png'))
