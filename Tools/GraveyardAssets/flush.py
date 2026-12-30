# Keeps surfaces from flickering (z-fighting). Loaded by make_models.py, which calls unflush() on everything it exports.
# The models are made of many closed solids, and two of them often have faces that lie in exactly the same plane, looking the same way: a stone trim flush with its wall, a drawer front
# flush with its cabinet. A graphics card can't tell which of the two is in front. Here the smaller face of such a pair is moved outwards until it is clearly in front:
# by 2 mm on anything bigger than 20 cm, less on small parts, never less than 0.3 mm. Nothing else changes: not the texture coordinates, the materials or the number of vertices.
import numpy as np
FLUSH_MIN, FLUSH_MAX = .0003, .002
# parts of one model that are never seen together: (name of one, start of the names of the others)
NEVER_TOGETHER = [('FalseWall_Whole', 'FalseWall_')]
LEAVE = ('Newspaper',)                          # sheets of paper lying on each other: they are thinner than the smallest step
def never_together(a, b): return any((a == p and b.startswith(q)) or (b == p and a.startswith(q)) for p, q in NEVER_TOGETHER) and a != b

def flat_parts(o, k):                           # the flat faces of one object, each made of all the polygons of one solid that lie side by side in one plane
    me = o.data; n = len(me.polygons); nv = len(me.vertices); co = np.empty(nv*3); me.vertices.foreach_get('co', co); W3 = np.array(o.matrix_world.to_3x3()); co = co.reshape(-1, 3)@W3.T+np.array(o.matrix_world.translation)
    me.calc_loop_triangles(); t = len(me.loop_triangles); get = lambda what, m: (lambda a: (me.loop_triangles.foreach_get(what, a), a)[1])(np.empty(t*m, int)); tv = get('vertices', 3).reshape(-1, 3); tl = get('loops', 3).reshape(-1, 3); tp = get('polygon_index', 1)
    mi = np.empty(n, int); me.polygons.foreach_get('material_index', mi); uv = np.zeros(len(me.loops)*2)
    if me.uv_layers.active: me.uv_layers.active.data.foreach_get('uv', uv)
    uv = uv.reshape(-1, 2); P = co[tv]; c = np.cross(P[:, 1]-P[:, 0], P[:, 2]-P[:, 0]); pn = np.zeros((n, 3)); np.add.at(pn, tp, c); L = np.linalg.norm(pn, axis=1); area = L/2; pn /= np.maximum(L, 1e-20)[:, None]
    solid = np.arange(nv); e = np.empty(len(me.edges)*2, int); me.edges.foreach_get('vertices', e); e = e.reshape(-1, 2)
    while True:                                 # number the solids: corners joined by edges get the same number
        q = solid.copy(); np.minimum.at(q, e[:, 0], solid[e[:, 1]]); np.minimum.at(q, e[:, 1], solid[e[:, 0]]); q = q[q]
        if (q == solid).all(): break
        solid = q
    order = np.argsort(solid, kind='stable'); cut = np.flatnonzero(np.diff(solid[order]))+1; members = {int(solid[g[0]]): g for g in np.split(order, cut)} if nv else {}
    verts = [tuple(p.vertices) for p in me.polygons]; edges = {}; near = [[] for _ in range(n)]
    for i, p in enumerate(verts):
        for x, y in zip(p, p[1:]+p[:1]): edges.setdefault((x, y) if x < y else (y, x), []).append(i)
    for ps in edges.values():
        for x in ps:
            for y in ps:
                if x != y: near[x].append(y)
    tris = [[] for _ in range(n)]; [tris[p].append(i) for i, p in enumerate(tp)]
    seen = np.zeros(n, bool); out = []; names = [m.name if m else '' for m in me.materials] or ['']; mt = np.minimum(mi, len(names)-1)[tp]
    for s in np.argsort(-area):
        if seen[s] or area[s] < 1e-7: continue
        seen[s] = True; q = [s]; at = co[verts[s][0]]
        for f in q:
            for g in near[f]:
                if not seen[g] and pn[g]@pn[s] > .999995 and np.abs((co[list(verts[g])]-at)@pn[s]).max() < 1e-4: seen[g] = True; q.append(g)
        A = area[q].sum()
        if A < 1e-5: continue
        ti = [i for f in q for i in tris[f]]; vs = np.unique(tv[ti]); lo, hi = co[vs].min(0), co[vs].max(0); size = np.linalg.norm(hi-lo); d = co[members[int(solid[vs[0]])]]@pn[s]
        out.append(dict(o=k, name=o.name, mat=[names[i] for i in mt[ti]], n=pn[s], at=at, area=A, vs=vs, lo=lo, hi=hi, P=co[tv[ti]], uv=uv[tl[ti]], size=size, step=min(.01*size, .15*(d.max()-d.min())), off=0.))
    return co, pn, area, out, W3

