import os
os.environ.setdefault('NEWLOOK','1'); os.environ.setdefault('NEWCOL','1')
#!/usr/bin/env python3
"""Random vertical stick fight. usage: gen.py SEED [preview]   -> fight_SEED.mp4 + check.png + info.json"""
import math,random,sys,json,subprocess,wave,os,numpy as np,skia
import s as m
import s3 as n
import s4 as k
from s import V,C,P,norm,clamp,ease,snap,acc,lerp,Cam
W,H,FPS=1080,1920,30; PI=math.pi; Y=V(0,1,0)
m.Cam.sc=lambda s,q:(W/2+s.F*q[0]/q[2], H/2-s.F*q[1]/q[2])
PALETTES=[("white","red",(250,250,250),(255,26,8)),("white","green",(250,250,250),(35,215,90)),("yellow","purple",(255,205,20),(165,60,255)),
          ("cyan","orange",(40,210,255),(255,110,0)),("white","pink",(250,250,250),(255,40,150)),("orange","blue",(255,140,0),(40,90,255)),
          ("lime","magenta",(170,255,40),(255,40,220)),("gold","teal",(255,215,60),(20,200,170)),("red","blue",(255,50,50),(60,130,255)),("pink","lime",(255,120,200),(150,255,50)),("teal","gold",(20,215,185),(255,200,40)),("violet","orange",(170,100,255),(255,130,20))]
NEWPAL=PALETTES[6:]
SEED=int(sys.argv[1]); RNG=random.Random(SEED)
AN,BN,WC,RC=RNG.choice(PALETTES[6:] if os.environ.get("NEWCOL") else PALETTES)
if os.environ.get("CHAMP"):
    _c={p[0]:p[2] for p in PALETTES[6:]}; _c.update({p[1]:p[3] for p in PALETTES[6:]}); _ch=os.environ["CHAMP"]
    if _ch in _c:
        _o=RNG.choice(sorted(k for k in _c if k!=_ch))
        if os.environ.get("CHALL_WINS"): AN,WC,BN,RC=_ch,_c[_ch],_o,_c[_o]
        else: AN,WC,BN,RC=_o,_c[_o],_ch,_c[_ch]
def shade(c,f): return tuple(int(x*f) if f<=1 else int(x+(255-x)*(f-1)) for x in c)
def orb(c,cam,p,r,col,t):
    q=cam.pr(p)
    if not q or r<=0: return
    R=min(700,cam.F*r/q[2]); c.drawCircle(q[0],q[1],R*2.2,P(C(*col,100),blur=max(2,R*.6),add=True))
    ra=random.Random(int(t*30))
    for kk,colr in ((1.7,shade(col,.65)),(1.35,col),(1.05,shade(col,1.55))):
        path=skia.Path(); path.addPoly([skia.Point(q[0]+math.cos(i/26*6.283)*R*kk*(1+(i%2)*ra.uniform(.05,.45)),q[1]+math.sin(i/26*6.283)*R*kk*(1+(i%2)*.2)) for i in range(26)],True); c.drawPath(path,P(C(*colr)))
    c.drawCircle(q[0],q[1],R*.85,P(C(255,255,255)))
k.RC=RC
line3,band,bolt,figure,crescent=n.line3,n.band,n.bolt,k.figure,k.crescent
def a(t,x,y,p,z=0,e=None,yaw=0): return (t,x,y,z,yaw,p)+((e,) if e else ())
def b(t,x,y,p,z=0,e=None,yaw=PI): return (t,x,y,z,yaw,p)+((e,) if e else ())
AH=(-3.5,0,'ready'); BH=(3.5,0,'guard')
def S(eye,tgt,F,roll=0): return lambda u,t:(V(*eye),V(*tgt),F,roll)
def push(e0,e1,tgt,F,roll=0): return lambda u,t:(lerp(V(*e0),V(*e1),ease(u)),V(*tgt),F,roll)
G={}   # current scene globals: A, B tracks
def PA(t): return m.sample(G['A'],t)[0]
def PB(t): return m.sample(G['B'],t)[0]
def hand(tr,t):
    J=m.skeleton(tr,t); return (J['lh']+J['rh'])/2
def fist(c,cam,p,dirx,s,cut=0):
    q=cam.pr(p)
    if not q: return
    R=min(400,cam.F*s/q[2]); d=cam.pr(p+V(dirx,0,0)); ang=math.atan2(d[1]-q[1],d[0]-q[0]) if d else 0
    for half in ((-1,1) if cut else (0,)):
        c.save(); c.translate(q[0],q[1]); c.rotate(math.degrees(ang))
        if half:
            c.translate(-cut*R*.5,half*cut*R*1.8); c.rotate(half*cut*22); c.clipRect(skia.Rect.MakeLTRB(-R*9,0 if half>0 else -R*3,R*3,R*3 if half>0 else 0))
        for i in range(3): c.drawLine(-R*(1.6+i*.2),(i-1)*R*.5,-R*(4.5+i),(i-1)*R*.7,P(C(*RC),stroke=R*.22))
        c.drawRoundRect(skia.Rect.MakeLTRB(-R*1.5,-R*.8,R*.45,R*.85),R*.4,R*.4,P(C(*RC)))
        for i in range(4): c.drawCircle(R*.45,-R*.6+i*R*.42,R*.3,P(C(*RC)))
        for i in range(3): c.drawLine(R*.1,-R*.39+i*R*.42,R*.7,-R*.39+i*R*.42,P(C(*shade(RC,.45)),stroke=max(2,R*.06)))
        c.restore()
# ---------------- power modules: local times; fighters start and end at home
def mod_fists():
    F_=[(.2,.65,V(3,2.5,0),V(-2.4,1.4,0),True),(.75,1.2,V(3,3.6,-1),V(-.8,.6,0),False),(1.15,1.55,V(3.2,2.2,1),V(.8,1.8,0),True)]
    def fx(c,cam,lt,lv,g,f):
        for t0,t1,p0,p1,cut in F_:
            if t0<=lt<t1: fist(c,cam,lerp(p0,p1,acc((lt-t0)/(t1-t0))),-1,.75*snap((lt-t0)*8))
            elif t1<=lt<t1+.4 and cut: fist(c,cam,p1+V(-(lt-t1)*3,0,0),-1,.75,cut=(lt-t1)/.4)
    return dict(name="giant flying fists",dur=2.6,fx=fx,
      A=[a(.55,-3.5,0,'sheath'),a(.68,-3.0,0,'slash',e=snap),a(1.0,-3.0,0,'slash'),a(1.001,-1.2,0,'high'),a(1.2,-1.2,0,'low',e=snap),a(1.201,.6,1.6,'high'),a(1.55,.6,1.4,'slash',e=snap),a(2.0,.3,0,'kneel',e=acc)],
      B=[b(.1,3.5,0,'wind'),b(.25,3.5,0,'punchR',e=snap),b(.6,3.5,0,'wind'),b(.78,3.5,0,'punchL',e=snap),b(1.0,3.5,0,'wind'),b(1.18,3.5,0,'punchR',e=snap),b(1.8,3.5,0,'guard')],
      blade=[(.55,-2.6),(.68,.5),(1.0,2.0),(1.2,-.8),(1.21,2.2),(1.55,-.3)],
      hits=[(.65,3,V(-2.4,1.4,0)),(1.2,2,V(-.8,1.0,0)),(1.55,2,V(.8,1.8,0))],cracks=[(1.2,V(-.8,0,0),2)],slashes=[.66,1.18,1.52],fast=[(.2,1.6)],
      shots=[(0,1.0,push((-2.4,1.6,8),(-2.0,1.6,6.8),(-1.6,1.5,0),1100,.06)),(1.0,1.7,S((.3,1.0,9),(.3,1.6,0),1100,-.12)),(1.7,2.6,push((0,1.4,11),(0,1.4,9.5),(0,1.1,0),1100))])
