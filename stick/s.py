import math,random,sys,os,subprocess,wave,numpy as np,skia
W,H,FPS=1920,1080,30
DUR=40.0
def C(r,g,b,a=255): return skia.Color(int(min(255,max(0,r))),int(min(255,max(0,g))),int(min(255,max(0,b))),int(min(255,max(0,a))))
def P(col,stroke=0,blur=0,add=False,sh=None):
    p=skia.Paint(AntiAlias=True,Color=col)
    if stroke: p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(stroke); p.setStrokeCap(skia.Paint.kRound_Cap); p.setStrokeJoin(skia.Paint.kRound_Join)
    if blur: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,blur))
    if add: p.setBlendMode(skia.BlendMode.kPlus)
    if sh: p.setShader(sh)
    return p
V=lambda *a: np.array(a,float)
def norm(v): return v/(np.linalg.norm(v)+1e-9)
def clamp(k): return max(0.0,min(1.0,k))
def ease(k): k=clamp(k); return k*k*(3-2*k)
def snap(k): k=clamp(k); return 1-(1-k)**4
def acc(k): k=clamp(k); return k**3
def lerp(a,b,k): return a+(b-a)*k
BLUE=(60,190,255); RED=(255,55,70)
# ---------- poses: hip height, lean, left/right hand (rel. chest), left/right foot (rel. ground under hip), pitch
def PS(h,lean,lh,rh,lf,rf,pitch=0): return [np.array([h,lean,pitch],float),V(*lh),V(*rh),V(*lf),V(*rf)]
POSES=dict(
 stand=PS(.95,.02,(.05,-.55,-.28),(.05,-.55,.28),(.02,0,-.18),(.02,0,.18)),
 guard=PS(.82,.14,(.34,.02,-.14),(.24,-.04,.16),(.34,0,-.22),(-.32,0,.22)),
 ready=PS(.66,.3,(.3,-.3,-.35),(-.2,-.35,.35),(.45,0,-.25),(-.5,0,.25)),
 power=PS(.74,.0,(.0,-.38,-.55),(.0,-.38,.55),(.1,0,-.45),(.1,0,.45)),
 dash=PS(.66,.55,(-.45,-.15,-.3),(-.55,-.1,.3),(.5,.12,-.15),(-.75,.3,.15),0),
 wind=PS(.8,-.05,(.4,0,-.12),(-.42,-.05,.3),(.38,0,-.22),(-.36,0,.22)),
 punchR=PS(.78,.34,(-.05,-.15,-.3),(.72,.04,.02),(.52,0,-.22),(-.48,0,.2)),
 punchL=PS(.8,.3,(.72,.02,-.02),(.0,-.14,.3),(.4,0,-.22),(-.45,0,.22)),
 kick=PS(.92,-.3,(-.1,-.2,-.45),(-.3,-.15,.4),(-.05,0,-.1),(.92,1.2,.05)),
 lowkick=PS(.55,.1,(.3,-.3,-.4),(-.3,-.2,.4),(-.2,0,-.2),(.95,.12,.1)),
 block=PS(.74,-.02,(.3,.14,.04),(.34,-.02,-.04),(.3,0,-.24),(-.42,0,.24)),
 duck=PS(.5,.34,(.3,-.05,-.18),(.22,-.1,.18),(.35,0,-.3),(-.4,0,.3)),
 hit=PS(.82,-.36,(-.35,.0,-.45),(-.2,.1,.5),(.3,.05,-.2),(-.4,0,.2)),
 upper=PS(1.02,.05,(-.2,-.35,-.3),(.34,.66,.05),(.25,0,-.2),(-.3,.12,.2)),
 air=PS(.95,-.2,(-.4,.3,-.45),(-.3,.35,.45),(.35,.35,-.2),(.45,.15,.2),.7),
 fall=PS(.95,-.1,(.5,.3,-.35),(.55,.25,.35),(.55,.5,-.2),(.4,.25,.2),1.5),
 axeup=PS(1.0,-.2,(-.2,.1,-.5),(-.2,.1,.5),(-.15,.2,-.15),(.35,2.0,.1)),
 axedn=PS(.9,.3,(-.4,.1,-.4),(-.4,.1,.4),(-.3,.4,-.15),(.85,.45,.1)),
 lie=PS(.18,0,(-.15,.1,-.6),(-.1,.15,.6),(.6,0,-.3),(.7,.05,.25),1.45),
 kneel=PS(.5,.4,(.3,-.5,-.25),(.25,-.55,.2),(.4,0,-.2),(-.3,.02,.2)),
 charge=PS(.68,.12,(-.28,-.3,.3),(-.36,-.34,.34),(.45,0,-.3),(-.45,0,.3)),
 fire=PS(.7,.22,(.66,-.08,-.07),(.66,-.08,.07),(.5,0,-.3),(-.55,0,.3)),
)
# ---------- choreography: (time, x, y, z, yaw, pose, ease)
A=[ # blue
(0,-4,0,0,0,'stand'),(5,-4,0,0,0,'stand'),(5.6,-4,0,0,0,'power'),(6.7,-4,0,0,0,'ready'),(7.0,-3.6,0,0,0,'dash'),(7.55,-.75,0,0,0,'punchR',acc),
(8.0,-.95,0,0,0,'punchR'),(8.25,-.8,0,0,0,'wind'),(8.45,-.55,0,0,0,'punchL',snap),(8.65,-.6,0,0,0,'wind'),(8.85,-.5,0,0,0,'punchR',snap),(9.1,-.55,0,0,0,'guard'),
(9.35,-.6,0,0,0,'block',snap),(9.75,-.7,0,0,0,'duck',snap),(10.05,-.55,0,0,0,'wind'),(10.25,-.45,0,0,0,'punchR',snap),(10.6,-.7,0,0,0,'guard'),(10.9,-.6,0,0,0,'lowkick',snap),
(11.2,-.8,0,0,0,'guard'),(11.5,-.55,0,0,0,'kick',snap),(11.9,-.7,0,0,0,'guard'),(12.3,-.75,0,0,0,'block'),(12.75,-.65,0,0,0,'guard'),(12.95,-.6,0,0,0,'hit',snap),
(13.3,-.75,.2,0,0,'hit'),(13.55,-.6,1.2,0,0,'air',snap),(14.6,-.3,5.4,0,0,'air',snap),(15.5,-.2,5.6,0,0,'air'),(15.95,-.2,5.3,0,0,'hit',snap),(16.35,-2.2,0,0,0,'lie',acc),
(18.8,-2.2,0,0,0,'lie'),(19.8,-2.2,0,0,0,'kneel'),(20.8,-2.2,0,0,0,'stand'),(21.6,-2.2,0,0,0,'power'),(22.4,-2.2,0,0,0,'ready'),
(22.55,-2.0,0,0,0,'dash'),(22.9,1.0,0,0,0,'punchR',snap),(23.2,1.9,0,1.3,-2.3,'wind'),(23.4,1.6,0,.6,-2.3,'kick',snap),(23.75,.2,0,-1.3,1.0,'wind'),(23.95,.7,0,-.5,.9,'punchL',snap),
(24.3,1.7,0,-1.1,2.4,'duck'),(24.55,1.4,0,-.4,2.4,'upper',snap),(24.9,1.4,0,0,0,'wind'),(25.2,1.4,.9,0,0,'kick',snap),(25.7,.4,.4,0,0,'guard'),(26.6,-3.6,0,0,0,'ready',snap),
(28,-3.6,0,0,0,'charge'),(30.1,-3.6,0,0,0,'charge'),(30.45,-3.5,0,0,0,'fire',snap),(34.6,-3.2,0,0,0,'fire'),(35.6,-3.2,0,0,0,'kneel'),(36.6,-3.2,0,0,0,'stand'),(37.3,-3.2,0,0,0,'stand'),(38.6,-.9,0,0,0,'punchR'),(40,-.9,0,0,0,'punchR'),
]
B=[ # red
(0,4,0,0,math.pi,'stand'),(5.6,4,0,0,math.pi,'stand'),(6.2,4,0,0,math.pi,'power'),(6.7,4,0,0,math.pi,'ready'),(7.0,3.6,0,0,math.pi,'dash'),(7.55,.75,0,0,math.pi,'punchR',acc),
(8.0,.95,0,0,math.pi,'punchR'),(8.25,.6,0,0,math.pi,'guard'),(8.45,.55,0,0,math.pi,'block',snap),(8.65,.6,0,0,math.pi,'guard'),(8.85,.6,0,0,math.pi,'block',snap),(9.1,.5,0,0,math.pi,'wind'),
(9.35,.3,0,0,math.pi,'punchR',snap),(9.55,.4,0,0,math.pi,'wind'),(9.75,.2,0,0,math.pi,'punchL',snap),(10.25,.55,.0,0,math.pi,'hit',snap),(10.6,.6,0,0,math.pi,'guard'),(10.9,.55,.8,0,math.pi,'air',snap),
(11.2,.8,0,0,math.pi,'guard'),(11.5,.55,0,0,math.pi,'duck',snap),(11.9,.65,0,0,math.pi,'wind'),(12.3,.35,0,0,math.pi,'kick',snap),(12.75,.45,0,0,math.pi,'wind'),(12.95,.25,0,0,math.pi,'punchL',snap),
(13.3,.2,0,0,math.pi,'duck'),(13.55,.2,.7,0,math.pi,'upper',snap),(14.6,.4,2.5,0,math.pi,'upper'),(15.0,.4,2.5,0,math.pi,'ready'),(15.05,.55,6.6,0,math.pi,'axeup'),(15.6,.55,6.5,0,math.pi,'axeup'),(15.95,.35,5.6,0,math.pi,'axedn',acc),
(16.7,1.0,4.0,0,math.pi,'air'),(17.8,2.4,0,0,math.pi,'kneel',acc),(18.8,2.4,0,0,math.pi,'stand'),(22.6,2.4,0,0,math.pi,'guard'),(22.9,2.2,0,0,math.pi,'hit',snap),(23.2,2.0,0,0,.9,'guard'),(23.4,.9,0,0,.9,'hit',snap),
(23.75,1.0,0,.0,-2.0,'guard'),(23.95,1.3,0,.3,-2.2,'hit',snap),(24.3,1.2,0,.2,-.8,'guard'),(24.55,1.9,1.0,0,math.pi,'air',snap),(24.9,1.9,1.3,0,math.pi,'air'),(25.2,2.3,1.0,0,math.pi,'hit',snap),(25.9,3.8,0,0,math.pi,'kneel',acc),(26.6,3.6,0,0,math.pi,'ready'),
(28,3.6,0,0,math.pi,'charge'),(30.1,3.6,0,0,math.pi,'charge'),(30.45,3.5,0,0,math.pi,'fire',snap),(33.4,3.5,0,0,math.pi,'fire'),(34.3,4.4,.8,0,math.pi,'air'),(35.0,6.0,0,0,math.pi,'lie',acc),
(36.0,4.0,0,0,math.pi,'lie'),(36.6,2.4,0,0,math.pi,'kneel'),(37.3,1.8,0,0,math.pi,'stand'),(38.6,.9,0,0,math.pi,'punchR'),(40,.9,0,0,math.pi,'punchR'),
]
def sample(track,t):
    i=0
    while i+1<len(track) and track[i+1][0]<=t: i+=1
    a=track[i]; b=track[min(i+1,len(track)-1)]
    k=0 if b[0]==a[0] else (t-a[0])/(b[0]-a[0])
    k=(b[6] if len(b)>6 else ease)(k)
    pos=lerp(V(*a[1:4]),V(*b[1:4]),k); ya=a[4]; yb=b[4]; d=(yb-ya+math.pi)%(2*math.pi)-math.pi; yaw=ya+d*k
    pose=[lerp(x,y,k) for x,y in zip(POSES[a[5]],POSES[b[5]])]
    return pos,yaw,pose
