from eng import *
from sig import horn
BLACK=["100d14","221d29","393242","575062","7d7488"];NETH=["17120f","2f2825","4c4340","71655f","a0928a"];BLOOD=["1c0608","4a0e12","861c1c","c23c2c","f08058"]
P=lambda cx,cy,r,a:(cx+r*math.cos(math.radians(a)),cy+r*math.sin(math.radians(a)))
def spill(a,m,c,k=.3,r=1.6):a.e+=(gf(m.astype(float),r*K)*k)[...,None]*rgb(c)
def flame(a,cx,by,h,w,c,seed):
    n=noise(seed,2.2,2)
    X=(xx-cx)/w*2+n*.13*(by-yy)/h*2+.35*np.sin((by-yy)/h*5+seed)*(by-yy)/h;Y=(by-yy)/h
    prof=np.where((Y>0)&(Y<1),1.0*np.sqrt(np.clip(Y*7,0,1))*(1-Y)**.75*1.25,0);v=np.clip(prof-np.abs(X),0,1);m=v>0
    a.c*=(1-.55*gf(m.astype(float),1.2*K)*(~m))[...,None]
    col=ramp(np.clip(v*1.5+.12-Y*.25+.12*(1-Y),0,1),c);a.c[m]=col[m];a.a[m]=1;a.e[m]=0;spill(a,m,c[2],.35);return m
def inverted():
    a=Art()
    tri=lambda k:[(32+(x-32)*k,27+(y-27)*k) for x,y in curve((10,5),(2,7),(4,15),n=8)+curve((25,56),(32,68),(39,56),n=10)+curve((60,15),(62,7),(54,5),n=8)]
    # spikes behind the frame
    for b,t,w in(((12,8),(3,.8),6),((52,8),(61,.8),6),((32,6),(32,.4),7),((14,32),(5,35),6),((50,32),(59,35),6)):
        d=math.hypot(t[0]-b[0],t[1]-b[1]);u=((t[1]-b[1])/d*w/2,-(t[0]-b[0])/d*w/2);metal(a,poly([(b[0]+u[0],b[1]+u[1]),t,(b[0]-u[0],b[1]-u[1])]),NETH,2.4,seed=4,spec=.55)
    m=poly(tri(1));metal(a,m,NETH,2.6,seed=101,wear=.16,spec=.6)
    i=rough(poly(tri(.79)),102,.5,2);cr=np.zeros((N,N),bool)
    for p in([(18,16),(22,20),(20,25)],[(46,16),(42,20),(45,25)],[(28,12),(30,15)],[(37,12),(35,15.5)],[(30,45),(33,48),(31,51)]):cr|=seg(p,[1.2]+[.9]*(len(p)-2)+[.3])
    cr=warp(cr,103,.2,1);h=dome(i,6);stone(a,i,104,BLACK,h-gf(cr.astype(float),.25*K),rock=.6,gain=1.15);a.glow(cr&i,EMB,.6,1,.45)
    # sunken pit with a burning eye
    metal(a,disc(32,26.5,10.6),NETH,1.8,seed=8,spec=.6);pit=disc(32,26.5,8.4);a.c[pit]=rgb("0a0509")
    r=np.hypot(xx-32,yy-26.5);an=np.arctan2(yy-26.5,xx-32);v=1.05-r/8.4+.13*np.sin(an*13+noise(7,1,2)*1.2);a.c[pit]=ramp(v,["1a0406","7a1404","e04a0c","ffa42c","fff0b0"])[pit]*(.35+.65*np.clip(inside(pit)/2,0,1))[pit][:,None];a.e[pit]=0
    s=poly(curve((32,18.8),(36,26.5),(32,34.2))+curve((32,34.2),(28,26.5),(32,18.8)));a.c[s]=rgb("0a0306");spill(a,pit,"ff7a18",.22,2)
    a.c[disc(29.2,22.6,1.1)]=1
    for (x,y),c in(((13.4,13),SOUL),((50.6,13),WITH),((32,51.6),EMB)):gem(a,x,y,4,c,GOLD);spill(a,disc(x,y,4),c[2],.18)
    for x,y in((23,8.4),(41,8.4),(19.4,34),(44.6,34)):metal(a,disc(x,y,1.2),GOLD,1)
    return a
