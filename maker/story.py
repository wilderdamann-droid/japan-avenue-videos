import math,random,re,sys,wave,subprocess,numpy as np,skia
W,H,FPS,R=1080,1920,30,24000
def C(r,g,b,a=255): return skia.Color(int(r),int(g),int(b),int(max(0,min(255,a))))
def P(col=C(255,255,255),stroke=0,blur=0,sh=None):
    p=skia.Paint(AntiAlias=True,Color=col)
    if stroke: p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(stroke); p.setStrokeJoin(skia.Paint.kRound_Join); p.setStrokeCap(skia.Paint.kRound_Cap)
    if blur: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,blur))
    if sh: p.setShader(sh)
    return p
TF=skia.Typeface('DejaVu Sans',skia.FontStyle.Bold()); MONO=skia.Typeface('DejaVu Sans Mono',skia.FontStyle.Bold())
def text(c,s,x,y,size,col=C(255,255,255),out=None,tf=TF):
    f=skia.Font(tf,size); w=f.measureText(s)
    if out is None: out=size*.16
    if out: c.drawString(s,x-w/2,y,f,P(C(12,10,22,skia.ColorGetA(col)),stroke=out))
    c.drawString(s,x-w/2,y,f,P(col))
def rr(c,x,y,w,h,r,col,stroke=0): c.drawRoundRect(skia.Rect.MakeXYWH(x,y,w,h),r,r,P(col,stroke=stroke))
def box(c,x,y,w,h,col): c.drawRect(skia.Rect.MakeXYWH(x,y,w,h),P(col))
def bg(c,a,b): c.drawRect(skia.Rect.MakeWH(W,H),P(sh=skia.GradientShader.MakeLinear([(0,0),(0,H)],[a,b])))
def rays(c,t,col):
    for j in range(16):
        a=j*math.pi/8+t*.25; p=skia.Path(); p.moveTo(540,800); p.lineTo(540+math.cos(a)*1900,800+math.sin(a)*1900); p.lineTo(540+math.cos(a+.17)*1900,800+math.sin(a+.17)*1900); p.close(); c.drawPath(p,P(col))
def ease(k): k=max(0,min(1,k)); return k*k*(3-2*k)
def back(k): k=max(0,min(1,k))-1; return 1+2.7*k**3+1.7*k*k
def clock(c,x,y,r,secs,ring=C(230,40,60)):
    c.drawCircle(x,y+16,r+14,P(C(0,0,0,70),blur=18)); c.drawCircle(x,y,r,P(C(255,253,246))); c.drawCircle(x,y,r,P(ring,stroke=r*.1))
    for j in range(60):
        a=j*math.pi/30; L=.16 if j%5==0 else .07
        c.drawLine(x+math.sin(a)*r*(.88-L),y-math.cos(a)*r*(.88-L),x+math.sin(a)*r*.88,y-math.cos(a)*r*.88,P(C(30,30,45),stroke=r*(.035 if j%5==0 else .012)))
    for val,L,wd,col in (((secs/3600%12)/12,.45,.075,C(30,30,45)),((secs/60%60)/60,.66,.05,C(30,30,45)),((secs%60)/60,.8,.022,C(230,40,60))):
        a=val*2*math.pi; c.drawLine(x-math.sin(a)*r*.12,y+math.cos(a)*r*.12,x+math.sin(a)*r*L,y-math.cos(a)*r*L,P(col,stroke=r*wd))
    c.drawCircle(x,y,r*.06,P(C(230,40,60)))
