import warnings;warnings.filterwarnings("ignore")
from eng import *
from sig import horn,roots
from crest2 import flame,spill,P,BLACK,NETH
CHAR=["0e0a0c","241a1c","40302e","64504a","8c766a"]
WF=["0a2c14","1c7a30","58d048","b4f880","fafff0"]
def cracks(a,m,paths,cols,seed,w=1.2,core=.65,halo=1.4,k=.55,jit=.25):
    c=np.zeros((N,N),bool)
    for p in paths:c|=seg(p,[w]+[w*.85]*(len(p)-2)+[.35])
    c=warp(c,seed,jit,1.2)&m;return c
def aura(a,m,col,r=2.2,al=.0):pass
# ---------------- Ruinous Ember
def ember_coal():
    a=Art()
    for x,y,h,w,s in((20,44,26,12,2),(45,43,28,13,7),(32,42,42,21,4)):flame(a,x,y,h,w,EMB,s)
    m=rough(poly([(8,45),(13,34),(22,30),(30,33),(37,28),(48,32),(56,43),(54,54),(43,61),(24,62),(12,57)]),201,1.4,2.6)
    c=cracks(a,m,[[(30,33),(28,39),(33,44),(30,51),(34,57),(32,62)],[(28,39),(20,41),(16,38),(11,41)],[(33,44),(41,42),(45,46),(54,44)],[(30,51),(22,53),(17,57)],[(41,42),(43,36),(48,33)],[(45,46),(46,53),(43,60)],[(20,41),(19,48),(13,50)]],EMB,202,2,jit=.4)
    h=dome(m,11)-gf(c.astype(float),.35*K)*2;stone(a,m,203,CHAR,h,rock=.8,gain=1.15);a.glow(c,EMB,.95,2,.75)
    top=gf(((yy<40)&m).astype(float),1.6*K);a.e+=(top*.22)[...,None]*rgb("ff6a18")*(m)[...,None]
    for x,y,r in((11,24,1),(52,22,1.1),(16,14,.8),(47,11,.8),(56,31,.8)):a.glow(disc(x,y,r),EMB[2:],.8,.8,.3)
    return a
def ember_claw():
    a=Art()
    for p,w in((curve((32,30),(33,12),(30,1),n=16),np.linspace(7,1.2,16)),(curve((26,32),(12,22),(9,8),n=16),np.linspace(7,1.2,16)),(curve((38,32),(52,22),(55,8),n=16),np.linspace(7,1.2,16))):pass
    flame(a,32,28,28,26,EMB,6);flame(a,22,28,18,10,EMB,3);flame(a,43,28,17,10,EMB,8)
    m=disc(32,34,17.5);n=noise(211,2.4,4);r=np.random.default_rng(12);Q=np.array([(r.uniform(15,49),r.uniform(16,50)) for _ in range(17)]);D=np.sort(np.stack([np.hypot(xx+n*.7-q[0],yy-n*.6-q[1]) for q in Q]),0);gap=D[1]-D[0];c=(gap<1.5)&m
    h=dome(m,14)-gf(c.astype(float),.35*K)*1.8;a.layer(m,h+n*.2,ramp(.45+n*.14,["2a0a06","541208","8a2410","c04a1c","e88038"]),spec=.25,gain=1.15);a.glow(c,EMB,.6,1.7,.7)
    a.e+=(gf(disc(32,33,7).astype(float),4*K)*.35)[...,None]*rgb("ff7a18")*m[...,None]
    for s in(1,-1):
        g=lambda x:32+s*(x-32)
        horn(a,1,[(g(x),y) for x,y in curve((36,59),(62,56),(56,30),(41,24),n=22)],np.linspace(8,1.2,22),NETH)
    horn(a,1,curve((32,58),(33,52),(31,45),(32,36),n=16),np.linspace(7,1.2,16),NETH)
    metal(a,poly([(24,54),(40,54),(44,61),(38,63.5),(26,63.5),(20,61)]),NETH,2.4,spec=.6);gem(a,32,58.6,2.6,EMB,GOLD)
    return a
