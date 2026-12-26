import warnings;warnings.filterwarnings("ignore")
from eng import *
from sig import horn,leaf
from crest2 import flame,spill,P,NETH
from under import cracks
from set3 import TL,BARK,WOODIN,SAP,LTH,HOT,facets,bark,sapdrop,brand_shape
VI=["6a1cc0","b85cff","f0c4ff","ffffff"];BR=["2c1a08","64401a","a8762a","dcae4c","fbe6a0"];LF=["0c2c14","1c5424","3a8a38","72bc54","c4ec94"]
def cut(a,outline,planes,cols,seed=1):
    """a cut crystal: outline plus hand-placed planes (points, tone)"""
    m=poly(outline);n=noise(seed,2.4,3);a.layer(m,np.zeros((N,N)),ramp(np.full((N,N),.3),cols),spec=0,amb=.62,gain=.62,edge=.4)
    for pts,v in planes:
        q=poly(pts)&m;ys=np.where(q)[0];g=(yy-ys.min()/K)/(np.ptp(ys)/K+1);a.c[q]=(ramp(np.clip(v+n*.035+(.5-g)*.16,0,1),cols)*1.02)[q]
    for pts,_ in planes:
        for p,q in zip(pts,pts[1:]+pts[:1]):
            e=seg([p,q],.55)&m&(inside(m)>.5);a.c[e]=a.c[e]*.55+rgb(cols[4])*.45
    d=inside(m);a.c[m]*=(1-.5*np.exp(-d/.5))[...,None][m];return m
def bolt(a,p,w=1.3,seed=1):
    r=np.random.default_rng(seed);q=[p[0]]
    for (x0,y0),(x1,y1) in zip(p,p[1:]):
        for t in(.33,.66):q.append((x0+(x1-x0)*t+r.uniform(-1.7,1.7),y0+(y1-y0)*t+r.uniform(-1.7,1.7)))
        q.append((x1,y1))
    a.glow(seg(q,np.linspace(w*1.25,w*.6,len(q))),["7a24d8","a44cff","cc8cff","ecc8ff"],1.5,1,.12)
def shard_a():
    a=Art()
    for p,s in(([(18,24),(9,19),(5,24)],3),([(44,40),(53,43),(59,38)],5),([(40,12),(47,4),(54,5)],8),([(24,50),(16,56),(17,62)],9)):bolt(a,p,1.7,s)
    m=cut(a,[(52,3),(56,14),(50,29),(39,45),(24,59),(16,61),(12,52),(17,39),(30,20),(42,7)],
        [([(52,3),(42,7),(30,20),(17,39),(24,38),(38,22),(49,10)],.86),([(52,3),(49,10),(38,22),(24,38),(27,45),(42,28),(52,13)],.60),([(52,3),(52,13),(42,28),(27,45),(24,59),(39,45),(50,29),(56,14)],.28),([(17,39),(12,52),(16,61),(20,50),(24,38)],.70),([(24,38),(20,50),(16,61),(24,59),(27,45)],.42)],TL,3)
    c=cracks(a,m,[[(50,9),(44,17),(41,16),(34,28),(36,31),(26,42),(22,41),(17,56)],[(41,16),(37,13)],[(36,31),(43,33),(44,38)],[(26,42),(31,48)]],VI,12,1.6,jit=.2);a.glow(c,VI,.75,1.7,.65)
    return a
