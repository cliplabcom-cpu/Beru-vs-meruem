"""
scene03.py - BERU vs MERUEM, Scene 3 (v5).  1920x1080, 24 fps, 720 output frames.

Scene 3 is NOT a new simulation.  It is Scene 2's own simulation, extended: the same tracks, camera, effects, world and
Rage Blast sprite carry straight on, and only the frames after Scene 2's last one are written to the Scene 3 clip.
That is what makes the join exact (no restarted pose, no camera hitch, no vanishing blast).

  python3 scene03.py stills OUT 0,24,48          Scene 3 OUTPUT frames (0 = first frame after Scene 2)
  python3 scene03.py render OUT                  scene02 (clip of the same run) + scene03, clean + dialogue versions
  LEGACY_ENV=1 python3 scene03.py join OUT       reproduce the approved V4 street for the join proof
"""
import sys, os, json
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np
import scene02 as S
from scene02 import *            # tracks, pose tables, helpers (B_, M_, BP2, MP2, PA, C ...), world, dlg, sc
_keys = S._keys                  # underscore names are not exported by import *

N2, T2, T3 = 666, 720, 720        # Scene 2 sim frames, Scene 2 output frames, Scene 3 output frames


def G(n):                        # Scene 3 local SIM frame -> global sim frame
    return N2 + n


# ============================================================================ Scene 3 choreography tables (global sim frames)
bt3 = []        # Beru
mt3 = []        # Meruem
contacts3 = []  # new contacts
strikes3 = []   # new tail strikes (global sim frames)
cams3 = []      # new camera entries
freezes3 = {}   # extra non-contact freezes
exec(open(os.path.join(HERE, 'choreo03.py')).read()) if os.path.exists(os.path.join(HERE, 'choreo03.py')) else None

for _n in os.environ.get('CH_OFF', '').split(','):      # debug aid: blank one choreography table to bisect the join
    if _n: globals()[_n] = [] if _n != 'freezes3' else {}
# ============================================================================ assemble the extended shot
stops3 = sum(c.get('stop', 0) for c in contacts3 if not c.get('whiff')) + sum(freezes3.values())
N3 = T3 - stops3
N = N2 + N3

beru_keys3 = sorted(S.beru_keys + _keys(bt3, BP2, GB), key=lambda k: k[0]) if bt3 else S.beru_keys
mer_keys3 = _keys(mt, MP2, GM) + _keys(mt3, MP2, GM) if mt3 else _keys(mt, MP2, GM)
beru3 = track('B', S.BERU_BASE, beru_keys3)
mer3 = track('M', S.MER_BASE, mer_keys3)

shot3 = Shot3('scene03', N, {'M': mer3, 'B': beru3}, S.cams + cams3, contacts=S.contacts + contacts3, strikes=S.strikes + strikes3,
              track='M', landings=S.shot.landings + list(globals().get('landings3', [])), props=((), ()))

# ---- dialogue: Scene 2's lines (output frames 0..719) + Scene 3's (720..1439)
dlg3 = Dialogue()
for it in S.dlg.items:
    dlg3.items.append(dict(it))
for (o0, who, lines, until) in globals().get('dialogue3', []):
    dlg3.add(T2 + o0, who, lines, until=T2 + until)
assert not dlg3.check(), dlg3.check()

sc3 = S.sc                        # same Scene object: events, wounds, auras, ghosts, hit/land effects all carry over
sc3.shot, sc3.total, sc3.dialogue, sc3.name = shot3, T2 + T3, dlg3, 'scene03'
sc3.freezes.update(freezes3)
for fn in globals().get('setup3', []):
    fn(sc3)


def run(mode, out, arg=None):
    os.makedirs(out, exist_ok=True)
    if mode in ('stills', 'gstills'):            # stills = Scene 3 output frames; gstills = global output frames (0..719 = Scene 2)
        fr = [(T2 if mode == 'stills' else 0) + int(v) for v in arg.split(',')]
        render_scene(sc3, stills=set(fr), still_dir=out)
        return None
    outs = {'text': (os.path.join(out, 'scene03_text.mp4'), T2, T2 + T3), 'clean': (os.path.join(out, 'scene03_clean.mp4'), T2, T2 + T3)}
    st = render_scene(sc3, outs=outs)
    new = [c for c in st['contacts'] if c['frame'] >= N2 and not c['whiff']]
    cues = [dict(c, out=c['out'] - T2) for c in sc3.cues if c['out'] >= T2 or (c['kind'] == 'boom' and c.get('power', 1) >= 2)]   # Rage Blast boom (Scene 2, out ~640) keeps its tail into Scene 3
    json.dump(dict(scene='scene03', frames=T3, fps=24, cues=cues, contacts=new, cuts=[c for c in st['cuts']] if st['cuts'] else [],
                   flash=[f for f in st['flash'] if f[0] >= T2]), open(os.path.join(out, 'scene03_stats.json'), 'w'), indent=1, default=lambda o: o.tolist() if hasattr(o, 'tolist') else str(o))
    return st


if __name__ == '__main__':
    mode, out = sys.argv[1], sys.argv[2]
    run(mode, out, sys.argv[3] if len(sys.argv) > 3 else None)
