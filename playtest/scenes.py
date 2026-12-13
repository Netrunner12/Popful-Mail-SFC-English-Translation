"""Real in-game screens: warp to a place with real story progress, stand on the trigger, press the button, film it.
(tools/preview/shoot.py puts a message's text into a Port Meene street talk instead; that is a mock-up.)

  python playtest/scenes.py ROM tour STAGE AREA HERO SECONDS OUTDIR   visit every trigger and NPC of an area, keep the progress
  python playtest/scenes.py ROM search STAGE AREA HERO SECONDS OUTDIR [LOCS]   every version of every talk (flips story switches)
  python playtest/scenes.py ROM call AREA HERO OUTDIR [IDS or missing.json]   start talks directly, in the place they belong to
  python playtest/scenes.py ROM opening OUTDIR                         a new game from the title screen to free play
  python playtest/scenes.py ROM saves OUTDIR                          ready-made in-game saves, four places per file
  python playtest/scenes.py ROM srm OUT.srm STATE.z [STATE.z ...]     in-game save file: one slot per kept state

STAGE: a name in STAGES (made from PM_SAVES, a folder of the player's own .srm files).
OUTDIR gets shots/<ID>_<Hero>_<n>.png (full screen), states/<ID>.z (the moment before the talk) and log.json.
Needs SNES_CORE and PM_WORLD_STATE (a world-map state of the emulator wrapper)."""
import sys, os, json, pickle, time, zlib
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..'))
sys.path[:0] = [HERE, ROOT + '/tools', ROOT + '/patch']
from profiles import popful_mail as P
from snestest.emu import SNES
from pmlz import decompress
from PIL import Image
G = P.G
BANK = [0x13, 0x05, 0x05, 0x13, 0x15, 0x17]                       # scene bank of each area ($025D)
TABLE = [[0] * 8, [0, 1, 2, 3, 0, 0, 0, 0], [4, 5, 6, 4, 4, 7, 4, 8], [1, 2, 3, 4, 5, 6, 7, 8],
         [0, 0, 1, 2, 3, 4, 5, 6], [5, 6, 7, 8, 9, 10, 11, 12]]   # scene number of each location ($0263)
ORIG = {}
X, Y, FX, FY, MSGID, KIND = 0x37D, 0x396, 0x3AF, 0x3C8, 0x490, 0x50D       # object arrays, 25 entries each, 0 = the hero

# ---------------------------------------------------------------- story progress
def stages():
    """save blocks ($0200-$05D4) by stage: the player's saves, and area starts made by clearing later flags"""
    d = os.environ.get('PM_SAVES'); out = {}
    for f in sorted(os.listdir(d)) if d else []:
        if not f.endswith('.srm'): continue
        s = open(os.path.join(d, f), 'rb').read()
        for k in range(4):
            b = s[k * 0x800:k * 0x800 + 0x3D5]
            if any(b) and sum(b) & 0xFFFF == s[k * 0x800 + 0x3D5] | s[k * 0x800 + 0x3D6] << 8 and b[0] < 6 and 0 < b[3] < 4:
                out['%s:%d' % (f[:-4], k + 1)] = b
    for f in sorted(os.listdir(d)) if d else []:                  # snapshots too: the block is plain work RAM
        if '.0' in f and os.path.getsize(os.path.join(d, f)) > 60000:
            try:
                e = EMU(); e.load_snes9x_state(os.path.join(d, f)); out[f] = e.wram(0x800)[0x200:0x5D5]
            except Exception: pass
    if out:                                                       # areas 3-5: everything before done, nothing of the area yet
        full = max(out.values(), key=lambda b: sum(bin(x).count('1') for x in b[0x93:0xAE]))
        for area, first in ((3, 0x299), (4, 0x29D), (5, 0x2A1)):
            b = bytearray(full); b[first - 0x200:0xB6] = bytes(0x2B6 - first); b[3] = 3; b[0] = b[1] = area
            out['start%d' % area] = bytes(b)
    e = EMU(); e.load(open(G['host_file'], 'rb').read()); out['new'] = bytes(e.wram(0x800)[0x200:0x5D5])     # free play right after the opening
    return out

_e = None
def EMU():
    global _e
    if _e is None: _e = SNES(G['roms']['en'])
    return _e