def ember_shards():
    a=Art();F=["5c1004","b42c08","f4701c","ffbc50","fff6d0"]
    for b,t,w in(((30,42),(20,10),8.5),((38,42),(47,12),8),((24,46),(7,24),8),((42,46),(58,27),7.6),((33,44),(33,1.5),11.5),((20,50),(4,42),6),((46,50),(61,43),6)):
        crystal(a,b,t,w,F,int(b[0]+t[0]));q=seg([b,t],w*.9);a.e+=(gf(q.astype(float),1.8*K)*.16)[...,None]*rgb("ff7a18")
    m=rough(poly([(9,53),(15,46),(24,43),(32,46),(41,42),(50,46),(56,53),(51,60),(36,63),(20,62)]),221,1.4,2.4);c=cracks(a,m,[[(24,44),(27,50),(23,55),(26,61)],[(41,43),(39,50),(43,55),(40,61)],[(27,50),(33,52),(39,50)],[(12,52),(18,54),(23,55)],[(52,51),(47,53),(43,55)]],EMB,222,1.5)
    stone(a,m,223,CHAR,dome(m,8)-gf(c.astype(float),.3*K)*1.6,rock=.75,gain=1.15);a.glow(c,EMB,.8,1.6,.6)
    return a
# ---------------- Weeping Soul
SG=["101a44","26409c","5a90ec","b4e0ff","ffffff"];MASK=["2a3460","5468a0","8ca8d4","c4daf0","f8fdff"]
def soul_mask():
    a=Art()
    for x,y,h,w,s in((17,34,30,13,3),(47,34,30,13,8),(32,30,30,26,5)):flame(a,x,y,h,w,SG,s)
    f=rough(poly(curve((32,12),(49,12),(51,28),n=12)+curve((51,28),(50,42),(41,51),n=12)+[(37,57),(32,59),(27,57)]+curve((23,51),(14,42),(13,28),n=12)+curve((13,28),(15,12),(32,12),n=12)),231,.4,2)
    ey=[poly(curve((32+s*4.6,28.6),(32+s*9,22.4),(32+s*15,31.4),n=10)+curve((32+s*15,31.4),(32+s*9,34.6),(32+s*4.6,28.6),n=10)) for s in(1,-1)];mo=poly(curve((26.4,45),(32,37.4),(37.6,45),n=10)+curve((37.6,45),(32,54.6),(26.4,45),n=10));nose=poly([(32,28),(34.4,38),(29.6,38)]);br=seg(curve((35,25),(41,18.4),(48.4,25),n=8),2)|seg(curve((29,25),(23,18.4),(15.6,25),n=8),2)
    c=cracks(a,f,[[(38,12),(36,17),(40,21)],[(17,20),(21,22)],[(45,46),(41,44)]],SG,232,.9)
    h=dome(f,11)+gf(nose.astype(float),.9*K)*2.6+gf(br.astype(float),.7*K)*2-gf((ey[0]|ey[1]|mo).astype(float),.4*K)*4-gf(c.astype(float),.25*K);g=noise(233,2,4)
    a.layer(f,h+g*.12,ramp(.6+g*.09,MASK),spec=.35,gain=1.1,amb=.42);
    for e in ey+[mo]:a.c[e]=rgb("0c0a24");a.e[e]=0
    a.glow(disc(23.4,29.6,1.8,1.5),["b030a0","ff70e0","ffc8f8","ffffff"],1.2,1.8,.8);a.glow(disc(40.6,29.6,1.8,1.5),["b030a0","ff70e0","ffc8f8","ffffff"],1.2,1.8,.8)
    for s in(1,-1):
        g=lambda x:32+s*(x-32);t=seg([(g(x),y) for x,y in curve((41.4,33),(43.6,42),(42,54),n=14)],np.linspace(1.7,2.5,14))|disc(g(42),55.6,2,2.4);a.glow(t,["2458d0","4c9cff","a8e4ff","ffffff"],1.1,1.2,.5)
    a.glow(disc(20.6,62,1.2,1.5),SG[1:],1,.8,.3)
    return a
