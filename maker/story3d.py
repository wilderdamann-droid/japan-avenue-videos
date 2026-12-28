"""Example story (omiyage). Keep the structure, write NEW scenes and lines for each topic.
Run from a work folder: PYTHONPATH=<repo>/maker python3 story3d.py [--stills]"""
import sys,math
from anime3d import *
G1=coworker((86,186,120),(120,70,52)); G2=coworker((150,108,214),(236,190,80),(160,90,200),"spike")
G3=coworker((78,140,222),(40,36,52),(60,140,200)); G4=coworker((232,96,110),(188,86,50),(90,150,90))
DAY=((150,200,255),(255,224,214))
def office(sc,t):
    sc.box((0,-.1,-1),(16,.2,14),(188,150,122),id=0)
    sc.box((0,3.5,-4),(16,7,.2),(232,228,244),id=0)
    for x in (-3.4,-1.1,1.2,3.5):
        sc.box((x,3.5,-3.86),(1.8,2.1,.06),(250,250,255)); sc.box((x,3.5,-3.80),(1.62,1.92,.06),(150,208,250),unlit=True)
        sc.box((x,3.5,-3.75),(.07,1.92,.04),(250,250,255))
    for x in (-3.0,3.0):
        sc.box((x,.85,-2.4),(2.0,.12,1.0),(214,170,128)); sc.box((x,.4,-2.4),(1.8,.8,.8),(150,116,104))
        sc.box((x,1.3,-2.6),(.9,.6,.08),(52,56,82)); sc.box((x,1.3,-2.55),(.78,.48,.04),(130,220,240),unlit=True)
def gift(sc,p,col,w=.55,h=.32):
    p=np.array(p,float); i=sc.new_id()
    sc.box(p,(w,h,.34),col,id=i); sc.box(p,(w*.16,h+.02,.36),(255,252,240),id=i); sc.box(p+(0,0,.175),(w+.02,h*.14,.02),(255,252,240),id=i)
def hook(sc,cast,t,u,talk):
    office(sc,t)
    cast.draw(sc,KEN,(-.75,0,0),t,"wow" if u>.4 else "happy",ry=.3,arms="hold",talk=talk)
    gift(sc,(-.55,1.16,.62),(70,104,210))
    cast.draw(sc,BOSS,(.85,0,-.1),t,"smug",ry=-.35,arms="cross",size=1.06)
    a=lerp(.55,-.15,ease(u))
    def over(c):
        stamp(c,"OMIYAGE",230,u*2.5-.6)
        if u>.45: stamp(c,"MY GIFT?",400,(u-.45)*2,C_(36,28,70),84,5)
    return (math.sin(a)*7.9,2.7,math.cos(a)*7.9),(0,2.15,0),40,DAY,over
def apology(sc,cast,t,u,talk):
    for k in range(14):
        a=k*math.tau/14+t*.3; sc.add(cone((0,1.9,-3),(math.cos(a)*9,1.9+math.sin(a)*9,-3),.75),(255,168,196),unlit=True,id=0)
    sc.box((0,-.1,0),(10,.2,8),(214,80,128),id=0)
    bow=math.sin(u*9)*.06
    cast.draw(sc,KEN,(0,0,0),t,"sweat",arms="hold",talk=talk,tilt=bow)
    gift(sc,(0,1.16,.62),(255,192,60))
    def over(c):
        banner(c,"SOCIAL OBLIGATION",250)
        if u>.45: banner(c,"= SORRY I WAS GONE",410,C_(255,222,40))
    return (lerp(-1.6,1.0,ease(u)),2.2,lerp(6.8,5.6,u)),(0,1.75,0),40,((255,110,150),(255,190,200)),over
def airport(sc,cast,t,u,talk):
    sc.box((0,-.1,-1),(16,.2,14),(206,208,222),id=0)
    sc.box((0,3.5,-4.4),(16,7,.2),(168,214,250),id=0)
    cols=[(230,70,90),(255,190,60),(90,190,120),(150,110,230),(255,140,60)]
    for r_ in range(3):
        sc.box((0,.8+r_*1.05,-3.2),(9,.1,.8),(130,100,92))
        for i in range(9): gift(sc,(-3.6+i*.9,1.1+r_*1.05,-3.1),cols[(i+r_*2)%5],.62,.46)
    x=lerp(2.6,-.1,ease(u*1.5))
    cast.draw(sc,KEN,(x,0,0),t,"wow",ry=-.25,arms="hold",talk=talk)
    for i in range(int(1+u*4.99)): gift(sc,(x-.12,1.18+i*.27,.66),cols[i%5],.66,.24)
    def over(c): banner(c,"VACATION: OVER",300)
    return (lerp(1.8,-1.2,ease(u)),2.7,7.4),(0,1.7,-.3),42,DAY,over
