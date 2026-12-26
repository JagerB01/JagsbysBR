import warnings;warnings.filterwarnings("ignore")
from eng import *
from sig import horn,roots,leaf
from crest2 import flame,spill,P,NETH
from under import cracks,CHAR
TL=["06302e","0c5c56","1c9c8c","62e0c4","effff9"];BARK=["1c0c08","40190f","6e2e1c","9a4a2e","c87c54"];WOODIN=["5a2c14","98582c","cc8a4c","ecb878","fce0b0"]
SAP=["6a2404","b8540a","f0921c","ffcc58","fff6cc"];LTH=["1a0c0a","3c1e16","643426","8e5038","bc7c5c"]
def facets(a,m,seed,cols,n=16,box=(10,4,54,60),edge=1.0,tone=(.12,.86),shine=.55):
    r=np.random.default_rng(seed);Q=np.array([(r.uniform(box[0],box[2]),r.uniform(box[1],box[3])) for _ in range(n)]);D=np.stack([np.hypot((xx-q[0])*1.25,(yy-q[1])*.8) for q in Q]);o=np.argsort(D,0)[:2];d=np.take_along_axis(D,o,0);gap=d[1]-d[0]
    lay=np.array([.5+.35*math.cos(math.atan2(q[1]-32,q[0]-32)-math.radians(-128)) for q in Q])+r.uniform(-.16,.16,n);v=np.clip(lay,*tone)[o[0]]
    a.layer(m,np.zeros((N,N)),ramp(v,cols),spec=0,amb=.62,gain=.62,edge=.45);e=m&(gap<edge);a.c[e]=a.c[e]*(1-shine)+rgb(cols[4])*shine;return o[0]
# ---------- Frenzied Shard
def shard_eye():
    a=Art()
    for b,t,w in(((24,40),(6,20),8),((40,40),(59,24),8),((22,48),(5,46),7),((42,48),(59,50),7),((26,34),(19,5),9),((38,34),(46,8),9)):crystal(a,b,t,w,TL,int(t[0]))
    m=poly([(33,1),(44,18),(47,36),(41,54),(32,63),(22,54),(17,36),(21,17)]);facets(a,m,5,TL,15,(16,2,48,62),1.1)
    E=poly(curve((19.5,34),(32,18.5),(44.5,34),n=16)+curve((44.5,34),(32,49),(19.5,34),n=16));ring=binary_dilation(E,iterations=10);a.c[ring&~E]*=.22;a.c[E]=ramp(np.clip(1-np.hypot((xx-32)/13,(yy-34)/9),0,1),["7ab8a8","d8f6e8","ffffff"])[E]*(.55+.45*np.clip(inside(E)/1.6,0,1))[E][:,None]
    v=np.zeros((N,N),bool)
    for p in([(20.6,34),(24,32.4),(26.6,33)],[(43.4,34),(40,35.6),(37.6,35)],[(24,29.4),(26.6,30.6)],[(40,39),(37.6,37.6)],[(24.4,38.6),(27,37)]):v|=seg(p,.55)
    a.c[v&E]=rgb("c03050");a.gm[E]=0
    r=np.hypot(xx-32,yy-34);an=np.arctan2(yy-34,xx-32);sp=np.sin(r*2.6-an*2)
    I=disc(32,34,5.6);a.glow(I,["1a0636","6a1cc0","b85cff","f0c4ff"],3.4,2,.55);a.c[I]=(a.c[I]*(.72+.42*(sp[I]>0)[:,None]));a.c[disc(32,34,1.9)]=rgb("0c0414");a.c[disc(30,31.6,1.15)]=1
    c=cracks(a,m&~ring,[[(33,1),(31,9),(35,14),(32,20)],[(32,63),(34,56),(30,51),(32,47)],[(17,36),(20,33)],[(47,36),(43.6,38)]],["6a1cc0","b85cff","f0c4ff","ffffff"],9,1.2);a.glow(c,["6a1cc0","b85cff","f0c4ff","ffffff"],.6,1.1,.5)
    return a