def ik(a,b,l1,l2,pole):
    d=b-a; L=np.linalg.norm(d); n=d/(L+1e-9)
    if L>l1+l2-.001: b=a+n*(l1+l2-.001); L=l1+l2-.001
    x=(l1*l1-l2*l2+L*L)/(2*L); h=math.sqrt(max(0,l1*l1-x*x)); p=norm(pole-n*np.dot(pole,n))
    return a+n*x+p*h,b
def skeleton(track,t):
    pos,yaw,(m,lh,rh,lf,rf)=sample(track,t); h,lean,pitch=m
    br=math.sin(t*3+pos[0])*.008
    hip=V(0,h,0); chest=hip+norm(V(lean,1,0))*(.52+br); head=chest+norm(V(lean*.5,1,0))*.27; neck=chest+norm(V(lean*.5,1,0))*.08
    J=dict(hip=hip,chest=chest,head=head,neck=neck)
    for s,hand,foot,z in (('l',lh,lf,-1),('r',rh,rf,1)):
        sh=chest+V(0,-.03,.13*z); el,ha=ik(sh,chest+hand,.36,.36,V(-.5,-.7,.7*z))
        hp=hip+V(0,0,.08*z); kn,ft=ik(hp,V(foot[0],foot[1],foot[2]),.5,.5,V(1,.1,.15*z))
        J.update({s+'s':sh,s+'e':el,s+'h':ha,s+'p':hp,s+'k':kn,s+'f':ft})
    cy,sy=math.cos(yaw),math.sin(yaw); cp,sp=math.cos(pitch),math.sin(pitch)
    for k,v in J.items():
        d=v-hip; d=V(d[0]*cp-d[1]*sp,d[0]*sp+d[1]*cp,d[2]); v=hip+d
        J[k]=V(v[0]*cy-v[2]*sy,v[1],v[0]*sy+v[2]*cy)+pos
    J['fwd']=V(cy,0,sy)
    return J
