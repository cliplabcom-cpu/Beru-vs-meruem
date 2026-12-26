import sys, math, cv2, numpy as np
sys.dont_write_bytecode = True
ROOT='/home/claude/cliplabcom-cpu/beru-vs-meruem/03_Animation/Source_Projects/Revision_v5_Scene03'
sys.path.append(ROOT+'/src')
from world3 import World, KEY, RUBBLE
from stage21 import PPM, CW, CH, GY, m, car, lamp, BAYER
OUT='/mnt/user-data/outputs/scene04_v2_1'
LAMPS=(2.0,7.4,16.8,25.0)

def street(lamps=LAMPS):
    w=World(cars=(), lamps=lamps)
    w.load(ROOT+'/out/scene02/scene02_world_end.npz')
    # approximate re-application of Scene 3's wall impact (Scene 3 saved no end state)
    w.hole(m(4.74)-10, GY-m(1.2), m(1.3)); w.crack(m(4.74), GY+2, m(2.0)); w.crater(m(4.74), 0.8, 0.5)
    w.mB=(w.B!=KEY).any(2)
    return w

# ---- car sprite (the project's own car() drawing), pre-rotated at fixed angles
L,H=4.4,1.45
CARC=np.full((m(8),m(8),3),KEY,np.uint8)
car(CARC, m(4)-m(L)//2, m(4)+m(H)//2)
ANGLES=(0,12,22,34,45)
SPR={}
for a in ANGLES:
    M_=cv2.getRotationMatrix2D((m(4),m(4)),-a,1.0)          # +a = left (rear) end up
    SPR[a]=cv2.warpAffine(CARC,M_,(m(8),m(8)),flags=cv2.INTER_NEAREST,borderValue=KEY)

def put(img, spr, cx, cy, x0, y0):
    """blit keyed sprite centred on world pixel (cx,cy) into a view whose top-left is (x0,y0); returns view mask"""
    h,w=spr.shape[:2]; mask=np.zeros(img.shape[:2],bool)
    X,Y=int(cx-w//2-x0), int(cy-h//2-y0)
    a,b,c,d=max(0,X),max(0,Y),min(img.shape[1],X+w),min(img.shape[0],Y+h)
    if a<c and b<d:
        s=spr[b-Y:d-Y,a-X:c-X]; k=(s!=KEY).any(2)
        img[b:d,a:c][k]=s[k]; mask[b:d,a:c]=k
    return mask

def block(img, x_m, top_m, w_m, x0, y0, col, label, bottom_m=0.0):
    """placeholder for a fighter: an outlined rectangle, not a character"""
    a=(m(x_m-w_m/2)-x0, GY-m(top_m)-y0); b=(m(x_m+w_m/2)-x0, GY-m(bottom_m)-y0)
    cv2.rectangle(img,a,b,col,2)
    cv2.putText(img,label,(a[0],a[1]-5),0,.45,col,1,cv2.LINE_8)
    mask=np.zeros(img.shape[:2],np.uint8); cv2.rectangle(mask,a,b,1,-1)
    return mask>0

def interp(K,f):
    ks=sorted(K)
    if f<=ks[0]: return K[ks[0]]
    for p,q in zip(ks,ks[1:]):
        if p<=f<=q:
            u=(f-p)/(q-p); return tuple(K[p][i]+(K[q][i]-K[p][i])*u for i in range(len(K[p])))
    return K[ks[-1]]

def video(path, frames):
    import subprocess
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','24','-i','-',
                        '-c:v','libx264','-crf','16','-pix_fmt','yuv420p',path],stdin=subprocess.PIPE)
    for v in frames: p.stdin.write(np.ascontiguousarray(v).tobytes())
    p.stdin.close(); assert p.wait()==0

def sheet(path, frames, picks, first, cols=3, w=640):
    t=[]
    for f in picks:
        s=cv2.resize(frames[f-first],(w,w*9//16),interpolation=cv2.INTER_AREA).copy()
        cv2.putText(s,str(f),(8,22),0,.7,(255,255,0),2); t.append(s)
    while len(t)%cols: t.append(np.zeros_like(t[0]))
    g=np.vstack([np.hstack(t[i:i+cols]) for i in range(0,len(t),cols)])
    cv2.imwrite(path,cv2.cvtColor(g,cv2.COLOR_RGB2BGR))
