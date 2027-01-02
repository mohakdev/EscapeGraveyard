# The death masks over the back wall of the boiling room in the storage room: plaster casts of the faces of those who were boiled there. Four faces, hung again and again, no two quite the same.
# Not run by itself: masks() in storage_room.py loads it, after ghost_woman.py and skeleton.py, into a place of its own. It uses her clay, paint and baking. Build only these with ONLY=masks
# They must look like real casts of the dead and never funny: eyes shut and sunken, slack mouths, thin cheeks, dirt in every fold. Don't open the eyes, don't make them smile.
import numpy as np
A3=lambda *p: np.array(p,float)
FACES=dict(                                # what makes them different. wide, long: of the whole face; thin: how far the cheeks have fallen in; nose: length, hook, width; lips: thickness; gape: how far the jaw hangs; old: folds
    Man=dict(wide=1.0,long=1.03,thin=1.0,nose=(1.06,.0022,1.05),lips=.80,gape=.0035,old=.55,brow=1.15,seed=1),
    Woman=dict(wide=.94,long=.96,thin=.55,nose=(.92,-.0008,.90),lips=1.05,gape=.0018,old=.10,brow=.80,seed=2),
    Old=dict(wide=.98,long=1.05,thin=1.45,nose=(1.16,.0040,1.10),lips=.35,gape=.0065,old=1.0,brow=1.10,seed=5),
    Scream=dict(wide=.96,long=1.0,thin=1.25,nose=(1.0,.0010,1.0),lips=.70,gape=.030,old=.45,brow=1.0,seed=4))