# ---------- camera
class Cam:
    def __init__(s,eye,tgt,F,roll=0):
        s.e=eye; f=norm(tgt-eye); r=norm(np.cross(f,V(0,1,0))) if abs(f[1])<.999 else V(1,0,0); u=np.cross(r,f)
        c,sn=math.cos(roll),math.sin(roll); s.f=f; s.r=r*c+u*sn; s.u=u*c-r*sn; s.F=F
    def cs(s,p): d=p-s.e; return V(np.dot(d,s.r),np.dot(d,s.u),np.dot(d,s.f))
    def sc(s,q): return (960+s.F*q[0]/q[2],540-s.F*q[1]/q[2])
    def pr(s,p):
        q=s.cs(p)
        if q[2]<.12: return None
        x,y=s.sc(q); return (x,y,q[2])
def clip_poly(cam,pts):
    q=[cam.cs(p) for p in pts]; out=[]
    for i,a in enumerate(q):
        b=q[(i+1)%len(q)]
        if a[2]>=.3: out.append(a)
        if (a[2]>=.3)!=(b[2]>=.3): out.append(a+(b-a)*((.3-a[2])/(b[2]-a[2])))
    if len(out)<3: return None
    p=skia.Path(); p.addPoly([skia.Point(*[float(np.clip(v,-3e7,3e7)) for v in cam.sc(o)]) for o in out],True); return p
def mid(t):
    a=sample(A,t)[0]; b=sample(B,t)[0]; return (a+b)/2+V(0,1.1,0)
def PA(t): return sample(A,t)[0]
def PB(t): return sample(B,t)[0]
def orbit(c,dist,ang,h): return c+V(math.sin(ang)*dist,h,math.cos(ang)*dist)
def shot(t0,t1,fn): return (t0,t1,fn)
Y=V(0,1,0)
SHOTS=[
 shot(0,3.2,lambda u,t:(orbit(V(0,1,0),lerp(17,10,ease(u)),lerp(-1.0,-.1,u),lerp(5,.6,ease(u))),V(0,1.2,0),1500,0)),
 shot(3.2,4.1,lambda u,t:(V(-2.6+.1*u,1.75,lerp(1.1,.75,u)),V(-4,1.72,0),lerp(1700,2300,snap(u)),.05)),
 shot(4.1,5.0,lambda u,t:(V(2.6-.1*u,1.75,lerp(1.1,.75,u)),V(4,1.72,0),lerp(1700,2300,snap(u)),-.05)),
 shot(5.0,5.9,lambda u,t:(V(-2.0,.25,lerp(2.6,2.0,u)),V(-4,1.4,0),1400,-.12)),
 shot(5.9,6.7,lambda u,t:(V(2.0,.25,lerp(2.6,2.0,u)),V(4,1.4,0),1400,.12)),
 shot(6.7,7.55,lambda u,t:(V(0,1.0,lerp(9,5.5,acc(u))),V(0,1.0,0),1500,0)),
 shot(7.55,8.25,lambda u,t:(V(0,.3,lerp(3.0,5.5,snap(u))),V(0,1.3,0),1300,lerp(.16,.04,u))),
 shot(8.25,9.1,lambda u,t:(PA(t)+V(-1.6,1.9,1.1),PB(t)+V(0,1.3,0),1500,.06)),
 shot(9.1,9.95,lambda u,t:(PB(t)+V(1.6,1.8,-1.1),PA(t)+V(0,1.3,0),1500,-.08)),
 shot(9.95,10.7,lambda u,t:(V(1.9,1.5,1.7),PB(t)+V(-.1,1.35,0),lerp(1300,1800,snap((u-.35)*3)),.1)),
 shot(10.7,11.3,lambda u,t:(V(-.3,.18,3.4),V(0,.95,0),1500,-.05)),
 shot(11.3,12.0,lambda u,t:(V(lerp(-.4,.4,u),3.8,2.6),V(0,.9,0),1350,.0)),
 shot(12.0,13.3,lambda u,t:(orbit(mid(t),4.4,lerp(-.9,.9,ease(u)),.1),mid(t),1500,0)),
 shot(13.3,15.0,lambda u,t:(V(2.2,.3,4.2),PA(t)+V(0,.7,0),lerp(1250,1550,u),-.15)),
 shot(15.0,15.6,lambda u,t:(PA(t)+V(-.9,-.5,1.2),PB(t)+V(0,1.2,0),lerp(1100,1600,u),.14)),
 shot(15.6,16.05,lambda u,t:(V(.2,6.6,4.0),V(0,6.0,0),1400,0)),
 shot(16.05,17.0,lambda u,t:(V(4.5,2.2,6.5),V(-1.6,lerp(2.6,.4,snap(u*1.8)),0),1400,.08)),
 shot(17.0,18.8,lambda u,t:(V(-2.0,lerp(6.5,4.2,ease(u)),.7),V(-2.2,0,0),1200,lerp(-.3,.2,u))),
 shot(18.8,20.3,lambda u,t:(V(.3,.35,1.6),V(-2.3,lerp(.4,1.0,ease(u)),0),lerp(1400,1900,u),0)),
 shot(20.3,21.3,lambda u,t:(V(-.75+.0*u,1.72,lerp(.55,.42,u)),V(-2.2,1.72,0),lerp(1300,2300,snap(u*1.5)),0)),
 shot(21.3,22.5,lambda u,t:(orbit(V(-2.2,1.1,0),lerp(3,5.5,ease(u)),lerp(1.9,.5,u),lerp(-.8,-.4,u)),V(-2.2,1.3,0),1400,.0)),
 shot(22.5,23.15,lambda u,t:(V(1.8,1.4,4.6),V(.8,1.0,0),1600,.1)),
 shot(23.15,23.6,lambda u,t:(V(.0,.5,3.6),PB(t)+V(0,1.0,0),1500,-.18)),
 shot(23.6,24.2,lambda u,t:(V(3.6,2.6,-2.6),PB(t)+V(0,1.0,0),1500,.15)),
 shot(24.2,25.0,lambda u,t:(V(1.6,.2,3.3),PB(t)+V(-.1,1.1,0),lerp(1300,1600,u),-.1)),
 shot(25.0,25.9,lambda u,t:(V(lerp(.5,2,u),1.3,6.0),lerp(V(1.6,1.6,0),V(3,.8,0),ease(u)),1500,.06)),
 shot(25.9,27.8,lambda u,t:(orbit(V(0,1,0),lerp(11,9.5,u),lerp(.35,0,ease(u)),1.0),V(0,1.1,0),1500,0)),
 shot(27.8,29.0,lambda u,t:(V(-5.4,1.0,lerp(2.2,1.7,u)),V(-3.4,1.1,0),1500,-.1)),
 shot(29.0,30.2,lambda u,t:(V(5.4,1.0,lerp(2.2,1.7,u)),V(3.4,1.1,0),1500,.1)),
 shot(30.2,31.3,lambda u,t:(V(0,1.4,lerp(10.5,9,u)),V(0,1.2,0),1500,0)),
 shot(31.3,32.4,lambda u,t:(V(-6.2,2.0,1.6),V(.5,1.1,0),1300,.08)),
 shot(32.4,33.4,lambda u,t:(orbit(V(clash(t),1.2,0),4.8,lerp(-.7,.7,u),-.6),V(clash(t),1.2,0),1400,-.1)),
 shot(33.4,34.7,lambda u,t:(V(5.6,1.9,2.6),V(2.2,1.0,0),lerp(1300,1600,u),.12)),
 shot(34.7,36.6,lambda u,t:(V(lerp(3,0,u),lerp(5,3,u),9.5),V(1,.7,0),1500,0)),
 shot(36.6,38.6,lambda u,t:(V(0,.9,lerp(6,3.6,ease(u))),V(0,1.1,0),1500,0)),
 shot(38.6,40,lambda u,t:(orbit(V(0,1.25,0),lerp(1.8,11,ease((u-.25)/.75)),lerp(0,.8,u),lerp(.05,4,ease((u-.25)/.75))),V(0,1.2,0),1600,0)),
]
def clash(t):
    k=[(30.4,0),(31.0,0),(31.7,-1.5),(32.4,-.4),(32.9,-1.0),(33.4,1.6),(33.8,3.4),(40,3.4)]
    for (a,x),(b,y) in zip(k,k[1:]):
        if a<=t<b: return lerp(x,y,ease((t-a)/(b-a)))
    return 0