def train(c,x,y):
    # nose at x, rails at y
    for k in range(3):
        cx=x-640*k-620
        p=skia.Path()
        if k==0:
            p.moveTo(cx,y-330); p.lineTo(cx+470,y-330); p.cubicTo(cx+600,y-320,cx+640,y-200,cx+640,y-90); p.lineTo(cx+620,y-50); p.lineTo(cx,y-50); p.close()
        else: p.addRoundRect(skia.Rect.MakeXYWH(cx,y-330,625,280),24,24)
        c.drawPath(p,P(C(232,238,246))); c.save(); c.clipPath(p,True); box(c,cx,y-160,700,42,C(220,35,60)); box(c,cx,y-108,700,16,C(35,55,130)); c.restore(); c.drawPath(p,P(C(25,30,55),stroke=8))
        for j in range(4): rr(c,cx+40+j*118,y-285,86,105,16,C(45,70,110)); c.drawLine(cx+55+j*118,y-200,cx+100+j*118,y-270,P(C(255,255,255,90),stroke=9))
        if k==0: rr(c,cx+510,y-285,90,110,30,C(45,70,110)); c.drawCircle(cx+605,y-80,16,P(C(255,230,130))); c.drawCircle(cx+605,y-80,34,P(C(255,230,130,120),blur=16))
        for wx in (90,190,450,550): c.drawCircle(cx+wx,y-35,38,P(C(35,35,45))); c.drawCircle(cx+wx,y-35,15,P(C(150,155,165)))
def station(c,t,dx=0):
    bg(c,C(120,196,255),C(255,214,196))
    r=random.Random(3)
    x=-80
    while x<1100:
        w=r.randint(90,170); h=r.randint(220,520); box(c,x,1180-h,w,h,C(130,150,200))
        for yy in range(1180-h+30,1150,60):
            for xx in range(int(x)+18,int(x+w)-30,42): box(c,xx,yy,20,30,C(190,210,245))
        x+=w+8
    for j in range(14):
        px=(j*211+t*70)%1180-50; py=(j*347+t*160)%1500; c.save(); c.translate(px,py); c.rotate(t*90+j*40); c.drawOval(skia.Rect.MakeXYWH(-13,-8,26,16),P(C(255,170,195))); c.restore()
    box(c,0,1180,W,740,C(78,70,88)); box(c,0,1180,W,22,C(150,155,170))
    for j in range(-1,12): box(c,(j*120+dx)%1440-180,1202,60,30,C(60,50,60))
    box(c,0,1330,W,590,C(196,190,200)); box(c,0,1330,W,26,C(255,214,40)); 
    for j in range(12): box(c,j*100,1356,4,564,C(170,164,176))
def person(c,x,y,s,suit,bow=0,face="ok"):
    c.save(); c.translate(x,y); c.scale(s,s)
    for dx in (-45,12): rr(c,dx,-170,34,170,14,C(30,30,46)); rr(c,dx-4,-18,48,22,10,C(15,15,22))
    c.translate(0,-160); c.rotate(bow)
    rr(c,-72,-230,144,240,46,suit); box(c,-16,-226,32,90,C(255,255,255)); box(c,-7,-220,14,80,C(200,40,55))
    c.drawCircle(0,-300,74,P(C(244,196,160)))
    hair=skia.Path(); hair.addArc(skia.Rect.MakeXYWH(-78,-380,156,150),180,180); hair.close(); c.drawPath(hair,P(C(32,24,30)))
    for ex in (-28,28):
        if bow>8: c.drawArc(skia.Rect.MakeXYWH(ex-13,-300,26,16),0,180,False,P(C(30,20,20),stroke=6))
        else: c.drawCircle(ex,-295,9,P(C(30,20,20)))
    if face=="mad": c.drawLine(-45,-325,-12,-312,P(C(30,20,20),stroke=8)); c.drawLine(45,-325,12,-312,P(C(30,20,20),stroke=8)); c.drawArc(skia.Rect.MakeXYWH(-26,-268,52,34),180,180,False,P(C(30,20,20),stroke=7))
    elif face=="wow": c.drawOval(skia.Rect.MakeXYWH(-16,-274,32,40),P(C(90,30,40)))
    else: c.drawArc(skia.Rect.MakeXYWH(-24,-285,48,28),20,140,False,P(C(30,20,20),stroke=7))
    for d in (-1,1): c.drawLine(d*66,-190,d*88,-40,P(suit,stroke=36)); c.drawCircle(d*88,-30,19,P(C(244,196,160)))
    c.restore()
