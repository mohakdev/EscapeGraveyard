# The ghost: a drowned woman in the robe she was buried in. Outside the mortuary, behind the player at Lenora's grave, and from above in the church.
# Not run by itself: ghost() in make_models.py loads it into a place of its own, so its names can't clash with the others'. Build only her with ONLY=ghost
# Sculpted and painted at full fineness in metres for a woman of 1.70, then made lighter, and the detail baked into pictures (Textures/Ghost*.png). SIZE makes her 2.35 m tall.
# One head for everything: her mouth is shut, and the shape `Scream` tears it open. The church uses it.
import numpy as np
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def ga(x,c,w): return np.exp(-((x-c)/w)**2)
def n3(P,size,seed):                     # soft noise in space, 0..1
    q=P/size+1000.5; i=np.floor(q).astype(int); f=q-i; f=f*f*(3-2*f); r=np.random.default_rng(seed).random(1<<16); h=lambda a,b,c:r[((i[:,0]+a)*73856093^(i[:,1]+b)*19349663^(i[:,2]+c)*83492791)&65535]
    l=lambda a,b,t:a+(b-a)*t
    return l(l(l(h(0,0,0),h(1,0,0),f[:,0]),l(h(0,1,0),h(1,1,0),f[:,0]),f[:,1]),l(l(h(0,0,1),h(1,0,1),f[:,0]),l(h(0,1,1),h(1,1,1),f[:,0]),f[:,1]),f[:,2])
def fb(P,size,seed,o=4): return sum(n3(P,size/2**k,seed+k)*.5**k for k in range(o))/sum(.5**k for k in range(o))
def lay(c,col,t): t=np.clip(t,0,1)[:,None]; return c*(1-t)+np.array(col)*t
def lin(c): return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
def field(clay,P):                       # how far these points are from the clay's surface
    q=(P-clay.lo)/clay.h; q=np.clip(q,0,np.array(clay.n)-1.001); i=q.astype(int); f=q-i; d=0
    for a in (0,1):
        for b in (0,1):
            for c in (0,1): d=d+clay.d[i[:,0]+a,i[:,1]+b,i[:,2]+c]*np.abs(1-a-f[:,0])*np.abs(1-b-f[:,1])*np.abs(1-c-f[:,2])
    return d
def grad(clay,P):
    e=clay.h; g=np.stack([field(clay,P+e*v)-field(clay,P-e*v) for v in np.eye(3)],1); return g/np.maximum(np.linalg.norm(g,axis=1)[:,None],1e-9)
