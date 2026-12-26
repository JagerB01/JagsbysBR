import warnings;warnings.filterwarnings("ignore")
import sys
from refined import *
from scipy.ndimage import affine_transform
LE=["0a0405","1e0c0c","3c1814","62281c","8c4028","bc6c40"]           # oxblood-brown leather
LK=["050507","101015","1f1d24","35313a","544e58","857d86"]           # blackened iron
PG=["3a2410","7a5830","b89460","e0c890","f6e8c0","fffbe6"]           # old pages
BR=["4a1002","a83404","f07810","ffb838","ffe48c","fffbe0"]           # brew
OG=["1a0a02","4a2408","8c5410","cc8c24","f4cc64","fff4c8"]           # old gold
def warpart(a,ang=0,shx=0,shy=0,s=1):
    """tilt the whole drawing"""
    t=math.radians(ang);R=np.array([[math.cos(t),-math.sin(t)],[math.sin(t),math.cos(t)]])@np.array([[1,shy],[shx,1]])*s;I=np.linalg.inv(R);c=np.array([N/2,N/2]);o=c-I@c
    f=lambda z:affine_transform(z,I,offset=o,order=1)
    al=f(a.a);k=np.maximum(al,1e-3)
    a.c=np.stack([f(a.c[...,i]*a.a) for i in range(3)],-1)/k[...,None];a.e=np.stack([f(a.e[...,i]) for i in range(3)],-1);a.gm=f(a.gm);a.a=(al>.5).astype(float);return a
def leather(a,m,cols=LE,r=2.4,seed=1,tone=.46,h=None,**k):
    n=noise(seed,.8,4);n2=noise(seed+1,4,3);a.layer(m,(dome(m,r) if h is None else h)+n*.14,ramp(np.clip(tone+n*.05+n2*.08-(yy-32)*.0035,0,1),cols),spec=.22,shin=8,gain=1.1,amb=.30,edge=.45,**k)
def glowm(a,m,v,cols=BR,halo=1.0,st=.28,col="ff7a10",clip=None):
    a.c[m]=ramp(np.clip(v,0,.97),cols)[m];a.gm[m]=1;a.e[m]=0;a.a[m]=1;a.e+=(gf(m.astype(float),halo*K)*st)[...,None]*rgb(col)*(~m if clip is None else (clip&~m))[...,None]
def star(a,x,y,r,cols=GD,rot=0,setting=False):
    I=[P(x,y,r if i%2==0 else r*.30,rot-90+i*45) for i in range(8)]
    for i in range(8):q=poly([(x,y),I[i],I[(i+1)%8]]);a.c[q]=rgb(cols[4] if i%2==0 else cols[2]);a.a[q]=1;a.gm[q]=.3;a.e[q]=0
def cauldron(a,cx,cy,w,clip=None,brew=True,bub=((-5,-9,1.5),(1.5,-12,1.1),(5,-8.4,1.7)),bh=3.2):
    """pot seen from the front, w wide"""
    s=w/20;q=lambda x,y:(cx+x*s,cy+y*s)
    for k in(1,-1):
        metal_(a,seg([q(k*5.4,7),q(k*7,13)],np.array([3.4,2])*s),LK,1.2,tone=.5)
        o=disc(*q(k*11.4,-1),2.9*s)&~disc(*q(k*11.4,-1),1.4*s);metal_(a,o,OG,1,tone=.55)
    if brew:
        b=poly([q(-9,-5)]+[q(x,-6-bh*(1-(x/9.2)**2)-.7*math.sin(x*1.5)) for x in np.linspace(-9,9,30)]+[q(9,-5)]);glowm(a,b,.46+.4*np.clip((cy-5.4*s-yy)/(4*s),0,1)+.1*np.sin(xx*1.7),halo=1.5,st=.38,clip=clip)
    m=poly([q(-9.6,-5)]+curve(q(-9.6,-5),q(-13.5,9),q(0,10.6),n=24)+curve(q(0,10.6),q(13.5,9),q(9.6,-5),n=24));metal_(a,m,LK,7*s,tone=.62,seed=71,wear=.12)
    line(a,curve(q(-8.8,-1),q(-9.6,5),q(-5,8),n=14),"c8c0c8",.45,PX*.6,m)
    r=seg([q(-10.2,-5.2),q(10.2,-5.2)],3.1*s);metal_(a,r,OG,1.3,tone=.6);line(a,[q(-9.6,-6.1),q(6,-6.1)],"fff4c8",.8,PX*.55,r)
    star(a,*q(0,2.6),4.6*s)
    if brew:
        for x,y,z in bub:d=disc(*q(x,y),z*s);glowm(a,d,.45+.5*np.clip(((q(x,y)[0]-xx)+(q(x,y)[1]-yy))/(2*z*s)+.4,0,1),halo=.8,st=.2,clip=clip)
        for x,y in((-6.4,3),(7,1)): # runs down the side
            d=seg([q(x,-5),q(x,y)],[1.7*s,1.5*s])|disc(*q(x,y),1.15*s);glowm(a,d,.45+.35*np.clip((yy-cy)/(6*s),0,1),halo=.8,st=.22,clip=m)