def stamp(c,s,y,k,col=C(230,35,60),size=110,rot=-6):
    if k<=0: return
    sc=1+1.6*(1-back(min(1,k*4))) ; f=skia.Font(TF,size); w=f.measureText(s)+80
    c.save(); c.translate(540,y); c.rotate(rot); c.scale(sc,sc); rr(c,-w/2+10,-size*.85+14,w,size*1.3,26,C(0,0,0,80)); rr(c,-w/2,-size*.85,w,size*1.3,26,col); rr(c,-w/2+12,-size*.85+12,w-24,size*1.3-24,18,C(255,255,255),stroke=7); text(c,s,0,size*.18,size,out=0); c.restore()
T0=9*3600+44*60
def lerp(a,b,k): return a+(b-a)*k
INK=C(35,25,40)
def toon(c,x,y,s,skin,hair,shirt,face="ok",style="spike",look=0,arms=None,tie=None,flip=1):
    c.save(); c.translate(x,y); c.scale(s*flip,s)
    for dx in (-42,10): rr(c,dx,-130,34,130,14,C(40,40,70)); rr(c,dx-6,-14,50,22,10,C(20,20,30))
    rr(c,-75,-330,150,210,44,shirt)
    if tie: box(c,-14,-326,28,70,C(255,255,255)); rr(c,-10,-320,20,90,6,tie)
    a=arms or ("down",)
    for d in (-1,1):
        if a[0]=="up": c.drawLine(d*70,-280,d*110,-420,P(shirt,stroke=34)); c.drawCircle(d*110,-430,19,P(skin))
        elif a[0]=="cross": c.drawLine(d*70,-270,-d*30,-215,P(shirt,stroke=34))
        elif a[0]=="hold": c.drawLine(d*70,-280,d*60,-190,P(shirt,stroke=34)); c.drawCircle(d*60,-182,19,P(skin))
        else: c.drawLine(d*72,-280,d*92,-150,P(shirt,stroke=34)); c.drawCircle(d*92,-142,19,P(skin))
    hy=-455
    if style=="spike":
        pth=skia.Path(); pth.moveTo(-118,hy+30)
        for i,(px,py) in enumerate([(-135,hy-60),(-80,hy-30),(-90,hy-120),(-30,hy-60),(-10,hy-150),(30,hy-60),(75,hy-130),(85,hy-35),(135,hy-70),(118,hy+30)]): pth.lineTo(px,py)
        pth.close(); c.drawPath(pth,P(hair))
    c.drawCircle(0,hy+75,112,P(skin)); 
    if style=="bald":
        for d in (-1,1): c.drawOval(skia.Rect.MakeXYWH(d*96-20,hy+55,40,70),P(hair))
    elif style=="bob":
        c.drawArc(skia.Rect.MakeXYWH(-120,hy-40,240,200),180,180,True,P(hair)); 
        for d in (-1,1): rr(c,d*100-14,hy+40,28,110,12,hair)
    else:
        c.drawArc(skia.Rect.MakeXYWH(-116,hy-38,232,170),190,160,True,P(hair))
    ey=hy+60
    for d in (-1,1):
        ex=d*40
        if face in("smug",):
            c.drawOval(skia.Rect.MakeXYWH(ex-24,ey-18,48,40),P(C(255,255,255))); c.drawCircle(ex+look*8,ey+4,13,P(INK)); box(c,ex-26,ey-22,52,24,skin); c.drawLine(ex-26,ey+2,ex+26,ey+2,P(INK,stroke=6))
        else:
            big=1.25 if face=="wow" else 1
            c.drawOval(skia.Rect.MakeXYWH(ex-24*big,ey-32*big,48*big,64*big),P(C(255,255,255))); c.drawOval(skia.Rect.MakeXYWH(ex-24*big,ey-32*big,48*big,64*big),P(INK,stroke=5))
            c.drawCircle(ex+look*10,ey+2,(8 if face=="wow" else 15),P(INK)); c.drawCircle(ex+look*10+5,ey-5,5,P(C(255,255,255)))
    by=ey-52
    if face=="mad": c.drawLine(-62,by-6,-20,by+12,P(INK,stroke=9)); c.drawLine(62,by-6,20,by+12,P(INK,stroke=9))
    elif face in("sweat","sad"): c.drawLine(-62,by+10,-20,by-8,P(INK,stroke=9)); c.drawLine(62,by+10,20,by-8,P(INK,stroke=9))
    elif face=="wow": c.drawLine(-60,by-14,-22,by-14,P(INK,stroke=9)); c.drawLine(60,by-14,22,by-14,P(INK,stroke=9))
    else: c.drawLine(-60,by,-22,by-4,P(INK,stroke=8)); c.drawLine(60,by,22,by-4,P(INK,stroke=8))
    my=ey+62
    if face=="wow": c.drawOval(skia.Rect.MakeXYWH(-20,my-10,40,52),P(C(110,30,45)))
    elif face in("sweat","sad"): c.drawArc(skia.Rect.MakeXYWH(-26,my+6,52,30),200,140,False,P(INK,stroke=8))
    elif face=="mad": c.drawArc(skia.Rect.MakeXYWH(-30,my+6,60,34),190,160,False,P(INK,stroke=8))
    elif face=="smug": c.drawArc(skia.Rect.MakeXYWH(-10,my-14,54,36),20,120,False,P(INK,stroke=8))
    else: c.drawArc(skia.Rect.MakeXYWH(-34,my-22,68,46),20,140,False,P(INK,stroke=8))
    if face in("sweat","wow"):
        for d in (1,):
            dr=skia.Path(); dr.moveTo(d*128,hy+20); dr.quadTo(d*150,hy+70,d*128,hy+80); dr.quadTo(d*106,hy+70,d*128,hy+20); c.drawPath(dr,P(C(120,200,255)))
    if style=="bald": c.drawLine(-36,my-8,34,my-8,P(C(90,70,70),stroke=14)); 
    c.restore()
