import numpy as np, wave, subprocess
SR=48000; D='/mnt/user-data/outputs/scene04_v2_1/'; rng=np.random.default_rng(4)
def noise(d,lo,hi):
    n=int(d*SR); F=np.fft.rfft(rng.standard_normal(n)); f=np.fft.rfftfreq(n,1/SR)
    F*=1/(1+(lo/(f+1))**4)/(1+(f/hi)**4); x=np.fft.irfft(F,n); return x/(np.abs(x).max()+1e-9)
def env(x,a,k): t=np.arange(len(x))/SR; return x*np.minimum(1,t/a)*np.exp(-t*k)
def tone(d,f0,f1): n=int(d*SR); return np.sin(2*np.pi*np.cumsum(np.linspace(f0,f1,n))/SR)
def thud(d=.8): return env(.8*tone(d,90,32),.004,6)+.6*env(noise(d,20,300),.002,9)
def boom(): return env(tone(1.4,70,26),.005,3)+.8*env(noise(1.4,20,900),.002,5)+.4*env(noise(1.4,1500,7000),.001,14)
def crack(): return env(noise(.35,900,9000),.001,22)+.5*env(noise(.35,100,900),.001,14)
def glass():
    x=.4*env(noise(.7,3000,12000),.001,9)
    for _ in range(14):
        i=int(rng.uniform(0,.35)*SR); p=env(tone(.2,*[rng.uniform(2500,7000)]*2),.001,28)*.25; x[i:i+len(p)]+=p
    return x
def whoosh(d): x=noise(d,200,2500); return x*np.sin(np.pi*np.linspace(0,1,len(x)))**2
def groan(d,f): x=tone(d,f,f*1.35)+.5*tone(d,f*2.7,f*3.3); x=np.tanh(2*x)*(.6+.4*tone(d,11,17)); return x*np.sin(np.pi*np.linspace(0,1,len(x)))**.5*.6
def rumble(d): x=noise(d,18,160); r=int(.15*SR); g=np.ones(len(x)); g[:r]=np.linspace(0,1,r); g[-4*r:]=np.linspace(1,0,4*r); return x*g
def pebbles(d,n):
    x=np.zeros(int(d*SR))
    for _ in range(n):
        p=env(noise(.05,1200,6000),.001,90)*rng.uniform(.2,.8); i=int(rng.uniform(0,len(x)-len(p))); x[i:i+len(p)]+=p
    return x
def breath(): return whoosh(.55)*.5
def make(name,first,n,cues):
    out=np.zeros((int(n/24*SR),2))
    for fr,snd,g,pan in cues:
        i=int((fr-first)/24*SR); s=snd[:len(out)-i]*g
        out[i:i+len(s),0]+=s*min(1,1-pan); out[i:i+len(s),1]+=s*min(1,1+pan)
    out*=.89/np.abs(out).max()
    w=D+name+'_temp_audio.wav'
    with wave.open(w,'wb') as h:
        h.setnchannels(2); h.setsampwidth(2); h.setframerate(SR); h.writeframes((out*32767).astype('<i2').tobytes())
    subprocess.run(['ffmpeg','-v','error','-y','-i',D+name+'.mp4','-i',w,'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','192k',D+name+'_sound.mp4'],check=True)
    for fr in (cues[0][0],):
        pass
    a=int((max(cues,key=lambda c:c[2])[0]-first)/24*SR)
    print(name,'seconds',len(out)/SR,'peak',round(float(np.abs(out).max()),2),'loudest at frame',first+int(np.argmax(np.abs(out).max(1))/SR*24))
make('car_test_B',420,80,[(432,groan(.45,70),.45,.2),(438,groan(.5,110),.4,.2),(450,whoosh(.9),.5,0),(459,glass(),.45,-.2),(459,crack(),.4,-.2),
    (474,boom(),1.0,-.3),(474,glass(),.7,-.3),(477,pebbles(.8,40),.5,-.3),(478,rumble(.9),.25,-.6),(478,crack(),.35,.1)])
make('collapse_test',640,128,[(643,whoosh(.4),.6,0),(652,boom(),.9,-.1),(660,crack(),.8,0),(660,rumble(2.6),.55,0),
    (668,thud(),.8,0),(673,crack(),.6,-.2),(682,thud(.4),.35,.5),(687,crack(),.6,.2),(688,thud(),.85,0),(696,crack(),.55,-.1),(698,thud(),.9,0),
    (703,crack(),.55,.1),(708,thud(),.8,0),(712,thud(),.9,0),(718,boom(),.7,0),(720,pebbles(1.2,70),.5,0),(724,noise(1.8,150,700)*np.sin(np.pi*np.linspace(0,1,int(1.8*SR)))**.3,.1,0),
    (726,pebbles(.3,18),.7,-.2),(731,breath(),.35,-.2),(740,thud(.9),.5,0),(748,breath(),.3,-.2),(750,noise(.75,150,600)*np.linspace(1,0,int(.75*SR)),.1,0),(758,breath(),.3,-.2)])
