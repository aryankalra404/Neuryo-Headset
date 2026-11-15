# Fit the v7 headset (built on the shared 540 mm mannequin, mm) onto the SyntheticEyes GNM head
# (metres in its glTF bust frame). Writes a new GLB in GNM millimetres.
import sys, os, json, struct, numpy as np, trimesh
from scipy.interpolate import RBFInterpolator
from scipy.spatial import cKDTree
sys.path.insert(0, os.path.dirname(__file__))
import heads, hs, glb

OUT = sys.argv[1] if len(sys.argv) > 1 else heads.R + '/designs/v7/onhead/neuryo-v7-onhead.glb'
F, H = heads.mann_field()
A = json.load(open(os.path.join(os.path.dirname(__file__), 'align_s.json')))
Ra, sa, ta = np.array(A['R']), A['s'], np.array(A['t'])
fwd = lambda p: (sa * (Ra @ np.asarray(p, float).T)).T + ta

# ---- surfaces ------------------------------------------------------------------------------
def field_mesh(field, el0=-70):
    az = np.arange(0, 361, 1.0); el = np.arange(el0, 91, 1.0)
    AZ, EL = np.meshgrid(az, el)
    P = heads.dirs(AZ, EL) * heads.field_lookup(field, AZ, EL)[..., None]
    na, ne = len(az), len(el); idx = np.arange(na * ne).reshape(ne, na)
    a, b, c, d = idx[:-1, :-1], idx[:-1, 1:], idx[1:, :-1], idx[1:, 1:]
    f = np.r_[np.c_[a.ravel(), c.ravel(), b.ravel()], np.c_[b.ravel(), c.ravel(), d.ravel()]]
    m = trimesh.Trimesh(P.reshape(-1, 3), f, process=True)   # merges the seam / pole
    if np.einsum('ij,ij->i', m.vertex_normals, m.vertices).mean() < 0: m.invert()   # normals outward
    return m

Sm = field_mesh(F)                                            # mannequin skull, ears filled
skin = [g for g in heads.gnm() if g[0] == 'skin'][0]
Gfull = trimesh.Trimesh(skin[1], skin[2], process=False)
V = Gfull.vertices
pinna_v = (np.abs(V[:, 0]) > 80) & (V[:, 1] > 230) & (V[:, 1] < 315) & (V[:, 2] > -25) & (V[:, 2] < 40)
keepf = ~pinna_v[Gfull.faces].any(1)
Sg = trimesh.Trimesh(V, Gfull.faces[keepf], process=False)   # GNM skin without the pinnae
mann_real = trimesh.Trimesh(*heads.mann()[0][0][1:], process=False)

def closest(mesh, P):
    cp, d, tri = trimesh.proximity.closest_point(mesh, P)
    bary = trimesh.triangles.points_to_barycentric(mesh.triangles[tri], cp)
    vn = mesh.vertex_normals[mesh.faces[tri]]
    n = np.einsum('ij,ijk->ik', bary, vn); n /= np.linalg.norm(n, axis=1, keepdims=True)
    return cp, n

# ---- landmarks: mannequin mm -> GNM mm -----------------------------------------------------
rig = json.load(open(heads.R + '/designs/v7/onhead/assets/rig.json'))
eyeGL, eyeGR = np.array(rig['eye_rest_L']) * 1000, np.array(rig['eye_rest_R']) * 1000
eyeML, eyeMR = np.array(H['eyes']['L']), np.array(H['eyes']['R'])
k_face = np.linalg.norm(eyeGL - eyeGR) / np.linalg.norm(eyeML - eyeMR)
src, dst, smooth = [], [], []
def pair(a, b, s): src.append(np.asarray(a, float)); dst.append(np.asarray(b, float)); smooth.append(s)
pair(eyeML, eyeGL, 0); pair(eyeMR, eyeGR, 0)
pair(H['sites']['Nz']['xyz'], [0, 308.2, 124.0], 0)
# forehead and under-eye sites: same offset from the eye as on the mannequin (scaled by the eye
# spacing), then dropped onto the GNM skin
for name, eyeM, eyeG in [('Fpz', None, None), ('Fp1', eyeML, eyeGL), ('Fp2', eyeMR, eyeGR), ('AF7', eyeML, eyeGL),
                         ('AF8', eyeMR, eyeGR), ('AFz', None, None), ('F7', eyeML, eyeGL), ('F8', eyeMR, eyeGR)]:
    p = np.array(H['sites'][name]['xyz'])
    if eyeM is None: eyeM, eyeG = (eyeML + eyeMR) / 2, (eyeGL + eyeGR) / 2
    q = eyeG + (p - eyeM) * k_face
    q = closest(Sg, q[None])[0][0]
    pair(p, q, 0.5)
