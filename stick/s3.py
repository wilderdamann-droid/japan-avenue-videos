import math,random,sys,subprocess,wave,numpy as np,skia
import s as m
from s import V,C,P,norm,clamp,ease,snap,acc,lerp,Cam,orbit
W,H,FPS,DUR=1920,1080,30,31.0
WC=(250,250,250); RC=(255,26,8); CY=(255,176,10)
PI=math.pi
def K(t,x,y,z,yaw,pose,e=None): return (t,x,y,z,yaw,pose)+((e,) if e else ())
A=[K(0,-4,0,0,0,'stand'),K(1.3,-4,0,0,0,'ready'),K(1.85,-4,0,0,0,'ready'),K(2.0,-3.8,0,0,0,'block',snap),K(2.3,-3.8,0,0,0,'guard'),
 K(2.45,-3.2,0,0,0,'punchR',snap),
 K(2.451,0,0,2,-PI/2,'kick'),K(2.75,0,0,1,-PI/2,'kick'),
 K(2.751,-2,2.5,0,0,'wind'),K(2.95,-.6,2.5,0,0,'punchR',snap),
 K(2.951,3,0,-1,PI,'wind'),K(3.2,1.8,0,-1,PI,'punchL',snap),
 K(3.201,0,4,0,0,'axeup'),K(3.45,0,3.6,0,0,'axedn',snap),
 K(3.451,-3,.0,1,0,'dash'),K(3.7,-.7,0,0,0,'punchR',snap),K(3.85,-.6,0,0,0,'punchL',snap),K(4.0,-.55,0,0,0,'punchR',snap),K(4.15,-.5,0,0,0,'kick',snap),K(4.3,-.5,0,0,0,'punchL',snap),K(4.45,-.4,0,0,0,'upper',snap),
 K(4.8,-1.5,0,0,0,'guard'),K(5.2,-3.5,0,0,0,'power'),K(5.6,-3.5,0,0,0,'ready'),
 K(5.601,-2.4,0,0,0,'dash'),K(6.2,-.75,0,0,0,'punchR',acc),K(6.5,-.75,0,0,0,'punchR'),K(6.9,-3.5,1.5,0,0,'air',snap),K(7.3,-4.5,0,0,0,'kneel'),
 K(8.2,-4.5,0,0,0,'ready'),K(8.4,-4.5,0,0,0,'dash'),K(8.8,-2.5,2.4,0,0,'dash'),K(9.15,-.5,3.6,0,0,'dash'),K(9.5,1.0,4.6,0,0,'air'),K(9.9,.5,0,2,0,'ready',acc),
 K(10.15,-2,0,-1.5,0,'dash',snap),K(10.45,1,0,1.8,0,'dash',snap),K(10.75,-1,0,-2,0,'dash',snap),K(11.05,2,0,1,0,'dash',snap),K(11.35,-2.5,0,.5,0,'dash',snap),
 K(11.65,-2.5,0,.5,0,'charge'),K(11.95,2.3,0,0,0,'wind',acc),K(12.1,2.7,0,0,0,'upper',snap),K(12.7,2.7,0,0,0,'upper'),
 K(12.701,3.2,9,0,0,'axeup'),K(13.2,3.4,9,0,0,'axeup'),K(13.4,3.6,8.2,0,0,'axedn',snap),K(13.9,3.6,8,0,0,'axedn'),K(14.8,1,0,0,0,'kneel',acc),
 K(15.6,-1,0,0,0,'stand'),K(17.6,-3,0,0,0,'ready'),K(18.2,-3,0,0,0,'charge'),K(19.3,-3,0,0,0,'axeup',snap),K(19.9,-3,0,0,0,'axeup'),K(20.15,-2.6,0,0,0,'axedn',snap),K(21.2,-2.6,0,0,0,'axedn'),
 K(21.5,-2.6,0,0,0,'guard'),K(23.3,-2.6,0,0,0,'guard'),
 K(23.301,5.5,0,0,PI,'ready'),K(24.2,5.5,0,0,PI,'ready'),K(24.45,4.2,0,0,PI,'punchR',snap),K(24.8,3.5,0,0,PI,'punchR'),
 K(25.2,-5,0,0,0,'ready'),K(26.2,-4.2,0,0,0,'charge'),K(26.4,-4.0,0,0,0,'fire',snap),K(27.6,-4.3,0,0,0,'fire'),
 K(28.0,-4,0,0,0,'kneel'),K(29.0,-4,0,0,0,'kneel'),K(29.6,-4,0,0,0,'stand'),K(31,-4,0,0,0,'stand')]
