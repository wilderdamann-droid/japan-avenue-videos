"""3D anime-style engine for Japan Avenue Shorts. Scenes live in story3d.py; do not edit this per video."""
import math,os,subprocess,wave,ctypes,numpy as np,cv2,skia
HERE=os.path.dirname(os.path.abspath(__file__))
W,H,FPS,R=1080,1920,30,24000
RW,RH=1620,2880            # render size, scaled down for smooth edges
def _lib():
    so="/tmp/raster3d.so"; src=os.path.join(HERE,"raster.c")
    subprocess.check_call(["gcc","-O3","-march=native","-ffast-math","-shared","-fPIC",src,"-o",so,"-lm"])
    return ctypes.CDLL(so)
LIB=_lib()
def norm(v): return v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-9)
def ease(k): k=max(0,min(1,k)); return k*k*(3-2*k)
def back(k): k=max(0,min(1,k))-1; return 1+2.7*k**3+1.7*k*k
def lerp(a,b,k): return a+(b-a)*k
def rot(rx=0,ry=0,rz=0):
    cx,sx,cy,sy,cz,sz=math.cos(rx),math.sin(rx),math.cos(ry),math.sin(ry),math.cos(rz),math.sin(rz)
    X=np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]]);Y=np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]]);Z=np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]])
    return Y@X@Z
# ---------- meshes: (triangles[n,3,3], normals[n,3,3]) ----------
def _grid(P,N):
    a,b,c,d=P[:-1,:-1],P[1:,:-1],P[1:,1:],P[:-1,1:]; na,nb,nc,nd=N[:-1,:-1],N[1:,:-1],N[1:,1:],N[:-1,1:]
    T=np.concatenate([np.stack([a,b,c],-2).reshape(-1,3,3),np.stack([a,c,d],-2).reshape(-1,3,3)])
    Nn=np.concatenate([np.stack([na,nb,nc],-2).reshape(-1,3,3),np.stack([na,nc,nd],-2).reshape(-1,3,3)])
    return T,Nn
_cache={}
def sphere(nu=28,nv=20):
    k=("s",nu,nv)
    if k not in _cache:
        th=np.linspace(0,math.pi,nv+1); ph=np.linspace(0,2*math.pi,nu+1); T,P_=np.meshgrid(th,ph,indexing="ij")
        p=np.stack([np.sin(T)*np.sin(P_),np.cos(T),np.sin(T)*np.cos(P_)],-1); _cache[k]=_grid(p,p)
    return _cache[k]
def tube(p0,p1,r0,r1,n=16):
    """rounded, tapered limb from p0 to p1"""
    p0=np.array(p0,float);p1=np.array(p1,float); d=norm(p1-p0)
    a=norm(np.cross(d,[0,0,1] if abs(d[2])<.9 else [1,0,0])); b=np.cross(d,a)
    ph=np.linspace(0,2*math.pi,n+1); ring=np.outer(np.cos(ph),a)+np.outer(np.sin(ph),b)
    P_=np.stack([p0+ring*r0,p1+ring*r1]); N=np.stack([ring,ring])
    parts=[_grid(P_,N)]
    for c,r in ((p0,r0),(p1,r1)):
        T,Nn=sphere(16,10); parts.append((T*r+c,Nn))
    return np.concatenate([q[0] for q in parts]),np.concatenate([q[1] for q in parts])
def cone(base,tip,r,n=9):
    base=np.array(base,float);tip=np.array(tip,float); d=norm(tip-base)
    a=norm(np.cross(d,[0,0,1] if abs(d[2])<.9 else [1,0,0])); b=np.cross(d,a)
    ph=np.linspace(0,2*math.pi,n+1); ring=np.outer(np.cos(ph),a)+np.outer(np.sin(ph),b)
    P_=np.stack([base+ring*r,np.repeat(tip[None],n+1,0)]); return _grid(P_,np.stack([ring,ring]))
