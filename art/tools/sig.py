from eng import *
def roots(a,paths,cols=("20140a","3f2a14","6a4a24","93703c","b89a60"),seed=1):
    for i,(p,w) in enumerate(paths):
        m=seg(p,w);g=noise(seed+i,.6,2);a.layer(m,dome(m,max(max(w)/2,.6))+g*.08,ramp(.5+g*.14,cols),spec=.08,edge=.45,shadow=.5,gain=1.15)
def leaf(a,x,y,ang,l,w,cols=THORN):
    c,s=math.cos(math.radians(ang)),math.sin(math.radians(ang));P=lambda t,k:(x+c*l*t-s*w*k,y+s*l*t+c*w*k)
    m=poly(curve(P(0,0),P(.4,-1),P(1,0))+curve(P(1,0),P(.4,1),P(0,0)));a.layer(m,dome(m,1.5),ramp(.55+noise(int(x*7+y),.8,2)*.08,cols),spec=.25,shadow=.5)
    v=seg([P(.05,0),P(.9,0)],.35)&m;a.c[v]=a.c[v]*.6+rgb(cols[4])*.3
def scarab():
    a=Art()
    # crystal wings
    for s in(1,-1):
        g=lambda x:32+s*(x-32)
        for i,(tx,ty,w) in enumerate(((61,34,5.4),(62,25,6),(58,14.5,6.4),(50,7,6))):crystal(a,(g(36),33-i*1.6),(g(tx),ty),w,MAD,30+i)
    # thorn root legs
    L_=[]
    for s in(1,-1):
        g=lambda x:32+s*(x-32)
        L_+=[([(g(x),y) for x,y in curve((38,38),(50,36),(51,46),(56,48),n=14)],np.linspace(3.6,1,14)),([(g(x),y) for x,y in curve((38,45),(48,46),(47,55),(51,59.5),n=14)],np.linspace(3.6,1,14)),([(g(x),y) for x,y in curve((35,51),(40,55),(38,60),(41,63),n=14)],np.linspace(3,.9,14))]
    roots(a,L_,seed=3)
    for s in(1,-1):
        for x,y,an in((49,38,-60),(48,47,-50),(45,42,70)):leaf(a,32+s*(x-32),y,an if s>0 else 180-an,4.6,1.6)
    # body
    b=poly(curve((32,21),(47,22),(46,40),(43,53),(32,60))+curve((32,60),(21,53),(18,40),(17,22),(32,21)))
    h=dome(b,9);v=seg([(32,31),(32,60)],1);gro=seg(curve((36,32),(41,42),(36.5,56)),.7)|seg(curve((28,32),(23,42),(27.5,56)),.7)|seg(curve((40,32.5),(45,42),(40,52)),.6)|seg(curve((24,32.5),(19,42),(24,52)),.6)
    h=h-gf((v|gro).astype(float),.25*K)*1.5;metal(a,b,GOLD,h=h,seed=12,wear=.10)
    p=poly(curve((20,31),(19,20),(32,17),(45,20),(44,31))+curve((44,31),(32,35),(20,31)));metal(a,p,GOLD,5,seed=9)
    hd=poly([(25,20),(23,14.5),(27,15.5),(29,11.5),(32,14),(35,11.5),(37,15.5),(41,14.5),(39,20),(32,22.5)]);metal(a,hd,BRONZE,3)
    gem(a,32,25.6,4.2,SAND,BRONZE,3.6)
    gem(a,27.5,17.6,1.3,MAD);gem(a,36.5,17.6,1.3,MAD)
    # sun disc held overhead
    metal(a,disc(32,7,5.6),GOLD,1.6);gem(a,32,7,3.6,["5c1c04","b84c0c","f08a24","ffc45c","fff0c0"])
    return a