def hollow(clay,P,N,r=.007): return np.clip(1-field(clay,P+N*r)/r,0,1)   # 0 on open ground, 1 deep in a crease
def raw(clay): gr=openvdb.FloatGrid(clay.BAND); gr.copyFromArray(clay.d,tolerance=0); p,q=gr.convertToQuads(isovalue=0); return p*clay.h+clay.lo,q
def solid(name,P,F,col=None,uv=None,mat=None,smooth=True,rough=None):
    me=bpy.data.meshes.new(name); me.from_pydata(np.asarray(P).tolist(),[],[list(map(int,f)) for f in F]); me.update()
    bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
    if col is not None: a=me.color_attributes.new('Col','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.hstack([lin(np.clip(col,0,1)),(np.ones(len(col)) if rough is None else rough)[:,None]]).astype(np.float32).ravel())
    if uv is not None:
        l=me.uv_layers.new(name='UVMap'); ix=np.empty(len(me.loops),int); me.loops.foreach_get('vertex_index',ix); l.data.foreach_set('uv',np.asarray(uv)[ix].astype(np.float32).ravel())
    if mat: me.materials.append(mat)
    if smooth: me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    return obj(me,name)

EX,EY,EZ,ER=.0310,-.0735,.1150,.0125
def soften(c,mm):                          # melts hard joins, like skin over bone
    r=mm/c.h; k=int(np.ceil(r*2.5)); w=np.exp(-.5*(np.arange(-k,k+1)/r)**2); w/=w.sum()
    for ax in range(3):
        pad=[(0,0)]*3; pad[ax]=(k,k); q=np.pad(c.d,pad,mode='edge'); o=np.zeros_like(c.d)
        for i,v in enumerate(w): sl=[slice(None)]*3; sl[ax]=slice(i,i+c.d.shape[ax]); o+=np.float32(v)*q[tuple(sl)]
        c.d=o
def head_clay(h=.0009):                    # Measured from the top of the neck; she faces -Y
    c=Clay((-.090,-.136,-.080),(.090,.112,.262),h)
    c.ball((0,.016,.166),(.0680,.0880,.0770),.001); c.ball((0,-.022,.158),(.0570,.0630,.0570),.03); c.ball((0,-.028,.103),(.0500,.0520,.0580),.03)
    for s in (-1,1):
        c.rod([(s*.050,.004,.090),(s*.0455,-.006,.062),(s*.0340,-.040,.039),(s*.0140,-.0715,.0275),(0,-.0775,.0270)],[.0115,.0115,.0100,.0100,.0105],.018)
        c.rod([(s*.020,-.0770,.0890),(s*.0380,-.0695,.0950),(s*.0530,-.0440,.0990),(s*.0590,-.0100,.1030)],[.0095,.0105,.0080,.0050],.018)
        c.rod([(s*.006,-.0820,.1300),(s*.0210,-.0850,.1335),(s*.0380,-.0750,.1355),(s*.0500,-.0540,.1290)],[.0060,.0066,.0064,.0050],.018)
    c.ball((0,-.0800,.0300),(.0125,.0120,.0120),.014); c.ball((0,-.0660,.0660),(.0265,.0250,.0200),.018); c.ball((0,-.0650,.0500),(.0235,.0240,.0180),.016)
    for s in (-1,1):
        c.ball((s*.0510,-.0560,.0660),(.0140,.0260,.0230),.022,cut=True); c.ball((s*.0740,-.0300,.1420),(.0100,.0240,.0200),.020,cut=True)
    c.rod([(0,.016,.060),(0,.022,0),(0,.020,-.080)],[.0360,.0290,.0310],.022)
    for s in (-1,1): c.rod([(s*.044,.022,.070),(s*.026,-.002,.0),(s*.011,-.014,-.080)],[.0060,.0062,.0062],.010)
    c.rod([(0,-.014,.020),(0,-.016,-.066)],[.0075,.0080],.010); soften(c,.0042)
    for s in (-1,1): c.ball((s*EX,-.0935,EZ-.0005),(.0180,.0165,.0130),.012,cut=True)
    c.rod([(0,-.0830,.1280),(0,-.0920,.1110),(0,-.1030,.0920)],[.0054,.0050,.0058],.010); c.rod([(0,-.0780,.1240),(0,-.0840,.1100),(0,-.0900,.0960)],[.0070,.0075,.0080],.006); c.ball((0,-.1050,.0885),(.0066,.0075,.0064),.006)
    for s in (-1,1):
        c.ball((s*.0084,-.0960,.0855),(.0050,.0082,.0056),.006); c.ball((s*.0049,-.1020,.0803),(.0026,.0058,.0032),.002,Euler((0,radians(s*18),0)),True)
        c.ball((s*EX,EY,EZ),ER+.0019,.0050)
        c.rod([(s*(EX-.0165),-.0785,EZ-.0015),(s*(EX-.004),-.0875,EZ+.0080),(s*(EX+.0165),-.0710,EZ+.0045)],[.0022,.0036,.0024],.006)
        c.rod([(s*(EX-.0140),-.0800,EZ-.0070),(s*EX,-.0830,EZ-.0125),(s*(EX+.0150),-.0710,EZ-.0070)],[.0018,.0026,.0018],.006)
        c.ball((s*(EX-.0002),EY-.0135,EZ-.0010),(.0122,.0110,.0044),.0016,Euler((0,radians(s*-11),0)),True); c.ball((s*EX,EY,EZ),ER+.0001,.0006,cut=True)
        c.rod([(s*.0125,-.0950,.0820),(s*.0225,-.0840,.0690),(s*.0265,-.0780,.0520)],[.0012,.0018,.0012],.008,True)
    c.rod([(-.0210,-.0800,.0572),(-.0110,-.0905,.0622),(-.0030,-.0950,.0636),(0,-.0944,.0626),(.0030,-.0950,.0636),(.0110,-.0905,.0622),(.0210,-.0800,.0572)],[.0020,.0042,.0048,.0046,.0048,.0042,.0020],.004)
    c.rod([(-.0200,-.0795,.0558),(-.0095,-.0895,.0515),(0,-.0930,.0502),(.0095,-.0895,.0515),(.0200,-.0795,.0558)],[.0022,.0050,.0060,.0050,.0022],.0045)
    c.ball((0,-.0500,.0560),(.0220,.0250,.0120),.004,cut=True); c.ball((0,-.0820,.0570),(.0212,.0330,.0012),.0010,cut=True); c.ball((0,-.0990,.0572),(.0090,.0080,.0019),.0020,cut=True)
    c.rod([(0,-.0955,.0685),(0,-.0955,.0770)],[.0014,.0011],.004,True)
    stick=lambda p:(lambda p:p-grad(c,p[None])[0]*field(c,p[None])[0])(np.array(p))
    for pts in (((.004,-.085,.196),(.010,-.090,.178),(.005,-.092,.164),(.013,-.092,.150)),((.010,-.090,.178),(.022,-.088,.170),(.027,-.087,.158)),((-.034,-.072,.182),(-.028,-.080,.168),(-.033,-.082,.156))):
        v=[stick(p) for p in pts]; c.rod(v,.0020,.006); c.rod(v,.0009,.0010,True)
    for p,r in (((-.040,-.060,.086),.0030),((-.044,-.052,.080),.0022),((.038,-.050,.050),.0028),((.046,-.045,.112),.0022),((.030,-.080,.163),.0022)): c.ball(stick(p),(r*1.3,r*1.1,r),.005)
    c.rough(.016,.0006,5); c.rough(.0050,.00038,6); return c
LIPZ=.0570; WIDE=.0200
def jawed(P,k=1):                          # the scream: the same points, with the jaw torn down. Inside the lips the face parts; beside them the skin stretches
    x,y,z=P.T; ax=abs(x); dz=z-LIPZ; out=np.maximum(0,ax-WIDE+.001); tr=np.maximum(.0004,.0085*np.clip((ax-.006)/.0135,0,1)**2.2+out*1.6+np.maximum(0,y+.045)*.9); tr=np.minimum(tr,.040)
    w=ss(tr,-tr,dz)*ss(.030,-.012,y)*ss(-.055,.016,z+.35*np.minimum(0,y+.02)*-1*0); a=radians(25)*k*w; py,pz=.004,.088; Y,Z=y-py,z-pz
    Q=np.stack([x*(1-.16*k*w*ss(.01,.03,ax)),py+Y*np.cos(a)-Z*np.sin(a)*-1*-1,pz+Z*np.cos(a)+Y*np.sin(a)],1)
    Q[:,1]=py+Y*np.cos(a)-Z*np.sin(a); Q[:,2]-=.020*k*w; up=ss(.0004,.004,dz)*ss(.022,.0,dz)*ss(.024,.008,ax)*(y<-.06); Q[:,2]+=.0055*k*up; Q[:,1]+=.002*k*up; return Q
def face_paint(c,P):
    N=grad(c,P); x,y,z=P.T; ax=abs(x); J=0; hol=hollow(c,P,N,.008); fine=hollow(c,P,N,.0025); b=fb(P,.045,11); m=fb(P,.012,21); s=fb(P,.0035,31,3); front=ss(-.01,-.05,y)
    col=lay(np.tile([.585,.590,.500],(len(P),1)),(.430,.500,.455),ss(.42,.66,b)*.9); col=lay(col,(.610,.540,.400),ss(.50,.72,fb(P,.035,41))*.75); col=lay(col,(.345,.425,.400),ss(.140,.200,z)*ss(.35,.60,m)*.65)
    col=lay(col,(.700,.690,.610),front*(ga(ax,.043,.014)*ga(z,.097,.010)+ga(ax,0,.006)*ss(.085,.1,z)*ss(.13,.12,z)+ga(ax,0,.011)*ga(z,.029,.009))*.45)
    col=lay(col,(.330,.215,.190),ss(.55,.75,fb(P,.018,51))*.45)                                                                                   # bruises
    for sd,sz,w,k in ((61,.022,.016,.55),(71,.013,.020,.35)):
        ve=(1-ss(0,w,abs(fb(P,sz,sd,3)-.5)))*ss(.42,.6,fb(P,.04,sd+5,2))*(1-front*ss(.020,.011,ax)*ss(.070,.078,z)*ss(.142,.130,z)); col=lay(col,(.165,.215,.235),ve*k)
    dx,dz=ax-EX,z-EZ; r=np.hypot(dx/.0215,(dz+.001)/.0165)
    col=lay(col,(.235,.130,.125),front*(1-ss(.75,1.55,r+.35*(m-.5)))*.88); col=lay(col,(.075,.030,.034),front*(1-ss(.50,1.02,r+.25*(m-.5)))*.92)
    col=lay(col,(.300,.055,.045),front*ga(np.hypot(dx/.0128,dz/.0058),1,.16)*.75)                                                                 # raw rims
    drip=0                                                                                                                                         # blood that ran from her eyes, and dried
    for i,(x0,w,l,sgn) in enumerate(((.022,.0026,.060,-1),(.030,.0036,.075,-1),(.037,.0022,.038,-1),(.020,.0030,.052,1),(.028,.0024,.034,1),(.035,.0034,.070,1))):
        d=EZ-.006-z; wob=.0030*np.sin(z*210+i*2)+.006*(n3(np.stack([z*0,z*0,z],1),.012,80+i)-.5)+d*.06; drip=np.maximum(drip,(1-ss(w*.45,w,abs(x*sgn-x0-wob)+.0016*(s-.5)))*ss(-.001,.004,d)*(1-ss(l*.72,l,d))*(.65+.35*m))
    col=lay(col,(.255,.040,.030),drip*front*.90); col=lay(col,(.110,.014,.014),drip*front*ss(.5,.7,m)*.6)
    zl=np.where(z>.057-.5*J,z,z+J); lip=front*ss(.0250,.0185,ax)*ss(.0100,.0062,abs(zl-.0570-.0002)-.0006*(ax<.02))*ss(-.072,-.080,y)
    col=lay(col,(.150,.070,.065),lip*.92); col=lay(col,(.055,.020,.022),lip*ss(.45,.7,s)*.6); col=lay(col,(.190,.080,.055),front*ga(np.hypot(ax/.030,(zl-.055)/.016),1,.30)*ss(.4,.65,m)*.55)
    for i,(x0,w,l) in enumerate(((-.021,.0020,.030),(-.006,.0016,.020),(.012,.0024,.034),(.022,.0016,.018))):
        d=.052-J-z; col=lay(col,(.120,.028,.026),front*(1-ss(w*.5,w,abs(x-x0-.002*np.sin(z*260+i))))*ss(-.001,.003,d)*(1-ss(l*.7,l,d))*.85)
    col=lay(col,(.045,.010,.012),(ax<.024)*(abs(z-.0565)<.0135)*ss(-.0800,-.0700,y)*ss(.0,-.02,y))
    col=lay(col,(.100,.060,.050),fine*.75*ss(.25,.9,fine)); col=lay(col,(.160,.110,.095),ss(.35,.95,hol)*.55)
    hair=ss(.196,.206,z+.030*ss(-.02,-.08,y)*0-.10*ss(.0,.06,ax-.02)*0+.008*(m-.5))*1.; hl=ss(-.004,.004,z-(.203-1.5*np.maximum(0,ax-.030))+.006*(m-.5))*ss(.030,.045,z+.5*(y+.06)); col=lay(col,(.035,.034,.036),np.maximum(hl*(y<0),ss(-.02,.0,y-.10*(z<.05)))*.96)
    global ROUGH; inside=(ax<.024)*(abs(z-.0565)<.0135)*ss(-.0870,-.0800,y)*(y<0); ROUGH=np.clip(.40+.25*(m-.5)-.18*drip+.55*inside+.25*(y>0),.15,1)
    return np.clip(col*(.86+.28*s)[:,None],0,1),N
def eye_parts(mat,n=96,k=64):
    out=[]
    for s in (-1,1):
        t=np.linspace(0,pi*.62,k)[:,None]; a=np.linspace(0,2*pi,n,endpoint=False)[None]; look=V((-s*.030,-1,.13)).normalized(); q=V((0,-1,0)).rotation_difference(look); r=ER-.0001+.0005*np.exp(-(t/.42)**4)
        L=np.stack([(r*np.sin(t)*np.cos(a)),-r*np.cos(t)*np.ones_like(a),r*np.sin(t)*np.sin(a)],-1).reshape(-1,3); R_=np.array(q.to_matrix()); P=L@R_.T+np.array([s*EX,EY,EZ]); F=[[j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i] for j in range(k-1) for i in range(n)]
        d=np.repeat(t,n,1).ravel(); an=np.tile(a,(k,1)).ravel(); Q=np.stack([np.cos(an),np.sin(an),d*0],1)
        c=lay(np.tile([.660,.635,.540],(len(P),1)),(.470,.160,.120),(1-ss(0,.05,abs(fb(Q*1.0+d[:,None]*.4,.35,91,3)-.5)))*ss(.40,.95,d)*.8); c=lay(c,(.420,.220,.170),ss(.55,1.0,d)*.7)
        ir=.40; c=lay(c,(.455,.500,.480),1-ss(ir-.03,ir+.02,d)); c=lay(c,(.280,.330,.330),(1-ss(ir-.02,ir,d))*fb(Q,.16,95,3)*.9); c=lay(c,(.075,.080,.080),ga(d,ir,.035)*.85); c=lay(c,(.020,.018,.018),1-ss(.095,.125,d))
        c=lay(c,(.06,.03,.03),ss(.0015,.0048,P[:,2]-EZ)*.55); out.append(solid('Eye',P,F,c,mat=mat))
    return out
def teeth(mat,k=0):
    R=random.Random(8); m=M()
    for up in (1,-1):
        for i in range(10):
            a=(i-4.5)*.235; x=.0185*sin(a); y=-.0460-.0262*cos(a)+(.004 if up<0 else 0); z=.0660 if up>0 else .0480; ln=R.uniform(.0070,.0105); w=R.uniform(.0018,.0024); ti=R.uniform(-.14,.14)
            m.rings([[(x+cos(a)*u*w*q-sin(a)*v_*.0014*q+ti*t*ln,y+sin(a)*u*w*q-cos(a)*v_*.0014*q,z-up*ln*t+up*.002) for u,v_ in ((-1,-.6),(-.5,-1),(.5,-1),(1,-.6),(1,.8),(-1,.8))] for t,q in ((0,.85),(.45,1.05),(.85,.95),(1,.5))],'Bone')
    P=np.array([tuple(p) for p in m.v]); t=fb(P,.004,7,3); c=lay(np.tile([.60,.53,.36],(len(P),1)),(.27,.16,.08),ss(.35,.7,t)); low=P[:,2]<.0575
    if k: Q=P.copy(); Q[:,1]=np.minimum(Q[:,1],-.03); D=P.copy(); S=Q.copy(); S[:,2]=.050; D=P+(jawed(S*[0,1,1],k)-S*[0,1,1]); P=np.where(low[:,None],D,P+[0,.001,.003*k])
    return solid('Teeth',P,m.f,c,mat=mat,smooth=False)

# the rest of her, in metres for a woman of 1.70; the whole is made larger at the end
PIV=np.array([0,-.040,1.455]); SHO=np.array([.150,.004,1.372])
RZ=[.06,.30,.60,.90,1.06,1.13,1.18,1.25,1.32,1.375,1.415]; RW=[.285,.245,.208,.172,.142,.132,.134,.152,.160,.150,.088]; RD=[.235,.200,.168,.142,.116,.106,.110,.122,.108,.080,.060]; RC=[.010,.010,.008,.004,.0,.0,-.002,-.010,-.004,.004,.004]
def robe_r(th,z):                         # th: 0 in front (-Y), growing to her left
    w,d,cy=(st_curve(z,RZ,q) for q in (RW,RD,RC)); S,C=np.sin(th),np.cos(th); r=1/np.sqrt((S/w)**2+(C/d)**2)
    P=np.stack([np.sin(th)*1.6,np.cos(th)*1.6,z*.55],-1).reshape(-1,3); wob=(fb(P,.5,301,3).reshape(th.shape)-.5)*3.2; low=ss(1.12,.35,z)
    f=.55*np.cos(11*th+wob)+.30*np.cos(17*th-1.7*wob+1)+.25*np.cos(6*th+.5*wob+2); up=.25*np.cos(26*th+wob*2)*ss(1.06,1.12,z)*ss(1.30,1.16,z)
    bust=.020*ga(z,1.245,.045)*ga(abs(np.angle(np.exp(1j*th)))-.50,0,.36); return r+.034*low*f*(.5+.5*low)+.0035*(1-low)*f+.0045*up+bust,cy,f
def robe_p(th,z): r,cy,f=robe_r(th,z); return np.stack([r*np.sin(th),cy-r*np.cos(th),z],-1),f
IV=(.690,.665,.600); RED=(.300,.035,.035); BLOOD=(.235,.018,.018)
def trim(c,u,v,t,a=(.235,.205,.175),b=(.445,.385,.290)):      # a woven border. u: along it in pattern lengths, v: 0..1 across
    pat=((np.abs((u%1)-.5)*2+np.abs(v-.5)*2.4)<.95)^((np.abs((u%1)-.5)*2+np.abs(v-.5)*2.4)<.45)|(np.abs((u*2%1)-.5)*2<.22)&(np.abs(v-.5)<.30); c=lay(c,a,t); c=lay(c,b,t*pat*.85); return lay(c,(.15,.12,.10),t*((v<.10)|(v>.90)))
def cloth_age(c,P,f,k=1):
    n=fb(P,.16,311); m=fb(P,.035,321); c=lay(c,(.455,.420,.345),ss(.45,.72,n)*.60*k); c=lay(c,(.315,.290,.240),ss(.52,.75,fb(P,.07,331))*ss(.9,.2,P[:,2])*.60*k); c=lay(c,(.350,.325,.285),ss(-.1,-.9,f)*.42); c=lay(c,(.400,.400,.330),ss(.6,.78,m)*.4*k); return c*(.90+.20*n3(P,.0018,341))[:,None]
def torn(X,Y,base,slits,holes,seed,thread=900):      # X: metres round her, Y: metres up from the edge. >1: gone; .7 to 1: frayed
    R=np.random.default_rng(seed); G=np.stack([X,Y,X*0],1); wob=(fb(G,.030,seed+1,4)-.5); fine=(fb(G,.007,seed+2,3)-.5); e=np.zeros(len(X)); span=(X.min(),X.max())
    e=np.maximum(e,1.0+(base*(.25+1.5*np.clip(fb(np.stack([X,X*0,X*0],1),.055,seed+3,4)-.25,0,1))+.012*fine-Y)/.030)
    for a0,h,w in slits:
        u=np.clip(Y/h,0,1.2); d=abs(X-a0-.030*(n3(np.stack([Y*0,Y,Y*0],1),.09,int(seed+a0*1000)%9999)-.5)-wob*.012-fine*.006); hw=w*np.clip(1-u,0,1)**.7+.0006; e=np.maximum(e,np.where(u<1,1.0+(hw-d)/.016,0))
    for a0,y0,rx,ry in holes: q=np.hypot((X-a0+wob*.030+fine*.012)/rx,(Y-y0+wob*.045-fine*.014)/ry); e=np.maximum(e,1+(1-q)*min(rx,ry)/.018)
    keep=(abs(np.sin(Y*thread+wob*9))>.992)|(abs(np.sin(X*thread*.8+wob*14))>.996); return np.where(keep&(e>1.0)&(e<1.9)&(fb(G,.02,seed+5,2)>.50),.9,e)
def old(c,e,P):                            # brown, dirty edges
    c=lay(c,(.300,.235,.160),ss(.10,.95,e)*.55); return lay(c,(.120,.088,.060),ss(.62,1.0,e)*.80)
def rotten(c,P,k=1):                       # a hundred and fifty years in the ground
    a=fb(P,.20,601); b=fb(P,.055,611); d=fb(P,.014,621,3); c=lay(c,(.520,.430,.285),ss(.38,.66,a)*.55*k); c=lay(c,(.285,.225,.150),ss(.50,.70,b)*.55*k); rim=ga(b,.52,.018); c=lay(c,(.230,.165,.100),rim*.45*k); return lay(c,(.150,.165,.125),ss(.60,.72,d)*ss(.45,.62,a)*.60*k)
def robe(th,zz):
    nt,nz=len(th),len(zz); T,Zn=np.meshgrid(th,zz)
    rag=.020*(fb(np.stack([np.sin(th)*.3,np.cos(th)*.3,th*0],1),.06,351,4)-.5)+.012*ss(.62,.8,fb(np.stack([np.sin(th),np.cos(th),th*0],1),.10,352,2)); front=np.exp(-(th/.62)**2); top=1.412-.085*front; z0=.075+rag
    Z=z0[None]+(top-z0)[None]*Zn; P,f=robe_p(T,Z); P=P.reshape(-1,3); f=f.ravel(); t_,z=T.ravel(),Z.ravel()
    c=np.tile(IV,(len(P),1)); x=P[:,0]; fr=(abs(t_)<1.3)
    v_=.012+np.maximum(0,z-1.175)*.15; c=lay(c,RED,fr*(z>1.17)*(abs(x)<v_)); c=lay(c,(.38,.31,.22),fr*(z>1.17)*(abs(abs(x)-v_-.006)<.007)); c=lay(c,(.12,.09,.07),fr*(z>1.17)*(abs(abs(x)-v_-.0135)<.0016))
    c=rotten(c,P); c=lay(c,(.255,.040,.034),fr*(z>1.17)*(abs(x)<v_)*.62); c=cloth_age(c,P,f); c=trim(c,t_/(2*pi)*44,(z-1.122)/.052,(abs(z-1.148)<.026)*.95); h0=np.tile(z0,nz); c=trim(c,t_/(2*pi)*64,(z-h0-.016)/.060,((z-h0>.016)&(z-h0<.076))*.92); c=lay(c,(.33,.045,.045),(z-h0<.016)*.95); c=lay(c,(.36,.33,.27),ga(z-h0,.100,.004)*.6)
    Q=np.stack([P[:,0],P[:,1],P[:,2]*.26],1); g=fb(Q,.040,361,5); sp=fb(P,.016,371,3); low=ss(.74,.12,z); mid=np.exp(-(t_/.50)**2)                       # blood: soaked up from the hem, run down the middle, and spattered
    sm=g+.26*mid*low+.15*low-.16*ss(.50,.72,z)-.10*(1-low)-.07*ss(.62,.50,fb(P,.22,365,2)); soak=ss(.615,.665,sm)*(.45+.55*low); c=lay(c,(.400,.075,.060),ss(.545,.63,sm)*low*.45); c=lay(c,(.300,.022,.020),soak*.90); c=lay(c,(.120,.012,.012),soak*ss(.52,.72,sp)*.55)
    c=lay(c,BLOOD,ss(.765,.79,sp+.10*low)*ss(1.05,.5,z)*.9); run=0
    Q2=np.stack([P[:,0],P[:,1],P[:,2]*.10],1); str_=fb(Q2,.016,367,3)
    for i,(a0,w,z1,z2) in enumerate(((.02,.016,1.12,.25),(-.085,.010,.96,.42),(.075,.009,.90,.38))): run=np.maximum(run,(1-ss(w*.35,w,abs(x-a0-.05*(z1-z)*a0*4)+.010*(str_-.45)*1.6))*ss(z1,z1-.05,z)*ss(z2,z2+.25,z)*fr*ss(.34,.52,str_+.25*(z<.7)))
    c=lay(c,(.290,.024,.022),run*.72); c=lay(c,(.120,.095,.065),ss(.20,.07,z+.06*(g-.5))*.50); c=lay(c,(.155,.120,.080),ss(.55,.70,fb(P,.05,381))*ss(.5,.1,z)*.6)
    R=np.random.default_rng(71); A=.24; slits=[(x_,h,w) for x_,h,w in ((-.055,.60,.030),(.125,.44,.026),(-.215,.36,.022),(.290,.52,.024),(-.390,.30,.022),(.47,.38,.024),(-.56,.46,.026),(.66,.30,.02))]+[(R.uniform(-.74,.74),R.uniform(.06,.24),R.uniform(.006,.018)) for _ in range(34)]
    holes=[(.085,.66,.022,.050),(-.120,.74,.014,.034),(-.045,.90,.010,.022),(.160,.52,.018,.030),(-.260,.62,.022,.045),(.330,.78,.020,.050),(-.430,.70,.030,.060),(.56,.85,.026,.05),(.115,1.155,.016,.030),(-.135,1.125,.012,.034),(-.07,.50,.012,.02),(.22,.95,.010,.03)]+[(R.uniform(-.74,.74),R.uniform(.25,1.1),R.uniform(.004,.010),R.uniform(.005,.014)) for _ in range(40)]
    e=torn(t_*A,z-h0,.045,slits,holes,700); c=old(c,e,P); N_=np.stack([np.sin(t_),-np.cos(t_),t_*0],1); P=P+N_*(ss(.45,1.0,e)*(.016*(fb(P,.05,641,2)-.35)))[:,None]; return P,c,e
def torso():
    c=Clay((-.19,-.13,1.22),(.19,.12,1.48),.0016); c.rod([(0,-.018,1.47),(0,.004,1.36)],[.030,.036],.02); c.ball((0,.0,1.30),(.135,.072,.100),.03)
    for s in (-1,1): c.rod([(s*.02,.01,1.400),(s*.085,.012,1.378),(s*.112,.008,1.335)],[.024,.017,.016],.03); c.rod([(s*.010,-.052,1.372),(s*.050,-.048,1.380),(s*.088,-.026,1.380)],[.0060,.0068,.0050],.008); c.rod([(s*.030,-.010,1.46),(s*.009,-.050,1.372)],[.0065,.0060],.010)
    for i in range(5): c.rod([(-.085,-.050,1.330-i*.018),(0,-.066,1.338-i*.018),(.085,-.050,1.330-i*.018)],.0052,.007)
    c.rough(.02,.0012,3); return c
def skin_paint(c,P,N,dark=None):
    b=fb(P,.05,411); m=fb(P,.014,421); hol=hollow(c,P,N,.007); col=lay(np.tile([.560,.565,.475],(len(P),1)),(.410,.480,.440),ss(.42,.64,b)*.9); col=lay(col,(.560,.480,.340),ss(.52,.72,fb(P,.03,431))*.7); col=lay(col,(.300,.190,.160),ss(.56,.75,fb(P,.022,441))*.55)
    col=lay(col,(.150,.195,.210),(1-ss(0,.018,abs(fb(P,.030,451,3)-.5)))*ss(.4,.6,fb(P,.05,455,2))*.5); col=lay(col,(.140,.095,.075),hol*.7)
    if dark is not None: col=lay(col,(.190,.105,.070),dark*.75); col=lay(col,(.055,.038,.032),ss(.45,1,dark)*.9)
    return col*(.88+.24*n3(P,.0035,461))[:,None]
def arm(mskin,mcloth):                    # her right one, from the shoulder; returns loose pieces to mirror
    el=np.array([-.062,.018,-.275]); wr=np.array([-.108,-.018,-.505]); c=Clay((-.175,-.10,-.56),(.05,.07,.04),.0015); c.rod([(-.014,0,-.045),el*.5+[-.004,.004,0],el],[.026,.026,.022],.01); c.rod([el,el*.55+wr*.45,wr],[.0235,.0220,.0145],.012); c.ball(el+[-.004,.013,0],(.014,.014,.018),.012); c.ball(wr+[-.012,.004,.012],.0085,.010)
    for a,b_ in (((-.010,-.020,.0),(-.002,-.014,0)),((.006,-.018,0),(.004,-.014,0))): c.rod([el+np.array(a)+[0,0,-.03],wr+np.array(b_)],[.0040,.0030],.007)
    c.rough(.018,.0012,9); c.rough(.006,.0004,10); P,F=raw(c); N=grad(c,P); d=ss(-.36,-.53,P[:,2]); out=[(P,F,skin_paint(c,P,N,d*.55),mskin,np.full(len(P),.42))]
    k=.76; fr=axes((-.16,-.10,-1),(-1,.10,.10)); H=pose(HIS,*REST); vs,fs=flesh(HIS,H,.0013,10**7,.03,False,.0005,4); L=np.array([tuple(v) for v in vs]); R_=np.array(fr); hand=lambda Q:(np.asarray(Q)*k)@R_.T+wr+np.array([0,0,.004]); P=hand(L); dk=ss(.085,.215,L[:,0]+.02*(fb(L,.03,471)-.5)); n=np.array([1.,0,0]); col=lay(np.tile([.545,.545,.455],(len(P),1)),(.400,.465,.425),ss(.42,.64,fb(P,.03,481))*.9); col=lay(col,(.300,.190,.150),ss(.55,.75,fb(P,.018,491))*.6); col=lay(col,(.205,.110,.075),dk*.85); col=lay(col,(.050,.034,.030),ss(.45,1,dk)*.92); out.append((P,fs,col*(.86+.28*n3(P,.0035,495))[:,None],mskin,np.full(len(P),.40)))
    m=M(); Rn=random.Random(3)
    for i,f in enumerate(H): claw(m,f,(thick(HIS)[5]*HIS.R[i] if i<4 else HIS.TR[5]),Rn,.75)
    Q=hand([tuple(v) for v in m.v]); out.append((Q,m.f,np.tile([.075,.055,.045],(len(Q),1)),mskin,np.full(len(Q),.3)))
    global WR,EL; WR,EL=wr,el
    for z_ in (-.462,-.472):                # a thong round her wrist
        C=np.array([np.interp(z_,[wr[2],el[2]],[wr[0],el[0]]),np.interp(z_,[wr[2],el[2]],[wr[1],el[1]]),z_]); a=np.linspace(0,2*pi,40,endpoint=False); b=np.linspace(0,2*pi,10,endpoint=False); A,B_=np.meshgrid(a,b); r=.0205+.0034*np.cos(B_); P=np.stack([C[0]+r*np.cos(A),C[1]+r*np.sin(A),C[2]+.0034*np.sin(B_)+.003*np.cos(A)],-1).reshape(-1,3); out.append((P,[[j*40+i,j*40+(i+1)%40,((j+1)%10)*40+(i+1)%40,((j+1)%10)*40+i] for j in range(10) for i in range(40)],np.tile([.17,.10,.065],(len(P),1)),mskin,np.full(len(P),.6)))
    return out
def sleeve(th,t,seed):
    T,U=np.meshgrid(th,t); zc=.040-.385*U; cx=np.interp(-zc,[-.03,0,.275,.40],[.012,-.004,-.066,-.096]); cy=.010+.008*U                # a wide sleeve, open at the end
    w=np.interp(U,[0,.03,.08,.16,.3,.6,1],[.001,.024,.040,.050,.055,.076,.106]); dp=np.interp(U,[0,.03,.08,.16,.3,.6,1],[.001,.030,.050,.057,.060,.074,.090]); wob=fb(np.stack([np.sin(T)*.5,np.cos(T)*.5,U],-1).reshape(-1,3),.35,501,3).reshape(T.shape); f=np.cos(7*T+6*wob)*.6+.4*np.cos(12*T-5*wob); q=1+(.03+.10*U)*f*.8
    sag=.045*U**2*(np.cos(T-pi*1.15)*.5+.5); P=np.stack([cx+w*q*np.cos(T)*1.,cy+dp*q*np.sin(T),zc-sag+.010*(fb(np.stack([np.sin(T),np.cos(T),T*0],-1).reshape(-1,3),.25,511).reshape(T.shape)-.5)*U],-1).reshape(-1,3)
    u=U.ravel(); c_=cloth_age(rotten(np.tile(IV,(len(P),1)),P+[seed*.3,0,1.37]),P+[0,0,1.37],f.ravel()); c_=trim(c_,T.ravel()/(2*pi)*26,(u-.845)/.125,((u>.845)&(u<.97))*.9,(.215,.225,.235),(.430,.375,.265)); c_=lay(c_,RED,(u>.97)*.95); g=fb(P,.03,521,4); c_=lay(c_,BLOOD,ss(.67,.71,g+.10*(u-.6))*.85)
    R=np.random.default_rng(seed); X=(T.ravel()-pi)*.088; Y=(1-u)*.385; sl=[(R.uniform(-.26,.26),h,w) for h,w in ((.26,.018),(.20,.020),(.16,.016),(.12,.014),(.10,.012))]+[(R.uniform(-.26,.26),R.uniform(.03,.10),R.uniform(.004,.011)) for _ in range(12)]; ho=[(R.uniform(-.26,.26),R.uniform(.08,.32),R.uniform(.006,.020),R.uniform(.010,.035)) for _ in range(13)]
    e=torn(X,Y,.035,sl,ho,seed*13+5); c_=old(c_,e,P); return P,c_,e
def foot(mskin):
    c=Clay((-.15,-.20,-.006),(-.005,.08,.80),.0019); X=-.072; c.rod([(-.082,.0,.80),(-.078,.004,.50),(X,.020,.34),(X,.022,.10),(X,.018,.055)],[.056,.036,.040,.025,.029],.02); c.ball((-.078,-.018,.49),(.026,.022,.034),.02); c.ball((X,.034,.026),(.025,.030,.026),.02); c.rod([(X,.010,.045),(X-.004,-.055,.036),(X-.006,-.100,.022)],[.030,.027,.020],.02); c.rod([(X-.022,-.02,.016),(X-.030,-.095,.013)],[.016,.014],.02); c.rod([(X+.016,-.03,.018),(X+.018,-.100,.016)],[.014,.015],.02)
    for s_ in (-1,1): c.ball((X+s_*.027,.016,.070),.012,.012)
    for i,(dx,l,r) in enumerate(((.020,.040,.0118),(.003,.040,.0088),(-.010,.035,.0082),(-.022,.028,.0078),(-.033,.018,.0076))): c.rod([(X+dx,-.100,.017),(X+dx*1.08,-.100-l*.6,.0165),(X+dx*1.10,-.100-l,.0100)],[r,r*.92,r*.95],.004)
    c.rough(.012,.0008,7); P,F=raw(c); N=grad(c,P); return [(P,F,skin_paint(c,P,N,ss(.14,-.01,P[:,2])*.8+.3*ss(-.10,-.14,P[:,1])),mskin,np.full(len(P),.5))]
_tab=None
def wide(a,z):
    global _tab
    if _tab is None: A,Z=np.meshgrid(np.linspace(-pi,pi,181),np.linspace(.5,1.41,92)); _tab=robe_r(A,Z)[0]
    i=min(max((a+pi)/(2*pi)*180,0),179.999); j=min(max((z-.5)/.01,0),90.999); i0,j0=int(i),int(j); u,v=i-i0,j-j0; t=_tab
    return (t[j0,i0]*(1-u)+t[j0,i0+1]*u)*(1-v)+(t[j0+1,i0]*(1-u)+t[j0+1,i0+1]*u)*v
TIPPED=None                                # how her head is held, set before the hair is made

# hair as layered locks: flat strips that carry a picture of fine strands, clear between them
def hair_picture(path,n=2048,cols=4):
    yy=np.arange(n); A=np.zeros((n,n),np.float32); B=np.zeros((n,n),np.float32); rng=np.random.default_rng(12); cw=n/cols; v=yy/n              # v: 0 at the root, 1 at the tip
    for c_ in range(cols):
        k=rng.uniform(1.6,2.4); ph=rng.uniform(0,6.3)
        mid=[(rng.uniform(.16,.84),rng.uniform(.25,1.0),rng.uniform(0,6.3)) for _ in range(9 if c_<3 else 5)]
        for i in range(150 if c_<3 else 42):
            m0,mt_,mp=mid[i%len(mid)]; u0=np.clip(m0+rng.normal(0,.045),.06,.94); end=min(1,rng.beta(5,1.3)*1.02)*(1-.25*abs(u0-.5)); spread=1-.10*np.sin(pi*v)-.38*v**2.2; x=.5+(u0-.5)*spread+.030*np.sin(v*6.28*k+mp+rng.normal(0,.25))*(.3+v)+.010*np.sin(v*6.28*rng.uniform(4,8)+rng.uniform(0,6.3))*(.2+v)+rng.normal(0,.05)*v**2
            w=rng.uniform(.9,2.2)*np.clip((end-v)/.18,0,1)**.5; tone=np.clip(mt_*rng.uniform(.45,1.25),0,1)*(.80+.20*np.sin(v*6.28*2.3+mp)); cx=(c_+np.clip(x,.03,.97))*cw; keep=(v<end)
            for d in range(-3,4):
                px=np.floor(cx).astype(int)+d; cov=np.clip(w/2+.5-np.abs(px+.5-cx),0,1)*keep; ok=(px>=0)&(px<n); r_,p_=yy[ok],px[ok]; new=cov[ok]; old=A[r_,p_]; B[r_,p_]=np.where(new>.25,B[r_,p_]*(1-new)+tone*new,B[r_,p_]); A[r_,p_]=np.maximum(old,new)
    shade=B**1.35; col=np.stack([.205*shade+.018,.172*shade+.016,.150*shade+.016],-1); img=np.dstack([np.clip(col,0,1),A])[::-1]
    im=bpy.data.images.new('hair',n,n,alpha=True); im.alpha_mode='CHANNEL_PACKED'; im.pixels.foreach_set(img.astype(np.float32).ravel()); im.filepath_raw=path; im.file_format='PNG'; im.save(); return im
def locks(seed=6):
    R=random.Random(seed); C=np.array([0,.016,.166]); E0=np.array([.0700,.0900,.0790]); TM=np.array(TIPPED); TI=np.linalg.inv(TM); T=lambda P,M_:P@M_[:3,:3].T+M_[:3,3]; VS,FS,UV=[],[],[]
    def one(s,t,th,L,w,lift,col,wild=1,wave=1,lock=(0,.095,.013,1)):
        e=E0+lift; y0=-.072+.150*t; r0=np.array([s*.0005,y0-C[1],0]); r0[2]=E0[2]*max(0,1-(r0[1]/E0[1])**2)**.5; d0=r0/E0; d0/=np.linalg.norm(d0); d1=np.array([s*sin(th),-cos(th),-.25]); d1/=np.linalg.norm(d1); om=math.acos(np.clip(d0@d1,-1,1)); P=[]; K=17; arc=om*.083; al=np.cross(d1,d0); al/=np.linalg.norm(al); oh=np.array([s*sin(th),-cos(th),0])
        ph=lock[0]+R.uniform(-.40,.40); wl=lock[1]*R.uniform(.98,1.02); am=lock[2]*wave*R.uniform(.85,1.15); turn=lock[3]        # neighbours wave together, so nothing tangles
        for k in np.linspace(0,1,K):       # the curl starts at the parting and runs on down without a break
            q_=(sin((1-k)*om)*d0+sin(k*om)*d1)/max(sin(om),1e-4); f_=k*arc/wl*6.28+ph; A=am*ss(-.04,.34,k); P.append(C+q_*e+al*A*.95*sin(f_)+q_*(A*.62*(1+cos(f_)*turn)))
        ph+=arc/wl*6.28; P=np.array(P); P+=grad(HEADC,P)*np.maximum(0,.0025+lift*.3-field(HEADC,P))[:,None]; p=T(P-al*(am*.95*sin(ph))-oh*(am*.62*(1+cos(ph)*turn)),TM)[-1]; n=max(12,int(L/wl*9)); dr=(R.uniform(-.016,.016)*wild,R.uniform(-.008,.012)*wild); Q=[]; yy=p[1]; frontal=th<radians(96)
        for k in range(1,n+1):
            u=k/n; z=p[2]-u*L; x=p[0]+dr[0]*u; y=p[1]+dr[1]*u; zc=min(z,1.40); cl_=.008+lift*.9+am*.5; fa=float(ss(1.455,1.385,z) if frontal else ss(1.500,1.428,z))
            if fa>0:
                if frontal: x*=(1-.10*fa)
                q=y
                for _ in range(60):
                    if math.hypot(x,q-.002)>=wide(math.atan2(x,-(q-.002)),zc)+cl_: break
                    q+=-.004 if frontal else .004
                y=y+(q-y)*fa
            yy+=(y-yy)*.4; A=am*(1+.25*u); f_=u*L/wl*6.28+ph; gx,gy=al[0]*A*sin(f_)+oh[0]*A*.75*(cos(f_)*turn),al[1]*A*sin(f_)+oh[1]*A*.75*(cos(f_)*turn); Q.append([x+gx,yy+gy,z+A*.22*sin(2*f_)])
        Q=T(np.array(Q),TI); near=Q[:,2]>-.02; Q[near]+=(grad(HEADC,Q)*np.maximum(0,.0035+lift*.25-field(HEADC,Q))[:,None])[near]; P=np.vstack([P,Q]); m_=len(P)
        ln=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]); ln/=ln[-1]; o=sum(len(v) for v in VS); row=[]; uv=[]; c0=col/4; prev=None; tw=R.uniform(-.5,.5); X_=(-1,0,1) if w>.0125 else (-1,1)
        for i in range(m_):
            d=P[min(i+1,m_-1)]-P[max(i-1,0)]; d/=np.linalg.norm(d); o_=P[i]-np.array([0,.016,min(P[i][2],.166)]); o_=o_-d*(o_@d); o_/=max(np.linalg.norm(o_),1e-6); o_=o_ if prev is None else (prev*.6+o_*.4); o_=o_-d*(o_@d); o_/=max(np.linalg.norm(o_),1e-6); prev=o_; a=np.cross(d,o_); an=tw*ln[i]*2+.55*sin(ln[i]*L/wl*6.28+ph)*ss(.02,.15,ln[i]); a=a*cos(an)+o_*sin(an); nn=np.cross(a,d); W_=w*(.55+.45*min(1,i/4))*(1-.25*ln[i])
            for j,x in enumerate(X_): row.append(P[i]+a*W_*x-nn*abs(x)*W_*.22*np.sign(nn@o_)); uv.append((c0+(.5+x*.5)*.25,1-ln[i]))
        VS.append(np.array(row)); UV.append(np.array(uv)); q_=len(X_); FS.extend([[o+i*q_+j,o+i*q_+j+1,o+(i+1)*q_+j+1,o+(i+1)*q_+j] for i in range(m_-1) for j in range(q_-1)])
    for lay_,(cnt,lf,wd) in enumerate(((40,.0010,.0225),(56,.0050,.0140),(56,.0090,.0115),(36,.0140,.0092))):
        for s in (-1,1):
            lock=None
            for i in range(cnt):
                if i%(4 if lay_ else 6)==0: lock=(R.uniform(0,6.3),R.uniform(.078,.112),(.0095,.0125,.0135,.0150)[lay_]*R.uniform(.8,1.2),R.choice((-1,1)))
                t=((i+R.random()*.8)/cnt)**.92; lo_=(44,41,38,36)[lay_]; one(s,min(1,t*.96+R.uniform(0,.03)),radians(lo_+(178-lo_)*t+R.uniform(-3,3)),R.uniform(.52,.72)*(1 if R.random()<.8 else .75),wd*R.uniform(.75,1.25),lf+R.uniform(0,.004),R.randrange(3) if R.random()<(1,.9,.8,.6)[lay_] else 3,.5+.3*lay_,1,lock)
            if lay_==3:
                for i in range(26): one(s,R.uniform(0,1),radians(R.uniform(36,176)),R.uniform(.35,.70),R.uniform(.007,.013),R.uniform(.014,.026),3,2.2,1.2,(R.uniform(0,6.3),R.uniform(.07,.12),R.uniform(.012,.019),R.choice((-1,1))))      # flyaways
    for s,th,L,w in ((1,30,.50,.0090),(-1,27,.46,.0080),(-1,35,.56,.0110),(1,37,.56,.0115),(1,20,.36,.0050),(-1,17,.30,.0042)): one(s,R.uniform(0,.05),radians(th),L,w,.012,3,1,.9)          # loose wisps over her face
    return np.vstack(VS),FS,np.vstack(UV)

