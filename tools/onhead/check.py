import sys, os; sys.path.insert(0, os.path.dirname(__file__))
import heads, hs, glb, numpy as np, trimesh, json
from hs import nodemat
path=sys.argv[1]
js,b=glb.load(path); N=js['nodes']; parent={c:i for i,n in enumerate(N) for c in n.get('children',[])}
W={}
def world(i):
    if i not in W: W[i]=(world(parent[i]) if i in parent else np.eye(4))@nodemat(N[i])
    return W[i]
js0,b0,N0,par0,W0,part,MV0=hs.load()
skin=[g for g in heads.gnm() if g[0]=='skin'][0]; G=trimesh.Trimesh(skin[1],skin[2],process=False)
M=trimesh.Trimesh(*heads.mann()[0][0][1:],process=False)
def clr(mesh,P):
    cp,d,tri=trimesh.proximity.closest_point(mesh,P)
    bary=trimesh.triangles.points_to_barycentric(mesh.triangles[tri],cp)
    n=np.einsum('ij,ijk->ik',bary,mesh.vertex_normals[mesh.faces[tri]])
    return np.einsum('ij,ij->i',P-cp,n)
bad=[]
for i,n in enumerate(N):
    if 'mesh' not in n: continue
    V=np.vstack([glb.acc(js,b,p['attributes']['POSITION']) for p in js['meshes'][n['mesh']]['primitives']])
    Vw=(np.c_[V,np.ones(len(V))]@world(i).T)[:,:3]
    c1=clr(G,Vw); c0=clr(M,MV0[i])
    worst=(c0-c1).max(); pen=(c1<-0.5)&(c0>-0.5)
    if pen.sum()>0: bad.append((i,part(i),int(pen.sum()),len(V),round(float(c1.min()),2),round(float(c0.min()),2),round(float(worst),2)))
for x in sorted(bad,key=lambda t:t[4]): print('node %3d %-8s penetrating %4d/%5d  min on GNM %6.2f  min on mannequin %6.2f  worst loss %5.2f'%x)
print('meshes with new penetration:',len(bad))