def heart():
    a=Art()
    for (b,t,w) in(((40,22),(58,4),7),((42,28),(62,17),6.4),((37,18),(48,1.5),5.6),((43,36),(61,31),5.6)):crystal(a,b,t,w,MAD,int(w*9))
    H=curve((32,20),(27,8),(12,8),(7,19),n=20)+curve((7,19),(4,34),(20,48),(33,60),n=20)+curve((33,60),(48,48),(60,36),(56,20),n=20)+curve((56,20),(52,9),(37,8),(32,20),n=20)
    m=rough(poly(H),61,.8,3);g=noise(62,2.4,4);h=dome(m,14)+g*.35
    right=(xx+noise(8,3,2)*1.0>33+(yy-34)*.12)&(yy<44+noise(9,3,2)-(xx-33)*.25)
    low=~right&(yy+noise(10,3,2)*1.1>32-(xx-20)*.0)
    col=ramp(.5+g*.13,["5a3414","946030","c8955a","e8c490","fbe8c4"])
    col[low]=ramp(.48+g*.15,["122a10","265020","44782e","70a446","a8d070"])[low]
    a.layer(m,h,col,spec=.18,gain=1.15,amb=.36)
    # linen wraps on the dust part
    for p in([(9,14),(20,20),(33,19)],[(6,22),(18,27),(32,26)],[(13,9),(22,14),(30,13)],[(21,8),(16,19),(10,30)]):
        s=seg(curve(*p),3.8)&m&~right&~low;f=noise(int(p[0][0]*3),.5,2);a.layer(s,dome(s,1.2)+f*.08,ramp(.62+f*.12,["6a4a28","a8845a","d8bc8c","f0dcb4","fff6dc"]),spec=.05,edge=.5,shadow=.5)
    # facets on the crystal part
    fr=right&m;r=np.random.default_rng(3);P=np.array([(r.uniform(32,60),r.uniform(6,46)) for _ in range(20)]);D=np.stack([np.hypot(xx-p[0],yy-p[1]) for p in P]);o=np.argsort(D,0)[:2];near=o[0];gap=np.take_along_axis(D,o[1:2],0)[0]-np.take_along_axis(D,o[:1],0)[0]
    c=ramp(r.uniform(.18,.85,20)[near]+g*.03+(56-xx-yy*.6)*.006,MAD);dm=np.clip(inside(m)/9,0,1);a.c[fr]=(c*(.45+.6*dm[...,None]))[fr];e=fr&(gap<.7);a.c[e]=a.c[e]*.5+rgb(MAD[4])*.5
    # roots gripping it
    roots(a,[(curve((10,38),(18,36),(26,42),(37,38),n=16),np.linspace(1.4,4,16)),(curve((13,45),(24,44),(30,52),(44,43),(50,40),n=18),np.linspace(4,1,18)),(curve((37,38),(42,34),(46,36),(51,31),n=12),np.linspace(4,.8,12)),(curve((24,56),(27,48),(24,42),(27,33),n=14),np.linspace(4.2,1,14)),(curve((33,62),(30,57),(24,55),(17,50),n=12),np.linspace(4,1.4,12))],seed=70)
    for x,y,t in((41,33.5,-70),(17,43,-110),(27,37,-160),(45,44.5,60),(20,53,100)):
        q=poly([(x-1,y),(x+1,y),(x+3*math.cos(math.radians(t)),y+3.4*math.sin(math.radians(t)))]);a.layer(q,dome(q,.8),ramp(np.full((N,N),.7),["20140a","6a4a24","b89a60"]),shadow=.3)
    for x,y,an in((14,40,150),(30,50,40),(48,41,-20),(26,35,-120)):leaf(a,x,y,an,5.6,2)
    # gold rivets and band holding the three together
    metal(a,seg(curve((33,19),(35,28),(33,34)),2.2)&m,GOLD,1);metal(a,disc(32,36,4.6),GOLD,1.6);gem(a,32,36,2.8,["3c0a5c","7a22b4","b45cf0","e0acff","fff"+"0ff"])
    return a