# ---------------------------------------------------------------- made lighter, baked and put together
SIZE=1.38
def lighter(P,F,tris):
    o=solid('l',P,F); a=o.modifiers.new('d','DECIMATE'); a.ratio=min(1,tris/sum(len(f)-2 for f in F)); e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data; r=np.array([v.co[:] for v in e.vertices]),[list(f.vertices) for f in e.polygons]; bpy.data.objects.remove(o); return r
def joined(parts):                         # [(points, faces, ...)] -> one
    V_,F_,rest=[],[],[]; o=0
    for p in parts: V_.append(np.asarray(p[0])); F_+=[[int(i)+o for i in f] for f in p[1]]; o+=len(p[0]); rest.append(p[2:])
    return (np.vstack(V_),F_,*[np.concatenate(q) for q in zip(*rest)])
def glow(channel):                         # a material that shows painted points as they are, for baking
    m=bpy.data.materials.new('glow'); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); a=t.nodes.new('ShaderNodeVertexColor'); a.layer_name='Col'; e=t.nodes.new('ShaderNodeEmission'); o=t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(a.outputs[channel],e.inputs[0]); t.links.new(e.outputs[0],o.inputs[0]); return m
def unwrap(o,box):                         # cut up and laid flat, inside this part of the picture
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=radians(62),island_margin=.004,area_weight=.2,scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT')
    l=o.data.uv_layers.active.data; u=np.empty(len(l)*2); l.foreach_get('uv',u); u=u.reshape(-1,2); lo,hi=u.min(0),u.max(0); u=(u-lo)/(hi-lo); x0,y0,x1,y1=box; l.foreach_set('uv',(u*[x1-x0,y1-y0]+[x0,y0]).astype(np.float32).ravel())
