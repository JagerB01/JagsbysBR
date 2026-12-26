import warnings;warnings.filterwarnings("ignore")
from fine import *
from sig import horn
G_A=["2a0e02","6a2c04","b8640c","f0a42c","ffe08a","fffbe8"];G_G=["031a08","0a4418","1a8430","4cc84c","b0f68c","f6ffe8"];G_T=["021e20","064a4c","0c8c88","34ccbc","a0f6e4","f4fffc"];G_B=["060c34","12308c","2a66dc","62aaff","bce4ff","f8fdff"];G_E=["2c0402","781004","d03408","ff7a18","ffcc58","fff8dc"];G_V=["140430","4412a0","8a34ee","c88cff","f0dcff","ffffff"]
BZ=["0c0502","2c1408","5a3014","945a26","cc9450","f6d898"];GD=["1c0c02","4e2a08","946010","d49c2c","f8d878","fffae0"];SL=["07070d","14151f","272a3a","424759","676e82","9ca4b6"]
def gemf(a,cx,cy,r,cols,sides=6,rot=0,setting=GD,sy=1.0,tone=0):
    if setting is not None:
        s=poly([P(cx,cy,r+1.9,rot+i*360/sides) for i in range(sides)]) if sides<8 else disc(cx,cy,r+1.9);metal_(a,s,setting,1.3)
    O_=[P(cx,cy,r,rot+i*360/sides) for i in range(sides)];I=[P(cx,cy,r*.54,rot+i*360/sides) for i in range(sides)];m=poly(O_);a.layer(m,np.zeros((N,N)),np.zeros((N,N,3)),spec=0,shadow=.5)
    for i in range(sides):
        j=(i+1)%sides;t=rot+(i+.5)*360/sides;v=.40+.34*math.cos(math.radians(t+128));q=poly([O_[i],O_[j],I[j],I[i]])&m;a.c[q]=ramp(np.full((N,N),np.clip(v+tone,.04,.95)),cols)[q]
    q=poly(I);a.c[q]=ramp(np.clip(.40+((xx-cx)+(yy-cy))/r*.24+tone,0,.9),cols)[q]
    for i in range(sides):
        t=rot+i*360/sides;line(a,[I[i],I[(i+1)%sides]],cols[4],.50 if math.cos(math.radians(t+158))>0 else .18,PX*.55,m)
    h=disc(cx-r*.36,cy-r*.40,max(.8,r*.17));a.c[h]=rgb(cols[5]);a.gm[m]=.75;a.e[m]=0;return m
def metal_(a,m,cols,r=1.6,h=None,tone=.44,seed=3,wear=.07,spec=.85,**k):
    n=noise(seed,1.2,4);h=dome(m,r) if h is None else h;a.layer(m,h+n*.09,ramp(np.clip(tone+n*wear,0,1),cols),spec=spec,shin=12,gain=1.08,amb=.26,metal=True,edge=.5,shadow=.7,**k)
def rock(a,m,cols,seed,h,tone=.38,amp=.13,fac=True,box=(4,60),cnt=26):
    """stone broken into small planes instead of a soft surface"""
    n=noise(seed,1.0,4);n2=noise(seed+1,3.2,3)
    if fac:
        r=np.random.default_rng(seed);Q=r.uniform(box[0],box[1],(cnt,2));D=np.stack([np.hypot(xx+n2*1.3-q[0],yy+n*.7-q[1]) for q in Q]);o=np.argsort(D,0)[:2];tl=r.uniform(-1,1,cnt)[o[0]];gx,gy=r.uniform(-.16,.16,(2,cnt));h=h+(xx-Q[o[0],0])*gx[o[0]]+(yy-Q[o[0],1])*gy[o[0]];gap=np.take_along_axis(D,o[1:2],0)[0]-np.take_along_axis(D,o[:1],0)[0]
    else:tl=n2;gap=np.full((N,N),9.)
    a.layer(m,h+n*.16,ramp(np.clip(tone+tl*.10+n*amp*.6,0,1),cols),spec=.16,gain=1.15,amb=.30,edge=.5,shadow=.7);e=m&(gap<.55);a.c[e]*=.62;return n,n2