# ---------------------------------------------------------------- moving about
def warp(e, area, hero=0, block=None, wait=420):
    e.load(G['world']); e.poke(0xB000, G['13#9']['en']); e.poke(0x769, bytes.fromhex('30ff35ff3bff'))
    if block:                                                     # hero, party, gold; story flags; items and equipment
        for lo, hi in ((0x200, 0x20A), (0x293, 0x2B2), (0x2B6, 0x364)): e.poke(lo, block[lo - 0x200:hi - 0x200])
    e.poke(P.AREA, [area]); e.poke(P.WARP_SUB, [1]); e.poke(P.CHAR, [hero]); e.poke(P.PARTY, [block[3] if block else 1])
    e.run(2); e.run(4, ['START']); e.run(wait)

def hold(e, n):                                                   # run with the trigger zones switched off
    for _ in range(n): e.poke(0x695, [1]); e.run(1)

def goto(e, loc, x, y, wait=100):
    """the game's own door routine ($00:C135): location loc, position x,y in 8-px cells"""
    w = e.wram(0x10000); zt = w[0xC006] | w[0xC007] << 8; cur = w[0x20A]; key = (w[0x241], w[0x240])
    tbl = ORIG[key][3] | ORIG[key][4] << 8                        # the Japanese text table: free RAM in this build
    old, oldt = w[zt:zt + 8], w[tbl:tbl + 24]
    if loc == cur: e.poke(0x263 + w[0x200] * 8 + loc, [w[0x240]])
    code = bytes([0xA9, 0xFE, 0x8D, 0x0A, 0x02, 0xA9, 8, 0x85, 0x8A, 0xA9, y, 0xA0, x, 0xA2, loc, 0x5C, 0x35, 0xC1, 0x00])
    e.poke(tbl, code); e.poke(zt, bytes([cur, 0, 0xFF, 0, 0xFF, 0, tbl & 255, tbl >> 8])); e.poke(0x695, [0, 255, 255])
    ok = False
    for _ in range(400):
        e.run(1); w = e.wram(0x800)
        if w[X] == x and w[Y] == y and w[0x20A] == loc: ok = True; break
    m = e.wram(0x10000)
    if m[tbl:tbl + 3] == code[:3]: e.poke(tbl, oldt); e.poke(zt, old)
    hold(e, wait)
    for _ in range(30):                                           # still fading in
        if e.frame[60:].max() > 60: break
        hold(e, 10)
    return ok

def release(e): e.poke(0x695, [0, 255, 255])

def zones(e):
    m = e.wram(0x10000); p = m[0xC006] | m[0xC007] << 8; out = []
    while p < 0xFFF0 and not m[p] & 0x80 and len(out) < 64:
        out.append((m[p], m[p + 1], m[p + 2], m[p + 3], m[p + 4], m[p + 6] | m[p + 7] << 8)); p += 8
    return out

def npcs(e):
    w = e.wram(0x800)
    return [(w[X + i], w[Y + i], w[MSGID + i]) for i in range(1, 17) if w[KIND + i] == 4 and 0 < w[0x364 + i] < 0x80 and w[X + i]]

def village(e):
    """through the gate into the elf village (05#1 location 3, drawn with the town's tiles: no warping inside it)"""
    goto(e, 1, 0x0C, 0x46, 150); release(e); e.run(4); e.run(8, ['UP']); e.run(260)
    return e.wram(0x300)[0x20A] == 3

def walk(e, x):
    for _ in range(1600):
        h = e.wram(0x400)[X]
        if h == x: break
        e.poke(0x695, [1]); e.run(1, ['RIGHT' if h < x else 'LEFT'])
    hold(e, 20)