def banner(c,s,y,col=C(255,255,255),tc=C(30,20,50),size=62):
    f=skia.Font(TF,size); w=f.measureText(s)+90
    rr(c,540-w/2,y-size,w,size*1.6,32,col); text(c,s,540,y+size*.32,size,tc,out=0)
def cube(c,x,y,w,h,col):
    rr(c,x,y,w,h,10,col); box(c,x+w*.42,y,w*.16,h,C(255,255,255,200)); box(c,x,y+h*.4,w,h*.14,C(255,255,255,160))
SKIN=C(250,205,172); KEN=(SKIN,C(40,30,70),C(255,140,40)); BOSS=(C(238,190,150),C(140,140,150),C(40,70,90))
def office(c,t):
    bg(c,C(225,232,245),C(190,200,222))
    for i in range(4):
        for j in range(2): box(c,60+i*250,170+j*210,190,150,C(160,205,245)); box(c,60+i*250+92,170+j*210,6,150,C(225,232,245))
    box(c,0,1250,W,670,C(120,98,86)); box(c,0,1250,W,14,C(90,70,62))
def s_hook(c,t,u,d):
    office(c,t)
    toon(c,330,1330,1.15,*KEN,face="wow" if u>.35 else "ok",arms=("hold",))
    c.save(); c.translate(250,1130); rr(c,-95,-10,190,130,20,C(60,90,200)); rr(c,-95,-10,190,130,20,C(255,255,255),stroke=6); c.restore()
    toon(c,780,1330,1.15,*BOSS,face="smug",style="bald",arms=("cross",),tie=C(240,200,40),flip=-1)
    k=back((u-.25)*3)
    if u>.25: c.save(); c.translate(760,560); c.scale(k,k); rr(c,-230,-95,460,170,40,C(255,255,255)); rr(c,-230,-95,460,170,40,INK,stroke=7); text(c,"My gift?",0,26,72,INK,out=0); c.restore()
    stamp(c,"OMIYAGE",330,u*d-.8,C(230,35,60),104)