B=[K(0,4,0,0,PI,'stand'),K(1.3,4,0,0,PI,'ready'),K(1.75,4,0,0,PI,'ready'),
 K(1.751,-2.4,0,0,PI,'wind'),K(2.0,-2.9,0,0,PI,'punchR',snap),K(2.3,-2.8,0,0,PI,'punchR'),K(2.45,-2.2,0,0,PI,'hit',snap),
 K(2.451,0,0,.1,PI/2,'block'),K(2.75,0,0,-.2,PI/2,'block'),
 K(2.751,.6,2.5,0,PI,'wind'),K(2.95,.4,2.5,0,PI,'punchL',snap),
 K(2.951,.5,0,-1,0,'wind'),K(3.2,.7,0,-1,0,'punchR',snap),
 K(3.201,0,2.0,0,PI,'block'),K(3.45,0,1.6,0,PI,'block'),
 K(3.451,3,0,0,PI,'dash'),K(3.7,.6,0,0,PI,'punchL',snap),K(3.85,.55,0,0,PI,'punchR',snap),K(4.0,.55,0,0,PI,'punchL',snap),K(4.15,.6,0,0,PI,'duck',snap),K(4.3,.55,0,0,PI,'block',snap),K(4.45,.8,2,0,PI,'air',snap),
 K(4.8,1.5,0,0,PI,'kneel'),K(5.2,0,0,0,PI,'stand'),K(5.6,0,0,0,PI,'guard'),K(6.2,0,0,0,PI,'duck'),K(6.45,0,0,0,PI,'charge',snap),K(6.6,0,.6,0,PI,'power',snap),K(7.3,0,0,0,PI,'power'),
 K(7.8,1.5,0,0,PI,'ready'),K(7.9,2.0,1.6,0,PI,'axeup',snap),K(8.15,2.0,0,0,PI,'kneel',acc),K(9.2,2.0,0,0,PI,'kneel'),K(9.6,2.5,0,0,PI,'power'),K(11.7,2.5,0,0,PI,'power'),K(11.95,3.2,0,0,PI,'guard'),
 K(12.1,3.4,.5,0,PI,'hit',snap),K(12.7,3.6,8.4,0,PI,'air',snap),K(13.35,4.2,8.3,0,PI,'air'),K(13.45,4.6,7.6,0,PI,'fall',snap),K(14.0,9,.3,0,PI,'fall',acc),K(14.4,10.6,.2,0,PI,'lie'),K(15.6,10.6,.2,0,PI,'lie'),
 K(15.601,3.5,0,0,PI,'kneel'),K(16.3,3.5,0,0,PI,'stand'),K(16.8,3.5,0,0,PI,'power'),K(17.0,3.5,0,0,PI,'axeup'),K(19.0,3.5,0,0,PI,'axeup'),K(19.4,3.5,0,0,PI,'punchR',snap),K(20.2,3.5,0,0,PI,'punchR'),K(20.6,4,0,0,PI,'block'),
 K(21.3,3,0,0,PI,'ready'),K(21.7,3,0,0,PI,'stand'),
 K(21.701,-1.2,0,1.4,-.9,'punchR'),K(22.1,-1.2,0,1.4,-.9,'punchR'),
 K(22.101,-4,0,0,0,'punchL'),K(22.5,-4,0,0,0,'punchL'),
 K(22.501,-1.5,2,-1.3,2.3,'kick'),K(22.9,-1.5,2,-1.3,2.3,'kick'),
 K(22.901,1,0,0,PI,'stand'),K(23.9,1,0,0,PI,'stand'),K(24.2,1,0,0,0,'guard'),K(24.45,.8,0,0,0,'hit',snap),K(24.8,-2,1.2,0,0,'air',snap),K(25.2,5,0,0,PI,'kneel'),
 K(25.3,5,0,0,PI,'ready'),K(26.2,4.2,0,0,PI,'charge'),K(26.4,4.0,0,0,PI,'fire',snap),K(27.6,4.3,0,0,PI,'fire'),
 K(28.0,4,0,0,PI,'kneel'),K(29.4,4,0,0,PI,'kneel'),K(30.1,4.6,0,0,PI,'lie',acc),K(31,4.6,0,0,PI,'lie')]
m.A,m.B=A,B
def rock(c,cam,rk,dark):
    pos,r,h,js,ph=rk; d=np.linalg.norm(pos-cam.e); g=int(lerp(28,48,clamp((d-12)/40))*(1-dark*.4))
    pts=[pos+V(math.cos(ph+i*1.047)*r*js[i],0,math.sin(ph+i*1.047)*r*js[i]) for i in range(6)]
    top=[pos+V(math.cos(ph+i*1.047)*r*js[i]*.45,h*js[(i+2)%6],math.sin(ph+i*1.047)*r*js[i]*.45) for i in range(6)]
    for f in [[pts[i],pts[(i+1)%6],top[(i+1)%6],top[i]] for i in range(6)]+[top]:
        p=m.clip_poly(cam,f)
        if p: c.drawPath(p,P(C(g*RK[0],g*RK[1],g*RK[2])))
GC=(52,52,54); LW=.125; HR=.215; RK=(1,1,1.04)
m.draw_rock=rock
def tele(tr):
    out=[]
    for a,b in zip(tr,tr[1:]):
        if b[0]-a[0]<.02 and np.linalg.norm(V(*a[1:4])-V(*b[1:4]))>.6: out.append((b[0],V(*a[1:4]),V(*b[1:4])))
    return out
TPA,TPB=tele(A),tele(B)
# clones of white surrounding red
CL=[]
for i,(dx,dz) in enumerate(((1,0),(0,1),(0,-1),(.7,.75),(-.7,-.75))):
    yaw=math.atan2(-dz,-dx); d=V(dx,0,dz)/math.hypot(dx,dz)
    s0=d*3; s1=d*.75
    CL.append([K(0,s0[0],0,s0[2],yaw,'ready'),K(5.6,s0[0],0,s0[2],yaw,'ready'),K(5.7,s0[0],0,s0[2],yaw,'dash'),K(6.2,s1[0],0,s1[2],yaw,'punchR' if i%2 else 'kick',acc),K(6.5,s1[0],0,s1[2],yaw,'punchR' if i%2 else 'kick'),K(7.0,d[0]*6,1.5,d[2]*6,yaw,'fall',snap),K(9,d[0]*8,0,d[2]*8,yaw,'lie')])
# (time, power, position)
m.HITS=HITS=[(2.0,3,V(-3.4,1.4,0)),(2.45,2,V(-2.5,1.4,0)),(2.7,2,V(0,1.4,.4)),(2.95,2,V(0,3.8,0)),(3.2,2,V(1.2,1.4,-1)),(3.45,3,V(0,3.2,0)),
 (3.7,1,V(0,1.4,0)),(3.85,1,V(0,1.5,0)),(4.0,1,V(0,1.3,0)),(4.15,1,V(0,1.6,0)),(4.3,1,V(0,1.2,0)),(4.45,3,V(.3,2,0)),
 (6.2,2,V(0,1.4,0)),(6.55,4,V(0,0,0)),(8.15,4,V(1.6,0,0)),(12.1,4,V(3.1,1.6,0)),(13.4,4,V(4.3,9,0)),(13.7,3,V(6.5,4,0)),(14.0,4,V(9,0,0)),
 (20.1,4,V(.3,5,0)),(20.75,4,V(.5,0,-4)),(20.8,3,V(1,0,4)),(23.35,4,V(-2.6,1.2,0)),(24.45,3,V(1.5,1.4,0)),(24.8,2,V(-2,1,0)),(26.9,4,V(0,1.5,0))]
