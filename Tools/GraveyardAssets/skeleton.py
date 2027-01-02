# One human skeleton, sculpted bone by bone, painted, baked into one picture (Textures/SkeletonBone*.png) and posed again and again in the storage room.
# Not run by itself: skeletons() in make_models.py loads it, after ghost_woman.py, into a place of its own. It uses her clay, paint and baking. Build only these with ONLY=skeletons
# The bones are made where they are in somebody of 1.73 m who stands with his arms down: metres, feet on z 0, facing -Y, his left is +X. Only left ones are made; the right ones are mirrored.
# They must look real and never funny: right proportions, deep sockets, a thin jaw, earth in every hollow. Don't make the head bigger or the teeth cleaner.
import numpy as np
A3=lambda *p: np.array(p,float)
SKULL=A3(0,.004,1.600)                     # where the head sits on the neck; the skull is made round this point
HIP,KNEE,ANKLE=A3(.092,-.003,.908),A3(.080,.004,.470),A3(.069,.010,.076)
SHO_,ELB,WRI=A3(.152,.028,1.424),A3(.193,.036,1.112),A3(.204,.032,.855)
JAW=A3(0,-.006,.011)+SKULL                 # the jaw turns about this

# ---------------------------------------------------------------- more shapes for the clay
def sheet_(c,a,b,d,r,k=.004,cut=False):     # a thin plate: the triangle a b d, r thick on each side
    a,b,d=(np.array(q,float) for q in (a,b,d)); pad=r+max(k,.006)+2*c.h; w,(x,y,z)=c.window(np.min([a,b,d],0)-pad,np.max([a,b,d],0)+pad); x,y,z=np.broadcast_arrays(x,y,z); P=np.stack([x,y,z],-1)
    ab,bd,da=b-a,d-b,a-d; n=np.cross(ab,d-a); n/=np.linalg.norm(n); e=np.full(x.shape,1e9); ins=np.ones(x.shape,bool)
    for p,u in ((a,ab),(b,bd),(d,da)): q=P-p; t=np.clip(q@u/(u@u),0,1)[...,None]; e=np.minimum(e,((q-u*t)**2).sum(-1)); ins&=(q@np.cross(n,u))>=0
    c.mix(w,(np.where(ins,np.abs((P-a)@n),np.sqrt(e))-r).astype(np.float32),k,cut)
def drum(c,at,rx,ry,h,k=.003,waist=.1,turn=None):      # the body of a vertebra: an upright drum, a little narrower in the middle
    at=np.array(at,float); m=max(rx,ry,h)+.012; w,(x,y,z)=c.window(at-m,at+m); x,y,z=x-at[0],y-at[1],z-at[2]; s=1-waist*(1-np.clip(z/(h/2),-1,1)**2); r=np.sqrt((x/rx)**2+(y/ry)**2)
    a=(r-s)*min(rx,ry); b=np.abs(z)-h/2; c.mix(w,(np.minimum(np.maximum(a,b),0)+np.sqrt(np.maximum(a,0)**2+np.maximum(b,0)**2)-.0012).astype(np.float32),k,False)
def both(f): f(1); f(-1)

# ---------------------------------------------------------------- the head. Measured from the big hole under the skull; the eyes look along -Y
def dental(a,up): return (.0300*np.sin(a),-.0455-.0470*np.cos(a)) if up else (.0285*np.sin(a),-.0455-.0450*np.cos(a))
def cranium():
    c=Clay(SKULL+A3(-.082,-.124,-.036),SKULL+A3(.082,.098,.142),.0009); o=c.lo.copy(); c.lo=c.lo-SKULL; E=lambda *q: Euler([radians(v) for v in q])
    c.ball((0,.010,.062),(.0700,.0740,.0670),.001); c.ball((0,-.044,.070),(.0530,.0560,.0570),.030); c.ball((0,.046,.046),(.0520,.0390,.0450),.025); c.ball((0,-.010,.022),(.040,.060,.020),.020); c.ball((0,-.004,.072),(.0600,.0780,.0615),.030)
    both(lambda s:(c.ball((s*.036,.018,.092),(.030,.034,.028),.030), c.ball((s*.0820,-.056,.036),(.0270,.0300,.0340),.016,cut=True), c.ball((s*.0735,-.020,.052),(.0120,.034,.026),.020,cut=True)))
    # brow and the rim of the sockets
    both(lambda s:(c.rod([(s*.002,-.0975,.0605),(s*.018,-.1000,.0625),(s*.036,-.0955,.0615),(s*.0485,-.0835,.0520),(s*.0525,-.0780,.0380)],[.0070,.0078,.0066,.0056,.0046],.008),
                   c.rod([(s*.0500,-.0790,.0340),(s*.0490,-.0800,.0225),(s*.0430,-.0855,.0150)],[.0062,.0082,.0088],.007), c.rod([(s*.0130,-.0955,.0230),(s*.0270,-.0915,.0175),(s*.0420,-.0850,.0190)],[.0044,.0046,.0054],.006),
                   c.rod([(s*.0095,-.0965,.0560),(s*.0118,-.0965,.0400),(s*.0135,-.0960,.0240),(s*.0150,-.0935,.0060)],[.0050,.0042,.0046,.0070],.006)))
    # cheekbone and arch: thin, and with a gap behind it
    both(lambda s:(c.ball((s*.0470,-.0790,.0165),(.0120,.0085,.0110),.008), [c.rod([(s*.0530,-.0720,.0160+d),(s*.0625,-.0530,.0155+d*.8),(s*.0655,-.0330,.0170+d*.6),(s*.0625,-.0140,.0205+d*.5),(s*.0570,-.0020,.0235)],[.0042,.0027,.0024,.0027,.0040],.005) for d in (-.0032,.0032)]))
    # upper jaw: two pillars, a hollow cheek, roots under the bone
    c.ball((0,-.072,.006),(.0300,.0210,.0220),.012); A=[radians(a) for a in range(-100,101,10)]
    c.rod([(*dental(a,1),-.0090) for a in A],.0062,.006); c.rod([(*(np.array(dental(a,1))*.97),-.0150) for a in A],.0052,.004); c.ball((0,-.060,-.021),(.0200,.0330,.0115),.005,cut=True)
    both(lambda s:(c.ball((s*.0265,-.1010,.0045),(.0100,.0085,.0115),.007,cut=True), c.ball((s*.0500,-.0700,-.0040),(.0120,.0130,.0110),.006,cut=True), c.ball((s*.0230,-.0520,.0020),(.0110,.0130,.0150),.008)))
    for a in ROOTS: x,y=dental(a,1); n=V((x/.030**2,(y+.0455)/.047**2,0)).normalized(); c.rod([(x+n.x*.0030,y+n.y*.0030,-.0165),(x*.99+n.x*.0026,y+n.y*.0026,-.0020)],[.0036,.0020],.003)
    for a in ROOTS: x,y=dental(a,1); n=V((x/.030**2,(y+.0455)/.047**2,0)).normalized(); q=min(1,abs(a)/1.0); c.rod([(x+n.x*.0012,y+n.y*.0012,-.0240),(x+n.x*.0012,y+n.y*.0012,-.0175)],[.0026+.0010*q,.0022],.0012,True)     # the bone has drawn back from the teeth
    # nose
    c.rod([(0,-.0990,.0560),(0,-.1040,.0460),(0,-.1095,.0365),(0,-.1125,.0310)],[.0056,.0046,.0040,.0032],.006); both(lambda s:c.rod([(s*.0045,-.0990,.0520),(s*.0075,-.1010,.0370)],[.0040,.0030],.005))
    c.ball((0,-.104,.0130),(.0118,.0420,.0112),.0025,cut=True); c.ball((0,-.104,.0250),(.0068,.0360,.0110),.0035,cut=True); both(lambda s:c.ball((s*.0052,-.104,.0075),(.0074,.0420,.0070),.002,cut=True))
    c.rod([(0,-.0920,-.0005),(0,-.0990,.0015)],[.0022,.0009],.002); [c.rod([(0,y,.000),(.0012,y+.004,.034)],.0009,.0015) for y in np.arange(-.0860,-.0640,.0022)]
    both(lambda s:[c.rod([(s*.0110,y,.0130),(s*.0065,y,.0095)],[.0022,.0014],.002) for y in np.arange(-.0860,-.0660,.0025)])
    # the sockets: square at the rim, a cone behind it, two slits at the bottom
    both(lambda s:(c.ball((s*.0315,-.0935,.0385),(.0186,.0330,.0158),.0035,E(0,-s*9,s*14),True), c.ball((s*.0270,-.0935,.0420),(.0135,.0300,.0135),.004,cut=True), c.ball((s*.0365,-.0910,.0345),(.0135,.0300,.0135),.004,cut=True), c.ball((s*.0245,-.0650,.0385),(.0105,.0260,.0100),.006,E(0,0,s*18),True),
                   c.rod([(s*.0190,-.0450,.0400),(s*.0270,-.0520,.0450)],[.0042,.0024],.002,True), c.rod([(s*.0270,-.0560,.0270),(s*.0400,-.0740,.0250)],[.0022,.0018],.002,True), c.rod([(s*.0270,-.105,.0095),(s*.0270,-.086,.0110)],.0017,.001,True)))
    both(lambda s:(sheet_(c,(s*.0505,-.0785,.0540),(s*.0490,-.0785,.0200),(s*.0330,-.0480,.0330),.0015,.004), sheet_(c,(s*.0505,-.0785,.0540),(s*.0330,-.0480,.0330),(s*.0360,-.0500,.0560),.0015,.004)))
    # behind the ear, the ear itself, and underneath
    both(lambda s:(c.rod([(s*.0530,.0060,.0250),(s*.0520,.0110,.0040),(s*.0490,.0090,-.0130)],[.0130,.0110,.0060],.010), c.rod([(s*.0780,.0000,.0190),(s*.0420,.0000,.0190)],[.0050,.0036],.002,True), c.rod([(s*.0510,-.0050,.0160),(s*.0490,-.0090,-.0080)],[.0030,.0012],.003),
                   c.rod([(s*.0110,-.0060,.0000),(s*.0130,.0060,-.0015)],.0052,.004), c.rod([(s*.0190,-.0440,.0060),(s*.0220,-.0450,-.0140)],[.0042,.0016],.004), c.ball((s*.0300,-.0300,.0020),(.010,.018,.010),.008,cut=True)))
    c.ball((0,.007,-.004),(.0150,.0180,.0160),.003,cut=True); c.ball((0,.0820,.0320),(.011,.0065,.0060),.010); both(lambda s:c.rod([(0,.0800,.0320),(s*.028,.0720,.0360),(s*.048,.0420,.0280)],.0026,.008))
    both(lambda s:c.rod([(s*.0490,-.0800,.0560),(s*.0500,-.0640,.0820),(s*.0560,-.0240,.1000),(s*.0620,.0180,.0920),(s*.0620,.0420,.0660)],.0016,.010))       # the line where the chewing muscle began
    c.rough(.024,.0012,5); c.rough(.006,.00045,6); c.lo=o; return c