def s_apol(c,t,u,d):
    bg(c,C(255,170,190),C(235,90,130)); rays(c,t,C(255,255,255,26))
    toon(c,540,1420,1.5,*KEN,face="sweat",arms=("hold",))
    c.save(); c.translate(540,1420-330*1.5); c.rotate(.12*math.sin(t*6)); c.restore()
    banner(c,"SOCIAL OBLIGATION",250); 
    if u>.45: banner(c,"= SORRY I WAS GONE",410,C(255,222,40))
def s_air(c,t,u,d):
    bg(c,C(120,205,255),C(220,240,255)); box(c,0,1270,W,650,C(215,215,225))
    cols=[C(230,70,90),C(255,190,60),C(90,190,120),C(150,110,230),C(255,140,60)]
    for r in range(3):
        box(c,40,330+r*300,1000,16,C(110,80,60))
        for i in range(8): cube(c,70+i*120,230+r*300,100,100,cols[(i+r*2)%5])
    n=int(1+u*3.99); x=lerp(1250,420,ease(u*1.4))
    toon(c,x,1300,1.25,*KEN,face="wow",arms=("hold",))
    for i in range(n): cube(c,x-80,1250-i*62,160,58,cols[i%5])
    banner(c,"VACATION: OVER",1440)
def s_pieces(c,t,u,d):
    office(c,t)
    cc=[(C(60,160,90),C(250,205,172),C(80,50,40)),(C(150,90,200),C(238,190,150),C(230,200,80)),(C(60,120,200),C(250,205,172),C(30,30,40)),(C(220,90,90),C(238,190,150),C(110,70,40))]
    for i,(sh,sk,hr) in enumerate(cc):
        x=190+i*230; k=back(u*4-i*.6); 
        box(c,x-90,1180,180,190,C(150,120,100)); 
        if k>0: toon(c,x,1120+ (1-min(1,k))*260,.62,sk,hr,sh,face="ok" if u*4-i*.6<1.2 else "wow",style="bob" if i%2 else "spike")
        box(c,x-100,1170,200,36,C(175,140,115))
        if u*4-i*.6>1: rr(c,x-24,1100,48,34,8,C(255,214,60)); rr(c,x-24,1100,48,34,8,INK,stroke=3)
    banner(c,"ONE PIECE EACH",300,C(255,255,255)); text(c,"(small, wrapped, easy to share)",540,430,50,C(60,50,80),out=0)
def s_spec(c,t,u,d):
    bg(c,C(150,230,190),C(30,130,120)); rays(c,t,C(255,255,255,24))
    pin=lerp(-300,640,ease(u*2)); c.save(); c.translate(540,pin); pth=skia.Path(); pth.moveTo(0,0); pth.cubicTo(-130,-170,-130,-330,0,-330); pth.cubicTo(130,-330,130,-170,0,0); c.drawPath(pth,P(C(230,40,70))); c.drawCircle(0,-215,48,P(C(255,255,255))); c.restore()
    text(c,"KYOTO",540,740,110,C(255,255,255))
    toon(c,540,1520,1.2,*KEN,face="ok",arms=("hold",)); cube(c,440,1300,200,110,C(255,190,60))
    banner(c,"LOCAL SPECIALTY",330)