def soul_tear():
    a=Art()
    T=curve((32,1.5),(35,16),(54,28),(53,42),n=22)+curve((53,42),(52,62),(32,62.5),n=16)+curve((32,62.5),(12,62),(11,42),n=16)+curve((11,42),(10,28),(29,16),(32,1.5),n=22)
    m=poly(T);n=noise(241,3.4,4);h=dome(m,17)
    a.layer(m,h,ramp(.34+.0*n+(yy-20)/110+n*.09,["0c1038","1c2c7c","3460c4","70a8f0","c0ecff"]),spec=1.0,shin=34,gain=.95,amb=.42)
    s=np.sin((np.hypot(xx-32,(yy-40)*1.0)*.62+np.arctan2(yy-40,xx-32)*2)+n*.7);w=np.clip(s,0,1)**2*np.clip(inside(m)/7,0,1);a.e+=(w*.18)[...,None]*rgb("90d8ff")
    # a face pressed against the inside
    f=disc(32,40,12.4,14.4);a.c[f]=a.c[f]*.6+ramp(np.clip(1.05-np.hypot((xx-32)/12.4,(yy-40)/14.4),0,1),["2a50b0","6ca4ec","b8e4ff","eefaff"])[f]*.55
    ey=[poly(curve((32+k*2.6,36.4),(32+k*6,31.4),(32+k*10,38),n=9)+curve((32+k*10,38),(32+k*6,41),(32+k*2.6,36.4),n=9)) for k in(1,-1)];mo=disc(32,48.6,3.2,4.8);d=gf((ey[0]|ey[1]|mo).astype(float),.35*K);a.c=a.c*(1-d[...,None]*.95)+rgb("0a0828")*d[...,None]*.95
    for k in(1,-1):
        a.glow(disc(32+k*6,37,1.2),["ff70e0","ffd0f8","ffffff"],1,1.4,.7);t=seg(curve((32+k*6.4,40.4),(32+k*8.4,47),(32+k*7,53),n=10),np.linspace(.9,1.7,10));a.c[t]=a.c[t]*.25+rgb("e8fbff")*.75
    hl=seg(curve((17,44),(14.8,33),(26,22),n=14),np.linspace(.6,2.2,14));a.c[hl]=a.c[hl]*.3+.7;a.c[disc(18.6,49.4,1.3)]=.97
    # silver cap and thorns holding it
    metal(a,poly([(32,.8),(35.6,9),(39.4,17.4),(32,14.4),(24.6,17.4),(28.4,9)]),IRON[1:]+["d8dae8"],1.8,spec=.9);gem(a,32,10.6,1.9,["601060","b428a0","ff70e0","ffc8f8","ffffff"])
    return a
def soul_wisp():
    a=Art()
    # hooded wraith of soulfire cupping its tears
    B=curve((32,2),(50,3),(51,24),n=14)+curve((51,24),(60,34),(54,46),n=10)+curve((54,46),(52,53),(57,60),n=8)+curve((57,60),(47,58),(44,52),n=8)+curve((44,52),(41,57),(43,63),n=8)+curve((43,63),(34,60),(32,54),n=8)+curve((32,54),(29,60),(21,62),n=8)+curve((21,62),(23,56),(19,52),n=8)+curve((19,52),(15,58),(6,59),n=8)+curve((6,59),(12,53),(10,46),n=8)+curve((10,46),(4,34),(13,24),n=10)+curve((13,24),(14,3),(32,2),n=14)
    m=poly(B);n=noise(251,2.6,4);fold=sum(gf(seg(curve((x0,20),(x1,38),(x2,60),n=14),1.7).astype(float),.8*K) for x0,x1,x2 in((18,12,10),(24,20,22),(40,44,42),(46,53,54),(31,33,34)))
    a.layer(m,dome(m,11)+fold*2+n*.16,ramp(.62-(yy-4)/95+n*.09+fold*.1,["141a48","2c4498","5084dc","94ccfa","e8faff"]),spec=.3,gain=1.05,amb=.42)
    lo=gf(((yy>50)&m).astype(float),2*K);a.e+=(lo*.2)[...,None]*rgb("60b8ff")*m[...,None]
    f=poly(curve((32,8.6),(45,10),(44,25),n=12)+curve((44,25),(41,36),(32,38),n=12)+curve((32,38),(23,36),(20,25),n=12)+curve((20,25),(19,10),(32,8.6),n=12));a.layer(f,-dome(f,6),ramp(.2+n*.08,["080618","14103a","241c5c"]),spec=0,shadow=0)
    for k in(1,-1):
        e=poly(curve((32+k*2.6,23.4),(32+k*6.4,17.4),(32+k*10,25),n=9)+curve((32+k*10,25),(32+k*6,26.4),(32+k*2.6,23.4),n=9));a.glow(e,["a02890","ff64dc","ffc0f6","ffffff"],1.5,2,.75)
        t=seg(curve((32+k*6.6,26.6),(32+k*8.6,32),(32+k*6.6,38.6),n=10),np.linspace(1,2,10));a.glow(t,["3c78e8","84ccff","e8fbff","ffffff"],.9,1.2,.45)
    metal(a,poly([(32,37.5),(35.4,41.6),(32,48),(28.6,41.6)]),IRON[1:]+["d8dae8"],1.6,spec=.9);gem(a,32,42,1.9,["601060","b428a0","ff70e0","ffc8f8","ffffff"])
    for k in(1,-1):
        c=seg(curve((32+k*3,41),(32+k*10,42),(32+k*14,34),n=14),1.5);metal(a,c,IRON[1:]+["d8dae8"],.8,spec=.8)
        a.glow(disc(32+k*7.6,51,1.5,2.2),["3c78e8","84ccff","e8fbff","ffffff"],1.2,1.2,.4)
    a.glow(disc(32,56.4,1.3,1.9),["3c78e8","84ccff","e8fbff","ffffff"],1.1,1.1,.4)
    return a
