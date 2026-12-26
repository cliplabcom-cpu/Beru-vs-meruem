"""Exact Scene 3 V5 end environment: run Scene 3's own simulation, write no video or image, save only the world.
Fighter compositing is switched off; Scenes 1-3 files are only read."""
import os, sys
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
V5 = os.path.join(HERE, '..', '..', 'Revision_v5_Scene03', 'src')
sys.path.insert(0, V5)
import json, numpy as np
import stage3, scene03
stage3.blit = lambda *a, **k: None
st = stage3.render_scene(scene03.sc)
W = scene03.sc.world
out = os.path.join(HERE, '..', 'out'); os.makedirs(out, exist_ok=True)
W.save(os.path.join(out, 'scene03_world_end.npz'))
np.save(os.path.join(out, 'scene03_ground_end.npy'), W.G)
json.dump(dict(cam=[int(v) for v in st['cam'][-1]], frames=st['frames']), open(os.path.join(out, 'scene03_end.json'), 'w'))
print('frames', st['frames'], 'final cam x0,y0,z', st['cam'][-1])