def corner(a,x,y,kx,ky,s,cols,seed):
    """gold corner plate with a jewel; kx, ky point into the cover"""
    f=lambda u,v:(x+kx*u*s,y+ky*v*s)
    m=poly([f(0,0),f(12,0)]+curve(f(12,0),f(9.4,3.4),f(7.6,3.4),n=8)+curve(f(7.6,3.4),f(7.4,7.4),f(3.4,7.6),n=10)+curve(f(3.4,7.6),f(3.4,9.4),f(0,12),n=8));metal_(a,m,OG,1.5,tone=.54,seed=seed);line(a,[f(1.6,9),f(1.6,1.6),f(9,1.6)],"4a2408",.55,PX*.5,m);gemf(a,*f(3.7,3.7),2.05*s,cols,6,0,None)
def body(a,x0,y0,x1,y1,dx,dy,cov=LE,seed=1,glow=True):
    """closed book: back cover, page block showing below and right, front cover, ribbed spine"""
    b=poly([(x0+dx,y0+dy),(x1+dx,y0+dy),(x1+dx,y1+dy),(x0+dx,y1+dy)]);leather(a,b,cov,1.6,seed+7,.34)
    pg=poly([(x0+1,y0+2),(x1-1,y0+2),(x1+dx-2,y0+dy+1.6),(x1+dx-2,y1+dy-2),(x0+dx,y1+dy-2),(x0+1,y1-1)]);
    lv=np.where((yy-y1)*dx>(xx-x1)*dy,yy*1.0,xx*1.0);a.layer(pg,np.zeros((N,N)),ramp(np.clip(.56+.24*np.sin(lv*3.2)+noise(seed+3,.9,3)*.06,0,1),PG),spec=0,shadow=.5,edge=.6)
    if glow:
        g=np.exp(-((lv-(np.where((yy-y1)*dx>(xx-x1)*dy,y1+dy*.45,x1+dx*.45)))/.9)**2)*(.75+.25*np.sin((xx+yy)*.8));q=pg&(g>.62);glowm(a,q,.35+.5*g,halo=1.1,st=.32,clip=pg)
    f=poly([(x0,y0),(x1-1,y0),(x1,y0+1),(x1,y1-1),(x1-1,y1),(x0,y1)]);leather(a,f,cov,2.0,seed,shadow=.8);return f
def spine(a,x0,y0,y1,w,dy,cov,seed,n=4):
    s=poly([(x0-w*.5,y0+1),(x0+w*.5,y0),(x0+w*.5,y1),(x0+w*.9,y1+dy),(x0-w*.1,y1+dy-.6),(x0-w*.5,y1-.6)]);h=w*.5*np.sqrt(np.clip(1-((xx-x0)/(w*.62))**2,0,1));leather(a,s,cov,1,seed,.40,h=h)
    for i in range(n):
        y=y0+(y1-y0)*(i+.5)/n;r=poly([(x0-w*.62,y-1.5),(x0+w*.62,y-1.9),(x0+w*.62,y+1.3),(x0-w*.62,y+1.7)]);metal_(a,r,OG,1.2,tone=.5,seed=seed+i,h=h*1.2+dome(r,1.2))
def ribbon(a,x,y,l,k=1):
    m=poly(curve((x-1.9,y),(x-2.6*k,y+l*.5),(x-1+k,y+l),n=10)+[(x+k*1.2,y+l-2.4),(x+3+k,y+l)]+curve((x+3+k,y+l),(x+1.4,y+l*.5),(x+1.9,y),n=10));leather(a,m,["1a0204","4a0a0c","8a1c18","c83c28","f07850","ffc0a0"],1.2,90,.5)
