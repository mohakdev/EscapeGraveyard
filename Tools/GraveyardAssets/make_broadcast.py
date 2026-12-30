"""What is on the television in Scene 0, and the shapes that show through the curtain and the door. Run: Blender -b -P make_broadcast.py -- OUTDIR
OUTDIR is the Textures folder; the models next to it must exist (House, Intruder, Car_Van). ONLY=reader,clara,house,van,captions,shapes makes some of them.
The faces are sculpted by make_posters.py, so Clara Vane looks as she does on her poster. The captions are laid over the pictures by the TV Screen shader."""
import bpy, sys, os, math
import numpy as np
from math import sin, cos, pi, radians
from mathutils import Vector as V, Matrix
OUT = sys.argv[sys.argv.index('--')+1]; MODELS = os.path.dirname(OUT.rstrip('/')); HERE = os.path.dirname(os.path.abspath(__file__)); WANT = set(filter(None, os.environ.get('ONLY', '').split(',')))
W, H = 1024, 768
want = lambda n: not WANT or n in WANT
# make_posters.py, with its helpers but without its posters
P = {'__file__': os.path.join(HERE, 'make_posters.py'), '__name__': 'posters'}; os.environ['ONLY'] = 'nothing'; exec(compile(open(P['__file__'], encoding='utf-8').read(), P['__file__'], 'exec'), P)
sc = bpy.context.scene; sc.view_settings.view_transform = 'Standard'; cam = sc.camera; TMP = P['TMP']; fbm = P['fbm']; ss = P['ss']
def shoot(name, w=W, h=H, clear=False):          # the scene as the camera sees it: rows from the top, RGBA
    r = sc.render; r.resolution_x, r.resolution_y = w, h; r.film_transparent = clear; r.image_settings.color_mode = 'RGBA'; r.filepath = f'{TMP}/{name}.png'; bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(r.filepath); a = np.array(im.pixels[:], dtype=np.float32).reshape(h, w, 4)[::-1].copy(); bpy.data.images.remove(im); return a
def save(name, a):
    a = np.clip(a, 0, 1).astype(np.float32); a = a if a.shape[2] == 4 else np.dstack([a, np.ones(a.shape[:2], np.float32)]); im = bpy.data.images.new(name, a.shape[1], a.shape[0], alpha=True); im.pixels.foreach_set(a[::-1].ravel()); im.filepath_raw = f'{OUT}/{name}.png'; im.file_format = 'PNG'; im.save(); print('broadcast', name)
def blur(a, r):
    k = np.exp(-(np.arange(-3*r, 3*r+1)/r)**2/2); k /= k.sum()
    for ax in (0, 1): a = np.apply_along_axis(lambda x: np.convolve(np.pad(x, 3*r, 'edge'), k, 'valid'), ax, a)
    return a
over = lambda a, b: a*(1-b[..., 3:])+b[..., :3]*b[..., 3:]
yy, xx = np.meshgrid(np.arange(H), np.arange(W), indexing='ij')
def wipe(): [bpy.data.objects.remove(o) for o in list(sc.collection.all_objects) if o != cam]

# ---------------------------------------------------------------- faces, in colour this time
def face(colours, args, w, h, lens, at, look, raise_=0, power=1, extra=None):      # raise_: lifts the shoulders, or the neck looks long. extra(material): what else to build
    plain, add = P['material'], P['add']
    def material(name, v, rough=.8, glow=False):
        m = plain(name, v, rough, glow); m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*colours.get(name, (v, v, v)), 1); return m
    rings = P['rings']; up = lambda q, m: V(q)+V((0, 0, raise_ if m.name[:4] in ('coat', 'shir') else 0))
    P['material'] = material; P['add'] = lambda vs, fs, mat, smooth=True: None if mat.name.startswith('wall') else add([up(q, mat) for q in vs], fs, mat, smooth); got = {}
    def take(path, *_):                          # called where the poster would have been photographed
        for o in sc.collection.all_objects:
            if o.type == 'LIGHT': o.data.energy *= power
        if extra: extra(material)
        cam.data.sensor_fit = 'VERTICAL'; cam.data.lens = lens; cam.location = at; cam.rotation_euler = (V(look)-V(at)).to_track_quat('-Z', 'Y').to_euler(); got['a'] = shoot('face', w, h, True); bpy.context.view_layer.update()
        from bpy_extras.object_utils import world_to_camera_view as see
        got['see'] = {k: (lambda q: (q.x*w, (1-q.y)*h))(see(sc, cam, V(p))) for k, p in dict(mouth=(0, -.10, -.0472), corner=(.026, -.088, -.0472), chin=(0, -.095, -.100), neck=(0, -.05, -.150), eyeL=(-.028, -.085, .015), eyeR=(.028, -.085, .015), lid=(.028, -.085, .0235), low=(.028, -.085, .0085), side=(.044, -.085, .015)).items()}; return got['a'][..., :3].mean(-1)
    P['shoot'] = take
    try: P['portrait'](*args)
    finally: P['material'], P['add'] = plain, add
    return got['a'], got['see']