ROOTS=[]
def teeth_(up,gone=()):                     # long in the root, brown at the neck, worn at the edge. Returns loose points and faces
    R=random.Random(71 if up else 72); wide=(8.3,6.6,7.6,7.0,6.8,9.8,9.4,8.4) if up else (5.3,5.8,6.8,7.0,7.1,10.6,10.2,9.8); P_,F_,hue,at=[],[],[],[]
    for s in (1,-1):
        a=0
        for i,w in enumerate(wide):
            w*=.00092; mid=a; step=.0005
            while True:                     # walk round the arch by the tooth's own width
                x0,y0=dental(a,up); x1,y1=dental(a+step/.04,up); d=math.hypot(x1-x0,y1-y0); mid=a if d and False else mid; a+=step/.04; w-=d
                if w<=0: break
            m_=(mid+a)/2 if i else a/2; at.append(s*m_)
            if (s,i) in gone: a+=.012; continue
            x,y=dental(m_,up); w=wide[i]*.00092; n=V((s*x/.030**2,(y+.0455)/.047**2,0)).normalized(); t=V((-n.y,n.x,0)); z0=-.0150 if up else -.0440; crown=(.0108,.0100,.0114,.0086,.0082,.0076,.0070,.0064)[i]*R.uniform(.90,1.02); down=-1 if up else 1; deep=(.0030,.0030,.0036,.0042,.0042,.0050,.0050,.0046)[i]; lean=R.uniform(-.05,.05); out=R.uniform(-.0005,.0005); flat=i<3; k0=len(P_); N=10
            rings=((-.0035,.58,.62),(.0012,.66,.74),(.0030,.80,.94),(.0058,.97,1.0),(.0082,1.0,.80 if flat else 1.0),(.0040+crown-.0006,.95 if i!=2 else .62,.36 if flat else .90),(.0040+crown,.84 if i!=2 else .34,.20 if flat else .62))
            for h,ww,dd in rings:
                h=min(h,.0040+crown)
                for j in range(N): b=2*pi*j/N; cu=lambda v: math.copysign(abs(v)**.75,v); P_.append(V((s*x,y,z0))+n*(.0008+out+cu(math.sin(b))*deep*dd)+t*(cu(math.cos(b))*w*.535*ww+lean*h)+V((0,0,down*h))); hue.append(h)
            F_+=[[k0+q*N+j,k0+q*N+(j+1)%N,k0+(q+1)*N+(j+1)%N,k0+(q+1)*N+j] for q in range(len(rings)-1) for j in range(N)]; top=k0+(len(rings)-1)*N; P_.append(sum((P_[top+j] for j in range(N)),V())/N+V((0,0,-down*(.0004 if flat else .0009)))); hue.append(.014); F_+=[[top+j,top+(j+1)%N,len(P_)-1] for j in range(N)]
    return np.array([tuple(p) for p in P_])+SKULL,F_,np.array(hue),at
def mandible():
    c=Clay(SKULL+A3(-.072,-.108,-.078),SKULL+A3(.072,.014,.026),.0009); o=c.lo.copy(); c.lo=c.lo-SKULL
    both(lambda s:([c.rod([(0,-.0880,-.0565+d),(s*.0160,-.0845,-.0570+d),(s*.0300,-.0690,-.0555+d),(s*.0385,-.0480,-.0530+d),(s*.0455,-.0270,-.0470+d)],[.0068,.0062,.0054,.0052,.0050],.006) for d in (-.0045,.0040)],
                   c.rod([(s*.0460,-.0230,-.0480),(s*.0490,-.0120,-.0300),(s*.0510,-.0080,-.0080),(s*.0525,-.0065,.0060)],[.0050,.0044,.0040,.0042],.006), c.rod([(s*.0410,-.0480,-.0440),(s*.0455,-.0410,-.0220),(s*.0475,-.0390,-.0040),(s*.0480,-.0370,.0110)],[.0046,.0036,.0030,.0018],.006),
                   sheet_(c,(s*.0440,-.0440,-.0460),(s*.0465,-.0180,-.0440),(s*.0500,-.0090,-.0060),.0026,.005), sheet_(c,(s*.0440,-.0440,-.0460),(s*.0475,-.0390,-.0020),(s*.0500,-.0090,-.0060),.0026,.005), c.rod([(s*.0450,-.0330,-.0440),(s*.0478,-.0250,-.0120)],.0034,.006),
                   c.ball((s*.0530,-.0065,.0105),(.0092,.0042,.0044),.004), c.rod([(s*.0200,-.0900,-.0480),(s*.0200,-.0760,-.0480)],.0016,.001,True), c.ball((s*.0120,-.0895,-.0630),(.0070,.0045,.0045),.006)))
    A=[radians(a) for a in range(-98,99,7)]; c.rod([(*dental(a,0),-.0490) for a in A],.0056,.005); c.rod([(*dental(a,0),-.0440) for a in A],.0046,.003); c.ball((0,-.0925,-.0600),(.0100,.0050,.0070),.007)
    for a in ROOTS2:
        x,y=dental(a,0); n=V((x/.0285**2,(y+.0455)/.045**2,0)).normalized(); c.rod([(x+n.x*.0026,y+n.y*.0026,-.0430),(x+n.x*.0022,y+n.y*.0022,-.0550)],[.0032,.0018],.003)
    for a in ROOTS2: x,y=dental(a,0); n=V((x/.0285**2,(y+.0455)/.045**2,0)).normalized(); c.rod([(x+n.x*.0010,y+n.y*.0010,-.0350),(x+n.x*.0010,y+n.y*.0010,-.0415)],[.0026,.0020],.0012,True)
    c.rough(.020,.0008,15); c.rough(.006,.0004,16); c.lo=o; return c
ROOTS2=[]

# ---------------------------------------------------------------- the back. Each one is made round the middle of its own body, and placed by SPINE
def vertebra(kind):
    if kind=='L':
        c=Clay((-.050,-.030,-.030),(.050,.075,.030),.0009); drum(c,(0,0,0),.0235,.0165,.0265,.003,.12); both(lambda s:(c.rod([(s*.0140,.0100,.0060),(s*.0165,.0240,.0040)],[.0062,.0056],.004), c.rod([(s*.0165,.0250,.0030),(s*.0280,.0300,.0040),(s*.0420,.0330,.0060)],[.0052,.0036,.0034],.004), c.rod([(s*.0160,.0270,.0160),(s*.0130,.0320,-.0170)],[.0054,.0056],.005), c.rod([(s*.0140,.0300,.0000),(0,.0400,-.0040)],[.0052,.0050],.004)))
        sheet_(c,(0,.0380,.0060),(0,.0380,-.0120),(0,.0640,-.0100),.0026,.004); sheet_(c,(0,.0380,.0060),(0,.0640,.0020),(0,.0640,-.0100),.0026,.004); c.rod([(0,.0650,.0030),(0,.0650,-.0110)],.0036,.003)
    if kind=='T':
        c=Clay((-.042,-.024,-.046),(.042,.066,.024),.0008); drum(c,(0,0,0),.0155,.0140,.0200,.003,.10); both(lambda s:(c.rod([(s*.0090,.0090,.0040),(s*.0115,.0200,.0040)],[.0046,.0042],.003), c.rod([(s*.0115,.0210,.0040),(s*.0220,.0280,.0060),(s*.0320,.0340,.0080)],[.0046,.0036,.0046],.004), c.rod([(s*.0100,.0230,.0130),(s*.0090,.0250,-.0120)],[.0036,.0038],.004), c.rod([(s*.0095,.0240,.0000),(0,.0310,-.0040)],[.0042,.0042],.004), c.ball((s*.0150,.0090,.0070),(.0040,.0040,.0040),.003)))
        sheet_(c,(0,.0290,.0020),(0,.0290,-.0110),(0,.0540,-.0300),.0020,.004); c.rod([(0,.0310,-.0030),(0,.0560,-.0320)],[.0030,.0030],.003)
    if kind=='C':
        c=Clay((-.034,-.018,-.016),(.034,.046,.016),.0007); drum(c,(0,0,0),.0115,.0082,.0125,.002,.10); both(lambda s:(c.rod([(s*.0090,-.0010,.0060),(s*.0110,.0020,.0085)],.0024,.002), c.rod([(s*.0100,-.0030,-.0010),(s*.0180,-.0020,-.0025),(s*.0240,.0010,-.0035)],[.0032,.0024,.0028],.002), c.rod([(s*.0100,.0080,.0010),(s*.0170,.0090,-.0010),(s*.0240,.0050,-.0035)],[.0036,.0026,.0028],.002),
                   c.rod([(s*.0175,.0130,.0065),(s*.0170,.0155,-.0065)],[.0046,.0048],.003), c.rod([(s*.0160,.0160,.0000),(0,.0250,-.0010)],[.0034,.0034],.003), c.rod([(0,.0250,-.0010),(s*.0020,.0330,-.0030),(s*.0048,.0380,-.0050)],[.0036,.0030,.0026],.002)))
    c.rough(.010,.0007,40+ord(kind)); return c
SPINE=[]                                   # (name, kind, where, how big, how far it leans back): from the lowest one up
def _spine():
    L=[(0,.013,1.038),(0,.006,1.074),(0,.004,1.110),(0,.006,1.145),(0,.012,1.179)]; T=[(0,.020,1.2105),(0,.028,1.2395),(0,.036,1.2675),(0,.043,1.2940),(0,.049,1.3195),(0,.053,1.3440),(0,.055,1.3675),(0,.055,1.3900),(0,.053,1.4115),(0,.049,1.4320),(0,.043,1.4515),(0,.036,1.4700)]; C=[(0,.028,1.4880),(0,.021,1.5050),(0,.015,1.5215),(0,.010,1.5375),(0,.007,1.5530),(0,.006,1.5685),(0,.006,1.5840)]
    P=[*L,*T,*C]
    for i,p in enumerate(P):
        a,b=A3(*P[max(i-1,0)]),A3(*P[min(i+1,len(P)-1)]); d=b-a; k='L' if i<5 else 'T' if i<17 else 'C'; n=(i+1 if i<5 else i-4 if i<17 else i-16); s=(1.03,1.02,1.0,.97,.94)[n-1] if k=='L' else 1.20-.030*(n-1) if k=='T' else (1.08,1.02,.98,.96,.95,1.0,1.12)[n-1]
        SPINE.append((f'{k}{6-n if k=="L" else 13-n if k=="T" else 8-n}',k,A3(*p),s,math.atan2(d[1],d[2])))
_spine()
def vert_at(i): _,_,p,s,a=SPINE[i]; return p,np.array(Matrix.Rotation(-a,3,'X'))*s

# ---------------------------------------------------------------- ribs: how far out, how deep, how far down in front, and where each one stops (degrees round from the back)
RIBS=[(.056,.062,.030,138),(.083,.094,.040,145),(.102,.120,.048,147),(.114,.139,.054,147),(.123,.153,.060,146),(.129,.162,.068,144),(.132,.165,.078,141),(.132,.160,.084,134),(.129,.148,.084,126),(.121,.130,.076,116),(.106,.108,.060,92),(.080,.080,.045,66)]
def rib_way(i,n=26):                        # i: 1 to 12
    w,d,drop,end=RIBS[i-1]; k=5+12-i; p,_=vert_at(k); q=[]; back=.024; cy=p[1]-d/2+back+.006; b=d/2+.004
    for j in range(n):
        t=j/(n-1); a=radians(8+(end-8)*t**.92); x=w*math.sin(a)**.82; y=cy+b*math.cos(a)*(1+.10*(a<pi/2)); z=p[2]+.006-drop*ss(.02,1.0,t)*(.55+.45*t)-.010*math.sin(pi*t)*(i>2)
        if t<.14: f=ss(0,.14,t); x=(.016 if i>1 else .018)*(1-f)+x*f; y=(p[1]+.010)*(1-f)+y*f; z=(p[2]+.008)*(1-f)+z*f
        q.append((x,y,z))
    return q
