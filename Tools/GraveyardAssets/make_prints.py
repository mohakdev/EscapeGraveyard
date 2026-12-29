"""What is printed, stamped and trodden in the last scene. Run: Blender -b -P make_prints.py -- OUTDIR
Newspaper, Toe_Tag, Mark_Found, Mark_Footprint, Mark_Skid, Dials (which also makes Dials_Glow). ONLY=Newspaper,... makes only those.
PHOTO=/path/to.png is the picture on the front page, wider than high (3:2 fits); without it the script builds a wreck of its own and photographs that.
The dates are left blank: Unity writes today's on them."""
import bpy, sys, os, random, tempfile, zlib, struct
import numpy as np
from math import sin, cos, pi, radians
from mathutils import Vector as V, Matrix
OUT = sys.argv[sys.argv.index('--')+1]; HERE = os.path.dirname(os.path.abspath(__file__)); TMP = tempfile.mkdtemp(); ONLY = set(filter(None, os.environ.get('ONLY', '').split(',')))
ROMAN, ITALIC = [os.path.join(HERE, '..', '..', 'Assets', 'Fonts', f'IMFeEN{k}28P.ttf') for k in ('rm', 'it')]
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = 'BLENDER_EEVEE'; sc.eevee.taa_render_samples = 24; sc.view_settings.view_transform = 'Standard'
world = sc.world = bpy.data.worlds.new('w'); world.use_nodes = True; BG = world.node_tree.nodes['Background'].inputs
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.clip_start = .01
want = lambda name: not ONLY or name in ONLY
ss = lambda a, b, x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a), 0, 1))
mix = lambda a, b, t: np.asarray(a)*(1-t[..., None])+np.asarray(b)*t[..., None]
def clear(): [bpy.data.objects.remove(o) for o in list(sc.collection.objects) if o != cam]
def fbm(n, seed, h, w, o=5, m=None):            # n: patches across, m: patches down (as many as fit, if not given)
    t = 0; r = np.random.default_rng(seed); a = 1; s = 0; m = m or max(1, round(n*h/w))
    for k in range(o):
        p, q = n*2**k, m*2**k; g = r.random((q+2, p+2)); y, x = np.linspace(0, q, h, endpoint=False), np.linspace(0, p, w, endpoint=False); i, j = y.astype(int), x.astype(int); v, u = (y-i)[:, None], (x-j)[None]; v, u = v*v*(3-2*v), u*u*(3-2*u); A = g[i]; B = g[i+1]
        t = t+a*((A[:, j]*(1-u)+A[:, j+1]*u)*(1-v)+(B[:, j]*(1-u)+B[:, j+1]*u)*v); s += a; a *= .55
    return np.clip((t/s-.5)*1.8+.5, 0, 1)
def blur(a, r):                                 # three box filters: near enough to a soft one
    for _ in range(3):
        for ax in (0, 1): k = 2*r+1; p = np.pad(a, [(r+1, r) if i == ax else (0, 0) for i in (0, 1)], mode='edge'); c = np.cumsum(p, ax, dtype=np.float64); a = (np.take(c, range(k, c.shape[ax]), ax)-np.take(c, range(0, c.shape[ax]-k), ax))/k
    return a
def finger(x, y, warp): y = y+.30; x = x+.30*np.maximum(y, 0)-.08; return ss(.28, .72, .5+.5*np.sin((np.hypot(x*1.15, np.minimum(y, 0)*.95)+.10*np.maximum(y, 0))*34+warp))      # the lines of a fingertip: over the middle and down past it
def save(name, rgb, alpha=None):                # rows from the top
    a = rgb if alpha is None else np.dstack([rgb, alpha]); a = (np.clip(a, 0, 1)*255+.5).astype(np.uint8); h, w, n = a.shape; ch = lambda t, d: struct.pack('>I', len(d))+t+d+struct.pack('>I', zlib.crc32(t+d))
    open(f'{OUT}/{name}.png', 'wb').write(b'\x89PNG\r\n\x1a\n'+ch(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2 if n == 3 else 6, 0, 0, 0))+ch(b'IDAT', zlib.compress(np.concatenate([np.zeros((h, 1), np.uint8), a.reshape(h, -1)], 1).tobytes(), 6))+ch(b'IEND', b'')); print('print', name, f'{w} x {h}')
def shoot(w, h, rgb=False):
    f = f'{TMP}/shot.png'; sc.render.resolution_x, sc.render.resolution_y = w, h; sc.render.filepath = f; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(f); a = np.array(im.pixels[:], dtype=np.float32).reshape(h, w, 4)[::-1]; bpy.data.images.remove(im); return a[..., :3] if rgb else a[..., :3].mean(-1)
class Type:                                     # type and rules on a sheet w x h, measured in pixels from its top left corner
    def __init__(s, w, h): clear(); s.w, s.h = w, h; s.ink = bpy.data.materials.new('ink'); s.ink.use_nodes = True; b = s.ink.node_tree.nodes['Principled BSDF'].inputs; b['Base Color'].default_value = (0, 0, 0, 1); b['Roughness'].default_value = 1; b['Specular IOR Level'].default_value = 0
    def put(s, txt, size, x, y, align='CENTER', font=ROMAN, gap=1., wide=0, fit=0, lead=1., fat=0., turn=0.):     # y: the first line stands on it. wide: break the lines to this width; fit: make it exactly this wide. Gives back how far down it reaches
        c = bpy.data.curves.new('t', 'FONT'); c.body = txt; c.size = size; c.space_character = gap; c.space_line = lead; c.offset = fat*size; c.align_x = align; c.align_y = 'TOP_BASELINE'
        if font: c.font = bpy.data.fonts.load(font, check_existing=True)
        if wide: c.text_boxes[0].width = wide
        c.materials.append(s.ink); o = bpy.data.objects.new('t', c); o.location = (x, s.h-y, 0); o.rotation_euler = (0, 0, radians(turn)); sc.collection.objects.link(o); bpy.context.view_layer.update()
        if fit: c.size *= fit/o.dimensions.x; bpy.context.view_layer.update()
        return y-min(p[1] for p in o.bound_box)
    def rule(s, x0, x1, y, t=3): me = bpy.data.meshes.new('r'); me.from_pydata([(x0, s.h-y, 0), (x0, s.h-y-t, 0), (x1, s.h-y-t, 0), (x1, s.h-y, 0)], [], [[0, 1, 2, 3]]); me.materials.append(s.ink); sc.collection.objects.link(bpy.data.objects.new('r', me))
    def post(s, x, y0, y1, t=2): s.rule(x, x+t, y0, y1-y0)
    def pull(s, scale=1, turn=0.):              # print it: 1 where there is ink
        BG[0].default_value = (1, 1, 1, 1); BG[1].default_value = 1; cam.data.type = 'ORTHO'; cam.data.ortho_scale = max(s.w, s.h); cam.location = (s.w/2, s.h/2, 500); cam.rotation_euler = (0, 0, radians(turn)); cam.data.clip_end = 1000; sc.view_settings.exposure = 0; return 1-shoot(round(s.w*scale), round(s.h*scale))