def talk(a, s, d):                               # the jaw drops by d pixels: everything under the line of the lips slides down, and the gap shows teeth and dark
    if d <= 0: return a
    h, w = a.shape[:2]; y, x = np.meshgrid(np.arange(h), np.arange(w), indexing='ij'); mx, my = s['mouth']; half = abs(s['corner'][0]-mx)*.86; chin, neck = s['chin'][1], s['neck'][1]
    lat = np.sqrt(np.clip(1-((x-mx)/half)**2, 0, 1)); wide = np.exp(-((x-mx)/(half*1.9))**4); fall = 1-ss(chin, neck, y); sh = d*np.maximum(lat, .45*wide*ss(my, chin, y))*fall*(y > my)
    src = np.where(y > my, y-sh, y); i0 = np.clip(np.floor(src).astype(int), 0, h-2); f = (src-i0)[..., None]; o = a[i0, x]*(1-f)+a[i0+1, x]*f; gap = (y > my) & (src < my+.5) & (lat > 0)
    deep = np.dstack([np.full((h, w), v) for v in (.055, .018, .016, 1.)]); teeth = ((y-my) < min(9, d*.38)) & (np.abs(x-mx) < half*.72); deep[teeth] = (.60, .56, .49, 1); return np.where(gap[..., None], deep, o)
def blink(a, s):
    a = a.copy(); h, w = a.shape[:2]; y, x = np.meshgrid(np.arange(h), np.arange(w), indexing='ij'); rx = abs(s['side'][0]-s['eyeR'][0])*1.0; ry = (s['low'][1]-s['lid'][1])*.62
    for e in ('eyeL', 'eyeR'):
        ex, ey = s[e]; inn = ((x-ex)/rx)**2+((y-ey)/ry)**2 < 1; top = np.clip((ey-ry*1.35-(np.abs(x-ex)/rx)**2*-ry*.5), 0, h-1).astype(int); skin = a[top, x]; a = np.where(inn[..., None], skin*np.array([.93, .90, .89, 1]), a); lash = (np.abs((y-ey-ry*.62*np.sqrt(np.clip(1-((x-ex)/rx)**2, 0, 1)))) < 1.6) & (np.abs(x-ex) < rx*.95); a[lash] = (.10, .06, .05, 1)
    return a
def bob(material):                                # her hair: a short bob, parted at the side, ending at the jaw. Tufts over a cap, so that it isn't a helmet
    m, deep = material('hair', .02, .85), material('under', .01, 1.); R = P['random'].Random(12); tube = P['tube']
    def spot(p, z, r=1.): t = min(1, max(0, (z-.02)/.126)); k = (1-t**2.4)**.5; return V((.0800*k*r*sin(p), .008-.100*k*r*cos(p), z))
    n, k = 60, 24; vs = [spot((-1+2*i/n)*(pi-1.02)+pi, .144-.215*j/k, .97) for j in range(k+1) for i in range(n+1)]; P['add'](vs, [[j*(n+1)+i, j*(n+1)+i+1, (j+1)*(n+1)+i+1, (j+1)*(n+1)+i] for j in range(k) for i in range(n)], deep)
    part = V((.026, -.060, .131))
    for i in range(420):                         # from the parting over the crown and down
        p = (-1+2*(i+R.random())/420)*(pi-.98)+pi; p = p % (2*pi); f = abs((p+pi) % (2*pi)-pi); g = max(0, 1-(f-.98)/.9); a = part+V((R.uniform(-.010, .010), R.uniform(0, .13), .012)); r = R.uniform(1.0, 1.10); end = -.078+R.uniform(-.012, .010)
        q = [a, a.lerp(spot(p, .118, r), .55)+V((0, 0, .012)), spot(p, .098, r*1.02), spot(p, .045, r*1.05), spot(p*1., -.015, r*1.04), spot(p, -.055, r*1.02), spot(p, end, r*.93)]
        if g > 0: q[2] += V((0, -.004*g, .004*g))
        w = R.uniform(.0035, .0075); tube(q, [w*.5, w, w*1.2, w*1.2, w*1.1, w*.9, .0008], m, 5)
    for i in range(130):                         # swept off the forehead to both sides
        f = R.uniform(-1.02, 1.02); q = [part+V((R.uniform(-.006, .006), R.uniform(-.004, .02), .008)), spot(.30+(f-.30)*.45, .122, 1.0)+V((0, -.004, 0)), spot(f*.86+.05, .100, 1.03), spot(1.04 if f > .1 else -1.04, .062, 1.05), spot(1.10 if f > .1 else -1.10, .02, 1.06)]; w = R.uniform(.003, .006); tube(q, [w*.5, w, w*1.1, w, .0008], m, 5)