def tri(k,up=True,cx=32,cy=37,R=33):
    s=1 if up else -1;V=[(cx,cy-s*R*k),(cx+R*.90*k,cy+s*R*.62*k),(cx-R*.90*k,cy+s*R*.62*k)];o=[]
    for i in range(3):
        p,c,q=V[i-1],V[i],V[(i+1)%3];f=.12;A=(c[0]+(p[0]-c[0])*f,c[1]+(p[1]-c[1])*f);B=(c[0]+(q[0]-c[0])*f,c[1]+(q[1]-c[1])*f);o+=curve(A,c,B,n=8)
    return poly(o),V
def sigil():
    a=Art();m,V=tri(1);metal_(a,m,BZ,2.2,tone=.46,seed=11,wear=.10);i,_=tri(.80);g1,_=tri(.905);g2,_=tri(.885);gr=g1&~g2;a.c[gr]*=.30
    # notched frame: engraved ticks along each side
    for k in range(3):
        p,q=V[k],V[(k+1)%3]
        for t in np.linspace(.24,.76,9):
            x,y=p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t;cx,cy=32,37;d=math.hypot(cx-x,cy-y);u=((cx-x)/d,(cy-y)/d);s=seg([(x+u[0]*.6,y+u[1]*.6),(x+u[0]*2.2,y+u[1]*2.2)],PX*.6)&m;a.c[s]*=.38
    a.layer(i,np.zeros((N,N)),np.zeros((N,N,3)),spec=0,shadow=0);cr=np.zeros((N,N),bool)
    for p in([(32,20),(30,25),(33,29)],[(16,50),(21,47),(23,43)],[(48,50),(43,47),(42,42)]):cr|=seg(p,[1.1,.9,.4])
    rock(a,i,SL,14,-gf((~i).astype(float),1.2*K)*-3-gf(cr.astype(float),.2*K)*1.4,tone=.34);a.c[i]*=(1-.55*np.exp(-inside(i)/1.5))[i][:,None]
    # triquetra, thin and properly woven
    L_=[];C_=(32,40.6);S=4.9
    for q in np.linspace(0,2*math.pi,241):L_.append((C_[0]+(math.sin(q)+2*math.sin(2*q))*S,C_[1]-(math.cos(q)-2*math.cos(2*q))*S,-math.sin(3*q)))
    segs=[(L_[k:k+13],np.mean([p[2] for p in L_[k:k+13]])) for k in range(0,240,12)]
    for pts,z in sorted(segs,key=lambda s:s[1]):
        pt=[p[:2] for p in pts];sh=seg(pt,4.2)&i;a.c[sh]*=.30;w=seg(pt,2.7);metal_(a,w,GD,1.3,tone=.52,seed=16);
    for pts,z in segs:
        pt=[(p[0]-.45,p[1]-.45) for p in pts];lit=pts[len(pts)//2];line(a,pt,"fff2bc",.55 if (lit[0]+lit[1])<75 else .20,PX*.42)
    gemf(a,32,40.6,2.7,G_V,6,30,None)
    for (x,y),c,ro in(((32,16),G_A,30),((15.4,51.4),G_G,0),((48.6,51.4),G_T,0)):gemf(a,x,y,4.7,c,6,ro,BZ)
    metal_(a,disc(32,3.6,3.7)&~disc(32,3.4,1.5),BZ,1.1,tone=.6);line(a,[(V[2][0]+5,V[2][1]-6),(V[0][0]-3.4,V[0][1]+7)],"ffe6b0",.75,PX*.6,m&~i);line(a,[(V[0][0]+3.2,V[0][1]+9),(V[1][0]-6.4,V[1][1]-6)],"d89a58",.55,PX*.6,m&~i);line(a,[(V[2][0]+9,V[2][1]-1.6),(V[1][0]-9,V[1][1]-1.6)],"d89a58",.45,PX*.6,m&~i);return a
def crest():
    a=Art();m,V=tri(1,False,32,28)
    for s in(1,-1):
        g=lambda x:32+s*(x-32);horn(a,1,[(g(x),y) for x,y in curve((54,12),(64,9),(63,-3),(55,-4.6),n=18)],np.linspace(6.6,1.1,18),IR[1:])
        for p,w in((curve((50,30),(57,29),(61,33.6),n=10),4.4),(curve((42,45),(48,46),(50.6,51.6),n=10),3.8),(curve((40,9),(43,3),(41.4,-1.4),n=10),4)):horn(a,1,[(g(x),y) for x,y in p],np.linspace(w,.9,10),IR[1:])
    horn(a,1,curve((32,9),(32,3),(32,-5),n=8),np.linspace(5,.9,8),IR[1:])
    metal_(a,m,IR,2.4,tone=.40,seed=21,wear=.10);i,_=tri(.79,False,32,28);g1,_=tri(.90,False,32,28);g2,_=tri(.88,False,32,28);a.c[g1&~g2]*=.28
    a.layer(i,np.zeros((N,N)),np.zeros((N,N,3)),spec=0,shadow=0);C1=[[(21,14),(24,18),(22,22)],[(43,14),(40,18),(42.6,22)],[(29,38),(32,42),(30,46)],[(36,39),(35,43)]];cr=np.zeros((N,N),bool)
    for p in C1:cr|=seg(p,np.linspace(1.4,.7,len(p)))
    rock(a,i,["060408","130d17","261c2c","403248","64526c","9484a0"],24,-gf(cr.astype(float),.2*K)*1.4,tone=.32);a.c[i]*=(1-.6*np.exp(-inside(i)/1.6))[i][:,None]
    cr&=i;a.c[cr]=rgb("f0600c");a.gm[cr]=1;a.e+=(gf(cr.astype(float),.9*K)*.30)[...,None]*rgb("ff5a0c")*i[...,None]
    # the eye: iron lids over a burning iris
    lid=poly(curve((17.6,25.6),(32,9),(46.4,25.6),n=20)+curve((46.4,25.6),(32,42),(17.6,25.6),n=20));metal_(a,lid,IR,2,tone=.42,seed=25);e=poly(curve((20.6,25.6),(32,13.6),(43.4,25.6),n=20)+curve((43.4,25.6),(32,37.4),(20.6,25.6),n=20));r=np.hypot(xx-32,yy-25.6);an=np.arctan2(yy-25.6,xx-32);n=noise(7,.7,2)
    v=.16+.62*np.exp(-((r-3.9)/2.6)**2)+.13*np.sin(an*19+n*1.4)*(r>2.2)-np.clip((r-6.4)/7,0,.4);v*=(.35+.65*np.clip(inside(e)/1.8,0,1));a.c[e]=ramp(np.clip(v,0,.95),HT)[e];a.e[e]=0;a.gm[e]=1;sl=poly(curve((32,17.6),(34.5,25.6),(32,33.6),n=12)+curve((32,33.6),(29.5,25.6),(32,17.6),n=12));a.c[sl]=rgb("070204");a.c[disc(28.9,21.9,.95)]=rgb("fff4dc");a.e+=(gf(e.astype(float),1.3*K)*.10)[...,None]*rgb("ff5a0c")*(~e)[...,None]
    for (x,y),c,ro in(((11.4,14.2),G_B,0),((52.6,14.2),G_G,0),((32,50.6),G_E,30)):gemf(a,x,y,4.5,c,6,ro,IR)
    line(a,[(12,8.6),(52,8.6)],"d8d2e0",.7,PX*.6,m&~i);line(a,[(5,14.4),(28.6,55)],"b8b0c4",.45,PX*.5,m&~i);return a
def hymn():
    a=Art();ST=["08090e","181b25","2f3443","4e5567","78819a","b4bcd0"]
    m=rough(poly([(14,60),(12.6,40),(11,21),(14.6,9),(24,3.6),(36,2.4),(47,7),(52.4,17),(53,33),(50.6,47),(52,59),(40,62),(26,61)]),31,.7,2.6)
    chip=poly([(46,3),(56,3),(56,18),(51,13)])|poly([(8,44),(14.6,47),(12,56),(8,58)]);m&=~chip;h=np.minimum(inside(m),4.4)*1.05
    fr=m&(np.abs(inside(m)-3.4)<.42);nt=np.zeros((N,N),bool)
    def note(x,y,up=9,flag=False):
        o=disc(0,0,0);c,s=math.cos(-.4),math.sin(-.4);u,v=(xx-x)*c+(yy-y)*s,-(xx-x)*s+(yy-y)*c;q=(u/2.5)**2+(v/1.75)**2<=1;q|=seg([(x+2.1,y-.5),(x+2.1,y-up)],PX*.72)
        if flag:q|=seg(curve((x+2.1,y-up),(x+3.4,y-up+3),(x+5.4,y-up+4.6),n=8),np.linspace(1.6,.8,8))
        return q
    nt|=note(19.4,29,9.4,True)|note(30,28.6,9.6)|note(39.4,26.6,9.6)|seg([(32.1,19.2),(41.5,17.2)],1.9)
    nt|=note(20,52.6,9.6)|note(29.2,50.8,9.6)|seg([(22.1,43.2),(31.3,41.4)],1.9)|note(39.6,51.8,9.6,True)
    sun=disc(31.6,10.4,2)
    for t in range(0,360,45):sun|=seg([P(31.6,10.4,3.4,t),P(31.6,10.4,5.3,t)],PX*.6)
    ck=seg([(52,35),(46,36.6),(42,33.8),(35,37),(29,34),(21,37.4),(12,35)],[1.5,1.3,1.1,1.3,1,1.2,1.4])|seg([(35,37),(36.4,44),(34.6,50),(36,56),(35,62)],[1.3,1.1,.9,1,1.2])
    rock(a,m,ST,33,h-gf(fr.astype(float),.25*K)*1.1-gf((nt|sun).astype(float),.25*K)*1.9-gf(ck.astype(float),.2*K),tone=.40,cnt=30)
    ed=binary_dilation(nt|sun,iterations=5)&m&~(nt|sun);a.c[ed]*=.34;q=(nt|sun)&m;v=np.clip(inside(q)/1.1,0,1);a.c[q]=ramp(.52+.36*v,GD)[q];a.gm[q]=1;a.e[q]=0;a.e+=(gf(q.astype(float),1.2*K)*.20)[...,None]*rgb("ffa020")*m[...,None]
    ck&=m;metal_(a,ck,GD,.7,tone=.5,seed=35);line(a,[(15,13),(24,5.4),(37,4.2)],"dfe6f6",.6,PX*.6,m);line(a,[(13,22),(14.4,40)],"b4bcd0",.45,PX*.5,m);return a
def ember():
    a=Art();n=noise(41,1.3,4);n2=noise(42,3,3)
    for x,y,h,w,s in((24,20,16,9,3),(41,19,17,9,8),(32.4,20,24,14,5)):
        X=(xx-x)/w*2+n2*.13*(y-yy)/h*2+.35*np.sin((y-yy)/h*5+s)*(y-yy)/h;Y=(y-yy)/h;pr=np.where((Y>0)&(Y<1),np.sqrt(np.clip(Y*7,0,1))*np.clip(1-Y,0,1)**.75*1.25,0);v=np.clip(pr-np.abs(X),0,1);f=v>0;a.c[f]=ramp(np.clip(v*1.05+.10-Y*.32,0,.92),["3a0602","8a1604","dc4408","ff8c1c","ffd060","fff4c4"])[f];a.a[f]=1;a.gm[f]=1;a.e[f]=0
    # cooled crust over a molten heart: dark plates, thin fire between
    m=rough(disc(32,33,17.6),43,1.0,2.6);PT=np.zeros((N,N),bool)
    # one deep split with branches, hottest where they meet
    for p,w0,w1 in(([(25,16),(28.6,22),(26.8,27.4),(31.4,32.6),(30,38.4),(34.8,43),(33.6,50)],1.7,1.5),([(31.4,32.6),(37.6,30.4),(41,33.4),(49,30.6)],2.3,.9),([(30,38.4),(23.6,38),(20.4,42.4),(15,42)],2.1,.9),([(37.6,30.4),(38.4,23.4),(43.4,19)],1.5,.8),([(26.8,27.4),(20.6,26.6),(16,29.6)],1.5,.8),([(34.8,43),(41,42.6),(44.6,46)],1.6,.8)):PT|=seg(p,np.linspace(w0,w1,len(p)))
    PT|=poly([(28.4,31.4),(33,28.6),(37,31.4),(35.4,36),(31.4,40.4),(27.4,37.6)]);c=warp(PT,44,.35,1.3)&m
    h=dome(m,15)-gf(c.astype(float),.35*K)*2.2;rock(a,m,["0a0506","1e1314","382325","5a3a38","84584e","b88a78"],46,h,tone=.38,amp=.10,cnt=30)
    ht=np.exp(-(((xx-31.6)/9)**2+((yy-35)/9)**2));v=np.clip(inside(c)/1.7,0,1);a.c[c]=ramp(np.clip(.20+.34*v+.46*ht,0,.93),["5a0c02","b42c04","f4640c","ffa42c","ffe080","fff8d8"])[c];a.gm[c]=1;a.e[c]=0;a.e+=(gf(c.astype(float),1.2*K)*.26)[...,None]*rgb("ff4a08")*(m&~c)[...,None]
    # iron claws closing over it
    for s in(1,-1):
        g=lambda x:32+s*(x-32)
        horn(a,1,[(g(x),y) for x,y in curve((35,57.6),(57,57),(59.6,31),(44.6,17.4),n=30)],np.concatenate([np.linspace(7.6,6.4,14),np.linspace(6.4,1.1,16)]),IR[1:])
        line(a,[(g(x)-.9,y-.9) for x,y in curve((38,56),(56,55),(58,32),(46.6,19.6),n=22)],"d8d2e0",.55 if s<0 else .28,PX*.5)
    b=poly([(21,53.6),(43,53.6),(46,58),(41,62.6),(23,62.6),(18,58)]);metal_(a,b,IR,2.2,tone=.44,seed=47);line(a,[(21.4,55),(42.6,55)],"d8d2e0",.6,PX*.55,b);gemf(a,32,58.2,2.9,G_E,6,0,None);return a
def soul():
    a=Art();SB=["03061c","0a1344","162c84","2c58c4","62a0f0","b4e2ff","f4fcff"];n=noise(51,1.4,4);n2=noise(52,3,3)
    B=curve((32,2),(47,2.6),(50,22),n=16)+curve((50,22),(57.6,32),(54.6,46),n=12)+[(58,60.6)]+curve((58,60.6),(52,57),(49.6,51.6),n=6)+[(47.4,62.6)]+curve((47.4,62.6),(42,57.4),(40,51.6),n=6)+[(34.6,63.4)]+curve((34.6,63.4),(31,58),(30,53),n=6)+[(22.6,62.4)]+curve((22.6,62.4),(20.6,57),(17,51.4),n=6)+[(6.6,60)]+curve((6.6,60),(11,53),(9.6,45),n=6)+curve((9.6,45),(6.4,32),(14,22),n=12)+curve((14,22),(17,2.6),(32,2),n=16)
    m=poly(B);fo=[curve((17,20),(11,36),(12.6,55),n=16),curve((22,30),(18,42),(21,58),n=16),curve((27.6,39),(27.6,48),(31.6,60),n=16),curve((37,39),(38,48),(38.6,57),n=16),curve((42.6,30),(46,42),(46,58),n=16),curve((47.4,20),(53,36),(53,55),n=16)];fd=sum(gf(seg(p,np.linspace(1.2,3,16)).astype(float),.55*K) for p in fo)
    a.layer(m,dome(m,9)-fd*2.4+n*.14,ramp(np.clip(.50-(yy-6)/115+n*.05-fd*.26,.03,.9),SB),spec=.2,gain=1.12,amb=.34,edge=.45,shadow=0)
    for k,p in enumerate(fo):line(a,[(x-1.7,y) for x,y in p],"a8dcff",.62-.09*k,PX*.55,m)
    for p in(curve((14.6,24),(17.4,5),(31,3.8),n=16),):line(a,p,"f0fbff",.85,PX*.75,m)
    # hood opening, a second cloth edge inside it
    f1=poly(curve((32,8),(45,9),(44.6,25),n=14)+curve((44.6,25),(42,38),(32,41),n=14)+curve((32,41),(22,38),(19.4,25),n=14)+curve((19.4,25),(19,9),(32,8),n=14));a.layer(f1,dome(f1,1.6),ramp(np.clip(.36-(xx-32)*.012+n*.04,0,1),SB),spec=.2,shadow=.5);f=poly([(32+(x-32)*.80,24.4+(y-24.4)*.84) for x,y in curve((32,8),(45,9),(44.6,25),n=14)+curve((44.6,25),(42,38),(32,41),n=14)+curve((32,41),(22,38),(19.4,25),n=14)+curve((19.4,25),(19,9),(32,8),n=14)]);a.c[f]=ramp(np.clip(.10+(yy-14)/150,0,1),["020208","0a0826","1c1658"])[f];a.e[f]=0
    line(a,curve((20.6,26),(19.6,11),(31,9),n=14),"b4e2ff",.8,PX*.6,m)
    for s in(1,-1):
        e=poly(curve((32+s*2,23.6),(32+s*5.4,17.4),(32+s*8.8,22.6),n=9)+curve((32+s*8.8,22.6),(32+s*5.4,26.4),(32+s*2,23.6),n=9));v=np.clip(inside(e)/1.7,0,1);a.c[e]=ramp(v,["7a1470","e048c8","ffa4f0","fff4ff"])[e];a.gm[e]=1;a.e+=(gf(e.astype(float),1*K)*.34)[...,None]*rgb("d030c0")*(f&~e)[...,None]
        t=seg(curve((32+s*5.6,25.6),(32+s*7,31),(32+s*5.6,38),(32+s*6.6,45),n=20),np.linspace(1.1,1.7,20));a.c[t]=ramp(np.clip((yy-24)/24,0,1),["5cc0ff","b8ecff","ffffff"])[t];a.gm[t]=.9;q=disc(32+s*6.6,46.4,1.5,2.1);a.c[q]=rgb("f4fdff");a.gm[q]=.9;a.e+=(gf((t|q).astype(float),.9*K)*.20)[...,None]*rgb("4090ff")*m[...,None]
    # clasp
    for s in(1,-1):metal_(a,seg(curve((32+s*2,43.4),(32+s*9,44.4),(32+s*14,36),n=14),1.7),IR,.8,tone=.6,seed=55)
    gemf(a,32,44.4,2.9,["2a0428","78106c","d034b8","ff90ec","ffdcfa","ffffff"],4,0,IR,1);return a
def root():
    a=Art();n=noise(61,1.2,4);n2=noise(62,3,3)
    # the living heartwood seed, glowing through the grip
    b=disc(32,33,16.4);a.c[disc(32,33,19)]=rgb("020603");a.a[disc(32,33,19)]=1;r=np.hypot(xx-31,yy-33)
    v=.10+.78*np.exp(-(r/8.4)**2)+n2*.05+.10*np.clip(np.sin(np.arctan2(yy-33,xx-31)*9+n*1.1+r*.2),0,1)*np.exp(-(r/12)**2);a.c[b]=ramp(np.clip(v,0,.95),["020c04","08300e","127024","3cc43c","b0f870","faffdc"])[b];a.gm[b]=np.clip(v*1.3,0,1)[b]
    T=[(curve((7,60),(4,36),(18,22),(40,17),n=40),3,8,3.4,1),(curve((58,58),(62,40),(47,44),(17,50),n=40),3,8,3.4,2),(curve((57,5),(60,24),(52,36),(40,52),(28,60),n=44),2,7.6,4,3),(curve((8,8),(12,24),(20,38),(22,60),n=40),2,7.2,4,4),(curve((14,38),(28,36),(38,29),(57,30),n=36),2.6,5.4,1.2,5)]
    for p,w0,w1,w2,s in T:
        k=len(p)//2;w=np.concatenate([np.linspace(w0,w1,k),np.linspace(w1,w2,len(p)-k)]);sh=seg(p,w+2.6);a.c[sh]*=.22;m=bark_(a,p,w,60+s)
        under=gf(b.astype(float),2.6*K)*np.exp(-(r/17)**2);a.e+=(under*.10)[...,None]*rgb("3cc43c")*m[...,None]
        q=[]
        for (x0,y0),(x1,y1),W in zip(p,p[1:],w):
            d=math.hypot(x1-x0,y1-y0) or 1;nx,ny=-(y1-y0)/d,(x1-x0)/d
            if nx+ny>0:nx,ny=-nx,-ny
            q.append((x0+nx*W*.30,y0+ny*W*.30))
        line(a,q[4:-4],"e0a070",.50,PX*.5,m)
        for i in range(6,len(p)-4,9):
            (x,y),(u,z)=p[i],p[i+1];an=math.degrees(math.atan2(z-y,u-x))+(-90 if (i//9+s)%2 else 90);t=poly([P(x,y,1.9,an-90),P(x,y,w[i]/2+4.4,an+16),P(x,y,1.9,an+90)]);a.layer(t,dome(t,1),ramp(np.full((N,N),.66),BK),shadow=.5,spec=.4,edge=.4)
    for x,y,an in((57,6,-120),(8,9,-60),(56,30,-24),(40,17,-30),(8,58,150),(57,57,20)):leaf_(a,x,y,an,8.4,2.8)
    return a
X6=[("Triarch Sigil",sigil,"triarch_sigil"),("Abyssal Crest",crest,"abyssal_crest"),("Hymn of Renewal",hymn,"hymn_of_renewal"),("Ruinous Ember",ember,"ruinous_ember"),("Weeping Soul",soul,"weeping_soul"),("Strangling Root",root,"strangling_root")]
if __name__=="__main__":
    import os;os.makedirs("six",exist_ok=True)
    F_=ImageFont.load_default(20);im=Image.new("RGBA",(3*400+20,840),(58,58,64,255));d=ImageDraw.Draw(im);num=(1,2,3,4,5,8)
    for i,(t,f,n) in enumerate(X6):
        x=f().im();x.save(f"six/{n}.png");X=14+(i%3)*400;Y=4+(i//3)*416;im.alpha_composite(x.crop((8,8,56,56)).resize((384,384),0),(X,Y));im.alpha_composite(x,(X+326,Y+340));d.text((X+8,Y+384),f"{num[i]}. {t}",fill="white",font=F_)
    im.convert("RGB").save("six.png")