# hits: time, power, position
def hp(t,side='a',h=1.4):
    J=skeleton(A if side=='a' else B,t); return J['rh']
HITS=[(7.55,3,V(0,1.4,0)),(8.45,1,V(.15,1.4,0)),(8.85,1,V(.15,1.4,0)),(9.35,1,V(-.3,1.4,0)),(9.75,1,V(-.35,1.4,0)),(10.25,2,V(.3,1.35,0)),(10.9,1,V(.3,.2,0)),
 (11.5,1,V(.3,1.6,0)),(12.3,2,V(-.4,1.4,0)),(12.95,2,V(-.45,1.3,0)),(13.55,3,V(-.3,2.1,0)),(15.95,3,V(.1,6.4,0)),(16.35,4,V(-2.2,0,0)),(22.9,2,V(1.9,1.4,0)),(23.4,2,V(1.1,1.4,.3)),(23.95,2,V(1.1,1.4,0)),(24.55,3,V(1.8,1.8,0)),(25.2,3,V(2.1,2.0,0)),(25.9,2,V(3.8,0,0)),(30.95,3,V(0,1.1,0)),(33.8,4,V(3.5,1.1,0)),(35.0,2,V(6,0,0)),(38.6,2,V(0,1.55,0))]
STOP={3:.1,4:.16,2:.05}
def warp(t):
    for h,p,_ in HITS:
        s=STOP.get(p,0)
        if s and h<=t<h+s*2: return h+max(0,t-h-s)*2
    return t
rnd=random.Random(7)
ROCKS=[]
for i in range(46):
    a=rnd.uniform(0,6.283); d=rnd.uniform(11,34); h=rnd.uniform(.6,3) if d<20 else rnd.uniform(2,8); r=rnd.uniform(.4,1.3); ROCKS.append((V(math.cos(a)*d,0,math.sin(a)*d),r,h,[rnd.uniform(.7,1.2) for _ in range(6)],rnd.uniform(0,6)))
PEB=[(rnd.uniform(-8,8),rnd.uniform(-5,5),rnd.uniform(.03,.13),rnd.uniform(0,6.28)) for _ in range(160)]
def sky(c,cam,t):
    dark=ease((t-18.8)/1)*(1-ease((t-22.5)/.5))*.6+ease((t-27.8)/1)*(1-ease((t-35)/1))*.5
    hz=cam.pr(cam.e+norm(V(cam.f[0],0,cam.f[2]))*500); hy=hz[1] if hz else (-800 if cam.f[1]<0 else 1900)
    hy=float(np.clip(hy,-3000,4000))
    k=1-dark
    fl=norm(V(cam.f[0],0,cam.f[2])); side=norm(np.cross(fl,V(0,1,0)))
    h0=cam.pr(cam.e+fl*500-side*60); h1=cam.pr(cam.e+fl*500+side*60); ang=0
    if h0 and h1:
        ang=math.atan2(h1[1]-h0[1],h1[0]-h0[0]); hy=float(np.clip(h0[1]+(h1[1]-h0[1])*(960-h0[0])/(h1[0]-h0[0]+1e-6),-3000,4000))
    c.save(); c.translate(960,hy); c.rotate(math.degrees(ang)); c.translate(-960,-hy)
    g=skia.GradientShader.MakeLinear([(0,hy-1100),(0,hy)],[C(14*k,10*k,48*k+8),C(90*k,30*k,100*k+10),C(235*k+15,90*k,80*k),C(255*k+20,190*k,110*k)],[0,.45,.82,1])
    c.drawPaint(P(C(0,0,0),sh=g)); c.restore()
    for j in range(120):
        r=random.Random(j); d=V(r.uniform(-1,1),r.uniform(.15,1),r.uniform(-1,1)); q=cam.pr(cam.e+norm(d)*300)
        if q: c.drawCircle(q[0],q[1],r.uniform(.8,2.4),P(C(255,240,230,60+150*r.random()*(.4+dark))))
    q=cam.pr(cam.e+norm(V(.15,.2,-1))*300)
    if q:
        rad=cam.F*.085; c.drawCircle(q[0],q[1],rad*1.7,P(C(255,200,150,90),blur=rad*.6)); c.drawCircle(q[0],q[1],rad,P(C(255,238,210)))
    for j in range(14):
        a=j/14*6.283; q=cam.pr(cam.e+V(math.cos(a+t*.004),.05+.05*(j%3),math.sin(a+t*.004))*300)
        if q:
            w=cam.F*.28; c.drawOval(skia.Rect.MakeXYWH(q[0]-w/2,q[1]-w*.05,w,w*.09),P(C(70*k,30*k,80*k,150),blur=14))
    return dark