def rib(i):
    q=rib_way(i); lo,hi=np.min(q,0)-.012,np.max(q,0)+.012; c=Clay(lo,hi,.0011); n=len(q); flat=.0044 if i>1 else .0020; hgt=lambda j: flat*(.45 if j<2 else 1)
    for d in (-1,0,1): c.rod([(x+(.0030*d if i==1 else 0),y,z+d*hgt(j)) for j,(x,y,z) in enumerate(q)],[(.0052 if j==0 else .0034 if j<3 else .0036 if j<n-2 else .0042) for j in range(n)],.003)
    a=q[4]; c.ball((a[0],a[1]+.003,a[2]),(.0052,.0045,.0060),.005); c.rough(.012,.0007,60+i); return c
FRONT=lambda t: A3(0,-.082-.030*t+.006*t*t,1.414-.168*t)      # down the breastbone, 0 to 1
def sternum():
    c=Clay((-.040,-.130,1.225),(.040,-.060,1.430),.0010)
    for t0,t1,w0,w1 in ((.00,.14,.0240,.0250),(.14,.27,.0250,.0130),(.29,.60,.0120,.0175),(.60,.80,.0175,.0155),(.80,.90,.0155,.0060),(.90,1.0,.0060,.0030)):
        a,b=FRONT(t0),FRONT(t1); q=[a+A3(-w0,0,0),a+A3(w0,0,0),b+A3(w1,0,0),b+A3(-w1,0,0)]; sheet_(c,q[0],q[1],q[2],.0042,.003); sheet_(c,q[0],q[2],q[3],.0042,.003)
    c.ball(FRONT(-.03)+A3(0,0,.004),(.0120,.012,.0085),.004,cut=True); both(lambda s:c.ball(FRONT(0)+A3(s*.0240,0,.004),(.0060,.0060,.0060),.004))
    c.rough(.012,.0009,80); return c
def clavicle():
    c=Clay((.012,-.095,1.405),(.180,.030,1.470),.0010); c.rod([(.0270,-.0800,1.4230),(.0500,-.0770,1.4290),(.0800,-.0580,1.4370),(.1100,-.0280,1.4440),(.1350,-.0060,1.4500),(.1540,-.0020,1.4530)],[.0098,.0066,.0056,.0056,.0060,.0060],.004); c.rod([(.1180,-.0200,1.4460),(.1560,.0020,1.4530)],[.0050,.0064],.004); c.rough(.012,.0008,81); return c
def scapula():
    g=SHO_+A3(-.014,.006,-.004); s,i=A3(.0720,.0860,1.4780),A3(.0920,.1000,1.3080); m_=A3(.0660,.0920,1.4300); c=Clay((.040,-.012,1.285),(.195,.118,1.495),.0010)
    sheet_(c,g,s,m_,.0016,.003); sheet_(c,g,m_,i,.0016,.003); c.rod([s,m_,i],[.0026,.0030,.0042],.004); c.rod([i,A3(.1180,.0640,1.3680),g+A3(-.004,.004,-.016)],[.0046,.0040,.0060],.005); c.rod([s,A3(.1000,.0640,1.4700),g+A3(-.006,0,.016)],[.0024,.0020,.0040],.004)
    c.ball(g,(.0080,.0150,.0200),.006); c.ball(SHO_+A3(.008,-.002,0),.0232,.002,cut=True)
    r,a=A3(.0680,.0950,1.4440),A3(.1560,.0560,1.4560); sheet_(c,r,g+A3(-.020,.012,.010),a,.0018,.004); c.rod([r,A3(.1100,.0850,1.4560),a],[.0030,.0042,.0050],.004); c.rod([a,A3(.1720,.0380,1.4560),A3(.1680,.0140,1.4560)],[.0060,.0072,.0056],.004); c.rod([g+A3(-.006,-.004,.018),g+A3(-.006,-.022,.026),g+A3(.004,-.034,.018)],[.0066,.0054,.0042],.004)
    c.rough(.016,.0007,82); return c

# ---------------------------------------------------------------- arms and legs
def humerus():
    c=Clay((.118,-.010,1.085),(.240,.075,1.462),.0011); c.ball(SHO_,(.0215,.0220,.0222),.001); c.rod([SHO_+A3(.006,.001,-.006),(.1660,.0290,1.4040)],[.0170,.0140],.008); c.ball((.1730,.0240,1.4190),(.0110,.0150,.0160),.008); c.ball((.1600,.0090,1.4130),(.0070,.0060,.0110),.006); c.rod([(.1670,.0050,1.4220),(.1690,.0090,1.3800)],[.0026,.0016],.003,True)
    c.rod([(.1660,.0290,1.4060),(.1700,.0310,1.3500),(.1780,.0330,1.2500),(.1860,.0350,1.1700),(.1900,.0360,1.1350)],[.0140,.0112,.0098,.0098,.0100],.010); c.rod([(.1780,.0250,1.3300),(.1830,.0250,1.2800)],[.0060,.0040],.008)
    c.rod([(.1880,.0360,1.1700),(.1640,.0370,1.1210)],[.0060,.0062],.008); c.rod([(.1900,.0360,1.1650),(.2200,.0350,1.1220)],[.0055,.0060],.008); c.rod([(.1680,.0370,1.1200),(.2160,.0350,1.1200)],.0074,.006); c.rod([(.1740,.0320,1.1120),(.1860,.0320,1.1140),(.1960,.0320,1.1120)],[.0110,.0076,.0096],.003); c.ball((.2080,.0300,1.1130),(.0100,.0105,.0105),.003)
    c.ball((.1870,.0520,1.1290),(.0110,.0100,.0110),.004,cut=True); c.ball((.1870,.0230,1.1310),(.0090,.0060,.0070),.004,cut=True); c.rough(.014,.0008,83); return c
def ulna():
    c=Clay((.160,.008,.845),(.214,.070,1.140),.0010); c.rod([(.1860,.0490,1.1230),(.1860,.0480,1.1000),(.1870,.0420,1.0700),(.1900,.0380,.9800),(.1900,.0360,.9000),(.1890,.0350,.8740)],[.0102,.0105,.0088,.0066,.0054,.0060],.006); c.rod([(.1860,.0420,1.0960),(.1860,.0250,1.0950)],[.0090,.0062],.005); c.rod([(.1630,.0320,1.1125),(.2100,.0320,1.1125)],.0112,.002,True); c.ball((.1890,.0350,.8700),(.0078,.0078,.0070),.004); c.rod([(.1860,.0410,.8700),(.1850,.0430,.8620)],[.0030,.0018],.003); c.rough(.014,.0007,84); return c
def radius():
    c=Clay((.180,.006,.840),(.236,.056,1.112),.0010); drum(c,(.2080,.0300,1.0960),.0104,.0104,.0070,.002,0); c.ball((.2080,.0300,1.1030),(.0080,.0080,.0038),.003,cut=True); c.rod([(.2080,.0300,1.0920),(.2070,.0300,1.0780),(.2060,.0300,1.0650),(.2120,.0280,.9800),(.2110,.0290,.9100),(.2085,.0300,.8820)],[.0066,.0062,.0074,.0064,.0070,.0096],.006); c.ball((.2010,.0280,1.0640),(.0050,.0055,.0090),.005); c.ball((.2070,.0300,.8730),(.0146,.0096,.0105),.006); c.rod([(.2170,.0300,.8700),(.2190,.0290,.8580)],[.0052,.0030],.004); c.ball((.2040,.0300,.8560),(.0120,.0075,.0055),.003,cut=True); c.rough(.014,.0007,85); return c
def palm_():                                # of his right hand, in its own axes: x to the fingers, y to the thumb, z out of the back
    c=Clay((-.012,-.050,-.022),(.106,.040,.022),.0008)
    for p,r in (((.004,.0120,.000),(.0078,.0085,.0078)),((.003,-.0010,.001),(.0072,.0070,.0078)),((.005,-.0125,-.001),(.0068,.0068,.0068)),((.006,-.0150,-.008),(.0048,.0050,.0048)),((.017,.0190,-.004),(.0072,.0062,.0070)),((.018,.0095,-.001),(.0066,.0058,.0072)),((.018,-.0010,.001),(.0084,.0060,.0080)),((.018,-.0130,-.001),(.0076,.0064,.0078)),((.017,-.0140,-.009),(.0045,.0035,.0055))): c.ball(p,r,.0008)
    for (x,y,z),b,r in zip(MAN.K,(.0110,.0020,-.0075,-.0165),(.0052,.0054,.0048,.0045)): a=A3(.0290,b,.0005); e=A3(x,y,z); m_=(a+e)/2+A3(0,0,.0015); c.rod([a,a*.75+e*.25+A3(0,0,.001),m_,a*.2+e*.8,e-A3(.004,0,0)],[r*1.12,r*.74,r*.62,r*.78,r*1.02],.002); c.ball(e-A3(.003,0,0),(r*1.15,r*1.12,r*1.2),.002)
    c.rough(.008,.0005,86); return c
def phalanx(tip):                           # 0.1 long, to be made shorter: from the joint at 0 along x
    c=Clay((-.014,-.017,-.016),(.114,.017,.016),.0011); R_=[(.000,.0100),(.010,.0096),(.030,.0068),(.060,.0060),(.085,.0072),(.096,.0080)] if not tip else [(.000,.0104),(.014,.0092),(.040,.0058),(.070,.0046),(.088,.0060),(.094,.0050)]
    c.rod([(x,0,.0018*math.sin(pi*x/.1)) for x,_ in R_],[r for _,r in R_],.004); both(lambda s:(c.ball((.004,s*.0060,-.001),.0072,.004), None if tip else c.ball((.095,s*.0046,-.0015),.0064,.003), c.ball((.090,s*.0050,0),(.0080,.0060,.0035),.003) if tip else None)); c.rough(.020,.0012,87+tip); return c
def hipbone():
    h=HIP; c=Clay((.000,-.085,.805),(.168,.110,1.085),.0012); K=[A3(.1230,-.0520,1.0120),A3(.1380,-.0340,1.0420),A3(.1440,-.0060,1.0600),A3(.1410,.0200,1.0660),A3(.1240,.0450,1.0600),A3(.0900,.0680,1.0440),A3(.0560,.0800,1.0160)]; f=A3(.0960,.0060,.9480)
    for a,b in zip(K,K[1:]): sheet_(c,f,a,b,.0024,.006)
    c.rod(K,[.0056,.0060,.0066,.0076,.0062,.0058,.0074],.005); c.rod([K[0],A3(.1160,-.0420,.9840),A3(.1080,-.0330,.9600),h+A3(.006,-.016,.024)],[.0062,.0056,.0076,.0120],.006); q=A3(.0520,.0720,.9860); sheet_(c,f,K[-1],q,.0040,.006); c.rod([K[-1],q,A3(.0720,.0520,.9600),A3(.0780,.0300,.9400)],[.0080,.0072,.0080,.0120],.008)
    c.ball(A3(.0620,.0560,1.0040),(.0080,.0200,.0240),.010)
    c.ball(h+A3(-.010,0,.002),(.0240,.0300,.0300),.012); c.rod([h+A3(.006,.024,.014),h+A3(.008,.026,-.012),h+A3(-.004,.012,-.028)],[.0080,.0084,.0070],.006); c.ball(h,.0262,.002,cut=True); c.ball(h+A3(.030,-.008,-.006),(.0300,.0250,.0262),.003,cut=True)
    c.rod([A3(.0780,.0180,.8900),A3(.0740,.0320,.8600),A3(.0640,.0340,.8360),A3(.0580,.0260,.8280)],[.0150,.0130,.0150,.0120],.008); c.rod([A3(.0720,.0340,.9040),A3(.0580,.0460,.9040)],[.0070,.0020],.005); c.rod([A3(.0560,.0200,.8260),A3(.0340,-.0160,.8420),A3(.0150,-.0420,.8660)],[.0078,.0056,.0066],.005); c.rod([h+A3(-.014,-.014,.004),A3(.0480,-.0460,.9180),A3(.0180,-.0580,.9040)],[.0110,.0076,.0086],.006); c.ball((.0100,-.0530,.8860),(.0072,.0080,.0190),.005); c.rough(.018,.0011,90); return c