def mod_waves():
    WV=[(.3,1.1),(.5,.55),(.72,1.7),(.98,.7),(1.2,1.9),(1.55,1.3)]
    def fx(c,cam,lt,lv,g,f):
        for i,(t0,y) in enumerate(WV):
            d=lt-t0
            if 0<=d<.42: crescent(c,cam,V(-2.4+d*17,y+.2,0),1,1.0 if i<5 else 1.9,lt)
    return dict(name="flying slash waves",dur=2.6,fx=fx,
      A=[a(.3,-3.2,0,'high',e=snap),a(.5,-3.2,0,'low',e=snap),a(.72,-3.2,0,'slash',e=snap),a(.98,-3.2,0,'high',e=snap),a(1.2,-3.2,0,'low',e=snap),a(1.5,-3.2,0,'high'),a(1.65,-3.2,0,'slash',e=snap),a(2.2,-3.3,0,'guard')],
      B=[b(.6,3.5,0,'duck',e=snap),b(.8,3.5,1.6,'air',e=snap),b(1.05,3.5,0,'duck',z=1.3,e=snap),b(1.3,3.5,0,'guard',z=-1.3,e=snap),b(1.6,3.5,0,'block'),b(1.85,4.4,0,'hit',e=snap),b(2.2,4.0,0,'kneel')],
      blade=[(.2,.6),(.3,2.3),(.5,-.9),(.72,.4),(.98,2.3),(1.2,-.9),(1.5,2.4),(1.65,0)],
      hits=[(.65,1,V(1,1.2,0)),(1.05,1,V(3.5,1,1)),(1.85,3,V(3.6,1.4,0))],cracks=[],slashes=[.3,.5,.72,.98,1.2,1.55],fast=[(.3,1.9)],
      shots=[(0,.9,push((-4.8,1.6,4),(-4.4,1.6,4.4),(-1.2,1.3,0),950,.1)),(.9,1.6,S((0,1.8,11),(0,1.2,0),1150,-.04)),(1.6,2.6,push((1.2,.8,6),(1.2,.8,8),(2.8,1.4,0),1100,-.1))])
def mod_portals():
    def fx(c,cam,lt,lv,g,f):
        s=.95*snap((lt-.2)*6)*(1-ease((lt-1.2)/.3))
        if .2<=lt<1.5:
            k.portal(c,cam,V(2.3,1.35,0),s,lt); k.portal(c,cam,V(-5.0,1.35,0),s,lt)
        if .7<=lt<1.15: fist(c,cam,V(lerp(-4.9,-3.7,snap((lt-.7)/.15)),1.35,0),1,.42)
    return dict(name="portal punches",dur=2.4,fx=fx,
      A=[a(.6,-3.5,0,'guard'),a(.75,-3.3,0,'hit',e=snap),a(1.1,-1,1.1,'air',e=snap),a(1.4,-.4,0,'kneel'),a(1.401,-2,0,'high'),a(1.65,1.9,0,'slash',e=snap),a(2.0,1.6,0,'slash')],
      B=[b(.35,3.2,0,'wind'),b(.7,3.2,0,'punchR',e=snap),b(1.2,3.2,0,'punchR'),b(1.55,3.2,0,'guard'),b(1.7,4.0,0,'hit',e=snap),b(2.0,4.0,0,'kneel')],
      blade=[(.6,.8),(1.1,2.5),(1.4,2.2),(1.65,-.4)],hits=[(.75,3,V(-3.4,1.4,0)),(1.65,3,V(3,1.4,0))],cracks=[(1.4,V(-.4,0,0),2.5)],slashes=[1.6],fast=[(.7,1.7)],
      shots=[(0,.7,push((-1.0,1.8,11),(-1.0,1.8,10),(-1.0,1.3,0),1050)),(.7,1.4,lambda u,t:(V(-4,2.2,6),PA(t)+V(0,.9,0),1100,.15)),(1.4,2.4,S((1,1.2,8),(1.3,1.2,0),1150,-.08))])
def mod_blackhole():
    HO=V(1.0,2.0,0)
    def fx(c,cam,lt,lv,g,f):
        if not .2<=lt<2.3: return
        q=cam.pr(HO); s=snap((lt-.2)*2.5)*(1-ease((lt-1.75)/.15))
        if q and s>.02:
            R=cam.F*.85*s/q[2]; c.drawCircle(q[0],q[1],R*2.2,P(C(*RC,90),blur=R*.6,add=True))
            for i in range(30):
                r=random.Random(i); life=(lt*1.8+r.random())%1; a0=r.uniform(0,6.28)+life*4.5; rr=R*(1.05+(1-life)*3)
                path=skia.Path(); path.moveTo(q[0]+math.cos(a0)*rr,q[1]+math.sin(a0)*rr*.75)
                for j in range(1,6): aa=a0+j*.12; r2=rr*(1-j*.05); path.lineTo(q[0]+math.cos(aa)*r2,q[1]+math.sin(aa)*r2*.75)
                c.drawPath(path,P(C(*shade(RC,1.3),int(230*life)),stroke=max(2,R*.04)))
            for col,kk in ((RC,1.18),(shade(RC,1.7),1.07),((0,0,0),1.0)): c.drawCircle(q[0],q[1],R*kk,P(C(*col)))
        if lt>=1.75:
            d=(lt-1.75)/.55; line3(c,cam,HO+V(-4,2.2,0),HO+V(4,-2.2,0),.18*(1-d),C(255,255,255),add=False)
    return dict(name="black hole cut in half",dur=2.8,fx=fx,dark=(.2,1.8),
      A=[a(.3,-3.2,0,'guard'),a(1.2,-.2,.7,'air'),a(1.45,.3,.9,'air'),a(1.6,.3,.6,'high'),a(1.75,.6,0,'low',e=snap),a(2.3,-1,0,'ready')],
      B=[b(.2,3.5,0,'fire',e=snap),b(1.75,3.5,0,'fire'),b(2.0,4.5,0,'hit',e=snap),b(2.4,3.8,0,'kneel')],
      blade=[(.3,.4),(1.4,2.2),(1.6,2.4),(1.75,-1.0),(2.3,.3)],hits=[(1.75,4,V(.6,1.8,0))],cracks=[(1.75,V(.6,0,0),3)],slashes=[1.7],fast=[(1.2,1.75)],flash=[(1.8,.25,.8)],
      shots=[(0,.6,push((5.2,1.5,2.4),(5,1.5,2.0),(2.6,1.6,0),1000,.1)),(.6,1.75,lambda u,t:(V(lerp(-1,.5,u),1.6,lerp(11,8.5,u)),V(.5,1.7,0),1100,lerp(0,.2,u))),(1.75,2.8,push((1,1.8,8),(1,1.8,11),(.8,1.6,0),1100,.05))])
def mod_chains():
    def fx(c,cam,lt,lv,g,f):
        if not .3<=lt<1.6: return
        broke=max(0,lt-1.15); J=m.skeleton(G['A'],g+lt)
        for i,(s0,tg) in enumerate(zip([V(-5.6,0,1.4),V(-1.4,0,-1.2),V(-1.2,0,1.5),V(-5.8,0,-1.3)],[J['lh'],J['rh'],J['chest'],J['lf']])):
            gg=snap((lt-.3-i*.08)*5)
            for j in range(int(14*gg)):
                u=(j+.5)/14; p=lerp(s0,tg,u)+V(0,math.sin(u*PI)*.25,0)
                if broke:
                    r=random.Random(i*50+j); p=p+V(r.uniform(-5,5),r.uniform(-1,6),r.uniform(-4,4))*broke+V(0,-7*broke*broke,0)
                q=cam.pr(p)
                if q:
                    R=cam.F*.11/q[2]; c.save(); c.translate(q[0],q[1]); c.rotate((j%2)*70+i*40+broke*600)
                    c.drawOval(skia.Rect.MakeXYWH(-R,-R*.55,R*2,R*1.1),P(C(*RC),stroke=max(2,R*.34))); c.restore()
        if 1.1<=lt<1.45:
            kk=(lt-1.1)/.35; orb(c,cam,V(-3.5,1.3,0),1.6*snap(kk*3)*(1-ease((kk-.4)/.6))+.01,WC,lt)
    return dict(name="chain trap",dur=2.2,fx=fx,
      A=[a(.3,-3.5,0,'stand'),a(.9,-3.5,0,'power'),a(1.15,-3.5,0,'slash',e=snap),a(1.7,-3.5,0,'guard')],
      B=[b(.3,3.3,0,'fire',e=snap),b(1.1,3.3,0,'fire'),b(1.35,4.2,0,'hit',e=snap),b(1.8,3.8,0,'kneel')],
      blade=[(.9,.6),(1.15,-.6),(1.7,.8)],hits=[(1.15,3,V(-3.5,1.3,0))],cracks=[(1.15,V(-3.5,0,0),2.5)],slashes=[1.12,1.16],fast=[],
      shots=[(0,.55,push((1,1.6,9),(1,1.6,8),(0,1.2,0),1050)),(.55,1.1,push((-1.6,2.6,5.6),(-2,2.4,4.8),(-3.5,1.0,0),1100,.1)),(1.1,2.2,lambda u,t:(V(-3,1.3,lerp(4,9,snap(u*2))),V(-3.3,1.2,0),1100,-.1))])