for name, eyeM, eyeG in [('EOG_L', eyeML, eyeGL), ('EOG_R', eyeMR, eyeGR)]:
    p = np.array(H['extra'][name]['xyz']); q = closest(Sg, (eyeG + (p - eyeM) * k_face)[None])[0][0]; pair(p, q, 0.5)
# ears (pinna centroid, top, lobe), both sides
EAR_M = dict(c=[77.0, -16.4, -22.6], top=[77.7, 5.8, -16.8], lobe=H['lobe']['p'])
EAR_G = dict(c=[85.6, 281.0, 12.8], top=[87.9, 302.9, 15.6], lobe=[81.0, 251.5, 17.5])
for k in EAR_M:
    for s in (1, -1):
        pair(np.array(EAR_M[k]) * [s, 1, 1], np.array(EAR_G[k]) * [s, 1, 1], 1.0)
# skull: the similarity ICP's closest points, top / back / sides (not the face, not the ears)
az, el = np.meshgrid(np.arange(0, 360, 6.0), np.arange(-30, 90, 5.0)); az, el = az.ravel(), el.ravel()
front = (az < 70) | (az > 290)
ok = ~(front & (el < 50)) & ~((el < 15) & (((az > 60) & (az < 130)) | ((az > 230) & (az < 300))))
ok &= ~((el < -5) & ~((az > 130) & (az < 230)))
az, el = az[ok], el[ok]
P = heads.dirs(az, el) * heads.field_lookup(F, az, el)[:, None]
Q = closest(Sg, fwd(P))[0]
for p, q in zip(P, Q): pair(p, q, 20.0)
src, dst, smooth = np.array(src), np.array(dst), np.array(smooth)
tps = RBFInterpolator(src, dst - src, kernel='linear', degree=1, smoothing=smooth)
T = lambda p: np.asarray(p, float) + tps(np.atleast_2d(p))
res = np.linalg.norm(T(src) - dst, axis=1)
print('TPS landmark residual (face/ears):', res[smooth <= 1].round(2), 'skull mean', res[smooth > 1].mean().round(2))

# ---- the map ---------------------------------------------------------------------------------
def Mmap(P):
    foot, nm = closest(Sm, P)
    hgt = np.einsum('ij,ij->i', P - foot, nm)
    g, ng = closest(Sg, T(foot))
    return g + hgt[:, None] * ng, nm, ng

def rot_between(a, b):   # per-row rotation matrices taking unit a to unit b
    v = np.cross(a, b); c = np.einsum('ij,ij->i', a, b); s = np.linalg.norm(v, axis=1)
    K = np.zeros((len(a), 3, 3))
    K[:, 0, 1], K[:, 0, 2], K[:, 1, 0], K[:, 1, 2], K[:, 2, 0], K[:, 2, 1] = -v[:, 2], v[:, 1], v[:, 2], -v[:, 0], -v[:, 1], v[:, 0]
    f = np.where(s > 1e-9, (1 - c) / np.maximum(s, 1e-9) ** 2, 0.5)
    return np.eye(3)[None] + K + (K @ K) * f[:, None, None]

def kabsch(Pa, Pb):
    ca, cb = Pa.mean(0), Pb.mean(0)
    U, S, Vt = np.linalg.svd((Pa - ca).T @ (Pb - cb)); d = np.sign(np.linalg.det(Vt.T @ U.T))
    Rm = Vt.T @ np.diag([1, 1, d]) @ U.T
    M = np.eye(4); M[:3, :3] = Rm; M[:3, 3] = cb - Rm @ ca
    return M

def frame(o, n, up):
    z = np.asarray(n, float); z /= np.linalg.norm(z)
    y = np.asarray(up, float) - z * np.dot(up, z); y /= np.linalg.norm(y)
    M = np.eye(4); M[:3, 0] = np.cross(y, z); M[:3, 1] = y; M[:3, 2] = z; M[:3, 3] = o; return M

# ---- headset -------------------------------------------------------------------------------
js, b, N, parent, W, part, MV = hs.load()
def subtree(i):
    out = [i]
    for c in N[i].get('children', []): out += subtree(c)
    return out
BIG = {'podL': [0, 1, 6, 45, 46, 47, 48, 49], 'podR': [278, 279, 50, 51, 52, 53, 54], 'eog': [10], 'anchor': [80],
       'fz': [212], 'pz': [258], 'ref': [61], 'm2': [65], 'ppg': [335], 'cam': [159], 'camB': [166], 'camC': [129],
       'dial': [320], 'dialB': [323]}
