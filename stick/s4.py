import math,random,sys,subprocess,wave,numpy as np,skia
import s as m
import s3 as n
from s import V,C,P,norm,clamp,ease,snap,acc,lerp,Cam,orbit,POSES,PS
from s3 import WC,RC,line3,band,flatorb,bolt
W,H,FPS,DUR=1920,1080,30,23.0
PI=math.pi; Y=V(0,1,0)
POSES.update(
 sheath=PS(.66,.34,(.12,-.42,-.16),(.2,-.38,-.14),(.42,0,-.22),(-.5,0,.22)),
 slash=PS(.6,.42,(-.3,-.2,-.4),(.62,.1,.34),(.62,0,-.22),(-.6,0,.22)),
 high=PS(.88,-.1,(.1,.34,-.1),(.04,.46,.1),(.3,0,-.22),(-.35,0,.22)),
 low=PS(.55,.5,(.3,-.35,-.1),(.52,-.3,.08),(.55,0,-.22),(-.55,0,.22)),
)
def K(t,x,y,pose,z=0,yaw=None,e=None,d=0): return (t,x,y,z,yaw if yaw is not None else d,pose)+((e,) if e else ())
def a(t,x,y,p,z=0,e=None,yaw=0): return K(t,x,y,p,z,yaw,e)
def b(t,x,y,p,z=0,e=None,yaw=PI): return K(t,x,y,p,z,yaw,e)
A=[a(0,-4,0,'sheath'),a(1.65,-4,0,'sheath'),a(1.8,-3.4,0,'slash',e=snap),a(2.15,-3.4,0,'slash'),a(2.151,-1.5,0,'high'),a(2.4,-1.5,0,'low',e=snap),a(2.401,.5,1.6,'high'),a(2.65,.5,1.4,'slash',e=snap),
 a(3.2,-3,0,'ready'),a(3.35,-3,0,'high',e=snap),a(3.5,-3,0,'low',e=snap),a(3.7,-3,0,'slash',e=snap),a(3.95,-3,0,'high',e=snap),a(4.15,-3,0,'low',e=snap),a(4.5,-3,0,'high'),a(4.7,-3,0,'slash',e=snap),
 a(5.2,-2.5,0,'guard'),a(5.9,-2.5,0,'guard'),a(6.0,-2.5,0,'hit',e=snap),a(6.35,0,1.0,'air',e=snap),a(6.6,.5,0,'kneel'),a(6.601,-1,0,'high'),a(6.85,-1,0,'slash',e=snap),
 a(7.3,-2,0,'ready'),a(8.6,.6,.6,'air'),a(8.9,1.0,.8,'air'),a(9.05,1.0,.5,'high'),a(9.2,1.2,0,'low',e=snap),a(9.7,-1,0,'ready'),
 a(10.2,-2.5,0,'stand'),a(10.9,-2.5,0,'power'),a(11.15,-2.5,0,'slash',e=snap),a(11.6,-3.5,0,'guard'),
 a(12.6,-3.5,0,'ready'),a(13.0,-6,0,'duck'),a(13.3,-6,0,'ready'),a(13.31,-4,0,'dash'),a(13.8,0,2.6,'dash'),a(14.2,2.6,5.6,'high'),a(14.4,4.6,3.0,'low',e=snap),a(14.8,6.8,0,'kneel',e=acc),a(15.0,6.8,0,'kneel'),
 a(15.001,-4,0,'stand'),a(15.3,-4,0,'high',e=snap),a(16.5,-4,0,'high'),a(16.7,-4,0,'low',e=snap),a(17.2,-4,0,'stand'),a(17.6,-4,0,'sheath'),a(18.9,-4,0,'sheath'),
 a(18.95,-4,0,'dash'),a(19.08,6.6,0,'slash',e=snap),a(20.3,6.6,0,'slash'),a(20.8,6.6,0,'stand'),a(21.5,6.6,0,'sheath'),a(23,6.6,0,'sheath')]
Bk=[b(0,4,0,'stand'),b(.8,4,0,'power'),b(1.2,4,0,'wind'),b(1.4,4,0,'punchR',e=snap),b(1.75,4,0,'wind'),b(1.9,4,0,'punchL',e=snap),b(2.15,4,0,'wind'),b(2.35,4,0,'punchR',e=snap),b(2.8,3.6,0,'guard'),
 b(3.2,3.5,0,'guard'),b(3.55,3.5,0,'duck',e=snap),b(3.75,3.5,1.4,'air',e=snap),b(3.95,3.5,0,'duck',z=1.3,e=snap),b(4.2,3.5,0,'guard',z=-1.3,e=snap),b(4.5,3.5,0,'block'),b(4.75,4.2,0,'hit',e=snap),
 b(5.2,3.5,0,'power'),b(5.6,3.0,0,'wind'),b(5.9,3.0,0,'punchR',e=snap),b(6.35,3.0,0,'punchR'),b(6.6,3,0,'guard'),b(6.85,3.6,0,'hit',e=snap),
 b(7.3,3.8,0,'power'),b(7.6,3.8,0,'fire',e=snap),b(9.2,3.8,0,'fire'),b(9.45,4.8,0,'hit',e=snap),b(10.0,3.8,0,'kneel'),b(10.3,3.5,0,'fire',e=snap),b(11.1,3.5,0,'fire'),b(11.3,4,0,'hit',e=snap),
 b(11.6,3.5,0,'power'),b(12.4,3.5,0,'power'),b(12.7,3.2,0,'axeup'),b(13.0,3.0,0,'punchR',e=acc),b(13.5,3.0,0,'punchR'),b(14.2,3.0,0,'guard'),b(14.4,3.0,0,'hit',e=snap),b(14.95,3.6,0,'kneel'),
 b(15.001,3,0,'stand'),b(15.6,3,0,'ready'),b(15.9,4.5,0,'dash',z=1,e=snap),b(16.15,2,0,'dash',z=-1.2,e=snap),b(16.4,3.8,0,'duck',z=.4,e=snap),b(16.7,3,0,'hit',e=snap),b(17.2,3.5,0,'kneel'),
 b(17.7,3.5,0,'power'),b(18.1,3.5,0,'axeup'),b(19.0,3.5,0,'axeup'),b(20.45,3.5,0,'axeup'),b(20.55,3.5,0,'hit',e=snap),b(21.3,3.9,0,'kneel'),b(21.9,4.6,0,'lie',e=acc),b(23,4.6,0,'lie')]