LR=["04100c","0a2a20","14483a","226a54","3e9474","86c8a4"]           # deep green leather, well apart from the red of the Tome
def A_():
    """closed, a large cauldron raised on the cover, one jewel for each world"""
    a=Art();ribbon(a,40,55,10,.8);f=body(a,13,3,51,53,5,5.4,LR,glow=False)
    fr=f&(np.abs(inside(f)-2.7)<.62);a.c[fr]=ramp(np.clip(.74-(xx+yy-60)*.006,0,1),OG)[fr]
    p=poly([(20,9),(45,9),(47.4,11.6),(47.4,45),(45,47.4),(20,47.4),(17.6,45),(17.6,11.6)]);a.layer(p,-dome(p,1.6)*.8,ramp(np.clip(.30+noise(6,1,3)*.05+.34*np.exp(-(((xx-32.4)/13)**2+((yy-19)/9)**2)),0,1),LR),spec=.05,shadow=0,edge=.75)
    cauldron(a,32.4,31.6,25,clip=p,bub=((-5,-10,1.5),(.6,-12.4,1.3),(5.4,-10,1.6)))
    for (x,y,kx,ky,c,s) in((13.4,3,1,1,G_G,81),(51,3,-1,1,G_V,82),(13.4,53,1,-1,G_T,83),(51,53,-1,-1,G_B,84)):corner(a,x,y,kx,ky,.92,c,s)
    spine(a,11.6,3,53,6.4,5.2,LR,40);return warpart(a,8)
def B_():
    """open, the brew and its pot rising out of the pages"""
    a=Art()
    cv=poly([(2,40),(31,47),(33,47),(62,40),(62,56),(33,63),(31,63),(2,56)]);leather(a,cv,LE,2,5,.40)
    for k in(1,-1):
        g=lambda x:32+k*(x-32)
        for i in range(3):
            pg=poly([(g(x),y+3.6-i*1.4) for x,y in curve((32,54),(44,45),(60,48),n=20)+[(60,29.6)]+curve((60,29.6),(44,27),(32,37),n=20)]);n=noise(20+i,1,3)
            a.layer(pg,np.zeros((N,N)),ramp(np.clip(.74-(i<2)*.3-abs(xx-32)*.0-np.exp(-((xx-32)/4.5)**2)*.42+n*.03+(.05 if k<0 else -.06),0,1),PG),spec=0,shadow=.4,edge=.5)
        top=pg
        for j,y in enumerate((36.4,39.4,42.4,45.2)): # writing, left; recipe marks, right
            L_=[(g(x),yy_+ (y-36.4)) for x,yy_ in curve((56.6,33.4),(46,31.6),(36.6,38),n=14)]
            cut=L_[: (14 if j<3 else 9)];line(a,cut,"5a3414",.75,PX*.55,top)
        c=poly([(g(62.6),39),(g(62.6),46.4),(g(56),45.4),(g(58),41)]);metal_(a,poly([(g(63),50.4),(g(63),57),(g(52),59),(g(55),54.4),(g(59),53.6)]),OG,1.3,tone=.55,seed=33)
    # brew welling out of the gutter
    m=poly(curve((21,38),(27,45),(32,51),n=12)+curve((32,51),(37,45),(43,38),n=12)+curve((43,38),(36,32),(32,33),n=8)+curve((32,33),(28,32),(21,38),n=8));m=rough(m,9,1.2,2);a.gm[m]=1;glowm(a,m,.38+.45*np.clip(inside(m)/4,0,1),halo=3,st=.55,clip=a.a>.5)
    for p,w in((curve((30,40),(14,34),(12,20),(20,12),n=24),3.4),(curve((34,40),(52,35),(53,20),(44,11),n=24),3.4),(curve((31,38),(20,30),(22,24),n=16),2.6),(curve((33,38),(45,30),(43,24),n=16),2.6)):s=seg(p,np.linspace(w,.9,len(p)));glowm(a,s,.30+.5*np.clip(inside(s)/1.2,0,1),halo=1,st=.2,clip=a.a>.5)
    cauldron(a,32,21.6,23,bub=((-6,-10,1.6),(1,-13.4,1.3),(6,-10,1.9),(-1.4,-17,.9)),clip=a.a>.5)
    for x,y,c,r in((8.6,24,G_G,3),(55.6,23,G_V,3),(13,9.6,G_T,2.6),(51,8.6,G_E,2.6)):gemf(a,x,y,r,c,4,45,None)
    return a