def shard_mask():
    a=Art();W=["6a1cc0","b85cff","f0c4ff","ffffff"]
    for b,t,w in(((22,16),(10,1),9),((42,16),(55,3),9),((28,12),(25,-5),9),((37,12),(41,-3),8.4),((14,30),(2,20),7),((50,30),(62,22),7)):crystal(a,b,t,w,TL,int(t[0]+9))
    m=poly([(32,7),(45,11),(53,22),(52,37),(45,49),(37,60),(31,63),(25,58),(17,49),(11,36),(12,21),(20,11)]);facets(a,m,77,TL,20,(9,6,55,62),1.0,(.14,.84),.5)
    ey=[poly([(28.4,31),(24,22.6),(15,21.4),(17,30),(23.6,34)]),poly([(35.6,30.6),(39,24.6),(47.4,18.6),(48.6,28),(42,33.6)])]
    mo=poly([(14.6,38),(23,42.6),(32,44),(41,41.6),(50.6,35),(46.6,46),(38,53),(29,54),(20,49.6)])
    for q in ey+[mo]:a.c[binary_dilation(q,iterations=6)&m&~q]*=.4;a.c[q]=rgb("100424");a.e[q]=0
    for (x,y),r in(((21.6,27.4),3),((43,26.8),3.6)):a.glow(disc(x,y,r)&(ey[0]|ey[1]),W,1.8,2.2,.8)
    a.glow(mo&(yy>45.6),["2a0858","6a1cc0","b85cff"],4,1.6,.3)
    for i,x in enumerate((18.4,23,27.8,32.6,37.4,42,46.4)):
        y0=[40,42.8,43.8,43.9,42.8,41,38][i];y1=[49,51.4,53.6,53.8,52.8,50.4,46.6][i]
        for p in([(x-2.3,y0-1.2),(x+2.3,y0-1.2),(x+.3,y0+5)],[(x-.2,y1+1),(x+4.2,y1+.4),(x+2,y1-4)]):
            q=poly(p)&mo;a.layer(q,dome(q,1),ramp(np.full((N,N),.78),TL),shadow=0,spec=.4,edge=.3)
    c=cracks(a,m&~mo&~ey[0]&~ey[1],[[(32,7),(30,14),(35,20),(31,27),(34,35),(31,42)],[(35,20),(42,17),(46,12)],[(31,27),(27,20),(20,17)]],W,78,1.5);a.glow(c,W,.7,1.4,.55)
    return a
def shard_split():
    a=Art();W=["6a1cc0","b85cff","f0c4ff","ffffff"]
    F=poly([(24,20),(40,12),(46,34),(38,56),(24,48)]);a.glow(F,["3c0c78","8c34e0","dc9cff","ffffff"],7,2.4,.6)
    L_=poly([(26,2),(29,16),(24,25),(28.6,33),(23,42),(27,51),(22,61),(12,49),(7,31),(13,13)]);R=poly([(37,5),(49,14),(56,33),(49,51),(35,62),(38,50),(33,41),(39,33),(34.4,24),(40,15)])
    facets(a,L_,31,TL,10,(6,2,30,62),1.1);facets(a,R,35,TL,11,(32,4,58,62),1.1,(.08,.74))
    for m in(L_,R):
        e=m&(edt(~F|m)/K<99)&binary_dilation(F&~L_&~R,iterations=9);a.c[e]=a.c[e]*.35+rgb("f0c4ff")*.65
    for x,y,s,t in((31.6,10,2.4,20),(30.8,56,2.2,70),(58,16,2.6,-30),(4.6,16,2.4,40),(4.4,49,2.2,10),(59.6,51,2.4,80)):
        q=poly([P(x,y,s*1.5,t),P(x,y,s,t+95),P(x,y,s*1.1,t+190),P(x,y,s*.9,t+275)]);a.layer(q,dome(q,1.4),ramp(np.full((N,N),.68),TL),shadow=0,spec=.6)
    for p in([(28,20),(33,22),(37,19)],[(27,36),(31.6,34),(37,37)],[(26,46),(31,48),(35,45)]):a.glow(warp(seg(p,1),40,.4,1.2)&~L_&~R|(warp(seg(p,.8),40,.4,1.2)),W[1:],.6,1,.4)
    return a
# ---------- Infernal Brand
HOT=["8c1404","e04008","ff8c20","ffd468","fffbe0"]
def brand_shape(cx,cy,s,w=3):
    f=lambda x,y:(cx+x*s,cy+y*s);b=np.zeros((N,N),bool)
    for k in(1,-1):b|=seg([f(k*x,y) for x,y in curve((0,3),(11,3),(12,-7),(7.6,-14),n=18)],np.linspace(w,w*.45,18))
    b|=seg([f(0,-6),f(0,14)],np.linspace(w,w*.6,2));b|=seg([f(-5,8),f(5,8)],w*.8);b|=disc(*f(0,-8.4),2.5*s,2.5*s);return b