def sacrum():
    c=Clay((-.068,.000,.865),(.068,.100,1.045),.0011); W_=[(A3(0,.0220,1.0120),.050,.0100),(A3(0,.0460,.9860),.046,.0095),(A3(0,.0600,.9600),.034,.0080),(A3(0,.0640,.9350),.024,.0070),(A3(0,.0580,.9120),.013,.0055)]
    for (a,wa,ra),(b,wb,rb) in zip(W_,W_[1:]): q=[a+A3(-wa,.006,0),a+A3(wa,.006,0),b+A3(wb,.002,0),b+A3(-wb,.002,0)]; sheet_(c,q[0],q[1],q[2],rb,.006); sheet_(c,q[0],q[2],q[3],rb,.006)
    c.ball((0,.0160,1.0150),(.0250,.0170,.0120),.006); both(lambda s:(c.ball((s*.0400,.0280,1.0100),(.0200,.0160,.0130),.010), c.rod([(s*.0180,.0450,1.0240),(s*.0180,.0420,1.0080)],[.0056,.0070],.004)))
    c.rod([(0,.0580,.9080),(0,.0520,.8960),(0,.0420,.8860),(0,.0320,.8800)],[.0068,.0056,.0044,.0028],.002); c.rod([(0,.0430,1.0080),(0,.0640,.9800),(0,.0740,.9500),(0,.0720,.9250)],[.0044,.0042,.0036,.0026],.005)
    for z,y,x in ((.9980,.034,.0240),(.9740,.052,.0210),(.9490,.062,.0170),(.9260,.061,.0130)): both(lambda s:c.rod([(s*x,y-.030,z-.006),(s*x,y+.034,z+.004)],.0036,.003,True))
    c.rough(.014,.0010,91); return c
def femur():
    c=Clay((.030,-.045,.450),(.168,.055,.945),.0013); c.ball(HIP,.0238,.001); c.rod([HIP+A3(.006,0,-.005),(.1220,.0010,.8800)],[.0160,.0150],.008); c.ball((.1370,.0060,.8900),(.0140,.0180,.0200),.010); c.rod([(.1380,.0160,.9000),(.1160,.0220,.8680),(.1080,.0210,.8520)],[.0070,.0060,.0090],.006)
    c.rod([(.1270,.0040,.8700),(.1260,-.0040,.8000),(.1160,-.0110,.7000),(.1030,-.0080,.6000),(.0930,-.0020,.5300),(.0870,.0000,.5060)],[.0170,.0138,.0126,.0128,.0150,.0190],.012); c.rod([(.1230,.0140,.8300),(.1130,.0030,.7000),(.0980,.0100,.5700)],[.0040,.0044,.0040],.006)
    c.ball((.0620,.0080,.4900),(.0150,.0280,.0190),.010); c.ball((.1000,.0070,.4900),(.0150,.0270,.0190),.010); c.ball((.0820,-.0140,.5000),(.0220,.0120,.0180),.010); c.rod([(.0810,.0420,.4860),(.0810,.0060,.4700)],[.0110,.0070],.004,True); c.rod([(.0830,-.0320,.5160),(.0830,-.0260,.4850)],[.0060,.0060],.008,True); c.ball((.0480,.0060,.5020),(.0060,.0100,.0100),.008); c.ball((.1130,.0060,.5000),(.0060,.0100,.0100),.008); c.rough(.018,.0011,92); return c
def patella(): c=Clay((.050,-.060,.460),(.112,-.015,.525),.0011); c.ball((.0810,-.0390,.4930),(.0200,.0085,.0200),.001); c.rod([(.0810,-.0390,.4840),(.0810,-.0370,.4720)],[.0100,.0040],.006); c.rough(.010,.0010,93); return c
def tibia():
    c=Clay((.032,-.045,.045),(.128,.042,.478),.0012); c.ball((.0620,.0050,.4560),(.0190,.0220,.0100),.004); c.ball((.0990,.0050,.4560),(.0180,.0210,.0100),.004); c.ball((.0810,.0020,.4480),(.0320,.0210,.0130),.008); both(lambda s:c.ball((.0810+s*.0040,.0060,.4650),(.0030,.0050,.0050),.003))
    c.rod([(.0800,.0000,.4400),(.0790,-.0040,.4000),(.0760,-.0060,.3000),(.0720,.0000,.1800),(.0690,.0060,.1050),(.0690,.0080,.0880)],[.0210,.0140,.0104,.0094,.0120,.0160],.012); c.ball((.0830,-.0210,.4200),(.0080,.0070,.0130),.008); c.rod([(.0820,-.0220,.4100),(.0780,-.0200,.3000),(.0720,-.0100,.1800)],[.0042,.0034,.0030],.008); c.rod([(.0900,.0060,.4200),(.0850,.0040,.3000),(.0800,.0060,.1600)],[.0060,.0040,.0040],.010); c.ball((.0500,.0060,.0720),(.0066,.0105,.0145),.005); c.ball((.0720,.0080,.0760),(.0150,.0160,.0070),.003,cut=True); c.rough(.018,.0010,94); return c
def fibula(): c=Clay((.078,-.006,.035),(.132,.040,.460),.0011); c.ball((.1160,.0180,.4360),(.0090,.0100,.0120),.001); c.rod([(.1150,.0180,.4250),(.1140,.0200,.3500),(.1090,.0190,.2200),(.0980,.0160,.1100),(.0940,.0140,.0800)],[.0062,.0052,.0054,.0056,.0066],.006); c.ball((.0940,.0140,.0680),(.0066,.0100,.0190),.005); c.rough(.016,.0008,95); return c
def foot_():
    c=Clay((.008,-.190,-.004),(.130,.078,.090),.0010); c.ball((.0700,.0080,.0600),(.0155,.0210,.0110),.002); c.ball((.0620,-.0170,.0520),(.0110,.0120,.0110),.004); c.rod([(.0760,.0560,.0260),(.0760,.0200,.0330),(.0800,-.0100,.0300)],[.0170,.0140,.0120],.006); c.ball((.0760,.0620,.0200),(.0140,.0120,.0170),.008)
    for p,r in (((.0580,-.0370,.0480),(.0140,.0078,.0120)),((.0440,-.0530,.0420),(.0084,.0088,.0125)),((.0590,-.0530,.0450),(.0062,.0080,.0100)),((.0700,-.0520,.0420),(.0062,.0085,.0100)),((.0870,-.0330,.0300),(.0115,.0170,.0105))): c.ball(p,r,.0010)
    M_=[((.0400,-.0660,.0380),(.0300,-.1180,.0180),.0084),((.0560,-.0640,.0420),(.0500,-.1270,.0180),.0060),((.0680,-.0630,.0390),(.0660,-.1240,.0170),.0057),((.0800,-.0560,.0330),(.0810,-.1160,.0150),.0056),((.0920,-.0480,.0250),(.0960,-.1060,.0130),.0060)]; T_=[((.0265,-.1210,.0160),(.0250,-.1480,.0140),(.0250,-.1520,.0130),(.0260,-.1730,.0100),.0080)]
    for a,b,r in M_: a,b=A3(*a),A3(*b); c.rod([a,a*.7+b*.3+A3(0,0,.002),a*.3+b*.7+A3(0,0,.001),b],[r*1.15,r*.70,r*.66,r*1.10],.002)
    for i,(a,b,r) in enumerate(M_):
        b=A3(*b); d=A3(.02*(i-1.5)*.5,-1,0); L=(.027,.021,.019,.018,.017)[i]; l2=(.020,.010,.009,.008,.007)[i]; p=b+d*(r*1.9)-A3(0,0,.002); q=p+d*L-A3(0,0,.002); s=q+d*(r*1.3)-A3(0,0,.001); e=s+d*l2-A3(0,0,.003)
        c.rod([p,(p+q)/2+A3(0,0,.001),q],[r*.90,r*.56,r*.70],.0015); c.rod([s,(s+e)/2,e],[r*.66,r*.48,r*.56],.0015)
        if i: g=e+d*(r*1.2)-A3(0,0,.001); c.rod([g,g+d*.006-A3(0,0,.001)],[r*.52,r*.40],.001)
    c.rough(.010,.0007,96); return c

# ---------------------------------------------------------------- paint: old ivory, earth in the hollows, brown water marks, what dried on at the joints
BONE_,OLDB,SOIL,DARK,DRY=(.590,.520,.385),(.420,.330,.205),(.215,.150,.090),(.060,.042,.030),(.175,.095,.055)
def bone_paint(c,P,N,ends=(),seed=0):       # ends: (x, y, z, how far) where sinew is left
    Q=P+seed*3.7; f=fb(Q,.050,201,5); g=fb(Q,.012,203,4); col=lay(np.tile(BONE_,(len(P),1)),OLDB,ss(.38,.66,f)*.85); col=lay(col,(.680,.625,.500),ss(.60,.80,g)*.45); col=lay(col,SOIL,ss(.50,.72,fb(Q,.030,205,5))*.62)
    low=ss(.15,.75,hollow(c,P,N,.0050)); wide=ss(.20,.85,hollow(c,P,N,.016)); col=lay(col,SOIL,wide*.72); col=lay(col,DARK,low*.80); d=np.zeros(len(P))
    for x,y,z,r in ends: d=np.maximum(d,1-ss(r*.45,r*1.15,np.linalg.norm(P-A3(x,y,z),axis=1)+.012*(fb(Q,.014,207,4)-.5)*2))
    dry=ss(.42,.62,fb(Q,.010,209,4)+.35*(d-.55))*ss(.05,.5,d); col=lay(col,DRY,dry*.80)
    cr=1-ss(0,.035,np.abs(fb(Q*[1,1,.45],.017,211,4)-.5)); cr=cr*ss(.52,.66,fb(Q,.045,213,3)); col=lay(col,DARK,cr*.62); pit=ss(.76,.86,n3(Q,.0026,215))*ss(.45,.7,fb(Q,.03,217,3)); col=lay(col,DARK,pit*.5)
    return col,np.clip(.86-.20*dry-.10*ss(.6,.8,g),.5,1),-.00022*cr-.00022*pit-.00010*ss(.4,.7,g)+.00030*dry
