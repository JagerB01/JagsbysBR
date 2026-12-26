import warnings;warnings.filterwarnings("ignore")
from eng import *
from sig import horn,roots,leaf
from crest2 import flame,spill,P,NETH
from under import cracks,aorta
AMB=["4a1c04","a04c08","f0981c","ffd868","fffbe0"];LAP=["0a1238","182c78","2c54c0","5c90ec","b8dcff"];BLK=["0c0a10","1e1a26","38323f","5a5262","8a8294"]
SST=["4a3018","7c5630","b08850","d8b67c","f6e2b4"];LIN=["4c3822","84683f","b89c6c","dcc698","f8ecd0"]
OLDG=["2c1a08","64401a","a8762a","dcae4c","fbe6a0"]
def legs(a,cols,seed,sc=1,cy=0):
    for s in(1,-1):
        g=lambda x:32+s*(x-32)*sc
        for p in([(43,27),(54,24),(55,15),(50,11)],[(46,38),(57,36),(60,43),(61,50)],[(43,48),(53,49),(53,57),(48,62)]):
            q=[(g(x),y+cy) for x,y in curve(*p,n=16)];horn(a,1,q,np.linspace(4.6,1.3,16),cols)
def beetle(a,shell,trim,legc,seed,glowc,wing=None):
    legs(a,legc,seed)
    b=poly(curve((32,24),(49,23),(49,42),n=14)+curve((49,42),(46,58),(32,61),n=14)+curve((32,61),(18,58),(15,42),n=14)+curve((15,42),(15,23),(32,24),n=14));v=seg([(32,30),(32,61)],1.1)
    gr=np.zeros((N,N),bool)
    for k in(1,-1):
        for o in(4.4,8.6,12.4):gr|=seg(curve((32+k*(o*.75),31),(32+k*(o+2.2),44),(32+k*o*.55,58),n=14),.7)
    g=noise(seed,1.4,4);a.layer(b,dome(b,11)-gf((v|gr).astype(float),.25*K)*1.5+g*.08,ramp(.5+g*.09,shell),spec=.7,shin=16,metal=True,gain=1.1)
    p=poly(curve((16,32),(14,18),(32,16),n=12)+curve((32,16),(50,18),(48,32),n=12)+curve((48,32),(32,37),(16,32),n=12));metal(a,p,trim,5,seed=seed+1)
    h=poly([(22,19),(19,11),(24,12.5),(27,7),(30,10.5),(32,6.5),(34,10.5),(37,7),(40,12.5),(45,11),(42,19),(32,22)]);metal(a,h,trim,3,seed=seed+2)
    for k in(1,-1):a.glow(disc(32+k*6.4,15.6,1.6),glowc[1:],1.1,1.5,.7)
    return b
def scarab_gold():
    a=Art()
    b=beetle(a,LAP,OLDG,OLDG,400,["701c90","b03ce0","e88cff","ffe8ff"])
    # gold banding and an open eye on the shell
    for y in(41,51):metal(a,seg(curve((14,y-2),(32,y+4),(50,y-2),n=16),1.8)&b,OLDG,.8)
    gem(a,32,26.6,4.4,AMB,OLDG,3.6)
    e=poly(curve((24,46.6),(32,39.6),(40,46.6),n=10)+curve((40,46.6),(32,53),(24,46.6),n=10));metal(a,binary_dilation(e,iterations=9),OLDG,1);a.c[e]=rgb("140820");a.e[e]=0;a.glow(disc(32,46.6,2.9),["701c90","c04cf0","f4b0ff","ffffff"],2,2,.7);a.c[disc(32,46.6,1,2.2)]=rgb("180420")
    return a