def makeup(a, s):                                 # lips, cheeks, and brushwork over the bare skin
    y, x = np.meshgrid(np.arange(a.shape[0]), np.arange(a.shape[1]), indexing='ij'); mx, my = s['mouth']; half = abs(s['corner'][0]-mx); lip = np.exp(-(((x-mx)/(half*.95))**4+((y-my)/(half*.27))**4))*.8; a = a.copy(); a[..., :3] *= 1-lip[..., None]*np.array((.18, .55, .50))
    for e, d in (('eyeL', -1), ('eyeR', 1)): ex, ey = s[e]; c = np.exp(-(((x-ex-d*14)/34.)**2+((y-ey-62)/26.)**2))*.30; a[..., :3] *= 1-c[..., None]*np.array((0, .30, .30)); c = np.exp(-(((x-ex)/26.)**2+((y-ey+11)/9.)**2))*.45; a[..., :3] *= 1-c[..., None]*np.array((.35, .45, .35))
    f = fbm(10, 41, *a.shape[:2]); b = fbm(60, 43, *a.shape[:2]); a[..., :3] *= (.92+.10*f+.05*b)[..., None]; g = np.maximum(a[..., :3].mean(-1), 1e-3); q = g*11; l = np.floor(q); a[..., :3] *= (.5+.5*(l+ss(.3, .7, q-l))/11/g)[..., None]; return a
def grade(a, seed): return np.clip(a*(.90+.18*fbm(6, seed, H, W))[..., None], 0, 1)             # brushed over, like everything else in the game
if want('reader'):
    a, s = face(dict(skin=(.40, .235, .170), hair=(.050, .022, .012), dark=(.02, .012, .01), white=(.50, .48, .44), coat=(.100, .022, .026), shirt=(.42, .39, .33)), (11, .94, .98, .78, .08, .0, 'none', ()), W, H, 92, (.05, -1.62, .0), (-.045, 0, -.052), .040, .62, bob); a = makeup(a, s)
    g = np.dstack([np.interp(yy, (0, H), q) for q in ((.055, .030), (.075, .040), (.125, .060))]); beams = np.maximum(0, np.sin(xx*.006+yy*.0032+1))**6*.5+np.maximum(0, np.sin(xx*.011-yy*.004))**10*.35; g = g+beams[..., None]*np.array((.05, .085, .15))
    for x0, y0, x1, y1 in ((60, 90, 392, 372),):         # the panel over her shoulder: a dark street
        inn = (xx > x0) & (xx < x1) & (yy > y0) & (yy < y1); edge = inn & ~((xx > x0+7) & (xx < x1-7) & (yy > y0+7) & (yy < y1-7)); sky = np.array((.030, .036, .055))+np.exp(-((xx-300)/60.)**2-((yy-190)/70.)**2)[..., None]*np.array((.62, .40, .16)); roof = yy > 250+42*np.abs(((xx-60) % 118)/59.-1); pic = np.where(roof[..., None], np.array((.016, .016, .021)), sky); g = np.where(inn[..., None], pic, g); g[edge] = (.42, .36, .27)
        for wx, wy in ((112, 306), (236, 318)): g[(np.abs(xx-wx) < 9) & (np.abs(yy-wy) < 12)] = (.55, .36, .12)
    desk = yy > 640+.00012*(xx-W/2)**2; wood = np.array((.115, .062, .036))*(.6+.8*fbm(30, 77, H, W))[..., None]; print('mouth', s['mouth'], 'eye', s['eyeR'], 'chin', s['chin'])
    for name, d, shut in (('0', 0, False), ('1', 7, False), ('2', 15, False), ('3', 24, False), ('Blink', 0, True)):
        q = talk(a, s, d); q = blink(q, s) if shut else q; c = over(g, q); c = np.where(desk[..., None], wood, c); c[np.abs(yy-640-.00012*(xx-W/2)**2) < 3] = (.34, .22, .12)
        paper = (np.abs(xx-560+(yy-680)*.5) < 90) & (np.abs(yy-676) < 15); c[paper] = (.55, .52, .45); save('TV_Reader_'+name, grade(c, 5))
