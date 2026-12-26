import numpy as np, math
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter
from scipy.ndimage import distance_transform_edt as edt, gaussian_filter as gf, binary_dilation, map_coordinates
O="/tmp/claude-0/s/566029541852/scratchpad/spr/"
K=8; N=64*K
CHUNK=.42  # how much thin strokes are thickened
BANDS=7    # light falls in this many steps, so shading forms solid blocks
yy,xx=(np.mgrid[0:N,0:N]+.5)/K
def rgb(h): return np.array([int(h[i:i+2],16) for i in (0,2,4)],float)/255
def ramp(v,cols):
    v=np.clip(v,0,1)*(len(cols)-1);c=np.array([rgb(x) for x in cols]);i=np.minimum(v.astype(int),len(cols)-2);f=(v-i)[...,None]
    return c[i]*(1-f)+c[i+1]*f
def noise(seed,scale,oct=4):
    r=np.random.default_rng(seed);o=np.zeros((N,N));a=1
    for k in range(oct):
        n=gf(r.standard_normal((N,N)),scale*K/2**k,mode="wrap");o+=a*n/n.std();a*=.55
    return o/o.std()
def poly(pts):
    im=Image.new("L",(N*2,N*2));ImageDraw.Draw(im).polygon([(x*K*2,y*K*2) for x,y in pts],fill=255)
    return np.asarray(im.resize((N,N),Image.BOX))>127
def seg(pts,w):
    """thick line; w may be a list of widths"""
    m=np.zeros((N,N),bool);n=len(pts)-1
    ws=w if hasattr(w,"__len__") else [w]*(n+1)
    ws=[v*(1+CHUNK*max(0,min(1,(7.5-v)/5))) for v in ws]
    for i,((ax,ay),(bx,by)) in enumerate(zip(pts,pts[1:])):
        L=max((bx-ax)**2+(by-ay)**2,1e-6);t=np.clip(((xx-ax)*(bx-ax)+(yy-ay)*(by-ay))/L,0,1)
        m|=(xx-ax-t*(bx-ax))**2+(yy-ay-t*(by-ay))**2<=((ws[i]*(1-t)+ws[i+1]*t)/2)**2
    return m
def curve(*p,n=26):
    from math import comb
    k=len(p)-1;return [tuple(sum(comb(k,i)*(1-t)**(k-i)*t**i*p[i][a] for i in range(k+1)) for a in(0,1)) for t in np.linspace(0,1,n)]
def disc(cx,cy,r,ry=None): return ((xx-cx)/r)**2+((yy-cy)/(ry or r))**2<=1
def rough(m,seed,amt=1.2,scale=2.5):
    d=(edt(m)-edt(~m))/K;return d+noise(seed,scale,3)*amt*.5>0
def inside(m): return edt(np.pad(m,1))[1:-1,1:-1]/K
def dome(m,r): d=np.clip(inside(m)/r,0,1);return r*np.sqrt(1-(1-d)**2)
def warp(m,seed,amt,scale=3):
    a,b=noise(seed,scale,2)*amt*K,noise(seed+1,scale,2)*amt*K;i,j=np.mgrid[0:N,0:N].astype(float)
    return map_coordinates(m.astype(float),[i+a,j+b],order=1,mode="constant")>.5