def bake(name,pairs,n,near=.0035):   # pairs: (fine object, light object). Writes _BaseColor, with how smooth it is in its alpha, and _Normal. What nothing is baked onto is down her throat: nearly black
    sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=1; sc.cycles.device='CPU'; pics={}
    for kind in ('Color','Alpha','NORMAL'):
        im=bpy.data.images.new(name+kind,n,n,float_buffer=kind=='NORMAL'); im.colorspace_settings.name='sRGB' if kind=='Color' else 'Non-Color'; im.generated_color=(.5,.5,1,1) if kind=='NORMAL' else (.020,.004,.004,1) if kind=='Color' else (.75,.75,.75,1); m=bpy.data.materials.new('t'); m.use_nodes=True; t=m.node_tree.nodes.new('ShaderNodeTexImage'); t.image=im; m.node_tree.nodes.active=t; g_=glow('Alpha' if kind=='Alpha' else 'Color')
        for hi,lo in pairs:
            keep=list(lo.data.materials); lo.data.materials.clear(); lo.data.materials.append(m); hi.data.materials.clear(); hi.data.materials.append(g_); bpy.ops.object.select_all(action='DESELECT'); hi.select_set(True); lo.select_set(True); bpy.context.view_layer.objects.active=lo
            bpy.ops.object.bake(type='NORMAL' if kind=='NORMAL' else 'EMIT',use_selected_to_active=True,cage_extrusion=near,max_ray_distance=near*2.5,margin=12,use_clear=False); lo.data.materials.clear(); [lo.data.materials.append(k) for k in keep]
        a=np.empty(n*n*4,np.float32); im.pixels.foreach_get(a); pics[kind]=a.reshape(n,n,4)
    picture(name+'_BaseColor',np.dstack([pics['Color'][...,:3],1-pics['Alpha'][...,:1]])); picture(name+'_Normal',pics['NORMAL'][...,:3])
