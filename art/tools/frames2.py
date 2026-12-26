"""Glow strips for the refined boss drops (BR 1.1.44)."""
import os
import numpy as np
from refined import root, sigil
from fine import *
from fine import frenzied, infernal, elder
os.makedirs("br44", exist_ok=True)
L6=[-1,-.55,-.1,.35,.75,1];rows=[]
for n,f,core,ok in (("strangling_root",root,"ombari_core","six"),("frenzied_shard",frenzied,"crystalline_berserker_core","final_fine"),("infernal_brand",infernal,"malgoreth_core","final_fine"),("elder_sap",elder,"redwood_sentinel_core","final_fine")):
    a=f();assert (np.asarray(a.im())==np.asarray(Image.open(f"{ok}/{n}.png"))).all(),n
    fr=[a.im(pulse=p) for p in L6];al=[np.asarray(x)[...,3] for x in fr];assert all((q==al[0]).all() for q in al)
    s=Image.new("RGBA",(64,384))
    for i,x in enumerate(fr):s.paste(x,(0,64*i))
    s.save(f"br44/{core}.png");rows.append(fr)
    if n=="elder_sap":
        h=np.asarray(a.im(fill=.92)).astype(int).copy();m=h[...,3]>0;h[...,:3]=np.minimum(255,h[...,:3]+45);h[...,3]=np.where(m,179,0);h[~m]=0;Image.fromarray(h.astype(np.uint8),"RGBA").save("br44/holo_redwood_sentinel.png")
Image.open("six/triarch_sigil.png").save("br44/triarch_sigil.png")
im=Image.new("RGBA",(1200,800),(58,58,64,255))
for r,fr in enumerate(rows):
    for i,x in enumerate(fr):im.alpha_composite(x.resize((192,192),0),(i*200+4,r*200+4))
im.convert("RGB").save("frames2.png")