def mod_giant():
    scale=lambda lt:1+3.6*ease((lt-.15)/.55)*(1-ease((lt-2.35)/.4))
    def fx(c,cam,lt,lv,g,f):
        if .1<=lt<.7:
            for j in range(6): bolt(c,cam,V(3+math.cos(j)*2,9,math.sin(j*2)*2),V(3+math.cos(j*3)*1.5,0,math.sin(j)*1.5),f*7+j,RC,.06)
        if 2.3<=lv<2.75:
            kk=(lv-2.3)/.45; line3(c,cam,V(.5,6.5,0),V(6.4,-.5,0),.5*(1-kk),C(150,215,255,230)); line3(c,cam,V(.5,6.5,0),V(6.4,-.5,0),.16*(1-kk),C(255,255,255),add=False)
    return dict(name="growing giant",dur=3.4,fx=fx,scale=scale,
      A=[a(.9,-3.5,0,'ready'),a(1.2,-6,0,'duck'),a(1.35,-6,0,'ready'),a(1.351,-4,0,'dash'),a(1.75,0,2.6,'dash'),a(2.1,2.0,4.6,'high'),a(2.3,4.4,2.6,'low',e=snap),a(2.75,5.8,0,'kneel',e=acc),a(3.0,5.8,0,'kneel'),a(3.001,-3.5,0,'ready')],
      B=[b(.6,3.5,0,'power'),b(.75,3.2,0,'axeup'),b(1.1,3.0,0,'punchR',e=acc),b(1.6,3.0,0,'punchR'),b(2.3,3.0,0,'hit',e=snap),b(2.85,3.6,0,'kneel')],
      blade=[(1.7,3.1),(2.1,2.5),(2.3,-1.1),(2.8,-.9),(3.1,.6)],hits=[(1.1,4,V(-3.6,0,0)),(2.3,4,V(3.4,2.6,0)),(2.75,3,V(5.8,0,0))],cracks=[(1.1,V(-3.6,0,0),6),(2.75,V(5.8,0,0),2.5)],slashes=[2.25],fast=[(1.35,2.3)],flash=[(2.35,.2,.6)],
      shots=[(0,.75,push((-4,.5,17),(-4,.5,21),(.3,3.4,0),1150,.05)),(.75,1.35,S((-9,2.6,17),(-1,3.2,0),1150,-.1)),(1.35,2.05,lambda u,t:(V(-5,3.2,17),PA(t)+V(1,1,0),1050,.12)),(2.05,2.45,S((-1,5,13),(2.6,4.0,0),1050,-.14)),(2.45,3.4,push((2.5,2.2,16),(2.5,2.2,17),(2.5,2.2,0),1150,.05))])
def mod_swordrain():
    def fx(c,cam,lt,lv,g,f):
        for i in range(40):
            r=random.Random(i+9); t0=.75+r.uniform(0,.9); x=r.uniform(.5,6.0); z=r.uniform(-2.5,2.5)
            if i<6: x,t0=3.2+(i-2.5)*.35,1.7+i*.02; z=(i%3-1)*.6
            hover=V(x-4,6+r.uniform(-1,1.5),z); land=V(x,.35,z); d=norm(land-hover); gg=snap((lt-.25-i*.012)*7)
            p=hover if lt<t0 else lerp(hover,land,clamp((lt-t0)/.16))
            if lt>2.1: gg*=max(0,1-(lt-2.1)/.3)
            if gg<=0: continue
            L=1.2*gg; line3(c,cam,p-d*L,p,.13,C(150,215,255,120)); line3(c,cam,p-d*L,p+d*.1,.05,C(255,255,255),add=False); line3(c,cam,p-d*L*1.25,p-d*L,.06,C(20,20,24),add=False)
    return dict(name="sword rain",dur=2.7,fx=fx,
      A=[a(.3,-3.5,0,'high',e=snap),a(1.6,-3.5,0,'high'),a(1.8,-3.5,0,'low',e=snap),a(2.3,-3.5,0,'ready')],
      B=[b(.7,3.0,0,'ready'),b(1.0,4.5,0,'dash',z=1,e=snap),b(1.25,2,0,'dash',z=-1.2,e=snap),b(1.5,3.8,0,'duck',z=.4,e=snap),b(1.85,3.2,0,'hit',e=snap),b(2.3,3.6,0,'kneel')],
      blade=[(.3,1.57),(1.6,1.57),(1.8,-.8),(2.3,-.3)],hits=[(1.85,3,V(3.2,1.2,0))],cracks=[(1.85,V(3.2,0,0),2)],slashes=[.75+i*.07 for i in range(12)],fast=[(.75,1.8)],
      shots=[(0,.7,push((-6,1.0,5),(-6.2,1.0,6),(-2.4,2.6,0),900,-.08)),(.7,1.7,push((-1,3.4,13),(.5,3.4,11),(2.2,2.0,0),1100,.1)),(1.7,2.7,S((1.0,.6,7),(3.0,1.4,0),1150,-.14))])
def mod_clones():
    CL=[]
    for i,(dx,dz) in enumerate(((1,0),(0,1),(0,-1),(.7,.75),(-.7,-.75))):
        yaw=math.atan2(-dz,-dx); d=V(dx,0,dz)/math.hypot(dx,dz); c0=V(3.5,0,0); s0=c0+d*3; s1=c0+d*.75; p='punchR' if i%2 else 'kick'
        CL.append([(0,s0[0],0,s0[2],yaw,'ready'),(.6,s0[0],0,s0[2],yaw,'dash'),(1.1,s1[0],0,s1[2],yaw,p,acc),(1.4,s1[0],0,s1[2],yaw,p),(1.9,3.5+d[0]*6,1.5,d[2]*6,yaw,'fall',snap),(3,3.5+d[0]*8,0,d[2]*8,yaw,'lie')])
    def fx(c,cam,lt,lv,g,f):
        if .15<=lt<2.1:
            for i,tr in enumerate(CL):
                al=min(1,(lt-.15-i*.05)*8)*(1 if lt<1.5 else 1-ease((lt-1.5)/.5))
                if al>0: n.plain(c,cam,tr,lt,WC,alpha=al)
        if 1.42<=lv<1.9:
            gg=(lv-1.42)/.45; q=cam.pr(V(3.5,1,0))
            if q:
                R=cam.F*(.3+gg*5)/q[2]; c.drawCircle(q[0],q[1],R,P(C(*RC,int(170*(1-gg))),blur=R*.12,add=True)); c.drawCircle(q[0],q[1],R,P(C(255,230,230,int(255*(1-gg))),stroke=max(2,R*.06),add=True))
    return dict(name="shadow clones",dur=2.6,fx=fx,
      A=[a(.5,-3.5,0,'charge'),a(1.6,-3.5,0,'charge'),a(1.9,-4.6,1.4,'air',e=snap),a(2.2,-4.4,0,'kneel')],
      B=[b(.6,3.5,0,'guard'),b(1.1,3.5,0,'duck'),b(1.35,3.5,0,'charge',e=snap),b(1.5,3.5,.6,'power',e=snap),b(2.2,3.5,0,'power')],
      blade=[(.3,1.2),(1.6,1.2)],hits=[(1.1,2,V(3.5,1.4,0)),(1.45,4,V(3.5,0,0))],cracks=[(1.45,V(3.5,0,0),3.5)],slashes=[],fast=[(.6,1.4)],
      shots=[(0,1.1,lambda u,t:(V(3.5+math.sin(lerp(.2,1.1,u))*9,4,math.cos(lerp(.2,1.1,u))*9),V(3.2,.9,0),1050,0)),(1.1,1.45,S((4.7,1.9,4),(3.5,1.2,0),1200,.14)),(1.45,2.6,push((1,2.5,10),(1,4.5,17),(1,1,0),1100))])