m.A=n.A=A; m.B=n.B=Bk
def tele(tr):
    out=[]
    for x,y in zip(tr,tr[1:]):
        if y[0]-x[0]<.02 and np.linalg.norm(V(*x[1:4])-V(*y[1:4]))>.6: out.append((y[0],V(*x[1:4]),V(*y[1:4])))
    return out
TPA,TPB=tele(A),tele(Bk)
# blade angle (0 = forward, pi/2 = up)
BL=[(0,-2.6),(1.65,-2.6),(1.8,.5),(2.15,.6),(2.16,2.0),(2.4,-.8),(2.41,2.2),(2.65,-.3),(3.2,.6),(3.35,2.3),(3.5,-.9),(3.7,.4),(3.95,2.3),(4.15,-.9),(4.5,2.4),(4.7,0),(5.9,1.0),(6.35,2.5),(6.6,2.2),(6.85,-.4),(7.3,.4),(8.9,2.2),(9.05,2.4),(9.2,-1.0),(9.7,.3),(10.9,.6),(11.15,-.6),(11.6,.8),(13.8,3.1),(14.2,2.5),(14.4,-1.1),(15.0,-.9),(15.3,1.57),(16.5,1.57),(16.7,-.8),(17.2,-.6),(17.6,-2.6),(18.95,-2.6),(19.08,.25),(20.8,-.7),(21.5,-2.6),(23,-2.6)]
def blade_ang(t):
    for (x,u),(y,v) in zip(BL,BL[1:]):
        if x<=t<y:
            k=snap((t-x)/(y-x)) if y-x<.35 else ease((t-x)/(y-x)); return lerp(u,v,k)
    return BL[-1][1]
def sheathed(t): return t<1.65 or 17.6<=t<18.95 or t>=21.5
def blade_line(t):
    J=m.skeleton(A,t); h=J['rh']; f=J['fwd']; an=blade_ang(t); d=f*math.cos(an)+Y*math.sin(an)
    return h,h+d*1.45,d
BLUEW=(150,215,255)
def katana(c,cam,t):
    J=m.skeleton(A,t); f=J['fwd']
    hip=J['hip']+V(0,.04,-.12)
    if sheathed(t):
        end=hip-f*.95+V(0,-.35,0)
        line3(c,cam,hip+f*.05,end,.07,C(30,30,34),add=False); line3(c,cam,hip+f*.05,end,.02,C(*BLUEW),add=False)
        line3(c,cam,hip+f*.05,hip+f*.36+V(0,.1,0),.06,C(20,20,24),add=False)
        return
    # swing sweep
    if abs(blade_ang(t)-blade_ang(t-.05))>.45:
        pts=[blade_line(max(0,t-i*.011)) for i in range(9)]
        for i in range(8):
            q=m.clip_poly(cam,[pts[i][0]+pts[i][2]*.6,pts[i][1],pts[i+1][1],pts[i+1][0]+pts[i+1][2]*.6])
            if q: c.drawPath(q,P(C(*BLUEW,230*(1-i/8))))
    h,tip,d=blade_line(t)
    line3(c,cam,h-d*.28,h,.065,C(22,22,26),add=False)
    side=norm(np.cross(d,cam.f))
    line3(c,cam,h-side*.11,h+side*.11,.045,C(255,190,30),add=False)
    line3(c,cam,h,tip,.16,C(*BLUEW,120),blur=.5)
    line3(c,cam,h,tip,.062,C(*BLUEW),add=False); line3(c,cam,h+d*.02,tip+d*.04,.026,C(255,255,255),add=False)
HITS=[(1.8,3,V(-2.6,1.4,0)),(2.4,2,V(-1,1.2,0)),(2.65,2,V(.8,1.8,0)),(3.6,1,V(1,1.2,0)),(4.0,1,V(3.5,1,1)),(4.75,3,V(3.5,1.4,0)),(6.0,3,V(-2.6,1.4,0)),(6.55,2,V(.5,0,0)),(6.85,3,V(3,1.4,0)),
 (9.2,4,V(1.3,1.8,0)),(11.15,3,V(-2.5,1.3,0)),(13.0,4,V(-3.6,0,0)),(14.4,4,V(3.6,3.0,0)),(14.8,3,V(6.8,0,0)),(16.7,3,V(3,1.2,0)),(19.02,3,V(3.5,1.3,0)),(20.45,4,V(3.5,1.4,0)),(21.9,2,V(5,0,0))]