class Scene:
    tint=(1,1,1)              # colour of the light, e.g. (.5,.55,.85) for night. Unlit things glow.
    def __init__(s): s.T=[];s.N=[];s.C=[];s.M=[];s.UV=[];s.nid=1
    def new_id(s): s.nid+=1; return s.nid
    def add(s,mesh,col,pos=(0,0,0),scale=(1,1,1),R_=None,id=None,unlit=False,tex=-1,uv=None):
        T,N=mesh; sc=np.array(scale,float) if np.ndim(scale) else np.array([scale]*3,float)
        T=T*sc; N=norm(N/sc)
        if R_ is not None: T=T@R_.T; N=N@R_.T
        T=T+np.array(pos,float)
        if id is None: id=s.new_id()
        n=len(T); s.T.append(T);s.N.append(N)
        s.C.append(np.tile((np.array(col)*(1 if unlit else np.array(s.tint))).clip(0,255).astype(np.uint8),(n,1))); s.M.append(np.tile(np.array([id,int(unlit),tex],np.int32),(n,1)))
        s.UV.append(uv if uv is not None else np.zeros((n,3,2)))
    def box(s,c,size,col,ry=0,id=None,unlit=False):
        hx,hy,hz=np.array(size,float)/2; faces=[]
        for ax,sg in ((0,1),(0,-1),(1,1),(1,-1),(2,1),(2,-1)):
            u,v=[i for i in range(3) if i!=ax]; h=(hx,hy,hz); nrm=np.zeros(3);nrm[ax]=sg
            n=max(1,int(h[u]*2/1.5)+1); m=max(1,int(h[v]*2/1.5)+1)   # subdivided so near-plane culling is safe
            U,V=np.meshgrid(np.linspace(-h[u],h[u],n+1),np.linspace(-h[v],h[v],m+1),indexing="ij")
            p=np.zeros(U.shape+(3,)); p[...,u]=U;p[...,v]=V;p[...,ax]=sg*h[ax]
            faces.append(_grid(p,np.broadcast_to(nrm,p.shape).copy()))
        s.add((np.concatenate([f[0] for f in faces]),np.concatenate([f[1] for f in faces])),col,c,(1,1,1),rot(0,ry,0),id=id,unlit=unlit)
    def ball(s,c,r,col,**k): s.add(sphere(),col,c,r,**k)
    def render(s,cam,target,fov,sky,tex):
        T=np.concatenate(s.T);N=np.concatenate(s.N);C=np.concatenate(s.C);M=np.concatenate(s.M);UV=np.concatenate(s.UV)
        cam=np.array(cam,float); f=norm(np.array(target,float)-cam); r=norm(np.cross(f,[0,1,0])); u=np.cross(r,f)
        V=np.stack([r,u,-f])                       # view rotation, camera looks down -z
        P_=(T-cam)@V.T; Nv=N@V.T
        keep=(P_[...,2]<-0.3).all(1); P_,Nv,C,M,UV=P_[keep],Nv[keep],C[keep],M[keep],UV[keep]
        iz=1/(-P_[...,2]); foc=RH/2/math.tan(math.radians(fov)/2)
        sx=RW/2+P_[...,0]*iz*foc; sy=RH/2-P_[...,1]*iz*foc
        vis=(sx.max(1)>0)&(sx.min(1)<RW)&(sy.max(1)>0)&(sy.min(1)<RH)
        # lighting in world space so shading is stable while the camera moves
        Nw=Nv@V
        vert=np.concatenate([sx[...,None],sy[...,None],iz[...,None],Nw,UV],-1)[vis].astype(np.float32)
        C=np.ascontiguousarray(C[vis]);M=np.ascontiguousarray(M[vis])
        g=np.linspace(0,1,RH)[:,None,None]; img=(np.array(sky[0])*(1-g)+np.array(sky[1])*g).astype(np.uint8)
        img=np.ascontiguousarray(np.broadcast_to(img,(RH,RW,3))).copy()
        zb=np.zeros((RH,RW),np.float32); ids=np.zeros((RH,RW),np.uint16)
        ptr=lambda a:a.ctypes.data_as(ctypes.c_void_p)
        vert=np.ascontiguousarray(vert)
        LIB.raster(ptr(vert),ptr(C),ptr(M),len(vert),ptr(tex),ptr(img),ptr(zb),ptr(ids),RW,RH)
        LIB.outline(ptr(img),ptr(zb),ptr(ids),RW,RH,4)
        return cv2.resize(img,(W,H),interpolation=cv2.INTER_AREA)