owner = {}
for u, roots in BIG.items():
    for r in roots:
        for j in subtree(r): owner[j] = u
mesh_nodes = [i for i in MV]
small = {i for i in mesh_nodes if i not in owner and (MV[i].max(0) - MV[i].min(0)).max() < 16}
flex = [i for i in mesh_nodes if i not in owner and i not in small]
print('rigid units', len(BIG), 'small rigid', len(small), 'flexible meshes', len(flex), 'flex verts', sum(len(MV[i]) for i in flex))

# rigid big units
UT = {}
for u, roots in BIG.items():
    P = np.vstack([MV[j] for r in roots for j in subtree(r) if j in MV])
    if u == 'ppg':
        lobeM = frame(H['lobe']['p'], [0.913, -0.164, 0.372], [0.248, 0.95, -0.188])
        lobeG = frame(EAR_G['lobe'], [0.949, -0.095, 0.302], [0.083, 0.995, 0.052])
        UT[u] = lobeG @ np.linalg.inv(lobeM)
    else:
        Q, _, _ = Mmap(P)
        UT[u] = kabsch(P, Q)
    UT[u + '_P'] = P

# clearance fix for rigid units that touch the skin: keep at least the clearance they had on the mannequin
def clearance(mesh, P):
    cp, n = closest(mesh, P); return np.einsum('ij,ij->i', P - cp, n), n
for u in BIG:
    if u == 'ppg': continue
    P = UT[u + '_P']; Pn = (np.c_[P, np.ones(len(P))] @ UT[u].T)[:, :3]
    c0, _ = clearance(mann_real, P); c1, n1 = clearance(Gfull, Pn)
    near = c0 < 12
    if not near.any(): continue
    deficit = (c0[near] - c1[near]).max()
    push = n1[near][np.argmax(c0[near] - c1[near])]
    print(f'{u:7s} min clearance mannequin {c0.min():6.2f}  on GNM {c1.min():6.2f}  worst deficit {deficit:5.2f}')
    if deficit > 0.3:
        mvec = n1[near].mean(0); mvec /= np.linalg.norm(mvec)
        UT[u][:3, 3] += mvec * (deficit - 0.3) / max(np.dot(mvec, push), 0.3)

# blend field: flexible geometry near a rigid unit follows that unit (lead ends, the ring in the pod tunnels)
trees = {u: cKDTree(UT[u + '_P']) for u in BIG}
def Fmap(P):
    Q, nm, ng = Mmap(P)
    corr = np.zeros_like(Q); wsum = np.zeros(len(P))
    for u in BIG:
        d, _ = trees[u].query(P, distance_upper_bound=40)
        w = np.exp(-(np.minimum(d, 40) / 9.0) ** 2); w[~np.isfinite(d)] = 0
        if not w.any(): continue
        Tu = (np.c_[P, np.ones(len(P))] @ UT[u].T)[:, :3]
        corr += w[:, None] * (Tu - Q); wsum += w
    Q = Q + corr / np.maximum(wsum, 1)[:, None]
    return Q, rot_between(nm, ng)

# ---- write the GLB ---------------------------------------------------------------------------
bin_ = bytearray(b)
def add_view(arr, target=34962):
    global bin_
    while len(bin_) % 4: bin_.append(0)
    off = len(bin_); data = arr.astype(np.float32).tobytes(); bin_ += data
    js['bufferViews'].append({'buffer': 0, 'byteOffset': off, 'byteLength': len(data), 'target': target})
    return len(js['bufferViews']) - 1
def add_acc(arr):
    bv = add_view(arr)
    js['accessors'].append({'bufferView': bv, 'componentType': 5126, 'count': len(arr), 'type': 'VEC3',
                            'min': arr.min(0).tolist(), 'max': arr.max(0).tolist()})
    return len(js['accessors']) - 1
def set_world(i, Mw):
    loc = (np.linalg.inv(W[parent[i]]) if i in parent else np.eye(4)) @ Mw
    n = N[i]; [n.pop(k, None) for k in ('translation', 'rotation', 'scale')]
    n['matrix'] = loc.T.ravel().tolist()

for u, roots in BIG.items():
    for r in roots: set_world(r, UT[u] @ W[r])
for i in sorted(small):
    Q, _ = Fmap(MV[i])
    Mrig = kabsch(MV[i], Q); set_world(i, Mrig @ W[i])

