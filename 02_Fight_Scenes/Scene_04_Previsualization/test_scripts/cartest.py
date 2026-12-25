import sys; sys.path.append('/tmp/tools')
from env import *
VAR=sys.argv[1]; W=street(); W0G=None
W_nolamp=World(cars=(), lamps=(2.0,7.4,25.0))
X0,Y0=m(10.0), GY+m(1.0)-540
BOTTOM=lambda a: (L/2)*math.sin(math.radians(a))+(H/2)*math.cos(math.radians(a))
def qa(a): return min(ANGLES,key=lambda s:abs(s-a))
def carpose(f):
    """centre x, centre y (m above road), angle"""
    if VAR=='B' and f>=438:
        if f<450:                                            # heave: rear keeps rising, car not yet airborne
            a=12+6*(f-437)/13; t=math.radians(a)
            return 23.2-(L/2)*math.cos(t)+(H/2)*math.sin(t), (L/2)*math.sin(t)+(H/2)*math.cos(t), a
        if f<=474:
            u=(f-450)/24
            return 21.1-6.1*u, 1.45+0.62*u+4.9*u*(1-u), 18+27*u
        u=min(1,(f-476)/5) if f>476 else 0
        a=45-33*u*u                                          # wreck stays propped, nose down
        return 15.0-0.4*u, BOTTOM(a), a
    if f<432: return 21.0, H/2, 0
    if f<438:
        a=12*((f-431)/7)**2; t=math.radians(a)         # rear lifts first, pivot on front wheels
        return 23.2-(L/2)*math.cos(t)+(H/2)*math.sin(t), (L/2)*math.sin(t)+(H/2)*math.cos(t), a
    if f<=474:
        u=(f-438)/36
        return 21.2-6.2*u, 1.2+0.87*u+11.025*u*(1-u), 12+33*u
    u=min(1,(f-476)/5) if f>476 else 0                    # hit-stop 475-476, then falls flat
    a=45*(1-u*u)
    return 15.0-0.4*u, BOTTOM(a), a
# fighter placeholders: x, top of body (m), from the V2 position table
MK={424:(18.2,1.70),431:(18.2,1.60),437:(18.2,1.50),440:(18.2,1.25),462:(18.3,1.25),466:(18.4,1.35),470:(18.7,1.55),474:(18.8,1.70),499:(18.8,1.70)}
BK={424:(14.8,1.9,.7),431:(15.3,1.9,.7),438:(15.5,1.7,.7),444:(15.8,1.5,.8),448:(16.1,.8,1.3),452:(16.4,.75,1.3),464:(17.3,.75,1.3),468:(17.6,.9,1.1),474:(17.8,1.5,.8),478:(17.6,1.9,.7),499:(17.6,1.9,.7)}
wc=CARC.copy(); ox,oy=m(4)-m(L)//2, m(4)+m(H)//2
cv2.circle(wc,(ox+m(.82),oy-m(.31)),m(.32),(30,28,40),-1)
for p,q in (((1.3,1.3),(2.1,1.0)),((1.5,1.0),(1.9,1.35)),((2.3,1.33),(3.2,1.0)),((2.5,1.0),(2.9,1.3)),((.3,.8),(.9,.35)),((.6,.9),(1.2,.6))):
    cv2.line(wc,(ox+m(p[0]),oy-m(p[1])),(ox+m(q[0]),oy-m(q[1])),(12,10,22),2)
cv2.fillPoly(wc,[np.array([(ox+m(a),oy-m(b)) for a,b in ((-.05,.95),(.35,.92),(.2,.62),(.5,.45),(-.05,.3))])],KEY)
WRECK={a:cv2.warpAffine(wc,cv2.getRotationMatrix2D((m(4),m(4)),-a,1.0),(m(8),m(8)),flags=cv2.INTER_NEAREST,borderValue=KEY) for a in ANGLES}
if VAR=='B':
    MK.update({462:(18.6,1.25),466:(18.9,1.25),470:(19.2,1.45),474:(19.2,1.70),478:(18.9,1.70),499:(18.9,1.70)})
    BK.update({458:(17.0,.75,1.3),464:(17.7,.75,1.3),468:(18.1,.75,1.2),474:(18.0,1.5,.8),478:(17.8,1.9,.7),499:(17.8,1.9,.7)})
