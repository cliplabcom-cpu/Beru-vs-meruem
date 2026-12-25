"""Isolated environment-only collapse test for B2. Fighters are labelled rectangles."""
import sys, math; sys.path.append('/tmp/tools')
from env import *
g=9.8/576.0                                   # m per frame^2
W=street(lamps=(2.0,7.4,25.0))                # lamp 16.8 already broken by the car
W.hole(m(14.2), GY-m(1.3), m(1.4)); W.crack(m(14.2),GY+2,m(2.4)); W.mB=(W.B!=KEY).any(2)
b=W.blds[2]; X0b,X1b,TOP=b['x0'],b['x1'],b['top']
assert b['floors']==5
B_before=W.B.copy()
tex=W.B[TOP:GY,X0b:X1b].copy(); W.B[TOP:GY,X0b:X1b]=KEY; W.mB=(W.B!=KEY).any(2)
W.D[:GY-20,X0b:X1b]=0
FLOORS=[(0,3.6,660),(3.6,6.8,662),(6.8,10.0,664),(10.0,13.2,666),(13.2,(GY-TOP)/PPM,667)]
rng=np.random.default_rng(3)
def profile(x):
    if x<11.3 or x>18.9: return 0.0
    edge=min(1,(x-11.3)/1.2,(18.9-x)/1.0)
    dip=max(0,1-abs(x-15.0)/1.7)
    return 3.0*edge*(1-0.62*min(1,dip*1.6))
