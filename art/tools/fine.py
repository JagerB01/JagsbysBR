import warnings;warnings.filterwarnings("ignore")
import eng
from eng import *
eng.CHUNK=0;eng.BANDS=40
from scipy.ndimage import binary_erosion
PX=1.42 # one finished pixel, in drawing units, at 70% fill
def P(cx,cy,r,a):return (cx+r*math.cos(math.radians(a)),cy+r*math.sin(math.radians(a)))
def line(a,pts,col,al,w=PX*.95,clip=None,add=False):
    m=seg(pts,w)
    if clip is not None:m&=clip
    al=np.asarray(al);a.c[m]=(a.c[m]*(1-al)+rgb(col)*al) if not add else a.c[m]+rgb(col)*al
CR=["020d10","05282b","0a4e4e","148077","3cc4ac","a6f4de","f2fffb"]
def shard(a,B,T,W,seed,cols=CR,dim=1.0,cut=0,vi=None):
    r=np.random.default_rng(seed);(bx,by),(tx,ty)=B,T;Ln=math.hypot(tx-bx,ty-by);ux,uy=(tx-bx)/Ln,(ty-by)/Ln;px,py=-uy,ux
    if px>0:px,py=-px,-py # s=-1 is the lit side
    F=lambda t,s:(bx+ux*Ln*t-px*W*s/2,by+uy*Ln*t-py*W*s/2)
    r1,r2=-.30+r.uniform(-.06,.06),.38+r.uniform(-.06,.06);sl,s1,s2,sr=.70+r.uniform(-.05,.05),.80+r.uniform(-.04,.04),.76+r.uniform(-.04,.04),.60+r.uniform(-.06,.06);bl,b1,b2,br=.05+cut,-.02,.03,.12+cut*.6;wl,wr=.80,.84
    out=[F(1,0),F(sl,-1),F(bl,-wl),F(b1,r1),F(b2,r2),F(br,wr),F(sr,1)];m=poly(out)
    a.layer(m,np.zeros((N,N)),np.zeros((N,N,3)),spec=0,shadow=.75)
    t=((xx-bx)*ux+(yy-by)*uy)/Ln;s=-((xx-bx)*px+(yy-by)*py)*2/W;n=noise(seed+50,1.6,4);v=np.zeros((N,N))
    left=[F(sl,-1),F(bl,-wl),F(b1,r1),F(s1,r1)];mid=[F(s1,r1),F(b1,r1),F(b2,r2),F(s2,r2)];right=[F(s2,r2),F(b2,r2),F(br,wr),F(sr,1)]
    for q,base in((left,.50),(mid,.30),(right,.13)):
        k=poly(q)&m;v[k]=(base+(t-.45)*.34)[k]
        c1,c2=sorted(r.uniform(.16,.66,2));sl1,sl2=r.uniform(-.24,.24,2) # breaks across the plane, each side a different tone
        for c,sk,dv in((c1,sl1,r.uniform(.07,.13)),(c2,sl2,-r.uniform(.07,.13))):k2=k&(t+sk*s>c);v[k2]+=dv
    for q,base in(([F(1,0),F(sl,-1),F(s1,r1)],.84),([F(1,0),F(s1,r1),F(s2,r2)],.56),([F(1,0),F(s2,r2),F(sr,1)],.27)):k=poly(q)&m;v[k]=(base+(t-.85)*.5)[k]
    v=v+n*.028;d=inside(m);a.c[m]=(ramp(np.clip(v,.02,.93),cols)*dim)[m]
    a.fac=v
    for p,col,al in(([F(b1,r1),F(s1,r1)],cols[5],.62),([F(s1,r1),F(1,0)],cols[6],.92),([F(sl,-1),F(s1,r1)],cols[5],.8),([F(s1,r1),F(s2,r2)],cols[4],.7),([F(s2,r2),F(1,0)],cols[4],.6),([F(b2,r2),F(s2,r2)],cols[3],.75),([F(s2,r2),F(sr,1)],cols[3],.7),([F(bl+.05,-wl*.97),F(sl,-.95),F(.985,-.02)],cols[4],.55)):line(a,p,col,al*dim,PX*.8,m)
    a.c[m]*=(.62+.38*np.clip(t*2.6+.2,0,1))[m][:,None] # foot falls into shadow
    return m,F,t,s