# ---------- anime faces ----------
def C_(r,g,b,a=255): return skia.Color(int(r),int(g),int(b),int(a))
def _P(col,stroke=0,sh=None):
    p=skia.Paint(AntiAlias=True,Color=col)
    if stroke: p.setStyle(skia.Paint.kStroke_Style);p.setStrokeWidth(stroke);p.setStrokeCap(skia.Paint.kRound_Cap)
    if sh: p.setShader(sh)
    return p
def face_tex(face,eye,brow,talk=False):
    surf=skia.Surface(512,512);c=surf.getCanvas();c.clear(C_(0,0,0,0)); INK=C_(40,24,40)
    for d in (-1,1):
        x=256+d*92; y=270; h=118 if face=="wow" else 108
        if face=="happy":
            c.drawArc(skia.Rect.MakeXYWH(x-48,y-26,96,70),200,140,False,_P(INK,15))
        else:
            o=skia.Rect.MakeXYWH(x-50,y-h/2,100,h); c.drawOval(o,_P(C_(255,255,255)))
            c.save();c.clipRect(o)
            ir=26 if face=="wow" else 40
            c.drawOval(skia.Rect.MakeXYWH(x-ir,y-ir*1.25+6,ir*2,ir*2.5),_P(C_(*eye),sh=skia.GradientShader.MakeLinear([(0,y-45),(0,y+55)],[C_(*[v//3 for v in eye]),C_(*eye)])))
            c.drawOval(skia.Rect.MakeXYWH(x-ir*.45,y-ir*.6+6,ir*.9,ir*1.2),_P(INK))
            c.drawCircle(x-15,y-22,15,_P(C_(255,255,255))); c.drawCircle(x+17,y+30,7,_P(C_(255,255,255)))
            if face=="smug": c.drawRect(skia.Rect.MakeXYWH(x-60,y-70,120,62),_P(C_(0,0,0,0)))
            c.restore()
            top=y-h/2+(40 if face=="smug" else 0)
            if face=="smug":
                c.drawRect(skia.Rect.MakeXYWH(x-52,y-h/2-4,104,44),_P(C_(236,186,150)))
                c.drawLine(x-52,top,x+52,top,_P(INK,16))
            else: c.drawArc(skia.Rect.MakeXYWH(x-52,y-h/2,104,h),200,140,False,_P(INK,17))
            c.drawLine(x+d*44,top+(6 if face=="smug" else 22),x+d*62,top+(-4 if face=="smug" else 8),_P(INK,11))
        by=y-h/2-34
        dy={"mad":(-18,20),"sad":(18,-12),"sweat":(16,-10),"wow":(-22,-22),"smug":(14,6)}.get(face,(0,-4))
        c.drawLine(x+d*46,by+dy[0],x-d*40,by+dy[1],_P(C_(*brow),15))
        if face in("happy","sweat","wow","sad"):
            for j in range(3): c.drawLine(x-28+j*24,y+80,x-40+j*24,y+100,_P(C_(240,110,120,170),7))
    my=396
    if face=="wow": c.drawOval(skia.Rect.MakeXYWH(232,my-22,48,66 if talk else 56),_P(C_(120,35,55)))
    elif talk or face=="happy":
        p=skia.Path();p.moveTo(222,my-6);p.lineTo(290,my-6);p.quadTo(256,my+(58 if face=="happy" else 40),222,my-6);p.close();c.drawPath(p,_P(C_(120,35,55)))
    elif face in("sweat","sad","mad"): c.drawArc(skia.Rect.MakeXYWH(228,my,56,34),200,140,False,_P(INK,9))
    elif face=="smug": c.drawArc(skia.Rect.MakeXYWH(236,my-30,60,44),20,100,False,_P(INK,9))
    else: c.drawArc(skia.Rect.MakeXYWH(230,my-30,52,40),30,120,False,_P(INK,9))
    return surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType,alphaType=skia.kUnpremul_AlphaType).copy()
FACES=("ok","wow","sweat","sad","mad","smug","happy")
# ---------- characters ----------
SKIN=(253,212,184)
KEN=dict(skin=SKIN,hair=(52,36,92),shirt=(255,132,40),pants=(52,62,104),eye=(70,120,230),style="spike")
BOSS=dict(skin=(240,192,158),hair=(128,130,148),shirt=(32,110,120),pants=(30,50,66),eye=(110,80,60),style="bald",tie=(245,196,40))
def coworker(shirt,hair,eye=(60,150,90),style="bob"): return dict(skin=SKIN,hair=hair,shirt=shirt,pants=(60,60,82),eye=eye,style=style)
class Cast:
    """call draw() for each character in a scene; face textures are built on demand."""
    def __init__(s): s.tex=[];s.key={}
    def _t(s,face,eye,brow,talk):
        k=(face,eye,brow,talk)
        if k not in s.key: s.key[k]=len(s.tex); s.tex.append(face_tex(face,eye,brow,talk))
        return s.key[k]
    def atlas(s): return np.ascontiguousarray(np.stack(s.tex)) if s.tex else np.zeros((1,512,512,4),np.uint8)
    def draw(s,sc,ch,pos,t=0,face="ok",ry=0,arms="down",talk=False,tilt=0,size=1.0,tall=1.32):
        """pos = feet on the floor. arms: down, up, hold, cross, point, wave. ry turns the body, tilt leans the head."""
        M=rot(0,ry,0); o=np.array(pos,float); S=size; bob=math.sin(t*3+pos[0])*.015
        P3=lambda p: o+M@(np.array(p,float)*S)
        def put(mesh,col,**k):
            T,N=mesh; sc.add((T*[S,S*tall,S]@M.T+o,N@M.T),col,**k)
        sc.add(sphere(20,6),(95,80,100),pos=(o[0],o[1]+.006,o[2]),scale=(.55*S,.004,.38*S),id=0,unlit=True)   # contact shadow
        legs=sc.new_id()
        for d in (-1,1):
            put(tube((d*.17,.82,0),(d*.19,.14,0),.14,.11),ch["pants"],id=legs)
            sc.add(sphere(),(44,38,54),pos=P3((d*.19,.09,.07)),scale=np.array((.14,.10,.23))*S,R_=M)
        body=sc.new_id()
        put(tube((0,.92+bob,0),(0,1.40+bob,0),.27,.33),ch["shirt"],id=body)
        put(tube((0,1.64+bob,0),(0,1.82+bob,0),.11,.11),ch["skin"])
        for d in (-1,1): put(cone((d*.13,1.70+bob,.20),(d*.02,1.46+bob,.34),.09),(250,248,255))
        if ch.get("tie"): put(cone((0,1.66+bob,.29),(0,1.05+bob,.36),.075),ch["tie"])
        wv=math.sin(t*10)*.14
        for d in (-1,1):
            sh=(d*.40,1.52+bob,0)
            el,ha={"down":((d*.55,1.18,.02),(d*.58,.88,.08)),"up":((d*.72,1.75,.05),(d*.68,2.15,.12)),
                   "hold":((d*.52,1.14,.14),(d*.24,1.14,.52)),"cross":((d*.47,1.14,.22),(-d*.14,1.27+d*.05,.45)),
                   "point":((d*.55,1.2,.05),(d*.6,.9,.08)) if d<0 else ((.60,1.42,.30),(.62,1.55,.78)),
                   "wave":((d*.55,1.18,.02),(d*.58,.88,.08)) if d<0 else ((.74,1.50,.10),(.80+wv,1.98,.16))}[arms]
            aid=sc.new_id()
            put(tube(sh,el,.125,.10),ch["shirt"],id=aid); put(tube(el,ha,.09,.072),ch["skin"],id=aid)
            put((sphere()[0]*.105+np.array(ha),sphere()[1]),ch["skin"])
        # head
        hc=P3((0,(1.76+bob)*tall+.40,0)); hr=.44*S; Hm=M@rot(0,0,tilt+math.sin(t*1.7+pos[0])*.025)
        T,N=sphere(44,32); shp=T.copy()
        low=np.clip(-shp[...,1],0,1); shp[...,0]*=1-.30*low**2; shp[...,2]*=1-.14*low**2   # pointed anime chin
        u=shp[...,0]*.5/.86+.5; v=.5-(shp[...,1]+.02)*.5/.86
        uv=np.stack([u,v],-1); uv[~(T[...,2]>.25).all(1)]=-1
        tex=s._t(face,tuple(ch["eye"]),tuple(int(x*.6) for x in ch["hair"]),talk)
        sc.add((shp,N),ch["skin"],pos=hc,scale=hr,R_=Hm,tex=tex,uv=uv)
        hp=lambda p: hc+Hm@(np.array(p,float)*hr)
        hid=sc.new_id(); hair=ch["hair"]
        def spike(a,b,r): sc.add(cone(hp(a),hp(b),r*hr),hair,id=hid)
        def cap(top,scale,off):
            T2,N2=sphere(36,24); m=(T2.mean(1)[:,1]>top)|(T2.mean(1)[:,2]<-.25)
            sc.add((T2[m],N2[m]),hair,pos=hp(off),scale=np.array(scale)*hr,R_=Hm,id=hid)
        for d in (-1,1):
            sc.add(sphere(),ch["skin"],pos=hp((d*.99,-.08,0)),scale=np.array((.12,.2,.12))*hr,R_=Hm)
        if ch["style"]=="spike":
            cap(.55,(1.09,1.08,1.09),(0,.03,-.03))
            for a,b,r in [((-.55,.7,.55),(-.95,.28,.95),.3),((-.2,.85,.65),(-.28,.30,1.15),.3),((.2,.85,.65),(.12,.40,1.18),.28),((.55,.7,.55),(.90,.30,.95),.3),
                          ((0,.9,0),(.12,1.75,.15),.42),((-.5,.8,0),(-1.15,1.45,0),.4),((.5,.8,0),(1.15,1.40,0),.4),((-.8,.3,-.2),(-1.55,.55,-.3),.35),((.8,.3,-.2),(1.55,.5,-.3),.35),
                          ((0,.5,-.85),(0,.9,-1.6),.45),((-.5,0,-.8),(-1.0,-.3,-1.3),.35),((.5,0,-.8),(1.0,-.3,-1.3),.35)]: spike(a,b,r)
        elif ch["style"]=="bob":
            cap(.55,(1.14,1.12,1.14),(0,.03,-.04))
            for x in (-.6,-.2,.2,.6): spike((x,.78,.66),(x*1.15+.08,.34,1.08),.27)
            for d in (-1,1): sc.add(tube(hp((d*.95,.3,.05)),hp((d*.98,-.75,.05)),.27*hr,.2*hr),hair,id=hid)
        else:
            for d in (-1,1):
                sc.add(sphere(),hair,pos=hp((d*.88,.05,-.22)),scale=np.array((.28,.42,.55))*hr,R_=Hm,id=hid)
                sc.add(tube(hp((0,-.46,.93)),hp((d*.34,-.54,.84)),.08*hr,.025*hr),hair,id=hid)
            sc.add(sphere(),hair,pos=hp((0,-.1,-.6)),scale=np.array((.9,.45,.55))*hr,R_=Hm,id=hid)
        if face in("sweat","wow"):
            d=(.92,.35+.06*math.sin(t*5),.62)
            sc.add(cone(hp((d[0],d[1],d[2])),hp((d[0],d[1]+.32,d[2])),.11*hr),(150,215,255),id=hid+500,unlit=True)
            sc.ball(hp(d),.11*hr,(150,215,255),id=hid+500,unlit=True)
# ---------- 2D overlays ----------
TF=skia.Typeface('DejaVu Sans',skia.FontStyle.Bold())
def text(c,s,x,y,size,col=C_(255,255,255),out=None):
    f=skia.Font(TF,size);w=f.measureText(s);out=size*.16 if out is None else out
    if out:
        p=_P(C_(24,14,34),out); p.setStrokeJoin(skia.Paint.kRound_Join); c.drawString(s,x-w/2,y,f,p)
    c.drawString(s,x-w/2,y,f,_P(col))
def rr(c,x,y,w,h,r,col,stroke=0): c.drawRoundRect(skia.Rect.MakeXYWH(x,y,w,h),r,r,_P(col,stroke))
def banner(c,s,y,col=C_(255,255,255),tc=C_(30,20,50),size=62):
    f=skia.Font(TF,size);w=f.measureText(s)+90; size*=min(1,980/w); w=min(w,980)
    rr(c,540-w/2,y-size,w,size*1.6,32,col); text(c,s,540,y+size*.32,size,tc,out=0)
def stamp(c,s,y,k,col=C_(230,35,60),size=110,rot_=-6):
    if k<=0: return
    z=1+1.6*(1-back(min(1,k*4)));f=skia.Font(TF,size);w=f.measureText(s)+80
    c.save();c.translate(540,y);c.rotate(rot_);c.scale(z,z);rr(c,-w/2,-size*.85,w,size*1.3,26,col);rr(c,-w/2+12,-size*.85+12,w-24,size*1.3-24,18,C_(255,255,255),7);text(c,s,0,size*.18,size,out=0);c.restore()
def caption(c,line,tt,vd):
    groups=[];g=[]
    for wd in line.split():
        g.append(wd)
        if len(g)==3 or len(" ".join(g))>13 or wd[-1] in ".?!,": groups.append(g);g=[]
    if g: groups.append(g)
    wt=lambda w:len(w)+(5 if w[-1] in ".?!" else 2 if w[-1]=="," else 1)
    k=tt/vd*sum(wt(w) for q in groups for w in q);acc=0
    for g in groups:
        L=sum(map(wt,g))
        if k<acc+L or g is groups[-1]:
            f=skia.Font(TF,84);sp=f.measureText(" ");ws=[f.measureText(w.upper()) for w in g];full=sum(ws)+sp*(len(g)-1)
            z=min(1,940/full)*(.85+.15*back((k-acc)/L*5));c.save();c.translate(540,1600);c.scale(z,z);x=-full/2;a=acc
            for w,wd in zip(g,ws):
                text(c,w.upper(),x+wd/2,0,84,C_(255,222,40) if a<=k<a+wt(w) else C_(255,255,255),out=18);x+=wd+sp;a+=wt(w)
            c.restore();return
        acc+=L
# ---------- sound ----------
def audio(lines,sid,say,mood='mystery'):
    import sherpa_onnx
    K="/tmp/models/kokoro-en-v0_19/"
    tts=sherpa_onnx.OfflineTts(sherpa_onnx.OfflineTtsConfig(model=sherpa_onnx.OfflineTtsModelConfig(kokoro=sherpa_onnx.OfflineTtsKokoroModelConfig(model=K+"model.onnx",voices=K+"voices.bin",tokens=K+"tokens.txt",data_dir=K+"espeak-ng-data"),num_threads=2)))
    vo=[]
    for l in lines:
        for a,b in say.items(): l=l.replace(a,b)
        x=np.array(tts.generate(l,sid=sid,speed=1.12).samples,np.float32);nz=np.where(np.abs(x)>.01)[0];x=x[max(0,nz[0]-100):nz[-1]+900];vo.append(x*.85/np.abs(x).max())
    dur=[round((len(v)/R+.22)*FPS)/FPS for v in vo];dur[-1]+=.7;st=np.cumsum([0]+dur);n=int(st[-1]*R)
    mus=np.zeros(n+R*2,np.float32);voice=np.zeros_like(mus);fx=np.zeros_like(mus);rng=np.random.default_rng(4)
    def add(b,at,x): i=int(at*R);x=x[:len(b)-i];b[i:i+len(x)]+=x.astype(np.float32)
    T=lambda d:np.arange(int(d*R))/R
    beat=60/(84 if mood=='mystery' else 112);k=0
    for b in np.arange(0,st[-1],beat/2):
        e=T(.3)
        if k%4==0: add(mus,b,.22*np.exp(-14*e)*np.sin(2*np.pi*(50*e+3*(1-np.exp(-30*e)))))
        if k%4==2: add(mus,b,.06*np.exp(-22*e)*rng.uniform(-1,1,len(e)))
        add(mus,b,.015*np.exp(-60*e)*rng.uniform(-1,1,len(e)))
        f=(220,261.6,293.7,329.6,392,440)[(0,2,4,3,5,4,2,1)[k%8]]
        if mood=='mystery':
            f=(220,261.6,329.6,311.1,220,349.2,329.6,207.7)[k%8]; d=T(beat); add(mus,b,.03*np.sin(np.pi*d/beat)*(np.sin(2*np.pi*55*d)+np.sin(2*np.pi*82.6*d)))
        add(mus,b,.045*np.exp(-9*e)*(np.sin(2*np.pi*f*e)+.4*np.sin(4*np.pi*f*e)));k+=1
    for i,v in enumerate(vo):
        e=T(.35);w=np.convolve(rng.uniform(-1,1,len(e)),np.ones(8)/8,'same');add(fx,max(0,st[i]-.15),.22*w*np.sin(np.pi*e/.35)**2)
        add(voice,st[i]+.08,v)
        e=T(.9);f=(880,660,990,784)[i%4];add(fx,st[i]+.25,.09*np.exp(-5*e)*(np.sin(2*np.pi*f*e)+.5*np.sin(4*np.pi*f*e)))
    duck=1-.55*np.clip(np.convolve(np.abs(voice)>.02,np.ones(R//6)/(R//6),'same')*4,0,1)
    a=np.tanh(voice*1.1+(mus+fx)*duck)*.93
    with wave.open('a.wav','wb') as f: f.setnchannels(1);f.setsampwidth(2);f.setframerate(R);f.writeframes((a[:n]*32000).astype(np.int16).tobytes())
    return dur,[len(v)/R for v in vo],vo
# ---------- film ----------
def film(scenes,sid=9,say=None,out="reel.mp4",stills=False,mood="mystery"):
    """scenes: list of (fn, narration). fn(sc,cast,c,t,u,talk) builds 3D into sc, returns (camera,target,fov,(sky_top,sky_bottom),overlay(canvas))."""
    dur,vd,vo=audio([l for _,l in scenes],sid,say or {},mood)
    st=np.cumsum([0]+dur);N=int(round(st[-1]*FPS));cast=Cast()
    def frame(f):
        t=f/FPS;i=min(len(scenes)-1,int(np.searchsorted(st,t,side="right"))-1);tt=t-st[i];u=min(1,tt/dur[i])
        v=vo[i];j=int((tt-.08)*R);talk=0<=j<len(v)-600 and float(np.abs(v[j:j+600]).mean())>.06
        sc=Scene();cam,tg,fov,sky,over=scenes[i][0](sc,cast,t,u,talk)
        img=sc.render(cam,tg,fov*(1-.10*max(0,1-tt*6)),sky,cast.atlas())
        rgba=np.dstack([img,np.full((H,W),255,np.uint8)]).copy()
        surf=skia.Surface(rgba,colorType=skia.kRGBA_8888_ColorType);c=surf.getCanvas();over(c)
        caption(c,scenes[i][1],max(0,tt-.08),vd[i]);surf.flushAndSubmit()
        return rgba
    mids=[int((st[i]+dur[i]*.7)*FPS) for i in range(len(scenes))]
    sheet=[cv2.resize(frame(m),(360,640),interpolation=cv2.INTER_AREA) for m in mids]
    while len(sheet)%3: sheet.append(np.zeros_like(sheet[0]))
    cv2.imwrite("check.png",cv2.cvtColor(np.vstack([np.hstack(sheet[i:i+3]) for i in range(0,len(sheet),3)]),cv2.COLOR_RGBA2BGR))
    if stills: return
    p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgba","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-i","a.wav","-c:v","libx264","-preset","veryfast","-crf","21","-pix_fmt","yuv420p","-c:a","aac","-b:a","160k","-ar","48000","-movflags","+faststart","-shortest",out],stdin=subprocess.PIPE)
    for f in range(N): p.stdin.write(frame(f).tobytes())
    p.stdin.close()
    if p.wait(): raise SystemExit("ffmpeg failed")
    print("made",out,round(N/FPS,1),"s")
