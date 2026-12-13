"""Screenshot every box of the given messages for one hero (0 Mail, 1 Tatto, 2 Gaw):
   SNES_CORE=... python3 tools/preview/shoot.py ROM OUTDIR HERO ID...   (ID: M0123, X0001, or @BBAAAA raw start)
   Writes OUTDIR/shots/<ID>_<Hero>_b<N>.png. The ROM needs its ROM.msgs.json beside it (make.py writes one)."""
import sys, os
PT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'playtest')
sys.path[:0] = [PT]
assert os.environ.get('SNES_CORE'), 'set SNES_CORE to the snes9x libretro core'
from profiles import popful_mail as P
from snestest import detect
rom, out, hero = os.path.abspath(sys.argv[1]), sys.argv[2], int(sys.argv[3])
init = P.prepare(rom)
P.init_worker(*init[:3], out)
_orig = detect.check_box
def always(frame, *a, **k):
    iss, lines = _orig(frame, *a, **k)
    return (iss or [{'kind': 'shot', 'severity': 'info', 'detail': ''}]), lines
P.detect.check_box = always
for mid in sys.argv[4:]:
    if mid.startswith('@'):
        a = int(mid[1:], 16); mid = 'at_%06X' % a; P.G['msgs'][mid] = a
    r = P.job_message((mid, hero))
    real = [i for i in r['issues'] if i['kind'] != 'shot']
    print(mid, r['boxes'], 'boxes', [(i['kind'], i['detail']) for i in real])