def frenzied():
    a=Art();VI=["16042c","4a12a0","8c34f0","cc80ff","f6e0ff"]
    shard(a,(23,55),(8,27),12,3,dim=.80);shard(a,(41,55),(57,30),12,14,dim=.72);shard(a,(26,57),(18,8),12.4,5,dim=.86)
    m,F,t,s=shard(a,(32,63),(36,1),25,21)
    # madness inside: a violet storm deep in the crystal, seen through the planes
    n=noise(77,2.6,4);sw=np.sin(np.hypot((xx-32.6)*1.25,yy-38)*.85-np.arctan2(yy-38,xx-32.6)*2+n*.9);g=np.exp(-(((xx-32.8)/7.8)**2+((yy-38)/15)**2))
    k=np.clip(g*(.30+.42*sw+(a.fac-.3)*1.5),0,.80)*m;a.c=a.c*(1-k[...,None]*.92)+ramp(np.clip(k*.86,0,1),VI)*(k[...,None]*.95);a.gm=np.maximum(a.gm,k);a.e+=(gf(k,1.2*K)*.22)[...,None]*rgb("8c34f0")*m[...,None]
    for p in([(34,20),(31.6,27),(35.4,33),(30.8,40),(34,47),(31.4,54)],[(35.4,33),(40.4,29.6)],[(30.8,40),(25.4,44)],[(34,47),(38.8,50)]):
        w=seg(p,np.linspace(1.5,1,len(p)))&m;a.c[w]=rgb("d9a0ff");a.gm[w]=1;a.e+=(gf(w.astype(float),.8*K)*.30)[...,None]*rgb("8a34ff")*m[...,None]
    for x,y in((31.8,27),(35.2,33),(31,40)):q=disc(x,y,1);a.c[q]=rgb("fdf4ff");a.gm[q]=1
    # dark fractures and the planes catching light again on top
    for p in([(28.6,12),(31.6,17),(29.4,21.6)],[(41,34),(38.4,38),(41.6,42)],[(25,52),(28.4,54.6),(27.6,59)]):line(a,p,"010808",.8,PX*.7,m)
    for p,q in((( .30,-.30),(.80,-.30)),((.80,-.30),(1,0))):line(a,[F(*p),F(*q)],"d8fff2",.75,PX*.7,m)
    for x,y,z,an in((46,12,2.4,20),(50.6,19,1.6,70),(24.6,3.4,1.7,-20)):
        q=poly([P(x,y,z*1.5,an),P(x,y,z,an+90),P(x,y,z*1.2,an+185),P(x,y,z*.9,an+275)]);a.layer(q,dome(q,1.4),ramp(np.full((N,N),.42),CR),shadow=0,spec=.7,shin=10)
    return a
IR=["050407","15121a","2a2630","474250","716b7c","aaa4b4","e4e0ea"];HT=["1a0503","5a0f04","b02c06","f0680e","ffb030","ffe890"]
def infernal():
    a=Art();n=noise(5,1.2,4);n2=noise(6,3,3)
    def iron(m,h,heat=0,tone=.42):
        a.layer(m,h+n*.10,ramp(np.clip(tone+n*.06,0,1),IR),spec=.8,shin=12,gain=1.05,amb=.26,metal=True,edge=.5,shadow=.7)
        if np.ndim(heat):q=np.clip(heat,0,1)*m;a.c=a.c*(1-q[...,None]*.9)+ramp(q,HT)*q[...,None]*(.45+a.c.mean(-1,keepdims=True)*1.5);a.gm=np.maximum(a.gm,q*.8)
    f=lambda x,y:(32+x*1.42,26+y*1.42)
    sh=seg([(32,38),(32,57)],5);iron(sh,dome(sh,2.5)+np.sin(yy*1.5+xx*1.1)*.7,np.clip((46-yy)/9,0,1)*.6)
    for y,w,r in((45.6,10.4,3),(53.4,8.4,2.6)):c=seg([(32-w/2,y),(32+w/2,y)],r);iron(c,dome(c,1.4),tone=.62)
    LT=["0e0503","2a100a","4e2214","78391f","ab6038","dc9c68"];g=poly([(28.4,46.8),(35.6,46.8),(35,52.4),(29,52.4)]);w=np.abs(np.sin(yy*1.5-xx*.5));a.layer(g,dome(g,3)+w*.8,ramp(.40+n*.06+w*.16,LT),spec=.25,gain=1.1,shadow=.6)
    o=disc(32,58.8,4.8)&~disc(32,58.8,2.1);iron(o,dome(o,1.4),tone=.52)
    H=np.zeros((N,N),bool)
    for k in(1,-1):
        H|=seg([f(k*x,y) for x,y in curve((0,2),(13.4,4),(18.4,-5),(12.6,-17.4),n=40)],np.concatenate([np.linspace(8.6,9.4,16),np.linspace(9.4,1.3,24)]))
        H|=seg([f(k*x,y) for x,y in curve((2.4,6.6),(8,9.4),(11.6,8),(13.4,4.6),n=14)],np.linspace(4.6,1.3,14))
    H|=poly([f(0,-10.4),f(3.2,-3),f(4.6,2),f(3.4,8),f(0,15),f(-3.4,8),f(-4.6,2),f(-3.2,-3)])
    heat=np.clip(.55+n2*.15-np.abs(xx-32)*.004,0,1)*np.clip(inside(H)/3.2,.08,1);iron(H,dome(H,4)*1.1,heat*.9)
    M=np.zeros((N,N),bool)
    for k in(1,-1):M|=seg([f(k*x,y) for x,y in curve((2.4,1.5),(12.4,3),(16.8,-5.2),(12.6,-14.4),n=30)],np.linspace(2.5,1.2,30))
    M|=seg([f(0,-6.6),f(0,-3)],[1.4,2])|seg([f(0,3.4),f(0,11)],[2.4,1.4])|(disc(*f(0,0),3.9)&~disc(*f(0,0),1.9))|seg([f(-3.4,6),f(3.4,6)],1.6)
    rim=binary_dilation(M,iterations=6)&H&~M;a.c[rim]*=.36;v=np.clip(inside(M)/1.0,0,1);a.c[M]=ramp(.40+.54*v+n*.04,HT)[M];a.gm[M]=1;a.e[M]=0;a.e+=(gf(M.astype(float),1.1*K)*.30)[...,None]*rgb("ff5a0c")
    for k in(1,-1):line(a,[f(k*x,y) for x,y in curve((8.6,-.6),(12,-1.6),(14.4,-6),(11.8,-14),n=20)],"c8c0cc",.35 if k>0 else .75,PX*.55,H&~M)
    for k in(1,-1):r=disc(*f(k*7.4,-.2+.0),1.0);
    return a