def amulet():
    a=Art()
    tri=lambda k:[(32+(x-32)*k,36+(y-36)*k) for x,y in curve((32,3),(37,3),(39,8),n=8)+curve((60,47),(62,55),(54,57),n=8)+curve((10,57),(2,55),(4,47),n=8)+curve((25,8),(27,3),(32,3),n=8)]
    metal(a,disc(32,4.4,4)&~disc(32,4.4,2),BRONZE,1)
    m=poly(tri(1));metal(a,m,BRONZE,2.4,seed=14,wear=.14)
    i=rough(poly(tri(.80)),15,.5,2);stone(a,i,16,["17151f","2c2938","474356","686378","8d889c"],r=5,rock=.6,gain=1.15)
    # triquetra
    k=np.zeros((N,N),bool)
    pts=[]
    for q in np.linspace(0,2*math.pi,150):
        r=1;x=math.sin(q)+2*math.sin(2*q);y=math.cos(q)-2*math.cos(2*q);pts.append((32+x*4.5,39.4-y*4.5))
    kn=seg(pts,2.6);metal(a,kn,GOLD,1.2,seed=18,edge=.55)
    for (x,y),c in(((32,16.4),SAND),((15,49.4),THORN),((49,49.4),MAD)):gem(a,x,y,4.3,c,GOLD);a.e+=(gf(disc(x,y,4).astype(float),1.4*K)*.18)[...,None]*rgb(c[2])
    a.glow(disc(32,39.4,2.5),["6a1cb0","b45cf0","f0c8ff","ffffff"],1.8,1.8,.7)
    for x,y in((24,31),(40,31),(32,53)):metal(a,disc(x,y,1.2),GOLD,1)
    for x0,y0,x1,y1 in((20,28,24,20),(44,28,40,20),(23,56,41,56)):
        e=seg([(x0,y0),(x1,y1)],.6);
    return a
def horn(a,s,path,w,cols=("1a1418","3c3238","665a5c","978a86","cabdb0")):
    p=[(32+s*(x-32),y) for x,y in path];m=seg(p,w);g=noise(9,1,2);ridge=np.zeros((N,N),bool)
    for i in range(2,len(p)-3,2):
        (x0,y0),(x1,y1)=p[i],p[i+1];dx,dy=x1-x0,y1-y0;d=math.hypot(dx,dy);n=(-dy/d*w[i]*.6,dx/d*w[i]*.6);ridge|=seg([(x0-n[0],y0-n[1]),(x0+n[0],y0+n[1])],.55)
    a.layer(m,dome(m,max(w)/2)-gf(ridge.astype(float),.2*K)*.9,ramp(.5+g*.1,cols),spec=.3,gain=1.15)