CRACK=[(2.0,V(-3.4,0,0),2),(6.55,V(0,0,0),3.5),(8.15,V(1.6,0,0),3),(12.1,V(2.8,0,0),2.5),(14.0,V(9,0,0),5),(20.75,V(.5,0,-4),4),(20.8,V(1,0,4),3),(23.35,V(-2.6,0,0),3.5),(26.9,V(0,0,0),12)]
BOLTS=[(10.0,.5,2),(10.3,-2,-1.5),(10.6,1,1.8),(10.9,-1,-2),(11.2,2,1),(11.5,-2.5,.5),(9.75,.5,2)]
SPIKES=[(8.2+i*.07,V(1.2-i*.62,0,math.sin(i*2.1)*.25),.8+i*.3) for i in range(10)]
PILLARS=[(13.7,(V(6.6,0,0),1.0,6.5,[1,1.1,.9,1,1.15,.95],.3)),(13.85,(V(8.2,0,.6),.9,4.5,[1,.9,1.1,1,.9,1],1.1))]
def speed_of(tr,t): return np.linalg.norm(m.sample(tr,t)[0]-m.sample(tr,max(0,t-.06))[0])
def plain(c,cam,tr,t,col,alpha=1.0,scale=1.0):
    J=m.skeleton(tr,t); q={k:cam.pr(v) for k,v in J.items() if k!='fwd'}
    if any(v is None for v in q.values()): return
    def wd(k,r): return max(2,cam.F*r*scale/q[k][2])
    segs=[('hip','chest'),('chest','neck'),('neck','head')]
    for s_ in 'lr': segs+=[('chest',s_+'e'),(s_+'e',s_+'h'),('hip',s_+'k'),(s_+'k',s_+'f')]
    segs.sort(key=lambda g:-(q[g[0]][2]+q[g[1]][2]))
    pc=C(*col,255*alpha)
    for a,b in segs: c.drawLine(q[a][0],q[a][1],q[b][0],q[b][1],P(pc,stroke=wd(a,LW)))
    c.drawCircle(q['head'][0],q['head'][1],wd('head',HR),P(pc))
def who(c,cam,tr,t,col):
    sp=speed_of(tr,t)
    if sp>.3:
        for g in range(7,0,-1): plain(c,cam,tr,max(0,t-g*.011),col,scale=1-g*.11)
        a=cam.pr(m.sample(tr,max(0,t-.09))[0]+V(0,1.1,0)); b=cam.pr(m.sample(tr,t)[0]+V(0,1.1,0))
        if a and b:
            dx,dy=b[0]-a[0],b[1]-a[1]; L=math.hypot(dx,dy)
            if 40<L<2600:
                nx,ny=-dy/L,dx/L; ra=random.Random(int(t*30)); R=cam.F*.6/b[2]
                for j in range(9):
                    o=ra.uniform(-R,R); ln=ra.uniform(.7,2.2); w=ra.uniform(3,max(4,R*.09))
                    p=skia.Path(); x,y=b[0]+nx*o,b[1]+ny*o
                    p.moveTo(x,y); p.lineTo(x-dx*ln+nx*w,y-dy*ln+ny*w); p.lineTo(x-dx*ln*.8-nx*w,y-dy*ln*.8-ny*w); p.close()
                    c.drawPath(p,P(C(*col,230)))
    for limb in ('lh','rh','lf','rf'):
        pts=[m.skeleton(tr,max(0,t-i*.016))[limb] for i in range(7)]
        dd=np.linalg.norm(pts[0]-pts[4])
        if dd<.35 or dd>6: continue
        q=[cam.pr(p) for p in pts]
        if any(v is None for v in q): continue
        path=skia.Path(); up=[]; dn=[]
        for i in range(7):
            j,k=max(0,i-1),min(6,i+1); dx,dy=q[k][0]-q[j][0],q[k][1]-q[j][1]; L=math.hypot(dx,dy)+1e-6
            w=cam.F*.11*(1-i/6.5)/q[i][2]; up.append((q[i][0]-dy/L*w,q[i][1]+dx/L*w)); dn.append((q[i][0]+dy/L*w,q[i][1]-dx/L*w))
        path.addPoly([skia.Point(*p) for p in up+dn[::-1]],True); c.drawPath(path,P(C(*col,215)))
    plain(c,cam,tr,t,col)
def flatorb(c,cam,p,r,col,t):
    q=cam.pr(p)
    if not q: return
    R=cam.F*r/q[2]; warm=col!=(255,26,8)
    bands=((255,70,0),(255,150,0),(255,230,30)) if warm else ((170,0,20),(255,26,8),(255,110,70))
    c.drawCircle(q[0],q[1],R*2.4,P(C(*bands[1],110),blur=max(2,R*.7),add=True))
    ra=random.Random(int(t*30))
    for k,colr in zip((1.7,1.35,1.05),bands):
        path=skia.Path(); path.addPoly([skia.Point(q[0]+math.cos(i/26*6.283)*R*k*(1+(i%2)*ra.uniform(.05,.45)),q[1]+math.sin(i/26*6.283)*R*k*(1+(i%2)*.2)) for i in range(26)],True); c.drawPath(path,P(C(*colr)))
    c.drawCircle(q[0],q[1],R*.85,P(C(255,255,255)))
m.orb=flatorb
def band(c,cam,a,b,wa,wb,cols,t):
    u=cam.pr(a); v=cam.pr(b)
    if not u or not v: return
    dx,dy=v[0]-u[0],v[1]-u[1]; L=math.hypot(dx,dy)+1e-6; nx,ny=-dy/L,dx/L
    for k,colr in zip((1.0,.72,.48,.25),list(cols)+[(255,255,255)]):
        A_=min(2200,cam.F*wa*k/u[2]); B_=min(2200,cam.F*wb*k/v[2])*(1+.06*math.sin(t*60+k*9))
        path=skia.Path(); path.moveTo(u[0]+nx*A_,u[1]+ny*A_); path.lineTo(v[0]+nx*B_,v[1]+ny*B_); path.lineTo(v[0]-nx*B_,v[1]-ny*B_); path.lineTo(u[0]-nx*A_,u[1]-ny*A_); path.close()
        if k==1.0: c.drawPath(path,P(C(*colr,150),blur=30,add=True))
        c.drawPath(path,P(C(*colr)))
YB=((255,66,0),(255,150,0),(255,232,20)); RB=((140,0,30),(235,10,20),(255,100,90))
def line3(c,cam,a,b,width,col,add=True,blur=0):
    u=cam.pr(a); v=cam.pr(b)
    if u and v:
        w=max(1.2,cam.F*width/((u[2]+v[2])/2)); c.drawLine(u[0],u[1],v[0],v[1],P(col,stroke=w,add=add,blur=blur and w*blur))
def bolt(c,cam,a,b,seed,col,width=.12,jit=.6):
    r=random.Random(seed); pts=[a]
    for i in range(1,11): pts.append(a+(b-a)*i/11+V(r.uniform(-jit,jit),r.uniform(-.2,.2),r.uniform(-jit,jit)))
    pts.append(b)
    for i in range(11): line3(c,cam,pts[i],pts[i+1],width*3.4,C(*col,130),blur=.3)
    for i in range(11): line3(c,cam,pts[i],pts[i+1],width*1.2*(1-i*.04),C(255,255,255),add=False)
