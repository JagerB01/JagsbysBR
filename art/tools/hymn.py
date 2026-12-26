import sys;sys.path.insert(0,"/tmp/claude-0/s/566029541852/scratchpad/spr")
from eng import *
def mouth_stone():
    a=Art()
    m=rough(poly(curve((14,55),(5,38),(10,18),(22,8))+curve((22,8),(34,3),(46,9),(52,20))+curve((52,20),(60,36),(52,52),(46,57))+[(30,60)]),11,1.6,3)
    h=dome(m,13);f=noise(4,3,4)
    # face: brow, eyes, singing mouth
    brow=seg(curve((15,24),(23,19.5),(30,25)),4.2)|seg(curve((34,25),(41,19.5),(49,24)),4.2);nose=seg([(32,24),(32,33)],[3,5.5])
    h=h+gf((brow|nose).astype(float),.8*K)*3.4
    lip=disc(32,45,8.8,9.6);h=h+gf(lip.astype(float),1.1*K)*3
    eyes=seg(curve((18,28),(23,31.4),(28,28.6)),2)|seg(curve((36,28.6),(41,31.4),(46,28)),2);mouth=disc(32,45.6,6.2,7.4)
    h=h-gf((eyes|mouth).astype(float),.35*K)*4
    cracks=np.zeros((N,N),bool)
    for p,w in(([(22,9),(25,14),(21,17),(24,21)],[1.1,.9,.8,.3]),([(52,22),(47,27),(50,33),(46,38)],[1.1,.9,.7,.3]),([(11,42),(16,44),(15,49),(20,53)],[1.1,.9,.7,.3]),([(47,56),(44,52),(46,48),(43,46)],[1.1,.9,.7,.3]),([(41,11),(39,15)],[1.1,.4])):cracks|=seg(p,w)
    h=h-gf(cracks.astype(float),.25*K)*1.6
    stone(a,m,4,["24232a","45434c","6a6872","918e98","b8b4bc"],h,rock=.62,gain=1.15,amb=.36)
    a.glow(cracks&m,GOLD[1:]+["fff2b8"],.5,.8,.35)
    a.glow(eyes&m,EMB[1:],.8,1.3,.5)
    a.layer(mouth,-dome(mouth,5),ramp(np.zeros((N,N)),["240604","240604"]),spec=0,shadow=0)
    a.glow(disc(32,47.2,4.8,5.4)&mouth,["8a1c04","e05a10","ffa63a","ffe080","fffde8"],3.4,2.8,.9)
    return a
def tablet():
    a=Art()
    m=rough(poly([(17,58),(14,18)]+curve((14,18),(16,5),(33,4),(48,8),(49,20))+[(50,42),(46,45),(47,58)]),21,1.2,2.4)
    h=np.minimum(inside(m),3.2)*1.1
    lines=np.zeros((N,N),bool)
    # one bold line of the hymn: single notes and a joined pair, under a sun
    def nt(x,y,up=8.4):
        return disc(x,y,2.6,2)|seg([(x+2.1,y-.4),(x+2.1,y-up)],1.05)
    lines|=nt(20.6,30.6)|seg([(22.7,22.2),(25.4,25)],1.3)
    lines|=nt(31,29.6)|nt(39.4,28.2)|seg([(33.1,21.4),(41.5,20)],2)
    lines|=nt(21.4,50.4)|nt(28.4,49.4)|seg([(23.5,42.2),(30.5,41.2)],2)
    lines|=nt(38.6,51.4)|seg([(40.7,43),(43.4,45.8)],1.3)
    sun=disc(32,12,2.6)
    for t_ in range(0,360,45):
        ca,sa=math.cos(math.radians(t_)),math.sin(math.radians(t_));sun|=seg([(32+4.4*ca,12+4.4*sa),(32+6.4*ca,12+6.4*sa)],1)
    fr=m&(np.abs(inside(m)-2.7)<.45)
    h=h-gf(fr.astype(float),.25*K)*1.4-gf((lines|sun).astype(float),.2*K)*1.8
    stone(a,m,23,["22232c","40424e","646672","8a8c98","b2b4bc"],h,rock=.45,gain=1.15,amb=.38)
    crack=seg([(50,35),(44,37.6),(39,34.4),(33,37.6),(27,34.6),(20,38),(14,36)],[2,1.6,1.7,1.4,1.4,1.1,1.5])|seg([(33,37.6),(35,45),(33.6,51),(35,59)],[1.3,1.2,1,1.3])
    metal(a,warp(crack,31,.25,1)&m,GOLD,.7,shadow=.2,edge=.2)
    a.glow((lines|sun)&~binary_dilation(crack,iterations=3),EMB[1:],.55,1.1,.55)
    return a
def singing_geode():
    a=Art()
    m=rough(poly(curve((8,40),(4,20),(20,8),(36,6))+curve((36,6),(58,8),(62,32),(52,46))+curve((52,46),(40,62),(14,60),(8,40))),41,1.4,3)
    stone(a,m,43,["1c1a22","36343e","54525e","76747f","9b98a2"],r=12,rock=.7,gain=1.15,amb=.36)
    hole=rough(disc(32,33,17.5,14.5),44,1.3,2)
    metal(a,rough(disc(32,33,19.3,16.3),44,1.3,2)&~hole,GOLD,1.2,seed=8)
    a.layer(hole,-dome(hole,8),ramp(.25+noise(9,2,3)*.1,["1c0408","4a0c0c","8a2010","c84818"]),spec=.1,shadow=0,amb=.5)
    rng=np.random.default_rng(5)
    for i in range(18):
        t=i*20+rng.uniform(-6,6);r0=1.0;x,y=32+17*math.cos(math.radians(t)),33+14*math.sin(math.radians(t));k=rng.uniform(.36,.58)
        crystal(a,(x,y),(32+(x-32)*k,33+(y-33)*k),rng.uniform(3.6,5),["6a1408","c03a0c","f88828","ffd070","fffbe4"],i)
    a.glow(disc(32,33,4.6,4),["ff9a30","ffd468","fff6cc","ffffff"],3,4.2,.8,hole)
    for p in([(9,26),(5.5,30)],[(50,10),(47,15),(50,19)],[(16,54),(20,51),(19,48.6)],[(54,42),(50,43)]):a.glow(warp(seg(p,1.1),50,.2,1)&m&~hole,EMB[1:],.5,.9,.4)
    return a
H=[("Singing stone",mouth_stone().im()),("Carved hymn stone",tablet().im()),("Heart of the song",singing_geode().im())]
if __name__=="__main__":
    for i,(t,x) in enumerate(H):x.save(O+f"hymn64_{'ABC'[i]}.png")
    sheet([("Hymn of Renewal",H)],"h64.png")