def ground(c,cam,t,dark):
    disc=[V(math.cos(a)*200,0,math.sin(a)*200) for a in np.linspace(0,6.283,40)]
    p=clip_poly(cam,disc)
    k=1-dark*.5
    if p: c.drawPath(p,P(C(62*k,38*k,60*k)))
    for r,col in ((45,(78,46,66)),(24,(92,56,70)),(12,(108,68,76))):
        p=clip_poly(cam,[V(math.cos(a)*r,.001,math.sin(a)*r) for a in np.linspace(0,6.283,40)])
        if p: c.drawPath(p,P(C(col[0]*k,col[1]*k,col[2]*k),blur=12))
    for r in (7.5,7.8):
        p=clip_poly(cam,[V(math.cos(a)*r,.002,math.sin(a)*r) for a in np.linspace(0,6.283,60)])
        if p: c.drawPath(p,P(C(230,170,140,90),stroke=3))
    for x,z,s,a in PEB:
        q=cam.pr(V(x,s*.3,z))
        if q and q[2]<30:
            r=cam.F*s/q[2]; c.drawOval(skia.Rect.MakeXYWH(q[0]-r,q[1]-r*.4,r*2,r*.8),P(C(40*k,24*k,40*k)))
    def cracks(center,T,size,seed):
        g=snap((t-T)*5)
        if t<T: return
        r=random.Random(seed)
        for j in range(16):
            a=j/16*6.283+r.uniform(-.2,.2); pts=[center]; rr=0
            for s in range(5):
                rr+=size*g/5; a+=r.uniform(-.4,.4); pts.append(center+V(math.cos(a)*rr,.005,math.sin(a)*rr))
            for i in range(5):
                u=cam.pr(pts[i]); v=cam.pr(pts[i+1])
                if u and v:
                    w=max(1,cam.F*.06*(1-i/5)/u[2]); c.drawLine(u[0],u[1],v[0],v[1],P(C(18,8,18),stroke=w))
                    if t-T<2: c.drawLine(u[0],u[1],v[0],v[1],P(C(255,130,60,200*(1-(t-T)/2)),stroke=w*.4,add=True))
        p=clip_poly(cam,[center+V(math.cos(a)*size*.33*g,.004,math.sin(a)*size*.33*g) for a in np.linspace(0,6.283,20)])
        if p: c.drawPath(p,P(C(24,12,24,110),blur=8))
    cracks(V(0,0,0),7.55,2.6,1); cracks(V(-2.2,0,0),16.35,4.6,2); cracks(V(3.8,0,0),25.9,1.8,3); cracks(V(0,0,0),31.0,3.4,4); cracks(V(6,0,0),35.0,2,5)
    for T,pw,pos in HITS:
        a=t-T
        if pw>=2 and 0<=a<.8:
            r=a*(6+pw*4); p=clip_poly(cam,[V(pos[0]+math.cos(an)*r,.02,pos[2]+math.sin(an)*r) for an in np.linspace(0,6.283,48)])
            if p: c.drawPath(p,P(C(255,230,200,220*(1-a/.8)),stroke=10*(1-a/.8)+2,add=True))
    for J,col in ((skeleton(A,t),BLUE),(skeleton(B,t),RED)):
        m=J['hip']; hgt=max(0,m[1]-.9)
        p=clip_poly(cam,[V(m[0]+math.cos(a)*.55/(1+hgt*.3),.008,m[2]+math.sin(a)*.4/(1+hgt*.3)) for a in np.linspace(0,6.283,20)])
        if p: c.drawPath(p,P(C(10,4,14,150),blur=6))
def draw_rock(c,cam,rk,dark):
    pos,r,h,js,ph=rk
    base=[pos+V(math.cos(ph+i*1.047)*r*js[i],0,math.sin(ph+i*1.047)*r*js[i]) for i in range(6)]
    top=[pos+V(math.cos(ph+i*1.047)*r*js[i]*.55,h*js[(i+2)%6],math.sin(ph+i*1.047)*r*js[i]*.55) for i in range(6)]
    faces=[[base[i],base[(i+1)%6],top[(i+1)%6],top[i]] for i in range(6)]+[top]
    faces.sort(key=lambda f:-np.linalg.norm(sum(f)/len(f)-cam.e))
    d=np.linalg.norm(pos-cam.e); fog=clamp((d-12)/40)
    for i,f in enumerate(faces):
        n=norm(np.cross(f[1]-f[0],f[2]-f[0])); l=.45+.55*abs(np.dot(n,norm(V(.3,.5,-1))))
        col=lerp(V(70,42,66)*l*1.3,V(170,75,95),fog)*(1-dark*.5)
        p=clip_poly(cam,f)
        if p: c.drawPath(p,P(C(*col)))
def aura_level(who,t):
    seg=[(5.2,7.6,1),(12,13.3,.4)] if who=='a' else [(5.9,7.6,1),(13.3,16,.7)]
    seg+= [(20.6,26.4,1.6)] if who=='a' else [(27,28,.4)]
    seg+=[(27.8,34.2,1.3)] if who=='a' else [(27.8,33.6,1.3)]
    v=0
    for a,b,s in seg:
        if a<=t<b: v=max(v,s*min(1,(t-a)*4,(b-t)*4))
    return v
def fighter(c,cam,track,t,col,alpha=1.0,ghost=False,who='a'):
    J=skeleton(track,t)
    q={k:cam.pr(v) for k,v in J.items() if k!='fwd'}
    if any(v is None for v in q.values()): return
    au=aura_level(who,t) if not ghost else 0
    def W_(k,r): return max(2,cam.F*r/q[k][2])
    segs=[('hip','chest',.095),('chest','neck',.08)]
    for s in 'lr': segs+=[('chest',s+'s',.08),(s+'s',s+'e',.078),(s+'e',s+'h',.068),('hip',s+'p',.085),(s+'p',s+'k',.092),(s+'k',s+'f',.078)]
    segs.sort(key=lambda s:-(q[s[0]][2]+q[s[1]][2]))
    def line(a,b,w,paint): paint.setStrokeWidth(w); c.drawLine(q[a][0],q[a][1],q[b][0],q[b][1],paint)
    hr=W_('head',.17)
    if au>0:
        for a,b,w in segs: line(a,b,W_(a,w)*(2.6+au),P(C(*col,60*min(1,au)),stroke=1,blur=W_(a,w)*.9,add=True))
        for j in range(int(46*au)):
            r=random.Random(j*13+(who=='b')); life=(t*r.uniform(1.2,2.4)+r.random())%1
            base=J['hip']+V(r.uniform(-.5,.5),r.uniform(-.9,.4),r.uniform(-.4,.4))
            u=cam.pr(base+V(0,life*1.6*au,0)); v=cam.pr(base+V(math.sin(t*9+j)*.08,life*1.6*au+.3*au,0))
            if u and v: c.drawLine(u[0],u[1],v[0],v[1],P(C(*col,200*(1-life)),stroke=max(2,cam.F*.03/u[2]),add=True))
    if ghost:
        for a,b,w in segs: line(a,b,W_(a,w),P(C(*col,110*alpha),stroke=1,add=True))
        c.drawCircle(q['head'][0],q['head'][1],hr,P(C(*col,110*alpha),add=True)); return
    # scarf
    pts=[]
    for i in range(12):
        tt=max(0,t-i*.035); jj=skeleton(track,tt)
        p=jj['neck']-jj['fwd']*i*.085+V(0,math.sin(t*11-i*.8)*.025*i-i*i*.0025,math.cos(t*9-i*.7)*.02*i)
        pts.append(cam.pr(p))
    for i in range(11):
        if pts[i] and pts[i+1]: c.drawLine(pts[i][0],pts[i][1],pts[i+1][0],pts[i+1][1],P(C(*col),stroke=max(2,cam.F*.085*(1-i/13)/pts[i][2])))
    body=C(12,10,22)
    for a,b,w in segs:
        line(a,b,W_(a,w)*1.42,P(C(*col),stroke=1)); line(a,b,W_(a,w),P(body,stroke=1))
    for s in 'lr':
        for k in (s+'h',s+'f'):
            r=W_(k,.062); c.drawCircle(q[k][0],q[k][1],r*1.35,P(C(*col))); c.drawCircle(q[k][0],q[k][1],r,P(body))
    hx,hy,_=q['head']; c.drawCircle(hx,hy,hr*1.14,P(C(*col))); c.drawCircle(hx,hy,hr*.95,P(body))
    # headband + eyes
    fw=J['fwd']; side=V(-fw[2],0,fw[0]); up=norm(J['head']-J['neck'])
    ring=[cam.pr(J['head']+up*.055+(fw*math.cos(a)+side*math.sin(a))*.172) for a in np.linspace(-2.2,2.2,18)]
    for i in range(17):
        a=-2.2+4.4*i/17; nrm=fw*math.cos(a)+side*math.sin(a)
        if ring[i] and ring[i+1] and np.dot(nrm,cam.e-J['head'])>0: c.drawLine(ring[i][0],ring[i][1],ring[i+1][0],ring[i+1][1],P(C(*col),stroke=max(1.5,cam.F*.038/ring[i][2])))
    glow=1 if (au>0 or (who=='a' and 20.6<t<27)) else .35
    for sd in (-1,1):
        a=fw*math.cos(.5*sd)+side*math.sin(.5*sd)
        if np.dot(a,norm(cam.e-J['head']))>.15:
            e0=cam.pr(J['head']+(fw*math.cos(.22*sd)+side*math.sin(.22*sd))*.17-up*.035)
            e1=cam.pr(J['head']+(fw*math.cos(.78*sd)+side*math.sin(.78*sd))*.17+up*.01)
            if e0 and e1:
                w=max(2,cam.F*.028/e0[2])
                c.drawLine(e0[0],e0[1],e1[0],e1[1],P(C(*col,230*glow),stroke=w*3,blur=w*2,add=True)); c.drawLine(e0[0],e0[1],e1[0],e1[1],P(C(255,255,255),stroke=w))