def ground(c,cam,t,dark):
    def disc(r,y=0,cen=V(0,0,0),n=40): return m.clip_poly(cam,[cen+V(math.cos(a)*r,y,math.sin(a)*r) for a in np.linspace(0,6.283,n)])
    k=1-dark*.6
    p=disc(200)
    if p: c.drawPath(p,P(C(GC[0]*k,GC[1]*k,GC[2]*k)))
    p=disc(14)
    if p: c.drawPath(p,P(C(GC[0]*k*1.1,GC[1]*k*1.1,GC[2]*k*1.1),blur=60))
    for x,z,sz,a in m.PEB[:60]:
        q=cam.pr(V(x,0,z))
        if q and q[2]<30:
            r=cam.F*sz/q[2]; c.drawOval(skia.Rect.MakeXYWH(q[0]-r,q[1]-r*.2,r*2,r*.4),P(C(38*k,38*k,40*k)))
    for n,(T,cen,size) in enumerate(CRACK):
        if t<T: continue
        g=snap((t-T)*6); r=random.Random(n)
        p=disc(size*.4*g,.003,cen,24)
        if p: c.drawPath(p,P(C(30,30,32,200)))
        for j in range(13):
            a=j/13*6.283+r.uniform(-.25,.25); tip=cen+V(math.cos(a),0,math.sin(a))*size*g*r.uniform(.6,1.2)
            p=m.clip_poly(cam,[cen+V(math.cos(a+1.57),.004,math.sin(a+1.57))*size*.05,tip+V(0,.004,0),cen+V(math.cos(a-1.57),.004,math.sin(a-1.57))*size*.05])
            if p: c.drawPath(p,P(C(24,24,26)))
    for T,pw,pos in HITS:
        a=t-T
        if pw>=2 and 0<=a<.5:
            rad=a*(10+pw*7); p=disc(rad,.02,V(pos[0],0,pos[2]),48)
            if p: c.drawPath(p,P(C(170,170,175,200*(1-a/.5)),stroke=26*(1-a/.5)+2))
def spike(c,cam,T,pos,h,t):
    if not T<=t<12.6: return
    g=snap((t-T)*9)*(1-ease((t-12.0)/.6))
    for dx,dz,hh in ((0,0,1),(.28,.3,.6),(-.25,-.28,.55)):
        for off,col in ((0,(120,120,125)),(1,(26,26,28))):
            p=m.clip_poly(cam,[pos+V(dx-.3+off*.3,0,dz),pos+V(dx*2,h*hh*g*1.1,dz*2),pos+V(dx+.3,0,dz)])
            if p: c.drawPath(p,P(C(*col)))
def meteor_pos(t):
    top=V(8,17,0); hold=V(1.6,9,0); hit=V(.3,5,0)
    if t<19.0: return lerp(top,hold,ease((t-16.9)/2.1))
    return lerp(hold,hit,acc((t-19.3)/.8))
def meteor(c,cam,t):
    if not 16.9<=t<20.95: return
    cut=t-20.1; R=2.5*ease((t-16.9)/1.3)+.1; base=meteor_pos(min(t,20.1))
    halves=[(None,base)] if cut<0 else [(1,base+V(.3,-4.5*cut*cut-.8*cut,-cut*5.2)),(-1,base+V(.3,-4.5*cut*cut-.8*cut,cut*5.2))]
    for side,pos in halves:
        q=cam.pr(pos)
        if not q: continue
        r=cam.F*R/q[2]; c.save()
        if side:
            z=cam.pr(pos+V(0,0,-side*R*3))
            d=V(z[0]-q[0],z[1]-q[1],0) if z else V(side,0,0); d=norm(d)
            if np.linalg.norm(d[:2])<.5: d=V(side,0,0)
            c.translate(q[0],q[1]); c.rotate(math.degrees(math.atan2(d[1],d[0]))); c.clipRect(skia.Rect.MakeLTRB(0,-r*4,r*4,r*4)); c.rotate(-math.degrees(math.atan2(d[1],d[0]))); c.translate(-q[0],-q[1])
        c.drawCircle(q[0],q[1],r*1.6,P(C(255,70,30,130),blur=r*.4,add=True))
        sh=skia.GradientShader.MakeRadial((q[0]-r*.3,q[1]+r*.35),r*1.5,[C(255,230,150),C(255,100,30),C(100,20,25),C(30,8,16)],[0,.3,.65,1])
        c.drawCircle(q[0],q[1],r,P(C(255,255,255),sh=sh))
        ra=random.Random(5)
        for j in range(16):
            a=ra.uniform(0,6.28); d=ra.uniform(.1,.85)*r; c.drawCircle(q[0]+math.cos(a)*d,q[1]+math.sin(a)*d,r*ra.uniform(.05,.14),P(C(40,8,12,170)))
        for j in range(26):
            ra=random.Random(j); a=ra.uniform(-2.6,-.2); life=(t*3+ra.random())%1; rr=r*(.9+life*1.1)
            c.drawLine(q[0]+math.cos(a)*rr,q[1]+math.sin(a)*rr,q[0]+math.cos(a)*(rr+r*.35),q[1]+math.sin(a)*(rr+r*.35),P(C(255,150,60,220*(1-life)),stroke=max(2,r*.05),add=True))
        c.restore()
def sword(c,cam,t):
    if not 18.3<=t<21.1: return
    J=m.skeleton(A,t); h=(J['lh']+J['rh'])/2
    L=9.5*snap((t-18.3)/.9)*(1-ease((t-20.8)/.3))
    ang=lerp(1.75,.15,acc((t-19.9)/.25))
    d=V(math.cos(ang),math.sin(ang),0)
    if 19.9<t<20.5:
        al=1-ease((t-20.15)/.35)
        for k,colr in ((1.0,(255,66,0)),(.82,(255,150,0)),(.64,(255,232,20))):
            pts=[h+V(math.cos(lerp(1.75,ang,i/16)),math.sin(lerp(1.75,ang,i/16)),0)*L*k for i in range(17)]
            p=m.clip_poly(cam,[h]+pts)
            if p: c.drawPath(p,P(C(*colr,235*al)))
    band(c,cam,h,h+d*L*.9,.34,.5,YB,t); band(c,cam,h+d*L*.9,h+d*L*1.12,.5,.01,YB,t)