# flexible: new vertex data in the node's local frame (node matrix unchanged); meshes are cloned so
# shared meshes stay correct
clone = {}
for i in flex:
    mi = N[i]['mesh']; mesh = json.loads(json.dumps(js['meshes'][mi]))
    Wi = W[i]; Winv = np.linalg.inv(Wi)
    for p in mesh['primitives']:
        Vl = glb.acc(js, b, p['attributes']['POSITION']); Nl = glb.acc(js, b, p['attributes']['NORMAL'])
        Vw = (np.c_[Vl, np.ones(len(Vl))] @ Wi.T)[:, :3]
        Nw = Nl @ np.linalg.inv(Wi[:3, :3])                    # normal to world (inverse transpose)
        Qw, Rot = Fmap(Vw)
        Nw2 = np.einsum('nij,nj->ni', Rot, Nw)
        Vl2 = (np.c_[Qw, np.ones(len(Qw))] @ Winv.T)[:, :3]
        Nl2 = Nw2 @ Wi[:3, :3]; Nl2 /= np.maximum(np.linalg.norm(Nl2, axis=1, keepdims=True), 1e-12)
        p['attributes']['POSITION'] = add_acc(Vl2); p['attributes']['NORMAL'] = add_acc(Nl2)
    js['meshes'].append(mesh); N[i]['mesh'] = len(js['meshes']) - 1

# drop the buffer views nothing points at any more (the flexible meshes' old vertices)
used = sorted({a['bufferView'] for a in js['accessors'] if 'bufferView' in a} |
              {im['bufferView'] for im in js.get('images', []) if 'bufferView' in im})
remap, packed = {}, bytearray()
for k in used:
    v = js['bufferViews'][k]
    while len(packed) % 4: packed.append(0)
    o = v.get('byteOffset', 0); chunk = bin_[o:o + v['byteLength']]
    v['byteOffset'] = len(packed); packed += chunk; remap[k] = len(remap)
js['bufferViews'] = [js['bufferViews'][k] for k in used]
for a in js['accessors']:
    if 'bufferView' in a: a['bufferView'] = remap[a['bufferView']]
for im in js.get('images', []):
    if 'bufferView' in im: im['bufferView'] = remap[im['bufferView']]
used_meshes = sorted({n['mesh'] for n in N if 'mesh' in n})
mremap = {k: i for i, k in enumerate(used_meshes)}
js['meshes'] = [js['meshes'][k] for k in used_meshes]
for n in N:
    if 'mesh' in n: n['mesh'] = mremap[n['mesh']]
used_acc = sorted({v for m in js['meshes'] for p in m['primitives'] for v in list(p['attributes'].values()) + ([p['indices']] if 'indices' in p else [])})
aremap = {k: i for i, k in enumerate(used_acc)}
js['accessors'] = [js['accessors'][k] for k in used_acc]
for m in js['meshes']:
    for p in m['primitives']:
        p['attributes'] = {k: aremap[v] for k, v in p['attributes'].items()}
        if 'indices' in p: p['indices'] = aremap[p['indices']]
# accessors were dropped, so views referenced only by them are unused now; pack once more
used = sorted({a['bufferView'] for a in js['accessors']} | {im['bufferView'] for im in js.get('images', []) if 'bufferView' in im})
remap, bin_ = {}, bytearray()
for k in used:
    v = js['bufferViews'][k]
    while len(bin_) % 4: bin_.append(0)
    o = v['byteOffset']; chunk = packed[o:o + v['byteLength']]
    v['byteOffset'] = len(bin_); bin_ += chunk; remap[k] = len(remap)
js['bufferViews'] = [js['bufferViews'][k] for k in used]
for a in js['accessors']: a['bufferView'] = remap[a['bufferView']]
for im in js.get('images', []):
    if 'bufferView' in im: im['bufferView'] = remap[im['bufferView']]
js['buffers'][0]['byteLength'] = len(bin_)
js.setdefault('asset', {})['extras'] = {'about': 'Neuryo v7 headset fitted to the SyntheticEyes GNM head; GNM bust frame, millimetres.'}
J = json.dumps(js, separators=(',', ':')).encode()
while len(J) % 4: J += b' '
while len(bin_) % 4: bin_.append(0)
total = 12 + 8 + len(J) + 8 + len(bin_)
with open(OUT, 'wb') as f:
    f.write(struct.pack('<III', 0x46546C67, 2, total))
    f.write(struct.pack('<II', len(J), 0x4E4F534A)); f.write(J)
    f.write(struct.pack('<II', len(bin_), 0x004E4942)); f.write(bin_)
print('wrote', OUT, total, 'bytes')