def trails(c,cam,track,t,col):
    for limb in ('lh','rh','lf','rf'):
        pts=[skeleton(track,max(0,t-i*.018))[limb] for i in range(9)]
        if np.linalg.norm(pts[0]-pts[4])<.3 or np.linalg.norm(pts[0]-pts[4])>6: continue
        q=[cam.pr(p) for p in pts]
        for i in range(8):
            if q[i] and q[i+1]:
                w=cam.F*.13*(1-i/8)/q[i][2]
                c.drawLine(q[i][0],q[i][1],q[i+1][0],q[i+1][1],P(C(*col,170*(1-i/8)),stroke=max(2,w),add=True))
                c.drawLine(q[i][0],q[i][1],q[i+1][0],q[i+1][1],P(C(255,255,255,200*(1-i/8)),stroke=max(1,w*.35),add=True))
def orb(c,cam,p,r,col,t):
    q=cam.pr(p)
    if not q: return
    R=cam.F*r/q[2]
    for k,a in ((3.2,60),(1.9,120),(1.2,220)): c.drawCircle(q[0],q[1],R*k,P(C(*col,a),blur=max(2,R*k*.35),add=True))
    c.drawCircle(q[0],q[1],R*.75,P(C(255,255,255),blur=max(1,R*.1)))
    for j in range(14):
        ra=random.Random(int(t*24)*31+j); a=ra.uniform(0,6.28); path=skia.Path(); path.moveTo(q[0]+math.cos(a)*R,q[1]+math.sin(a)*R)
        for s in range(1,4): a+=ra.uniform(-.5,.5); path.lineTo(q[0]+math.cos(a)*R*(1+s*.6),q[1]+math.sin(a)*R*(1+s*.6))
        c.drawPath(path,P(C(*col,230),stroke=max(1.5,R*.05),add=True))
def beam(c,cam,a,b,r,col,t):
    n=18; pts=[cam.pr(a+(b-a)*i/n) for i in range(n+1)]
    for width,colr,blur in ((2.8,(*col,80),.6),(1.6,(*col,190),.3),(.7,(255,255,255,255),.08)):
        for i in range(n):
            u,v=pts[i],pts[i+1]
            if u and v:
                w=cam.F*r*width*(1+.14*math.sin(t*50-i*1.7))/((u[2]+v[2])/2)
                c.drawLine(u[0],u[1],v[0],v[1],P(C(*colr),stroke=max(2,w),blur=max(.5,w*blur*.4),add=True))