BACK=-.008                                 # the cast ends here, in front of the ears: everything behind is cut off
def mask_clay(wide,long,thin,nose,lips,gape,old,brow,seed,h=.0009):      # measured like her head: from the top of the neck, facing -Y
    c=Clay((-.090,-.136,-.050),(.090,.030,.240),h); g=gape; R=np.random.default_rng(seed); nl,hook,nw=nose
    c.ball((0,.016,.160),(.0690,.0900,.0760),.001); c.ball((0,-.020,.156),(.0590,.0640,.0560),.03); c.ball((0,-.028,.103),(.0510,.0520,.0580),.03)
    for s in (-1,1):                       # jaw, cheekbones, brows
        c.rod([(s*.052,.004,.090),(s*.0475,-.006,.060-g*.55),(s*.0350,-.040,.037-g*.9),(s*.0145,-.0705,.0255-g),(0,-.0765,.0250-g)],[.0115,.0118,.0105,.0105,.0110],.020)
        c.rod([(s*.020,-.0765,.0900),(s*.0390,-.0690,.0950),(s*.0535,-.0440,.0990),(s*.0590,-.0100,.1030)],[.0092,.0108,.0082,.0050],.020)
        c.rod([(s*.006,-.0820,.1300),(s*.0210,-.0850,.1340),(s*.0380,-.0750,.1360),(s*.0500,-.0540,.1290)],[.0058*brow,.0066*brow,.0062*brow,.0050],.020)
    c.ball((0,-.0790,.0285-g),(.0130,.0120,.0120),.014); c.ball((0,-.0660,.0660),(.0265,.0245,.0200),.018); c.ball((0,-.0650,.0490-g*.7),(.0235,.0240,.0180),.016)
    if g>.01: c.rod([(-.030,-.050,.070),(-.032,-.050,.050-g*.5)],.012,.02); c.rod([(.030,-.050,.070),(.032,-.050,.050-g*.5)],.012,.02)       # skin drawn down beside an open mouth
    for s in (-1,1):                       # hollow cheeks and temples
        c.ball((s*.0520,-.0570,.0650-g*.4),(.0135*(.7+.3*thin),.0260,.0230+g*.4),.024,cut=True) if thin>.4 else None
        if thin>1: c.ball((s*.0440,-.0760,.0660-g*.4),(.0080,.0120*thin,.0170+g*.3),.020,cut=True)
        c.ball((s*.0750,-.0320,.1420),(.0100,.0240,.0200),.022,cut=True)
    c.rod([(0,.010,.050-g*.4),(0,.014,.004-g),(0,.012,-.050)],[.0360,.0300,.0310],.022); soften(c,.0042)
    for s in (-1,1): c.ball((s*EX,-.0945,EZ-.0005),(.0185,.0165,.0135),.013,cut=True)                                                      # sockets
    tip=-.0960-.0080*nl; c.rod([(0,-.0830,.1285),(0,-.0925-hook*.9,.1120),(0,tip+.001-hook*.3,.0930-hook)],[.0054,.0050,.0056],.010); c.rod([(0,-.0780,.1240),(0,-.0840,.1100),(0,-.0900,.0950)],[.0070,.0076,.0082],.007); c.ball((0,tip-.0005,.0890-hook*1.4),(.0064*nw,.0074,.0062),.006)
    def skin(p):                           # the nearest point on the face
        p=np.array(p,float)
        for _ in range(8): p=p-grad(c,p[None])[0]*field(c,p[None])[0]
        return p
    for s in (-1,1):
        c.ball((s*.0086*nw,-.0955,.0855-hook*.4),(.0050,.0084,.0057),.006); c.ball((s*.0050*nw,-.1015,.0800-hook*.6),(.0027,.0054,.0028),.002,Euler((0,radians(s*18),0)),True)
        c.ball((s*EX,EY-.0008,EZ-.0006),(ER+.0024,ER+.0014,ER+.0006),.0055)                                                                    # the eye under its lid, sunk
        # the lids: shut for good. The upper one comes down far, and meets the lower in a soft curve
        lid=[(s*(EX-.0158),-.0795,EZ-.0026),(s*(EX-.0085),-.0872,EZ-.0068),(s*EX,-.0892,EZ-.0086),(s*(EX+.0090),-.0850,EZ-.0074),(s*(EX+.0165),-.0745,EZ-.0034)]
        c.rod([tuple(A3(*p)+A3(0,.0006,.0016)) for p in lid],[.0013,.0021,.0024,.0021,.0013],.0045); c.rod([tuple(A3(*p)+A3(0,.0010,-.0020)) for p in lid],[.0010,.0014,.0016,.0014,.0010],.0050)
        c.rod([skin(p) for p in lid],[.0003,.0006,.0007,.0006,.0003],.0016,True)
        c.rod([(s*(EX-.0150),-.0815,EZ+.0042),(s*(EX-.004),-.0880,EZ+.0098),(s*(EX+.0110),-.0830,EZ+.0092),(s*(EX+.0185),-.0720,EZ+.0030)],[.0005,.0010,.0011,.0006],.0040,True)      # fold over the lid
        c.rod([(s*(EX-.0130),-.0815,EZ-.0110),(s*(EX-.002),-.0835,EZ-.0172),(s*(EX+.0130),-.0745,EZ-.0140)],[.0006,.0012,.0006],.0060,True)                                      # the bag under it
        k=.5+old; c.rod([skin(q) for q in ((s*.0135*nw,-.0945,.0815),(s*.0225,-.0880,.0690-g*.2),(s*.0268,-.0860,.0520-g*.6),(s*.0262,-.0860,.0420-g*.9))],[.0009*k,.0015*k,.0011*k,.0004],.0070,True)
    m=.0570; u=lips; lo=m-g                # lips, fallen a little apart
    top=[(-.0215,-.0790,m-.0010-g*.35),(-.0115,-.0898,m+.0044),(-.0032,-.0942,m+.0060),(0,-.0934,m+.0050),(.0032,-.0942,m+.0060),(.0115,-.0898,m+.0044),(.0215,-.0790,m-.0010-g*.35)]
    bot=[(-.0210,-.0785,lo-.0010+g*.5),(-.0100,-.0882,lo-.0056),(0,-.0912,lo-.0070),(.0100,-.0882,lo-.0056),(.0210,-.0785,lo-.0010+g*.5)]
    c.rod(top,[.0018,.0026+.0014*u,.0030+.0016*u,.0029+.0015*u,.0030+.0016*u,.0026+.0014*u,.0018],.005); c.rod(bot,[.0020,.0030+.0018*u,.0036+.0022*u,.0030+.0018*u,.0020],.005)
    if g>.01: c.ball((0,-.0790,(m+lo)/2+.0003),(.0158,.0330,g*.50+.0010),.0040,cut=True)
    else: c.rod([(-.0205,-.0850,m-.0012-g*.4),(-.0100,-.0940,m-.0006-g*.45),(0,-.0975,m-.0002-g*.5),(.0100,-.0940,m-.0006-g*.45),(.0205,-.0850,m-.0012-g*.4)],[.0005,.0009+g*.36,.0011+g*.46,.0009+g*.36,.0005],.0018,True)
    c.rod([(0,-.0955,.0690),(0,-.0955,.0775)],[.0016,.0011],.005,True); c.rod([skin(q) for q in ((-.011,-.0900,.0405-g),(0,-.0900,.0395-g),(.011,-.0900,.0405-g))],[.0008,.0014,.0008],.008,True)
    if old>.3:                             # what years have cut: forehead, beside the eyes, over the lips
        for i,z in enumerate((.1500,.1580,.1670,.1760)): w=.040-.005*i; X=np.linspace(-w,w,13)+R.uniform(-.004,.004); c.rod([skin((x,-.080,z+.0022*np.sin(x*80+i)+.0005*R.uniform(-1,1))) for x in X],[(.0006*old+.0001)*(1-abs(j/6-1)**2.5)+.00005 for j in range(13)],.0055,True)
        for s in (-1,1):
            for a in (-.35,.05,.45): p=A3(s*(EX+.0215),-.066,EZ-.0015); c.rod([skin(p+A3(s*t,.3*t,a*t)) for t in (0,.006,.013)],[.0007*old,.0006*old,.0002],.003,True)
            c.rod([skin((s*.0060,-.085,.129)),skin((s*.0068,-.086,.139)),skin((s*.0055,-.086,.145))],[.0001,.0004*old,.0001],.0060,True)
        if g<.01: [c.rod([skin((x,-.093,m+.0085)),skin((x*1.12,-.092,m+.0140))],[.0006*old,.0002],.002,True) for x in np.linspace(-.016,.016,8)]
    c.rough(.017,.0007,5+seed); c.rough(.0050,.0003,16+seed); c.rough(.0022,.00013,26+seed)
    for _ in range(22): a=R.uniform(-.055,.055),R.uniform(.02,.215); c.ball(skin((a[0],-.07,a[1])),R.uniform(.0004,.0012),.0004,cut=True)          # bubbles in the plaster
    # a rolled, uneven rim where the plaster stopped, then flat behind
    x,y,z=(c.lo[i]+c.h*np.arange(c.n[i],dtype=np.float32) for i in range(3)); y=y[None,:,None]; e=.0035*np.sin(z*95+seed)[None,None,:]+.0022*np.sin(x*140+seed*2)[:,None,None]
    c.d=np.maximum(c.d,y-BACK+e); low=.0060-g; c.d=np.maximum(c.d,low+.004*np.sin(x*120+seed)[:,None,None]-z[None,None,:]); return c