# ---------------------------------------------------------------- the front page. 0.30 x 0.42 m
W, H = 2048, 2867; PHOTO = (92, 944, 1332, 1742)       # left, top, right, bottom
LEAD = ['An unidentified man was found dead early this morning in a car that had left the cemetery road and struck a tree. The car had been started without a key. Police say he was alone, although one of the back doors was open.',
        'Staff at the mortuary say a man answering his description was brought in more than a week ago, without papers, and entered in the register. They could not say how he came to be driving.', '“We counted them twice,” said the night attendant.']
GATES = ['The gates of the parish cemetery were standing open at first light. They had been locked the evening before, as they are every evening.', 'Whoever broke the lock did it from within the grounds. Police have asked that nobody goes in until the paths have been walked.']
SIDE = [('Fog until morning', ['Drivers are asked to go slowly between the church and the main road, where fog has lain for several nights. Some of the lamps there are out of order.']),
        ('Road closed', ['The cemetery road is closed below the church until the car has been taken away. Buses will stop at the parish hall instead.'])]
FOOT = [('Mortuary closed', ['The mortuary will receive no visitors this week, while its books are gone over. Relatives who are expecting a call should go to the parish office, and bring papers with them.', 'Night attendant wanted, to start at once. Must be steady. Apply to the mortuary in writing.']),
        ('Still no word', ['The parish office asks again for news of those who have not been seen since they visited the cemetery. Their pictures hang in the reception of the mortuary.', 'Anyone who has seen a light in the grounds after dark, or heard singing there, is asked to come forward.']),
        ('Church roof', ['There will be no evening service in the church until the roof has been made safe. Prayers will be read in the parish hall at seven.', 'Gifts of slate and timber will be gladly received by the wardens. The bell will not be rung until the work is done.']),
        ('Notices', ['The water will be turned off in the lower village from nine until noon on Thursday, so that a main can be mended.', 'Two oak bedsteads and a quantity of blankets. Apply at the parish hall on Saturday.', 'Firewood, dry, by the load.'])]
def wreck():                                    # a stand-in for the photograph: a car against the tree, by flash, in the fog before sunrise
    clear(); near = [os.path.join(OUT, '..'), os.path.join(HERE, '..', '..', 'Assets', 'Models', 'Graveyard')]; find = lambda *names: next((os.path.join(d, n+'.fbx') for n in names for d in near if os.path.exists(os.path.join(d, n+'.fbx'))), None)
    def load(f, X):
        if not f: return
        b = set(sc.objects); bpy.ops.import_scene.fbx(filepath=f); bpy.context.view_layer.update()
        for o in set(sc.objects)-b:
            if not o.parent: o.matrix_world = X@o.matrix_world
    load(find('Tree_Struck'), Matrix()); load(find('Road_Straight'), Matrix.Translation((-6.6, 11, .02))); car = find('Car_Getaway_Wreck', 'Car_Sedan_Clean')
    load(car, Matrix.Rotation(radians(-9), 4, 'Z')@Matrix.Translation((-.20, 2.02+(.45 if car and 'Wreck' not in car else 0), .06))@Matrix.Rotation(radians(2.5), 4, 'Y'))             # the wreck was bent round a trunk at (0.20, -2.02)
    BG[0].default_value = (.60, .63, .68, 1); BG[1].default_value = .55; cam.data.type = 'PERSP'; cam.data.lens = 30; cam.data.clip_end = 300; cam.location = (-5.6, 5.2, 1.55); cam.rotation_euler = (V((.1, 1.0, 1.55))-cam.location).to_track_quat('-Z', 'Y').to_euler()
    l = bpy.data.objects.new('l', bpy.data.lights.new('l', 'SPOT')); l.data.energy = 1500; l.data.shadow_soft_size = .05; l.data.spot_size = radians(66); l.data.spot_blend = 1; l.location = cam.location+V((.5, .5, .7)); l.rotation_euler = (V((0, 1.2, .9))-l.location).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(l)
    a = shoot(PHOTO[2]-PHOTO[0], PHOTO[3]-PHOTO[1]); h, w = a.shape; y, x = np.mgrid[:h, :w]; clear(); return a*(1-.45*ss(.45, 1.1, np.hypot(x/w-.5, y/h-.55)*1.5))
