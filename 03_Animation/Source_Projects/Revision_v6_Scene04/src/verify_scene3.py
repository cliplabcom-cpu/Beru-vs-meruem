"""Compare the rebuilt environment with the last frame of the existing Scene 3 clip."""
import os, sys, json, subprocess, numpy as np, cv2
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); V5 = os.path.join(HERE, '..', '..', 'Revision_v5_Scene03')
sys.path.insert(0, os.path.join(V5, 'src'))
from world3 import World
O = os.path.join(HERE, '..', 'out')
x0, y0, z = json.load(open(O + '/scene03_end.json'))['cam']
W = World(cars=()); W.load(O + '/scene03_world_end.npz'); W.G = np.load(O + '/scene03_ground_end.npy'); W.mG = (W.G != (255, 0, 255)).any(2)
raw = subprocess.run(['ffmpeg', '-v', 'error', '-sseof', '-0.2', '-i', V5 + '/out/scene03/scene03_clean.mp4', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout
last = np.frombuffer(raw[-1920*1080*3:], np.uint8).reshape(1080, 1920, 3)
mine = np.repeat(np.repeat(W.compose(0, x0, y0, 1920 // z, 1080 // z), z, 0), z, 1)
diff = np.abs(last.astype(int) - mine.astype(int)).max(2) > 24
print('camera', (x0, y0, z), 'pixels differing: %.2f%%' % (100 * diff.mean()))
show = last.copy(); show[diff] = (255, 0, 0)
cv2.imwrite(O + '/scene3_end_verify.png', cv2.cvtColor(np.vstack([last, mine, show]), cv2.COLOR_RGB2BGR))
