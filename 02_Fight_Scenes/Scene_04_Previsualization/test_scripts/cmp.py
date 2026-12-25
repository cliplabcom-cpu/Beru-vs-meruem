import cv2, numpy as np
out=[]
for f,title,vals in (('/tmp/sc/s1_270.png','Scene 1 (V3 render), output frame 270, zoom 3 = 192 px/m',(565,615,622,'Beru skull 1.98 m','Meruem skull 1.68 m, crest 1.72 m')),
                     ('/tmp/sc/s2_45.png','Scene 2 (V4 render), output frame 45, zoom 3 = 192 px/m',(585,615,622,'Beru skull 1.88 m (bent stance)','Meruem skull 1.68 m, crest 1.72 m'))):
    im=cv2.imread(f)[380:1010].copy(); o=380
    def line(y,c,t,x0,x1):
        cv2.line(im,(x0,y-o),(x1,y-o),c,2); cv2.putText(im,t,(x0,y-o-8),0,.8,c,2)
    for h,c in ((0,(255,255,255)),(1.70,(190,255,160)),(2.00,(80,180,255))):
        y=945-round(h*192); cv2.line(im,(60,y-o),(1860,y-o),c,1); cv2.putText(im,'%.2f m'%h,(1760,y-o-6),0,.8,c,2)
    line(vals[0],(0,255,255),vals[3],720,960)
    line(vals[1],(255,255,0),vals[4],1060,1340)
    bar=np.zeros((50,1920,3),np.uint8); cv2.putText(bar,title,(20,34),0,.9,(255,255,255),2)
    out+= [bar,im]
foot=np.zeros((60,1920,3),np.uint8); cv2.putText(foot,'Thin lines = rig code targets (1.70 / 2.00 m). Reading error about +/-0.03 m. Antennae and wings are not counted.',(20,38),0,.8,(220,220,220),2)
cv2.imwrite('/mnt/user-data/outputs/scene04_v2_1/scale_comparison_v2_1.png',np.vstack(out+[foot]))