def clip(A, B):                                 # the part of triangle A inside triangle B, both (x, y) and counter-clockwise
    X = lambda o, a, b: (a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0]); Q = A
    for a, b in zip(B, (*B[1:], B[0])):
        R = []
        for p, r in zip(Q, (*Q[1:], *Q[:1])):
            s, z = X(a, b, p), X(a, b, r)
            if s >= 0: R.append(p)
            if s*z < 0: f = s/(s-z); R.append((p[0]+(r[0]-p[0])*f, p[1]+(r[1]-p[1])*f))
        Q = R
        if len(Q) < 3: return []
    return Q
def bary(T, p):
    (ax, ay), (bx, by), (cx, cy) = T; d = (by-cy)*(ax-cx)+(cx-bx)*(ay-cy); u = ((by-cy)*(p[0]-cx)+(cx-bx)*(p[1]-cy))/d; v = ((cy-ay)*(p[0]-cx)+(ax-cx)*(p[1]-cy))/d; return u, v, 1-u-v
def fights(f, g, need):                         # do these two flat faces cover each other somewhere, looking different?
    n = f['n']; u = np.cross(n, (1, 0, 0) if abs(n[0]) < .8 else (0, 1, 0)); u /= np.linalg.norm(u); w = np.cross(n, u); F = np.stack([f['P']@u, f['P']@w], -1); H = np.stack([g['P']@u, g['P']@w], -1)
    Fl, Fh, Hl, Hh = F.min(1), F.max(1), H.min(1), H.max(1); got = 0
    for i in np.where(((Fh > H.min((0, 1))) & (Fl < H.max((0, 1)))).all(1))[0]:
        for j in np.where(((Hh > Fl[i]) & (Hl < Fh[i])).all(1))[0]:
            Q = clip([tuple(p) for p in F[i]], [tuple(p) for p in H[j]])
            if not Q: continue
            a = abs(sum(p[0]*r[1]-p[1]*r[0] for p, r in zip(Q, Q[1:]+Q[:1])))/2
            if a < 1e-9: continue
            if f['mat'][i] == g['mat'][j]:      # the same picture in the same place: nobody can tell which of the two is drawn
                p = (sum(q[0] for q in Q)/len(Q), sum(q[1] for q in Q)/len(Q)); d = np.dot(bary(F[i], p), f['uv'][i])-np.dot(bary(H[j], p), g['uv'][j]); d -= np.round(d)
                if np.abs(d).max() < .003: continue
            got += a
            if got > need: return True
    return False