def brand_iron():
    a=Art();BR=["2c1a08","64401a","a8762a","dcae4c","fbe6a0"]
    b=brand_shape(41,23,1.28,5.4);bk=binary_dilation(np.roll(b,(int(2.2*K),int(-2*K)),(0,1)),iterations=6);
    metal(a,seg([(10,58),(38,29)],[5,4.4]),NETH,1.9,spec=.6,seed=5,wear=.16)
    metal(a,bk,NETH,2,seed=6,wear=.16,spec=.5);a.c[binary_dilation(b,iterations=6)&~b]*=.3;a.glow(b,HOT,2.1,3.4,.75)
    a.e+=(gf(((np.abs(yy-29)<9)&(xx>28)&(xx<44)).astype(float),3*K)*.12)[...,None]*rgb("ff6a18")
    g=np.sin((xx-yy)*1.35)*.2;h=seg([(5.6,62.4),(19.6,47.6)],8.4);a.layer(h,dome(h,4)+g*1.4,ramp(.55+g*.55,LTH),spec=.12,gain=1.2)
    metal(a,seg([(19,48.4),(22.4,44.8)],8.6),BR,1.6);metal(a,disc(5.4,62.6,4.6),BR,2.4)
    for x,y,r in((20,20,1.2),(23,9,1),(14,30,.9),(56,46,1),(49,50,.9)):a.glow(disc(x,y,r),HOT[2:],.8,.8,.3)
    return a
def brand_hide():
    a=Art()
    m=rough(poly([(12,6),(22,10),(32,5),(43,10),(53,5),(56,18),(52,30),(58,44),(50,57),(40,54),(32,61),(23,55),(13,58),(6,45),(12,31),(7,18)]),50,1.4,2.2);n=noise(51,1.1,4);a.layer(m,np.minimum(inside(m),3.4)*1.2+n*.16+np.sin(xx*.18+n*.3)*.5,ramp(.46+n*.11,LTH),spec=.12,gain=1.15)
    st=np.zeros((N,N),bool)
    b=brand_shape(32,34,1.12,4.2);ch=gf(b.astype(float),2.2*K);a.c*=(1-.75*np.clip(ch*2.4,0,1))[...,None];a.glow(b,HOT,1.9,3,.7)
    r=noise(52,.9,3);em=(np.clip(ch*2.2,0,1)>.42)&~b&(r>1.15)&m;a.glow(em,HOT[:3],.5,.7,.3)
    for x,y,an in((14,9,40),(50,9,140),(9,44,-10),(55,43,190),(15,54,-50),(48,53,230)):
        metal(a,disc(x,y,2.5),NETH,1.4,shadow=.5)
    return a
def brand_horn():
    a=Art()
    for x,y,h,w,s in((34,29,20,11,3),(50,31,23,12,8),(42,28,32,18,5)):flame(a,x,y,h,w,HOT,s)
    p=curve((14,58),(26,66),(54,52),(53,20),(37,17),n=40)
    p=[(19,57)]+curve((24,59),(56,58),(60,30),(42,14),n=36);w=np.linspace(21,2,37)
    m=seg(p,w);n=noise(60,1.4,4);rg=np.zeros((N,N),bool)
    for i in range(3,33,3):
        (x0,y0),(x1,y1)=p[i],p[i+1];d=math.hypot(x1-x0,y1-y0);u=(-(y1-y0)/d*w[i]*.62,(x1-x0)/d*w[i]*.62);rg|=seg([(x0-u[0],y0-u[1]),(x0+u[0],y0+u[1])],.8)
    c=cracks(a,m,[[(16,52),(24,55),(30,50),(38,54)],[(30,50),(34,45),(42,47),(48,42)],[(24,55),(26,62)],[(42,47),(46,53)],[(48,42),(49,34),(53,29)]],HOT,61,1.7,jit=.35)
    a.layer(m,dome(m,9)-gf(rg.astype(float),.3*K)*1.3-gf(c.astype(float),.3*K)*1.4+n*.14,ramp(.44+n*.12,["120a0c","2c1a1c","523234","7e5450","b48c80"]),spec=.3,gain=1.2);a.glow(c,HOT,.8,1.8,.7)
    st=disc(15,55.4,8.6,10);a.layer(st,dome(st,3),ramp(.6+n*.1,["2e1a14","6a4634","a87c5c","d8b48c"]),spec=.1,shadow=.6);k=disc(15,55.4,5.4,6.8);a.glow(k,HOT,3.6,2.4,.7)
    return a