def picture():
    f = os.environ.get('PHOTO'); w, h = PHOTO[2]-PHOTO[0], PHOTO[3]-PHOTO[1]
    if not f: return wreck()
    im = bpy.data.images.load(os.path.abspath(f)); iw, ih = im.size; a = np.array(im.pixels[:], dtype=np.float32).reshape(ih, iw, im.channels)[::-1]; a = a[..., 0]*.30+a[..., 1]*.59+a[..., 2]*.11 if a.shape[2] > 2 else a[..., 0]
    k = min(iw/w, ih/h); cw, ch_ = int(w*k), int(h*k); a = a[(ih-ch_)//2:(ih-ch_)//2+ch_, (iw-cw)//2:(iw-cw)//2+cw]; a = blur(a, max(1, int(k/2))) if k > 1.6 else a; y, x = np.linspace(0, ch_-1.001, h), np.linspace(0, cw-1.001, w); i, j = y.astype(int), x.astype(int); v, u = (y-i)[:, None], (x-j)[None]
    return (a[i][:, j]*(1-u)+a[i][:, j+1]*u)*(1-v)+(a[i+1][:, j]*(1-u)+a[i+1][:, j+1]*u)*v
def halftone(g, seed):                          # stretched to a hard contrast, then broken into coarse dots
    lo, hi = np.percentile(g, 2), np.percentile(g, 98.5); g = np.clip((g-lo)/(hi-lo+1e-6), 0, 1); g = np.clip(g+.55*(g-blur(g, 14)), 0, 1)**.80; h, w = g.shape; y, x = np.mgrid[:h, :w]; q = pi/5.0
    d = .5+.25*(np.cos((x*.94+y*.34)*q)+np.cos((x*.34-y*.94)*q)); g = np.clip(g+np.random.default_rng(seed).normal(0, .035, g.shape), .02, .97); return 1-ss(-.16, .16, g-1+d+.04)      # white grows round the dots
def newspaper():
    shot = picture(); t = Type(W, H); L, R_ = 92, 1956
    t.put('The Parish Evening News', 200, W/2, 238, fit=1790); t.rule(L, R_, 306, 9); t.rule(L, R_, 320, 3)
    t.put('Late edition', 64, L+4, 388, 'LEFT', ITALIC, fat=.004); t.put('No. 21,407', 64, R_-4, 388, 'RIGHT', ITALIC, fat=.004); t.rule(L, R_, 416, 3); t.rule(L, R_, 424, 3)
    t.put('DEAD MAN FOUND', 200, W/2, 604, fit=1846, fat=.004); t.put('AT THE WHEEL', 200, W/2, 780, fit=1560, fat=.004)
    t.put('Mortuary had already entered him as dead', 100, W/2, 884, font=ITALIC, fit=1640, fat=.003)
    x0, y0, x1, y1 = PHOTO; b = t.put('The car as it was found, a few yards from the cemetery road.', 41, x0+2, y1+46, 'LEFT', ITALIC, fat=.002); t.rule(x0, x1, b+12, 2)
    # the lead, in two columns under the picture
    y = b+66; cw = 602; col = x0; size = 45.5; lead = .94; y = t.put(LEAD[0], size, col, y, 'JUSTIFY', wide=cw, lead=lead); low = y
    y = b+66; y = t.put(LEAD[1], size, col+cw+36, y, 'JUSTIFY', wide=cw, lead=lead); y = t.put(LEAD[2], size, col+cw+36, y+48, 'LEFT', wide=cw, lead=lead); low = max(low, y); t.post(col+cw+17, b+30, low, 2)
    # the smaller story beside it
    sx, sw = 1380, R_-1380; t.post(1355, 944, low, 2); y = t.put('Cemetery gates found open. Lock broken from the inside.', 78, sx, 1006, 'LEFT', wide=sw+10, lead=.90, fat=.003); t.rule(sx, R_, y+18, 3); y += 74
    for p in GATES: y = t.put(p, 39, sx, y, 'JUSTIFY', wide=sw, lead=.95)+44
    for head, body in SIDE:
        t.rule(sx, R_, y-14, 3); y = t.put(head, 58, sx, y+56, 'LEFT', fat=.002)+50
        for p in body: y = t.put(p, 39, sx, y, 'JUSTIFY', wide=sw, lead=.95)+44
    print(f'the columns end at {low:.0f} and {y-44:.0f}'); low = max(low, y-44)+22; t.rule(L, R_, low, 7); t.rule(L, R_, low+11, 2); n = len(FOOT); fw = (R_-L-36*(n-1))/n
    for i, (head, body) in enumerate(FOOT):
        x = L+i*(fw+36); y = t.put(head, 50, x, low+72, 'LEFT', fat=.003, fit=0)+46
        for p in body: y = t.put(p, 40, x, y, 'JUSTIFY', wide=fw, lead=.96)+46
        print(f'  {head}: ends at {y-46:.0f} of {H}')
        if i: t.post(x-19, low+30, 2786, 2)
    ink = t.pull(turn=.18); a = ink[y0:y1, x0:x1]; a[:] = np.maximum(a, halftone(shot, 5)); a[:4], a[-4:], a[:, :4], a[:, -4:] = 1, 1, 1, 1
    # ---- the sheet: cheap grey paper, printed in a hurry
    y, x = np.mgrid[:H, :W]; F = lambda n, s, o=5: fbm(n, s, H, W, o); c = np.full((H, W, 3), (.800, .772, .698))*(.94+.09*F(5, 11))[..., None]*(.97+.06*F(420, 12, 1))[..., None]; c = mix(c, (.64, .56, .42), ss(.55, .95, F(3, 13))*.22)
    back = blur(np.roll(ink[:, ::-1], 37, 0), 3); c = c*(1-.075*back)[..., None]                     # the other side shows through
    r = np.random.default_rng(14); a = np.zeros((H, W)); n = 1500; px, py, an, ln = r.uniform(20, W-20, n), r.uniform(20, H-20, n), r.uniform(0, pi, n), r.uniform(3, 17, n)      # splinters of wood in the pulp
    for k in range(18): on = k < ln; a[(py+k*np.sin(an))[on].astype(int) % H, (px+k*np.cos(an))[on].astype(int) % W] = 1
    c = mix(c, (.45, .38, .28), np.clip(blur(a, 1)*2.2, 0, 1)*.5)
    wear = (1-.24*ss(.52, .80, F(6, 15, 6)))*(1-.40*ss(.86, 1, F(620, 16, 1))*ss(.35, .65, F(8, 24, 4)))*(.92+.08*F(2, 17, 2)); ghost = np.roll(np.roll(ink, 3, 0), 2, 1)*.13         # thin ink, and a second faint pull a hair lower
    c = mix(c, (.070, .062, .058), np.clip(np.maximum(ink*wear*.95, ghost), 0, 1)); c = mix(c, (.10, .09, .085), ss(.60, .9, F(3, 18, 6))*.055)      # a film of ink left on the plate
    for cx, cy, s in ((.915, .66, 1), (.955, .705, .9), (.07, .93, 1.1)):                             # inky fingers
        X, Y = (x/W-cx)*W/(44*s), (y/H-cy)*H/(60*s); q = np.hypot(X, Y); ridge = finger(X, Y, 3.2*F(6, 20+int(cy*100), 3)); c = mix(c, (.12, .11, .10), (1-ss(.72, 1.02, q))*(.12+.88*ridge)*.30*F(24, 21, 3))
    d = y-(H*.4905+3*np.sin(x*.004)); c = c*(1+.07*np.exp(-((d+9)/7)**2)-.16*np.exp(-((d-1)/4.5)**2)-.05*np.exp(-((d-10)/16)**2))[..., None]; f = np.exp(-(d/3.2)**2)*ss(.45, .6, F(90, 22, 3)); c = mix(c, (.80, .77, .69), f*.75)        # folded across the middle for carrying: the ink has cracked off along it
    d = x-(W*.503+2*np.sin(y*.003)); c = c*(1+.03*np.exp(-((d+7)/6)**2)-.06*np.exp(-((d-1)/5)**2))[..., None]
    e = np.minimum(np.minimum(x, W-1-x), np.minimum(y, H-1-y))+40*(F(9, 23)-.5); c = mix(c, (.47, .41, .31), (1-ss(-6, 60, e))*.32); save('Newspaper', c)
if want('Newspaper'): newspaper()

# ---------------------------------------------------------------- the tag. 0.065 x 0.12 m; the hole is 10% down from the top
def pen(shape, strokes, wide, seed):            # handwriting: strokes are lists of (x, y) in pixels, pressed harder on the way down
    h, w = shape; y, x = np.mgrid[:h, :w].astype(np.float32); d = np.full(shape, 9.); r = np.random.default_rng(seed)
    for P in strokes:
        P = np.array(P, float); Q = np.vstack([2*P[0]-P[1], P, 2*P[-1]-P[-2]]); C = np.array([.5*((2*Q[i])+(Q[i+1]-Q[i-1])*t+(2*Q[i-1]-5*Q[i]+4*Q[i+1]-Q[i+2])*t*t+(3*Q[i]-Q[i-1]-3*Q[i+1]+Q[i+2])*t**3) for i in range(1, len(Q)-2) for t in np.linspace(0, 1, 9)[:-1]]+[P[-1]])
        for (ax, ay), (bx, by) in zip(C, C[1:]):
            l2 = max((bx-ax)**2+(by-ay)**2, 1e-6); s = np.clip(((x-ax)*(bx-ax)+(y-ay)*(by-ay))/l2, 0, 1); ww = wide*(.72+.50*max(0, by-ay)/l2**.5); d = np.minimum(d, np.hypot(x-ax-s*(bx-ax), y-ay-s*(by-ay))/ww)
    n = fbm(130, seed, h, w, 2); return (1-ss(.80, 1.08, d+.22*(n-.5)))*(.80+.20*ss(.25, .6, fbm(26, seed+1, h, w, 3)))
def tag():
    w, h = 832, 1536; t = Type(w, h); t.put('MORTUARY', 100, w/2, 392, fit=560, fat=.006); t.rule(136, w-136, 424, 5); t.rule(136, w-136, 436, 2)
    for s, y in (('Name', 584), ('Drawer', 880), ('Date', 1176)):
        t.put(s, 80, 74, y, 'LEFT', fat=.004)
        for k in range(0, 684, 19): t.rule(74+k, 74+k+9, y+118, 4)
    t.put('Not to be removed', 58, w/2, 1440, font=ITALIC, fat=.002); ink = t.pull(turn=.5)
    y, x = np.mgrid[:h, :w]; F = lambda n, s, o=5, m=None: fbm(n, s, h, w, o, m); c = mix((.655, .515, .325), (.765, .630, .425), F(4, 11, 6))*(.95+.09*F(260, 12, 1))[..., None]
    f = np.clip((F(30, 13, 2, 420)-.62)*3, 0, 1)*.5+np.clip((F(300, 14, 2, 40)-.70)*3, 0, 1)*.4; c = mix(c, (.42, .30, .17), f*.27); c = mix(c, (.40, .28, .155), ss(.58, .84, F(3, 15, 6))*.45); e = np.minimum(np.minimum(x, w-1-x), np.minimum(y, h-1-y))+46*(F(9, 16)-.5); c = mix(c, (.30, .205, .12), (1-ss(-6, 64, e))*.62)
    wet = F(3, 17, 6)+.42*ss(.70, 1.05, y/h)*(1-.6*x/w)-.10; c = mix(c, (.34, .235, .14), ss(.62, .64, wet)*.30); c = mix(c, (.23, .15, .09), np.exp(-((wet-.625)/.010)**2)*.55)          # something wet dried here
    c = mix(c, (.075, .055, .050), np.clip(ink*(1-.34*ss(.45, .8, F(6, 18, 6)))*(1-.5*(F(220, 19, 1) > .92)), 0, 1)*.90); X, Y = 452, 748
    four = pen((h, w), [[(X+74, Y), (X+36, Y+88), (X+4, Y+150), (X-22, Y+186), (X+40, Y+184), (X+112, Y+172), (X+178, Y+168)], [(X+122, Y+72), (X+112, Y+140), (X+102, Y+208), (X+86, Y+282)]], 8.5, 23); c = mix(c, (.055, .060, .135), four*.92)
    c = c*(1-.05*blur(four, 4))[..., None]; q = x*.55+y-1690+30*(F(5, 27)-.5); c = c*(1+.12*np.exp(-((q+4)/4)**2)-.26*np.exp(-((q-1)/3.2)**2))[..., None]          # a corner was bent over once
    r = np.hypot(x-w/2, y-h*.1); c = c*(1-.30*np.exp(-((r-112)/16)**2)*(r > 105))[..., None]; save('Toe_Tag', c)
if want('Toe_Tag'): tag()

# ---------------------------------------------------------------- stamped, trodden and skidded: colour and alpha
def found():                                    # 0.19 x 0.12 m on a poster
    w, h = 1024, 640; t = Type(w, h); t.put('FOUND', 300, w/2, 404, fit=712, fat=.018, gap=1.12); z = 14
    for m, k in ((92, 17), (124, 6)): t.rule(m, w-m, 128+m-92, k); t.rule(m, w-m, h-128-(m-92)-k, k); t.post(m, 128+m-92, h-128-(m-92), k); t.post(w-m-k, 128+m-92, h-128-(m-92), k)
    ink = t.pull(turn=-9); F = lambda n, s, o=5: fbm(n, s, h, w, o); y, x = np.mgrid[:h, :w]; ink = blur(ink, 1); shape = ss(.42, .60, ink+.20*(F(90, 3, 3)-.5)); squeeze = np.clip(blur(ink, 5)-ink*0, 0, 1); inner = ss(.55, 1.0, squeeze)      # rubber prints darkest along its edges
    press = ss(.08, .52, F(3, 5, 3)+.40*(x/w)-.18*(y/h)); body = (1.02-.24*inner)*(.42+.58*press)*(1-.70*ss(.60, .78, F(34, 7, 5))*(1-.60*press))*(1-.75*ss(.84, .97, F(330, 9, 2))); a = shape*np.clip(body, 0, 1)
    slip = np.roll(np.roll(shape, 5, 0), 7, 1)*(1-shape)*.16*press; smear = blur(shape, 9)*.05; c = mix((.68, .060, .045), (.47, .025, .030), np.clip(1-inner+.4*(F(12, 11)-.5), 0, 1)); save('Mark_Found', c, np.clip(a*.94+slip+smear*(1-shape), 0, 1))
if want('Mark_Found'): found()
def footprint():                                # a right boot of long ago: narrow, a small heel, nailed. 0.29 m; the picture is 0.16 x 0.32 m
    w, h = 512, 1024; y, x = np.mgrid[:h, :w].astype(np.float32); F = lambda n, s, o=5, m=None: fbm(n, s, h, w, o, m); X, Y = (x-w/2)*.3125, (h/2-y)*.3125; X = X+2.6*(F(9, 3, 5)-.5); Y = Y+2.6*(F(9, 4, 5)-.5)      # millimetres, toe up
    side = lambda pts: (lambda p: (lambda q: np.interp(q, p[:, 0], p[:, 1])))(np.array(pts, float))
    left = side([(-74, -15), (-55, -14.5), (-35, -17.5), (-10, -23), (20, -30.5), (50, -36), (80, -37), (102, -33.5), (120, -27), (132, -20), (140, -13), (144, -7), (146, -2)]); right = side([(-74, 14), (-55, 15), (-35, 19), (-10, 25), (20, 33.5), (50, 40.5), (74, 42), (94, 38.5), (112, 31), (126, 21.5), (136, 12.5), (142, 5.5), (146, -2)])
    sole = np.minimum(np.minimum(X-left(Y), right(Y)-X), 146-Y); hw = np.where(Y > -116, 27.5+.02*(Y+116), 27.5*np.sqrt(np.clip(1-((Y+116)/29.)**2, 0, 1))); heel = np.minimum(hw-np.abs(X+1), -75-.012*X*X-Y); fore = np.minimum(sole, Y+34+.02*X*X); d = np.maximum(fore, heel); shank = ss(0, 3, np.minimum(sole, Y+80)); r = np.random.default_rng(7); nails = np.zeros((h, w), np.float32)
    def nail(nx, ny): np.maximum(nails, 1-ss(1.7, 2.7, np.hypot(X-nx, Y-ny)), out=nails)
    for q in np.arange(-24, 136, 10.): nail(left(q)+6.2+r.uniform(-.8, .8), q+r.uniform(-1, 1)); nail(right(q)-6.2+r.uniform(-.8, .8), q+r.uniform(-1, 1))
    for q in (14, 32, 50, 68, 86, 104): [nail(1+f*12.5+(6 if q % 36 == 14 else 0)+r.uniform(-1, 1), q+r.uniform(-1, 1)) for f in (-1, 0, 1)]
    for k in range(11): b = pi+pi*k/10; nail(-1+21*cos(b), -114+23*sin(b))
    for nx in (-13, -1, 11): nail(nx, -84+r.uniform(-1, 1))
    on = ss(-.3, 1.4, d); lost = ss(.56, .80, F(8, 11, 6)+.16*np.exp(-((Y-2)/20)**2)-.14*np.exp(-((Y-70)/40)**2)-.12*np.exp(-((Y+118)/24)**2)); film = F(26, 13, 5)            # where it did not touch, and how thick the mud came away
    a = on*np.clip(.84+.42*(film-.45), .45, 1)*(1-.62*lost)*(1-.80*nails); a = np.maximum(a, on*np.exp(-((d-1.8)/1.6)**2)*(.55+.45*F(30, 14, 3))*(1-.35*lost)); a = np.maximum(a, shank*(1-on)*ss(.52, .78, F(12, 16, 6))*.55); ridge = np.exp(-((d+1.5)/1.3)**2)*ss(.40, .66, F(20, 15, 4)); a = np.maximum(a, ridge*.80)
    for _ in range(46): b = r.uniform(0, 2*pi); q = r.exponential(9)+3; nx, ny = 42*cos(b)*(1+q/60), 144*sin(b)*(1+q/200); s = r.uniform(.35, 1.5); a = np.maximum(a, (1-ss(s*.7, s*1.3, np.hypot(X-nx, (Y-ny)*.8)))*.75)
    bump = blur(np.clip(a, 0, 1)*(.45+.55*F(70, 17, 3))+ridge*.8, 1); gy, gx = np.gradient(bump); relief = np.clip((gx+gy)*3.4, -.45, .60)               # lit from the upper left, so that it stands up from the road
    halo = np.exp(-np.clip(-d, 0, 99)/7.5)*(1-on)*.46*(.45+.55*F(10, 19)); c = mix((.400, .335, .260), (.270, .218, .165), np.clip(F(11, 21, 6)*1.2-.1+.3*lost, 0, 1)); c = c*(1+relief)[..., None]; c = mix(c, (.045, .043, .045), 1-ss(.05, .32, a))
    e = np.minimum(np.minimum(x, w-1-x), np.minimum(y, h-1-y)); save('Mark_Footprint', c, np.clip(np.maximum(a, halo), 0, 1)*ss(0, 22, e))
if want('Mark_Footprint'): footprint()
def skid():                                     # both tyres, 1.58 m apart, along V: lay it 2 m wide and 6 to 10 m long
    w, h = 1024, 2048; y, x = np.mgrid[:h, :w].astype(np.float32); v = y/h; F = lambda n, s, o=5, m=None: fbm(n, s, h, w, o, m); a = np.zeros((h, w)); stone = .55+.45*ss(.18, .60, F(200, 30, 2))                  # rubber stays on the high points of the road
    for k, sx in enumerate((-1, 1)):
        for back, wide, dark in ((0, .040, 1), (1, .034, .62)):                                        # the front tyre, and the back one a little beside it
            mid = w/2+sx*.79*w/2+back*(16-30*v)*(1 if k else .7)+4*np.sin(v*5+k)+7*(fbm(1, 31+k+5*back, h, 8, 3, 5)[:, :1]-.5); u = (x-mid)/(w*wide); r_ = np.abs(u)
            band = 1-ss(.80, 1.06, r_+.20*(F(90, 33+k, 4, 40)-.5)); ribs = 1-.62*np.exp(-((r_-.36)/.06)**2)-.45*np.exp(-(u/.055)**2); edge = .66+.34*ss(.40, .90, r_); fade = ss(.02+.05*back, .42-.08*k, v)**1.3*(1-ss(.72+.05*k-.04*back, .985, v)); streak = .45+.55*ss(.25, .65, F(230, 35+k+back*7, 3, 5)); lift = 1-.42*ss(.50, .85, F(3, 37+k+back*3, 3, 7))
            a = 1-(1-a)*(1-band*ribs*edge*fade*streak*lift*dark*.92)
            a = np.maximum(a, np.exp(-np.clip(r_-1, 0, 9)/.45)*(r_ > .9)*.16*fade*F(60, 39+k, 3, 20))
    c = mix((.026, .025, .027), (.058, .054, .052), F(30, 41, 3)); save('Mark_Skid', c, np.clip(a*stone*1.12, 0, .95))
if want('Mark_Skid'): skid()

# ---------------------------------------------------------------- the dashboard. u to the right, v up; the needles of the two big dials are models
def chrome():                                   # the maker's badge: real letters in polished metal, photographed under a sky
    clear(); w, h = 942, 410; g = bpy.data.materials.new('chrome'); g.use_nodes = True; b = g.node_tree.nodes['Principled BSDF'].inputs; b['Base Color'].default_value = (.86, .86, .84, 1); b['Metallic'].default_value = 1; b['Roughness'].default_value = .16
    def solid(o, x, y): o.location = (x, y, 0); sc.collection.objects.link(o); o.data.materials.append(g)
    c = bpy.data.curves.new('t', 'FONT'); c.body = 'ASHDOWN'; c.size = 150; c.space_character = 1.22; c.align_x = 'CENTER'; c.extrude = 7; c.bevel_depth = 6; c.bevel_resolution = 3; c.offset = -1.5; c.shear = .16; o = bpy.data.objects.new('t', c); solid(o, 0, -34); bpy.context.view_layer.update(); k = 800/o.dimensions.x; o.scale = (k, k*1.12, k)
    def bar(pts, r): c = bpy.data.curves.new('b', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = 4; s = c.splines.new('POLY'); s.points.add(len(pts)-1); [setattr(s.points[i], 'co', (*p, 0, 1)) for i, p in enumerate(pts)]; [setattr(s.points[i], 'radius', q) for i, q in enumerate([.15]+[1]*(len(pts)-2)+[.15])]; solid(bpy.data.objects.new('b', c), 0, 0)
    bar([(-440, -92), (-200, -84), (0, -81), (200, -84), (440, -92)], 6); bar([(-300, 118), (-100, 126), (100, 126), (300, 118)], 4)
    t = world.node_tree; co = t.nodes.new('ShaderNodeTexCoord'); sp = t.nodes.new('ShaderNodeSeparateXYZ'); ra = t.nodes.new('ShaderNodeValToRGB'); t.links.new(co.outputs['Generated'], sp.inputs[0]); t.links.new(sp.outputs['Y'], ra.inputs[0]); link = t.links.new(ra.outputs[0], t.nodes['Background'].inputs[0]); e = ra.color_ramp.elements
    for q, v_ in ((0, .02), (.44, .10), (.50, .015), (.535, .95), (.70, .42), (1, .16)):
        n = e.new(q) if q not in (0, 1) else e[0 if q == 0 else len(e)-1]; n.color = (v_, v_*1.0, v_*1.03, 1)
    BG[1].default_value = 1.15; cam.data.type = 'ORTHO'; cam.data.ortho_scale = w; cam.location = (0, 10, 500); cam.rotation_euler = (0, 0, 0); cam.data.clip_end = 1000; sc.render.film_transparent = True; f = f'{TMP}/chrome.png'; sc.render.resolution_x, sc.render.resolution_y = w, h; sc.render.filepath = f; bpy.ops.render.render(write_still=True); sc.render.film_transparent = False
    im = bpy.data.images.load(f); a = np.array(im.pixels[:], dtype=np.float32).reshape(h, w, 4)[::-1]; bpy.data.images.remove(im); t.links.remove(link); [t.nodes.remove(n) for n in (co, sp, ra)]; clear(); y = np.mgrid[:h, :w][0]; rows = np.nonzero(a[h//2-90:h//2+90, w//2-300:w//2+300, 3].sum(1) > 60)[0]+h//2-90; q = np.clip((y-rows[0])/(rows[-1]-rows[0]), -.6, 1.6); wave = .035*np.sin(np.mgrid[:h, :w][1]*.021)
    g_ = np.interp(q+wave, [-.6, 0, .30, .50, .535, .60, .85, 1, 1.6], [.75, .98, .70, .42, .06, .16, .55, .82, .5]); face = ss(.5, 1, blur(a[..., 3], 3)); a[..., :3] = np.clip(np.maximum(a[..., :3]*1.25, (g_*face)[..., None]*np.array((.90, .91, .93))), 0, 1); return a
def dials():
    badge = chrome(); N = 2048; y, x = np.mgrid[:N, :N].astype(np.float32); U, V_ = (x+.5)/N, 1-(y+.5)/N; F = lambda n, s, o=5: fbm(n, s, N, N, o); px = lambda u, v: (u*N, (1-v)*N); soft = 1.1/N; t = Type(N, N); IV, RED, FAINT = [np.zeros((N, N)) for _ in range(3)]
    say = lambda s, size, u, v, **k: t.put(s, size*N, u*N, (1-v)*N+size*N*.36, font=None, **k); on = lambda layer, a: np.maximum(layer, a, out=layer); line = lambda d, w: 1-ss(w-soft, w+soft, d)
    def seg(ax, ay, bx, by, w, w2=None): l2 = (bx-ax)**2+(by-ay)**2; s = np.clip(((U-ax)*(bx-ax)+(V_-ay)*(by-ay))/l2, 0, 1); return line(np.hypot(U-ax-s*(bx-ax), V_-ay-s*(by-ay))-(0 if w2 is None else s*(w2-w)), w)
    def at(c, r, a): return c[0]+r*sin(a), c[1]+r*cos(a)                                                # a: clockwise from the top
    def tick(c, r0, r1, a, w): return seg(*at(c, r0, a), *at(c, r1, a), w)
    A0, SW = radians(225), radians(270); rng = np.random.default_rng(3); face = np.zeros((N, N)); ring = np.zeros((N, N)); hub = np.zeros((N, N))
    def dish(c, r):                             # the face of one dial, its lip, and the dark towards its edge
        d = np.hypot(U-c[0], V_-c[1]); on(face, 1-ss(r-.004, r-.002, d)); on(ring, np.exp(-((d-(r-.0045))/.0020)**2)*(.30+.70*ss(-r, r*.9, V_-c[1]))); return d
    S, C_ = (.25, .75), (.75, .75); d = dish(S, .23); on(IV, line(np.abs(d-.2065), .0008)*((np.arctan2(U-S[0], V_-S[1])-A0) % (2*pi) < SW))
    for k in range(0, 111, 2):
        a = A0+SW*k/110; big = k % 10 == 0
        if k % 10 == 0: on(IV, tick(S, .180, .2065, a, .0021 if k % 20 == 0 else .0016)); u, v = at(S, .152, a); say(str(k), .0285 if k % 20 == 0 else .0225, u, v, fat=.012)
        else: on(IV, tick(S, .197, .2065, a, .0008))
    say('MPH', .0175, .25, .815, gap=1.15, fat=.01); say('ASHDOWN', .0115, .25, .8435, gap=1.35)
    od = [(.25+(i-2)*.0225, .668) for i in range(5)]; box = np.maximum(np.abs(U-.25)-.0590, np.abs(V_-.668)-.0165); on(FAINT, np.exp(-((box)/.0012)**2)*.8)
    for (u, v), s in zip(od, '61874'): say(s, .0245, u, v, fat=.008); on(FAINT, line(np.abs(U-u-.01125), .0006)*(np.abs(V_-v) < .0155)*.7)
    d = dish(C_, .23); an = (np.arctan2(U-C_[0], V_-C_[1])-A0) % (2*pi); on(IV, line(np.abs(d-.2065), .0008)*(an < SW)); on(RED, line(np.abs(d-.1935), .0078)*(an > SW*5.5/7)*(an < SW))
    for k in range(0, 71):
        a = A0+SW*k/70; big = k % 10 == 0; L_ = RED if k > 55 else IV
        if big: on(L_, tick(C_, .176, .2065, a, .0024)); u, v = at(C_, .148, a); say(str(k//10), .036, u, v, fat=.012)
        elif k % 5 == 0: on(L_, tick(C_, .186, .2065, a, .0016))
        else: on(L_, tick(C_, .197, .2065, a, .0008))
    say('RPM', .0175, .75, .815, gap=1.15, fat=.01); say('x 1000', .0145, .75, .6665, gap=1.05)
    for c, marks, name, q in (((.125, .375), (('E', 0), ('½', .5), ('F', 1)), 'FUEL', .045), ((.375, .375), (('C', 0), ('', .5), ('H', 1)), 'TEMP', .16)):
        d = dish(c, .11); a0, sw = radians(-58), radians(116); o = (c[0], c[1]-.030); r = .098; an = np.arctan2(U-o[0], V_-o[1]); D = np.hypot(U-o[0], V_-o[1]); on(IV, line(np.abs(D-r), .0009)*(np.abs(an) < radians(58))); on(RED, line(np.abs(D-r+.0060), .0032)*((an < radians(-44)) if name == 'FUEL' else (an > radians(40)))*(np.abs(an) < radians(58)))
        for k in range(9): on(IV, tick(o, r-(.016 if k % 4 == 0 else .009), r, a0+sw*k/8, .0015 if k % 4 == 0 else .0009))
        for s, f in marks:
            if s: say(s, .0215 if s != '½' else .0165, *at(o, r-.031, a0+sw*f*.94+sw*.03), fat=.012)
        say(name, .0125, c[0], c[1]-.066, gap=1.15); a = a0+sw*q; on(hub, seg(*at(o, -.016, a), *at(o, r-.012, a), .0024, .0011)); on(hub, line(np.hypot(U-o[0], V_-o[1]), .0092)*1.0)
    # the wireless: metres on an old medium wave scale
    x0, x1, y0, y1 = .52, .98, .33, .47; b = np.maximum(np.abs(U-.75)-.23, np.abs(V_-.40)-.07); glass = 1-ss(-.004, -.002, b+.006*0); on(ring, np.exp(-((b+.0035)/.0020)**2)*(.35+.65*ss(.33, .47, V_))); X = lambda m: .556+.375*np.log(560/m)/np.log(560/190)
    for m in (550, 500, 450, 400, 350, 300, 250, 200): on(IV, seg(X(m), .400, X(m), .4155, .0014)); say(str(m) if m != 500 else ' ', .0195, X(m), .4345, fat=.006)
    for m in range(195, 560, 10): on(IV, seg(X(m), .400, X(m), .4075, .0006))
    on(IV, line(np.abs(V_-.400), .0008)*(U > .545)*(U < .94)); say('MEDIUM WAVE', .0135, .612, .3615, gap=1.12); say('METRES', .0135, .902, .3615, gap=1.12); PX = X(323); pointer = seg(PX, .345, PX, .455, .0017)
    # warning lamps
    LAMPS = [('IGN', (.95, .10, .04), 1), ('OIL', (.98, .50, .06), 1), ('BEAM', (.12, .28, .85), 0), ('TURN', (.12, .75, .25), 0)]; jewels = []
    for i, (s, col, lit) in enumerate(LAMPS): c = (.5775+.115*i, .243); q = np.hypot(U-c[0], V_-c[1]); jewels.append((q, c, np.array(col), lit)); on(ring, np.exp(-((q-.0305)/.0024)**2)*(.35+.65*ss(-.03, .03, V_-c[1]))); say(s, .0145, c[0], .1925, gap=1.1, fat=.006)
    type_ = t.pull(); on(IV, type_); low = lambda a: a.reshape(1024, 2, 1024, 2, *a.shape[2:]).mean((1, 3)); black = (.017, .017, .019)
    grime = F(7, 5, 6); c = np.full((N, N, 3), black); c = mix(c, (.030, .030, .031), face*(.75+.25*F(260, 6, 1))); c = mix(c, (.105, .082, .050), glass*(.75+.25*ss(.02, -.07, b)))
    old = 1-.30*ss(.45, .85, F(9, 8, 6))-.35*(F(300, 9, 1) > .93); c = mix(c, (.74, .70, .56), IV*.92*old); c = mix(c, (.55, .53, .47), FAINT*.6); c = mix(c, (.60, .075, .050), RED*.95*old); c = mix(c, (.50, .49, .46), ring*.80); c = mix(c, (.80, .28, .09), hub*.95); boss = [(.125, .345), (.375, .345)]
    for o in boss: q = np.hypot(U-o[0], V_-o[1]); c = mix(c, (.045, .045, .047), 1-ss(.0085, .0100, q)); c = mix(c, (.16, .16, .16), np.exp(-(np.hypot(U-o[0]+.003, V_-o[1]-.003)/.003)**2)*.8)
    c = mix(c, (.80, .10, .05), pointer*.95)
    for q, o, col, lit in jewels:               # cut glass over a bulb
        an = np.arctan2(V_-o[1], U-o[0]); cut = .72+.28*np.cos(an*12)*ss(.006, .022, q); body = 1-ss(.0265, .0280, q); core = np.exp(-(q/.017)**2); k = col*(.20 if not lit else .80); c = mix(c, 0*col, body*.999); c = c+(k*cut[..., None]*body[..., None])*(1+(.9 if lit else .3)*core)[..., None]*.8; c = c+(np.array((1, .9, .75))*(.35 if lit else 0))*(core*body)[..., None]; c = mix(c, (.75, .78, .80), np.exp(-(np.hypot(U-o[0]+.010, V_-o[1]-.011)/.0045)**2)*.35)
    dust = ss(.52, .82, F(5, 21, 6))*.6+ss(.80, .95, F(180, 22, 2))*.5; c = mix(c, (.26, .235, .19), np.clip(dust, 0, 1)*.10*np.maximum(face, glass)); wipe = np.exp(-((V_-.70-.35*(U-.2)-.03*np.sin(U*9))/.045)**2)*(U < .5)*face; c = mix(c, black, wipe*dust*.12)
    r = np.random.default_rng(31)
    for _ in range(26):                         # scratches on the glass
        cx, cy, a, l = r.uniform(.05, .95), r.uniform(.30, .95), r.uniform(0, pi), r.uniform(.01, .06); c = mix(c, (.30, .30, .30), seg(cx, cy, cx+l*cos(a), cy+l*sin(a), .00045)*.30*np.maximum(face, glass))
    small = low(np.clip(c, 0, 1)); h, w = badge.shape[:2]; bx, by = round(.02*2048), round((1-.22)*2048); full = np.repeat(np.repeat(small, 1, 0), 1, 1); B = np.zeros((1024, 1024, 4)); big = np.zeros((2048, 2048, 4)); big[by:by+h, bx:bx+w] = np.dstack([badge[..., :3]*badge[..., 3:], badge[..., 3]]); B = low(big)
    pit = (1-.55*ss(.62, .78, fbm(70, 41, 1024, 1024, 4)))[..., None]; small = small*(1-B[..., 3:])+B[..., :3]*pit+np.array((.20, .10, .05))*(1-pit)*B[..., 3:]; save('Dials', small)
    # ---- what lights up: two weak bulbs behind each big dial, one behind each small one
    bulb = np.full((N, N), .10)
    for u, v, r_, k in ((.25, .60, .17, .85), (.17, .86, .15, .55), (.75, .60, .17, .85), (.84, .87, .15, .50), (.125, .33, .10, .80), (.375, .33, .10, .72), (.60, .40, .10, .80), (.88, .40, .12, .55)): bulb += k*np.exp(-(np.hypot(U-u, V_-v)/r_)**2)
    bulb = np.clip(bulb, 0, 1.05); G = np.array((.84, .90, .66)); g = (IV*bulb*(.75+.25*old))[..., None]*G+(RED*bulb)[..., None]*np.array((.85, .16, .08))*.9+(hub*bulb)[..., None]*np.array((.85, .36, .12))*.7
    g += (face*bulb)[..., None]*G*.020+(glass*bulb)[..., None]*np.array((.62, .60, .34))*.085+(pointer*bulb)[..., None]*np.array((1, .20, .08)); g += blur((IV*bulb).astype(np.float32), 9)[..., None]*G*.10
    for o in boss: g *= ss(.0085, .0100, np.hypot(U-o[0], V_-o[1]))[..., None]
    for q, o, col, lit in jewels:
        if lit: an = np.arctan2(V_-o[1], U-o[0]); body = 1-ss(.0265, .0280, q); g = g*(1-body[..., None])+(col*(.70+.30*np.cos(an*12)*ss(.006, .022, q))[..., None]+np.array((1, .85, .6))*.45*np.exp(-(q/.012)**2)[..., None])*body[..., None]+col*(np.exp(-np.clip(q-.027, 0, 9)/.010)*(1-body)*.22)[..., None]
    save('Dials_Glow', low(np.clip(g, 0, 1)))
if want('Dials'): dials()