BOMBS=[(21.75,V(-1.8,1.4,.9)),(22.15,V(-3.4,1.2,0)),(22.55,V(-2.1,2.2,-.7)),(22.75,V(-2.3,.6,.6)),(22.85,V(-3.0,2.1,.8))]
SHOTS=[
 (0,.8,lambda u,t:(orbit(V(0,1,0),lerp(16,10,snap(u)),-.5,lerp(5,1,snap(u))),V(0,1.2,0),1500,0)),
 (.8,1.3,lambda u,t:(V(-2.3,1.5,1.4),V(-4,1.3,0),lerp(1500,2000,snap(u)),.08)),
 (1.3,1.75,lambda u,t:(V(2.3,1.5,1.4),V(4,1.3,0),lerp(1500,2000,snap(u)),-.08)),
 (1.75,2.45,lambda u,t:(V(-2.0,1.0,lerp(4.6,3.6,snap(u))),V(-3.3,1.2,0),1500,-.12)),
 (2.45,2.75,lambda u,t:(V(3.4,1.0,1.8),V(0,1.2,0),1500,.15)),
 (2.75,2.95,lambda u,t:(V(0,1.2,5.5),V(0,3.0,0),1500,-.15)),
 (2.95,3.2,lambda u,t:(V(1.5,2.4,3.6),V(1.2,1.1,-1),1500,.12)),
 (3.2,3.45,lambda u,t:(V(2.6,.3,4.4),V(0,2.8,0),1300,-.2)),
 (3.45,4.45,lambda u,t:(orbit(V(0,1.2,0),lerp(3.6,3.0,u),lerp(-1.0,1.0,u),.2),V(0,1.2,0),1500,.08*math.sin(u*9))),
 (4.45,5.2,lambda u,t:(V(0,.5,lerp(5,8,snap(u))),V(0,lerp(2,1,u),0),1400,-.1)),
 (5.2,5.6,lambda u,t:(V(-5.2,1.4,1.6),V(-3,1.1,0),1500,.05)),
 (5.6,6.2,lambda u,t:(orbit(V(0,1,0),lerp(7,5,u),lerp(.2,1.1,u),3.0),V(0,.9,0),1500,0)),
 (6.2,6.55,lambda u,t:(V(1.2,1.9,2.6),V(0,1.2,0),lerp(1500,1900,u),.14)),
 (6.55,7.5,lambda u,t:(V(0,lerp(2.5,4.5,snap(u)),lerp(7,13,snap(u))),V(0,1,0),1400,.0)),
 (7.5,8.15,lambda u,t:(V(.2,.3,3.6),V(2,lerp(1.0,1.8,u),0),1500,-.12)),
 (8.15,9.0,lambda u,t:(V(-5.8,2.6,lerp(4.5,3.5,u)),V(-1.0,1.4,0),1300,.12)),
 (9.0,9.9,lambda u,t:(V(1,1.6,lerp(9,8,u)),m.PA(t)*V(.5,.6,.5)+V(0,1.2,0),1400,-.06)),
 (9.9,11.65,lambda u,t:(V(lerp(-3,3,u),5.5,9.5),V(0,.8,0),1400,lerp(.08,-.08,u))),
 (11.65,12.1,lambda u,t:(m.PA(t)+V(-1.7,1.5,1.2),m.PB(t)+V(0,1.1,0),lerp(1200,1700,u),.1)),
 (12.1,12.7,lambda u,t:(m.PB(t)+V(-1.8,-1.0,4.2),m.PB(t)+V(0,.9,0),1400,-.15)),
 (12.7,13.4,lambda u,t:(V(1.6,9.6,lerp(4.4,3.6,u)),V(3.7,9.9,0),1400,.16)),
 (13.4,14.0,lambda u,t:(V(5.5,3.5,12),lerp(V(4.5,7,0),V(8,2,0),ease(u)),1400,0)),
 (14.0,15.0,lambda u,t:(V(lerp(7.2,7.8,u),2.2,lerp(5,6.5,snap(u))),V(9.9,.7,0),1500,-.08)),
 (15.0,15.6,lambda u,t:(V(1.5,.5,2.6),V(-1,1.0,0),lerp(1400,1800,u),.06)),
 (15.6,16.8,lambda u,t:(V(1.2,.4,3.4),V(3.6,lerp(1.0,1.6,u),0),lerp(1400,1700,snap(u)),-.08)),
 (16.8,18.2,lambda u,t:(V(-2.5,1.0,lerp(11,13,u)),V(1.5,lerp(3,6.5,ease(u)),0),1100,.05)),
 (18.2,19.3,lambda u,t:(V(-5.2,.4,lerp(3.4,5.0,u)),V(-2.6,lerp(1.5,4.0,ease(u)),0),1100,-.1)),
 (19.3,19.9,lambda u,t:(V(0,3,17),V(.5,5.5,0),1300,0)),
 (19.9,21.2,lambda u,t:(V(lerp(-9,-10,u),3.2,lerp(5,8,ease(u))),V(.8,lerp(5,2.4,ease(u*1.2)),0),1100,.1)),
 (21.2,21.7,lambda u,t:(V(1.2,1.4,4.4),V(3,1.2,0),lerp(1500,2000,snap(u)),0)),
 (21.7,22.9,lambda u,t:(orbit(V(-2.6,1.3,0),5.4,lerp(.7,-.5,u),.7),V(-2.4,1.3,0),1500,0)),
 (22.9,23.35,lambda u,t:(V(1.9,1.6,lerp(2.8,2.3,u)),V(.4,1.35,0),1600,.08)),
 (23.35,24.2,lambda u,t:(V(1,2.0,lerp(9,10,u)),V(1,1.2,0),1400,-.05)),
 (24.2,24.45,lambda u,t:(V(3,1.6,2.4),V(1.4,1.3,0),1600,.18)),
 (24.45,25.2,lambda u,t:(V(1,.8,8),V(.5,1.3,0),1400,-.08)),
 (25.2,25.7,lambda u,t:(V(-3.4,1.1,1.8),V(-5,1.2,0),1600,.1)),
 (25.7,26.2,lambda u,t:(V(3.4,1.1,1.8),V(5,1.2,0),1600,-.1)),
 (26.2,26.9,lambda u,t:(V(0,1.3,lerp(11,9,snap(u))),V(0,1.2,0),1500,.05)),
 (26.9,27.6,lambda u,t:(orbit(V(0,1.4,0),lerp(3.2,4.5,u),lerp(-.5,.5,u),.2),V(0,1.4,0),1500,.12)),
 (27.6,29.4,lambda u,t:(V(0,lerp(3,16,ease(u)),lerp(9,20,ease(u))),V(0,.3,0),1400,0)),
 (29.4,31.0,lambda u,t:(V(lerp(.3,.3,u),1.3,lerp(10,8.8,u)),V(.3,.8,0),1500,0)),
]
def sky(c,cam,t):
    d=ease((t-16.8)/.8)*(1-ease((t-20.3)/.6))*.5+ease((t-25.2)/.8)*(1-ease((t-28)/1))*.5
    k=1-d*.6
    c.drawPaint(P(C(0,0,0),sh=skia.GradientShader.MakeRadial((960,420),1500,[C(78*k,78*k,81*k),C(40*k,40*k,43*k)],[0,1])))
    for j in range(11):
        a=j*.571+.2; r=random.Random(j+40); q=cam.pr(cam.e+V(math.cos(a),.10+.06*(j%3),math.sin(a))*300)
        if q:
            w=cam.F*r.uniform(.14,.3); p=skia.Path(); p.moveTo(q[0]-w,q[1]); p.quadTo(q[0],q[1]-w*.12,q[0]+w*1.2,q[1]-w*.01); p.quadTo(q[0],q[1]+w*.04,q[0]-w,q[1])
            c.drawPath(p,P(C(110*k,110*k,114*k,110)))
    return d