def mod_spikes():
    SP=[(.45+i*.07,V(1.8-i*.62,0,math.sin(i*2.1)*.25),.8+i*.3) for i in range(10)]
    def fx(c,cam,lt,lv,g,f):
        for T,pos,h in SP:
            if T<=lt<2.3:
                gg=snap((lt-T)*9)*(1-ease((lt-1.9)/.4))
                for dx,dz,hh in ((0,0,1),(.28,.3,.6),(-.25,-.28,.55)):
                    for off,col in ((0,(125,125,130)),(1,shade(RC,.35))):
                        p=m.clip_poly(cam,[pos+V(dx-.3+off*.3,0,dz),pos+V(dx*2,h*hh*gg*1.1,dz*2),pos+V(dx+.3,0,dz)])
                        if p: c.drawPath(p,P(C(*col)))
    return dict(name="ground spikes",dur=2.6,fx=fx,
      A=[a(.55,-3.5,0,'ready'),a(.7,-3.5,0,'dash'),a(1.05,-2.0,2.8,'dash'),a(1.4,.2,4.2,'dash'),a(1.7,1.8,4.0,'high'),a(1.9,2.8,1.0,'low',e=acc),a(2.2,2.8,0,'low')],
      B=[b(.2,3.5,1.6,'axeup',e=snap),b(.42,3.5,0,'kneel',e=acc),b(1.5,3.5,0,'kneel'),b(1.75,3.5,0,'block'),b(1.95,4.6,0,'hit',e=snap),b(2.3,4.0,0,'kneel')],
      blade=[(.7,3.0),(1.4,2.6),(1.7,2.3),(1.9,-.9)],hits=[(.42,4,V(2.6,0,0)),(1.9,3,V(3.6,1.2,0))],cracks=[(.42,V(2.6,0,0),3),(1.9,V(3,0,0),2)],slashes=[1.85],fast=[(.7,1.9)],
      shots=[(0,.45,push((4.6,.5,3),(4.6,.5,4),(3,1.6,0),950,-.12)),(.45,1.3,push((-7,3,8),(-7,3,7),(-.5,1.6,0),1000,.12)),(1.3,1.9,lambda u,t:(V(1,2,13),PA(t)*V(.6,.7,.6)+V(0,1,0),1100,-.06)),(1.9,2.6,S((1,1.4,9),(2,1.2,0),1150,.08))])
def mod_lightning():
    BO=[(.3,-3.5,0),(.55,-1.5,-1.5),(.8,1,1.8),(1.05,-1,-2),(1.3,2,1),(1.55,-2.5,.5),(.3,.5,2)]
    def fx(c,cam,lt,lv,g,f):
        for i,(T,x,z) in enumerate(BO):
            d=lt-T
            if 0<=d<.2: bolt(c,cam,V(x+2,22,z),V(x,0,z),i*7+f,RC,.14); orb(c,cam,V(x,.2,z),.5*(1-d/.2)+.05,RC,lt)
        if .1<=lt<1.6:
            J=m.skeleton(G['B'],g+lt)
            for j,kk in enumerate(('lh','rh','head')): bolt(c,cam,J[kk],J[kk]+V(random.Random(f+j).uniform(-1,1),random.Random(f+j+9).uniform(-.5,1.5),0),f*3+j,RC,.025,.18)
    return dict(name="lightning storm",dur=2.6,fx=fx,
      A=[a(.3,-3.5,0,'ready'),a(.45,-2,0,'dash',z=-1.5,e=snap),a(.7,1,0,'dash',z=.2,e=snap),a(.95,-1,0,'dash',z=1.8,e=snap),a(1.2,.5,0,'dash',z=-1.8,e=snap),a(1.5,-1.5,0,'duck',e=snap),a(1.75,2.7,0,'slash',e=acc),a(2.1,2.6,0,'slash')],
      B=[b(.15,3.5,0,'power'),b(1.55,3.5,0,'power'),b(1.75,3.6,0,'hit',e=snap),b(1.95,5.0,1.0,'air',e=snap),b(2.25,4.4,0,'kneel',e=acc)],
      blade=[(.3,.3),(1.5,.3),(1.75,-.3),(2.1,.2)],hits=[(1.75,4,V(3.4,1.3,0))],cracks=[(.3,V(-3.5,0,0),1.5),(1.3,V(2,0,1),1.5),(2.25,V(4.4,0,0),2)],slashes=[1.7],fast=[(.3,1.75)],
      shots=[(0,.45,push((5.5,1.4,4),(5.3,1.4,3.6),(3.2,1.6,0),1000,.1)),(.45,1.5,lambda u,t:(V(lerp(-3,3,u),5.5,12),V(0,.8,0),1100,lerp(.1,-.1,u))),(1.5,2.6,S((0,1.2,10),(1.5,1.3,0),1150,-.08))])
def mod_meteor():
    def mpos(lt): return lerp(V(6,15,0),V(.6,5,0),ease(lt/1.4) if lt<1.4 else 1)
    def fx(c,cam,lt,lv,g,f):
        if .1<=lt<2.3:
            cut=lt-1.5; R=2.3*ease((lt-.1)/.8)+.1; base=mpos(min(lt,1.5))
            for side,pos in ([(0,base)] if cut<0 else [(1,base+V(.3,-4.5*cut*cut-cut,-cut*5)),(-1,base+V(.3,-4.5*cut*cut-cut,cut*5))]):
                q=cam.pr(pos)
                if not q: continue
                r=cam.F*R/q[2]; c.save()
                if side: c.translate(side*-cut*r*1.5,0); c.clipRect(skia.Rect.MakeLTRB(q[0] if side<0 else q[0]-r*4,q[1]-r*4,q[0]+r*4 if side<0 else q[0],q[1]+r*4))
                c.drawCircle(q[0],q[1],r*1.6,P(C(255,90,30,130),blur=r*.4,add=True))
                c.drawCircle(q[0],q[1],r,P(C(255,255,255),sh=skia.GradientShader.MakeRadial((q[0]-r*.3,q[1]+r*.35),r*1.5,[C(255,230,150),C(255,100,30),C(100,20,25),C(30,8,16)],[0,.3,.65,1])))
                ra=random.Random(5)
                for j in range(16):
                    an=ra.uniform(0,6.28); d=ra.uniform(.1,.85)*r; c.drawCircle(q[0]+math.cos(an)*d,q[1]+math.sin(an)*d,r*ra.uniform(.05,.14),P(C(40,8,12,170)))
                c.restore()
        if .4<=lt<2.1:
            h=hand(G['A'],g+lt); L=9*snap((lt-.4)/.6)*(1-ease((lt-1.8)/.3)); ang=lerp(1.75,.15,acc((lt-1.38)/.22)); d=V(math.cos(ang),math.sin(ang),0)
            cols=((60,120,255),(90,200,255),(190,240,255))
            band(c,cam,h,h+d*L*.9,.34,.5,cols,lt); band(c,cam,h+d*L*.9,h+d*L*1.12,.5,.01,cols,lt)
    return dict(name="meteor sliced by a giant blade",dur=2.8,fx=fx,dark=(.1,1.7),
      A=[a(.3,-3.2,0,'charge'),a(.7,-3.2,0,'axeup',e=snap),a(1.35,-3.2,0,'axeup'),a(1.6,-2.8,0,'axedn',e=snap),a(2.2,-2.8,0,'axedn')],
      B=[b(.2,3.5,0,'axeup'),b(1.2,3.5,0,'axeup'),b(1.45,3.5,0,'punchR',e=snap),b(1.8,3.5,0,'punchR'),b(2.1,4.4,0,'block')],
      blade=[(.3,1.2),(2.2,.3)],hits=[(1.52,4,V(.4,4.6,0)),(2.05,4,V(.6,0,-4)),(2.1,3,V(1,0,4))],cracks=[(2.05,V(.6,0,-4),4),(2.1,V(1,0,4),3)],slashes=[1.45],fast=[(1.35,1.65)],flash=[(1.55,.3,.8)],
      shots=[(0,.5,push((-4,1.0,3.4),(-4.4,1.0,5),(1,4.5,0),850,-.1)),(.5,1.3,S((0,3,20),(.5,5,0),1150)),(1.3,2.8,lambda u,t:(V(lerp(-10,-11,u),3.2,lerp(6,10,ease(u))),V(.6,lerp(4.8,2.4,ease(u*1.3)),0),900,.1))])