# ---------- Elder Sap
def sapdrop(a,m,r=5,seed=1,sat=.0):
    n=noise(seed,2.6,3);ys,xs=np.where(m);y0,y1=ys.min()/K,ys.max()/K;v=.30+.42*(yy-y0)/(y1-y0+1)+n*.05
    a.layer(m,dome(m,r),ramp(v,SAP),spec=1,shin=30,amb=.55,gain=.72,edge=.5);a.gm[m]=.7;d=np.clip(inside(m)/r,0,1);a.e+=(gf((m&(yy>(y0+y1)/2)).astype(float),1.4*K)*.16)[...,None]*rgb("ffb030")*m[...,None]
def bark(a,m,seed,ang=0,cols=BARK,r=6):
    n=noise(seed,1.4,4);c,s=math.cos(ang),math.sin(ang);u=xx*c+yy*s;g=np.abs(np.sin(u*.62+noise(seed+1,3.4,3)*.9+(xx*-s+yy*c)*.06));rd=g**.45
    a.layer(m,dome(m,r)+rd*1.5+n*.14,ramp(.12+rd*.42+n*.09,cols),spec=.06,gain=1.2)
def sap_bark():
    a=Art();m=rough(poly([(13,3),(27,6),(40,2),(52,7),(50,22),(53,38),(47,52),(36,49),(27,55),(15,50),(11,35),(14,20)]),70,1.4,2.2);bark(a,m,71)
    w=rough(poly([(17,14),(30,10),(46,13),(48,20),(33,23),(18,21)]),72,.9,2);a.layer(w,-dome(w,4)*.6,ramp(.45+np.sin(yy*2.2+noise(5,2,2)*.6)*.2,WOODIN),spec=.05,shadow=0)
    f=(w&(yy>15.6)&(xx>19)&(xx<46))
    for x,y1,w0,r in((21.4,33,4,3.2),(27.6,46,5,4.2),(35.4,57,6,5),(42.6,38,4.4,3.5)):f|=seg([(x,17),(x-.4,(17+y1)/2),(x,y1)],[w0+3,w0,w0])|disc(x,y1,r,r*1.18)
    sapdrop(a,f,4,73)
    for q,al in((disc(26.2,44.6,1.1,1.6),.95),(disc(33.6,55,1.4,2),.95),(disc(20.4,32,.9,1.3),.95),(disc(41.4,36.8,.9,1.3),.95),(seg([(33.6,24),(33.4,44)],.9),.6),(seg([(26.2,24),(26,37)],.8),.55),(seg([(22,17.6),(40,17)],.9),.5)):a.c[q&f]=a.c[q&f]*(1-al)+al*rgb("fffbe8")
    for x,y,an in((13,8,200),(51,12,-20),(50,46,30)):leaf(a,x,y,an,8.4,2.9,["0c2c14","1c5424","3a8a38","72bc54","c4ec94"])
    return a
def sap_amber():
    a=Art();m=rough(poly(curve((32,3),(48,5),(56,22),n=12)+curve((56,22),(60,42),(44,57),n=12)+curve((44,57),(30,66),(16,55),n=12)+curve((16,55),(4,40),(9,22),n=12)+curve((9,22),(16,5),(32,3),n=12)),80,.6,3);sapdrop(a,m,13,81)
    # a redwood cone and sprig caught inside
    sh=lambda q,al,col:a.c.__setitem__(q&m,a.c[q&m]*(1-al)+rgb(col)*al)
    sh(seg(curve((20,48),(31,36),(43,14),n=20),1.7),.75,"5a2208")
    for i,(x,y) in enumerate(curve((23,44),(31,35),(41.6,16.6),n=8)):
        for k in(-1,1):
            t=-52+k*52;q=[(x,y),P(x,y,8.4-i*.5,t)];sh(seg(q,np.array([1.3,.7])),.7,"2f5a14")
    cone=disc(27,40,8,9.6);cc=gf(cone.astype(float),.2*K);sh(cone,.88,"3c1606")
    for r_ in range(4):
        for c_ in range(-2,3):
            x=27+c_*3.7+(r_%2)*1.85;y=33.4+r_*4.3;q=poly([(x-2,y),(x,y-1.9),(x+2,y),(x,y+2.6)])&cone;sh(q,.62,"b4622a");sh(q&(yy<y-.3)&(xx<x),.6,"f0a858")
    for x,y,r in((44,40,1.7),(47.6,34,1.1),(41,47,1.2),(17,29,1.2),(36,53,1)):q=disc(x,y,r);sh(q&~disc(x+.4,y+.4,r*.62),.8,"fff0b8")
    hl=seg(curve((14.6,31),(14,17),(28,8.6),n=16),np.linspace(1,3.4,16));sh(hl,.8,"fffbe8");sh(disc(16,37.6,1.3),.8,"fffbe8")
    b1=rough(poly([(2,42),(12,45),(22,52),(36,54),(48,49),(61,38),(63,48),(55,59),(38,64),(18,62),(5,54)]),82,1,2);bark(a,b1,83,1.4,r=5)
    for p,w in((curve((8,50),(3,38),(9,28),n=10),np.linspace(7,1.6,10)),(curve((57,48),(63,34),(56,22),n=10),np.linspace(7,1.6,10))):q=seg(p,w);bark(a,q,84,0,r=3)
    leaf(a,59,43,-60,9,3,["0c2c14","1c5424","3a8a38","72bc54","c4ec94"]);leaf(a,57,46,-10,7,2.6,["0c2c14","1c5424","3a8a38","72bc54","c4ec94"])
    return a