def infernal():
    a=Art()
    for s in(1,-1):horn(a,s,curve((42,14),(56,17),(63,10),(57,1),n=18),np.linspace(8,1,18))
    S=lambda k:[(32+(x-32)*k,34+(y-34)*k) for x,y in curve((10,12),(21,16),(32,9),n=12)+curve((32,9),(43,16),(54,12),n=12)+curve((54,12),(57,42),(32,63),n=18)+curve((32,63),(7,42),(10,12),n=18)]
    m=poly(S(1));metal(a,m,IRON,2.4,seed=24,wear=.15,spec=.5)
    i=rough(poly(S(.83)),25,.4,2);g=noise(26,2,3);h=dome(i,9)
    cr=np.zeros((N,N),bool)
    for p in([(15,22),(20,25),(18,30),(22,34)],[(49,22),(44,25),(47,31),(42,35)],[(32,58),(30,53),(33,50)],[(22,46),(26,49),(25,53)],[(42,46),(38,49),(40,52)],[(20,17),(24,20)],[(44,17),(40,20)]):cr|=seg(p,[1.3]+[1]*(len(p)-2)+[.4])
    cr=warp(cr,27,.2,1);stone(a,i,28,["120c12","271a22","402c34","5e444c","82646a"],h-gf(cr.astype(float),.25*K)*1.3,rock=.5,gain=1.15)
    a.glow(cr&i,EMB,.6,1.1,.55)
    # demon skull in relief
    sk=poly(curve((32,17),(44,17),(44,28),(41,36),n=14)+[(38,38),(37,47),(32,49.5),(27,47),(26,38)]+curve((23,36),(20,28),(20,17),(32,17),n=14));h=dome(sk,8)
    ey=[poly([(32+s*2.2,30.5),(32+s*9,26.6),(32+s*8.6,32),(32+s*4.4,33.4)]) for s in(1,-1)];no=poly([(32,33.6),(34,38),(32,37),(30,38)])
    te=np.zeros((N,N),bool)
    for x in(28.6,30.9,33.2,35.5):te|=seg([(x,42.2),(x,48)],.5)
    te|=seg([(27,42),(37,42)],.8);br=seg([(23,25),(31,29)],2.4)|seg([(41,25),(33,29)],2.4)
    h=h+gf(br.astype(float),.6*K)*2.2-gf((ey[0]|ey[1]|no).astype(float),.35*K)*4-gf(te.astype(float),.2*K)*1.6
    g=noise(29,1.3,3);a.layer(sk,h+g*.16,ramp(.55+g*.11,["2c2226","5e4c4a","94806f","c8b498","efe2c8"]),spec=.15,gain=1.15,shadow=.85)
    for e in ey:a.c[e&sk]=rgb("120608")
    a.c[no]=rgb("1a0c0e")
    a.glow(disc(26.4,30.6,2,1.7),SOUL,1.6,1.7,.9);a.glow(disc(37.6,30.6,2,1.7),WITH,1.6,1.7,.9)
    gem(a,32,13.4,3.4,EMB,GOLD,4)
    for x,y in((13.4,17),(50.6,17),(14.4,36),(49.6,36),(32,60)):metal(a,disc(x,y,1.3),GOLD,1)
    return a
def eyes3():
    a=Art()
    m=rough(poly(curve((32,2),(44,10),(58,10),n=12)+curve((58,10),(62,30),(52,48),(32,62),n=20)+curve((32,62),(12,48),(2,30),(6,10),n=20)+curve((6,10),(20,10),(32,2),n=12)),81,1.1,2.4)
    cr=np.zeros((N,N),bool)
    for p in([(32,28),(30,33),(33,37)],[(24,22),(16,20),(11,14)],[(40,22),(48,20),(53,14)],[(22,41),(16,40),(12,33)],[(42,41),(48,40),(52,33)],[(32,50),(31,55),(33,60)]):cr|=seg(p,[1.4]+[1]*(len(p)-2)+[.4])
    cr=warp(cr,82,.25,1);h=dome(m,11)
    E=[((32,20.5),9.4,6.2,EMB),((19.4,38),7.6,5.2,SOUL),((44.6,38),7.6,5.2,WITH)]
    lid=np.zeros((N,N));op=np.zeros((N,N),bool);L=[]
    for (x,y),w,q,c in E:
        l=poly(curve((x-w-2,y),(x,y-q*2.6),(x+w+2,y))+curve((x+w+2,y),(x,y+q*2.6),(x-w-2,y)));o=poly(curve((x-w,y),(x,y-q*1.7),(x+w,y))+curve((x+w,y),(x,y+q*1.7),(x-w,y)));lid+=gf(l.astype(float),.7*K)*3;op|=o;L.append(o)
    stone(a,m,83,["17141c","2e2a36","4a4555","6b6577","918a9c"],h+lid-gf(op.astype(float),.3*K)*3-gf(cr.astype(float),.25*K)*1.2,rock=.6,gain=1.15,amb=.36)
    a.glow(cr&m&~op,["3c1060","8030c8","c484ff","f0dcff"],.6,.9,.4)
    for o,((x,y),w,q,c) in zip(L,E):
        r=np.hypot((xx-x),(yy-y));n=noise(int(x),.45,2);ang=np.arctan2(yy-y,xx-x)
        a.c[o]=ramp(1.02-r/(w*1.02)+.10*np.sin(ang*17+n)*(r>1.4),c)[o]*(.55+.45*np.clip(inside(o)/1.1,0,1))[o][:,None];a.e[o]=0
        p=poly([(x,y-q*.82),(x+1.35,y),(x,y+q*.82),(x-1.35,y)]);a.c[p]=rgb("0a0408");s=disc(x-w*.26,y-q*.36,1.0,.8);a.c[s]=1
        a.e+=(gf(o.astype(float),1.6*K)*.32*(~o))[...,None]*rgb(c[2])
    # iron claws clamping the edge
    for p in(curve((3,8),(11,5),(15,14),n=10),curve((61,8),(53,5),(49,14),n=10),curve((9,54),(15,56),(20,48),n=10),curve((55,54),(49,56),(44,48),n=10)):metal(a,seg(p,np.linspace(5,1.2,10)),IRON,2,seed=5,spec=.6)
    return a