def one_each(sc,cast,t,u,talk):
    office(sc,t)
    for i,(ch,x,z) in enumerate([(G1,-1.55,-.5),(G2,-.5,-1.0),(G3,.55,-1.0),(G4,1.6,-.5)]):
        got=u*4-i*.6>1
        cast.draw(sc,ch,(x,0,z),t,"happy" if got else "ok",arms="hold" if got else "down",ry=-x*.15,size=.86)
        if got: gift(sc,(x*.93,.98,z+.52),(255,196,60),.3,.2)
    sc.box((0,.5,.7),(3.4,.12,.8),(214,170,128))
    for i in range(6): gift(sc,(-1.25+i*.5,.7,.75),(255,196,60),.3,.2)
    def over(c): banner(c,"ONE PIECE EACH",300); text(c,"(small, wrapped, easy to share)",540,440,46,C_(60,44,80),out=0)
    a=lerp(-.35,.35,ease(u))
    return (math.sin(a)*8.6,3.7,math.cos(a)*8.6),(0,1.25,-.2),40,DAY,over
def local(sc,cast,t,u,talk):
    sc.box((0,-.1,-2),(20,.2,18),(150,200,128),id=0)
    for j,y in enumerate((.9,2.0,3.1,4.2)):                      # pagoda
        sc.box((2.0,y,-5),(2.2-j*.3,.9,1.6-j*.2),(190,66,58)); sc.box((2.0,y+.55,-5),(3.2-j*.4,.18,2.4-j*.3),(58,66,90))
    for x,z in ((-3,-3.6),(-4.6,-5.5),(4.6,-3.2)):
        sc.add(tube((x,0,z),(x,1.8,z),.2,.14),(120,86,70))
        for dx,dy,r_ in ((0,2.4,.85),(-.7,2.0,.55),(.7,2.05,.6),(.1,3.0,.5)): sc.ball((x+dx,dy,z),r_,(255,176,204),id=900+int(x))
    for k in range(40):
        sc.add(sphere(8,6),(255,190,214),pos=(((k*1.37+t*.5)%7)-3.5,4.6-((k*.73+t*.7)%4.6),((k*.91)%3)-1.2),scale=(.05,.025,.04),unlit=True,id=0)
    cast.draw(sc,KEN,(-.2,0,0),t,"happy",ry=.2,arms="hold",talk=talk)
    gift(sc,(-.06,1.18,.66),(255,190,60),.7,.4)
    def over(c): banner(c,"LOCAL SPECIALTY",300); banner(c,"FROM WHERE YOU WENT",440,C_(255,222,40),size=52)
    return (lerp(1.4,-.6,ease(u)),lerp(1.6,2.5,u),lerp(6.4,7.4,u)),(0,1.8,-.4),42,((120,190,255),(230,242,255)),over
def ask(sc,cast,t,u,talk):
    office(sc,t)
    cast.draw(sc,KEN,(0,0,.4),t,"sweat",talk=talk)
    cast.draw(sc,G1,(-1.35,0,-.6),t,"mad",ry=.5,arms="cross")
    cast.draw(sc,BOSS,(1.4,0,-.6),t,"smug",ry=-.5,arms="point" if u>.5 else "cross")
    def over(c):
        stamp(c,"AWKWARD",280,u*2-.2,C_(36,28,70))
        a=1+.05*math.sin(t*9)
        for x,label,col in ((290,"A: BUY",C_(56,190,104)),(790,"B: SKIP",C_(232,70,82))):
            c.save();c.translate(x,480);c.scale(a,a);rr(c,-200,-72,400,144,72,col);text(c,label,0,24,66,out=0);c.restore()
    return (0,2.5,lerp(8.8,7.6,ease(u))),(0,1.6,0),40,DAY,over
SCENES=[(hook,"You take a few days off in Japan. Now you owe your whole office a gift."),
(apology,"It's called omiyage. Bringing it back is a social obligation, almost an apology for being gone."),
(airport,"So your vacation ends in an airport, buying snacks for everyone."),
(one_each,"They come in small separate pieces, so each coworker can just take one."),
(local,"And it should be a specialty from the place you visited."),
(ask,"Skip it, and it gets awkward. Would you buy gifts, or skip it?")]
if __name__=="__main__":
    film(SCENES,sid=9,say={"omiyage":"oh-mee-yah-gay"},stills="--stills" in sys.argv)