L=np.array([-.55,-.72,.62]);L/=np.linalg.norm(L)
class Art:
    def __init__(s): s.c=np.zeros((N,N,3));s.a=np.zeros((N,N));s.e=np.zeros((N,N,3));s.gm=np.zeros((N,N));s.pe=np.zeros((N,N,3))
    def layer(s,m,h,col,spec=.3,shin=18,amb=.34,gain=1.0,shadow=.6,edge=.35,metal=False):
        if shadow: # cast onto what is already there
            sh=gf(np.roll(m.astype(float),(int(.9*K),int(.7*K)),(0,1)),.8*K);s.c*=(1-shadow*sh)[...,None]
        if shadow and inside(m).max()>1.3:
            ct=np.clip(1.25-(edt(~m)/K)/.62,0,1)*(~m);s.c*=(1-.78*ct)[...,None];s.e*=(1-.78*ct)[...,None]
        gy,gx=np.gradient(gf(np.where(m,h,0),.18*K));n=np.stack([-gx*K,-gy*K,np.ones_like(h)],-1);n/=np.linalg.norm(n,axis=-1,keepdims=True)
        dif=np.clip((n*L).sum(-1),0,1);hv=L+np.array([0,0,1]);hv/=np.linalg.norm(hv);sp=np.clip((n*hv).sum(-1),0,1)**shin
        rim=np.clip((n*np.array([.7,.6,.25])).sum(-1),0,1)**2*.16
        lit=amb+gain*dif+rim
        lit=np.round(lit*BANDS)/BANDS*.72+lit*.28
        c=col*lit[...,None]+(col*.6+.4 if metal else .85)*spec*sp[...,None]
        d=inside(m);c*=(1-edge*np.exp(-d/.6))[...,None]
        s.c[m]=c[m];s.a[m]=1;s.e[m]*=.1;s.gm[m]=0
    def glow(s,m,cols,core=1.0,halo=1.6,strength=.7,clip=None):
        """emissive area with light spilling round it"""
        d=inside(m);v=np.clip(d/core,0,1);g=ramp(v,cols)
        s.c[m]=g[m];s.a[m]=1;s.gm[m]=1
        H=gf(m.astype(float),halo*K)*strength
        if clip is not None:H=H*clip
        s.e+=H[...,None]*rgb(cols[len(cols)//2])
    def wisp(s,m,col,alpha):
        s.c=np.where((m&(s.a<.5))[...,None],rgb(col),s.c);s.a=np.where(m&(s.a<.5),alpha,s.a)
    def carve(s,h,m,depth): return h-gf(m.astype(float),.22*K)*depth
    def im(s,colors=44,sat=1.12,con=1.12,outline=(.05,.04,.06),fill=.70,pulse=0):
        """fill: longest side of the finished sprite, outline included, as a share of the frame"""
        c=np.clip(s.c+s.e*(s.a>.5)[...,None],0,1);al=s.a
        if pulse: # breathing light: glowing parts and the light they throw, nothing else
            c=np.clip(s.c*(1+.30*pulse*s.gm)[...,None]+(s.gm*.10*max(pulse,0))[...,None]+(s.e*(1+.75*pulse)+s.pe*max(pulse,0))*(s.a>.5)[...,None],0,1)
        if fill:
            y,x=np.where(al>.5);y0,y1,x0,x1=y.min(),y.max()+1,x.min(),x.max()+1;z=(round(64*fill)-3)*K/max(y1-y0,x1-x0)
            w,h=max(1,round((x1-x0)*z)),max(1,round((y1-y0)*z))
            pre=np.dstack([c*al[...,None],al])[y0:y1,x0:x1]
            ch=[np.asarray(Image.fromarray(pre[...,i].astype(np.float32)).resize((w,h),Image.LANCZOS)) for i in range(4)]
            q=np.zeros((N,N,4));oy,ox=(N-h)//2//K*K+((-h)%K)//2*0,(N-w)//2//K*K;q[oy:oy+h,ox:ox+w]=np.clip(np.dstack(ch),0,1)
            al=q[...,3];c=q[...,:3]/np.maximum(al,1e-3)[...,None]
        box=lambda a:a.reshape(64,K,64,K,-1).mean((1,3))
        a=box(al[...,None])[...,0];col=box(c*al[...,None])/np.maximum(a,1e-3)[...,None]
        im=Image.fromarray((np.clip(col,0,1)*255).astype(np.uint8));im=im.filter(ImageFilter.UnsharpMask(1.2,70,0))
        im=ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(sat)).enhance(con)
        solid=a>.5;big=solid.copy()
        arr=np.asarray(im).astype(float)/255
        o=binary_dilation(solid,[[0,1,0],[1,1,1],[0,1,0]])&~solid
        # outline takes a dark tint of the colour beside it; a second pixel on the shadow side only
        tint=np.zeros_like(arr);cnt=np.zeros(solid.shape)
        for dy,dx in((0,1),(1,0),(0,-1),(-1,0)):
            sm=np.roll(solid,(dy,dx),(0,1));tint+=np.roll(arr,(dy,dx),(0,1))*sm[...,None];cnt+=sm
        tint/=np.maximum(cnt,1)[...,None];arr[o]=(np.array(outline)*.72+tint*.13)[o];big|=o
        sh=(np.roll(big,(1,0),(0,1))|np.roll(big,(0,1),(0,1)))&~big&(np.roll(solid,(2,1),(0,1))|np.roll(solid,(1,2),(0,1))|np.roll(solid,(2,2),(0,1)))
        arr[sh]=np.array(outline)*.8;big|=sh
        q=(np.round(arr*31)/31*255).astype(np.uint8)
        out=np.dstack([np.asarray(q),np.where(big,255,0).astype(np.uint8)]);out[~big]=0
        return Image.fromarray(out.astype(np.uint8),"RGBA")
STONE=["1c1b20","34333a","55545c","7a7880","a09da2"];BASALT=["100f14","1f1d25","34313c","4d4956","6c6774"]
GOLD=["3c230c","7a4a16","b87c24","e0ac3e","f8dc82"];BRONZE=["22150e","4a2f1c","7a5230","a87a48","d0a670"];IRON=["131218","292831","474651","6c6b78","9a99a6"]
EMB=["7a1404","d23a08","ff7a18","ffc04a","fff4c0"];SOUL=["14247c","2a5cd8","4fa4ff","a4e0ff","f6ffff"];WITH=["123c14","2c8424","62cc3c","b0f470","f6ffd0"]
SAND=["6a3c10","b87a28","e8b04a","ffdc8c","fff8dc"];THORN=["0e2c12","1e5a22","3c9434","78cc50","d0ff9c"];MAD=["083c3c","107470","2cb8a0","84f0d4","f0fffa"]
def stone(a,m,seed,cols,h=None,r=7,rock=.55,**k):
    h=dome(m,r) if h is None else h
    f=noise(seed,3.2,4);g=noise(seed+5,.7,3);h=h+f*rock*.8+g*rock*.22
    a.layer(m,h,ramp(.5+f*.13+g*.10,cols),spec=.10,**k);return h
def metal(a,m,cols,r=1.6,seed=3,wear=.09,h=None,spec=.75,**k):
    h=dome(m,r) if h is None else h
    g=noise(seed,1.1,3);a.layer(m,h+g*.05,ramp(.55+g*wear,cols),spec=spec,shin=14,metal=True,**k)
def gem(a,cx,cy,r,cols,setting=None,ry=None):
    ry=ry or r
    if setting is not None:metal(a,disc(cx,cy,r+1.3,ry+1.3),setting,1.1)
    m=disc(cx,cy,r,ry);a.layer(m,dome(m,min(r,ry))*.9,ramp(.18+.62*np.clip(((xx-cx)/r+(yy-cy)/ry)*.45+.5,0,1),cols),spec=1.0,shin=40,amb=.45,shadow=.3,edge=.5)
    a.e+=(gf((disc(cx+r*.3,cy+ry*.35,r*.45,ry*.4)).astype(float),.35*K)*.5)[...,None]*rgb(cols[3])
def crystal(a,base,tip,w,cols,seed=1):
    (bx,by),(tx,ty)=base,tip;L_=math.hypot(tx-bx,ty-by);ux,uy=(tx-bx)/L_,(ty-by)/L_;px,py=-uy,ux
    P=lambda t,s:(bx+ux*L_*t+px*w*s/2,by+uy*L_*t+py*w*s/2)
    m=poly([P(0,-.8),P(.72,-1),P(1,0),P(.68,1),P(0,.8)])
    a.layer(m,np.zeros((N,N)),np.zeros((N,N,3)),shadow=.6)
    side=[([P(0,-.8),P(.72,-1),P(1,0),P(.70,-.25),P(0,-.2)],.78),([P(0,-.2),P(.70,-.25),P(1,0),P(.66,.45),P(0,.4)],.5),([P(0,.4),P(.66,.45),P(1,0),P(.68,1),P(0,.8)],.2)]
    if px*-.55+py*-.72>0: side=[(p,1-v+.0) for p,v in side]
    n=noise(seed,2,3)*.07;t=((xx-bx)*ux+(yy-by)*uy)/L_
    for p,v in side:
        q=poly(p)&m;c=ramp(v+n+.22*(t-.4),cols);a.c[q]=c[q]
    for s in(-.25,.45):
        e=seg([P(0,s*.8),P(.7,s)],.35)&m;a.c[e]=a.c[e]*.45+rgb(cols[4])*.55
    d=inside(m);a.c[m]*=(1-.45*np.exp(-d/.4))[...,None][m]
def sheet(rows,name,cw=430):
    f=ImageFont.load_default(20);W=max(len(r[1]) for r in rows)*cw+20;im=Image.new("RGBA",(W,len(rows)*400+10),(58,58,64,255));d=ImageDraw.Draw(im)
    for r,(label,items) in enumerate(rows):
        y=10+r*400;d.text((16,y),label,fill="white",font=f)
        for i,(t,a) in enumerate(items):
            x=16+i*cw;im.alpha_composite(a.resize((320,320),0),(x,y+30));im.alpha_composite(a,(x+330,y+286));d.text((x,y+355),f"{'ABC'[i]}: {t}",fill="white",font=f)
    im.convert("RGB").save(O+name)