def gargoyle():
    a=Art()
    for s in(1,-1):horn(a,s,curve((40,16),(52,20),(62,14),(58,1),n=20),np.linspace(9,1,20),BLACK if 0 else ("1a1412","40342e","6e5c50","a08c78","d4c2a6"))
    for s in(1,-1):
        g=lambda x:32+s*(x-32);m=poly([(g(45),25),(g(60),20),(g(55),30),(g(46),35)]);stone(a,m,110,BLACK,r=3)
    f=rough(poly(curve((32,8),(48,8),(51,24),n=12)+curve((51,24),(51,38),(43,48),n=12)+[(38,58),(32,62),(26,58)]+curve((21,48),(13,38),(13,24),n=12)+curve((13,24),(16,8),(32,8),n=12)),111,.7,2.4)
    h=dome(f,12);add=lambda m,s,k:gf(m.astype(float),s*K)*k
    brow=seg([(16,20),(23,23),(30,29)],[4,5,4])|seg([(48,20),(41,23),(34,29)],[4,5,4]);nose=poly([(32,26),(36.4,38),(32,40.5),(27.6,38)]);cheek=disc(20.5,38,4.6,4)|disc(43.5,38,4.6,4);rid=seg([(32,9),(32,24)],[2,4])|seg([(25,11),(27,20)],2)|seg([(39,11),(37,20)],2);chin=disc(32,57,4.6,4)
    ey=[poly([(32+s*4,31.4),(32+s*13,26.4),(32+s*12,32.6),(32+s*7,34)]) for s in(1,-1)]
    mo=poly(curve((21,42.5),(32,47),(43,42.5),n=10)+curve((43,42.5),(41,54),(32,54.4),n=10)+curve((32,54.4),(23,54),(21,42.5),n=10));nos=disc(30,38.4,1)|disc(34,38.4,1)
    h=h+add(brow,.7,3.4)+add(nose,.8,4)+add(cheek,1.2,2.6)+add(rid,.6,1.8)+add(chin,1.2,2)-add(ey[0]|ey[1],.35,4)-add(mo,.4,4)-add(nos,.3,3)
    stone(a,f,112,["1a1720","342f3b","544d5c","7c7484","aaa2ae"],h,rock=.5,gain=1.18,amb=.34)
    for e,c in zip(ey,(WITH,SOUL)):a.glow(e,c[1:],1.4,1.7,.75)
    a.c[mo]=rgb("140406");a.e[mo]=0;gl=ramp(np.clip((yy-43)/11+.12*noise(3,1,2),0,1),["3a0804","a82408","f8741c","ffc850","fff4b8"]);a.c[mo]=gl[mo];spill(a,mo,"ff7a18",.4,2)
    for x,l,u in((24.4,4.6,1),(28,3.4,1),(36,3.4,1),(39.6,4.6,1),(26,3.6,0),(30,3,0),(34,3,0),(38,3.6,0)):
        y0=(43.4+2.2*(1-((x-32)/11)**2)) if u else (52.6+1.4*(1-((x-32)/8)**2));q=poly([(x-1.5,y0-.4*(1 if u else -1)),(x+1.5,y0-.4*(1 if u else -1)),(x,y0+l*(1 if u else -1))]);a.layer(q,dome(q,1),ramp(np.full((N,N),.75),["2c2018","8a7258","e8d8b8"]),shadow=.2,spec=.2)
    # ring through the nose, crest-knocker style
    metal(a,seg(curve((29.4,39.4),(24.6,49),(39.4,49),(34.6,39.4),n=20),1.7),GOLD,.9)
    gem(a,32,13.6,3,EMB,GOLD,3.6);spill(a,disc(32,13.6,3),"ff7a18",.2)
    return a
def crescent():
    a=Art()
    m=disc(32,34,27)&~disc(32,24.5,20.6);g=noise(120,1.3,3)
    for t in(20,47,72,108,133,160):
        b,tp=P(32,34,25,t),P(32,34,31.6,t);d=6.5;u=(-(tp[1]-b[1])/d*2.6,(tp[0]-b[0])/d*2.6);metal(a,poly([(b[0]+u[0],b[1]+u[1]),tp,(b[0]-u[0],b[1]-u[1])]),NETH,2,spec=.5)
    metal(a,m,NETH,5,seed=121,wear=.16,spec=.6)
    gr=(np.abs(np.hypot(xx-32,yy-34)-24.4)<.45)&m;a.c[gr]*=.45
    ru=np.zeros((N,N),bool)
    for t in(38,56,74,90,106,124,142):
        x,y=P(32,34,20.6 if t==90 else 21.2,t);c,s=math.cos(math.radians(t)),math.sin(math.radians(t));f=lambda u,v:(x+c*u-s*v,y+s*u+c*v)
        for p in ([(-1.9,0),(1.9,0)],[(0,0),(1.6,1.5)] if t%4 else [(0,0),(-1.6,-1.5)]):ru|=seg([f(*q) for q in p],.75)
    a.glow(ru&m,EMB[1:],.5,1,.5)
    flame(a,20.4,43,20,11,SOUL,2);flame(a,43.6,43,20,11,WITH,5);flame(a,32,45,40,17,EMB,3)
    # three-clawed setting
    for p,w in((curve((20,49),(23,41),(29,41),n=12),np.linspace(4,1.2,12)),(curve((44,49),(41,41),(35,41),n=12),np.linspace(4,1.2,12)),(curve((32,52),(32,46),(32,40.5),n=8),np.linspace(5,1.4,8))):metal(a,seg(p,w),IRON,1.6,spec=.6)
    gem(a,32,49.6,3.2,["240a3c","5a1c9c","9c4cec","dcaaff","ffffff"],GOLD)
    return a