def mod_rush():
    return dict(name="teleport rush",dur=2.4,fx=lambda *x:None,
      A=[a(.2,-3.2,0,'punchR',e=snap),a(.201,0,0,'kick',z=2,yaw=-PI/2),a(.45,0,0,'kick',z=1,yaw=-PI/2),a(.451,-2,2.5,'wind'),a(.65,-.6,2.5,'punchR',e=snap),a(.651,3,0,'wind',z=-1,yaw=PI),a(.9,1.8,0,'punchL',z=-1,yaw=PI,e=snap),a(.901,0,4,'axeup'),a(1.15,0,3.6,'slash',e=snap),a(1.151,-3,0,'dash',z=1),a(1.35,-.7,0,'punchR',e=snap),a(1.5,-.6,0,'punchL',e=snap),a(1.65,-.5,0,'kick',e=snap),a(1.85,-.4,0,'upper',e=snap),a(2.15,-2,0,'guard')],
      B=[b(.001,-2.2,0,'wind'),b(.2,-2.4,0,'block',e=snap),b(.201,0,0,'block',z=.1,yaw=PI/2),b(.45,0,0,'block',z=-.2,yaw=PI/2),b(.451,.6,2.5,'wind'),b(.65,.4,2.5,'block',e=snap),b(.651,.5,0,'wind',z=-1,yaw=0),b(.9,.7,0,'punchR',z=-1,yaw=0,e=snap),b(.901,0,2.0,'block'),b(1.15,0,1.6,'block'),b(1.151,3,0,'dash'),b(1.35,.6,0,'punchL',e=snap),b(1.5,.55,0,'punchR',e=snap),b(1.65,.55,0,'duck',e=snap),b(1.85,.9,2,'air',e=snap),b(2.15,2.5,0,'kneel')],
      blade=[(.45,.6),(.65,-.4),(.9,.5),(1.15,-1.0),(1.35,.3),(1.5,1.8),(1.65,-.5),(1.85,2.2)],
      hits=[(.2,2,V(-2.8,1.4,0)),(.45,2,V(0,1.4,.4)),(.65,2,V(0,3.8,0)),(.9,2,V(1.2,1.4,-1)),(1.15,3,V(0,3.2,0)),(1.35,1,V(0,1.4,0)),(1.5,1,V(0,1.5,0)),(1.65,1,V(0,1.3,0)),(1.85,3,V(.3,2,0))],cracks=[],slashes=[.6,1.1,1.8],fast=[(.2,1.9)],
      shots=[(0,.45,S((-1,1.2,7),(-1.5,1.2,0),1100,.15)),(.45,.65,S((0,1.2,9),(0,2.8,0),1100,-.15)),(.65,.9,S((1.5,2.4,6),(1.2,1.1,-1),1100,.12)),(.9,1.15,S((2.6,.3,7),(0,2.6,0),1000,-.2)),(1.15,1.95,lambda u,t:(m.orbit(V(0,1.2,0),lerp(6,5,u),lerp(-1,1,u),.2),V(0,1.2,0),1100,.08)),(1.95,2.4,S((0,.6,10),(0,1.6,0),1100,-.1))])
def finish_cut():
    def fx(c,cam,lt,lv,g,f):
        if .2<=lt<2.4:
            gg=ease((lt-.2)/1.0); p=V(3.5,3.6,0); R=.15+1.1*gg
            if lt<1.95:
                orb(c,cam,p,R,RC,lt)
                for j in range(4):
                    r=random.Random(f*7+j); bolt(c,cam,p,p+V(r.uniform(-3,3),r.uniform(-2,3),r.uniform(-2,2)),f+j,RC,.03,.3)
            else:
                d=(lt-1.95)/.45
                for s_ in (-1,1): orb(c,cam,p+V(s_*d*1.8,s_*d*1.2,0),R*(1-d),RC,lt)
    def cut(c,lv,surf,figs):
        if .9+.0<=0: return
        if 1.5<=lv<1.95:
            c.drawPaint(P(C(0,0,0))); figs()
            gg=snap((lv-1.5)/.07); th=22*(1-ease((lv-1.6)/.35))+3; p0=(-100,1220); p1=(-100+1280*gg,1220-560*gg)
            c.drawLine(*p0,*p1,P(C(150,215,255,200),stroke=th*3,blur=th)); c.drawLine(*p0,*p1,P(C(255,255,255),stroke=th))
        if 1.95<=lv<2.6:
            d=lv-1.95; off=45*snap(d*7)*(1-ease((d-.35)/.3)); img=surf.makeImageSnapshot(); c.drawPaint(P(C(255,255,255)))
            for sgn,pts in ((-1,[(-300,1352),(1380,612),(1380,-500),(-300,-500)]),(1,[(-300,1352),(1380,612),(1380,2500),(-300,2500)])):
                path=skia.Path(); path.addPoly([skia.Point(*p) for p in pts],True)
                c.save(); c.translate(sgn*off,sgn*off*.45); c.clipPath(path,True); c.translate(W/2,H/2); c.scale(1.12,1.12); c.translate(-W/2,-H/2); c.drawImage(img,0,0); c.restore()
    return dict(name="one-cut finish",winner=AN,dur=3.9,fx=fx,post=cut,dark=(.2,2.0),
      A=[a(.4,-3.5,0,'sheath'),a(1.42,-3.5,0,'sheath'),a(1.45,-3.5,0,'dash'),a(1.56,6.0,0,'slash',e=snap),a(2.6,6.0,0,'slash'),a(3.0,6.0,0,'stand'),a(3.4,6.0,0,'sheath'),a(3.9,6.0,0,'sheath')],
      B=[b(.2,3.5,0,'power'),b(.5,3.5,0,'axeup'),b(1.95,3.5,0,'axeup'),b(2.05,3.5,0,'hit',e=snap),b(2.8,3.9,0,'kneel'),b(3.3,4.6,0,'lie',e=acc),b(3.9,4.6,0,'lie')],
      blade=[(.3,-2.6),(1.45,-2.6),(1.56,.25),(2.6,-.7),(3.4,-2.6),(3.9,-2.6)],sheath=[(.3,1.45),(3.4,4)],
      hits=[(1.95,4,V(3.5,1.4,0))],cracks=[(1.95,V(3.5,0,0),5)],slashes=[1.46],fast=[],flash=[(1.95,.3,1)],
      shots=[(0,.9,push((1.2,.3,9),(1.2,.3,12),(3,2.4,0),1100,-.08)),(.9,1.42,push((-3.2,1.2,3),(-3.3,1.2,2.6),(-3.5,1.1,0),1100)),(1.42,1.95,S((.6,1.6,17),(.6,1.6,0),1150)),(1.95,2.8,push((2,1.6,10),(2,1.6,11),(3.2,1.8,0),1100,.06)),(2.8,3.9,push((4.8,1.2,11),(5,1.2,13),(5,1.0,0),1100))])