def sap_face():
    a=Art();m=rough(poly([(17,9),(24,2),(29,9),(34,1),(39,9),(47,4),(50,16),(54,32),(49,48),(40,57),(33,63),(25,58),(15,49),(10,33),(13,18)]),90,1,2.2)
    n=noise(91,1.4,4);u=np.abs(np.sin(xx*.6+noise(92,3.4,3)*.9+np.where(xx>32,1,-1)*(yy-30)*.05))**.45;ad=lambda q,s,k:gf(q.astype(float),s*K)*k
    br=seg([(15,24),(23,27),(30,33)],[4,5.4,4])|seg([(49,24),(41,27),(34,33)],[4,5.4,4]);no=poly([(32,28),(36.4,41),(32,44),(27.6,41)]);ch=disc(20.6,42,4.4,4)|disc(43.4,42,4.4,4);ey=[poly(curve((32+s*4,35),(32+s*9,28),(32+s*15,33),n=9)+curve((32+s*15,33),(32+s*9,39),(32+s*4,35),n=9)) for s in(1,-1)];mo=poly(curve((23,47.4),(32,51),(41,47.4),n=10)+curve((41,47.4),(37,55),(32,55.4),n=8)+curve((32,55.4),(27,55),(23,47.4),n=8))
    a.layer(m,dome(m,11)+u*1.3+n*.14+ad(br,.7,3.6)+ad(no,.8,3.6)+ad(ch,1.1,2.4)-ad(ey[0]|ey[1]|mo,.4,4),ramp(.14+u*.38+n*.09+ad(br|no,.8,.12),BARK),spec=.06,gain=1.2)
    for e in ey+[mo]:a.c[e]=rgb("160604")
    for e in ey:a.glow(e&disc(32 if False else (np.where(e)[1].mean()/K),34,3.2,2.6),SAP[1:],1.7,1.9,.7)
    d=[seg([(41,37),(42.6,46),(42,55)],[3,3.4,4.4])|disc(42,56.6,3,3.8),seg([(23,37),(21.6,43),(22,48)],[3,3,3.6])|disc(22,49.4,2.4,3),seg([(32,52),(31.6,57),(32,60)],[6,4,3.4])|poly(curve((25,49.4),(32,52.4),(39,49.4),n=9)+curve((39,49.4),(32,59),(25,49.4),n=9))]
    for i,q in enumerate(d):sapdrop(a,q,2.6,95+i)
    for x,y in((41,55),(21.4,48),(30.6,53)):q=disc(x,y,.95,1.3);a.c[q]=rgb("fffbe8")
    for x,y,an in((18,8,-150),(24,3,-110),(34,2,-80),(46,5,-40),(49,10,0)):leaf(a,x,y,an,9.4,3.1,["0c2c14","1c5424","3a8a38","72bc54","c4ec94"])
    return a
G=[("Frenzied Shard","shard",[("Mad eye",shard_eye),("Mad grin",shard_mask),("Split mind",shard_split)]),
   ("Infernal Brand","brand",[("Branding iron",brand_iron),("Seared hide",brand_hide),("Burning horn",brand_horn)]),
   ("Elder Sap","sap",[("Bleeding bark",sap_bark),("Ancient amber",sap_amber),("Weeping elder",sap_face)])]
if __name__=="__main__":
    rows=[]
    for label,n,items in G:
        r=[]
        for i,(t,f) in enumerate(items):x=f().im();x.save(O+f"{n}_{'ABC'[i]}.png");r.append((t,x))
        rows.append((label,r))
    sheet(rows,"set3.png")