def shard_b():
    a=Art()
    for x,y,s,t in((10,16,3,20),(54,19,3.4,-30),(8,37,2.4,60),(57,40,2.6,10),(14,56,3,-20),(51,58,2.6,45)):
        q=poly([P(x,y,s*1.7,t),P(x,y,s,t+85),P(x,y,s*1.3,t+180),P(x,y,s*.9,t+265)]);a.layer(q,dome(q,1.6),ramp(np.full((N,N),.68),TL),shadow=0,spec=.6)
    m=cut(a,[(33,1),(42,12),(46,29),(43,47),(39,45),(36,56),(32,51),(28,60),(25,49),(20,52),(18,31),(24,11)],
        [([(33,1),(24,11),(18,31),(20,52),(25,49),(27,32),(30,14)],.84),([(33,1),(30,14),(27,32),(25,49),(28,60),(32,51),(36,56),(37,33),(36,14)],.56),([(33,1),(36,14),(37,33),(36,56),(39,45),(43,47),(46,29),(42,12)],.24)],TL,5)
    core=poly([(32,13),(36,24),(35,38),(31,46),(28.6,36),(29,23)]);a.glow(core,VI,2.6,3.4,.75)
    c=cracks(a,m&~core,[[(32,14),(34,8),(32,3)],[(29,26),(24,24),(21,28)],[(35,30),(41,27),(43,21)],[(30,40),(24,42),(22,47)],[(34,40),(39,42),(40,45)]],VI,22,1.4);a.glow(c,VI,.7,1.4,.5)
    return a
def shard_c():
    a=Art()
    cut(a,[(12,10),(22,16),(33,30),(39,44),(33,47),(20,35),(12,22)],[([(12,10),(12,22),(20,35),(33,47),(30,38),(20,22)],.72),([(12,10),(20,22),(30,38),(33,47),(39,44),(33,30),(22,16)],.34)],TL,8)
    cut(a,[(57,27),(55,38),(45,48),(33,52),(34,45),(43,34)],[([(57,27),(43,34),(34,45),(33,52),(42,42)],.62),([(57,27),(42,42),(33,52),(45,48),(55,38)],.26)],TL,9)
    m=cut(a,[(41,1),(46,10),(44,27),(37,46),(30,62),(23,55),(22,43),(28,24),(35,8)],
        [([(41,1),(35,8),(28,24),(22,43),(23,55),(29,40),(37,14)],.88),([(41,1),(37,14),(29,40),(23,55),(30,62),(35,42),(41,20)],.56),([(41,1),(41,20),(35,42),(30,62),(37,46),(44,27),(46,10)],.24)],TL,10)
    for p,s in(([(23,26),(15,30),(9,38)],4),([(45,22),(52,16),(59,17)],6),([(24,52),(15,52),(9,58)],7),([(40,42),(47,54),(54,56)],2)):bolt(a,p,1.7,s)
    c=cracks(a,m,[[(40,6),(37,15),(39,21),(33,30),(34,36),(28,46),(29,56)],[(39,21),(43,25)],[(33,30),(28,30)],[(34,36),(38,41)]],VI,31,1.6,jit=.2);a.glow(c,VI,.75,1.7,.65)
    return a
def mark(cx,cy,s,w):
    """Malgoreth's mark: horns over a downward blade"""
    f=lambda x,y:(cx+x*s,cy+y*s);b=np.zeros((N,N),bool)
    for k in(1,-1):b|=seg([f(k*x,y) for x,y in curve((1,0),(11,1),(13,-6),(9,-13),n=16)],np.linspace(w,w*.35,16))
    return b|poly([f(-3.6,-1),f(3.6,-1),f(2.4,6),f(0,14),f(-2.4,6)])|poly([f(-7,3.4),f(7,3.4),f(5.6,6),f(-5.6,6)])
def rod(a,p0,p1,w=4.4,ringed=True):
    metal(a,seg([p0,p1],w),NETH,1.9,spec=.65,seed=5,wear=.16)
def brand_a():
    a=Art();m=mark(39,23,1.42,6)
    rod(a,(8,56),(35,29),5.2);o=disc(8.2,56,6.6)&~disc(8.2,56,3);metal(a,o,NETH,1.6,spec=.65)
    for t in np.linspace(.16,.46,5):x,y=8+27*t+2,56-27*t-2;s=seg([(x-2.6,y-2.6),(x+2.6,y+2.6)],3);a.layer(s,dome(s,1.3),ramp(np.full((N,N),.6),LTH),shadow=.6,spec=.12)
    bk=binary_dilation(m,iterations=11);metal(a,bk,NETH,1.8,seed=6,wear=.16,spec=.5);v=np.clip(inside(m)/2.4,0,1);a.glow(m,HOT,2.4,3.2,.75)
    return a