def skull_paint(c,P,N):
    col,ro,h=bone_paint(c,P,N,[(s*.052+SKULL[0],.004+SKULL[1],.004+SKULL[2],.030) for s in (1,-1)]+[(0,SKULL[1]+.030,SKULL[2]-.004,.034)],0); q=P-SKULL; x,y,z=q.T; ax=np.abs(x)
    for s in (1,-1): r=np.sqrt(((x-s*.0300)/.0200)**2+((z-.0385)/.0175)**2); in_=(1-ss(.90,1.05,r))*ss(-.0890,-.0700,y); col=lay(col,(.022,.015,.011),in_*.97)      # nothing is as dark as the sockets
    r=np.sqrt((x/.0125)**2+((z-.0150)/.0200)**2); col=lay(col,(.022,.015,.011),(1-ss(.85,1.02,r))*ss(-.0960,-.0820,y)*.96)
    jag=lambda u,sd,sz=.0035: .0038*(2*n3(np.stack([u,u*0,u*0],1),sz,sd)-1)+.0020*(2*n3(np.stack([u,u*0,u*0],1),sz*.45,sd+1)-1); top=z>.030
    for line,on in ((y+.030-.20*(ax-.0)*0-.012*ss(0,.06,ax)+jag(x+.2,301),top&(z>.045)),(x+jag(y+.3,305),top&(y>-.030)&(y<.062)),(y-.060+.55*ax*0+.018*(ax/.06)**2*0-(.130-z)*.10+.30*(ax-.0)*.5+jag(x+.4,309),(z>.034)&(y>.02))): s=(1-ss(.0004,.0011,np.abs(line)))*on; col=lay(col,DARK,s*.85); h=h-.00035*s       # the seams
    stain=ss(.0,.5,(z-.085)/.05+1.3*(fb(P,.040,311,5)-.5)); col=lay(col,(.300,.205,.120),stain*.45); run_=ss(.60,.74,fb(P*[1,1,.16],.010,313,4))*ss(.11,.02,z)*ss(-.01,.06,z)*(y<-.03); col=lay(col,(.120,.070,.042),run_*.60)
    return col,ro,h
def tooth_paint(P,hue,seed): f=fb(P,.004,seed,3); c=lay(np.tile((.610,.530,.350),(len(P),1)),(.370,.240,.120),ss(.35,.75,f)); c=lay(c,(.200,.115,.060),1-ss(.0015,.0052,hue+.002*(f-.5))); return lay(c,(.240,.160,.090),ss(.0125,.0138,hue)*.6)

# ---------------------------------------------------------------- made once, baked into one picture, kept in BONES: name -> (points, faces, texture coordinates of every corner)
BONES={}
def lay_flat(o):                            # like unwrap(), but no piece of bone may lie over another part of itself in the picture, or the eye sockets show through on the cheeks
    P_,U=bpy.ops.mesh,bpy.ops.uv; mode=lambda m: bpy.ops.object.mode_set(mode=m)
    def folded():                           # the faces that share their place with others
        mode('EDIT'); P_.select_all(action='SELECT'); U.select_all(action='SELECT'); U.select_overlap(); mode('OBJECT'); bm=bmesh.new(); bm.from_mesh(o.data); r={q.index for q in bm.faces if all(l.uv_select_vert for l in q.loops)}; bm.free(); return r
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o; mode('EDIT'); bpy.context.tool_settings.mesh_select_mode=(False,False,True); P_.select_all(action='SELECT'); U.smart_project(angle_limit=radians(62),island_margin=.002,area_weight=.2); U.select_all(action='SELECT')
    U.seams_from_islands(mark_seams=True,mark_sharp=False); U.unwrap(method='ANGLE_BASED',margin=.002); U.average_islands_scale(); bad=folded()      # asks only once: Blender doesn't count again after the picture has been changed from outside
    if bad:
        bm=bmesh.new(); bm.from_mesh(o.data); uv=bm.loops.layers.uv.active; todo={q for q in bm.faces if q.index in bad}; area=sum(q.calc_area() for q in bm.faces); flat=sum(abs(sum((a_[uv].uv.x*b_[uv].uv.y-b_[uv].uv.x*a_[uv].uv.y) for a_,b_ in zip(q.loops,[*q.loops][1:]+[q.loops[0]])))/2 for q in bm.faces); k=math.sqrt(flat/area); n=0
        while todo:                         # a patch: neighbours that look nearly the same way, laid down as they are
            q0=next(iter(todo)); todo.discard(q0); patch=[q0]; N=q0.normal.copy()
            for q in patch:
                for e in q.edges:
                    for g in e.link_faces:
                        if g in todo and g.normal.dot(N)>.86: todo.discard(g); patch.append(g)
            x=N.orthogonal().normalized(); y=N.cross(x); n+=1
            for q in patch:
                for l in q.loops: l[uv].uv=(l.vert.co.dot(x)*k+3*n,l.vert.co.dot(y)*k+3)
        bm.to_mesh(o.data); bm.free(); mode('EDIT'); P_.select_all(action='SELECT'); U.select_all(action='SELECT'); U.pack_islands(rotate=True,margin=.002,shape_method='CONVEX'); mode('OBJECT'); print('UNFOLDED',len(bad),'faces in',n,'patches')
save_picture=picture
def picture(name,a,hole=[None]):           # where a thin edge was missed while baking, the picture is filled in from beside it
    if name.endswith('_BaseColor'): hole[0]=np.abs(a[...,:3]-A3(.020,.004,.004)).max(-1)<.004
    a=a.copy(); gone=hole[0].copy()
    for _ in range(26):
        w=~gone; s=np.zeros_like(a); k=np.zeros(gone.shape)
        for dy,dx in ((0,1),(1,0),(0,-1),(-1,0)): q=np.roll(w,(dy,dx),(0,1)); s+=np.roll(a,(dy,dx),(0,1))*q[...,None]; k+=q
        new=gone&(k>0); a[new]=s[new]/k[new][:,None]; gone&=~new
    save_picture(name,a)