AM=["1c0602","4a1404","8a3206","cc640c","f49a20","ffd060","fff6cc"];BK=["0c0403","260c08","481a10","74301c","a85434","dc9068"];GR=["04140a","0c3818","1e6a2c","48a43c","9ade68","e4ffb8"]
def bark_(a,pts,w,seed):
    m=seg(pts,w);n=noise(seed,1,4);L_=np.zeros((N,N));best=np.full((N,N),1e9);acc=0
    for (x0,y0),(x1,y1) in zip(pts,pts[1:]):
        d=math.hypot(x1-x0,y1-y0);t=np.clip(((xx-x0)*(x1-x0)+(yy-y0)*(y1-y0))/d**2,0,1);q=(xx-x0-t*(x1-x0))*-(y1-y0)/d+(yy-y0-t*(y1-y0))*(x1-x0)/d;e=np.hypot(xx-x0-t*(x1-x0),yy-y0-t*(y1-y0));k=e<best;best=np.where(k,e,best);L_=np.where(k,q+np.sin((acc+t*d)*.5)*.5,L_);acc+=d
    g=np.abs(np.sin(L_*1.5+n*.45))**.6;a.layer(m,dome(m,max(max(w)/2,1))+g*.75+n*.1,ramp(.16+g*.36+n*.07,BK),spec=.1,gain=1.15,amb=.3,edge=.55,shadow=.75);return m
def leaf_(a,x,y,an,l,w):
    c,s=math.cos(math.radians(an)),math.sin(math.radians(an));F=lambda t,k:(x+c*l*t-s*w*k,y+s*l*t+c*w*k);m=poly(curve(F(0,0),F(.35,-1.3),F(1,0),n=12)+curve(F(1,0),F(.35,1.3),F(0,0),n=12));up=((xx-x)*-s+(yy-y)*c)<0
    a.layer(m,dome(m,1.2),np.where(up[...,None],ramp(np.full((N,N),.62),GR),ramp(np.full((N,N),.32),GR)),spec=.2,shadow=.6,edge=.5);line(a,[F(.05,0),F(.92,0)],"c8f490",.65,PX*.6,m)