def wings():
    a=Art()
    for s in(1,-1):
        g=lambda x:32+s*(x-32)
        w=[(35,24),(42,10),(52,3),(62,2)]+curve((62,2),(64,14),(60,26),n=8)+curve((60,26),(56,22),(54,35),n=8)+curve((54,35),(49,30),(47,43),n=8)+curve((47,43),(42,37),(36,44),n=8)
        m=poly([(g(x),y) for x,y in w]);n=noise(90,1.6,3);f=np.zeros((N,N),bool);B=[]
        for e in((60,25),(54,34),(47,42)):B.append([(g(x),y) for x,y in curve((43,10),(50,14),e,n=12)])
        folds=sum(gf(seg(b,1.5).astype(float),.8*K) for b in B)
        a.layer(m,folds*2.2+n*.14,ramp(.42+n*.13,["1a0a12","3a1420","621e2c","8c3038","b84c48"]),spec=.12,gain=1.15)
        for b in B:horn(a,1,b,np.linspace(2.2,.8,12),IRON)
        horn(a,1,[(g(x),y) for x,y in curve((35,25),(40,10),(51,3),(63,1.5),n=18)],np.linspace(5,1.2,18),IRON)
    m=poly(curve((32,8),(42,16),(48,18),n=10)+curve((48,18),(49,42),(32,63),n=16)+curve((32,63),(15,42),(16,18),n=16)+curve((16,18),(22,16),(32,8),n=10));metal(a,m,IRON,2.4,seed=91,wear=.15,spec=.55)
    i=poly([(32+(x-32)*.76,35+(y-35)*.8) for x,y in curve((32,8),(42,16),(48,18),n=10)+curve((48,18),(49,42),(32,63),n=16)+curve((32,63),(15,42),(16,18),n=16)+curve((16,18),(22,16),(32,8),n=10)])
    stone(a,i,92,["120c14","241a28","3a2c40","56445c","78647e"],r=5,rock=.45)
    for (x,y),r,c in(((32,26),5.6,EMB),((26,40),3.6,SOUL),((38,40),3.6,WITH)):
        gem(a,x,y,r,c,GOLD);a.e+=(gf(disc(x,y,r).astype(float),1.6*K)*.25)[...,None]*rgb(c[2])
    sp=poly([(32,45.5),(34.4,50),(32,58),(29.6,50)]);metal(a,sp,GOLD,1.4)
    return a
S=[("Scarab of three",scarab().im()),("Bound heart",heart().im()),("Tyrant's amulet",amulet().im())]
C_=[("Infernal shield",infernal().im()),("Three eyes",eyes3().im()),("Winged crest",wings().im())]
if __name__=="__main__":
    from hymn import H
    for n,g in(("triarch",S),("crest",C_),("hymn",H)):
        for i,(t,x) in enumerate(g):x.save(O+f"{n}64_{'ABC'[i]}.png")
    sheet([("Triarch Sigil",S),("Abyssal Crest",C_),("Hymn of Renewal",H)],"options64.png")