def frame(f,surf):
    tv=f/FPS; t=warp(tv); c=surf.getCanvas(); c.resetMatrix()
    s=next((x for x in SHOTS if x[0]<=tv<x[1]),SHOTS[-1]); u=clamp((tv-s[0])/(s[1]-s[0]))
    eye,tgt,F,roll=s[2](u,t)
    sh=0
    for T,p,_ in HITS:
        a=tv-T
        if 0<=a<.5: sh=max(sh,p*p*2.6*(1-a/.5)**2)
    if 30.5<tv<34.6: sh=max(sh,8)
    r=random.Random(f); cam=Cam(eye,tgt,F,roll+r.uniform(-1,1)*sh*.0006)
    c.save(); c.translate(r.uniform(-sh,sh),r.uniform(-sh,sh))
    c.save(); c.translate(960,540); c.scale(1.03,1.03); c.translate(-960,-540)
    dark=sky(c,cam,t); ground(c,cam,t,dark)
    items=[(np.linalg.norm(rk[0]+V(0,rk[2]/2,0)-cam.e),'r',rk) for rk in ROCKS]
    items+=[(np.linalg.norm(PA(t)+V(0,1,0)-cam.e),'a',None),(np.linalg.norm(PB(t)+V(0,1,0)-cam.e),'b',None)]
    for d,k,o in sorted(items,key=lambda x:-x[0]):
        if k=='r': draw_rock(c,cam,o,dark)
        else:
            tr,col=(A,BLUE) if k=='a' else (B,RED)
            # afterimages when moving fast
            if np.linalg.norm(sample(tr,t)[0]-sample(tr,max(0,t-.08))[0])>.35:
                for g in (3,2,1): fighter(c,cam,tr,max(0,t-g*.045),col,alpha=.8-g*.2,ghost=True,who=k)
            trails(c,cam,tr,t,col); fighter(c,cam,tr,t,col,who=k)
    # floating rocks during power ups
    for wh,pf,col in (('a',PA,BLUE),('b',PB,RED)):
        au=aura_level(wh,t)
        if au>0:
            for j in range(22):
                ra=random.Random(j+(wh=='b')*99); an=ra.uniform(0,6.28)+t*.4; d=ra.uniform(.8,2.6)
                q=cam.pr(pf(t)*V(1,0,1)+V(math.cos(an)*d,((t*ra.uniform(.3,.9)+ra.random())%1)*2.2*au,math.sin(an)*d))
                if q:
                    s_=cam.F*ra.uniform(.02,.08)/q[2]; path=skia.Path(); path.addPoly([skia.Point(q[0]+math.cos(a)*s_*ra.uniform(.6,1.4),q[1]+math.sin(a)*s_) for a in (0,1.4,2.8,4.2,5.3)],True); c.drawPath(path,P(C(34,18,34)))
    # charge orbs + beams
    ha=(skeleton(A,t)['lh']+skeleton(A,t)['rh'])/2; hb=(skeleton(B,t)['lh']+skeleton(B,t)['rh'])/2
    if 27.9<t<30.45:
        g=ease((t-27.9)/2.3); orb(c,cam,ha,.05+.22*g,BLUE,t); orb(c,cam,hb,.05+.22*g,RED,t)
    if 30.45<=t<34.3:
        cx=V(clash(t),1.12,0); g=snap((t-30.45)/.5); fade=1-ease((t-33.8)/.45)
        ea=ha+(cx-ha)*g; eb=hb+(cx-hb)*g
        beam(c,cam,ha,ea,.17*fade+.01,BLUE,t)
        if t<33.75: beam(c,cam,hb,eb,.17,RED,t)
        orb(c,cam,ha,.2*fade+.01,BLUE,t)
        if t<33.75: orb(c,cam,hb,.2,RED,t)
        if t>30.95 and t<33.8:
            orb(c,cam,cx,.5+.08*math.sin(t*40),(220,170,255),t)
            for j in range(50):
                ra=random.Random(j*7); life=(t*2.2+ra.random())%1; d=norm(V(ra.uniform(-1,1),ra.uniform(-.3,1),ra.uniform(-1,1)))
                a_=cam.pr(cx+d*life*3); b_=cam.pr(cx+d*(life*3+.35))
                if a_ and b_: c.drawLine(a_[0],a_[1],b_[0],b_[1],P(C(255,220,250,230*(1-life)),stroke=max(1.5,cam.F*.025/a_[2]),add=True))
    if 33.75<t<35:
        orb(c,cam,V(3.6,1.2,0),.3+(t-33.75)*1.8*(1-ease((t-34.3)/.7)),BLUE,t)
    if 38.6<=t: orb(c,cam,V(0,1.5,0),.09*max(0,1-(t-38.6)/1.2)+.005,(255,230,200),t)
    # impacts: sparks, debris, smoke
    for n,(T,p,pos) in enumerate(HITS):
        a=t-T
        if a<0 or a>1.6: continue
        q=cam.pr(pos)
        if q and a<.22 and p<4:
            R=cam.F*(.1+p*.07)/q[2]*(1+a*5); al=235*(1-a/.22)
            path=skia.Path()
            for j in range(28):
                an=j/28*6.283; rr=R*(1.5 if j%2==0 else .35)*random.Random(n*99+j).uniform(.6,1.3); pt=(q[0]+math.cos(an)*rr,q[1]+math.sin(an)*rr)
                path.moveTo(*pt) if j==0 else path.lineTo(*pt)
            path.close(); c.drawPath(path,P(C(255,245,220,al),add=True)); c.drawCircle(q[0],q[1],R*(1+a*9),P(C(255,255,255,al*.45),stroke=max(2,R*.08),add=True))
        for j in range(p*14):
            ra=random.Random(n*1000+j); d=V(ra.uniform(-1,1),ra.uniform(-.2,1),ra.uniform(-1,1)); sp=ra.uniform(2,4+p*2)
            x=pos+d*sp*a+V(0,-5*a*a,0)
            if x[1]<0: x[1]=0
            u_=cam.pr(x)
            if not u_: continue
            if p>=3 and j%3==0:
                s_=cam.F*ra.uniform(.03,.1)/u_[2]; c.save(); c.translate(u_[0],u_[1]); c.rotate(a*400*ra.uniform(-1,1)); c.drawRect(skia.Rect.MakeXYWH(-s_,-s_*.7,s_*2,s_*1.4),P(C(36,20,34,255*(1-a/1.6)))); c.restore()
            elif a<.6:
                v_=cam.pr(x-d*sp*.05)
                if v_: c.drawLine(u_[0],u_[1],v_[0],v_[1],P(C(255,210,130,255*(1-a/.6)),stroke=max(1.5,cam.F*.018/u_[2]),add=True))
        if pos[1]<.3 or p==4:
            for j in range(26):
                ra=random.Random(n*77+j); an=ra.uniform(0,6.28); d=ra.uniform(.3,1.6)+a*p*.8
                u_=cam.pr(V(pos[0]+math.cos(an)*d,ra.uniform(.1,.7)+a*ra.uniform(.2,1),pos[2]+math.sin(an)*d))
                if u_ and u_[2]>1: c.drawCircle(u_[0],u_[1],min(260,cam.F*(.2+a*.35)/u_[2]),P(C(170,120,120,120*(1-a/1.6)),blur=22))
    c.restore(); c.restore()
    # wind dust
    for j in range(60):
        ra=random.Random(j+500); x=(ra.uniform(0,W)+tv*ra.uniform(100,420))%(W+100)-50; y=ra.uniform(0,H)+math.sin(tv*2+j)*20
        c.drawLine(x,y,x+ra.uniform(6,30),y-2,P(C(255,210,190,50),stroke=2))
    # speed lines
    lines=0
    for a,b,v in ((6.7,7.55,1),(8.25,10.7,.45),(13.55,14.6,.8),(15.6,16.35,1),(22.5,25.4,.8),(3.2,3.6,.8),(4.1,4.5,.8),(20.3,21.3,.7),(32.4,33.8,.7)):
        if a<=tv<b: lines=v
    if lines:
        ra=random.Random(int(tv*30))
        for j in range(int(110*lines)):
            an=ra.uniform(0,6.283); r0=ra.uniform(560,900); path=skia.Path(); w=ra.uniform(.004,.012)
            path.moveTo(960+math.cos(an)*r0*1.25,540+math.sin(an)*r0*.8); path.lineTo(960+math.cos(an-w)*1600,540+math.sin(an-w)*1600); path.lineTo(960+math.cos(an+w)*1600,540+math.sin(an+w)*1600); path.close()
            c.drawPath(path,P(C(255,255,255,ra.uniform(60,150))))
    # impact frames
    for T,p,pos in HITS:
        a=tv-T
        if p>=3 and 0<=a<.1:
            img=surf.makeImageSnapshot()
            inv=a<.05
            k=-1 if inv else 1
            m=[k*1.2,k*2.4,k*.4,0,(2.2 if inv else -1.6)]*1
            pt=skia.Paint(); pt.setColorFilter(skia.ColorFilters.Matrix(m+m+m+[0,0,0,1,0])); c.drawImage(img,0,0,skia.SamplingOptions(),pt)
    fl=0
    for T,d_,v in ((7.62,.25,.6),(16.45,.3,.7),(20.9,.25,.6),(33.85,.9,1),(38.62,.5,.8),(31.05,.2,.6)):
        if T<=tv<T+d_: fl=max(fl,v*(1-(tv-T)/d_))
    if fl: c.drawPaint(P(C(255,255,255,255*fl)))
    c.drawPaint(P(C(0,0,0),sh=skia.GradientShader.MakeRadial((960,540),1200,[C(0,0,0,0),C(0,0,0,0),C(0,0,10,170)],[0,.55,1])))
    bar=90*ease(tv/1.0)
    c.drawRect(skia.Rect.MakeWH(W,bar),P(C(0,0,0))); c.drawRect(skia.Rect.MakeXYWH(0,H-bar,W,bar),P(C(0,0,0)))
    fade=max(1-tv/.8,(tv-39.2)/.8)
    if fade>0: c.drawPaint(P(C(0,0,0,255*min(1,fade))))
    return surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)