def elder():
    a=Art();n=noise(3,3.2,4);n1=noise(4,1.3,4)
    # drop
    m=poly(curve((32,9),(34,22),(52.6,31),(50.6,46),n=26)+curve((50.6,46),(48.6,62.6),(32,62.6),n=20)+curve((32,62.6),(15.4,62.6),(13.4,46),n=20)+curve((13.4,46),(11.4,31),(30,22),(32,9),n=26))
    a.layer(m,np.zeros((N,N)),np.zeros((N,N,3)),spec=0,shadow=0);d=np.clip(inside(m)/17,0,1);ax,ay=(xx-32)/19,(yy-44)/19
    v=.16+.30*np.clip(d*1.5,0,1)+.40*np.exp(-(((xx-36.5)/9.5)**2+((yy-51)/8.5)**2))-.16*np.clip((30-yy)/16,0,1)+n*.045;v-=.20*np.exp(-((inside(m))/1.6))
    # old growth rings and strands of darker resin caught in it
    r=np.hypot((xx-33),(yy-41)*.92)+n*1.3;rings=np.clip(np.sin(r*1.36)*2.2-1.1,0,1)*(r<17)*(r>2.6);v-=rings*.13;v+=np.clip(np.sin(r*1.36+.9)*2.6-1.8,0,1)*(r<17)*(r>2.6)*.10;st=np.clip(np.abs(np.sin((xx*.55+yy*.22)+n*1.6)),0,1)**9;v-=st*.12*(yy<44);v+=n1*.018
    a.c[m]=ramp(np.clip(v,0,.92),AM)[m];a.gm[m]=np.clip(v*1.2-.2,0,1)[m]
    # trapped seed glowing at the heart, bubbles
    s=disc(33,41,3.1,4.2);a.c[s]=ramp(np.clip(.5+dome(s,3)*.12-(xx-33+yy-41)*.05,0,1),["2a0c04","5c220a","9a4414","dc8c3c","ffd88c"])[s];a.c[(binary_dilation(s,iterations=7)&~s)&m]*=.62;line(a,[(33,37.4),(32.6,44.6)],"2a0c04",.7,PX*.55,s)
    for x,y,q in((41.4,37,1.5),(24.6,50.6,1.3),(43.4,46,1.1),(27,34,1),(38,56.6,1.2)):o=disc(x,y,q);a.c[o&~disc(x+.35,y+.35,q*.55)]=a.c[o&~disc(x+.35,y+.35,q*.55)]*.35+rgb("ffe08a")*.65
    # crisp reflections
    h=seg(curve((18.2,46),(16.6,36),(25.6,27.4),n=18),np.linspace(.9,2.7,18))&m;a.c[h]=a.c[h]*.12+rgb("fff8dc")*.88;line(a,curve((21.6,46.6),(20.8,39.6),(26.8,32.4),n=14),"ffc860",.55,PX*.7,m);line(a,curve((30,60.2),(43,60.4),(48.4,49.6),n=16),"ffd878",.8,PX*.85,m);q=disc(20.2,51.8,1.2,1.7);a.c[q]=rgb("fff8dc")
    # redwood holding it: a broken branch and roots clasping the drop
    bark_(a,curve((14,14),(10,28),(7.4,42),(17.4,55),n=22),np.linspace(6.6,2,22),20);bark_(a,curve((50,13),(55,26),(57.6,38),(50,51.6),n=22),np.linspace(6.6,2,22),21)
    bark_(a,curve((3.6,13),(18,8.4),(40,10.6),(60.6,5),n=24),np.concatenate([np.linspace(6,11,12),np.linspace(11,7,12)]),22);bark_(a,curve((33,12),(38.6,20),(35,25),(39.6,31),n=16),np.linspace(5.4,1.3,16),23);bark_(a,curve((27.6,12),(24.6,19),(27,23.6),n=10),np.linspace(4.6,1.3,10),24)
    e=disc(60,5.4,2.9,3.7);a.layer(e,dome(e,1),ramp(.5+np.sin(np.hypot(xx-60,yy-5.4)*3.4)*.2,["4a200c","8a4a20","cc8a48","f4cc8c"]),shadow=.3,spec=.05)
    # sap still running down the bark
    for x,y0,y1,w in((21.6,13,20.6,2.5),(46.6,11.6,18,2.2)):
        q=seg([(x,y0),(x,y1)],[w*.7,w])|disc(x,y1,w*.72,w*.9);a.layer(q,dome(q,1.3),ramp(np.clip(.38+(yy-y0)*.05,0,.8),AM),shadow=.6,spec=.6);a.gm[q]=.5;line(a,[(x-.5,y1-1),(x-.5,y1+.4)],"fff8dc",.9,PX*.6,q)
    leaf_(a,9,11,-128,9.6,3.2);leaf_(a,13,9.6,-74,8.2,2.8);leaf_(a,47,7.4,-62,8.6,2.9);return a
X=[("Frenzied Shard",frenzied),("Infernal Brand",infernal),("Elder Sap",elder)]
if __name__=="__main__":
    F_=ImageFont.load_default(22);R_="/home/claude/minescape/MineScape/RP/textures/items/relic_";im=Image.new("RGBA",(3*470+20,960),(58,58,64,255));d=ImageDraw.Draw(im)
    for i,(t,f) in enumerate(X):
        x=f().im();x.save(O+f"fine_{i}.png");im.alpha_composite(x.resize((448,448),0),(i*470+10,0));im.alpha_composite(x,(i*470+380,384));d.text((i*470+150,424),t,fill="white",font=F_)
    for i,n in enumerate(("distracting_gleam","last_ember","red_widows_brooch")):im.alpha_composite(Image.open(R_+n+".png").convert("RGBA").resize((448,448),0),(i*470+10,470));
    d.text((14,926),"Your relics, same zoom",fill="white",font=F_);im.convert("RGB").save(O+"fine.png")