m.HITS=n.HITS=HITS
n.CRACK=[(2.4,V(-.6,0,0),2),(6.55,V(.5,0,0),2.5),(9.2,V(1.3,0,0),3),(13.0,V(-3.6,0,0),6),(14.8,V(6.8,0,0),2.5),(16.7,V(3,0,0),2),(20.45,V(3.5,0,0),5)]
# ---- powers
def big_fist(c,cam,p,dirx,s,col,cut=0):
    q=cam.pr(p)
    if not q: return
    R=cam.F*s/q[2]
    d=cam.pr(p+V(dirx,0,0)); ang=math.atan2(d[1]-q[1],d[0]-q[0]) if d else 0
    for half in ((-1,1) if cut else (0,)):
        c.save(); c.translate(q[0],q[1]); c.rotate(math.degrees(ang))
        if half:
            c.translate(-cut*R*.5,half*cut*R*1.8); c.rotate(half*cut*22)
            c.clipRect(skia.Rect.MakeLTRB(-R*9,0 if half>0 else -R*3,R*3,R*3 if half>0 else 0))
        for i in range(3): c.drawLine(-R*(1.6+i*.2),(i-1)*R*.5,-R*(4.5+i),(i-1)*R*.7,P(C(*col),stroke=R*.22))
        c.drawRoundRect(skia.Rect.MakeLTRB(-R*1.5,-R*.8,R*.45,R*.85),R*.4,R*.4,P(C(*col)))
        for i in range(4): c.drawCircle(R*.45,-R*.6+i*R*.42,R*.3,P(C(*col)))
        for i in range(3): c.drawLine(R*.1,-R*.39+i*R*.42,R*.7,-R*.39+i*R*.42,P(C(120,0,0),stroke=max(2,R*.06)))
        c.drawOval(skia.Rect.MakeLTRB(-R*.8,R*.45,R*.4,R*1.05),P(C(200,10,0)))
        c.restore()
FISTS=[(1.3,1.8,V(3.2,2.4,0),V(-2.6,1.4,0),True),(1.9,2.4,V(3.2,3.4,-1),V(-1.2,.6,0),False),(2.3,2.65,V(3.4,2.0,1),V(.7,1.8,0),True)]
def fists(c,cam,t):
    for t0,t1,p0,p1,cut in FISTS:
        if t0<=t<t1: big_fist(c,cam,lerp(p0,p1,acc((t-t0)/(t1-t0))),-1,.75*snap((t-t0)*8),RC)
        elif t1<=t<t1+.45:
            k=(t-t1)/.45
            if cut: big_fist(c,cam,p1+V(-k*1.5,0,0),-1,.75,RC,cut=k)
def crescent(c,cam,p,dirx,s,t):
    pts=[p+V(math.cos(u)*s*.55*dirx-s*.3*dirx,math.sin(u)*s,0) for u in np.linspace(-1.35,1.35,13)]
    back=[p+V(math.cos(u)*s*.2*dirx-s*.3*dirx,math.sin(u)*s*.96,0) for u in np.linspace(1.35,-1.35,13)]
    q=m.clip_poly(cam,pts+back)
    if q: c.drawPath(q,P(C(*BLUEW,200),blur=14,add=True)); c.drawPath(q,P(C(255,255,255))); c.drawPath(q,P(C(*BLUEW),stroke=5))
    for i in range(5):
        y=(i-2)*s*.35; line3(c,cam,p+V(-dirx*s*.5,y,0),p+V(-dirx*(s*1.3+i%2),y,0),.03,C(*BLUEW,180))
WAVES=[(3.35,1.1),(3.5,.55),(3.7,1.7),(3.95,.7),(4.15,1.9),(4.5,1.3)]
def waves(c,cam,t):
    for i,(t0,y) in enumerate(WAVES):
        d=t-t0
        if 0<=d<.42: crescent(c,cam,V(-2.4+d*20,y+.2,0),1,1.0 if i<5 else 2.0,t)
def portal(c,cam,p,s,t):
    if s<.03: return
    def ring(r,wob): return m.clip_poly(cam,[p+V(0,math.sin(u)*r*(1+wob*math.sin(u*5+t*30)),math.cos(u)*r*.8*(1+wob*math.sin(u*7-t*25))) for u in np.linspace(0,6.283,30)])
    for r,col in ((1.25,(*RC,120)),(1.1,(255,26,8,255)),(.95,(255,120,90,255)),(.82,(8,0,2,255))):
        q=ring(r*s,.05 if r>.9 else .02)
        if q: c.drawPath(q,P(C(*col),blur=10 if r>1.2 else 0))
def portals(c,cam,t):
    s=.95*snap((t-5.45)*6)*(1-ease((t-6.3)/.3))
    if 5.45<=t<6.6:
        portal(c,cam,V(2.0,1.35,0),s,t); portal(c,cam,V(-4.2,1.35,0),s,t)
    if 5.85<=t<6.3: big_fist(c,cam,V(lerp(-4.1,-2.9,snap((t-5.85)/.15)),1.35,0),1,.42,RC)
