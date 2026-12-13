"""Box height check of an English build: start where the game starts each conversation (the scene's
message table), follow jumps, hero branches and conditional jumps, and count the rows of every box:
the speaker row (name label, speaker call or hero portrait) plus one row per text line.
A box has 4 rows; a 5th row spills into a new box in game (seen on M0256, 2026-11-22).
usage: rowcheck.py built.sfc   (needs built.sfc.msgs.json)"""
import sys, json, bisect
ARGS = {0x13: 1, 0x18: 1, 0x11: 1, 0x1C: 4, 0x1D: 2, 0x14: 4, 0x15: 2, 0x16: 2, 0x0E: 2, 0x0D: 2, 0x19: 3}
MAX_ROWS = 4
def lorom(a): return ((a >> 16) & 0x7F) * 0x8000 + (a & 0x7FFF)

def main(path):
    rom = open(path, 'rb').read()
    msgs = json.load(open(path + '.msgs.json'))
    inv = sorted((v, k) for k, v in msgs.items())
    def owner(a):
        i = bisect.bisect_right(inv, (a, '~')) - 1
        return inv[i][1] if i >= 0 and inv[i][0] >> 16 == a >> 16 else '?'
    rd = lambda a: rom[lorom(a)]
    w = lambda a: rd(a) | rd(a + 1) << 8
    # conversation starts: every scene block's message table (patch directory at $20:C000 -> block address)
    starts = []
    d = lorom(0x200000 | 0xC000)
    while rom[d] != 0xFF:
        p = lorom(0x200000 | (rom[d + 2] | rom[d + 3] << 8))
        if (rom[p] | rom[p + 1] << 8) == 0xC003 and rom[p + 2] == 3:
            base = rom[p + 5] << 16 | rom[p + 3] | rom[p + 4] << 8
            ents = []; k = base
            while not ents or (k & 0xFFFF) < min(ents):
                v = w(k)
                if v != 0xFFFF:
                    if v < (base & 0xFFFF) or v > 0xFFFF: break
                    ents.append(v)
                k += 2
            starts += [(base & 0xFF0000) | v for v in ents]
        d += 4
    starts += list(msgs.values())                       # also every message on its own (fragments reached by jumps)
    found = {}; seen = set()
    def is_label_def(a): return rd(a) == 0x20 and rd(a + 1) == 0x12
    def walk(a, name, lines, box_start, depth=0):
        key = (a, name, lines)
        if key in seen or depth > 40: return
        seen.add(key)
        bank = a & 0xFF0000; steps = 0
        while steps < 3000:
            steps += 1
            if (a & 0xFFFF) < 0x8000: return
            b = rd(a)
            if b != 0x20:
                if lines == 0: lines = 1
                a += 2 if b == 0x21 else 1; continue
            c = rd(a + 1)
            if c in (0x0C, 0xFF):
                rows = name + lines
                if rows > MAX_ROWS:
                    found.setdefault(box_start, (rows, name, a))
                if c == 0xFF: return
                a += 2; name = 0; lines = 0; box_start = a; continue
            if c == 0x0B: lines = max(lines, 1) + 1; a += 2; continue
            if c in (0x08, 0x09, 0x0A): name = 1; a += 2; continue
            if c == 0x12:
                j = a + 2
                while rd(j) != 0x20 and j < a + 40: j += 1
                name = 1; a = j + 1; continue
            if c == 0x17: return                            # end of a substring / name definition
            if c == 0x0E:
                t = bank | w(a + 2)
                if is_label_def(t): name = 1
                else:                                        # inline text: count its lines
                    q = t; n = 0
                    while n < 200 and not (rd(q) == 0x20 and rd(q + 1) in (0x17, 0xFF, 0x0C)):
                        if rd(q) == 0x20 and rd(q + 1) == 0x0B: lines = max(lines, 1) + 1
                        elif rd(q) != 0x20 and lines == 0: lines = 1
                        q += 1; n += 1
                a += 4; continue
            if c == 0x0D: a = bank | w(a + 2); continue
            if c == 0x10:
                p0 = w(a + 2); n = (p0 - ((a + 4) & 0xFFFF)) // 2 + 1
                if not 1 <= n <= 4: return
                for k in range(n): walk(bank | w(a + 2 + 2 * k), name, lines, box_start, depth + 1)
                return
            if c in (0x14, 0x1C):
                walk(bank | w(a + 4), name, lines, box_start, depth + 1)
                a += 6; continue
            a += 2 + ARGS.get(c, 0)
    for s in starts: walk(s, 0, 0, s)
    out = sorted(found.items())
    for box, (rows, name, end) in out:
        print('%s: %d rows (%s%d text lines), box starts %06X' % (owner(end - 1), rows, 'speaker + ' if name else '', rows - name, box))
    print('boxes over %d rows: %d' % (MAX_ROWS, len(out)))

if __name__ == '__main__':
    main(sys.argv[1])