# ---- cut every floor into irregular chunks
h,wd=tex.shape[:2]; yy,xx=np.mgrid[0:h,0:wd]
jx=cv2.resize(rng.uniform(-14,14,(h//16+1,wd//16+1)).astype(np.float32),(wd,h)); jy=cv2.resize(rng.uniform(-14,14,(h//16+1,wd//16+1)).astype(np.float32),(wd,h))
chunks=[]
for k,(lo,hi,rel) in enumerate(FLOORS):
    r0,r1=max(0,h-m(hi)),h-m(lo)
    seeds=[(rng.uniform(0,wd),rng.uniform(r0,r1)) for _ in range(18)]
    d=np.stack([((xx[r0:r1]+jx[r0:r1]-sx)**2+((yy[r0:r1]+jy[r0:r1]-sy)*1.5)**2) for sx,sy in seeds])
    lab=d.argmin(0)
    for i in range(len(seeds)):
        ys,xs=np.nonzero(lab==i)
        if len(ys)<60: continue
        a,bb,c,e=ys.min(),ys.max()+1,xs.min(),xs.max()+1
        msk=(lab[a:bb,c:e]==i)
        spr=np.full((bb-a,e-c,3),KEY,np.uint8); spr[msk]=tex[r0+a:r0+bb,c:e][msk]
        edge=msk&~cv2.erode(msk.astype(np.uint8),np.ones((3,3),np.uint8),borderValue=0).astype(bool)
        cx=(X0b+(c+e)/2)/PPM; cy=(h-(r0+(a+bb)/2))/PPM
        centre=1-abs((c+e)/2-wd/2)/(wd/2)
        chunks.append(dict(spr=spr,edge=edge,k=k,x=cx,y=cy,x0=cx,y0=cy,rel=rel, jit=float(rng.uniform(0,.9))*(1+centre)*.6,
                           vx=rng.uniform(-.025,.025)+(cx-15.2)*.004, vy=0.0, a=0.0, w=rng.uniform(-2.2,2.2),
                           rest=None, state='built', hh=(bb-a)/2/PPM))
def rot(c):
    s=c['spr']; pad=int(math.hypot(*s.shape[:2]))+2
    canvas=np.full((pad,pad,3),KEY,np.uint8); oy,ox=(pad-s.shape[0])//2,(pad-s.shape[1])//2
    canvas[oy:oy+s.shape[0],ox:ox+s.shape[1]]=s
    q=int(round(c['a']/15))*15                         # quantised angles, hard pixels
    out=cv2.warpAffine(canvas,cv2.getRotationMatrix2D((pad/2,pad/2),q,1),(pad,pad),flags=cv2.INTER_NEAREST,borderValue=KEY)
    if c['state']!='built':
        k=(out!=KEY).any(2).astype(np.uint8); ed=(k&~cv2.erode(k,np.ones((3,3),np.uint8)))>0; out[ed]=(30,24,36)
    return out
dust=[]; bits=[]; extra=[]; impacts={}
def puff(x,y,n,r,spread,life,up=0.01):
    for _ in range(n):
        dust.append([x+rng.uniform(-spread,spread), max(.1,y+rng.uniform(-.3,.6)), rng.uniform(-.035,.035), rng.uniform(0,up), r*rng.uniform(.6,1.3), 0, life*rng.uniform(.7,1.2), int(rng.integers(0,3))])
def chips(x,y,n,glass=False):
    for _ in range(n):
        bits.append([x,y,rng.uniform(-.09,.09),rng.uniform(-.02,.12), glass])
def step(f):
    if f==660:
        for x in (12.3,13.4,16.6,17.8): puff(x,.5,5,.55,.4,50)
        chips(13.5,1.6,40,True); chips(16.5,1.6,40,True)
    t=max(0,f-660); A=0.70*g; D=0.5*A*t*t
    for c in chunks:
        lo,hi,rel=FLOORS[c['k']]
        if c['state']=='built' and f>=660:
            c['y']=c['y0']-D
            if lo-D<=(0 if c['k']==0 else 2.0)+c['jit']:
                c['state']='fall'; c['relf']=f
                c['vy']=-A*t*.35; c['y']=max(c['y'],c['hh'])
                c['rest']=profile(c['x0'])*rng.uniform(0,.82)
                if rng.random()<.3: chips(c['x'],c['y'],6,rng.random()<.5)
                if rng.random()<.35: puff(c['x'],max(.3,c['y']),1,.6,.3,26,.01)
        if c['state']=='fall':
            c['vy']-=g; c['x']+=c['vx']; c['y']+=c['vy']; c['a']+=c['w']
            half=c['spr'].shape[1]/2/PPM; c['x']=min(18.95-half,max(11.55,c['x']))
            floor=max(profile(c['x'])*.0, c['rest'])+c['hh']*.45
            if c['y']<=floor:
                c['y']=floor; c['state']='rest'; c['a']+=rng.uniform(-25,25); c['landed']=f
                impacts.setdefault(c['k'],[]).append(f)
                if rng.random()<.55: puff(c['x'],max(.2,c['rest']),2,.5+.08*c['k'],.3,34,.02)
                chips(c['x'],c['rest']+.3,4)
                # break on impact: keep only the lower-left part of big pieces
                s=c['spr']
                if s.shape[0]>60 and s.shape[1]>50:
                    cut=rng.uniform(.45,.75); n=int(s.shape[0]*cut); c['spr']=s[-n:,:int(s.shape[1]*rng.uniform(.55,.9))]
    for p in dust: p[0]+=p[2]; p[1]+=p[3]; p[2]*=.95; p[3]*=.94; p[4]+=.018 if p[5]<20 else .006; p[5]+=1
    dust[:]=[p for p in dust if p[5]<p[6]]
    for q in bits: q[0]+=q[2]; q[1]+=q[3]; q[3]-=g
    bits[:]=[q for q in bits if q[1]>.02]
def cracks(view,f,x0,y0):
    r=np.random.default_rng(11); top=min(6.0,(f-658)*.7)
    for sx in (12.9,15.1,17.3):
        x,y=sx,0.0
        while y<top:
            nx,ny=x+r.uniform(-.45,.45),y+r.uniform(.35,.9)
            if y>0 or True: cv2.line(view,(m(x)-x0,GY-m(y)-y0),(m(nx)-x0,GY-m(min(ny,top))-y0),(20,14,26),2)
            x,y=nx,ny
FILL=[(rng.uniform(11.4,18.8),rng.uniform(0,1),int(rng.integers(5,15)),int(rng.integers(0,len(RUBBLE)))) for _ in range(1100)]
def pile(view,amt,x0,y0,front=False):
    for x,u,sz,c in FILL:
        top=profile(x)*amt
        if top<.05: continue
        X,Y=m(x)-x0,GY-m(u*top*.92)-y0
        cv2.rectangle(view,(X-sz//2,Y-sz//2),(X+sz//2,Y+sz//3),RUBBLE[c],-1)
        cv2.line(view,(X-sz//2,Y-sz//2),(X+sz//2,Y-sz//2),(170,164,184),1)
def amount(f):
    ks=[(660,0),(668,.2),(679,.4),(688,.65),(696,.85),(703,1.0)]
    return float(np.interp(f,[k[0] for k in ks],[k[1] for k in ks]))
CARW=cv2.getRotationMatrix2D((m(4),m(4)),-12,1.0)
wc=cv2.warpAffine(CARC,CARW,(m(8),m(8)),flags=cv2.INTER_NEAREST,borderValue=KEY)
MK={640:(17.0,1.7,0),660:(17.0,1.7,0),665:(17.0,1.3,0),668:(17.2,1.8,.15),674:(18.3,2.2,.55),682:(19.5,1.2,0),696:(19.5,1.7,0),767:(19.5,1.7,0)}
# B block: x, top, bottom, width
BK={643:(17.8,2.5,1.8,1.6),652:(15.0,1.8,1.0,1.5),662:(15.0,1.3,.7,1.5)}
RISE={708:(15.0,1.6,1.2,1.3),714:(15.0,1.8,1.2,1.3),720:(15.0,2.4,1.2,1.0),723:(15.0,2.4,1.2,1.0),727:(15.0,2.0,1.2,1.1),729:(15.0,2.0,1.2,1.1),740:(15.0,3.2,1.2,.7),767:(15.0,3.2,1.2,.7)}
def render(f):
    z=1 if 660<=f<708 else 2
    vw,vh=1920//z,1080//z
    if z==1: x0,y0=0,GY+m(.75)-vh
    else: x0,y0=m(17.25)-vw//2, GY+m(1.0)-vh
    if f>=696 or f<660: pass
    shake=0
    if 660<=f<706:
        for t,a in ((660,4),(679,7),(688,7),(696,8),(702,9)):
            if 0<=f-t<6: shake=max(shake,int(a*(1-(f-t)/6)))*(1 if f%2 else -1)
    view=W.compose(f,x0,y0+abs(shake)*0,vw,vh).copy()
    if shake: view=np.roll(view,shake,axis=0)
    # building behind the street furniture: paint chunks only where no lamp/road layer sits
    front=W.mG[y0:y0+vh,x0:x0+vw]|(W.D[y0:y0+vh,x0:x0+vw,3]>0)
    layer=view.copy()
    if f<660:
        s=(tex!=KEY).any(2); ox,oy=X0b-x0,TOP-y0
        a,bb,c,d=max(0,ox),max(0,oy),min(vw,ox+wd),min(vh,oy+h)
        layer[bb:d,a:c][s[bb-oy:d-oy,a-ox:c-ox]]=tex[bb-oy:d-oy,a-ox:c-ox][s[bb-oy:d-oy,a-ox:c-ox]]
    else:
        for c in sorted((c for c in chunks if c['state']!='rest'),key=lambda c:-c['k']):
            put(layer,c['spr'] if c['state']=='built' and c['a']==0 else rot(c),m(c['x']),GY-m(c['y']),x0,y0)
        if f<670: cracks(layer,f,x0,y0)
    view[~front]=layer[~front]
    put(view,wc,m(14.6),GY-m(1.17),x0,y0)
    if f>=660:
        pile(view,amount(f),x0,y0)
        for c in sorted((c for c in chunks if c['state']=='rest'),key=lambda c:-c['y']):
            put(view,rot(c),m(c['x']),GY-m(c['y']),x0,y0)
    if f>=696:                                          # one wheel left visible
        for r,col in ((.31,(10,8,18)),(.15,(150,152,168))): cv2.circle(view,(m(13.1)-x0,GY-m(.45)-y0),m(r),col,-1)
    cols=((122,112,132),(150,138,148),(104,96,118))
    den=np.zeros((vh,vw),np.float32); by,bx=np.ogrid[:vh,:vw]
    for i,(px,py,vx_,vy_,r,age,life,col) in enumerate(dust):
        w=(1-age/life)*min(1,(age+2)/6)
        for j,(ox,oy,rr) in enumerate(((0,0,.8),(.55,.1,.55),(-.5,-.15,.6),(.15,.45,.45))):
            s1=1 if (col+j)%2 else -1
            X,Y,R=m(px+ox*r*s1)-x0,GY-m(py+oy*r)-y0,max(2,m(r*rr))
            a,bb,c,d=max(0,X-R),max(0,Y-R),min(vw,X+R+1),min(vh,Y+R+1)
            if a>=c or bb>=d: continue
            den[bb:d,a:c]+=w*.55*np.clip(1-((bx[:,a:c]-X)**2+(by[bb:d]-Y)**2)/R**2,0,1).astype(np.float32)
    wx=(np.arange(vw)+x0)/PPM
    cap=np.where(np.abs(wx-15.0)<1.3,.35,1.0) if f>=690 else np.ones(vw)
    if f>=730: cap=np.minimum(cap,.25)
    lvl=np.minimum(den*14,13*cap[None,:])
    dm=BAYER[(np.arange(vh)[:,None]+y0)&3,(np.arange(vw)[None,:]+x0)&3]<lvl
    view[dm]=cols[2]; view[dm&(den>.55)]=cols[0]; view[dm&(den>1.1)]=cols[1]
    for px,py,_,_,glass in bits:
        X,Y=m(px)-x0,GY-m(py)-y0
        if 0<=X<vw-4 and 0<=Y<vh-4: view[Y:Y+(3 if glass else 4),X:X+(3 if glass else 4)]=(175,205,240) if glass else (150,120,108)
    # fighter placeholders
    if f<696:
        x,top,bot=interp(MK,f); block(view,x,top,.55,x0,y0,(120,255,160),'M block',bot)
    else: block(view,19.5,1.7,.55,x0,y0,(120,255,160),'M block')
    if 643<=f<=662:
        x,top,bot,w_=interp(BK,f); block(view,x,top,w_,x0,y0,(255,190,90),'B block',bot)
    if f>=708:
        x,top,bot,w_=interp(RISE,f); block(view,x,top,w_,x0,y0,(255,190,90),'B block',bot)
    if f>=696:
        r=np.random.default_rng(21)                     # rubble lip in front of B's feet
        for _ in range(130):
            px=r.uniform(14.2,15.8); py=r.uniform(.6,1.25)*(1-abs(px-15)/2.2)+.1; s=int(r.integers(6,16))
            X,Y=m(px)-x0,GY-m(py)-y0; col=RUBBLE[int(r.integers(len(RUBBLE)))]
            cv2.rectangle(view,(X-s//2,Y),(X+s//2,Y+s*2//3),col,-1); cv2.line(view,(X-s//2,Y),(X+s//2,Y),(170,164,184),1)
    cv2.putText(view,'ENVIRONMENT TEST  frame %d  zoom %d'%(f,z),(10,20),0,.5,(255,255,255),1)
    return view if z==1 else cv2.resize(view,(1920,1080),interpolation=cv2.INTER_NEAREST)
frames=[]
for f in range(640,768):
    step(f); frames.append(render(f))
video(OUT+'/collapse_test.mp4',frames)
video(OUT+'/collapse_test_half_speed.mp4',[v for v in frames for _ in (0,1)])
sheet(OUT+'/collapse_frames.png',frames,[650,661,668,674,680,686,691,695,700,706,708,720,727,740,767],640,cols=3,w=640)
for k in range(5):
    v=impacts.get(k,[]); print('floor',k+1,'breaks',sorted({c.get('relf') for c in chunks if c['k']==k})[::2],'impact',(min(v),int(np.median(v)),max(v)) if v else None,'chunks',sum(c['k']==k for c in chunks))
print('not landed',sum(c['state']!='rest' for c in chunks))
right=max(c['x']+c['spr'].shape[1]/2/PPM for c in chunks); print('rightmost rubble m',round(right,2),'B3 starts',round(W.blds[3]['x0']/PPM,2))
others=np.ones(CW,bool); others[X0b:X1b]=False
print('other buildings pixels changed',int((W.B[:,others]!=B_before[:,others]).any(2).sum()))