def brand_b():
    a=Art();d=disc(32,34,25);n=noise(41,1.4,4)
    for x,y,h,w,s in((14,22,19,10,3),(50,22,19,10,8),(24,15,16,10,5),(41,15,16,10,2)):flame(a,x,y,h,w,HOT,s)
    metal(a,rough(d,42,.7,2),NETH,3.4,seed=43,wear=.18,spec=.6);i=disc(32,34,19.6);a.layer(i,-np.minimum(inside(i),1.6)*1.3+n*.12,ramp(.36+n*.12,["140a0a","341816","5c2a20","8a4430"]),spec=.1,shadow=0)
    m=mark(32,33.4,1.2,5.6);a.c[binary_dilation(m,iterations=8)&~m]*=.35;a.glow(m,HOT,2,3.2,.75)
    for k in range(8):x,y=P(32,34,22.4,k*45+22.5);metal(a,disc(x,y,1.5),NETH,1,shadow=.5)
    return a
def brand_c():
    a=Art();m=mark(32,33,1.95,8.4);n=noise(51,1.6,4)
    for x,y,h,w,s in((9.6,20,18,9,3),(54.4,20,18,9,8),(32,30,24,13,5)):flame(a,x,y,h,w,HOT,s)
    a.layer(m,dome(m,4)+n*.12,ramp(.34+n*.1,["180a0a","3c1812","702a1a","a8482a","e08048"]),spec=.3,gain=1.15,shadow=.5)
    i=(inside(m)>1.5)&m;a.glow(i,HOT,3.2,2.2,.6)
    return a
def drop(cx,top,bot,r):
    h=bot-top;return poly(curve((cx,top),(cx+r*.15,top+h*.38),(cx+r*1.35,top+h*.55),(cx+r,bot-r*.8),n=18)+curve((cx+r,bot-r*.8),(cx+r*.8,bot+r*.16),(cx,bot),n=12)+curve((cx,bot),(cx-r*.8,bot+r*.16),(cx-r,bot-r*.8),n=12)+curve((cx-r,bot-r*.8),(cx-r*1.35,top+h*.55),(cx-r*.15,top+h*.38),(cx,top),n=18))
def shine(a,m,parts):
    for q,al in parts:q=q&m;a.c[q]=a.c[q]*(1-al)+al*rgb("fffbe8")
def sap_a():
    a=Art();n=noise(61,1.4,4)
    b=rough(poly([(10,4),(26,2),(40,5),(55,3),(57,12),(51,19),(40,22),(24,22),(12,18),(7,11)]),62,1.1,2);m=drop(32,8,62.5,15.4)|poly(curve((20,16),(32,24),(44,16),n=12)+[(40,12),(24,12)]);
    sapdrop(a,m,11,63);r=np.hypot(xx-32,(yy-46)*1.02);rg=(np.sin(r*1.45)>.72)&m&(r<13)&(r>2);a.c[rg]=a.c[rg]*.72+rgb("b85a08")*.28
    shine(a,m,[(seg(curve((21.6,47),(20.6,38),(27.4,29),n=14),np.linspace(1.2,3.2,14)),.85),(disc(24.6,53.4,1.5),.85),(disc(39,56,1),.6)]);bark(a,b,64,1.45,r=5)
    for x,y,s in((17,17,27),(47,17,25)):q=drop(x,14,s,2.9);sapdrop(a,q,2.4,int(x));shine(a,q,[(disc(x-.8,s-3,.8,1.3),.9)])
    leaf(a,53,6,-30,9,3.2,LF);leaf(a,11,7,205,8,2.9,LF);return a