def finish_blast():
    def fx(c,cam,lt,lv,g,f):
        cl=lambda x:lerp(0,-3.6,acc(x))
        ha=hand(G['A'],g+lt); hb=hand(G['B'],g+lt)
        if .2<=lt<.9:
            gg=ease((lt-.2)/.7); orb(c,cam,ha,.05+.22*gg,(90,200,255),lt); orb(c,cam,hb,.05+.22*gg,RC,lt)
        if .9<=lt<2.35:
            gg=snap((lt-.9)/.2); meet=V(0 if lt<1.6 else cl((lt-1.6)/.55),1.3,0)
            cols=((shade(RC,.55),RC,shade(RC,1.5)))
            if lt<2.15: band(c,cam,ha,ha+(meet-ha)*gg,.08,.5,((0,80,220),(40,170,255),(170,230,255)),lt)
            band(c,cam,hb,hb+(meet-hb)*gg,.08,.55,cols,lt)
            if gg>.9: orb(c,cam,meet,.55+.2*math.sin(lt*50)+max(0,lt-2.15)*6,RC,lt)
    return dict(name="final beam clash",winner=BN,dur=3.8,fx=fx,dark=(.2,2.3),
      A=[a(.2,-3.5,0,'charge'),a(.85,-3.5,0,'charge'),a(1.0,-3.4,0,'fire',e=snap),a(2.1,-3.8,0,'fire'),a(2.4,-6,1.2,'air',e=snap),a(2.9,-7,0,'lie',e=acc),a(3.8,-7,0,'lie')],
      B=[b(.2,3.5,0,'charge'),b(.85,3.5,0,'charge'),b(1.0,3.4,0,'fire',e=snap),b(2.4,3.2,0,'fire'),b(2.9,3.2,0,'stand'),b(3.8,3.0,0,'stand')],
      blade=[(.2,3.0),(3.8,3.0)],hits=[(1.0,3,V(0,1.3,0)),(2.15,4,V(-3.5,1.3,0))],cracks=[(1.0,V(0,0,0),3),(2.15,V(-3.5,0,0),6)],slashes=[],fast=[(1.0,2.1)],flash=[(2.2,.6,1)],
      shots=[(0,.45,push((-5.4,1.2,2.6),(-5.2,1.2,2.2),(-3.4,1.2,0),1000,-.1)),(.45,.9,push((5.4,1.2,2.6),(5.2,1.2,2.2),(3.4,1.2,0),1000,.1)),(.9,1.7,push((0,1.4,13),(0,1.4,11.5),(0,1.3,0),1100)),(1.7,2.2,S((-7.5,2,4),(-.5,1.2,0),950,.08)),(2.2,2.9,push((-4,1.9,9),(-4,1.9,10),(-4.5,1.2,0),1100,.12)),(2.9,3.8,push((-1,3,16),(-1,6,22),(-1.5,.5,0),1100))])

def _powerup(side):
    ish=(side=='A'); X=-3.5 if ish else 3.5; trk=(lambda: G['A']) if ish else (lambda: G['B'])
    COL=(255,225,90) if ish else RC
    def fx(c,cam,lt,lv,g,f):
        if .1<=lt<1.9:
            J=m.skeleton(trk(),g+lt); gg=ease(min(1,(lt-.1)/1.2)); wh=(255,255,255) if lt>1.3 else COL
            for j,kk in enumerate(('head','lh','rh','lf','rf')):
                if kk in J: orb(c,cam,J[kk],.08+.2*gg*(1+.3*math.sin(lt*40+j)),wh if j%2 else COL,lt)
            for i in range(14):
                ra=random.Random(i*13); an=ra.uniform(0,6.283); r=ra.uniform(.5,1.6)
                orb(c,cam,V(X+math.cos(an+lt*3)*r,(lt*3.2+ra.uniform(0,4))%4.2,math.sin(an+lt*3)*r),.05+.04*gg,COL,lt)
            for j in range(4):
                ra=random.Random(f*5+j); an=ra.uniform(0,6.283)
                bolt(c,cam,V(X+math.cos(an)*1.2,0,math.sin(an)*1.2),V(X+math.cos(an)*.6,3.5+ra.uniform(0,2),math.sin(an)*.6),f*7+j,COL,.05*gg+.02,.25)
        if 1.3<=lt<1.75:
            rr_=(lt-1.3)/.45
            for ring in range(3):
                R=.8+rr_*(7+ring*2)
                pts=[V(X+math.cos(i/30*6.283)*R,.15+ring*.05,math.sin(i/30*6.283)*R) for i in range(31)]
                for p0,p1 in zip(pts,pts[1:]): bolt(c,cam,p0,p1,i+ring,COL,.12*(1-rr_)+.02,0)
    pose='charge' if ish else 'power'
    mine=[(.2,X,0,'ready' if ish else 'guard'),(.5,X,0,pose),(1.3,X,0,pose),(1.45,X,0,'fire' if ish else 'power'),(1.95,X,0,'ready' if ish else 'guard')]
    mk=a if ish else b
    other=[(.2,-X,0,'guard' if ish else 'ready'),(1.9,-X,0,'block' if ish else 'ready')]
    mk2=b if ish else a
    ex=-1 if ish else 1
    return dict(name=("hero power-up" if ish else "rival power-up"),dur=2.2,fx=fx,dark=(.1,1.8),
      A=[mk(*q) if ish else mk2(*q) for q in (mine if ish else other)],
      B=[mk2(*q) if ish else mk(*q) for q in (other if ish else mine)],
      blade=[],hits=[],cracks=[(.4,V(X,0,0),3),(1.3,V(X,0,0),9)],slashes=[],fast=[],flash=[(1.35,.4,1)],
      shots=[(0,.9,push((X+ex*2.4,.4,3.2),(X+ex*1.2,.8,2.4),(X,1.3,0),1000,-.12*ex)),(.9,1.4,S((X+ex*1.2,2.3,4.2),(X,1.6,0),1150,.1*ex)),(1.4,2.2,lambda u,t:(V(lerp(X,X*.4,u),2.5,lerp(13,16,u)),V(0,1.5,0),1000,0))])
def mod_powerup_a(): return _powerup('A')
def mod_powerup_b(): return _powerup('B')
MODS=[mod_fists,mod_waves,mod_portals,mod_blackhole,mod_chains,mod_giant,mod_swordrain,mod_clones,mod_spikes,mod_lightning,mod_meteor,mod_rush]
def intro():
    return dict(name="intro",dur=.9,fx=lambda *x:None,A=[a(.6,-3.5,0,'sheath'),a(.9,-3.5,0,'ready')],B=[b(.45,3.5,0,'stand'),b(.7,3.5,0,'power')],blade=[],sheath=[(0,.7)],hits=[],cracks=[],slashes=[],fast=[],
      shots=[(0,.45,push((0,1.2,13),(0,1.2,11),(0,1.2,0),1100)),(.45,.9,lambda u,t:(V(2.2,1.6,2.4),V(3.5,1.3,0),lerp(1000,1300,snap(u)),-.1))])
# ---------------- build timeline
chosen=RNG.sample([q for q in MODS if not(os.environ.get('NEWLOOK') and q in (mod_swordrain,mod_waves,mod_meteor))],5); fin=finish_blast if os.environ.get('NEWLOOK') else RNG.choice([finish_cut,finish_blast])
if os.environ.get("MAXMODE"):
    _pool=[q for q in MODS if q not in (mod_swordrain,mod_waves,mod_meteor)]; RNG.shuffle(_pool)
    _pool.insert(3,mod_powerup_a); _pool.insert(7,mod_powerup_b); chosen=_pool
scenes=[intro()]+[f_() for f_ in chosen]+[fin()]
A=[a(0,-3.5,0,'sheath')]; Bk=[b(0,3.5,0,'stand')]; HITS=[]; CRACK=[]; BL=[(0,-2.6)]; SH=[]; t0=0
for i,sc in enumerate(scenes):
    sc['t0']=t0; d=sc['dur']
    for key,tr,home,mk in (('A',A,AH,a),('B',Bk,BH,b)):
        ks=sc[key]
        for q in ks:
            if 0<q[0]<=d: tr.append((q[0]+t0,)+tuple(q[1:]))
        if i<len(scenes)-1 and (not ks or ks[-1][0]<d-.01): tr.append(mk(t0+d,home[0],home[1],home[2]))
    if i: BL.append((t0+.05,.6))
    BL+=[(t0+x,y) for x,y in sc['blade']]
    if i<len(scenes)-1: BL.append((t0+d-.02,.6))
    HITS+=[(t0+x,p,pos) for x,p,pos in sc['hits']]; CRACK+=[(t0+x,pos,s_) for x,pos,s_ in sc['cracks']]
    SH+=[(t0+x,t0+y) for x,y in sc.get('sheath',[])]
    t0+=d