def picture(name,a):                       # a[0] is the bottom row
    h,w=a.shape[:2]; a=a if a.shape[2]==4 else np.dstack([a,np.ones((h,w))]); im=bpy.data.images.new(name,w,h,alpha=True); im.alpha_mode='CHANNEL_PACKED'; im.colorspace_settings.name='Non-Color'; im.pixels.foreach_set(np.clip(a,0,1).astype(np.float32).ravel()); im.filepath_raw=f'{TEX}/{name}.png'; im.file_format='PNG'; im.save(); print('painted',name)
def cloth(make,name,low,pic,box=None):     # the mesh, and the picture with what is torn off cut out
    (nu,nv),(w,h)=low,pic; a,b=make.span; P,_,e=make(np.linspace(a,b,nu+1),np.linspace(0,1,nv+1)); E=e.reshape(nv+1,nu+1)
    u,v=np.meshgrid(np.linspace(0,1,nu+1),np.linspace(0,1,nv+1)); uv=np.stack([u.ravel(),v.ravel()],1)
    Q,c,e=make(a+(b-a)*(np.arange(w)+.5)/w,(np.arange(h)+.5)/h); there=e.reshape(h,w)<=1.0; G=Q.reshape(h,w,3); H=(-.0011*fb(Q,.006,901,2)-.0035*fb(Q,.030,911,3)+.0012*ss(.6,1,e)).reshape(h,w); du=np.linalg.norm(np.gradient(G,axis=1),axis=2)+1e-6; dv=np.linalg.norm(np.gradient(G,axis=0),axis=2)+1e-6; nx,ny=-np.gradient(H,axis=1)/du,-np.gradient(H,axis=0)/dv; l=np.sqrt(nx*nx+ny*ny+1)
    F=[]
    for j in range(nv):
        for i in range(nu):
            if there[j*h//nv:(j+1)*h//nv+1,i*w//nu:(i+1)*w//nu+1].any(): k=j*(nu+1)+i; F.append([k,k+1,k+nu+2,k+nu+1])
    return P,F,uv,np.dstack([c.reshape(h,w,3),there]),np.stack([nx/l,ny/l,1/l],-1)*.5+.5
def piece(P,F,uv,mat): return solid('p',P,F,uv=uv,mat=MATS[mat])
def together(name,objs,at):                # joined into one, measured from `at`, and made her size
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in objs]; bpy.context.view_layer.objects.active=objs[0]
    if len(objs)>1: bpy.ops.object.join()
    o=objs[0]; o.name=o.data.name=name; at=V(at); sets=[k.data for k in o.data.shape_keys.key_blocks] if o.data.shape_keys else [o.data.vertices]
    for q in sets:
        for d in q: d.co=(d.co-at)*SIZE
    if o.data.shape_keys:
        for v,d in zip(o.data.vertices,sets[0]): v.co=d.co
    o.location=at*SIZE; return o