if want('clara'):                                 # the photograph on her poster, before it was copied to death
    w, h = 500, 536; a, s = face({}, (4, .93, .88, .90, 0, .20, 'long', ()), w, h, 85*450/420*.7, (.02, -1.05, .0), (0, 0, -.030)); m = over(np.full((h, w, 3), .13)+.10*fbm(3, 8, h, w)[..., None], a).mean(-1); m = np.clip((m-.10)/.72, 0, 1)**1.05; y, x = np.meshgrid(np.arange(h), np.arange(w), indexing='ij')
    m = m*(1.08-.9*(((x-w/2)/w)**2+((y-h/2)/h)**2))+np.random.default_rng(4).normal(0, .022, m.shape); q = m*8; l = np.floor(q); m = m*.5+.5*(l+ss(.3, .7, q-l))/8; m *= 1-.22*np.exp(-((x-352+5*np.sin(y*.02))/1.8)**2); photo = np.dstack([m*.92, m*.86, m*.74])
    c = np.dstack([np.interp(yy, (0, H), q) for q in ((.050, .025), (.060, .030), (.095, .045))])*(.7+.6*fbm(4, 12, H, W))[..., None]; x0, y0 = (W-w)//2, 26; c[y0-12:y0+h+12, x0-12:x0+w+12] = (.52, .48, .40); c[y0:y0+h, x0:x0+w] = np.clip(photo, 0, 1); save('TV_Clara', grade(c, 9))

# ---------------------------------------------------------------- places
def bring(name, keep=lambda n: True):
    old = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=f'{MODELS}/{name}.fbx'); new = [o for o in bpy.data.objects if o not in old]
    for o in new:
        if not keep(o.name): bpy.data.objects.remove(o); continue
        for sl in o.material_slots:
            if sl.material: tint(sl.material)
    return [o for o in bpy.data.objects if o not in old]
def tint(m):
    n = m.name.split('.')[0]; n = 'CarPaintCleanBlack' if n.startswith('CarPaint') else n; f = f'{OUT}/{n}_BaseColor.png'; m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    for l in list(b.inputs['Base Color'].links)+list(b.inputs['Normal'].links): m.node_tree.links.remove(l)
    if os.path.exists(f): t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(f, check_existing=True); m.node_tree.links.new(t.outputs[0], b.inputs['Base Color'])
    b.inputs['Metallic'].default_value = 0; b.inputs['Roughness'].default_value = .25 if 'Glass' in n or n == 'Asphalt' else .85
    if n in ('LampGlass', 'DoorGlass'): b.inputs['Emission Color'].default_value = (1, .62, .28, 1); b.inputs['Emission Strength'].default_value = 5 if n == 'LampGlass' else .5
def light(kind, loc, power, colour, size=.3, aim=None):
    l = bpy.data.lights.new('l', kind); l.energy = power; l.color = colour; o = bpy.data.objects.new('l', l); o.location = loc; sc.collection.objects.link(o)
    if kind == 'SPOT': l.spot_size = size; l.shadow_soft_size = .1; o.rotation_euler = (V(aim)-V(loc)).to_track_quat('-Z', 'Y').to_euler()
    else: l.shadow_soft_size = size
def ground(mat, z, size=40):
    me = bpy.data.meshes.new('g'); q = size; me.from_pydata([(-q, -q, z), (q, -q, z), (q, q, z), (-q, q, z)], [], [[0, 1, 2, 3]]); l = me.uv_layers.new().data
    for i, (u, v) in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))): l[i].uv = (u*q/2, v*q/2)
    m = bpy.data.materials.new(mat); tint(m); me.materials.append(m); o = bpy.data.objects.new('g', me); sc.collection.objects.link(o)
