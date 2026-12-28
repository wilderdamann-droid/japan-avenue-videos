"""Example anime story ("In this town"). Keep the structure, write NEW sets, scenes and lines every time.
Run from a work folder: PYTHONPATH=<repo>/maker python3 story3d.py [--stills]"""
import sys,math,random
from anime3d import *
HARU=dict(skin=SKIN,hair=(36,40,62),shirt=(196,52,70),pants=(40,46,70),eye=(235,160,40),style="spike")
MIO=coworker((70,90,150),(214,222,240),(150,90,220),"bob")
OLD=dict(skin=(232,190,160),hair=(190,190,200),shirt=(84,96,84),pants=(50,50,60),eye=(110,90,70),style="bald")
NIGHT=((14,12,40),(72,52,110)); DUSK=((92,66,140),(255,150,110)); RED=((44,4,22),(168,30,50)); MORN=((140,200,255),(255,230,200))
def town(sc,t,lit=True,night=True):
    sc.tint=(.62,.64,.95) if night else (1,1,1)
    sc.box((0,-.1,-6),(30,.2,30),(96,92,112),id=0)
    r=random.Random(5)
    for side in (-1,1):
        for i in range(6):
            z=1.5-i*3.1; h=r.uniform(2.6,4.6); x=side*r.uniform(3.6,4.1)
            sc.box((x,h/2,z),(2.2,h,2.7),r.choice([(150,120,130),(110,120,150),(160,136,110)]))
            sc.box((x,h+.12,z),(2.5,.24,3.0),(56,48,70))
            for y in np.arange(1.0,h-.4,1.1):
                for dz in (-.65,.65):
                    on=lit and r.random()<.55
                    sc.box((x-side*1.12,y,z+dz),(.05,.6,.7),(255,206,110) if on else (44,40,66),unlit=on)
    for x,z in ((-2.3,-1.5),(2.3,-7)):
        sc.add(tube((x,0,z),(x,3.3,z),.07,.06),(50,46,66)); sc.ball((x,3.4,z),.2,(255,236,170),unlit=True)
def moon(sc,p,r_): sc.ball(p,r_,(245,240,205),unlit=True,id=0)
def stars(sc):
    r=random.Random(9)
    for _ in range(90): sc.add(sphere(6,4),(255,250,230),pos=(r.uniform(-22,22),r.uniform(3,28),-26),scale=r.uniform(.03,.09),unlit=True,id=0)
def giant_eye(sc,c,r_,t,open_=1):
    x,y,z=c; look=math.sin(t*1.3)*.08*r_
    sc.add(sphere(48,24),(250,236,220),pos=(x,y,z),scale=(r_*1.7,r_*open_,r_*.3),unlit=True,id=800)
    sc.add(sphere(32,20),(232,40,52),pos=(x+look,y,z+r_*.3),scale=(r_*.62,r_*.62*open_,r_*.12),unlit=True,id=801)
    sc.add(sphere(24,16),(24,6,16),pos=(x+look,y,z+r_*.42),scale=(r_*.16,r_*.5*open_,r_*.08),unlit=True,id=802)
    sc.ball((x+look-r_*.22,y+r_*.24*open_,z+r_*.52),r_*.09,(255,255,255),unlit=True,id=803)
def rule(sc,cast,t,u,talk):
    town(sc,t); stars(sc); moon(sc,(-4.2,8.6,-18),1.2)
    cast.draw(sc,HARU,(0,0,-1.2),t,"ok",talk=False)
    def over(c):
        stamp(c,"IN THIS TOWN",250,u*3,C_(36,20,66),96,-3)
        if u>.45: banner(c,"DON'T LOOK UP",440,C_(230,35,60),C_(255,255,255),70)
    return (lerp(1.6,0,ease(u)),lerp(6.5,2.6,ease(u)),lerp(10,7.4,u)),(0,lerp(4.2,2.2,ease(u)),-2),46,NIGHT,over