# ---------------- Withered Heart
def aorta(a,tubes,cols,seed):
    for i,(p,w) in enumerate(tubes):
        q=seg(p,w);g=noise(seed+i,.8,3);a.layer(q,dome(q,max(w)/2)+g*.18,ramp(.5+g*.15,cols),spec=.15,gain=1.15);(x,y),(u,v)=p[-1],p[-3];e=disc(x,y,w[-1]*.34);a.c[e]=rgb("0e0508")
WH=["140a10","2e1a22","54333c","825660","b48c8c"];VE=["10060a","2c1018","582430","8c4048","c07870"]
def heart_dead():
    a=Art()
    aorta(a,[(curve((36,20),(35,8),(46,3),n=14),np.linspace(9,6.4,14)),(curve((30,20),(27,10),(18,5),n=14),np.linspace(7.4,5,14)),(curve((44,22),(52,15),(58,15),n=12),np.linspace(6,3.8,12)),(curve((22,24),(13,18),(8,20),n=12),np.linspace(5.4,3.4,12))],WH,300)
    m=rough(poly(curve((28,15),(42,12),(53,20),n=14)+curve((53,20),(60,36),(44,51),n=16)+curve((44,51),(37,58),(31,63),n=10)+curve((31,63),(20,52),(12,40),n=14)+curve((12,40),(7,22),(28,15),n=16)),261,1.1,2.4)
    c=cracks(a,m,[[(38,15),(34,22),(39,28),(33,34),(37,41),(32,48),(33,56)],[(39,28),(47,27),(54,31)],[(33,34),(25,33),(19,37),(13,36)],[(37,41),(45,42),(49,46)],[(32,48),(26,49),(23,53)],[(25,33),(22,26),(16,23)],[(47,27),(48,21)]],WF,262,1.7,jit=.4)
    ve=np.zeros((N,N))
    for p in(curve((44,16),(48,32),(38,52),n=16),curve((22,18),(18,34),(29,56),n=16),curve((46,32),(54,36),(48,44),n=10),curve((19,31),(12,33),(16,44),n=10),curve((30,18),(27,28),(29,40),n=12)):ve+=gf(seg(p,np.linspace(2,.7,len(p))).astype(float),.35*K)
    g=noise(263,1.6,4);wr=np.sin(yy*.9+noise(264,3,2)*2.4)*.22
    a.layer(m,dome(m,13)+ve*1.5-gf(c.astype(float),.3*K)*2+g*.24+wr,ramp(.42+g*.13+ve*.12,WH),spec=.16,gain=1.2);a.glow(c,WF,.85,1.9,.7)
    return a