def place(e, loc, z):
    """stand inside a trigger zone, on the ground if the zone has any"""
    if e.wram(0x300)[0x240:0x242] == b'' and loc == 3: walk(e, (z[1] + z[2]) // 2); return True
    _, x0, x1, y0, y1, _h = z; x = (x0 + x1) // 2; best = None
    for y in ([y0] if y1 - y0 <= 2 else range(y0, y1, 2 if y1 - y0 < 16 else 4)):
        if not goto(e, loc, x, y): return False
        w = e.wram(0x800)
        if x0 <= w[X] < x1 and y0 <= w[Y] < y1:
            fell = w[Y] > y
            if best is None or fell: best = e.save()
            if fell or y1 - y0 <= 2: break
    if best: e.load(best)
    return True

# ---------------------------------------------------------------- filming
class Film:
    def __init__(self, out, hero):
        self.out, self.hero = out, hero; self.count = {}; self.log = []
        for d in ('shots', 'states'): os.makedirs(os.path.join(out, d), exist_ok=True)
        self.health = P.detect.Health(P.valid_pc, bad_pc_frames=20, black_frames=10 ** 9, frozen_frames=10 ** 9)
    def forget(self, n0):
        """drop the pictures taken since log entry n0"""
        for r in self.log[n0:]:
            self.count[r['id']] -= 1
            if not self.count[r['id']]: del self.count[r['id']]
            try: os.remove(os.path.join(self.out, 'shots', r['file']))
            except OSError: pass
        del self.log[n0:]
    def boxes(self, e, pre, desc, wait=300, limit=150):
        """page through what the game shows; returns the message ids"""
        ids = []; last = None; rep = 0; seen = {}; a0 = P.ptr(e); start = None
        e.poke(0x211, [0])                                        # text speed Fast: whole box at once, no pauses
        for k in range(limit):
            for t in range(wait):
                e.run(1); a = P.ptr(e)
                if a != a0 and start is None and P.owner(a): start = next((a + d for d in range(9) if a + d in G['by_addr']), a)     # some talks start a few bytes early
                if e.wram(0x653)[0x652] == 0x20 and P.box_drawn(e.frame): break
                if t % 30 == 0: e.poke(P.HP, [99])
            else: break
            wait = 300
            if k == 0:                                            # the frame opens about 50 frames before the first letter
                a = P.ptr(e)
                for _ in range(40):
                    if P.ptr(e) != a: break
                    e.run(4)
                e.run(8)
            for _ in range(40):
                if P.text_mask(e.frame).any(): break
                e.run(4)
            P.wait_stable(e, self.health, still=32); q = P.ptr(e)
            first = P.owner(start) if start else None; m = P.owner(q - 1) if q > (start or 0) else None; start = q; a0 = q      # the last box leaves the pointer where it was
            rep = rep + 1 if q == last else 0; last = q
            seen[q] = seen.get(q, 0) + 1
            if rep > 3 or seen[q] > 4: break                      # a talk that starts over
            for x in dict.fromkeys([first, m]):
                if not x: continue
                ids.append(x); n = self.count[x] = self.count.get(x, 0) + 1
                if n > 6: continue
                f = '%s_%s_%d.png' % (x, P.HEROES[self.hero], n); Image.fromarray(e.frame).save(os.path.join(self.out, 'shots', f))
                if n == 1: open(os.path.join(self.out, 'states', x + '.z'), 'wb').write(zlib.compress(pre, 1))
                self.log.append(dict(id=x, file=f, box=k, **desc))
            e.run(4, ['A']); e.run(6)
        return ids

def fight(e, frames=1500):
    """weaken whatever is close and hit it until it is gone or somebody talks"""
    e.run(60)
    for t in range(frames // 6):
        w = e.wram(0x800)
        if w[0x652] == 0x20 and P.box_drawn(e.frame): return 'message'
        near = sorted((abs(w[X + i] - w[X]) + abs(w[Y + i] - w[Y]), i) for i in range(1, 17) if w[MSGID + i] and w[X + i] and w[KIND + i] != 4)
        if not near or near[0][0] >= 28: return 'cleared' if t else 'none'
        i = near[0][1]; s = 1 if t % 2 else -1
        for j in range(1, 17):
            if w[MSGID + j] > 1 and w[KIND + j] != 4: e.poke(MSGID + j, [1])
        e.poke(P.HP, [99]); e.poke(X, [max(1, min(250, w[X + i] - 2 * s))]); e.poke(Y, [w[Y + i]])
        e.run(2, ['RIGHT' if s > 0 else 'LEFT']); e.run(2, ['Y']); e.run(2)
    return 'timeout'

def tour(stage, area, hero, secs, out):
    e = EMU(); T0 = time.time(); film = Film(out, hero); S = stages(); flags = lambda: e.wram(0x300)[0x293:0x2AE]
    warp(e, area, hero, S[stage]); film.boxes(e, e.save(), dict(stage=stage, area=area, at='arrival'), wait=200)
    home = e.save(); done = set(); sweep = 0; vf = flags()
    while time.time() - T0 < secs:
        sweep += 1; gained = False
        for loc in range(8):
            if area == 0 and loc > 1: break
            if area == 1 and loc > 3: break
            e.load(home)
            if area == 1 and loc == 3:
                if not village(e): continue
                base = e.save()
            elif not goto(e, loc, 0x30, 0x10): continue
            else: base = None
            spots = [('zone%d' % i, z) for i, z in enumerate(zones(e)) if z[0] == loc]
            spots += [('npc%02X' % m, (loc, max(0, x - 1), x + 1, max(0, y - 3), max(0, y - 2), 0)) for x, y, m in npcs(e)]
            for name, z in spots:
                if time.time() - T0 > secs: break
                e.load(home); f0 = flags()
                if base:
                    if f0 != vf: village(e); base = e.save()
                    e.load(base); vf = f0
                if (loc, name, f0) in done: continue
                done.add((loc, name, f0))
                if not place(e, loc, z): continue
                pre = e.save(); desc = dict(stage=stage, sweep=sweep, area=area, loc=loc, at=name)
                release(e); ids = film.boxes(e, pre, desc, wait=40)
                for dx in (0, 0) if name[0] == 'z' else (0, -2, 2, -3, 3):
                    if ids: break
                    if dx:                                        # people are talked to from beside them
                        e.load(pre); who = [n for n in npcs(e) if n[2] == int(name[3:], 16)]
                        if not who: break
                        x = who[0][0] + dx
                        if base: walk(e, x)
                        else: goto(e, loc, x, max(0, who[0][1] - 3))
                        e.run(3, ['RIGHT' if dx < 0 else 'LEFT']); pre = e.save(); release(e)
                    e.run(6, ['UP']); ids += film.boxes(e, pre, desc, wait=100)
                res = ''
                for _ in range(3):
                    if not ids or name[0] == 'n': break
                    res = fight(e)
                    if res not in ('message', 'cleared'): break
                    ids += film.boxes(e, pre, desc, wait=400)
                f1 = flags()
                if ids or f0 != f1: print('%4.0fs L%d %s: %s %s%s' % (time.time() - T0, loc, name, ' '.join(dict.fromkeys(ids))[:150], res, ' +progress' if f0 != f1 else ''), flush=True)
                if f0 != f1 and not film.health.issues:            # keep what was earned (flags, party, gold), drop the scene
                    w = e.wram(0x300); e.load(home); e.poke(0x293, w[0x293:0x2B2]); e.poke(0x203, w[0x203:0x20A]); home = e.save(); gained = True
                if film.health.issues: print('   !!', film.health.issues[0].get('kind')); film.health.issues.clear()
        if not gained: break
    e.load(home)
    json.dump(dict(stage=stage, area=area, hero=hero, log=film.log, flags=flags().hex()), open(os.path.join(out, 'log.json'), 'w'))
    print('%s area %d %s: %d sweeps, %d messages, %.0f s' % (stage, area, P.HEROES[hero], sweep, len(film.count), time.time() - T0))

def opening(out, frames=40000):
    """new game from the title screen: film the opening up to free play"""
    e = SNES(open(sys.argv[1], 'rb').read()); film = Film(out, 0)
    quiet = 0
    for k in range(160):
        if not film.count and e.wram(0x653)[0x652] != 0x20:
            e.run(50); e.tap('START' if k % 3 == 0 else 'A')
            if k < 60: continue
        pre = e.save(); ids = film.boxes(e, pre, dict(stage='opening', area=0, loc=0, at='opening'), wait=50)
        if ids: print(' '.join(dict.fromkeys(ids))[:200], flush=True); quiet = 0; continue
        quiet += 1
        if film.count and quiet > 25: break
        e.run(40, ['RIGHT'])
    json.dump(dict(stage='opening', area=0, hero=0, log=film.log, flags=e.wram(0x300)[0x293:0x2AE].hex()), open(os.path.join(out, 'log.json'), 'w'))
    print('opening: %d messages' % len(film.count))

# ---------------------------------------------------------------- every version of every talk
# The scene code and the text test story switches (bits of $0293-$02B5).  Watch which ones a trigger reads and try
# each the other way round, so lines that need an exact moment of the story show up in their real place.
NOT_STORY = {0x2A3, 0x2A7, 0x2B2}
def text_masks():
    import re
    out = {}
    for m, t in G['meta'].items():
        for a, b in re.findall(r'<(?:14|1C):([0-9a-f]{2})([0-9a-f]{2})', t['text']): out.setdefault((t['scene'], 0x293 + int(a, 16)), set()).add(int(b, 16))
    return out

def tested(e, hits, masks):
    """watch hits -> the switches the scene's code or text asked about: {(address, bit)}"""
    m = e.wram(0x10000); sc = '%02X#%d' % (m[0x241], m[0x240]); out = set()
    for a, pc, _ in hits:
        if a in NOT_STORY or not 0x293 <= a < 0x2B6: continue
        if 0x7EC000 <= pc <= 0x7EFFF0:
            q = pc & 0xFFFF; op = m[q]
            ms = [m[q + 1]] if op in (0x89, 0x29) else []
        elif pc == 0x00EFF4: ms = masks.get((sc, a), ())
        else: continue
        for v in ms: out |= {(a, 1 << k) for k in range(8) if v >> k & 1}
    return out

def search(stage, area, hero, secs, out, locs=range(8), per_spot=40):
    e = EMU(); T0 = time.time(); film = Film(out, hero); S = stages(); masks = text_masks(); stats = []
    warp(e, area, hero, S[stage]); home = e.save(); base = e.wram(0x300)[0x293:0x2B6]
    def arrive(loc, flip, early):
        e.load(home); f = bytearray(base)
        for a, b in flip: f[a - 0x293] ^= b
        e.poke(0x293, bytes(f[:0x1F] if early else f))
        if area == 1 and loc == 3: ok = village(e)
        else: ok = goto(e, loc, 0x30, 0x10)
        return ok, f
    for loc in locs:
        if (area == 0 and loc > 1) or (area == 1 and loc > 3): break
        # what the place itself looks like under each switch it asks about: doors stay, people come and go
        spots = {}; todo = [frozenset()]; seen = set()
        while todo and len(seen) < 24:
            flip = todo.pop(0)
            if flip in seen: continue
            seen.add(flip)
            with e.watch_reads(0x293, 0x2B6) as w:
                ok, _ = arrive(loc, flip, True); asked = tested(e, w.poll(), masks)
            if not ok or not location(e, loc): continue
            for i, z in enumerate(zones(e)):
                if z[0] == loc: spots.setdefault('zone%d' % i, (z, flip))
            for x, y, m in npcs(e): spots.setdefault('npc%02X' % m, ((loc, x, x, y, y, 0), flip))
            if len(flip) < 2: todo += [flip ^ {b} for b in sorted(asked)]
        for name, (z, flip0) in spots.items():
            todo = [flip0]; seen = set(); heard = set(); runs = 0
            while todo and runs < per_spot and time.time() - T0 < secs:
                flip = todo.pop(0)
                if flip in seen: continue
                seen.add(flip); runs += 1; ok, f = arrive(loc, flip, True)
                if not ok: continue
                desc = dict(stage=stage, area=area, loc=loc, at=name, flip=sorted('%03X:%02X' % q for q in flip))
                ids = []; asked = set()
                for dx in ((0,) if name[0] == 'z' else (-2, 2, 0, -3, 3)):
                    if ids: break
                    if name[0] == 'z':
                        if not place(e, loc, z): break
                    else:
                        who = [n for n in npcs(e) if '%02X' % n[2] == name[3:]]
                        if not who: break
                        x = who[0][0] + dx
                        if area == 1 and loc == 3: walk(e, x)
                        else: goto(e, loc, x, max(0, who[0][1] - 3))
                        e.run(3, ['RIGHT' if dx < 0 else 'LEFT'])
                    e.poke(0x2B3, f[0x20:0x23]) if any(a >= 0x2B3 for a, _ in flip) else None
                    pre = e.save()
                    with e.watch_reads(0x293, 0x2B6) as w:
                        release(e); ids = film.boxes(e, pre, desc, wait=40)
                        for _ in range(2):
                            if not ids: e.run(6, ['UP']); ids += film.boxes(e, pre, desc, wait=100)
                        new = tuple(ids) not in heard
                        if ids and new and name[0] == 'z':
                            for _ in range(3):
                                if fight(e, 900) not in ('message', 'cleared'): break
                                ids += film.boxes(e, pre, desc, wait=400)
                        asked |= tested(e, w.poll(), masks)
                film.health.issues.clear()
                if new or not flip ^ flip0:
                    heard.add(tuple(ids))
                    if len(flip) < 6: todo += [flip ^ {b} for b in sorted(asked)]
            stats.append((loc, name, runs, len(heard)))
            print('%4.0fs L%d %s: %d tries, %d versions, %d messages so far' % (time.time() - T0, loc, name, runs, len(heard), len(film.count)), flush=True)
    json.dump(dict(stage=stage, area=area, hero=hero, log=film.log, flags=base.hex(), stats=stats), open(os.path.join(out, 'log.json'), 'w'))
    print('search %s area %d %s: %d messages, %.0f s' % (stage, area, P.HEROES[hero], len(film.count), time.time() - T0))

def location(e, loc): return e.wram(0x300)[0x20A] == loc

# ---------------------------------------------------------------- every conversation, called up in its own place
# For talks nobody can walk into from a save (people who appear for a moment, after bosses, scripted scenes): go to the
# spot they belong to and let the game's own message starter run them.  Screen, place and text engine are the real ones;
# who is standing around may differ from that moment of the story.
DEFAULT = ['POPFUL_MAIL_2.0:1', 'POPFUL_MAIL_2.0:1', 'POPFUL_MAIL_2.0:2', 'start3', 'start4', 'start5']
SCENE_AREA = {(0x13, 0): 0, **{(5, k): 1 for k in range(4)}, **{(5, k): 2 for k in range(4, 9)}, **{(0x13, k): 3 for k in range(1, 9)},
              **{(0x15, k): 4 for k in range(7)}, **{(0x17, k): 5 for k in range(5, 13)}}

def start_message(e, a):
    """the hero's surroundings become one trigger zone whose code starts the message at address a (00:0734 = text pointer)"""
    w = e.wram(0x10000); zt = w[0xC006] | w[0xC007] << 8; tbl = ORIG[(w[0x241], w[0x240])]; tbl = tbl[3] | tbl[4] << 8
    e.poke(tbl, bytes([0xA9, 0x80, 0x8F, zt & 255, zt >> 8, 0x7E, 0x20, 0x06, 0xB0, 0xA9, a & 255, 0x8D, 0x34, 7, 0xA9, a >> 8 & 255, 0x8D, 0x35, 7, 0xA9, a >> 16, 0x8D, 0x36, 7, 0x20, 0x3B, 0xB0, 0x6B]))
    e.poke(zt, bytes([w[0x20A], 0, 0xFF, 0, 0xFF, 0, tbl & 255, tbl >> 8])); release(e)

START = {}
def entries(m):
    """live scene code (work RAM image) -> {message id: table index} and {table index: trigger zone}"""
    import re
    rom = G['rom']; lo = lambda b, a: (b & 0x7F) * 0x8000 + (a & 0x7FFF)
    t = m[0xC003] | m[0xC004] << 8; b = m[0xC005]; ent = {}; end = 0x10000; i = 0
    while t + 2 * i < end and i < 256:
        q = lo(b, t + 2 * i); v = rom[q] | rom[q + 1] << 8; end = min(end, v) if v > t else end
        for d in range(9):                                        # some talks start a few bytes (break, indent) before the numbered text
            if b << 16 | v + d in G['by_addr']: mid = G['by_addr'][b << 16 | v + d]; ent.setdefault(mid, i); START.setdefault(mid, b << 16 | v); break
        i += 1
    p = m[0xC006] | m[0xC007] << 8; Z = []
    while p < 0xFFF0 and not m[p] & 0x80 and len(Z) < 64: Z.append((m[p], m[p + 1], m[p + 2], m[p + 3], m[p + 4], m[p + 6] | m[p + 7] << 8)); p += 8
    site = {}
    for k in re.finditer(rb'\xa9(.)\x20\x37\xb0', m[0xC000:0xFFF0], re.S):
        h = [z for z in Z if z[5] <= 0xC000 + k.start()]
        if h: site.setdefault(k.group(1)[0], max(h, key=lambda z: z[5]))
    return ent, site, Z

def switches(mid):
    """story switches the message's own text tests (20 14 / 20 1C), every combination: [] first"""
    import itertools, re
    q = sorted({(0x293 + int(a, 16), int(b, 16)) for a, b in re.findall(r'<(?:14|1C):([0-9a-f]{2})([0-9a-f]{2})', G['meta'].get(mid, {}).get('text', ''))})[:4]
    return [c for k in range(len(q) + 1) for c in itertools.combinations(q, k)]

def shown(film, mid, n0):
    """read the letters off the pictures just taken: is this message's own text on screen?"""
    import readbox
    if not hasattr(readbox, 'S'): readbox.S = readbox.script()
    return any(r['id'] == mid and readbox.shows(readbox.read(os.path.join(film.out, 'shots', r['file'])), readbox.S.get(mid, ())) for r in film.log[n0:])

def call(area, hero, out, todo=None, stage=None, secs=10 ** 9):
    """todo None: every talk of the area the game starts by number; else a list of message ids, each started directly"""
    e = EMU(); T0 = time.time(); film = Film(out, hero); warp(e, area, hero, stages()[stage or DEFAULT[area]]); home = e.save(); skipped = []
    for key in [k for k, a in SCENE_AREA.items() if a == area]:
        want = sorted(i for i in todo if G['meta'].get(i, {}).get('scene') == '%02X#%d' % key) if todo is not None else None
        if want == []: continue
        locs = [3] if key == (5, 1) else [0] if area == 0 else [l for l in range(8) if TABLE[area][l] == key[1]]
        def arrive(loc):
            e.load(home)
            if key == (5, 1) and loc == 3: village(e)
            else: goto(e, loc, 0x30, 0x10)
            w = e.wram(0x300); return (w[0x241], w[0x240]) == key and w[0x20A] == loc
        base = None
        for l in locs:
            if arrive(l): base = e.save(); break
        if base is None: print('%02X#%d: cannot get there' % key); skipped += want or []; continue
        ent, site, Z = entries(e.wram(0x10000)); idx = sorted(site)
        for z in Z:                                               # a better spare spot than mid-air: the first trigger zone here
            if z[0] == l and arrive(l) and place(e, l, z) and (e.wram(0x300)[0x241], e.wram(0x300)[0x240]) == key: base = e.save(); break
        spots = {}
        for mid in want if want is not None else sorted(ent):
            if time.time() - T0 > secs: break
            if mid in film.count: continue
            near = mid if mid in ent else max((x for x in ent if x <= mid), default=None)
            i = ent.get(near, 0); z = site.get(i) or (site[min(idx, key=lambda q: abs(q - i))] if idx else None)
            if z not in spots:
                ok = z and arrive(z[0]) and place(e, z[0], z)
                w = e.wram(0x300)
                spots[z] = e.save() if ok and (w[0x241], w[0x240]) == key else base
            for spot in dict.fromkeys((spots[z], base)):          # some spots set off a scene of their own first
                for flip in switches(mid):                        # the text itself may ask about the story: try it both ways
                    e.load(spot); hold(e, 4)
                    for a, b in flip: e.poke(a, [e.wram(a + 1)[a] ^ b])
                    n0 = len(film.log); start_message(e, START.get(mid, G['msgs'][mid]))
                    ids = film.boxes(e, spot, dict(stage=stage or DEFAULT[area], area=area, loc=e.wram(0x300)[0x20A], at='called', start=mid), wait=120)
                    if mid in ids and (todo is None or shown(film, mid, n0)): break
                    film.forget(n0)
                else: continue
                break
            film.health.issues.clear()
            if mid not in ids: skipped.append(mid); print('   %s did not show (%s)' % (mid, ' '.join(ids[:4])), flush=True)
        print('%5.0fs %02X#%d: %d messages so far' % (time.time() - T0, *key, len(film.count)), flush=True)
        json.dump(dict(stage=stage or DEFAULT[area], area=area, hero=hero, log=film.log, flags='', skipped=skipped), open(os.path.join(out, 'log.json'), 'w'))
    print('call area %d %s: %d messages, %d not shown, %.0f s' % (area, P.HEROES[hero], len(film.count), len(skipped), time.time() - T0))

# ---------------------------------------------------------------- in-game saves
# four places per file, mostly right in front of a shop: (what it is, area, location, trigger zone number or (x, y) in 8-px cells)
SAVES = {'1 Port Meene and Elven Jungle': [('Port Meene, shop', 0, 1, 6), ('Port Meene, streets', 0, 0, (0x30, 0x10)), ('Elven Jungle, entrance', 1, 0, (0x30, 0x10)), ('Elven Jungle, village gate', 1, 1, (0x0C, 0x46))],
         '2 Ancient Caves': [('Caves part 1, first shop', 2, 0, 0), ('Caves part 1, second shop', 2, 0, 1), ('Caves part 2, shop', 2, 1, 1), ('Caves part 3, shop', 2, 2, 3)],
         '3 Gades Ruins': [('Ruins part 1, shop', 3, 0, 6), ('Ruins part 3, shop', 3, 2, 4), ('Ruins part 7, shop', 3, 6, 4), ('Ruins part 4', 3, 3, 0)],
         '4 Hagel Island': [('Hagel part 1, shop', 4, 1, 9), ('Hagel part 2, shop', 4, 2, 2), ('Hagel part 3, shop', 4, 3, 6), ('Hagel part 5, shop', 4, 5, 0)],
         '5 Castle Alcazar': [('Castle part 1', 5, 0, 0), ('Castle part 3', 5, 2, 0), ('Castle part 6', 5, 5, 0), ('Castle part 5', 5, 4, 0)]}
def saves(out):
    os.makedirs(out, exist_ok=True); S = stages(); e = EMU(); tmp = os.path.join(G['out'], 'slot%d.z')
    for name, slots in SAVES.items():
        files = []
        for k, (what, area, loc, spot) in enumerate(slots):
            warp(e, area, 0, S[DEFAULT[area]]); goto(e, loc, 0x30, 0x10)
            if isinstance(spot, int): z = zones(e)[spot]; assert z[0] == loc, (what, z); ok = place(e, loc, z)
            else: ok = goto(e, loc, *spot)
            hold(e, 60); w = e.wram(0x800); e.poke(0x490, [99]); e.poke(0x204, [0x50, 0xC3])      # full health, 50000 gold
            print('%-34s slot %d %-28s %s at %d,%d' % (name, k + 1, what, 'ok' if ok and w[0x20A] == loc else 'FAILED', w[X], w[Y]))
            files.append(tmp % k); open(tmp % k, 'wb').write(zlib.compress(e.save(), 1))
        srm(os.path.join(out, 'Popful Mail saves %s.srm' % name), files)

def srm(out, states):
    """a battery save with one slot per state: block $0200-$05D4, 16-bit sum, stored twice, $400 apart"""
    e = EMU(); s = bytearray(b'\x60' * 0x2000)
    for k, f in enumerate(states[:4]):
        e.load(zlib.decompress(open(f, 'rb').read())); b = bytes(e.wram(0x800)[0x200:0x5D5]); c = sum(b) & 0xFFFF
        for copy in (0, 0x400): s[k * 0x800 + copy:k * 0x800 + copy + 0x3D7] = b + bytes([c & 255, c >> 8])
    open(out, 'wb').write(s)

def setup(rom, out):
    init = P.prepare(rom); G['host_file'] = init[1]; P.init_explore(rom, init[2], out)
    jp = open(P.JP_ROM, 'rb').read()
    for s in pickle.load(open(ROOT + '/out/streams.pkl', 'rb')):
        if s[0] in (5, 0x13, 0x15, 0x17): ORIG[(s[0], s[1])] = bytes(decompress(jp, s[2])[0][:8])

if __name__ == '__main__':
    rom, cmd = os.path.abspath(sys.argv[1]), sys.argv[2]
    if cmd == 'tour':
        stage, area, hero, secs, out = sys.argv[3], int(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6]), os.path.abspath(sys.argv[7])
        setup(rom, out); tour(stage, area, hero, secs, out)
    elif cmd == 'search':
        stage, area, hero, secs, out = sys.argv[3], int(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6]), os.path.abspath(sys.argv[7])
        setup(rom, out); search(stage, area, hero, secs, out, [int(x) for x in sys.argv[8].split(',')] if len(sys.argv) > 8 else range(8))
    elif cmd == 'call':
        area, hero, out = int(sys.argv[3]), int(sys.argv[4]), os.path.abspath(sys.argv[5]); todo = None
        if len(sys.argv) > 6: todo = json.load(open(sys.argv[6])) if sys.argv[6].endswith('.json') else sys.argv[6].split(',')
        setup(rom, out); call(area, hero, out, todo)
    elif cmd == 'opening': setup(rom, os.path.abspath(sys.argv[3])); opening(os.path.abspath(sys.argv[3]))
    elif cmd == 'saves': setup(rom, os.path.join(ROOT, 'build', 'scenes')); saves(os.path.abspath(sys.argv[3]))
    elif cmd == 'srm': setup(rom, os.path.join(ROOT, 'build', 'scenes')); srm(sys.argv[3], sys.argv[4:])
    elif cmd == 'stages':
        setup(rom, os.path.join(ROOT, 'build', 'scenes'))
        for k, b in stages().items(): print(k, b and (b[0], b[3], b[0x93:0xAE].hex()))
