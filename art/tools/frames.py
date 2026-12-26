import sys,warnings;sys.path.insert(0,".");warnings.filterwarnings("ignore")
import last3,numpy as np,math,os
from eng import *
os.makedirs("br",exist_ok=True)
L6=[-1,-.55,-.1,.35,.75,1]
rows=[]
for n,f,core in (("cursed_scarab",last3.scarab_disc,"mummified_pharoah_core"),("strangling_root",last3.root_knot,"ombari_core"),("captains_oath",last3.oath_scroll,"pirate_captain_core")):
    a=f();base=a.im();old=np.asarray(Image.open(f"final_chunk/{n}.png"));print(n,"same as approved:",(np.asarray(base)==old).all())
    fr=[a.im(pulse=p) for p in L6];al=[np.asarray(x)[...,3] for x in fr];assert all((q==al[0]).all() for q in al)
    s=Image.new("RGBA",(64,64*6))
    for i,x in enumerate(fr):s.paste(x,(0,64*i))
    s.save(f"br/{core}.png");rows.append(fr)
    if n=="captains_oath":
        h=np.asarray(a.im(fill=.92)).astype(int);m=h[...,3]>0;h=h.copy();h[...,:3]=np.minimum(255,h[...,:3]+45);h[...,3]=np.where(m,179,0);h[~m]=0;Image.fromarray(h.astype(np.uint8),"RGBA").save("br/holo_pirate_captain.png")
im=Image.new("RGBA",(6*200,600),(58,58,64,255))
for r,fr in enumerate(rows):
    for i,x in enumerate(fr):im.alpha_composite(x.resize((192,192),0),(i*200+4,r*200+4))
im.convert("RGB").save("frames.png")
g=[]
for k in [0,1,2,3,4,5,4,3,2,1]:
    c=Image.new("RGB",(3*200,200),(58,58,64))
    for r,fr in enumerate(rows):y=fr[k].resize((192,192),0);c.paste(y,(r*200+4,4),y)
    g.append(c)
g[0].save("glow.gif",save_all=True,append_images=g[1:],duration=200,loop=0)