def hole_state(t): return snap((t-7.6)*2.5)*(1-ease((t-9.2)/.15))
HOLE=V(1.4,1.9,0)
def hole(c,cam,t):
    if not 7.6<=t<9.75: return
    q=cam.pr(HOLE)
    if not q: return
    g=hole_state(t); R=cam.F*.85*g/q[2]
    if g>.02:
        c.drawCircle(q[0],q[1],R*2.2,P(C(*RC,90),blur=R*.6,add=True))
        for i in range(34):
            r=random.Random(i); life=(t*1.8+r.random())%1; a0=r.uniform(0,6.28)+life*4.5; rr=R*(1.05+(1-life)*3.2)
            path=skia.Path(); path.moveTo(q[0]+math.cos(a0)*rr,q[1]+math.sin(a0)*rr*.75)
            for j in range(1,6): aa=a0+j*.12; r2=rr*(1-j*.05); path.lineTo(q[0]+math.cos(aa)*r2,q[1]+math.sin(aa)*r2*.75)
            c.drawPath(path,P(C(255,90+i%3*60,60,230*life),stroke=max(2,R*.04)))
        for col,k in (((255,26,8),1.18),((255,200,180),1.07),((0,0,0),1.0)): c.drawCircle(q[0],q[1],R*k,P(C(*col)))
    if t>=9.2:
        d=(t-9.2)/.55
        line3(c,cam,HOLE+V(-4,2.2,0)*(1-d*.3),HOLE+V(4,-2.2,0)*(1-d*.3),.18*(1-d),C(255,255,255),add=False)
        for k in (-1,1):
            z=cam.pr(HOLE+V(k*d*2.5,k*d*1.2,0))
            if z: c.drawArc(skia.Rect.MakeXYWH(z[0]-R-90*(1-d),z[1]-R-90*(1-d),(R+90*(1-d))*2,(R+90*(1-d))*2),-30 if k<0 else 150,180,True,P(C(0,0,0,255*(1-d))))
def chains(c,cam,t):
    if not 10.3<=t<11.6: return
    broke=max(0,t-11.15); J=m.skeleton(A,t)
    targets=[J['lh'],J['rh'],J['chest'],J['lf']]
    srcs=[V(-4.6,0,1.4),V(-.4,0,-1.2),V(-.2,0,1.5),V(-4.8,0,-1.3)]
    for i,(s0,tg) in enumerate(zip(srcs,targets)):
        g=snap((t-10.3-i*.08)*5)
        for j in range(int(14*g)):
            u=(j+.5)/14; p=lerp(s0,tg,u)+V(0,math.sin(u*PI)*.25,0)
            if broke:
                r=random.Random(i*50+j); p=p+V(r.uniform(-5,5),r.uniform(-1,6),r.uniform(-4,4))*broke+V(0,-7*broke*broke,0)
            q=cam.pr(p)
            if q:
                R=cam.F*.11/q[2]; c.save(); c.translate(q[0],q[1]); c.rotate((j%2)*70+i*40+broke*600)
                c.drawOval(skia.Rect.MakeXYWH(-R,-R*.55,R*2,R*1.1),P(C(*RC),stroke=max(2,R*.34))); c.restore()
def giant_scale(t): return 1+4.2*ease((t-11.75)/.6)*(1-ease((t-14.4)/.45))
def figure(c,cam,tr,t,col,g=1.0,alpha=1.0):
    J=m.skeleton(tr,t); base=m.sample(tr,t)[0]; base=V(base[0],0,base[2])
    q={k:cam.pr(base+(v-base)*g) for k,v in J.items() if k!='fwd'}
    segs=[('hip','chest'),('chest','neck'),('neck','head')]
    for s_ in 'lr': segs+=[('chest',s_+'e'),(s_+'e',s_+'h'),('hip',s_+'k'),(s_+'k',s_+'f')]
    for x,y in segs:
        if q[x] and q[y]: c.drawLine(q[x][0],q[x][1],q[y][0],q[y][1],P(C(*col,255*alpha),stroke=min(400,max(2,cam.F*n.LW*g/q[x][2]))))
    if q['head']: c.drawCircle(q['head'][0],q['head'][1],min(500,cam.F*n.HR*g/q['head'][2]),P(C(*col,255*alpha)))
def rain(c,cam,t):
    if not 15.25<=t<17.4: return
    for i in range(46):
        r=random.Random(i+9); t0=15.55+r.uniform(0,1.0); x=r.uniform(.3,6.5); z=r.uniform(-2.5,2.5)
        if i<6: x,t0=3+(i-2.5)*.35,16.55+i*.02; z=(i%3-1)*.6
        hover=V(x-4.5,6.5+r.uniform(-1,1.5),z); land=V(x,.35,z); d=norm(land-hover)
        g=snap((t-15.25-i*.012)*7)
        if t<t0: p=hover
        else: p=lerp(hover,land,clamp((t-t0)/.16))
        if t>17.0: g*=1-(t-17.0)/.4
        if g<=0: continue
        L=1.2*g
        line3(c,cam,p-d*L,p,.13,C(*BLUEW,120)); line3(c,cam,p-d*L,p+d*.1,.05,C(255,255,255),add=False); line3(c,cam,p-d*L*1.25,p-d*L,.06,C(20,20,24),add=False)
        if t0<=t<t0+.14: line3(c,cam,p-d*5,p-d*L,.04,C(*BLUEW,200))
def red_orb(c,cam,t):
    if not 17.7<=t<20.9: return
    g=ease((t-17.7)/1.2); p=V(3.5,3.6,0); R=.15+1.2*g
    if t<20.45:
        flatorb(c,cam,p,R,RC,t)
        for j in range(4):
            r=random.Random(int(t*30)*7+j); bolt(c,cam,p,p+V(r.uniform(-3,3),r.uniform(-2,3),r.uniform(-2,2)),int(t*30)+j,RC,.03,.3)
    else:
        d=(t-20.45)/.45
        for k in (-1,1): flatorb(c,cam,p+V(k*d*1.8,k*d*1.2,0),R*(1-d),RC,t)