def mask_paint(c,P,N,k):                   # old plaster: yellowed, sooty from the fire under it, black in every fold, with brown that has run out from under the lids
    x,y,z=P.T; ax=np.abs(x); s=k['seed']*10; g=k['gape']; deep=hollow(c,P,N,.0075); fine=hollow(c,P,N,.0022); b=fb(P,.045,11+s); m=fb(P,.012,21+s); q=fb(P,.0035,31+s,3)
    col=lay(np.tile([.700,.665,.580],(len(P),1)),(.560,.500,.395),ss(.42,.68,b)*.8); col=lay(col,(.800,.775,.700),ss(.50,.72,fb(P,.022,41+s))*.45)
    col=lay(col,(.285,.255,.225),ss(.30,1,-N[:,2]*.9+.55*b)*.45)                                                                  # soot settles where it rises
    col=lay(col,(.200,.170,.140),ss(.18,.85,deep)*.72); col=lay(col,(.085,.068,.056),ss(.30,.95,fine)*.85)
    dx=ax-EX; d=EZ-.0085-z; run_=0
    for i,(x0,w,l,sg) in enumerate(((.022,.0017,.046,-1),(.033,.0024,.070,-1),(.027,.0020,.058,1),(.036,.0014,.034,1))): wob=.0022*np.sin(z*230+i*2+s)+d*.05; run_=np.maximum(run_,(1-ss(w*.4,w,np.abs(x*sg-x0-wob)+.0010*(q-.5)))*ss(-.001,.003,d)*(1-ss(l*.6,l,d))*(.45+.55*m))
    col=lay(col,(.215,.120,.070),run_*(y<-.05)*.72); col=lay(col,(.150,.095,.065),(y<-.05)*(1-ss(.5,1.25,np.hypot(dx/.0180,(z-EZ+.004)/.0120)))*.42)
    lip=(y<-.07)*(ax<.024)*(1-ss(.006,.011,np.minimum(np.abs(z-.0585),np.abs(z-.0560+g+.004)))); col=lay(col,(.330,.240,.190),lip*.40); col=lay(col,(.030,.022,.020),(1-ss(.86,1.02,np.hypot(x/.0160,(z-.0570+g/2)/(g/2+.0005))))*ss(-.0865,-.0780,y)*(y<-.02)*(g>.01))
    cr=(1-ss(.0,.009,np.abs(fb(P,.060,61+s,3)-.5)))*ss(.56,.66,fb(P,.05,71+s,2)); col=lay(col,(.150,.125,.105),cr*.22); chip=ss(.735,.75,fb(P,.013,81+s,3)); col=lay(col,(.840,.820,.760),chip*.55)
    col=lay(col,(.250,.215,.180),ss(-.030,-.010,y)*.55); return np.clip(col*(.88+.24*q)[:,None],0,1),np.clip(.72+.2*(m-.5)-.25*run_,0,1),-.00025*cr-.0006*chip