frames=[]; log=[]
lamp_hit=None
for f in range(420,500):
    cx,cy,a=carpose(f); spr=SPR[qa(a)]
    if f>=438:                                             # settle sprite so quantised angle never dips below road
        cy=max(cy, BOTTOM(qa(a)))
    # lamp 16.8: first frame the car silhouette reaches the pole
    probe=np.zeros((540,960,3),np.uint8); cm=put(probe,spr,m(cx),GY-m(cy),X0,Y0)
    px=m(16.8)-X0
    pole=cm[max(0,GY-m(5.2)-Y0):GY-Y0, px-3:px+4]
    if lamp_hit is None and pole.any():
        ys=np.nonzero(pole.any(1))[0]; lamp_hit=(f, round((GY-(ys.max()+max(0,GY-m(5.2)-Y0)+Y0))/PPM,2), round((GY-(ys.min()+max(0,GY-m(5.2)-Y0)+Y0))/PPM,2))
    if f==475:
        for wd in (W, W_nolamp): pass
        W.hole(m(14.2), GY-m(1.3), m(1.4)); W.crack(m(14.2), GY+2, m(2.4)); W.mB=(W.B!=KEY).any(2)
    if lamp_hit and f==lamp_hit[0]:
        W.G=W_nolamp.G; W.mG=W_nolamp.mG                  # pole snaps: swap in the street without it
    view=W.compose(f,X0,Y0,960,540).copy()
    if lamp_hit:                                           # stump and falling top section
        h0=max(.5,lamp_hit[1]); s=(m(16.8)-X0, GY-Y0)
        cv2.line(view,s,(s[0],GY-m(h0)-Y0),(18,16,30),4)
        t=(f-lamp_hit[0])/24; drop=min(h0-.1, 4.9*t*t); ang=min(1.45, 2.2*t*t+1.2*t)
        base=(m(16.8)-X0-int(m(1.0)*t), GY-m(h0-drop)-Y0); ln=m(5.2-h0)
        tip=(int(base[0]-ln*math.sin(ang)), int(base[1]-ln*math.cos(ang)))
        cv2.line(view,base,tip,(18,16,30),4); cv2.rectangle(view,(tip[0]-8,tip[1]-3),(tip[0]+8,tip[1]+3),(255,224,150),-1)
    mx,mtop=interp(MK,f); bx,btop,bw=interp(BK,f)
    mm=block(view,mx,mtop,.55,X0,Y0,(120,255,160),'M block')
    bm=block(view,bx,btop,bw,X0,Y0,(255,190,90),'B block')
    if 424<=f<=437:                                        # tail reach marker: straight line, capped at 1.2 m
        t=math.radians(a); rear=(23.2-L*math.cos(t)+.3, L*math.sin(t)+.3)
        root=(mx+.1,.8); d=math.dist(root,rear); k=min(1,1.2/d)
        end=(root[0]+(rear[0]-root[0])*k, root[1]+(rear[1]-root[1])*k)
        cv2.line(view,(m(root[0])-X0,GY-m(root[1])-Y0),(m(end[0])-X0,GY-m(end[1])-Y0),(120,255,160),3)
        log.append(('tail',f,round(d,2)))
    if VAR=='B' and f>=475: spr=WRECK[qa(a)]
    cm=put(view,spr,m(cx),GY-m(cy),X0,Y0)
    if VAR=='B' and f>=474:                                # impact dust and rubble in front of the wreck
        rng=np.random.default_rng(9); t=(f-474)/24
        for _ in range(26):
            px_=m(rng.uniform(12.6,16.8)+rng.uniform(-1,1)*t)-X0; py=GY-m(rng.uniform(.05,.45)+.5*t)-Y0; r=int(rng.uniform(5,16)*min(1,.4+2*t))
            yy,xx=np.ogrid[:540,:960]; k=((xx-px_)**2+(yy-py)**2<r*r)&(BAYER[yy&3,xx&3]<max(0,9-9*t))
            view[k]=(140,128,140)
        for _ in range(40):
            gx=m(rng.uniform(12.5,16.6))-X0; k_=int(rng.integers(2,7))
            cv2.rectangle(view,(gx,GY-Y0-k_//2),(gx+k_,GY-Y0+3),(112,86,80),-1)
    if f>=475:                                             # glass, wheel
        rng=np.random.default_rng(5); t=(f-474)/24
        for _ in range(90):
            vx,vy=rng.uniform(-4,3),rng.uniform(0,6); gx=14.2+rng.uniform(-.9,.9)+vx*t; gy=max(.03,rng.uniform(.6,2.4)+vy*t-4.9*t*t)
            X,Y=m(gx)-X0,GY-m(gy)-Y0
            if 0<=X<958 and 0<=Y<538: view[Y:Y+2,X:X+2]=(170,200,235)
        wx=13.4-2.2*t; X,Y=m(wx)-X0,GY-m(.31)-Y0
        for r,col in ((.31,(10,8,18)),(.15,(150,152,168))): cv2.circle(view,(X,Y),m(r),col,-1)
        cv2.line(view,(X,Y),(int(X+m(.25)*math.cos(t*14)),int(Y-m(.25)*math.sin(t*14))),(10,8,18),2)
    # raster clearance between car and blocks (metres); negative = overlapping pixel count
    dist=cv2.distanceTransform((~cm).astype(np.uint8),cv2.DIST_L2,3)
    for name,msk,x,w_ in (('M',mm,mx,.55),('B',bm,bx,bw)):
        ov=int((cm&msk).sum())
        log.append((name,f,-ov if ov else round(float(dist[msk].min())/PPM,2)))
    log.append(('car',f,(round(cx,2),round(cy,2),qa(a), round(float(np.nonzero(cm.any(0))[0].min()+X0)/PPM,2), round(float(np.nonzero(cm.any(0))[0].max()+X0)/PPM,2))))
    cv2.putText(view,'ENVIRONMENT TEST  frame %d  car angle %d'%(f,qa(a)),(10,20),0,.5,(255,255,255),1)
    frames.append(cv2.resize(view,(1920,1080),interpolation=cv2.INTER_NEAREST))
video(OUT+'/car_test_%s.mp4'%VAR, frames)
video(OUT+'/car_test_'+VAR+'_half_speed.mp4', [v for v in frames for _ in (0,1)])
sheet(OUT+'/car_test_'+VAR+'_frames.png', frames, [433,440,449,453,456,459,462,465,468,471,474,481], 420)
for n in ('M','B'):
    v=[(x[2],x[1]) for x in log if x[0]==n and 432<=x[1]<=474]
    print(n,'worst clearance 432-474',min(v),'overlap frames',[f for c,f in v if c<0])
    print(n,'any overlap 420-499',[(x[1],x[2]) for x in log if x[0]==n and x[2]<0])
print('tail distance root->rear',[(x[1],x[2]) for x in log if x[0]=='tail'][::2])
print('lamp first contact (frame, low m, high m)',lamp_hit)
for x in log:
    if x[0]=='car' and x[1] in (420,437,438,456,474,481,499): print(x[1],x[2])