def scarab_wrapped():
    a=Art();b=beetle(a,BLK,BLK,BLK,410,AMB)
    c=cracks(a,b,[[(32,38),(26,42),(28,48),(22,52)],[(32,44),(39,46),(38,52),(43,55)],[(20,34),(24,38),(32,38)],[(44,35),(39,40),(32,44)],[(28,48),(32,54),(31,60)]],AMB,411,1.6);a.glow(c,AMB,.75,1.8,.75)
    m=a.a>.5
    for i,p in enumerate(([(13,37),(30,30),(52,43)],[(14,47),(34,54),(51,42)],[(18,23),(34,30),(49,21)],[(24,60),(36,54),(47,53)])):
        q=curve(*p,n=20);s=seg(q,4.4)&binary_dilation(m,iterations=6);n=noise(420+i,.45,2);st=np.sin((xx*.5+yy)*3.4)*.05;a.layer(s,dome(s,1.4)+n*.1,ramp(.6+n*.11+st,LIN),spec=.05,edge=.6,shadow=.75,gain=1.15)
    for p in(curve((51,43),(56,46),(55,52),n=10),curve((14,47),(9,51),(11,57),n=10)):s=seg(p,np.linspace(3.6,1.6,10));n=noise(430,.5,2);a.layer(s,dome(s,1.2),ramp(.55+n*.12,LIN),spec=.05,edge=.6,shadow=.5)
    for k in(1,-1):a.glow(disc(32+k*6.4,15.6,1.8),AMB[1:],1.1,1.8,.8)
    return a
def scarab_disc():
    a=Art();m=rough(disc(32,32,29.4),440,1.3,2.6);n=noise(441,1.4,4);h=np.minimum(inside(m),4)*1.0
    gl=np.zeros((N,N),bool);r=np.random.default_rng(6)
    for i in range(14):
        t=i*360/14+6;x,y=P(32,32,24.4,t);f=lambda u,v:(x+math.cos(math.radians(t))*u-math.sin(math.radians(t))*v,y+math.sin(math.radians(t))*u+math.cos(math.radians(t))*v)
        for s in([[(-2,-1.4),(-2,1.4)],[(0,-1.4),(2,0),(0,1.4)]],[[(-2,0),(2,0)],[(1,-1.5),(1,1.5)]],[[(-2,-1.5),(0,0),(-2,1.5)],[(0,0),(2,0)]],[[(-1.6,-1.3),(1.6,-1.3),(1.6,1.3),(-1.6,1.3)]])[i%4]:gl|=seg([f(*q) for q in s],.8)
    ring=(np.abs(np.hypot(xx-32,yy-32)-20.4)<.55);stone(a,m,442,SST,h-gf((gl|ring).astype(float),.2*K)*1.5,rock=.45,gain=1.15)
    a.glow(gl&m,AMB[1:],.5,.9,.4)
    pit=disc(32,32,18.6);a.layer(pit,-dome(pit,6)*.6,ramp(.22+n*.08,["2a1808","5a3a1c","8c6434","b88c50"]),spec=.02,shadow=0)
    from scipy.ndimage import zoom
    s=Art();b=beetle(s,OLDG,OLDG,OLDG,450,["701c90","b03ce0","e88cff","ffe8ff"]);gem(s,32,26.6,4.4,["240a3c","5a1c9c","9c4cec","dcaaff","ffffff"],OLDG,3.6)
    z=.56;S=int(N*z)//2*2;res=lambda q:np.asarray(Image.fromarray(q.astype(np.float32)).resize((S,S),Image.BOX));o=(N-S)//2;al=np.zeros((N,N));al[o:o+S,o:o+S]=res(s.a);cc=np.zeros((N,N,3))
    for k in range(3):cc[o:o+S,o:o+S,k]=res(np.clip((s.c+s.e)[...,k],0,1)*s.a)
    q=al>.5;sh=gf(np.roll(q.astype(float),(7,6),(0,1)),6);a.c*=(1-.65*sh)[...,None];a.c[q]=(cc/np.maximum(al,1e-3)[...,None])[q]
    gm=np.zeros((N,N));gm[o:o+S,o:o+S]=res(s.gm);x0=disc(32,32-5.4*z,5*z,4.4*z);gm[x0]=.9;a.gm=np.where(q,gm,a.gm);a.pe+=(gf(x0.astype(float),1.6*K)*.8)[...,None]*rgb("9c4cec")
    ck=cracks(a,m&~q,[[(52,10),(47,17),(49,23)],[(8,44),(16,43),(19,49)]],AMB,451,1);a.c[ck]*=.35
    return a