def beside(F):                                  # for each flat face, the smaller ones that lie in the same place and look the same way
    N = np.array([f['n'] for f in F]); lo = np.array([f['lo'] for f in F])-FLUSH_MAX; hi = np.array([f['hi'] for f in F])+FLUSH_MAX; C = .25; a, b = np.floor(lo/C).astype(int).tolist(), np.floor(hi/C).astype(int).tolist(); grid = {}
    way = [[(k, n[k] > 0) for k in range(3) if abs(n[k]) > .57] for n in N.tolist()]                    # only faces that look roughly the same way are worth comparing
    cells = lambda i: [(x, y, z, *w) for w in way[i] for x in range(a[i][0], b[i][0]+1) for y in range(a[i][1], b[i][1]+1) for z in range(a[i][2], b[i][2]+1)]
    for i in range(len(F)):
        for c in cells(i): grid.setdefault(c, []).append(i)
    for i, f in enumerate(F):
        c = cells(i); c = np.arange(i+1, len(F)) if len(c) > 300 else np.array(sorted({j for q in c for j in grid[q] if j > i}), int)
        if len(c): c = c[N[c]@N[i] > .99999]
        yield i, f, c[(lo[c] < hi[i]).all(1) & (hi[c] > lo[i]).all(1)] if len(c) else c
def unflush_once(group):                        # returns how many faces it moved, and how far at most
    data = [flat_parts(o, k) for k, o in enumerate(group)]; F = sorted((f for d in data for f in d[3]), key=lambda f: -f['area']); under = [[] for _ in F]; moved = 0; worst = 0
    if len(F) < 2: return 0, 0
    for i, f, c in beside(F):                   # largest first, so everything it has to clear is settled already
        for j, step, s in sorted(under[i], key=lambda q: q[2]+F[q[0]]['off']):
            top = s+F[j]['off']                                                                         # how far the other face now lies in front of this one
            if abs(f['off']-top) < step*.8: f['off'] = max(0, top+step)
        for j in c:
            g = F[j]; step = min(FLUSH_MAX, max(FLUSH_MIN, min(f['step'], g['step']))); s = (f['at']-g['at'])@g['n']
            if abs(s) < step+f['off'] and not never_together(f['name'], g['name']) and fights(f, g, min(2e-5, .02*g['area'])): under[j].append((i, step, s))
    for k, o in enumerate(group):
        push = [f for f in F if f['o'] == k and f['off'] > 0]
        if not push: continue
        co, pn, area, _, W3 = data[k]; me = o.data; touch = {}; at = {}
        for f in push:
            for v in f['vs']: touch.setdefault(int(v), []).append(f)
        for p in me.polygons:
            if area[p.index] > 1e-8:
                for v in p.vertices:
                    if v in touch: at.setdefault(v, []).append(p.index)
        for v, fs in touch.items():             # move the corner so that the pushed faces come out and all its other faces stay in their planes
            A = [f['n'] for f in fs]; b = [f['off'] for f in fs]; big = max(b); m = len(fs)
            for p in at.get(v, ()):
                if all(pn[p]@a < .9999 for a in A): A.append(pn[p]); b.append(0)
            A, b = np.array(A), np.array(b); d = np.linalg.lstsq(A, b, rcond=1e-3)[0]
            if np.linalg.norm(d) > 2*big or np.abs(A[:m]@d-b[:m]).max() > .1*big: d = np.linalg.lstsq(A[:m], b[:m], rcond=1e-2)[0]
            if np.linalg.norm(d) > 2*big: d = A[0]*b[0]
            me.vertices[v].co = V(me.vertices[v].co)+V(np.linalg.solve(W3, d))
        me.update(); moved += len(push); worst = max(worst, max(f['off'] for f in push))
    return moved, worst
def unflush(objs):
    bpy.context.view_layer.update(); objs = [o for o in objs if o.type == 'MESH' and not o.data.shape_keys and o.name not in LEAVE]
    if not objs: return
    groups = [[o] for o in {o.data: o for o in objs}.values()] if len({o.data for o in objs}) < len(objs) else [objs]      # the assembled graveyard repeats its models: put each right by itself
    for g in groups:
        for turn in range(8):                   # moving one face can bring it level with another, so look again
            moved, worst = unflush_once(g)
            if not moved: break
            print(f'FLUSH {g[0].name}: {moved} faces moved, by up to {worst*1000:.1f} mm')
        else: print(f'FLUSH {g[0].name}: STILL NOT CLEAR')