def frame(f,surf):
    tv=f/FPS; t=m.warp(tv); c=surf.getCanvas(); c.resetMatrix()
    sh_=next((x for x in SHOTS if x[0]<=tv<x[1]),SHOTS[-1]); u=clamp((tv-sh_[0])/(sh_[1]-sh_[0]))
    eye,tgt,F,roll=sh_[2](u,t)
    sh=0
    for T,p,_ in HITS:
        a=tv-T
        if 0<=a<.4: sh=max(sh,p*p*3.2*(1-a/.4)**2)
    if 9.9<tv<11.6 or 16.9<tv<19.3: sh=max(sh,6)
    if 26.9<tv<28: sh=max(sh,34*(1-(tv-26.9)/1.1))
    r=random.Random(f); cam=Cam(eye,tgt,F,roll+r.uniform(-1,1)*sh*.0006)
    c.save(); c.translate(960+r.uniform(-sh,sh),540+r.uniform(-sh,sh))
    punch=1.04
    for T,p,_ in HITS:
        a=tv-T
        if p>=3 and 0<=a<.25: punch=1.04+.09*(1-a/.25)
    c.scale(punch,punch); c.translate(-960,-540)
    dark=sky(c,cam,t); ground(c,cam,t,dark); meteor(c,cam,t)
    items=[(np.linalg.norm(rk[0]+V(0,rk[2]/2,0)-cam.e),lambda rk=rk:m.draw_rock(c,cam,rk,dark)) for rk in m.ROCKS]
    items+=[(np.linalg.norm(rk[0]+V(0,rk[2]/2,0)-cam.e),lambda rk=rk:m.draw_rock(c,cam,rk,dark)) for T,rk in PILLARS if t<T]
    items+=[(np.linalg.norm(pos+V(0,1,0)-cam.e),lambda T=T,pos=pos,h=h:spike(c,cam,T,pos,h,t)) for T,pos,h in SPIKES]
    for d,fn in sorted(items,key=lambda x:-x[0]): fn()
    frozen=21.7<=tv<23.3
    fighters=[(A,WC),(B,RC)]
    fighters.sort(key=lambda x:-np.linalg.norm(m.sample(x[0],t)[0]+V(0,1,0)-cam.e))
    if frozen:
        plain(c,cam,A,t,WC)
        img=surf.makeImageSnapshot(); pt=skia.Paint(); row=[.25,.55,.1,0,0]
        pt.setColorFilter(skia.ColorFilters.Matrix(row+row+[.3,.62,.14,0,.04]+[0,0,0,1,0]))
        c.save(); c.resetMatrix(); c.drawImage(img,0,0,skia.SamplingOptions(),pt); c.restore()
        plain(c,cam,B,t,RC)
        for T,pos in BOMBS:
            if tv>=T: m.orb(c,cam,pos,.16*snap((tv-T)*8),RC,tv)
    else:
        if 5.2<=t<7.2:
            for i,tr in enumerate(CL):
                al=min(1,(t-5.2-i*.05)*8)*(1 if t<6.6 else 1-ease((t-6.6)/.5))
                if al>0: plain(c,cam,tr,t,WC,alpha=al)
        for tr,col in fighters: who(c,cam,tr,t,col)
    # teleport streaks
    for lst,col in ((TPA,WC),(TPB,RC)):
        for T,a_,b_ in lst:
            d=tv-T
            if 0<=d<.16:
                for pos in (a_,b_):
                    ra=random.Random(int(T*100))
                    for j in range(12):
                        o=V(ra.uniform(-.35,.35),ra.uniform(.1,1.9),ra.uniform(-.3,.3)); L=ra.uniform(.4,1.3)*(1-d/.16)
                        line3(c,cam,pos+o-V(0,L/2,0),pos+o+V(0,L/2,0),.035,C(*col,255*(1-d/.16)))
    # ability effects
    if 6.55<=tv<7.0:
        g=(tv-6.55)/.45
        q=cam.pr(V(0,1,0))
        if q:
            R=cam.F*(.3+g*5.5)/q[2]; c.drawCircle(q[0],q[1],R,P(C(*RC,170*(1-g)),blur=R*.12,add=True)); c.drawCircle(q[0],q[1],R,P(C(255,220,220,255*(1-g)),stroke=max(2,R*.06),add=True))
    for n,(T,x,z) in enumerate(BOLTS):
        d=tv-T
        if 0<=d<.22:
            bolt(c,cam,V(x+2,22,z),V(x,0,z),n*7+f,RC,.14); m.orb(c,cam,V(x,.2,z),.5*(1-d/.22)+.05,RC,tv)
    if 9.6<=t<11.7:
        hb=m.skeleton(B,t)
        for j,k in enumerate(('lh','rh','head')): bolt(c,cam,hb[k],hb[k]+V(random.Random(f+j).uniform(-1,1),random.Random(f+j+9).uniform(-.5,1.5),0),f*3+j,RC,.025,.18)
    if 11.4<=t<12.1: m.orb(c,cam,m.skeleton(A,t)['rh'],.1+.18*ease((t-11.4)/.7),CY,tv)
    sword(c,cam,t)
    if 16.9<=t<19.3:
        hh=(m.skeleton(B,t)['lh']+m.skeleton(B,t)['rh'])/2; bolt(c,cam,hh,meteor_pos(t),f,RC,.05,.35)
    if 23.3<=tv<24.0:
        for i,(T,pos) in enumerate(BOMBS):
            d=tv-23.3-i*.03
            if 0<=d<.6: m.orb(c,cam,pos,(.2+d*2.6)*(1-ease((d-.25)/.35))+.02,RC,tv)
    if 26.4<=tv<27.15:
        g=snap((tv-26.4)/.18); w=.5+.5*ease((tv-26.4)/.5)
        for tr,cols,sgn in ((A,YB,1),(B,RB,-1)):
            h=m.skeleton(tr,t)['rh']; band(c,cam,h,h+(V(0,1.45,0)-h)*g,.08,w,cols,tv); flatorb(c,cam,h,.2,CY if sgn>0 else RC,tv)
        if g>.9: flatorb(c,cam,V(0,1.45,0),.55+.2*math.sin(tv*50),CY,tv)
    if 25.6<=t<26.4:
        g=ease((t-25.6)/.8); fade=1
        for tr,col in ((A,CY),(B,RC)):
            h=m.skeleton(tr,t)['rh']; m.orb(c,cam,h,(.08+.3*g)*fade+.01,col,tv)
            for j in range(3): bolt(c,cam,h,h+V(random.Random(f*3+j).uniform(-1.4,1.4),random.Random(f*5+j).uniform(-1.3,1.6),random.Random(f*7+j).uniform(-1,1)),f+j*11+col[0],col,.025,.2)
    if 26.9<=tv<28.2:
        d=tv-26.9
        m.orb(c,cam,V(0,1.45,0),(.5+d*5)*(1-ease((d-.5)/.8))+.02,(200,160,255),tv)
        for j in range(9):
            a=j/9*6.283; bolt(c,cam,V(0,1.4,0),V(math.cos(a)*9*snap(d*3),max(0,4*math.sin(a*2.3)),math.sin(a)*9*snap(d*3)),f//2+j,CY if j%2 else RC,.06*(1-d/1.3),.5)
    # impacts
    for n,(T,p,pos) in enumerate(HITS):
        a=t-T
        if a<0 or a>1.3: continue
        q=cam.pr(pos)
        if q and a<.18:
            R=cam.F*(.1+p*.07)/q[2]*(1+a*6); al=235*(1-a/.18); path=skia.Path()
            for j in range(24):
                an=j/24*6.283; rr=R*(1.6 if j%2==0 else .3)*random.Random(n*99+j).uniform(.6,1.3); pt_=(q[0]+math.cos(an)*rr,q[1]+math.sin(an)*rr)
                path.moveTo(*pt_) if j==0 else path.lineTo(*pt_)
            path.close(); c.drawPath(path,P(C(255,245,220,al),add=True)); c.drawCircle(q[0],q[1],R*(1+a*11),P(C(255,255,255,al*.45),stroke=max(2,R*.08),add=True))
        for j in range(p*13):
            ra=random.Random(n*1000+j); d=V(ra.uniform(-1,1),ra.uniform(-.2,1),ra.uniform(-1,1)); spd=ra.uniform(3,6+p*2.5)
            x=pos+d*spd*a+V(0,-6*a*a,0)
            if x[1]<0: x[1]=0
            u_=cam.pr(x)
            if not u_: continue
            if p>=3 and j%3==0:
                sz=cam.F*ra.uniform(.03,.11)/u_[2]; c.save(); c.translate(u_[0],u_[1]); c.rotate(a*500*ra.uniform(-1,1)); c.drawRect(skia.Rect.MakeXYWH(-sz,-sz*.7,sz*2,sz*1.4),P(C(36,20,34,255*(1-a/1.3)))); c.restore()
            elif a<.45:
                v_=cam.pr(x-d*spd*.04)
                if v_: c.drawLine(u_[0],u_[1],v_[0],v_[1],P(C(255,210,130,255*(1-a/.45)),stroke=max(1.5,cam.F*.018/u_[2]),add=True))
        if pos[1]<.3:
            for j in range(22):
                ra=random.Random(n*77+j); an=ra.uniform(0,6.28); d=ra.uniform(.3,1.6)+a*p*1.2
                u_=cam.pr(V(pos[0]+math.cos(an)*d,ra.uniform(.1,.7)+a*ra.uniform(.2,1.2),pos[2]+math.sin(an)*d))
                if u_ and u_[2]>1: c.drawCircle(u_[0],u_[1],min(230,cam.F*(.2+a*.4)/u_[2]),P(C(170,120,120,110*(1-a/1.3)),blur=22))
    c.restore()
    fast=any(a<=tv<b for a,b in ((1.75,2.45),(3.45,5.2),(5.6,6.55),(8.15,9.9),(9.9,11.6),(11.65,12.7),(13.4,14.0),(19.9,20.2),(24.2,25.2),(26.2,27.3)))
    if fast:
        ra=random.Random(int(tv*30))
        for j in range(75):
            an=ra.uniform(0,6.283); r0=ra.uniform(600,920); path=skia.Path(); w=ra.uniform(.003,.01)
            path.moveTo(960+math.cos(an)*r0*1.25,540+math.sin(an)*r0*.8); path.lineTo(960+math.cos(an-w)*1600,540+math.sin(an-w)*1600); path.lineTo(960+math.cos(an+w)*1600,540+math.sin(an+w)*1600); path.close()
            c.drawPath(path,P(C(255,255,255,ra.uniform(50,130))))
    for T,p,pos in HITS:
        a=tv-T
        if p>=3 and 0<=a<(.14 if p>=4 else .07):
            inv=a>=.07
            bg,fg=((0,0,0),(255,255,255)) if inv else ((255,255,255),(0,0,0))
            c.drawPaint(P(C(*bg)))
            q=cam.pr(pos); cx,cy=(q[0],q[1]) if q else (960,540); cx=min(1700,max(220,cx)); cy=min(900,max(180,cy))
            ra=random.Random(f)
            for j in range(70):
                an=ra.uniform(0,6.283); r0=ra.uniform(130,520); w=ra.uniform(.006,.03)
                path=skia.Path(); path.moveTo(cx+math.cos(an)*r0,cy+math.sin(an)*r0); path.lineTo(cx+math.cos(an-w)*2300,cy+math.sin(an-w)*2300); path.lineTo(cx+math.cos(an+w)*2300,cy+math.sin(an+w)*2300); path.close()
                c.drawPath(path,P(C(*fg)))
            for tr in (A,B): plain(c,cam,tr,t,fg)
    fl=0
    for T,d_,v in ((6.62,.2,.6),(12.2,.2,.5),(20.2,.35,.85),(21.7,.25,.9),(23.4,.35,.8),(27.0,.9,1)):
        if T<=tv<T+d_: fl=max(fl,v*(1-(tv-T)/d_))
    if fl: c.drawPaint(P(C(255,255,255,255*fl)))
    c.drawPaint(P(C(0,0,0),sh=skia.GradientShader.MakeRadial((960,540),1200,[C(0,0,0,0),C(0,0,0,0),C(0,0,0,100)],[0,.55,1])))
    bar=0
    c.drawRect(skia.Rect.MakeWH(W,bar),P(C(0,0,0))); c.drawRect(skia.Rect.MakeXYWH(0,H-bar,W,bar),P(C(0,0,0)))
    fade=max(1-tv/.3,(tv-30.3)/.7)
    if fade>0: c.drawPaint(P(C(0,0,0,255*min(1,fade))))
    return surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)
