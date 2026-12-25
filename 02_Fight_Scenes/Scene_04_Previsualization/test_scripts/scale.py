import sys, cv2, numpy as np
R='/home/claude/cliplabcom-cpu/beru-vs-meruem/03_Animation/Source_Projects/'
a=cv2.imread('/tmp/sc/s1_270.png'); b=cv2.imread('/tmp/sc/s2_45.png')
heads=[a[480:660,500:640],a[590:680,1340:1480],b[500:680,480:620],b[590:680,1350:1490]]
tiles=[]
for h in heads:
    t=cv2.resize(h,None,fx=4,fy=4,interpolation=cv2.INTER_NEAREST); c=np.zeros((720,560,3),np.uint8); c[:t.shape[0],:t.shape[1]]=t[:720,:560]; tiles.append(c)
cv2.imwrite('/tmp/sc/heads.png',np.hstack(tiles))