def look(at, to, lens): cam.data.type = 'PERSP'; cam.data.sensor_fit = 'HORIZONTAL'; cam.data.lens = lens; cam.data.clip_end = 200; cam.location = at; cam.rotation_euler = (V(to)-V(at)).to_track_quat('-Z', 'Y').to_euler()
def night(v): bg = sc.world.node_tree.nodes['Background'].inputs; bg[0].default_value = (*v, 1); bg[1].default_value = 1
if want('house'):
    wipe(); bring('House', lambda n: 'Chain' not in n and 'Window_Glass' not in n); ground('Grass', -.36); night((.010, .013, .022)); look((-11.4, 5.1, 1.35), (-5.1, 2.75, 1.45), 30)
    light('POINT', (-5.6, 2.85, 1.85), 38, (1, .60, .28)); light('POINT', (-10.5, -2.5, 2.2), 420, (.12, .28, 1.), .2); light('SPOT', (-13, 7.5, 2.6), 900, (.75, .85, 1), 1.0, (-5.1, 3, 1.2))
    m = bpy.data.materials.new('tape'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.62, .52, .10, 1); b.inputs['Emission Color'].default_value = (.62, .5, .1, 1); b.inputs['Emission Strength'].default_value = .16
    dark = bpy.data.materials.new('ink'); dark.use_nodes = True; dark.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.01, .01, .01, 1)
    for (ax, ay, az), (bx, by, bz), sag in (((-6.4, 1.1, .75), (-6.4, 3.15, .92), .06), ((-8.0, .2, .85), (-8.0, 6.4, .80), .14)):
        n = 24; vs = []; at = lambda t: V((ax+(bx-ax)*t, ay+(by-ay)*t, az+(bz-az)*t-sag*4*t*(1-t)))
        for i in range(n+1): p = at(i/n); vs += [p+V((.01*sin(i), 0, -.045)), p+V((-.01*sin(i), 0, .045))]
        me = bpy.data.meshes.new('t'); me.from_pydata([tuple(v) for v in vs], [], [[2*i, 2*i+2, 2*i+3, 2*i+1] for i in range(n)]); me.materials.append(m); sc.collection.objects.link(bpy.data.objects.new('t', me)); L_ = (V((bx, by, bz))-V((ax, ay, az))).length; k = max(1, int(L_/.95))
        for i in range(k):
            t = (i+.5)/k; c = bpy.data.curves.new('w', 'FONT'); c.body = 'POLICE'; c.size = .085; c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.space_character = 1.3; c.materials.append(dark); o = bpy.data.objects.new('w', c); o.location = at(t)+V((-.022, 0, 0)); o.rotation_euler = (pi/2, 0, -pi/2); sc.collection.objects.link(o)
    c = shoot('house')[..., :3]; save('TV_House', grade(c, 21))
if want('van'):
    wipe(); bring('Car_Van'); ground('Asphalt', 0); night((.012, .014, .018)); lo = V((9, 9, 9)); hi = -lo
    for o in bpy.data.objects:
        if o.type == 'MESH' and o.name != 'g':
            for q in o.bound_box: p = o.matrix_world@V(q); lo = V(map(min, lo, p)); hi = V(map(max, hi, p))
    print('van', tuple(lo), tuple(hi)); look((hi.x+3.2, lo.y-3.0, 3.1), ((lo.x+hi.x)/2, (lo.y+hi.y)/2-.2, .75), 34); light('POINT', (hi.x+1.5, lo.y-1.2, 4.6), 330, (1, .72, .42), .15); light('POINT', (lo.x-3, hi.y+1, 4.8), 160, (.6, .75, 1), .2)
    c = shoot('van')[..., :3]; m = c.mean(-1); m = np.clip((m-.008)*3.6, 0, 1)**.85; r = np.random.default_rng(3); m = m+r.normal(0, .035, m.shape); m[::3] *= .86; c = np.dstack([m*.84, m*.98, m*.90]); save('TV_Van', grade(c, 31))

