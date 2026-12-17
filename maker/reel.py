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
def s_hook(c,t,u,d):
    bg(c,C(255,60,90),C(120,10,60)); rays(c,t,C(255,255,255,22))
    clock(c,540,720,340,T0+20+int(t*4)/4)
    stamp(c,"20 SECONDS",370,(u*d-.15),C(20,18,40))
    train(c,lerp(-300,900,ease(u))+0,1300); box(c,0,1300,W,14,C(40,10,30))
def lerp(a,b,k): return a+(b-a)*k
def s_leave(c,t,u,d):
    acc=max(0,u-.15)**2; station(c,t)
    train(c,800+acc*2600,1225)
    clock(c,850,430,150,T0+19+min(1,u*4))
    person(c,250,1600,1.0,C(60,80,120),face="wow")
def s_board(c,t,u,d):
    bg(c,C(24,30,62),C(8,10,26))
    for y,label,val,col,k in ((380,"SCHEDULED","9:44:40",C(120,255,160),0),(800,"ACTUALLY LEFT","9:44:20",C(255,90,100),.45)):
        a=back((u-k)*4)
        if u<k: continue
        c.save(); c.translate(540,y+150); c.scale(a,a); rr(c,-450,-160,900,340,44,C(12,12,20)); rr(c,-450,-160,900,340,44,col,stroke=8)
        text(c,label,0,-66,58,C(210,215,235),out=0); text(c,val,0,108,160,col,out=0,tf=MONO); c.restore()
    stamp(c,"TOO EARLY!",1290,(u-.72)*d)
def s_bow(c,t,u,d):
    bg(c,C(250,238,214),C(222,200,170)); box(c,0,1440,W,480,C(150,112,80)); 
    for j in range(8): box(c,j*140,1440,5,480,C(128,94,68))
    b=42*ease((u-.12)*3)
    for x,s in ((250,1.15),(830,1.15),(540,1.3)): person(c,x,1500,s,C(38,48,84),bow=b)
    a=back((u-.3)*3)
    if u>.3:
        c.save(); c.translate(540,430); c.rotate(-3); c.scale(a,a); rr(c,-410,-190,820,380,26,C(255,255,255)); rr(c,-410,-190,820,380,26,C(200,40,60),stroke=10)
        text(c,"OFFICIAL APOLOGY",0,-90,58,C(200,40,60),out=0); text(c,"“We deeply apologize",0,20,56,C(30,30,45),out=0); text(c,"for the severe",0,90,56,C(30,30,45),out=0); text(c,"inconvenience.”",0,160,56,C(30,30,45),out=0); c.restore()
def s_none(c,t,u,d):
    bg(c,C(40,200,180),C(8,90,110)); rays(c,t,C(255,255,255,18))
    stamp(c,"COMPLAINTS: 0",540,u*d-.2,C(20,40,60),100,4)
    for j,x in enumerate((230,540,850)): person(c,x,1500,1.05,(C(70,90,160),C(200,90,70),C(90,130,80))[j])
def s_bus(c,t,u,d):
    bg(c,C(98,104,128),C(56,56,76))
    for j in range(120):
        r=random.Random(j); x=r.uniform(0,W); y=(r.uniform(0,H)+t*1500)%H; c.drawLine(x,y,x-10,y+44,P(C(190,205,235,90),stroke=3))
    box(c,0,1480,W,440,C(44,44,58))
    box(c,790,760,22,720,C(150,155,170)); rr(c,700,640,200,160,24,C(40,110,220)); text(c,"BUS",800,750,76,out=0)
    person(c,420,1520,1.35,C(120,70,60),face="mad")
    clock(c,330,520,200,T0+u*1300,ring=C(70,70,90))
    stamp(c,"20 MIN LATE",1290,(u-.35)*d,size=100,rot=7)
def s_ask(c,t,u,d):
    bg(c,C(120,60,220),C(40,10,100)); rays(c,t,C(255,255,255,22))
    clock(c,540,720,340,T0+17+u*3)
    stamp(c,"YOUR CITY?",370,u*d-.2,C(20,18,40))
    a=1+.05*math.sin(t*9); c.save(); c.translate(540,1200); c.scale(a,a); rr(c,-330,-70,660,140,70,C(255,214,40)); text(c,"COMMENT BELOW",0,22,58,C(20,18,40),out=0); c.restore()
SC=[(s_hook,"This train in Japan left twenty seconds early. So the company said sorry."),
(s_leave,"In 2017, the Tsukuba Express pulled out of the station just a little too soon."),
(s_board,"It was due at 9 44 and 40 seconds. It left at 9 44 and 20."),
(s_bow,"The company announced that it deeply apologized for the severe inconvenience."),
(s_none,"And the best part? Not one passenger had complained."),
(s_bus,"Meanwhile, your bus is twenty minutes late, and nobody says a word."),
(s_ask,"Could your city ever do this?")]
def audio():
    import sherpa_onnx
    K="/tmp/models/kokoro-en-v0_19/"
    tts=sherpa_onnx.OfflineTts(sherpa_onnx.OfflineTtsConfig(model=sherpa_onnx.OfflineTtsModelConfig(kokoro=sherpa_onnx.OfflineTtsKokoroModelConfig(model=K+"model.onnx",voices=K+"voices.bin",tokens=K+"tokens.txt",data_dir=K+"espeak-ng-data"),num_threads=2)))
    vo=[]
    for _,l in SC:
        x=np.array(tts.generate(l.replace("Tsukuba","Tsoo-koo-bah"),sid=1,speed=1.12).samples,np.float32); nz=np.where(np.abs(x)>.01)[0]; x=x[max(0,nz[0]-100):nz[-1]+900]; vo.append(x*.85/np.abs(x).max())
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
    thud(.15); ding(st[1],880); ding(st[1]+.25,660); ding(st[2],990); ding(st[2]+dur[2]*.45,740); thud(st[2]+dur[2]*.72); thud(st[4]+.2); thud(st[5]+dur[5]*.35); thud(st[6]+.2)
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