def library(size=4096):
    ROOTS[:]=teeth_(1)[3]; ROOTS2[:]=teeth_(0)[3]; E=lambda *q: q; jobs=[]
    def add(name,clay,tris,ends=(),seed=1,paint=None): P,F=raw(clay); N=grad(clay,P); col,ro,h=paint(clay,P,N) if paint else bone_paint(clay,P,N,ends,seed); jobs.append((name,P+N*h[:,None],F,col,ro,*lighter(P,F,tris))); print('BONE',name,len(P),'->',sum(len(f)-2 for f in jobs[-1][6]))
    add('Skull',cranium(),8000,paint=skull_paint); add('Jaw',mandible(),2600,[(*(SKULL+A3(s*.050,-.006,.004)),.024) for s in (1,-1)],2)
    for up,name,gone in ((1,'Teeth_Up',{(1,4),(-1,6)}),(0,'Teeth_Low',{(-1,1),(1,5)})): P,F,hue,_=teeth_(up,gone); jobs.append((name,P,F,tooth_paint(P,hue,401+up),np.full(len(P),.45),P,F))
    for k,t in (('L',620),('T',520),('C',380)): add('V_'+k,vertebra(k),t,[(0,.006,0,.018)],10+ord(k))
    for i in range(1,13): q=rib_way(i); add(f'Rib_{i}',rib(i),170,[(*q[0],.020),(*q[-1],.016)],20+i)
    add('Sternum',sternum(),420,[(*FRONT(t),.022) for t in (.15,.45,.7)],33); add('Clavicle',clavicle(),220,[(.027,-.080,1.423,.02),(.156,0,1.453,.02)],34); add('Scapula',scapula(),900,[(*SHO_,.035)],35)
    add('Humerus',humerus(),620,[(*SHO_,.034),(*ELB,.034)],36); add('Ulna',ulna(),420,[(*ELB,.034),(.189,.035,.870,.022)],37); add('Radius',radius(),420,[(*ELB,.030),(*WRI,.026)],38); add('Palm',palm_(),1000,[(.005,0,0,.030),*[(*k,.010) for k in MAN.K]],39); add('Finger',phalanx(0),110,[(0,0,0,.018),(.098,0,0,.016)],40); add('Tip',phalanx(1),100,[(0,0,0,.018)],41)
    add('Hip',hipbone(),1700,[(*HIP,.036),(.010,-.053,.886,.022),(.056,.078,1.010,.03)],42); add('Sacrum',sacrum(),900,[(0,.02,1.012,.04)],43); add('Femur',femur(),800,[(*HIP,.036),(.081,0,.488,.045)],44); add('Patella',patella(),110,[(.081,-.04,.493,.03)],45); add('Tibia',tibia(),620,[(.081,0,.456,.040),(*ANKLE,.028)],46); add('Fibula',fibula(),240,[(.116,.018,.436,.022),(.094,.014,.068,.022)],47); add('Foot',foot_(),1700,[(.070,.008,.058,.030),(.060,-.045,.045,.030)],48)
    far=lambda i: A3(i%7,i//7,0)*.9        # set apart, so that no bone is baked onto its neighbour
    hi=joined([(P+far(i)-P.mean(0),F,c,r) for i,(_,P,F,c,r,_,_) in enumerate(jobs)]); hi=solid('hi',hi[0],hi[1],hi[2],rough=hi[3]); lo=joined([(p+far(i)-P.mean(0),f) for i,(_,P,_,_,_,p,f) in enumerate(jobs)]); tag=np.concatenate([np.full(len(f),i) for i,(*_,f) in enumerate(jobs)]); vt=np.concatenate([np.full(len(p),i) for i,(*_,p,_) in enumerate(jobs)])
    lo=solid('lo',lo[0],lo[1],mat=MATS['SkeletonBone']); big=np.isin(vt,[0,1,2,3]); own=np.array([v.co[:] for v in lo.data.vertices]); lo.data.vertices.foreach_set('co',np.where(big[:,None],own*1.9,own).astype(np.float32).ravel()); lay_flat(lo); lo.data.vertices.foreach_set('co',own.astype(np.float32).ravel()); lo.data.update(); bake('SkeletonBone',[(hi,lo)],size,.0022); me=lo.data; uv=np.empty(len(me.loops)*2); me.uv_layers.active.data.foreach_get('uv',uv); uv=uv.reshape(-1,2); co=np.array([v.co[:] for v in me.vertices]); faces=[(list(p.vertices),list(p.loop_indices)) for p in me.polygons]
    for i,(name,P,*_) in enumerate(jobs): k=np.flatnonzero(vt==i); o=k[0]; fs=[f for f in faces if vt[f[0][0]]==i]; BONES[name]=(co[k]-far(i)+P.mean(0),[[v-o for v in f[0]] for f in fs],[uv[f[1]] for f in fs])
    bpy.data.objects.remove(hi); bpy.data.objects.remove(lo); return BONES

# ---------------------------------------------------------------- putting them together
def T4(p): m=np.eye(4); m[:3,3]=p; return m
def R4(r): m=np.eye(4); m[:3,:3]=r; return m
def turned(x=0,y=0,z=0): return np.array(Euler((radians(x),radians(y),radians(z))).to_matrix())
def about(p,r): return T4(p)@R4(r)@T4(-np.asarray(p))
def at(G,p): return (G@np.append(p,1))[:3]
def unit(v): v=np.asarray(v,float); return v/max(np.linalg.norm(v),1e-9)
def frame_(d,h): a=unit(d); h=unit(h-a*(h@a)); return np.stack([a,h,np.cross(a,h)],1)
MIR=np.diag([-1.,1,1,1]); FLIP=lambda s: np.eye(4) if s>0 else MIR
def knee_at(a,b,l0,l1,hint):               # where the middle joint of a limb goes that reaches from a to b and bends towards `hint`. -> (joint, where it really ends)
    d=b-a; l=min(np.linalg.norm(d),(l0+l1)*.9985); u=unit(d); x=(l0*l0-l1*l1+l*l)/(2*l); h=unit(hint-u*(hint@u)); return a+u*x+h*math.sqrt(max(l0*l0-x*x,0)),a+u*l
class Dead:
    """One posed skeleton. root: 4x4, from the place where the bones were made to where it is now. Then spine(), head(), arm(), leg() in any order, and build()."""
    def __init__(s,root): s.bones=[]; s.m=M(); s.hip=root; s.G=[]; s.without=set(); s.R=random.Random(3)
    def put(s,name,G):
        if name not in s.without: s.bones.append((name,G))
    def spine(s,bend):                      # bend(i) -> degrees (forward, to his left, turned) at each joint, 0 the lowest of 24
        g=s.hip; s.put('Sacrum',g); [s.put('Hip',g@FLIP(q)) for q in (1,-1)]
        for i,(n,k,p,sc,a) in enumerate(SPINE):
            q=SPINE[i-1][2] if i else A3(0,.022,1.014); x,y,z=bend(i); g=g@about((p+q)/2,turned(x,y,z)); s.G.append(g); s.put('V_'+k,g@T4(p)@R4(vert_at(i)[1]))
        s.chest=s.G[9]
        for i in range(1,13): [s.put(f'Rib_{i}',s.G[17-i]@FLIP(q)) for q in (1,-1)]
        s.put('Sternum',s.chest); s.sho={}; pts=[A3(0,.030,1.012)]+[q[2] for q in SPINE]; world=[at(s.hip,pts[0])]+[at(g,p[2]) for g,p in zip(s.G,SPINE)]
        for i in range(1,25):
            if f'V_{SPINE[i-1][1]}' in s.without: continue
            a,b=world[i-1],world[i]; r=(.0205,.0135,.0092)[0 if i<6 else 1 if i<18 else 2]; s.m.tube([a*.72+b*.28,a*.5+b*.5+A3(0,0,0),a*.28+b*.72],[r*.86,r*.94,r*.86],9,'SkinDried')        # what is left of the discs
        for i in range(1,11):               # gristle from the ribs to the breastbone
            for q in (1,-1):
                e=rib_way(i)[-1]; e1=rib_way(i)[-3]; a=at(s.G[17-i]@FLIP(q),A3(*e)); d=unit(a-at(s.G[17-i]@FLIP(q),A3(*e1))); t=(.06,.24,.36,.47,.58,.68,.77,.80,.84,.88)[i-1]; w=.022 if i==1 else .012; b=at(s.chest,FRONT(t)+A3(q*w,0,0)) if i<8 else at(s.chest,FRONT(.80)+A3(q*(.018+.022*(i-7)),.006*(i-7),-.018*(i-7))); L=np.linalg.norm(b-a)
                if s.R.random()<.22 and i>1: s.m.tube([a-d*.004,a+d*L*.20,a+d*L*.34+A3(0,0,-.004)],[.0046,.0036,.0010],6,'SkinDried')        # some have let go
                else: s.m.tube([a-d*.004,a+d*L*.30,(a+b)/2+d*L*.10,b*.75+a*.25,b],[.0048,.0044,.0036,.0038,.0046],6,'SkinDried')
    def skin_between(s,lost=.45,seed=1):    # dried skin still stretched between some of the ribs
        for i in range(2,10):
            for q in (1,-1):
                A,B=[[at(s.G[17-k]@FLIP(q),A3(*p)) for p in rib_way(k,26)] for k in (i,i+1)]; n=44; c=at(s.chest,A3(0,-.02,1.33)); off=seed*17+i*5+q*3
                def fn(u,v): t=3+u*21; k=int(min(t,24)); f=t-k; a=A[k]*(1-f)+A[min(k+1,25)]*f; b=B[k]*(1-f)+B[min(k+1,25)]*f; p=a*(1-v)+b*v; return V(p-unit(p-c)*.0075*math.sin(pi*v))
                def keep(a,b): u=a/n; e=abs(b/3-.5)*.5; return noise.noise(V((u*5.5+off,q*2.3,i*1.7)))+.45*noise.noise(V((u*13+off,b*.45,i)))+e>lost-.35+.25*(u>.85)
                room_skin(s.m,fn,n,4,.0012,'SkinDried',keep)
    def head(s,x=0,y=0,z=0,jaw=0,side=0): g=s.G[-1]@about(SKULL+A3(0,.004,-.010),turned(x,y,z)); s.skull=g; s.put('Skull',g); s.put('Teeth_Up',g); j=g@about(JAW,turned(jaw-1.6,side*.5,side)); s.jaw=j; s.put('Jaw',j); s.put('Teeth_Low',j); a,b=at(s.G[-1],SPINE[-1][2]),at(g,SKULL+A3(0,.006,.004)); s.m.tube([a,(a+b)/2,b],[.0110,.0120,.0130],9,'SkinDried')
    def strands(s,a,ga,b,gb,n,r,out=.004,thick=.0018):        # the sinew round a joint, dried to a torn sleeve: from round a on one bone to round b on the next
        off=s.R.uniform(0,90); up=.030 if r>.018 else .020
        def fn(u,v):
            t=2*pi*u; o=A3(math.cos(t),math.sin(t),0); w=r*(.94-.16*math.sin(pi*v)+.10*math.sin(t*3+off)*math.sin(pi*v)+.07*math.sin(t*7+off*2)*math.sin(pi*v)); f=ss(.18,.82,v); p=at(ga,a+o*w*(1-.25*(1-v)**3)+A3(0,0,up*(1-v)*1.0)); q=at(gb,b+o*w*(1-.25*v**3)-A3(0,0,up*v*1.0)); return V(p*(1-f)+q*f)
        nu,nv=n*3,6; room_skin(s.m,fn,nu,nv,.0012,'SkinDried',lambda i,j: noise.noise(V((math.cos(2*pi*i/nu)*1.1+off,math.sin(2*pi*i/nu)*1.1,j/nv*1.3)))+.35*noise.noise(V((math.cos(2*pi*i/nu)*3+off,math.sin(2*pi*i/nu)*3,j/nv*3+9)))>.00)
    def arm(s,q,wrist,hint,along,back,fingers,thumb=((.78,.56,-.30),(-.10,.62,.78),12,16),shrug=(0,0,0),hand=True):      # q: 1 his left, -1 his right. wrist: where it should be; hint: which way the elbow points; along, back: where the hand points and its back faces
        S=FLIP(q); m_=lambda p: p*A3(q,1,1); gs=s.chest@about(m_(A3(.027,-.080,1.423)),turned(shrug[0],shrug[1]*q,shrug[2]*q)); s.put('Clavicle',gs@S); s.put('Scapula',gs@S); a=at(gs,m_(SHO_)); l0,l1=np.linalg.norm(ELB-SHO_),np.linalg.norm(WRI-ELB); e,w=knee_at(a,np.asarray(wrist,float),l0,l1,np.asarray(hint,float)); du,dl=unit(e-a),unit(w-e); h1=np.cross(du,np.asarray(hint,float)); h1=-np.cross(du,dl) if np.linalg.norm(np.cross(du,dl))>.05 else h1; X=A3(1,0,0)
        gh=T4(a)@R4(frame_(du,h1)@frame_(m_(ELB-SHO_),X).T)@T4(-m_(SHO_)); gf=T4(e)@R4(frame_(dl,h1)@frame_(m_(WRI-ELB),X).T)@T4(-m_(ELB)); s.put('Humerus',gh@S); s.put('Ulna',gf@S); x=unit(along); z=np.asarray(back,float); z=unit(z-x*(z@x)); y=np.cross(z,x)*(-q); ax=unit(m_(A3(.189,.035,.870)-A3(.208,.030,1.100))); lat=gf[:3,:3]@A3(q,0,0); u=gf[:3,:3]@ax; yp=unit(y-u*(y@u)); lat=unit(lat-u*(lat@u)); tw=math.atan2(np.cross(lat,yp)@u,lat@yp); tw=max(-.3,min(2.7,tw*q*-1))*q*-1 if True else tw
        gr=gf@about(m_(A3(.208,.030,1.100)),np.array(Matrix.Rotation(tw,3,V(ax)))); s.put('Radius',gr@S); w=at(gr,m_(WRI))*.6+at(gf,m_(A3(.196,.034,.855)))*.4; F=np.eye(4); F[:3,:3]=np.stack([x,y,z],1); F[:3,3]=w+x*.006; F_=F; s.hands=getattr(s,'hands',{}); s.hands[q]=F_; s.strands(m_(ELB),gh,m_(ELB),gf,6,.017); s.strands(m_(SHO_)+A3(0,0,.006),gs,m_(SHO_)-A3(0,0,.006),gh,6,.022)
        if not hand: return w
        s.put('Palm',F_)
        for i,l in enumerate(pose(MAN,fingers,thumb)):
            for n in range(3): f=np.array(l.F[n]); L=l.long[n]; wd=((.86,.66,.60),(.90,.68,.62),(.86,.66,.60),(.76,.58,.54),(.86,.80,.74))[i][n]; g=np.eye(4); g[:3,:3]=f@np.diag([L/.1135,wd,wd]); g[:3,3]=np.array(l.J[n])+f[:,0]*(L*.088+.0006); s.put('Tip' if n==2 else 'Finger',F_@g)
        c=w; P_=[at(F_,A3(.004,.010*k,.004*(1-abs(k)))) for k in (-1,0,1)]; [s.m.tube([at(gf,m_(A3(.197+.007*k,.032,.880))),c+A3(0,0,0),p],[.0022,.0026,.0018],5,'SkinDried') for k,p in zip((-1,0,1),P_)]; return w
    def leg(s,q,ankle,hint,toe,up,gone=False):        # gone: it has dropped off below the knee
        S=FLIP(q); m_=lambda p: p*A3(q,1,1); a=at(s.hip,m_(HIP)); l0,l1=np.linalg.norm(KNEE-HIP),np.linalg.norm(ANKLE-KNEE); hint=np.asarray(hint,float); k,w=knee_at(a,np.asarray(ankle,float),l0,l1,hint); du,dl=unit(k-a),unit(w-k); h1=np.cross(du,dl) if np.linalg.norm(np.cross(du,dl))>.05 else np.cross(du,-hint); X=A3(1,0,0)
        ro,ri=frame_(du,h1)@frame_(m_(KNEE-HIP),X).T,frame_(dl,h1)@frame_(m_(ANKLE-KNEE),X).T; gt=T4(a)@R4(ro)@T4(-m_(HIP)); gs=T4(k)@R4(ri)@T4(-m_(KNEE)); s.put('Femur',gt@S)
        if gone: s.strands(m_(HIP)+A3(0,0,.004),s.hip,m_(HIP)-A3(0,0,.010),gt,7,.027,.004,.0024); s.strands(m_(KNEE)+A3(0,0,.004),gt,m_(KNEE)-A3(0,0,.016),gt,8,.024); return k,w
        s.put('Tibia',gs@S); s.put('Fibula',gs@S); mid=np.array(Matrix(ro.tolist()).to_quaternion().slerp(Matrix(ri.tolist()).to_quaternion(),.62).to_matrix()); gp=T4(k)@R4(mid)@T4(-m_(KNEE)+A3(0,.0075,0)); s.put('Patella',gp@S); pt=lambda g,*p: at(g,m_(A3(*p)))
        for o in (-.006,0,.006): s.m.tube([pt(gp,.081+o,-.036,.478),(pt(gp,.081+o,-.032,.470)+pt(gs,.083+o,-.032,.440))/2,pt(gs,.083+o*.7,-.027,.418)],[.0036,.0030,.0034],6,'SkinDried'); s.m.tube([pt(gp,.081+o,-.036,.508),(pt(gp,.081+o,-.032,.520)+pt(gt,.084+o,-.024,.530))/2,pt(gt,.090+o*.5,-.014,.556)],[.0034,.0028,.0014],6,'SkinDried')
        t,u=unit(toe),np.asarray(up,float); F=np.stack([np.cross(-t,unit(u-t*(u@t))),-t,unit(u-t*(u@t))],1); s.put('Foot',T4(w)@R4(F)@T4(-m_(ANKLE))@S); s.strands(m_(KNEE)+A3(0,0,.004),gt,m_(KNEE)-A3(0,0,.004),gs,8,.027,.006,.0024); s.strands(m_(HIP)+A3(0,0,.004),s.hip,m_(HIP)-A3(0,0,.010),gt,7,.027,.004,.0024); s.strands(m_(ANKLE)+A3(0,0,.010),gs,m_(ANKLE)-A3(0,0,.006),T4(w)@R4(F)@T4(-m_(ANKLE)),6,.017,.004,.0020); return k,w
    def points(s,names=None): return np.vstack([BONES[n][0]@g[:3,:3].T+g[:3,3] for n,g in s.bones if names is None or n.split('_')[0] in names])
    def faces_(s,names=None):              # everything as plain triangles and points, for cloth to fall on
        P,F,o=[],[],0
        for n,g in s.bones:
            if names is None or n.split('_')[0] in names: p,f,_=BONES[n]; P.append(p@g[:3,:3].T+g[:3,3]); F+=[[i+o for i in q] for q in f]; o+=len(p)
        return np.vstack(P),F
    def build(s,name,*more):                # -> one object
        P,F,U,o=[],[],[],0
        for n,g in s.bones:
            p,f,u=BONES[n]; P.append(p@g[:3,:3].T+g[:3,3]); d=np.linalg.det(g[:3,:3])<0; F+=[[i+o for i in (q[::-1] if d else q)] for q in f]; U+=[v[::-1] if d else v for v in u]; o+=len(p)
        me=bpy.data.meshes.new(name); me.from_pydata(np.vstack(P).tolist(),[],F); me.uv_layers.new(name='UVMap').data.foreach_set('uv',np.concatenate(U).astype(np.float32).ravel()); me.materials.append(MATS['SkeletonBone']); me.polygons.foreach_set('use_smooth',[True]*len(F)); me.update(); objs=[obj(me,name)]
        if s.m.v: objs.append(obj(shade(s.m.mesh(name+'_s'))))
        o=join(objs+list(more)); o.name=o.data.name=name; return o
STRAIGHT=([(2,8,10,6),(0,8,12,8),(-2,10,12,8),(-5,10,14,8)],((.80,.56,-.20),(-.10,.55,.80),8,10))
def standing():                            # as the bones were made: for looking at the work
    d=Dead(np.eye(4)); d.spine(lambda i:(0,0,0)); d.head(jaw=0)
    for q in (1,-1): d.arm(q,WRI*A3(q,1,1),A3(q*.2,1,0),(0,-.05,-1),(q,0,0),*STRAIGHT); d.leg(q,ANKLE*A3(q,1,1),A3(0,-1,0),(q*.1,-1,0),(0,0,1))
    d.skin_between(); return d

# ---------------------------------------------------------------- what they were buried in. A tube of cloth is hung on the bones, falls on them, and is then torn
def rag(d,rows,mat,seed,torn=.10,hem=.5,n=44,frames=36,pin=2,holes=None,thick=.0035,uv=.30,names=None,floor=None,heavy=.30,stiff=.6):      # rows: rings of points from the edge that holds to the one that hangs. torn: how much is gone (-.3 nothing, .3 most). holes(row 0..1, round 0..1) -> True where it is open
    P=np.vstack(rows); k=len(rows); F=[[j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i] for j in range(k-1) for i in range(n) if not (holes and holes((j+.5)/(k-1),(i+.5)/n))]; me=bpy.data.meshes.new('rag'); me.from_pydata(P.tolist(),[],F); C=obj(me); bp,bf=d.faces_(names); bm=bpy.data.meshes.new('b'); bm.from_pydata(bp.tolist(),[],bf); B=obj(bm); col=[B]
    if floor is not None: m=M(); m.box(*floor,'Cloth'); col.append(obj(m.mesh('floor')))
    for q in col: q.modifiers.new('c','COLLISION'); q.collision.thickness_outer=.004; q.collision.thickness_inner=.02; q.collision.cloth_friction=30
    g=C.vertex_groups.new(name='pin'); g.add(list(range(n*pin)),1,'REPLACE'); c=C.modifiers.new('cl','CLOTH'); z=c.settings; z.quality=6; z.mass=heavy; z.bending_stiffness=stiff; z.tension_stiffness=18; z.compression_stiffness=18; z.air_damping=3; z.vertex_group_mass='pin'; c.collision_settings.distance_min=.004; c.collision_settings.collision_quality=3; sc=bpy.context.scene; c.point_cache.frame_start=1; c.point_cache.frame_end=frames; sc.frame_start=1
    for f in range(1,frames+1): sc.frame_set(f)
    w=C.modifiers.new('s','SMOOTH'); w.factor=.4; w.iterations=2; e=C.evaluated_get(bpy.context.evaluated_depsgraph_get()).data; Q=[v.co.copy() for v in e.vertices]; [bpy.data.objects.remove(q) for q in (C,*col)]; sc.frame_set(1)
    def there(f): j,i=f[0]//n,f[0]%n; a=2*pi*i/n; v=j/(k-1); h=noise.noise(V((math.cos(a)*1.7+seed,math.sin(a)*1.7,v*3.2)))+.5*noise.noise(V((math.cos(a)*4.5+seed,math.sin(a)*4.5,v*9))); return h>torn-.55+max(0,v-hem)/(1.001-hem)*(.75+.35*noise.noise(V((math.cos(a)*3.5,math.sin(a)*3.5,seed))))
    F=[f for f in F if there(f)]
    for _ in range(2):                      # no single threads left hanging in the air
        near={}; [near.setdefault(v,[]).append(f[0]) for f in F for v in f]; F=[f for f in F if sum(len(near[v])>1 for v in f)>=3]
    use=sorted({v for f in F for v in f}); ids={v:i for i,v in enumerate(use)}; uvs=[((v%n)/n*uv*3,(v//n)/(k-1)*uv*k/12) for v in use]; pts=[Q[v] for v in use]; E={}; [E.__setitem__(tuple(sorted((ids[a],ids[b]))),E.get(tuple(sorted((ids[a],ids[b]))),0)+1) for f in F for a,b in zip(f,f[1:]+f[:1])]; rim={v for e_,c_ in E.items() if c_==1 for v in e_}; by={}; [(by.setdefault(a,[]).append(b),by.setdefault(b,[]).append(a)) for a,b in E]; R=random.Random(int(seed*7)); old_=[p.copy() for p in pts]
    for v in rim: inn=[u for u in by[v] if u not in rim] or by[v]; pts[v]=old_[v].lerp(old_[R.choice(inn)],R.uniform(-.25,.60))
    return obj(twosided('rag',pts,[[ids[v] for v in f] for f in F],uvs,mat,thick))
def oval(c,u,w,a,b,n=44,wob=0,seed=0): t=2*pi*np.arange(n)/n; k=1+wob*np.sin(t*5+seed)+wob*.6*np.sin(t*9+seed*2); return np.asarray(c)+np.outer(np.sin(t)*a*k,u)+np.outer(-np.cos(t)*b*k,w)       # starts in front (-w) and goes round by u
def shirt(d,mat,seed,torn,low=.96,hem=.45,open_=.05,wide=1.0,**kw):       # from the collar over the shoulders and down the ribs
    rows=[]; Z=[1.475,1.462,1.448,1.430,1.405,1.375]+list(np.linspace(1.340,low,16)); W_=[.060,.100,.150,.182,.186,.172]+[.160-.012*math.sin(pi*i/15)+.012*i/15 for i in range(16)]; D_=[.056,.068,.078,.088,.100,.112]+[.120-.010*i/15 for i in range(16)]
    zs=np.array([0.,1.012]+[q[2][2] for q in SPINE])
    for i,z in enumerate(Z):
        k=int(np.clip(np.searchsorted(zs,z)-2,-1,23)); G=d.hip if k<0 else d.G[min(k,22)]; cy=.010-.018*ss(1.20,1.36,z); rows.append([at(G,p) for p in oval((0,cy,z),A3(1,0,0),A3(0,1,0),W_[i]*wide,D_[i]*wide,wob=.02+.02*(i>6),seed=seed+i*.02)])
    return rag(d,rows,mat,seed,torn,hem,holes=lambda v,u: (min(u,1-u)<open_+.03*v) or (.13<v<.30 and (abs(u-.25)<.045 or abs(u-.75)<.045)),pin=5,**kw)
def legging(d,q,mat,seed,torn,knee,ankle,far=.75,hem=.35,**kw):         # one leg of his trousers, from the waist
    top=[(at(d.hip,A3(q*x,y,z)),a_,b_) for x,y,z,a_,b_ in ((.074,.012,1.030,.078,.098),(.075,.010,1.012,.080,.100),(.077,.008,.990,.082,.102),(.080,.006,.965,.082,.100),(.084,.003,.938,.080,.096))]; a=at(d.hip,HIP*A3(q,1,1)+A3(0,0,0)); P=[a,knee,knee+(ankle-knee)*far]; L=[0,np.linalg.norm(knee-a)]; L.append(L[1]+np.linalg.norm(P[2]-knee)); X=unit(at(d.hip,A3(1,0,1))-at(d.hip,A3(0,0,1))); Y=unit(at(d.hip,A3(0,1,1))-at(d.hip,A3(0,0,1))); rows=[oval(c,X,Y,a_,b_,wob=.03,seed=seed+i*.04) for i,(c,a_,b_) in enumerate(top)]
    for i in range(21):
        l=L[2]*(i+.6)/20.6; j=int(l>L[1]); f=(l-L[j])/(L[j+1]-L[j]); p=P[j]*(1-f)+P[j+1]*f; v=unit(unit(P[1]-P[0])*(1-ss(.35,.65,l/L[2]))+unit(P[2]-P[1])*ss(.35,.65,l/L[2])); u=unit(X-v*(X@v)); w=-np.cross(u,v); w=w if w@Y>-.2 or i>6 else -w; k=1-ss(0,.35,l/L[2]); rows.append(oval(p,u,np.cross(v,u),.070+.012*k,.076+.018*k,wob=.06,seed=seed+i*.05))
    return rag(d,rows,mat,seed,torn,hem,pin=3,**kw)
def belt(d,mat='Leather'):                  # holds up what is left of them
    m=M(); n=40; c=lambda a,z,o: V(at(d.hip,A3((.159+o)*math.sin(a),.012-(.108+o)*math.cos(a),z+.006*math.sin(a*2)))); m.rings([[c(2*pi*i/n,z,o) for z,o in ((.998,0),(1.030,0),(1.030,.004),(.998,.004))] for i in range(n+1)],mat); b=[c(a,z,.006) for a,z in ((-.19,.992),(.19,.992),(.19,1.036),(-.19,1.036))]; m.tube(b+[b[0]],[.0032]*5,6,'Iron'); m.tube([c(0,.992,.007),c(.02,1.036,.009)],[.0026,.0022],5,'Iron'); return obj(m.mesh('belt'))

# ---------------------------------------------------------------- the five. All stand where they belong in the storage room, and share its pivot
CLAW=([(7,-6,38,30),(2,-10,44,34),(-3,-8,46,34),(-9,-2,42,32)],((.72,.52,-.46),(-.10,.62,.78),18,38))
LIMP=([(4,16,26,16),(0,22,32,18),(-3,26,36,20),(-7,30,38,22)],((.80,.46,-.38),(-.10,.62,.78),14,22))
REACH=([(13,-20,20,22),(4,-26,16,24),(-6,-22,24,20),(-17,-12,30,26)],((.56,.78,-.28),(-.30,.50,.80),4,26))
def hung():                                 # in chains at the end of the passage. One shin has come away and lies under him. He looks down at whoever comes
    b=A3(0,7.50,.185); d=Dead(T4(b)@about(A3(0,0,1.0),turned(2,2,-4))); d.spine(lambda i:(.8 if i<5 else 1.0 if i<17 else 2.2,-.7 if i<12 else .9,.4)); d.head(-20,-10,6,34,3); w=[]
    for q,p in ((1,A3(.465,7.60,2.055)),(-1,A3(-.440,7.60,2.085))): w.append((q,d.arm(q,p,A3(q*.8,.15,-.5),A3(q*.16,-.30,.95) if q>0 else A3(-.05,-.55,.80),A3(0,1,.2),*LIMP,shrug=(0,-26 if q>0 else -30,0))))
    lk,la=d.leg(1,b+A3(.105,-.035,.080),A3(.2,-1,0),A3(.25,-.45,-.86),A3(.1,-.86,.45)); k,_=d.leg(-1,b+A3(-.085,-.10,.10),A3(-.1,-1,0),A3(-.1,-.5,-.86),A3(0,-.86,.5),gone=True)
    for n,p,a in (('Tibia',A3(-.34,7.18,.098),(86,8,64)),('Fibula',A3(-.20,7.06,.085),(91,0,18)),('Foot',A3(-.52,7.34,.072),(4,-3,-38))): c=BONES[n][0].mean(0); c[2]=c[2] if n!='Foot' else 0; d.put(n,T4(p)@R4(turned(*a))@T4(-c))
    d.skin_between(.38,1)
    for q,c in w:                           # iron round each wrist, and a chain up to a ring in the wall
        F=d.hands[q]; x,y=V(F[:3,0]),V(F[:3,1]); z=V(F[:3,2]); c=V(F[:3,3])-x*.045; d.m.rings([[c+x*h+(y*math.cos(2*pi*i/16)*1.15+z*math.sin(2*pi*i/16)*.85)*r for i in range(16)] for h,r in ((-.016,.030),(-.018,.034),(.018,.034),(.016,.030))],'Iron'); e=c+V((q*.030,.014,.022)); hoop(d.m,[e+V((0,0,.016*math.cos(a)))+V((q*.016*math.sin(a),0,0)) for a in [2*pi*i/10 for i in range(10)]],.0045,5,'Iron'); s_ring(d.m,q*.66,7.82,2.66,.045); s_chain(d.m,e+V((0,0,.018)),(q*.66,7.775,2.60),0,.062,.0062)
    return d,[shirt(d,'Cloth',11,.10,.93,.35),legging(d,1,'BurialSuit',5,.10,lk,la,.80,.35),legging(d,-1,'BurialSuit',8,.10,k,k+A3(0,-.02,-.40),.45,.30),belt(d)]
def boxed():                                # he was alive when the lid went on
    c=A3(-5.30,3.43,.435+.088); d=Dead(T4(c)@R4(turned(-90))); d.spine(lambda i:(.3 if i<5 else .4 if i<17 else -1.8,.3,0 if i<17 else 1.6)); d.head(-9,0,14,38,4)
    d.arm(1,A3(-5.10,4.86,1.00),A3(1,-.25,-.35),A3(-.10,.10,1),A3(.10,-1,.05),*CLAW,shrug=(8,0,0)); d.arm(-1,A3(-5.45,4.66,1.05),A3(-1,-.3,-.25),A3(.12,.02,1),A3(-.25,-1,.10),*REACH,shrug=(10,0,0))
    k1,a1=d.leg(1,A3(-5.19,3.62,.50),A3(.12,0,1),A3(.20,-.80,.55),A3(0,.45,.88)); k2,a2=d.leg(-1,A3(-5.40,3.55,.50),A3(-.25,0,1),A3(-.25,-.85,.45),A3(0,.45,.88)); d.skin_between(.30,2); fl=(-5.75,-4.85,3.2,5.4,.40,.436); return d,[shirt(d,'BurialSuit',23,.12,.95,.55,.07,floor=fl,heavy=.4),legging(d,1,'BurialSuit',31,.10,k1,a1,.85,.45,floor=fl),legging(d,-1,'BurialSuit',37,.12,k2,a2,.85,.45,floor=fl),belt(d)]
def strapped():                             # on the table in the boiling room. Straps are only needed for somebody who moves
    c=A3(5.50,3.52,.935+.084); d=Dead(T4(c)@R4(turned(-90))); d.spine(lambda i:(-2.4 if i<5 else 1.0 if i<17 else -.6,0,0 if i<17 else -3.2)); d.head(-3,0,-26,36,-5)
    d.arm(1,A3(5.865,4.38,.985),A3(1,.1,.15),A3(.05,-1,.12),A3(.2,.1,1),*CLAW); d.arm(-1,A3(5.135,4.40,.985),A3(-1,.1,.15),A3(-.05,-1,.14),A3(-.2,.1,1),*REACH); d.leg(1,A3(5.64,3.60,.995),A3(.25,0,1),A3(.30,-.25,.92),A3(0,.95,.25)); d.leg(-1,A3(5.36,3.60,.995),A3(-.25,0,1),A3(-.25,-.30,.90),A3(0,.95,.30)); d.skin_between(.24,3); P=d.points()
    for y,w,half in ((4.86,.052,.27),(4.40,.052,.40),(3.98,.050,.24),(3.66,.044,.24)):       # each strap lies taut over what is under it, from one iron eye in the stone to the other
        q=P[np.abs(P[:,1]-y)<w*.6]; q=q[np.abs(q[:,0]-5.5)<half-.03]; pts=sorted([(5.5-half,.925),(5.5+half,.925)]+[(float(a),float(b)+.004) for a,b in zip(q[:,0],q[:,2])]); h=[]
        for p in pts:
            while len(h)>1 and (h[-1][0]-h[-2][0])*(p[1]-h[-2][1])-(h[-1][1]-h[-2][1])*(p[0]-h[-2][0])>=0: h.pop()
            h.append(p)
        near=[h[0]]; [near.append(p) for p in h[1:] if p[0]-near[-1][0]>.012]; near[-1]=h[-1]; s_band(d.m,[(a,y,b) for a,b in near],w,.0045,(0,1,0)); mid=near[len(near)//2]
        hoop(d.m,[(mid[0]+.026*math.cos(a),y+w*.74*math.sin(a),mid[1]+.008) for a in [2*pi*i/10 for i in range(10)]],.0032,5,'Iron'); d.m.tube([(mid[0]-.024,y,mid[1]+.012),(mid[0]+.028,y+.003,mid[1]+.009)],[.0026,.0022],5,'Iron')
        for s in (-1,1): x=5.5+s*half; d.m.box(x-.020,x+.020,y-w*.8,y+w*.8,.910,.921,'Iron'); d.m.tube([(x,y+w*.62*math.cos(a),.916+.030*math.sin(a)) for a in [pi*i/8 for i in range(9)]],[.0045]*9,5,'Iron')
    return d,[]
def sat():                                  # in the corner of the tool store, his back against the wall, looking up at whoever finds him
    b=A3(-8.36,-.64,.07); t_=turned(0,0,-52) if b[0]>0 else turned(0,0,52); v=lambda x,y,z: t_@A3(x,y,z); d=Dead(T4(b+A3(0,0,.105))@R4(t_)@T4(A3(0,-.03,-.905))@about(A3(0,0,.95),turned(-22,0,0))); d.spine(lambda i:(2.6 if i<5 else 1.3 if i<17 else -1.0,.35 if i<14 else 1.6,0)); d.head(-4,13,5,25,-3); D=lambda x,y,z: b+v(x,y,0)+A3(0,0,z)
    d.arm(1,D(.335,-.20,.065),v(.9,.5,.2),v(.25,-.95,-.05),v(.1,0,1),*LIMP); d.arm(-1,D(-.17,-.43,.245),v(-1,.3,0),v(.45,-.8,-.30),v(-.1,-.35,.9),*LIMP); k1,a1=d.leg(1,D(.20,-.84,.080),v(.25,0,1),v(.35,-.35,.85),v(0,.9,.4)); k2,a2=d.leg(-1,D(-.14,-.60,.080),v(-.35,0,1),v(-.2,-1,.05),v(0,0,1)); d.skin_between(.40,4); fl=(-8.9,-6.5,-2.6,-.15,-.03,.071)
    return d,[shirt(d,'CoatWool',41,.02,.90,.62,.05,1.06,floor=fl,heavy=.5),legging(d,1,'BurialSuit',43,.06,k1,a1,.85,.5,floor=fl),legging(d,-1,'BurialSuit',47,.06,k2,a2,.85,.5,floor=fl),belt(d)]
def dug_in():                               # coming up out of the grave soil in the earth store, in to the jaw: never higher, or he seems to sit there and wave. What is too deep to show isn't there
    c=A3(6.34,-1.84,.545); t_=turned(0,0,-52); f=lambda x,y,z: t_@A3(x,y,z); d=Dead(T4(c)@R4(t_)@R4(turned(-50,8,0))@T4(-A3(0,.02,1.42))); d.without={'Hip','Sacrum','V_L',*(f'Rib_{i}' for i in range(6,13))}; d.spine(lambda i:(0,0,0) if i<17 else (2.0,1.4,0)); d.head(-6,9,6,40,6)
    d.arm(-1,c+f(-.10,-.50,.205),f(-1,.2,.15),f(.16,-.90,.22),f(-.1,.25,1),*CLAW,shrug=(10,0,0)); d.arm(1,c+f(.30,-.46,.030),f(1,.1,.5),f(-.16,-.88,-.34),f(.1,-.30,.9),*CLAW,shrug=(6,0,0)); d.skin_between(.45,5); return d,[]
POSES=dict(Skeleton_Hung=hung,Skeleton_Coffin=boxed,Skeleton_Slab=strapped,Skeleton_Seated=sat,Skeleton_Earth=dug_in)
def one(n): d,more=POSES[n](); return d.build(n,*more)
def everyone():
    MATS['SkeletonBone']=bpy.data.materials.new('SkeletonBone'); TILE['SkeletonBone']=1; library(); O=[one(n) for n in POSES]; export('Storage_Skeletons',O+[shadow(o) for o in O])
def shadow(o):                              # a rough copy, a hair thinner, that only casts the shadow: every lamp draws it again on every side it lights
    q=o.copy(); q.data=o.data.copy(); q.name=q.data.name=o.name+'_Shadow'; bpy.context.scene.collection.objects.link(q); bpy.context.view_layer.objects.active=q; d=q.modifiers.new('d','DECIMATE'); d.ratio=.10; w=q.modifiers.new('w','DISPLACE'); w.strength=-.0012; w.mid_level=0
    for m in list(q.modifiers): bpy.ops.object.modifier_apply(modifier=m.name)
    q.data.materials.clear(); q.data.materials.append(MATS['SkeletonBone']); [setattr(p,'material_index',0) for p in q.data.polygons]; return q