def shut(sc,cast,t,u,talk):
    town(sc,t,lit=u<.55)
    for ch,x,z,ry in ((OLD,-1.0,0,.5),(MIO,.9,-.6,-.4)): cast.draw(sc,ch,(x,0,z),t,"sad",ry=ry,tilt=.22*ease(u*2)*(1 if x<0 else -1))
    for d in (-.14,.14): sc.ball((-.1+d,.55,1.4),.07,(255,214,60),unlit=True)       # cat
    sc.ball((-.1,.42,1.28),.27,(38,34,52)); sc.ball((-.1,.2,1.2),.3,(38,34,52))
    for d in (-1,1): sc.add(cone((-.1+d*.17,.6,1.28),(-.1+d*.24,.9,1.28),.1),(38,34,52))
    def over(c): banner(c,"11:59 PM",300,C_(20,16,40),C_(255,90,90),80)
    return (lerp(-1.2,.6,u),2.4,7.8),(0,1.8,0),42,NIGHT,over
def newkid(sc,cast,t,u,talk):
    town(sc,t,night=False); sc.tint=(1,.84,.8)
    cast.draw(sc,HARU,(-.7,0,.3),t,"smug",ry=.35,arms="cross",talk=talk)
    cast.draw(sc,MIO,(.8,0,0),t,"mad" if u>.5 else "sweat",ry=-.45)
    def over(c): banner(c,"HARU, NEW IN TOWN",300)
    a=lerp(-.25,.2,ease(u))
    return (math.sin(a)*7.6,2.6,math.cos(a)*7.6),(0,2.05,0),40,DUSK,over
def voice(sc,cast,t,u,talk):
    town(sc,t,lit=False)
    cast.draw(sc,HARU,(0,0,0),t,"wow" if u>.35 else "sweat",talk=False)
    def over(c):
        banner(c,"12:01 AM",260,C_(20,16,40),C_(255,90,90),80)
        for k in range(3):
            if u>.3+k*.18: text(c,"HARU...",540+(-190,210,-40)[k]+math.sin(t*9+k)*8,(430,540,660)[k],70+k*26,C_(255,120,130))
    return (.3,lerp(2.4,1.4,u),lerp(7,4.6,ease(u))),(0,lerp(2.3,2.9,u),0),40,NIGHT,over
def looked(sc,cast,t,u,talk):
    town(sc,t,lit=False); sc.tint=(.9,.34,.42); stars(sc)
    giant_eye(sc,(0,11,-17),3.0,t,max(.06,ease((u-.25)*3)))
    cast.draw(sc,HARU,(0,0,-.5),t,"wow",arms="down",talk=talk)
    def over(c):
        if u>.55: stamp(c,"HE LOOKED",300,(u-.55)*3)
    return (0,lerp(1.6,1.2,u),lerp(9,8,u)),(0,lerp(3.0,6.0,ease(u*1.6)),-4),58,RED,over
def smile(sc,cast,t,u,talk):
    town(sc,t,lit=False,night=False)
    for ch,x,z in ((OLD,-1.3,-.7),(MIO,0,-1.4),(OLD,1.3,-.7),(HARU,0,.9)):
        cast.draw(sc,ch,(x,0,z),t,"sweat" if ch is HARU else "happy",ry=-x*.2)
    def over(c): banner(c,"NEXT MORNING",300)
    return (lerp(.9,-.9,u),3.0,lerp(9.6,7.8,ease(u))),(0,1.9,0),40,MORN,over
def ask(sc,cast,t,u,talk):
    town(sc,t); stars(sc); giant_eye(sc,(0,10,-17),2.4,t)
    cast.draw(sc,HARU,(0,0,0),t,"sad",talk=talk)
    def over(c):
        for x,label,col in ((290,"A: LOOK",C_(232,70,82)),(790,"B: NEVER",C_(56,150,190))):
            c.save();c.translate(x,330);z=1+.05*math.sin(t*9);c.scale(z,z);rr(c,-210,-72,420,144,72,col);text(c,label,0,24,62,out=0);c.restore()
    return (0,1.9,lerp(9,8,ease(u))),(0,3.4,-2),52,NIGHT,over
SCENES=[(rule,"In this town, nobody is allowed to look up after midnight."),
(shut,"Every light goes out. Every head goes down. Even the cats."),
(newkid,"Haru just moved here. He thought it was a joke."),
(voice,"At twelve oh one, he heard his own name. From the sky."),
(looked,"So he looked. And something looked back."),
(smile,"The next morning, everyone smiled at him. Because now it isn't looking for them."),
(ask,"Tonight, it's calling your name. Do you look up?")]
if __name__=="__main__":
    film(SCENES,sid=5,stills="--stills" in sys.argv)