def sap_b():
    a=Art();b=rough(poly([(4,40),(16,35),(34,38),(50,34),(61,40),(58,52),(44,60),(24,61),(8,54)]),71,1.2,2);bark(a,b,72,1.45,r=6)
    e=poly(curve((6,46),(20,54),(40,55),(58,47),n=16)+[(58,52),(44,60),(24,61),(8,54)])&b;nn=noise(74,1,3);a.c[e]*=.72
    m=rough(poly(curve((12,42),(9,24),(22,20),n=12)+curve((22,20),(25,5),(38,7),n=12)+curve((38,7),(49,9),(46,22),n=12)+curve((46,22),(57,26),(52,42),n=12)+curve((52,42),(32,50),(12,42),n=12)),73,.4,4);m|=seg([(20,42),(19.6,50),(19.6,54)],[7,4.4,5])|disc(19.6,54.6,3,3.6)|seg([(43,42),(43.6,53),(43.6,58)],[8,5,5.4])|disc(43.6,58.4,3.4,4)
    sapdrop(a,m,8,75);shine(a,m,[(seg(curve((15.6,34),(15,26),(24,23.6),n=12),np.linspace(1,2.4,12)),.75),(seg(curve((28,17),(28.6,11),(36,10),n=12),np.linspace(1.2,3.2,12)),.88),(disc(42.4,56.6,1.1,1.7),.95),(disc(18.6,53,.9,1.4),.95),(disc(46,33,1.4),.5),(disc(30,34,1.1),.55)])
    leaf(a,7,44,190,8,3,LF);leaf(a,57,38,-40,9.4,3.2,LF);leaf(a,59,43,10,7,2.6,LF);return a
def sap_c():
    a=Art();n=noise(81,1.3,3);m=disc(32,33,27.5,25.5);m=rough(m,82,1.6,3);bark(a,m,83,.4,r=6)
    w=rough(disc(32,32,22.6,20.6),84,1,3);r=np.hypot((xx-31)/1.08,yy-31)+noise(85,4,2)*.7;a.layer(w,np.sin(r*2)*.25,ramp(.52+np.sin(r*2.0)*.2+n*.05,WOODIN),spec=.05,shadow=0,edge=.6)
    sp=disc(31.6,31,11.4,10.4)|seg([(34,38),(37,48),(36.4,57)],[12,8,8])|disc(36.6,57.6,5.4,5.6)|seg([(25,38),(23.4,46),(23.6,49)],[7,4.6,5])|disc(23.6,49.4,3.2,3.6);sapdrop(a,sp,7,86);rg=(np.sin(r*1.7)>.7)&sp&(r<10);a.c[rg]=a.c[rg]*.74+rgb("b85a08")*.26
    shine(a,sp,[(seg(curve((23.6,31),(23.6,24.6),(31,23),n=12),np.linspace(1,2.8,12)),.85),(disc(34.4,55.4,1.4,2.2),.95),(disc(22.6,48,.9,1.4),.9),(disc(38,33,1.3),.5)]);leaf(a,53,16,-50,9.6,3.4,LF);leaf(a,56,20,-10,8,2.9,LF);return a
G=[("Frenzied Shard","lshard",[("Crackling",shard_a),("Breaking apart",shard_b),("Splintered",shard_c)]),
   ("Infernal Brand","lbrand",[("Branding iron",brand_a),("Branding seal",brand_b),("The mark itself",brand_c)]),
   ("Elder Sap","lsap",[("Hanging drop",sap_a),("Thick sap",sap_b),("Cut from the elder",sap_c)])]
if __name__=="__main__":
    rows=[]
    for label,n,items in G:
        r=[]
        for i,(t,f) in enumerate(items):x=f().im();x.save(O+f"{n}_{'ABC'[i]}.png");r.append((t,x))
        rows.append((label,r))
    sheet(rows,"literal.png")