DUR=t0; BL.sort(key=lambda q:q[0]); HITS.sort(key=lambda q:q[0])
G['A'],G['B']=A,Bk; m.A=n.A=k.A=A; m.B=n.B=Bk
m.HITS=n.HITS=HITS; n.CRACK=CRACK; k.sheathed=lambda t:any(x<=t<y for x,y in SH)
def blade_ang(t):
    for (x,u),(y,v) in zip(BL,BL[1:]):
        if x<=t<y:
            kk=snap((t-x)/(y-x)) if y-x<.35 else ease((t-x)/(y-x)); return lerp(u,v,kk)
    return BL[-1][1]
k.blade_ang=blade_ang
rr=random.Random(SEED*3+1); m.ROCKS.clear()
for i in range(46):
    an=rr.uniform(0,6.283); d=rr.uniform(12,34); h=rr.uniform(.6,3) if d<20 else rr.uniform(2,8)
    m.ROCKS.append((V(math.cos(an)*d,0,math.sin(an)*d),rr.uniform(.4,1.3),h,[rr.uniform(.7,1.2) for _ in range(6)],rr.uniform(0,6)))
TINT=rr.choice([(78,78,81),(70,76,90),(88,74,72),(72,84,76),(82,72,90)])
if os.environ.get("NEWLOOK"):
    TH=[((255,150,70),(255,196,120),(120,80,60),(1.6,1.0,.7)),((60,120,200),(190,225,255),(205,225,245),(1.3,1.4,1.6)),((40,18,70),(230,70,150),(40,20,50),(1.7,.6,1.2)),((22,60,50),(120,200,150),(40,70,55),(.7,1.4,.9)),((90,20,18),(255,120,40),(60,25,20),(1.8,.8,.5))]
    th=rr.choice(TH); TINT=th[0]; n.GC=th[2]; n.RK=th[3]; n.LW=.17; n.HR=.27
    k.katana=lambda *x:None
def tele(tr):
    return [(y[0],V(*x[1:4]),V(*y[1:4])) for x,y in zip(tr,tr[1:]) if y[0]-x[0]<.02 and np.linalg.norm(V(*x[1:4])-V(*y[1:4]))>.6]
TPA,TPB=tele(A),tele(Bk)
def scene_at(t):
    return next((s_ for s_ in scenes if s_['t0']<=t<s_['t0']+s_['dur']),scenes[-1])
def speedlines(c,tv,cx=W/2,cy=H/2,col=(255,255,255),count=60,alpha=(40,120),r0r=(520,800),w=(.003,.012)):
    ra=random.Random(int(tv*30))
    for j in range(count):
        an=ra.uniform(0,6.283); r0=ra.uniform(*r0r); ww=ra.uniform(*w); path=skia.Path()
        path.moveTo(cx+math.cos(an)*r0*.85,cy+math.sin(an)*r0*1.25); path.lineTo(cx+math.cos(an-ww)*2300,cy+math.sin(an-ww)*2300); path.lineTo(cx+math.cos(an+ww)*2300,cy+math.sin(an+ww)*2300); path.close()
        c.drawPath(path,P(C(*col,int(ra.uniform(*alpha)))))
def frame(f,surf):
    tv=f/FPS; t=m.warp(tv); c=surf.getCanvas(); c.resetMatrix()
    sc=scene_at(t); sv=scene_at(tv); lt=t-sc['t0']; lv=tv-sv['t0']
    sh_=next((x for x in sv['shots'] if x[0]<=lv<x[1]),sv['shots'][-1]); u=clamp((lv-sh_[0])/(sh_[1]-sh_[0]))
    eye,tgt,F,roll=sh_[2](u,t)
    sh=0
    for T,p,_ in HITS:
        d=tv-T
        if 0<=d<.35: sh=max(sh,p*p*2.5*(1-d/.35)**2)
    r=random.Random(f); cam=Cam(eye,tgt,F*1.04,roll+r.uniform(-1,1)*sh*.0006)
    punch=1.04+max([0]+[.09*(1-(tv-T)/.22) for T,p,_ in HITS if p>=3 and 0<=tv-T<.22])
    c.save(); c.translate(W/2+r.uniform(-sh,sh),H/2+r.uniform(-sh,sh)); c.scale(punch,punch); c.translate(-W/2,-H/2)
    dk=0
    if 'dark' in sc: x,y=sc['dark']; dk=ease((lt-x)/.4)*(1-ease((lt-y)/.3))*.55
    kk=1-dk*.6
    c.drawPaint(P(C(0,0,0),sh=skia.GradientShader.MakeRadial((W/2,H*.4),1400,[C(*[x*kk for x in TINT]),C(*[x*kk*.5 for x in TINT])],[0,1])))
    n.ground(c,cam,t,dk)
    for rk in sorted(m.ROCKS,key=lambda q:-np.linalg.norm(q[0]-cam.e)): m.draw_rock(c,cam,rk,dk)
    grow=sc['scale'](lt) if 'scale' in sc else 1
    if grow>1.02: figure(c,cam,Bk,t,RC,grow)
    else: n.who(c,cam,Bk,t,RC)
    hide=sc.get('winner')==AN and 1.46<=lv<1.56
    if not hide: n.who(c,cam,A,t,WC); k.katana(c,cam,t)
    sc['fx'](c,cam,lt,tv-sc['t0'],sc['t0'],f)
    for lst,col in ((TPA,WC),(TPB,RC)):
        for T,p0,p1 in lst:
            d=tv-T
            if 0<=d<.14 and np.linalg.norm(p0-p1)<12:
                for pos in (p0,p1):
                    ra=random.Random(int(T*100))
                    for j in range(12):
                        o=V(ra.uniform(-.35,.35),ra.uniform(.1,1.9),ra.uniform(-.3,.3)); L=ra.uniform(.4,1.3)*(1-d/.14)
                        line3(c,cam,pos+o-V(0,L/2,0),pos+o+V(0,L/2,0),.035,C(*col,int(255*(1-d/.14))))
    for num,(T,p,pos) in enumerate(HITS):
        d=t-T
        if d<0 or d>1.0: continue
        q=cam.pr(pos)
        if q and d<.16:
            R=cam.F*(.1+p*.07)/q[2]*(1+d*6); path=skia.Path()
            for j in range(24):
                an=j/24*6.283; rad=R*(1.6 if j%2==0 else .3)*random.Random(num*99+j).uniform(.6,1.3); pt=(q[0]+math.cos(an)*rad,q[1]+math.sin(an)*rad)
                path.moveTo(*pt) if j==0 else path.lineTo(*pt)
            path.close(); c.drawPath(path,P(C(255,245,220,int(235*(1-d/.16))),add=True))
        for j in range(p*11):
            ra=random.Random(num*1000+j); dv=V(ra.uniform(-1,1),ra.uniform(-.2,1),ra.uniform(-1,1)); spd=ra.uniform(3,6+p*2.5)
            x=pos+dv*spd*d+V(0,-6*d*d,0)
            if x[1]<0: x[1]=0
            u_=cam.pr(x)
            if not u_: continue
            if p>=3 and j%3==0:
                sz=cam.F*ra.uniform(.03,.1)/u_[2]; c.drawRect(skia.Rect.MakeXYWH(u_[0]-sz,u_[1]-sz*.7,sz*2,sz*1.4),P(C(24,24,26,int(255*(1-d)))))
            elif d<.4:
                v_=cam.pr(x-dv*spd*.04)
                if v_: c.drawLine(u_[0],u_[1],v_[0],v_[1],P(C(255,210,130,int(255*(1-d/.4))),stroke=max(1.5,cam.F*.018/u_[2]),add=True))
    c.restore()
    if any(x<=tv-sv['t0']<y for x,y in sv['fast']): speedlines(c,tv)
    cutscene=sv.get('winner')==AN and lv>=1.5
    for T,p,pos in HITS:
        d=tv-T
        if p>=3 and not cutscene and 0<=d<(.1 if p>=4 else .067):
            inv=d>=.05; bg,fg=((0,0,0),(255,255,255)) if inv else ((255,255,255),(0,0,0))
            c.drawPaint(P(C(*bg))); q=cam.pr(pos); cx,cy=(q[0],q[1]) if q else (W/2,H/2)
            speedlines(c,tv,min(900,max(180,cx)),min(1600,max(320,cy)),fg,70,(255,255),(120,460),(.006,.028))
            figure(c,cam,A,t,fg); figure(c,cam,Bk,t,fg,grow)
    if 'post' in sv:
        def figs():
            figure(c,cam,Bk,t,RC)
            if lv>1.6: figure(c,cam,A,t,WC); k.katana(c,cam,t)
        sv['post'](c,lv,surf,figs)
    fl=max([0]+[v*(1-(tv-sv['t0']-x)/d_) for x,d_,v in sv.get('flash',[]) if x<=tv-sv['t0']<x+d_])
    if fl: c.drawPaint(P(C(255,255,255,int(255*fl))))
    c.drawPaint(P(C(0,0,0),sh=skia.GradientShader.MakeRadial((W/2,H/2),1150,[C(0,0,0,0),C(0,0,0,0),C(0,0,0,110)],[0,.55,1])))
    fade=max(1-tv/.15,(tv-DUR+.4)/.4)
    if fade>0: c.drawPaint(P(C(0,0,0,int(255*min(1,fade)))))
    return surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)