def C_():
    """closed, the cauldron cut right through the cover so the brew shines out"""
    a=Art();LD=["060410","14102a","282250","463c80","7466b4","b0a4e4"];ribbon(a,40,55,10,.8);f=body(a,13,3,51,53,5,5.4,LD,glow=True)
    # gold steam and vines inlaid round the pot
    I=np.zeros((N,N),bool)
    for k in(1,-1):
        g=lambda x:32.4+k*(x-32.4)
        for q in(curve((35,17),(45,16),(45,6.6),(38.6,9),n=20)+curve((38.6,9),(36.6,11.6),(40,12.4),n=8),curve((43.6,46.6),(49.6,38),(44.8,30),(47,21),n=24),curve((46,36),(42.6,37),(42.6,33.6),n=8),curve((34,48.8),(39,50),(44,46.6),n=10)):I|=seg([(g(x),y) for x,y in q],1.25)
    I&=f;metal_(a,I,OG,.8,tone=.62,seed=19)
    # the window
    q=lambda x,y,s=1.0:(32.4+x*1.18*s,31.6+y*1.18*s)
    def shape(o):
        m=poly([q(-9.6,-5)]+curve(q(-9.6,-5),q(-13.5,9),q(0,10.6),n=24)+curve(q(0,10.6),q(13.5,9),q(9.6,-5),n=24))|seg([q(-10.4,-5.4),q(10.4,-5.4)],3.4)
        for k in(1,-1):m|=seg([q(k*5,8),q(k*6.8,13.4)],[3.6,2.6])
        return binary_dilation(m,iterations=o) if o else m
    rim=shape(9);metal_(a,rim,OG,1.5,tone=.56,seed=22);m=shape(0);n=noise(31,1.6,3)
    glowm(a,m,.20+.52*np.exp(-(((xx-32.4)/9)**2+((yy-33)/9)**2))+n*.05+.07*np.sin(np.hypot(xx-32.4,yy-30)*1.5+n),halo=1.6,st=.45,clip=f)
    r=seg([q(-10.4,-5.4),q(10.4,-5.4)],2.7);glowm(a,r,.80+.1*np.sin(xx*1.3),halo=.3,st=0,clip=f);line(a,[q(-9.4,-3.5),q(9.4,-3.5)],"8c3404",.8,PX*.6,m)
    for x,y,z in((-5.4,-10.4,1.7),(.6,-13,1.3),(6,-10.6,2)):d=disc(*q(x,y),z);glowm(a,d,.55+.4*np.clip((q(x,y)[0]-xx+q(x,y)[1]-yy)/(2*z)+.4,0,1),halo=.9,st=.3,clip=f)
    st=[P(32.4,34.4,6.4 if i%2==0 else 1.9,-90+i*45) for i in range(8)];m2=poly(st);metal_(a,m2,LK,.9,tone=.22);star(a,32.4,34.4,4.6)
    for (x,y,kx,ky,c,s) in((13.4,3,1,1,G_G,81),(51,3,-1,1,G_E,82),(13.4,53,1,-1,G_T,83),(51,53,-1,-1,G_V,84)):corner(a,x,y,kx,ky,.86,c,s)
    spine(a,11.6,3,53,6.4,5.2,LD,40);return warpart(a,8)
X=[("Cauldron on the cover",A_),("Rising from the pages",B_),("Brew shining through",C_)]
if __name__=="__main__":
    out=sys.argv[1] if len(sys.argv)>1 else "/tmp/claude-0/s/566029541852/scratchpad/logo/";F_=ImageFont.load_default(24);im=Image.new("RGBA",(3*480+20,560),(58,58,64,255));d=ImageDraw.Draw(im)
    for i,(t,f) in enumerate(X):
        x=f().im(sat=1.15);x.save(out+f"brew_{i+1}.png");im.alpha_composite(x.crop((8,8,56,56)).resize((480,480),0),(i*480+10,6));im.alpha_composite(x,(i*480+410,470));d.text((i*480+24,505),f"{i+1}. {t}",fill="white",font=F_)
    im.convert("RGB").save(out+"brewbook.png")