def audio():
    R=44100; n=int(DUR*R); mus=np.zeros(n+R*3); fx=np.zeros(n+R*3); rng=np.random.default_rng(5)
    T=lambda d: np.arange(int(d*R))/R
    def add(b,at,x):
        i=max(0,int(at*R)); x=x[:len(b)-i]; b[i:i+len(x)]+=x
    def lp(x,k): return np.convolve(x,np.ones(k)/k,'same')
    noise=lambda e: rng.uniform(-1,1,len(e))
    def kick(g): e=T(.3); return g*np.exp(-11*e)*np.sin(2*np.pi*(46*e+4*(1-np.exp(-28*e))))
    def snare(g): e=T(.18); return g*np.exp(-20*e)*(noise(e)+.5*np.sin(2*np.pi*200*e))
    def tone(f,d,g,dec): e=T(d); return g*np.exp(-dec*e)*np.minimum(1,e/.008)*(2*((f*e)%1)-1)
    beat=60/174
    def drive(a,b,g):
        k=0
        for x in np.arange(a,b,beat/4):
            if k%8 in (0,5): add(mus,x,kick(.45*g))
            if k%8==4: add(mus,x,snare(.22*g))
            add(mus,x,(.045 if k%2==0 else .025)*g*np.exp(-90*T(.06))*noise(T(.06)))
            root=(82.4,82.4,98,73.4)[int((x-a)/(beat*4))%4]
            if k%2==0: add(mus,x,lp(tone(root,beat/2,.13*g,7),16))
            add(mus,x,lp(tone(root*(4,6,8,6,5,8,6,3)[k%8],.14,.035*g,14),7))
            k+=1
    drive(1.75,6.55,1); drive(7.5,16.0,1.05); drive(19.3,21.6,1.1); drive(23.35,26.2,1.15)
    for x in np.arange(16.0,19.3,beat/2): add(mus,x,kick(.2+.2*(x-16)/3.3)); add(mus,x,snare(.02+.1*(x-16)/3.3))
    def whoosh(at,d,g):
        e=T(d); add(fx,at,g*lp(noise(e),8)*np.sin(np.pi*e/d)**2*2)
    def boom(at,g,d=1.3):
        e=T(d); add(fx,at,g*np.exp(-3.4*e)*(np.sin(2*np.pi*(34*e+2.6*(1-np.exp(-14*e))))+2.2*lp(noise(e),55)))
    for t_,p,_ in HITS:
        e=T(.16); add(fx,t_,(.22+p*.08)*np.exp(-30*e)*(noise(e)*np.exp(-20*e)+np.sin(2*np.pi*(95*e+3*(1-np.exp(-40*e))))*1.6))
        if p>=3: boom(t_,.2+.06*p)
        elif p==2: boom(t_,.14,.5)
        whoosh(t_-.14,.16,.2)
    for T_,_,_ in TPA+TPB:
        e=T(.14); add(fx,T_,.16*np.exp(-14*e)*np.sin(2*np.pi*(1500*e-4200*e*e))); whoosh(T_,.12,.2)
    for x,_,_ in BOLTS:
        e=T(.5); add(fx,x,.3*np.exp(-9*e)*(noise(e)+lp(noise(e),30)*3))
    def riser(at,d,g):
        e=T(d); f=80+420*(e/d)**2; ph=np.cumsum(f)/R
        add(fx,at,g*np.minimum(1,e/.2)*np.minimum(1,(d-e)/.1)*(np.sin(2*np.pi*ph)*.6+np.sin(2*np.pi*ph*1.51)*.3+lp(noise(e),5)*(.3+.7*e/d))*(1+.4*np.sin(2*np.pi*22*e)))
    riser(.2,1.55,.12); riser(5.2,.45,.12); riser(16.8,2.6,.2); riser(18.3,.9,.15); riser(25.3,1.6,.24)
    for x,d in ((.0,.7),(8.15,.8),(13.45,.55),(19.9,.35),(26.3,.6),(29.9,.4)): whoosh(x,d,.45)
    for i in range(10): add(fx,8.2+i*.07,kick(.3))
    e=T(.9); add(fx,21.7,.3*np.exp(-3*e)*np.sin(2*np.pi*(600*e-300*e*e)))
    for x in np.arange(21.9,23.2,.34): add(fx,x,.22*np.exp(-60*T(.08))*np.sin(2*np.pi*1900*T(.08)))
    for i in range(5): boom(23.35+i*.05,.2,.8)
    boom(27.0,.8,2.8); boom(30.1,.25,.8)
    e=T(3.4); add(fx,27.6,.6*lp(noise(e),90)*np.minimum(1,(3.4-e)/.8))
    a=np.tanh((mus*.95+fx)*1.1)[:n]*.92; a[-int(.7*R):]*=np.linspace(1,0,int(.7*R))
    with wave.open('a3.wav','wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(R); w.writeframes((a*32000).astype(np.int16).tobytes())
if __name__=="__main__":
    surf=skia.Surface(W,H); N=int(DUR*FPS); md=sys.argv[1]
    if md=="audio": audio()
    elif md=="preview":
        from PIL import Image
        ts=[float(x) for x in sys.argv[2].split(',')] if len(sys.argv)>2 else [.5,1.6,2.1,2.6,2.85,3.3,3.9,4.6,5.9,6.3,6.8,8.0,8.8,9.4,10.05,10.9,11.9,12.4,13.0,13.6,14.5,16.4,17.8,18.9,19.6,20.05,20.35,20.8,22.0,22.8,23.45,24.6,26.0,26.8,27.3,30.2]
        S=Image.new("RGB",(2400,1350))
        for i,t in enumerate(ts): S.paste(Image.fromarray(frame(int(t*FPS),surf),"RGBA").convert("RGB").resize((400,225)),((i%6)*400,(i//6)*225))
        S.save('p3.png')
    else:
        k=int(md); a,b=k*N//8,(k+1)*N//8
        pr=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgba","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","veryfast","-crf","19","-threads","1","-pix_fmt","yuv420p",f"r{k}.mp4"],stdin=subprocess.PIPE)
        for f in range(a,b): pr.stdin.write(frame(f,surf).tobytes())
        pr.stdin.close(); pr.wait()