def audio(path):
    R=44100; N_=int(DUR*R); mus=np.zeros(N_+R*3); fx=np.zeros(N_+R*3); rng=np.random.default_rng(SEED)
    T=lambda d: np.arange(int(d*R))/R
    def add(bf,at,x):
        i=max(0,int(at*R)); x=x[:max(0,len(bf)-i)]; bf[i:i+len(x)]+=x
    def lp(x,q): return np.convolve(x,np.ones(q)/q,'same')
    noise=lambda e: rng.uniform(-1,1,len(e))
    def kick(g): e=T(.3); return g*np.exp(-11*e)*np.sin(2*np.pi*(46*e+4*(1-np.exp(-28*e))))
    def snare(g): e=T(.18); return g*np.exp(-20*e)*(noise(e)+.5*np.sin(2*np.pi*200*e))
    def tone(f,d,g,dec): e=T(d); return g*np.exp(-dec*e)*np.minimum(1,e/.008)*(2*((f*e)%1)-1)
    am=random.Random(SEED+5); beat=60/am.choice([160,170,180]); base=am.choice([65.4,73.4,82.4])
    mult=[1,am.choice([1.06,1.19]),1,am.choice([1.33,1.5,.89])]; riff=am.sample([4,5,6,8,9,10,12,3],8)
    j=0
    for x in np.arange(.9,DUR-scenes[-1]['dur'],beat/4):
        if j%8 in (0,3,6): add(mus,x,kick(.4))
        if j%8==4: add(mus,x,snare(.22))
        add(mus,x,(.045 if j%2==0 else .025)*np.exp(-90*T(.06))*noise(T(.06)))
        root=base*mult[(j//16)%4]
        if j%2==0: add(mus,x,lp(tone(root,beat/2,.13,7),16))
        add(mus,x,lp(tone(root*riff[j%8],.14,.035,14),7)); j+=1
    def whoosh(at,d,g): e=T(d); add(fx,at,g*lp(noise(e),8)*np.sin(np.pi*e/d)**2*2)
    def boom(at,g,d=1.2): e=T(d); add(fx,at,g*np.exp(-3.4*e)*(np.sin(2*np.pi*(34*e+2.6*(1-np.exp(-14*e))))+2.2*lp(noise(e),55)))
    def shing(at,g=.2,d=.45):
        e=T(d); nz=noise(e); add(fx,at,g*((nz-lp(nz,6))*np.exp(-22*e)*1.4+np.exp(-7*e)*(np.sin(2*np.pi*3150*e)+.6*np.sin(2*np.pi*4730*e)+.4*np.sin(2*np.pi*6320*e))*.35))
    def riser(at,d,g):
        e=T(d); ph=np.cumsum(80+420*(e/d)**2)/R
        add(fx,at,g*np.minimum(1,e/.15)*np.minimum(1,(d-e)/.08)*(np.sin(2*np.pi*ph)*.6+np.sin(2*np.pi*ph*1.51)*.3+lp(noise(e),5)*(.3+.7*e/d)))
    for t_,p,_ in HITS:
        e=T(.16); add(fx,t_,(.22+p*.08)*np.exp(-30*e)*(noise(e)*np.exp(-20*e)+np.sin(2*np.pi*(95*e+3*(1-np.exp(-40*e))))*1.6))
        if p>=3: boom(t_,.2+.06*p)
        elif p==2: boom(t_,.14,.5)
        whoosh(t_-.14,.16,.18)
    for sc in scenes:
        for x in sc['slashes']: shing(sc['t0']+x,.18); whoosh(sc['t0']+x-.05,.18,.25)
        if 'dark' in sc: riser(sc['t0']+sc['dark'][0],min(1.2,sc['dark'][1]-sc['dark'][0]),.18)
        if sc is not scenes[0]: whoosh(sc['t0']-.1,.3,.25)
    for x,_,_ in TPA+TPB: whoosh(x,.12,.25)
    if scenes[-1].get('winner')==AN:
        x=scenes[-1]['t0']; shing(x+1.48,.55,1.3); boom(x+1.95,.85,2.0); shing(x+3.4,.15,.2)
    e=T(.9); add(fx,0,.45*lp(noise(e),90)*np.minimum(1,(.9-e)/.3))
    y=np.tanh((mus*.95+fx)*1.1)[:N_]*.92; y[-int(.5*R):]*=np.linspace(1,0,int(.5*R))
    with wave.open(path,'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(R); w.writeframes((y*32000).astype(np.int16).tobytes())
INFO=dict(seed=SEED,hero=AN+" (katana)",rival=BN,powers=[s_['name'] for s_ in scenes[1:]],winner=scenes[-1]['winner'],seconds=round(DUR,1))
NF=int(DUR*FPS)
def render(part,of,out):
    surf=skia.Surface(W,H)
    pr=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgba","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","veryfast","-crf","20","-threads","1","-pix_fmt","yuv420p",out],stdin=subprocess.PIPE)
    for f in range(part*NF//of,(part+1)*NF//of): pr.stdin.write(frame(f,surf).tobytes())
    pr.stdin.close(); pr.wait()
if __name__=="__main__":
    mode=sys.argv[2] if len(sys.argv)>2 else "all"
    if mode=="preview":
        from PIL import Image
        surf=skia.Surface(W,H); S_=Image.new("RGB",(270*9,480*4))
        for i in range(36): S_.paste(Image.fromarray(frame(int((i+.5)*NF/36),surf),"RGBA").convert("RGB").resize((270,480)),((i%9)*270,(i//9)*480))
        S_.save("preview.png"); print(json.dumps(INFO))
    elif mode.startswith("part"):
        i=int(mode[4:]); render(i,4,f"part_{SEED}_{i}.mp4")
    else:
        env=dict(os.environ,OMP_NUM_THREADS="1"); jobs=max(1,min(4,os.cpu_count() or 2))
        todo=list(range(4)); running=[]
        while todo or running:
            while todo and len(running)<jobs: running.append(subprocess.Popen([sys.executable,os.path.abspath(__file__),str(SEED),f"part{todo.pop(0)}"],env=env))
            p=running.pop(0)
            if p.wait()!=0: sys.exit("render failed")
        audio(f"a_{SEED}.wav")
        with open(f"l_{SEED}.txt","w") as l: l.write("".join(f"file part_{SEED}_{i}.mp4\n" for i in range(4)))
        out=f"fight_{SEED}.mp4"
        subprocess.run(["ffmpeg","-y","-loglevel","error","-f","concat","-i",f"l_{SEED}.txt","-i",f"a_{SEED}.wav","-c:v","copy","-c:a","aac","-b:a","160k","-movflags","+faststart","-shortest",out],check=True)
        subprocess.run(["ffmpeg","-y","-loglevel","error","-i",out,"-vf",f"fps=16/{DUR},scale=270:480,tile=8x2","-frames:v","1","check.png"],check=True)
        for x in [f"part_{SEED}_{i}.mp4" for i in range(4)]+[f"a_{SEED}.wav",f"l_{SEED}.txt"]: os.remove(x)
        json.dump(INFO,open("info.json","w")); print(json.dumps(INFO))