def Z(u,x,y): return lerp(x,y,u)
SHOTS=[
 (0,.7,lambda u,t:(V(0,1.2,lerp(12,11,u)),V(0,1.2,0),1400,0)),
 (.7,1.0,lambda u,t:(V(2.2,1.6,1.4),V(4,1.3,0),lerp(1500,1900,snap(u)),-.1)),
 (1.0,1.3,lambda u,t:(V(-2.9,.9,1.5),V(-4,1.1,0),lerp(1100,1400,snap(u)),.08)),
 (1.3,2.15,lambda u,t:(V(-2.6,1.6,lerp(6,5,u)),V(-1.9,1.5,0),1400,.06)),
 (2.15,2.8,lambda u,t:(V(.3,1.0,6.4),V(.3,1.7,0),1500,-.12)),
 (2.8,3.3,lambda u,t:(V(-4.6,1.6,1.9),V(-1.5,1.2,0),1300,.1)),
 (3.3,4.2,lambda u,t:(V(0,1.8,lerp(10,9,u)),V(0,1.2,0),1500,-.04)),
 (4.2,4.5,lambda u,t:(V(1.6,1.4,3.2),V(3.5,1.1,0),1500,.14)),
 (4.5,5.3,lambda u,t:(V(1.2,.6,lerp(4.5,6,snap(u))),V(2.6,1.4,0),1400,-.1)),
 (5.3,6.0,lambda u,t:(V(-.6,1.8,lerp(8.5,7.5,u)),V(-1,1.3,0),1400,0)),
 (6.0,6.6,lambda u,t:(V(-3.5,2.2,4.5),m.PA(t)+V(0,.9,0),1400,.15)),
 (6.6,7.3,lambda u,t:(V(1,1.2,4.6),V(1.3,1.2,0),1500,-.08)),
 (7.3,7.7,lambda u,t:(V(5.2,1.5,1.7),V(3,1.5,0),lerp(1300,1600,snap(u)),.1)),
 (7.7,8.7,lambda u,t:(V(lerp(-1,.5,u),1.6,lerp(8,6.5,u)),V(.6,1.6,0),1400,lerp(0,.2,u))),
 (8.7,9.2,lambda u,t:(V(-.8,2.0,3.6),V(1.2,1.6,0),1500,-.15)),
 (9.2,10.3,lambda u,t:(V(1.0,1.8,lerp(6,9,snap(u))),V(1.2,1.6,0),1400,.05)),
 (10.3,11.0,lambda u,t:(V(-.6,2.6,lerp(4.6,3.8,u)),V(-2.6,1.0,0),1500,.1)),
 (11.0,11.7,lambda u,t:(V(-2.0,1.3,lerp(3,6,snap((u-.2)*2))),V(-2.5,1.2,0),1500,-.1)),
 (11.7,12.7,lambda u,t:(V(-4.5,.5,lerp(12,16,ease(u))),V(.5,lerp(1.5,4.8,ease(u)),0),1150,.05)),
 (12.7,13.3,lambda u,t:(V(-8.5,2.2,lerp(12,11,u)),V(-1,3.5,0),1200,-.1)),
 (13.3,14.0,lambda u,t:(V(-6,3.2,13),m.PA(t)+V(1,1.0,0),1100,.12)),
 (14.0,14.4,lambda u,t:(V(-1.5,5.8,9),V(3.5,5.0,0),1300,-.14)),
 (14.4,15.0,lambda u,t:(V(3,2.2,13),V(4,2.2,0),1200,.05)),
 (15.0,15.55,lambda u,t:(V(-5.8,1.0,lerp(3.4,4.2,u)),V(-2.8,lerp(1.6,3.6,ease(u)),0),1100,-.08)),
 (15.55,16.55,lambda u,t:(V(lerp(-1,.5,u),3.4,lerp(10,8.5,u)),V(2.8,1.6,0),1300,.1)),
 (16.55,17.2,lambda u,t:(V(1.0,.6,4.6),V(3.2,1.4,0),1500,-.14)),
 (17.2,17.7,lambda u,t:(V(-2.7,1.0,1.8),V(-4,.9,0),lerp(1500,2000,snap(u)),.06)),
 (17.7,18.55,lambda u,t:(V(1.2,.3,lerp(6,8,u)),V(3.5,lerp(1.6,2.8,ease(u)),0),1200,-.08)),
 (18.55,18.95,lambda u,t:(V(-3.0,1.2,lerp(1.7,1.4,u)),V(-4,1.2,0),lerp(1200,1500,u),0)),
 (18.95,20.3,lambda u,t:(V(.6,1.6,lerp(13,12,u)),V(.6,1.6,0),1400,0)),
 (20.3,21.3,lambda u,t:(V(1.0,1.6,lerp(8,9,u)),V(2.8,1.8,0),1400,.06)),
 (21.3,23,lambda u,t:(V(lerp(5.6,6,u),1.2,lerp(9,11,ease(u))),V(5.2,1.0,0),1300,0)),
]
def sky(c,cam,t):
    d=ease((t-7.6)/.4)*(1-ease((t-9.2)/.2))*.6+ease((t-17.7)/.8)*(1-ease((t-20.5)/.6))*.55
    k=1-d*.6
    c.drawPaint(P(C(0,0,0),sh=skia.GradientShader.MakeRadial((960,420),1500,[C(78*k,78*k,81*k),C(40*k,40*k,43*k)],[0,1])))
    for j in range(11):
        an=j*.571+.2; r=random.Random(j+40); q=cam.pr(cam.e+V(math.cos(an),.10+.06*(j%3),math.sin(an))*300)
        if q:
            w=cam.F*r.uniform(.14,.3); p=skia.Path(); p.moveTo(q[0]-w,q[1]); p.quadTo(q[0],q[1]-w*.12,q[0]+w*1.2,q[1]-w*.01); p.quadTo(q[0],q[1]+w*.04,q[0]-w,q[1])
            c.drawPath(p,P(C(110*k,110*k,114*k,110)))
    return d