# ---------------------------------------------------------------- lettering
def letters(w, h, lines):                        # lines: (text, height of the letters, x, line it stands on, room it may take, fatness). White on nothing
    wipe(); ink = P['material']('ink', 1, 1, True)
    for txt, size, x, y, room, fat in lines:
        c = bpy.data.curves.new('t', 'FONT'); c.body = txt; c.size = size*1.38; c.offset = fat*size; c.align_x = 'LEFT'; c.align_y = 'TOP_BASELINE'; c.materials.append(ink); o = bpy.data.objects.new('t', c); sc.collection.objects.link(o); bpy.context.view_layer.update(); k = min(1, room/max(o.dimensions.x, 1)) if room else 1; o.scale = (k, 1, 1); o.location = (x, h-y, 0)
    night((0, 0, 0)); cam.data.type = 'ORTHO'; cam.data.ortho_scale = max(w, h); cam.data.sensor_fit = 'AUTO'; cam.location = (w/2, h/2, 50); cam.rotation_euler = (0, 0, 0); cam.data.clip_end = 1000; return shoot('t', w, h)[..., 0]
if want('captions'):
    h = 138
    for name, big, small in (('Gang', 'KIDNAP GANG STILL ON THE LOOSE', 'Police appeal for information'), ('Homes', 'TAKEN FROM THEIR OWN HOMES', 'No ransom has been demanded'), ('Clara', 'CLARA VANE', 'Missing since October 2024'), ('Door', 'NO SIGN OF A BREAK-IN', 'Every door was opened from the inside'), ('Van', 'DARK VAN SOUGHT', 'At least three members, police say')):
        t = letters(W, h, [('LATE', 30, 62, 62, 0, .012), ('NEWS', 30, 57, 104, 0, .012), (big, 42, 208, 66, 770, .010), (small, 25, 210, 112, 770, 0)]); y, x = np.meshgrid(np.arange(h), np.arange(W), indexing='ij'); f = fbm(9, len(big), h, W)
        a = np.zeros((h, W, 4)); red = (x > 34) & (x < 184) & (y > 12) & (y < 126); bar = (x >= 184) & (x < 990) & (y > 12) & (y < 126); a[bar] = (.035, .040, .060, .93); a[red] = (.42, .055, .045, 1); a[(x > 34) & (x < 990) & (y >= 122) & (y < 127)] = (.72, .55, .25, 1); a[..., :3] *= (.8+.4*f)[..., None]; a[..., :3] = a[..., :3]*(1-t[..., None])+np.array((.90, .87, .78))*t[..., None]; save('TV_Caption_'+name, a)
    w, h = 4096, 64; t = letters(w, h, [('HEAVY RAIN AND THUNDER OVERNIGHT     -     CEMETERY ROAD CLOSED AFTER DARK     -     POLICE: KEEP YOUR DOORS LOCKED     -     PARISH OFFICE SHUT UNTIL FURTHER NOTICE     -', 30, 40, 43, w-80, .004)]); a = np.zeros((h, w, 4)); a[..., :] = (.50, .40, .20, .95); a[:3] = (.75, .60, .32, 1); a[..., :3] = a[..., :3]*(1-t[..., None])+np.array((.035, .025, .02))*t[..., None]; save('TV_Ticker', a)

# ---------------------------------------------------------------- shapes against the light: white where he is. The picture is 1 m wide and 2 m high, his feet at the bottom
if want('shapes'):
    for name, turn, step in (('Shape_Waiting', 0, False), ('Shape_Passing', 90, True)):
        wipe(); new = bring('Intruder', lambda n: 'Arm_R' not in n); white = P['material']('w', 1, 1, True)
        for o in new:
            for i in range(len(o.data.materials)): o.data.materials[i] = white
        l = next(o for o in new if 'Arm_L' in o.name); l.rotation_mode = 'XYZ'; l.rotation_euler.x += radians(62); r = l.copy(); r.scale.x *= -1; r.location.x *= -1; sc.collection.objects.link(r)
        root = bpy.data.objects.new('root', None); sc.collection.objects.link(root)
        for o in new+[r]: o.parent = root
        root.rotation_euler.z = radians(turn); night((0, 0, 0)); cam.data.type = 'ORTHO'; cam.data.sensor_fit = 'AUTO'; cam.data.ortho_scale = 2; cam.location = (0, -10, 1); cam.rotation_euler = (pi/2, 0, 0); cam.data.clip_end = 100
        a = shoot(name, 256, 512)[..., 0]; a = blur(np.clip(a, 0, 1), 5); save(name, np.dstack([a]*3))