def build():
    global HEADC,TIPPED
    for n in ('GhostFace','GhostSkin','GhostRobe','GhostSleeves','GhostHair'): MATS[n]=bpy.data.materials.new(n)
    c=HEADC=head_clay(.0009); P,F=raw(c); col,_=face_paint(c,P); hi=solid('hi',P,F,col,rough=ROUGH); p,f=lighter(P,F,26000); lo=solid('lo',p,f,mat=MATS['GhostFace']); unwrap(lo,(.004,.104,.996,.996))
    eh=eye_parts(None); el=eye_parts(None,20,12); dull=bpy.data.materials.new('d'); th=teeth(dull,0); tl=teeth(dull,0); tj=teeth(dull,1); pairs=[(hi,lo),(th,tl)]; unwrap(tl,(.40,.004,.996,.096)); lows=[lo,tl]
    for i,(a,b) in enumerate(zip(eh,el)):
        q=np.array([v.co[:] for v in b.data.vertices])-np.array([(-1,1)[i]*EX,EY,EZ]); l=b.data.uv_layers.new(name='UVMap').data
        for lp in b.data.loops: l[lp.index].uv=(.05+.10*i+q[lp.vertex_index][0]/ER*.042,.05+q[lp.vertex_index][2]/ER*.042)
        pairs.append((a,b)); lows.append(b)
    for o in (*eh,th): o.data.color_attributes[0].name='Col'
    for o in lows[1:]: o.data.materials.clear(); o.data.materials.append(MATS['GhostFace'])
    bake('GhostFace',pairs,2048,.0011)
    for o in lows:                         # the scream
        o.shape_key_add(name='Basis'); k=o.shape_key_add(name='Scream'); k.value=0
        if o is lo: [setattr(d,'co',V(q)) for d,q in zip(k.data,jawed(np.array([v.co[:] for v in o.data.vertices]),1))]
        if o is tl: [setattr(d,'co',v.co) for d,v in zip(k.data,tj.data.vertices)]
    head=together('Ghost_Head',lows,(0,0,0)); head.location=V(PIV)*SIZE; [bpy.data.objects.remove(o) for o in (hi,*eh,th,tj)]
    # skin elsewhere. Her two arms are each other's mirror image, and so are her legs
    # the torso ends below the collar: her head brings the neck, and a second one would show in her open mouth
    groups=[]; A=[(P,F,c_,r_) for P,F,c_,_,r_ in arm(None,None)]; L=[(P,F,c_,r_) for P,F,c_,_,r_ in foot(None)]; tc=torso(); tp,tf=raw(tc); tf=[f for f in tf if tp[f,2].max()<PIV[2]-.052]; Tt=[(tp,tf,skin_paint(tc,tp,grad(tc,tp)),np.full(len(tp),.45))]
    for parts,tris,box in ((A,(2600,9000,None,500,500),(.004,.004,.60,.996)),(L,(6500,),(.61,.35,.996,.996)),(Tt,(3200,),(.61,.004,.996,.34))):
        h_=joined(parts); ho=solid('hi',h_[0],h_[1],h_[2],rough=h_[3]); q=joined([lighter(p[0],p[1],t) if t else (np.asarray(p[0]),[list(f) for f in p[1]]) for p,t in zip(parts,tris)]); lo=solid('lo',q[0],q[1],mat=MATS['GhostSkin']); unwrap(lo,box); groups.append((ho,lo))
    bake('GhostSkin',groups,2048); [bpy.data.objects.remove(h) for h,_ in groups]; la,lf,lt=(g_[1] for g_ in groups)
    def flip(o,at=(0,0,0)):
        q=o.copy(); q.data=o.data.copy(); bpy.context.scene.collection.objects.link(q)
        for v in q.data.vertices: v.co.x=-v.co.x
        q.data.flip_normals(); return q
    robe.span=(-pi,pi); P,F,uv,a,n=cloth(robe,'GhostRobe',(168,84),(2048,2048)); picture('GhostRobe_BaseColor',a); picture('GhostRobe_Normal',n); skirt=piece(P,F,uv,'GhostRobe'); body_=together('Ghost_Body',[skirt,lt,lf,flip(lf)],(0,0,0)); arms=[]; A_,N_=[],[]
    for i,(s,sd) in enumerate(((1,31),(-1,47))):           # s: 1 for her right arm, as it was made; -1 for the mirrored one
        f=lambda th_,t_,sd=sd: sleeve(th_,t_,sd)
        f.span=(0,2*pi); P,F,uv,a,n=cloth(f,'',(72,44),(1024,1024)); A_.append(a); N_.append(n); uv=uv*[.5,1]+[.5*i,0]; sl=piece(P*[s,1,1],F,uv,'GhostSleeves'); ar=la if s==1 else flip(la); arms.append((s,sl,ar))
    picture('GhostSleeves_BaseColor',np.hstack(A_)); picture('GhostSleeves_Normal',np.hstack(N_)); out=[body_,head]
    for s,sl,ar in arms: o=together('Ghost_Arm_'+('R' if s==1 else 'L'),[sl,ar],(0,0,0)); o.location=V(SHO*[-s,1,1])*SIZE; out.append(o)
    TIPPED=Matrix.Translation(V(PIV)); hair_picture(f'{TEX}/GhostHair_BaseColor.png'); P,F,uv=locks(); o=together('Ghost_Hair',[piece(P,F,uv,'GhostHair')],(0,0,0)); o.location=V(PIV)*SIZE; out.append(o)
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in out]; bpy.context.view_layer.update()
    bpy.ops.export_scene.fbx(filepath=f'{OUT}/Ghost.fbx',use_selection=True,object_types={'MESH'},apply_scale_options='FBX_SCALE_ALL',axis_forward='-Z',axis_up='Y',bake_space_transform=True,mesh_smooth_type='FACE',use_triangles=True,path_mode='RELATIVE',bake_anim=False)
    for o in out: print('GHOST',o.name,sum(len(p.vertices)-2 for p in o.data.polygons),'tris at',[round(x,3) for x in o.location])