def frame(f,surf):
    tv=f/FPS; t=m.warp(tv); c=surf.getCanvas(); c.resetMatrix()
    s_=next((x for x in SHOTS if x[0]<=tv<x[1]),SHOTS[-1]); u=clamp((tv-s_[0])/(s_[1]-s_[0]))
    eye,tgt,F,roll=s_[2](u,t)
    sh=0
    for T,p,_ in HITS:
        d=tv-T
        if 0<=d<.35 and not 19<T<19.1: sh=max(sh,p*p*3*(1-d/.35)**2)
    if 7.8<tv<9.2 or 12.9<tv<13.3 or 18.1<tv<18.9: sh=max(sh,7)
    r=random.Random(f); cam=Cam(eye,tgt,F,roll+r.uniform(-1,1)*sh*.0006)
    punch=1.04
    for T,p,_ in HITS:
        d=tv-T
        if p>=3 and 0<=d<.22: punch=1.04+.09*(1-d/.22)
    c.save(); c.translate(960+r.uniform(-sh,sh),540+r.uniform(-sh,sh)); c.scale(punch,punch); c.translate(-960,-540)
    dark=sky(c,cam,t); n.ground(c,cam,t,dark)
    for rk in sorted(m.ROCKS,key=lambda k:-np.linalg.norm(k[0]-cam.e)): m.draw_rock(c,cam,rk,dark)
    portals(c,cam,tv)
    # red
    g=giant_scale(t)
    if g>1.02: figure(c,cam,Bk,t,RC,g)
    else: n.who(c,cam,Bk,t,RC)
    # white + katana
    if not 18.97<=tv<19.1:
        n.who(c,cam,A,t,WC); katana(c,cam,t)
    hole(c,cam,tv); chains(c,cam,t); fists(c,cam,t); waves(c,cam,t); rain(c,cam,t); red_orb(c,cam,t)
    if 7.6<=t<9.2:
        for j in range(30):
            ra=random.Random(j+77); life=(t*1.6+ra.random())%1
            st=V(ra.uniform(-6,7),ra.uniform(0,.4),ra.uniform(-4,4)); q=cam.pr(lerp(st,HOLE,life**2))
            if q: sz=cam.F*ra.uniform(.04,.13)*(1-life*.7)/q[2]; c.save(); c.translate(q[0],q[1]); c.rotate(life*700); c.drawRect(skia.Rect.MakeXYWH(-sz,-sz*.7,sz*2,sz*1.4),P(C(22,22,24))); c.restore()
    if 11.1<=tv<11.45:
        k=(tv-11.1)/.35; flatorb(c,cam,V(-2.5,1.3,0),1.6*snap(k*3)*(1-ease((k-.4)/.6))+.01,n.CY,tv)
    if 11.7<=t<12.3:
        for j in range(6): bolt(c,cam,V(3+math.cos(j)*2,9,math.sin(j*2)*2),V(3+math.cos(j*3)*1.5,0,math.sin(j)*1.5),f*7+j,RC,.06)
    if 14.4<=tv<14.85:
        k=(tv-14.4)/.45
        line3(c,cam,V(.5,7,0),V(6.8,-.5,0),.5*(1-k),C(*BLUEW,230)); line3(c,cam,V(.5,7,0),V(6.8,-.5,0),.16*(1-k),C(255,255,255),add=False)
    for lst,col in ((TPA,WC),(TPB,RC)):
        for T,p0,p1 in lst:
            d=tv-T
            if 0<=d<.14 and abs(T-15.001)>.01:
                for pos in (p0,p1):
                    ra=random.Random(int(T*100))
                    for j in range(12):
                        o=V(ra.uniform(-.35,.35),ra.uniform(.1,1.9),ra.uniform(-.3,.3)); L=ra.uniform(.4,1.3)*(1-d/.14)
                        line3(c,cam,pos+o-V(0,L/2,0),pos+o+V(0,L/2,0),.035,C(*col,255*(1-d/.14)))
    for num,(T,p,pos) in enumerate(HITS):
        d=t-T
        if d<0 or d>1.1 or 19<T<19.1: continue
        q=cam.pr(pos)
        if q and d<.16:
            R=cam.F*(.1+p*.07)/q[2]*(1+d*6); al=235*(1-d/.16); path=skia.Path()
            for j in range(24):
                an=j/24*6.283; rr=R*(1.6 if j%2==0 else .3)*random.Random(num*99+j).uniform(.6,1.3); pt=(q[0]+math.cos(an)*rr,q[1]+math.sin(an)*rr)
                path.moveTo(*pt) if j==0 else path.lineTo(*pt)
            path.close(); c.drawPath(path,P(C(255,245,220,al),add=True))
        for j in range(p*11):
            ra=random.Random(num*1000+j); dv=V(ra.uniform(-1,1),ra.uniform(-.2,1),ra.uniform(-1,1)); spd=ra.uniform(3,6+p*2.5)
            x=pos+dv*spd*d+V(0,-6*d*d,0)
            if x[1]<0: x[1]=0
            u_=cam.pr(x)
            if not u_: continue
            if p>=3 and j%3==0:
                sz=cam.F*ra.uniform(.03,.1)/u_[2]; c.drawRect(skia.Rect.MakeXYWH(u_[0]-sz,u_[1]-sz*.7,sz*2,sz*1.4),P(C(24,24,26,255*(1-d/1.1))))
            elif d<.4:
                v_=cam.pr(x-dv*spd*.04)
                if v_: c.drawLine(u_[0],u_[1],v_[0],v_[1],P(C(255,210,130,255*(1-d/.4)),stroke=max(1.5,cam.F*.018/u_[2]),add=True))
    c.restore()
    if any(x<=tv<y for x,y in ((1.3,2.8),(3.3,4.8),(6.0,6.9),(8.7,9.2),(13.3,14.4),(15.55,16.7))):
        ra=random.Random(int(tv*30))
        for j in range(70):
            an=ra.uniform(0,6.283); r0=ra.uniform(620,930); path=skia.Path(); w=ra.uniform(.003,.01)
            path.moveTo(960+math.cos(an)*r0*1.25,540+math.sin(an)*r0*.8); path.lineTo(960+math.cos(an-w)*1600,540+math.sin(an-w)*1600); path.lineTo(960+math.cos(an+w)*1600,540+math.sin(an+w)*1600); path.close()
            c.drawPath(path,P(C(255,255,255,ra.uniform(40,120))))
    for T,p,pos in HITS:
        d=tv-T
        if p>=3 and T<19 and 0<=d<(.1 if p>=4 else .067):
            inv=d>=.05; bg,fg=((0,0,0),(255,255,255)) if inv else ((255,255,255),(0,0,0))
            c.drawPaint(P(C(*bg)))
            q=cam.pr(pos); cx,cy=(q[0],q[1]) if q else (960,540); cx=min(1700,max(220,cx)); cy=min(900,max(180,cy))
            ra=random.Random(f)
            for j in range(70):
                an=ra.uniform(0,6.283); r0=ra.uniform(150,540); w=ra.uniform(.006,.028)
                path=skia.Path(); path.moveTo(cx+math.cos(an)*r0,cy+math.sin(an)*r0); path.lineTo(cx+math.cos(an-w)*2300,cy+math.sin(an-w)*2300); path.lineTo(cx+math.cos(an+w)*2300,cy+math.sin(an+w)*2300); path.close()
                c.drawPath(path,P(C(*fg)))
            figure(c,cam,A,t,fg); figure(c,cam,Bk,t,fg,giant_scale(t))
    # the one cut: black screen, one white line
    if 19.0<=tv<19.75:
        c.drawPaint(P(C(0,0,0)))
        figure(c,cam,Bk,t,RC); 
        if tv>19.12: figure(c,cam,A,t,WC); katana(c,cam,t)
        g=snap((tv-19.0)/.07); th=26*(1-ease((tv-19.1)/.6))+3
        p0=(-100,760); p1=(-100+2120*g,760-440*g)
        c.drawLine(*p0,*p1,P(C(150,215,255,200),stroke=th*3,blur=th)); c.drawLine(*p0,*p1,P(C(255,255,255),stroke=th))
    img=surf.makeImageSnapshot()
    # screen splits along the cut
    if 20.45<=tv<21.3:
        d=tv-20.45; off=55*snap(d*7)*(1-ease((d-.45)/.4))
        c.drawPaint(P(C(255,255,255)))
        for sgn,pts in ((-1,[(-300,760+88),(1920+300,320-126),(1920+300,-500),(-300,-500)]),(1,[(-300,760+88),(1920+300,320-126),(1920+300,1600),(-300,1600)])):
            path=skia.Path(); path.addPoly([skia.Point(*p) for p in pts],True)
            c.save(); c.translate(sgn*off,sgn*off*.45); c.clipPath(path,True); c.translate(960,540); c.scale(1.12,1.12); c.translate(-960,-540); c.drawImage(img,0,0); c.restore()
    fl=0
    for T,d_,v in ((9.25,.25,.8),(14.45,.2,.6),(19.75,.2,.9),(20.45,.3,1)):
        if T<=tv<T+d_: fl=max(fl,v*(1-(tv-T)/d_))
    if fl: c.drawPaint(P(C(255,255,255,255*fl)))
    c.drawPaint(P(C(0,0,0),sh=skia.GradientShader.MakeRadial((960,540),1200,[C(0,0,0,0),C(0,0,0,0),C(0,0,0,100)],[0,.55,1])))
    fade=max(1-tv/.25,(tv-22.4)/.6)
    if fade>0: c.drawPaint(P(C(0,0,0,255*min(1,fade))))
    return surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)