def s_ask(c,t,u,d):
    office(c,t)
    toon(c,540,1420,1.15,*KEN,face="sweat")
    for i,(x,sk,hr,sh) in enumerate([(120,C(250,205,172),C(80,50,40),C(60,160,90)),(960,C(238,190,150),C(30,30,40),C(60,120,200))]):
        toon(c,x,1380,.9,sk,hr,sh,face="mad" if i==0 else "smug",look=1 if x<500 else -1,style="bob" if i==0 else "spike",flip=1 if x<500 else -1)
    stamp(c,"AWKWARD",360,u*d-.2,C(20,18,40),112)
    a=1+.05*math.sin(t*9); c.save(); c.translate(300,610); c.scale(a,a); rr(c,-190,-70,380,140,70,C(60,200,110)); text(c,"BUY",0,24,70,C(255,255,255),out=0); c.restore()
    c.save(); c.translate(780,610); c.scale(a,a); rr(c,-190,-70,380,140,70,C(235,70,80)); text(c,"SKIP",0,24,70,C(255,255,255),out=0); c.restore()
SC=[(s_hook,"You take a few days off in Japan. Now you owe your whole office a gift."),
(s_apol,"It's called omiyage. Bringing it back is a social obligation, almost an apology for being gone."),
(s_air,"So your vacation ends in an airport, buying snacks for everyone."),
(s_pieces,"They come in small separate pieces, so each coworker can just take one."),
(s_spec,"And it should be a specialty from the place you visited."),
(s_ask,"Skip it, and it gets awkward. Would you buy gifts, or skip it?")]
def audio():
    import sherpa_onnx
    K="/tmp/models/kokoro-en-v0_19/"
    tts=sherpa_onnx.OfflineTts(sherpa_onnx.OfflineTtsConfig(model=sherpa_onnx.OfflineTtsModelConfig(kokoro=sherpa_onnx.OfflineTtsKokoroModelConfig(model=K+"model.onnx",voices=K+"voices.bin",tokens=K+"tokens.txt",data_dir=K+"espeak-ng-data"),num_threads=2)))
    vo=[]
    for _,l in SC:
        x=np.array(tts.generate(l.replace("omiyage","oh-mee-yah-gay"),sid=9,speed=1.12).samples,np.float32); nz=np.where(np.abs(x)>.01)[0]; x=x[max(0,nz[0]-100):nz[-1]+900]; vo.append(x*.85/np.abs(x).max())
    dur=[round((len(v)/R+.22)*FPS)/FPS for v in vo]; dur[-1]+=.7; st=np.cumsum([0]+dur); n=int(st[-1]*R)
    mus=np.zeros(n+R*2,np.float32); voice=np.zeros_like(mus); fx=np.zeros_like(mus); rng=np.random.default_rng(4)
    def add(b,at,x): i=int(at*R); x=x[:len(b)-i]; b[i:i+len(x)]+=x.astype(np.float32)
    T=lambda d: np.arange(int(d*R))/R
    beat=60/112; k=0
    for b in np.arange(0,st[-1],beat/2):
        e=T(.3)
        if k%4==0: add(mus,b,.22*np.exp(-14*e)*np.sin(2*np.pi*(50*e+3*(1-np.exp(-30*e)))))
        if k%4==2: add(mus,b,.06*np.exp(-22*e)*rng.uniform(-1,1,len(e)))
        add(mus,b,.015*np.exp(-60*e)*rng.uniform(-1,1,len(e)))
        f=(220,261.6,293.7,329.6,392,440)[(0,2,4,3,5,4,2,1)[(k)%8]]; add(mus,b,.045*np.exp(-9*e)*(np.sin(2*np.pi*f*e)+.4*np.sin(4*np.pi*f*e))); k+=1
    for i in range(len(SC)):
        e=T(.35); w=np.convolve(rng.uniform(-1,1,len(e)),np.ones(8)/8,'same'); add(fx,max(0,st[i]-.15),.22*w*np.sin(np.pi*e/.35)**2)
        add(voice,st[i]+.08,vo[i])
    def ding(at,f):
        e=T(.9); add(fx,at,.13*np.exp(-5*e)*(np.sin(2*np.pi*f*e)+.5*np.sin(2*np.pi*f*2.01*e)))
    def thud(at): e=T(.4); add(fx,at,.4*np.exp(-12*e)*np.sin(2*np.pi*(45*e+4*(1-np.exp(-25*e)))))
    thud(.15); ding(st[1],880); ding(st[2],660); thud(st[2]+.5); ding(st[3]+.3,990); ding(st[3]+1.0,1175); ding(st[3]+1.7,990); ding(st[4]+.2,784); thud(st[5]+.3)
    for b in np.arange(0,dur[0],.25): e=T(.04); add(fx,b,.1*np.exp(-120*e)*np.sin(2*np.pi*2200*e))
    duck=1-.55*np.clip(np.convolve(np.abs(voice)>.02,np.ones(R//6)/(R//6),'same')*4,0,1)
    a=np.tanh(voice*1.1+(mus+fx)*duck)*.93
    with wave.open('a.wav','wb') as f: f.setnchannels(1); f.setsampwidth(2); f.setframerate(R); f.writeframes((a[:n]*32000).astype(np.int16).tobytes())
    return dur,[len(v)/R for v in vo]
def caption(c,line,tt,vd):
    words=line.split(); groups=[]; g=[]
    for w in words:
        g.append(w)
        if len(g)==3 or len(" ".join(g))>13 or w[-1] in ".?!,": groups.append(g); g=[]
    if g: groups.append(g)
    wt=lambda w: len(w)+(5 if w[-1] in ".?!" else 2 if w[-1]=="," else 1)
    tot=sum(map(wt,words)); acc=0; k=tt/vd*tot
    for g in groups:
        L=sum(map(wt,g))
        if k<acc+L or g is groups[-1]:
            f=skia.Font(TF,84); sp=f.measureText(" "); ws=[f.measureText(w.upper()) for w in g]; full=sum(ws)+sp*(len(g)-1)
            sc=min(1,940/full)*(.85+.15*back((k-acc)/L*5)); c.save(); c.translate(540,1580); c.scale(sc,sc); x=-full/2; a2=acc
            for w,wd in zip(g,ws):
                on=a2<=k<a2+wt(w); text(c,w.upper(),x+wd/2,0,84,C(255,222,40) if on else C(255,255,255),out=18); x+=wd+sp; a2+=wt(w)
            c.restore(); return
        acc+=L
if __name__=="__main__":
    dur,vd=audio(); st=np.cumsum([0]+dur); N=int(round(st[-1]*FPS)); surf=skia.Surface(W,H); c=surf.getCanvas()
    p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgba","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-i","a.wav","-c:v","libx264","-preset","medium","-crf","21","-pix_fmt","yuv420p","-c:a","aac","-b:a","160k","-ar","48000","-movflags","+faststart","-shortest","reel.mp4"],stdin=subprocess.PIPE)
    shots=[]
    for f in range(N):
        t=f/FPS; i=min(len(SC)-1,int(np.searchsorted(st,t,side="right"))-1); tt=t-st[i]; u=min(1,tt/dur[i])
        c.save(); z=1+.12*max(0,1-tt*7)+.04*u
        sh=14*max(0,1-tt*5); c.translate(540+random.uniform(-sh,sh),960+random.uniform(-sh,sh)); c.scale(z,z); c.translate(-540,-960)
        SC[i][0](c,t,u,dur[i]); c.restore(); caption(c,SC[i][1].replace("9 44","9:44"),max(0,tt-.08),vd[i])
        arr=surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType); p.stdin.write(arr.tobytes())
        if f in {int((st[j]+dur[j]*.85)*FPS) for j in range(len(SC))}: shots.append(arr[...,:3].copy())
    p.stdin.close(); p.wait()
    from PIL import Image
    S=Image.new("RGB",(1440,1280))
    for j,a in enumerate(shots): S.paste(Image.fromarray(a).resize((360,640)),((j%4)*360,(j//4)*640))
    S.save('check.png'); print("total",st[-1])