def faces(size=2048,tris=2200):            # -> name: a light mesh with its place in the picture, its back on y 0, its middle at 0
    jobs=[]
    for n,k in FACES.items():
        c=mask_clay(**k); P,F=raw(c); N=grad(c,P); col,ro,h=mask_paint(c,P,N,k); P=P+N*h[:,None]; jobs.append((n,k,P,F,col,ro,*lighter(P,F,tris+(3200 if k['gape']>.01 else 0)))); print('MASK',n,len(P))
    far=lambda i: A3(i,0,0)*.5; hi=joined([(P+far(i),F,c,r) for i,(_,_,P,F,c,r,_,_) in enumerate(jobs)]); hi=solid('hi',hi[0],hi[1],hi[2],rough=hi[3]); los=[]; pairs=[]
    for i,(n,k,*_,p,f) in enumerate(jobs): lo=solid(n,p+far(i),f,mat=MATS['DeathMask']); lay_flat(lo); L=lo.data.uv_layers.active.data; u=np.empty(len(L)*2); L.foreach_get('uv',u); u=u.reshape(-1,2); u=(u-u.min(0))/(u.max(0)-u.min(0)).max()*.490+A3(.005+.5*(i%2),.005+.5*(i//2)); L.foreach_set('uv',u.astype(np.float32).ravel()); pairs.append((hi,lo)); los.append(lo)
    bake('DeathMask',pairs,size,.0018); bpy.data.objects.remove(hi); out={}
    for i,(o,(n,k,*_)) in enumerate(zip(los,jobs)):
        for v in o.data.vertices: q=v.co-V(far(i)); v.co=V((q.x*k['wide'],q.y-BACK-.004,(q.z-.100)*k['long']))
        o.data.update(); out[n]=o
    return out