def heartcage():
    a=Art()
    # withered heart, split and burning, in an iron cage with soul chains
    H=curve((32,17),(27,6),(13,7),(9,18),n=18)+curve((9,18),(7,33),(21,45),(32,56),n=18)+curve((32,56),(43,45),(57,33),(55,18),n=18)+curve((55,18),(51,7),(37,6),(32,17),n=18)
    for p,w in((curve((26,14),(24,6),(27,1.5),n=8),6),(curve((37,14),(40,6),(46,2.5),n=8),6),(curve((32,14),(33,8),(35.5,4),n=8),5)):
        q=seg(p,np.linspace(w,w*.72,8));stone(a,q,130,["160a0c","34181a","5c2c2c","884844","b87468"],r=2.6,rock=.3);x,y=p[-1];a.c[disc(x,y,w*.22)]=rgb("140507")
    m=rough(poly(H),131,1,2.6);cr=np.zeros((N,N),bool)
    for p in([(30,17),(34,24),(28,30),(35,37),(31,44),(33,52)],[(34,24),(42,22),(48,16)],[(28,30),(20,28),(13,31)],[(35,37),(43,36),(50,30)],[(31,44),(25,42),(21,38)],[(20,28),(18,20),(21,13)]):cr|=seg(p,[1.8 if p[0]==(30,17) else 1.3]+[1.7 if p[0]==(30,17) else 1.1]*(len(p)-2)+[.4])
    cr=warp(cr,132,.35,1.4);ve=np.zeros((N,N),bool)
    h=dome(m,12);stone(a,m,133,["120a0e","2a1a20","48303a","6c4c56","987480"],h-gf(cr.astype(float),.3*K)*1.8,rock=.65,gain=1.18);a.glow(cr&m,EMB,.75,1.5,.6)
    # iron bands
    for p in(curve((7.5,24),(32,36),(56.5,24),n=20),curve((18,8),(20,34),(32,57),n=20),curve((46,8),(44,34),(32,57),n=20)):
        b=seg(p,3.2);metal(a,b,IRON,1.3,seed=8,spec=.6)
    for x,y in((19.6,28.6),(44.4,28.6),(12,25.8),(52,25.8)):metal(a,disc(x,y,1.2),GOLD,1)
    metal(a,poly([(32,20.5),(41,30),(32,42),(23,30)]),NETH,1.8,spec=.6);k=poly([(32,23.4),(38.4,30),(32,38.6),(25.6,30)]);a.c[k]=rgb("0c0610")
    flame(a,32,37.6,13.5,8.4,SOUL,4)
    gem(a,19.2,15.6,2.7,WITH,GOLD);gem(a,44.8,15.6,2.7,WITH,GOLD);metal(a,poly([(28.6,53),(35.4,53),(32,63.4)]),IRON,2,spec=.6)
    for x in(19.2,44.8):spill(a,disc(x,15.6,2.7),"62cc3c",.2)
    return a
C2=[("Inverted ward",inverted().im()),("Gargoyle",gargoyle().im()),("Crescent of flames",crescent().im()),("Caged heart",heartcage().im())]
if __name__=="__main__":
    f=ImageFont.load_default(20);im=Image.new("RGBA",(4*400+30,860),(58,58,64,255));d=ImageDraw.Draw(im);d.text((16,8),"Abyssal Crest",fill="white",font=f)
    for i,(t,x) in enumerate(C2):
        x.save(O+f"crest64v2_{'ABCD'[i]}.png");X=16+i*400;im.alpha_composite(x.resize((320,320),0),(X,40));im.alpha_composite(x,(X+326,296));d.text((X,366),f"{'ABCD'[i]}: {t}",fill="white",font=f)
    d.text((16,430),"Next to the two you picked",fill="white",font=f)
    row=[Image.open(O+"triarch64_C.png"),Image.open(O+"hymn64_B.png")]+[x for _,x in C2]
    for i,x in enumerate(row):im.alpha_composite(x.resize((256,256),0),(16+i*268,470))
    im.crop((0,0,1630,750)).convert("RGB").save(O+"crest_new.png")