def heart_ribs():
    a=Art()
    for x,y,h,w,s in((32,46,34,24,9),):flame(a,x,y,h,w,WF,s)
    m=rough(poly(curve((32,23),(27,15),(20,18),n=8)+curve((20,18),(14,26),(22,38),n=10)+curve((22,38),(28,45),(32,51),n=8)+curve((32,51),(36,45),(42,38),n=8)+curve((42,38),(50,26),(44,18),n=10)+curve((44,18),(37,15),(32,23),n=8)),271,.9,2.2);c=cracks(a,m,[[(32,24),(30,30),(34,35),(31,41),(33,48)],[(34,35),(40,33),(44,27)],[(30,30),(24,29),(20,24)],[(31,41),(26,39)]],WF,272,1.5)
    stone(a,m,273,["160a10","341c26","5c343e","8c5a60","bc9494"],dome(m,10)-gf(c.astype(float),.3*K)*1.8,rock=.5,gain=1.2);a.glow(c,WF,.8,2.2,.8)
    BN=["2e2a1e","645a42","a0906a","d4c498","fbf2d0"]
    def bone(p,w):
        q=seg(p,w);g=noise(int(p[0][1]*7),.8,3);a.layer(q,dome(q,max(w)/2)+g*.1,ramp(.58+g*.12,BN),spec=.2,shadow=.75,gain=1.15,edge=.5)
    for k in(1,-1):
        g=lambda x:32+k*(x-32)
        for y0,xo,y1,x1,y2 in((13,57,14,53,30),(21.5,62,24,54,41),(30.5,62,34,50,51),(40,56,44,43,58)):bone([(g(x),y) for x,y in curve((33,y0),(xo-4,y0-3),(xo,y1),(x1,y2),(x1-7,y2+4.4),n=24)],np.linspace(3.6,1.5,24))
    for y in(5,11.2,17.4,23.6,29.8,36,42.2):
        q=poly([(29,y-2.2),(35,y-2.2),(36.6,y),(35,y+2.4),(29,y+2.4),(27.4,y)]) if y<12 or y>40 else None
        if q is not None:a.layer(q,dome(q,1.8),ramp(.6+noise(int(y),.8,2)*.1,BN),shadow=.6,edge=.5,gain=1.1)
    return a
def heart_thorn():
    a=Art();GR=["0c0c10","23232a","46444c","74717a","aaa6ae"]
    aorta(a,[(curve((36,20),(35,8),(45,2.5),n=14),np.linspace(9,6.6,14)),(curve((29,20),(25,10),(17,6),n=14),np.linspace(7.4,5,14))],GR,320)
    m=rough(poly(curve((28,14),(43,11),(54,20),n=14)+curve((54,20),(60,36),(44,51),n=16)+curve((44,51),(37,58),(31,63),n=10)+curve((31,63),(20,52),(11,40),n=14)+curve((11,40),(6,22),(28,14),n=16)),321,1.1,2.4)
    c=cracks(a,m,[[(30,18),(34,26),(29,33),(36,40),(32,49),(33,57)],[(34,26),(44,24),(50,19)],[(36,40),(46,40),(52,34)],[(29,33),(20,31),(14,25)]],WF,322,2.4,jit=.5)
    g=noise(323,1.6,4);wr=np.sin(yy*.8+noise(324,3,2)*2.6)*.25;a.layer(m,dome(m,13)-gf(c.astype(float),.35*K)*2.4+g*.26+wr,ramp(.45+g*.15,GR),spec=.14,gain=1.2);a.glow(c,WF,1.1,2.4,.85)
    VN=["120c0a","30201a","5a3c2c","8c6448","c09a74"]
    vs=[curve((6,29),(24,36),(40,20),(59,28),n=28),curve((9,44),(28,32),(38,54),(57,40),n=28),curve((17,56),(28,48),(38,56),(48,50),n=20)]
    for i,p in enumerate(vs):
        horn(a,1,p,np.concatenate([np.linspace(1.4,3.6,len(p)//2),np.linspace(3.6,1.4,len(p)-len(p)//2)]),VN)
        for q in range(3,len(p)-2,4):
            (x,y),(u,v)=p[q],p[q+1];an=math.degrees(math.atan2(v-y,u-x))+(-90 if q%8==3 else 90);s=poly([P(x,y,1.5,an-90),P(x,y,5.2,an+14),P(x,y,1.5,an+90)]);a.layer(s,dome(s,1),ramp(np.full((N,N),.72),VN),shadow=.45,spec=.3)
    return a
G=[("Ruinous Ember","ember",[("Burning coal",ember_coal),("Clawed ember",ember_claw),("Ember shards",ember_shards)]),
   ("Weeping Soul","soul",[("Weeping mask",soul_mask),("Trapped tear",soul_tear),("Mourning wraith",soul_wisp)]),
   ("Withered Heart","wheart",[("Dead heart",heart_dead),("Ribcage",heart_ribs),("Thorn-bound heart",heart_thorn)])]
if __name__=="__main__":
    rows=[]
    for label,n,items in G:
        r=[]
        for i,(t,f) in enumerate(items):x=f().im();x.save(O+f"{n}_{'ABC'[i]}.png");r.append((t,x))
        rows.append((label,r))
    sheet(rows,"under.png")