def audio():
    R=44100; N_=int(DUR*R); mus=np.zeros(N_+R*3); fx=np.zeros(N_+R*3); rng=np.random.default_rng(8)
    T=lambda d: np.arange(int(d*R))/R
    def add(bf,at,x):
        i=max(0,int(at*R)); x=x[:len(bf)-i]; bf[i:i+len(x)]+=x
    def lp(x,k): return np.convolve(x,np.ones(k)/k,'same')
    noise=lambda e: rng.uniform(-1,1,len(e))
    def kick(g): e=T(.3); return g*np.exp(-11*e)*np.sin(2*np.pi*(46*e+4*(1-np.exp(-28*e))))
    def snare(g): e=T(.18); return g*np.exp(-20*e)*(noise(e)+.5*np.sin(2*np.pi*200*e))
    def tone(f,d,g,dec): e=T(d); return g*np.exp(-dec*e)*np.minimum(1,e/.008)*(2*((f*e)%1)-1)
    beat=60/180
    def drive(x0,x1,g):
        k=0
        for x in np.arange(x0,x1,beat/4):
            if k%8 in (0,3,6): add(mus,x,kick(.4*g))
            if k%8==4: add(mus,x,snare(.22*g))
            add(mus,x,(.045 if k%2==0 else .025)*g*np.exp(-90*T(.06))*noise(T(.06)))
            root=(73.4,77.8,73.4,98)[int((x-x0)/(beat*4))%4]
            if k%2==0: add(mus,x,lp(tone(root,beat/2,.13*g,7),16))
            add(mus,x,lp(tone(root*(4,5,6,8,9,8,6,5)[k%8],.14,.035*g,14),7))
            k+=1
    drive(1.3,7.6,1); drive(9.3,11.75,1.05); drive(12.7,17.2,1.15)
    def whoosh(at,d,g): e=T(d); add(fx,at,g*lp(noise(e),8)*np.sin(np.pi*e/d)**2*2)
    def boom(at,g,d=1.2): e=T(d); add(fx,at,g*np.exp(-3.4*e)*(np.sin(2*np.pi*(34*e+2.6*(1-np.exp(-14*e))))+2.2*lp(noise(e),55)))
    def shing(at,g=.22,d=.5):
        e=T(d); nz=noise(e); hp_=nz-lp(nz,6)
        add(fx,at,g*(hp_*np.exp(-22*e)*1.4+np.exp(-7*e)*(np.sin(2*np.pi*3150*e)+.6*np.sin(2*np.pi*4730*e)+.4*np.sin(2*np.pi*6320*e))*.35))
    def riser(at,d,g):
        e=T(d); f=80+420*(e/d)**2; ph=np.cumsum(f)/R
        add(fx,at,g*np.minimum(1,e/.15)*np.minimum(1,(d-e)/.08)*(np.sin(2*np.pi*ph)*.6+np.sin(2*np.pi*ph*1.51)*.3+lp(noise(e),5)*(.3+.7*e/d))*(1+.4*np.sin(2*np.pi*22*e)))
    for t_,p,_ in HITS:
        if 19<t_<19.1: continue
        e=T(.16); add(fx,t_,(.22+p*.08)*np.exp(-30*e)*(noise(e)*np.exp(-20*e)+np.sin(2*np.pi*(95*e+3*(1-np.exp(-40*e))))*1.6))
        if p>=3: boom(t_,.2+.06*p)
        elif p==2: boom(t_,.14,.5)
    for x in (1.68,2.3,2.55,3.35,3.5,3.7,3.95,4.15,4.5,6.75,9.15,11.12,14.32,16.6): shing(x); whoosh(x-.05,.18,.3)
    for x,_,_ in ((q[0],0,0) for q in FISTS): whoosh(x,.45,.35)
    for T_,_,_ in TPA+TPB: whoosh(T_,.12,.25)
    e=T(.7); add(fx,5.45,.25*np.sin(2*np.pi*(180*e+260*e*e))*np.sin(np.pi*e/.7)*(1+.5*np.sin(2*np.pi*30*e)))
    e=T(1.6); add(fx,7.6,.45*np.minimum(1,e/.4)*(np.sin(2*np.pi*42*e)+lp(noise(e),70)*4)*(1+.5*np.sin(2*np.pi*(5+6*e)*e)))
    for i in range(14): shing(10.3+i*.055,.05,.15)
    for i in range(10): shing(11.15+i*.015,.07,.2)
    riser(10.7,.45,.15); riser(11.7,.7,.2); boom(12.3,.5,1.4); riser(15.0,.55,.14)
    for i in range(16): shing(15.55+i*.065,.08,.2); add(fx,15.71+i*.065,kick(.22))
    riser(17.7,1.25,.24)
    shing(18.98,.55,1.3); whoosh(18.9,.25,.6)
    for x in (19.35,19.55): add(mus,x,kick(.3))
    e=T(.09); add(fx,20.38,.5*np.exp(-70*e)*(noise(e)+np.sin(2*np.pi*2400*e)))
    boom(20.45,.85,2.4); shing(20.45,.35,1.0)
    e=T(.09); add(fx,21.5,.35*np.exp(-70*e)*(noise(e)+np.sin(2*np.pi*2400*e)))
    e=T(2.4); add(fx,20.6,.5*lp(noise(e),90)*np.minimum(1,(2.4-e)/.6))
    e=T(1.3); add(fx,0,.45*lp(noise(e),90)*np.minimum(1,(1.3-e)/.3))
    y=np.tanh((mus*.95+fx)*1.1)[:N_]*.92; y[-int(.6*R):]*=np.linspace(1,0,int(.6*R))
    with wave.open('a4.wav','wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(R); w.writeframes((y*32000).astype(np.int16).tobytes())
if __name__=="__main__":
    surf=skia.Surface(W,H); NF=int(DUR*FPS); md=sys.argv[1]
    if md=="audio": audio()
    elif md=="preview":
        from PIL import Image
        ts=[.4,1.2,1.6,1.85,2.45,2.75,3.45,4.05,4.75,5.7,5.98,6.4,7.45,8.4,9.0,9.35,9.9,10.8,11.05,11.3,12.0,12.6,13.05,13.6,14.25,14.55,15.4,16.0,16.45,17.4,18.3,18.8,19.3,20.6,21.0,22.0]
        S=Image.new("RGB",(2400,1350))
        for i,t in enumerate(ts): S.paste(Image.fromarray(frame(int(t*FPS),surf),"RGBA").convert("RGB").resize((400,225)),((i%6)*400,(i//6)*225))
        S.save('p4.png')
    else:
        k=int(md); x,y=k*NF//8,(k+1)*NF//8
        pr=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgba","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","veryfast","-crf","19","-threads","1","-pix_fmt","yuv420p",f"u{k}.mp4"],stdin=subprocess.PIPE)
        for f in range(x,y): pr.stdin.write(frame(f,surf).tobytes())
        pr.stdin.close(); pr.wait()