def audio():
    R=44100; n=int(DUR*R); mus=np.zeros(n+R*3); fx=np.zeros(n+R*3); rng=np.random.default_rng(3)
    T=lambda d: np.arange(int(d*R))/R
    def add(b,at,x):
        i=max(0,int(at*R)); x=x[:len(b)-i]; b[i:i+len(x)]+=x
    def lp(x,k): return np.convolve(x,np.ones(k)/k,'same')
    def kick(g=.5): e=T(.35); return g*np.exp(-10*e)*np.sin(2*np.pi*(45*e+4*(1-np.exp(-28*e))))
    def snare(g=.2): e=T(.22); return g*np.exp(-18*e)*(rng.uniform(-1,1,len(e))+.5*np.sin(2*np.pi*190*e))
    def tone(f,d,g,dec): e=T(d); return g*np.exp(-dec*e)*np.minimum(1,e/.01)*(2*((f*e)%1)-1)
    def pad(at,d,fs,g):
        e=T(d); env=np.minimum(1,np.minimum(e/1.0,(d-e)/1.0)); add(mus,at,g*env*sum(np.sin(2*np.pi*f*e)+.3*np.sin(2*np.pi*f*2.003*e) for f in fs))
    pad(0,7,(73.4,110,146.8),.05); pad(16.4,6.2,(65.4,98,130.8),.06); pad(34.2,5.8,(146.8,220,293.7,370),.035)
    for i,f in enumerate((293.7,349,440,392,349,293.7)): add(mus,.6+i*.95,lp(tone(f,1.8,.08,2.5),14))
    beat=60/150
    def drive(a,b,g):
        k=0
        for x in np.arange(a,b,beat/2):
            if k%4==0: add(mus,x,kick(.45*g))
            if k%8==4: add(mus,x,snare(.22*g))
            if k%8==7: add(mus,x,kick(.3*g))
            add(mus,x,.035*g*np.exp(-70*T(.1))*rng.uniform(-1,1,len(T(.1))))
            root=(73.4,73.4,87.3,65.4)[int((x-a)/(beat*4))%4]
            add(mus,x,lp(tone(root,beat/2,.13*g,6),18))
            if k%2==0: add(mus,x,lp(tone(root*(4,5,6,8,6,5,4,3)[(k//2)%8],.3,.05*g,9),8))
            k+=1
    drive(7.55,16.0,1); drive(22.5,27.8,1.15); drive(30.45,33.8,1.2)
    for x in np.arange(27.8,30.4,beat/4): add(mus,x,snare(.04+.14*(x-27.8)/2.6))
    def whoosh(at,d=.3,g=.35):
        e=T(d); add(fx,at,g*lp(rng.uniform(-1,1,len(e)),10)*np.sin(np.pi*e/d)**2*2)
    def boom(at,g,d=1.6):
        e=T(d); add(fx,at,g*np.exp(-3.2*e)*(np.sin(2*np.pi*(34*e+2.6*(1-np.exp(-14*e))))+2.2*lp(rng.uniform(-1,1,len(e)),60)))
    for t_,p,_ in HITS:
        e=T(.18); add(fx,t_,(.25+p*.08)*np.exp(-28*e)*(rng.uniform(-1,1,len(e))*np.exp(-20*e)+np.sin(2*np.pi*(90*e+3*(1-np.exp(-40*e))))*1.6))
        if p>=3: boom(t_,.22+.06*p)
        elif p==2: boom(t_,.16,.7)
        whoosh(t_-.22,.24,.22)
    for x,d in ((3.1,.35),(4.0,.35),(6.7,.85),(13.6,.9),(15.05,.25),(22.5,.4),(23.1,.3),(23.65,.3),(24.2,.3),(25.9,.8),(34.3,.8)): whoosh(x,d,.4)
    for at,d,g in ((5.1,2.2,.12),(20.6,2.0,.2),(27.9,2.55,.22)):
        e=T(d); f=80+320*(e/d)**2; ph=np.cumsum(f)/R
        add(fx,at,g*np.minimum(1,e/.4)*np.minimum(1,(d-e)/.15)*(np.sin(2*np.pi*ph)*.6+np.sin(2*np.pi*ph*1.51)*.3+lp(rng.uniform(-1,1,len(e)),5)*(.3+.7*(e/d)))*(1+.4*np.sin(2*np.pi*18*e)))
    e=T(3.7); add(fx,30.45,.2*np.minimum(1,e/.05)*np.minimum(1,(3.7-e)/.3)*(lp(rng.uniform(-1,1,len(e)),7)*1.6+np.sin(2*np.pi*55*e)+.5*np.sin(2*np.pi*(440*e+8*np.sin(2*np.pi*7*e)))*.4)*(1+.3*np.sin(2*np.pi*23*e)))
    boom(33.82,.7,2.6)
    e=T(8); wind=lp(rng.uniform(-1,1,len(e)),90)
    add(fx,0,wind*.5*np.minimum(1,(8-e)/2)); add(fx,17,wind[:int(4*R)]*.4); add(fx,34.5,wind[:int(5.5*R)]*.4)
    for x in (18.9,19.7,20.4): add(mus,x,kick(.35)); add(mus,x+.18,kick(.22))
    a=np.tanh((mus*.95+fx)*1.1)[:n]*.92
    a[-int(.8*R):]*=np.linspace(1,0,int(.8*R))
    with wave.open('a.wav','wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(R); w.writeframes((a*32000).astype(np.int16).tobytes())
if __name__=="__main__":
    surf=skia.Surface(W,H); N=int(DUR*FPS); m=sys.argv[1]
    if m=="audio": audio()
    elif m=="preview":
        from PIL import Image
        ts=[1,3.9,5.5,7.2,7.6,7.9,8.5,9.4,10.3,11.0,11.6,12.4,13.6,14.6,15.4,16.0,16.8,18,19.6,21,22,22.95,23.5,24.6,25.3,27,28.8,30,30.8,31.9,32.8,33.6,34.5,35.8,38,38.9]
        S=Image.new("RGB",(2400,1350))
        for i,t in enumerate(ts): S.paste(Image.fromarray(frame(int(t*FPS),surf),"RGBA").convert("RGB").resize((400,225)),((i%6)*400,(i//6)*225))
        S.save('p.png')
    else:
        k=int(m); a,b=k*N//8,(k+1)*N//8
        p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgba","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","veryfast","-crf","19","-threads","1","-pix_fmt","yuv420p",f"seg{k}.mp4"],stdin=subprocess.PIPE)
        for f in range(a,b): p.stdin.write(frame(f,surf).tobytes())
        p.stdin.close(); p.wait()