RT=["150d08","34200f","5e3e1e","8e6636","c09a5c"];SK=["2a241a","5e5038","9c8a64","d0c094","faf2d4"]
def thorns(a,p,cols,step=4,L_=4,w=1.3,off=0):
    for q in range(3,len(p)-2,step):
        (x,y),(u,v)=p[q],p[q+1];an=math.degrees(math.atan2(v-y,u-x))+(-90 if (q//step+off)%2 else 90);s=poly([P(x,y,w,an-90),P(x,y,L_,an+16),P(x,y,w,an+90)]);a.layer(s,dome(s,1),ramp(np.full((N,N),.75),cols),shadow=.45,spec=.3)
def root_knot():
    a=Art()
    core=disc(32,33,11);n=noise(460,2,3);a.layer(disc(32,33,19),np.zeros((N,N)),ramp(np.zeros((N,N)),["060a04","060a04"]),spec=0);a.glow(core,["0e4418","2c9430","7cdc50","dcffa0","ffffff"],8,5,.9)
    T=[(curve((4,56),(16,58),(14,36),(26,18),(47,16),n=34),(2,7.5,5)),(curve((60,52),(50,60),(50,38),(40,16),(20,13),n=34),(2,7.5,4)),(curve((10,8),(8,22),(24,44),(44,50),(54,38),n=34),(2,7,4)),(curve((56,6),(60,22),(44,46),(20,52),(9,38),n=34),(2,7,4)),(curve((30,63),(28,50),(12,46),(10,28),(24,16),n=34),(4,6.4,3)),(curve((38,62),(42,52),(56,44),(54,26),(38,14),n=34),(3,6.4,3)),(curve((16,30),(30,38),(36,28),(52,34),n=26),(4,5,3.4))]
    for i,(p,(w0,w1,w2)) in enumerate(T):
        k=len(p)//2;w=np.concatenate([np.linspace(w0,w1,k),np.linspace(w1,w2,len(p)-k)]);roots(a,[(p,w)],RT,470+i*3);thorns(a,p,["1c1208","6a4c26","c8a868"],7,5.4,1.5,i)
    for x,y,an in((47,16,-40),(19,13,-140),(54,38,30),(9,38,170),(44,52,70)):leaf(a,x,y,an,7,2.5)
    a.e+=(gf(core.astype(float),4*K)*.16)[...,None]*rgb("7cdc50");a.pe+=(gf(core.astype(float),4*K)*.16)[...,None]*rgb("7cdc50")
    return a
def root_hand():
    a=Art()
    orb=disc(32,22,11)
    B=[(curve((21,60),(24,50),(27,46),n=12),np.linspace(4,6,12)),(curve((43,61),(40,52),(37,46),n=12),np.linspace(3.4,6,12)),(curve((32,63),(33,54),(32,46),n=12),np.linspace(5,8,12)),(curve((12,56),(20,54),(28,47),n=12),np.linspace(2,5,12)),(curve((53,57),(45,55),(36,47),n=12),np.linspace(2,5,12))]
    roots(a,B,RT,500)
    back=[(curve((27,46),(12,40),(12,18),(21,6),n=26),np.linspace(6.4,1.4,26)),(curve((37,46),(52,40),(52,18),(43,6),n=26),np.linspace(6.4,1.4,26))]
    roots(a,back,RT,510)
    sk=disc(32,22.6,11,10.4)|poly([(25.4,28),(38.6,28),(37.4,38),(26.6,38)]);n=noise(520,1.6,3)
    ey=[disc(32+s*4.7,24.4,3.2,3) for s in(1,-1)];no=poly([(32,27.6),(33.9,31.4),(30.1,31.4)]);te=np.zeros((N,N),bool)
    for x in(28.6,30.8,33.1,35.3):te|=seg([(x,33.6),(x,38)],.55)
    a.layer(sk,dome(sk,8)-gf((ey[0]|ey[1]|no).astype(float),.35*K)*3-gf(te.astype(float),.2*K)*1.3+n*.14,ramp(.6+n*.1,SK),spec=.18,gain=1.12,shadow=.7)
    for e in ey+[no]:a.c[e]=rgb("0c1006")
    for s in(1,-1):a.glow(disc(32+s*4.7,24.8,1.7),["2c9430","84e454","e0ffb0","ffffff"],1.4,1.9,.85)
    front=[(curve((25,47),(14,34),(18,26),(28,28.8),n=22),np.linspace(5.6,1.2,22)),(curve((39,47),(50,36),(48,30),(37,33),n=22),np.linspace(5.6,1.2,22)),(curve((29,47),(18,16),(28,12),(37,16),n=26),np.linspace(5.4,1.2,26)),(curve((33,48),(30,42),(33,40),(38,39.4),n=14),np.linspace(5,1.4,14))]
    roots(a,front,RT,530)
    for i,(p,w) in enumerate(front[:3]+back):thorns(a,p,["1c1208","6a4c26","c8a868"],8,4.6,1.2,i)
    for x,y,an in((21,6,-110),(43,6,-70),(13,28,160),(51,30,10),(24,51,190)):leaf(a,x,y,an,6.4,2.3)
    return a
def root_idol():
    a=Art()
    m=rough(poly([(20,60),(19,42),(15,38),(16,14)]+curve((16,14),(20,4),(32,4),n=8)+curve((32,4),(44,4),(48,14),n=8)+[(49,38),(45,42),(44,60)]),540,.9,2.4)
    ad=lambda q,s,k:gf(q.astype(float),s*K)*k;h=np.minimum(inside(m),6)*1.1
    br=poly([(18,16),(46,16),(45,21),(34,23),(30,23),(19,21)]);no=poly([(30,20),(34,20),(36,33),(28,33)]);ey=[poly([(32+s*4,23.6),(32+s*13,22),(32+s*12,28),(32+s*5,28.6)]) for s in(1,-1)];mo=poly([(22,37.6),(42,37.6),(40,44.6),(24,44.6)]);fr=seg([(21,11),(43,11)],1)|seg([(26,6.5),(26,11)],1)|seg([(32,6),(32,11)],1)|seg([(38,6.5),(38,11)],1)|seg([(24,50),(40,50)],1)|seg([(26,54),(38,54)],1)
    c=cracks(a,m,[[(44,8),(39,14),(43,19)],[(22,52),(27,56),(25,60)]],THORN,541,1.2)
    stone(a,m,542,["161c14","30392c","545e4a","808a70","b2ba9c"],h+ad(br,.6,2.4)+ad(no,.7,3)-ad(ey[0]|ey[1]|mo,.35,3.6)-ad(fr,.22,1.5)-ad(c,.25,1),rock=.5,gain=1.18)
    for e in ey:a.glow(e,["165a20","3cb03c","a0f068","f0ffd0"],1.7,2,.8)
    a.c[mo]=rgb("0c1208")
    for x in(25,28.8,32.6,36.4):q=poly([(x,37.8),(x+2.8,37.8),(x+2.6,41),(x+.3,41)]);a.layer(q,dome(q,1),ramp(np.full((N,N),.6),["30392c","808a70","c8d0b0"]),shadow=.2)
    T=[(curve((8,62),(4,40),(24,34),(56,26),n=30),(4,7,2)),(curve((56,62),(60,44),(40,46),(9,22),n=30),(4,7,2)),(curve((28,63),(8,56),(40,52),(54,40),(50,14),n=34),(5,6,1.6)),(curve((12,30),(14,12),(34,15),(51,5),n=26),(3,5,1.4))]
    for i,(p,(w0,w1,w2)) in enumerate(T):
        k=len(p)//2;roots(a,[(p,np.concatenate([np.linspace(w0,w1,k),np.linspace(w1,w2,len(p)-k)]))],RT,560+i*3);thorns(a,p,["1c1208","6a4c26","c8a868"],7,5,1.4,i)
    for x,y,an in((55,26,-30),(9,22,-150),(50,14,-80),(51,5,-20),(22,35,-110),(41,52,60)):leaf(a,x,y,an,7,2.5)
    return a
WAX=["2c0408","640c12","a41c20","d8443a","ff9a80"];PAR=["5a3a1a","96703c","c8a468","ead0a0","fcf0d4"];STL=["1c2028","444c5a","788494","b0bcc8","f2f8fc"]
def skull(a,cx,cy,s,cols,shadow=.5):
    X=lambda x,y:(cx+x*s,cy+y*s);m=disc(cx,cy-1.2*s,6*s,5.4*s)|poly([X(-3.6,2),X(3.6,2),X(3.1,7.4),X(-3.1,7.4)]);ey=disc(*X(-2.5,-.4),1.7*s)|disc(*X(2.5,-.4),1.7*s)|poly([X(0,1.4),X(1,3.4),X(-1,3.4)]);t=np.zeros((N,N),bool)
    for x in(-1.4,0,1.4):t|=seg([X(x,5),X(x,7.4)],.45*s)
    a.layer(m,dome(m,4*s)-gf((ey|t).astype(float),.2*K)*1.6,ramp(np.full((N,N),.62),cols),spec=.4,shadow=shadow,gain=1.15,edge=.5);a.c[ey]*=.22
def oath_scroll():
    a=Art()
    # cutlass behind
    b=seg(curve((9,56),(28,42),(58,4),n=26),np.linspace(5.4,2.4,26));metal(a,b,STL,1.6,spec=1,seed=600)
    m=rough(poly([(15,9),(48,5),(52,20),(49,34),(53,50),(20,57),(16,40),(18,25)]),601,1.3,2);n=noise(602,2,4);d=inside(m)
    a.layer(m,np.sin(yy*.16+xx*.05)*1.6+n*.1,ramp(.72+n*.10-np.exp(-d/2.2)*.5,PAR),spec=.05,gain=1.05,edge=.5,shadow=.8);r=np.random.default_rng(3)
    ink=np.zeros((N,N),bool);sl=-.10
    for i,y in enumerate((17,21,25,29,33,37)):
        x=22.5
        while x<(44 if i<5 else 33):
            l=r.uniform(1.6,5);ink|=seg([(x,y+(x-22)*sl+r.uniform(-.3,.3)),(x+l,y+(x+l-22)*sl+r.uniform(-.3,.3))],.8);x+=l+1.3
    ink|=seg(curve((22.5,45),(25,39),(27,48),(29,41),(32,46),(37,41.6),n=30),.8);a.c[ink&m]=a.c[ink&m]*.25+rgb("2a140a")*.7
    skull(a,32.6,12,.62,["2a140a","4a2814","6a4020"],0)
    w=rough(disc(42.6,46.6,9),610,1.6,1.6);metal(a,w,WAX,2.4,seed=611,spec=.7);pit=disc(42.6,46.6,6.4);a.layer(pit,-dome(pit,1.4),ramp(np.full((N,N),.42),WAX),spec=.3,shadow=0);skull(a,42.6,46,.74,WAX,.4)
    for x in(39.6,45.6):s=seg([(x,54),(x+(x-42.6)*.6,62.4)],3.2);n2=noise(612,.6,2);a.layer(s&~w,dome(s,1),ramp(.45+n2*.1,WAX),shadow=.4,edge=.5)
    a.gm[w]=.8;a.pe+=(gf(w.astype(float),1.8*K)*.40)[...,None]*rgb("ff4028")
    # hilt over the lower corner
    metal(a,seg(curve((3.5,62),(8,58),(12,54),n=8),4.4),["1c0e08","4a2a16","7c4c28","a87444"],1.6);metal(a,seg(curve((14,60),(20,49),(8,48.6),(5.4,58),n=18),2.4),OLDG,1);gem(a,4.4,61,2,WAX,None)
    return a
def oath_doubloon():
    a=Art();n=noise(620,1.4,4)
    # chain
    for i,(x,y) in enumerate(((32,5),(40,3.4),(48,4.8),(54.6,9),(58.4,15.4),(59.4,22.6),(24,3.4),(16,4.8),(9.4,9))):
        o=disc(x,y,3.5,2.7) if i%2 else disc(x,y,3,3.2);q=o&~disc(x,y,1.7,1.1);metal(a,q,STL,.9,spec=.9,shadow=.5)
    m=rough(disc(32,36,26),621,.7,2);metal(a,m,OLDG,2.8,seed=622,wear=.13);i=disc(32,36,21);nk=noise(623,2,4);a.layer(i,-np.minimum(inside(i),1.2)*1.4+nk*.05,ramp(.42+nk*.12,OLDG),spec=.4,shadow=0,metal=True)
    for t in range(0,360,20):x,y=P(32,36,23.4,t);d=disc(x,y,.95);a.layer(d,dome(d,.9),ramp(np.full((N,N),.7),OLDG),spec=.7,shadow=.4)
    for s in(1,-1):
        g=lambda x:32+s*(x-32);b=seg([(g(x),y) for x,y in curve((17,52),(33,42),(47,22),n=20)],np.linspace(3.4,1.8,20));metal(a,b,STL,1.2,spec=1);metal(a,seg([(g(17),47),(g(22),53)],1.8),OLDG,.8);metal(a,seg([(g(15.6),53.4),(g(18.6),50.6)],2.8),["1c0e08","4a2a16","7c4c28","a87444"],1.2)
    skull(a,32,33.5,1.5,["2c1a08","6c4a20","b88c40","ecca78","fff4c8"],.8)
    for k in(1,-1):a.glow(disc(32+k*3.75,33,1.25),["9c1408","f04018","ffb060","fff0d0"],.9,1.4,.7)
    hb=poly(curve((21,27),(32,17),(43,27),n=12)+[(42,28.6),(32,24.6),(22,28.6)]);a.layer(hb,dome(hb,2),ramp(.4+n*.1,WAX),spec=.2,shadow=.6,edge=.5)
    ck=cracks(a,m,[[(56,46),(49,45),(46,50),(41,49)]],OLDG,624,1.3);a.c[ck]*=.25
    return a
def oath_compass():
    a=Art();WD=["1a0e08","3e2414","6c4224","9c683c","c89860"]
    # hook wrapped in the oath ribbon
    metal(a,seg(curve((32,33),(31,24),(47,26),(52,10),(34,-4),(14,2),(12,17),n=44),np.concatenate([np.full(24,6.4),np.linspace(6.4,1.2,20)])),STL,3,seed=640,spec=1.0)
    c=poly([(22,34),(42,34),(46,58),(41,62.4),(23,62.4),(18,58)]);n=noise(641,1,3);g=np.sin(xx*1.7+n*1.2)*.09;a.layer(c,dome(c,9)+g,ramp(.46+n*.1+g,WD),spec=.2,gain=1.15,shadow=.7)
    for y,l,r in((35.6,21,43),(57.8,17.6,46.4)):metal(a,seg(curve((l,y),(32,y+2.6),(r,y),n=12),4),OLDG,1.5)
    for x in(22,32,42):metal(a,disc(x,36.4 if x!=32 else 37,.9),STL,.8)
    rb=poly(curve((12,42),(32,50),(52,41),n=14)+[(54.6,51)]+curve((52,50.6),(32,58.6),(12,51),n=14)+[(9.4,47)]);a.layer(rb,dome(rb,2)+np.sin(xx*.5)*.4,ramp(.68+n*.08,PAR),spec=.05,edge=.55,shadow=.7);ink=np.zeros((N,N),bool)
    for x0,x1 in((15.6,19),(20.4,22.6),(41.6,44),(45.4,49.4)):
        for dy in(-1.6,1.4):yv=lambda x:46.6+4*(1-((x-32)/20)**2)+dy;ink|=seg([(x0,yv(x0)),(x1,yv(x1))],.75)
    a.c[ink]=a.c[ink]*.3+rgb("2a140a")*.6
    w=rough(disc(32,50.6,7.6),650,1.2,1.5);metal(a,w,WAX,2.2,spec=.7);skull(a,32,50,.8,WAX,.4)
    a.glow(disc(12.2,18,1.1,1.7),["8c0c0c","d82820","ff8c70"],1,.8,.3)
    return a
G=[("Cursed Scarab","scarab",[("Pharaoh's eye",scarab_gold),("Mummified beetle",scarab_wrapped),("Buried seal",scarab_disc)]),
   ("Strangling Root","root",[("Living knot",root_knot),("Root grip",root_hand),("Overgrown idol",root_idol)]),
   ("Captain's Oath","oath",[("Signed in blood",oath_scroll),("Cursed doubloon",oath_doubloon),("Sworn hook",oath_compass)])]
if __name__=="__main__":
    rows=[]
    for label,n,items in G:
        r=[]
        for i,(t,f) in enumerate(items):x=f().im();x.save(O+f"{n}_{'ABC'[i]}.png");r.append((t,x))
        rows.append((label,r))
    sheet(rows,"last3.png")
