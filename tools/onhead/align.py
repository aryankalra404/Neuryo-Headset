import heads, numpy as np, trimesh, json, sys, os
F,h=heads.mann_field()
skin=[g for g in heads.gnm() if g[0]=='skin'][0]
G=trimesh.Trimesh(skin[1],skin[2],process=False)
eyeG=np.array([-0.127,304.24,97.56]); eyeM=np.array([0,0.4,53.91])
# sample mannequin skull points in the region the headset touches (skull, above brow / round the back)
az,el=np.meshgrid(np.arange(0,360,3.0),np.arange(-30,90,3.0))
az=az.ravel(); el=el.ravel()
front=((az<60)|(az>300))
keep=~(front&(el<22))            # skip the face below the forehead
keep&=~((el<-5)&~((az>120)&(az<240)))  # below ear level only at the back (nape)
az,el=az[keep],el[keep]
P=heads.dirs(az,el)*heads.field_lookup(F,az,el)[:,None]   # mannequin mm frame
def kabsch(A,B,scale=False):
    ca,cb=A.mean(0),B.mean(0); A0,B0=A-ca,B-cb
    U,S,Vt=np.linalg.svd(A0.T@B0); d=np.sign(np.linalg.det(Vt.T@U.T))
    D=np.diag([1,1,d]); Rm=Vt.T@D@U.T
    s=(S*np.diag(D)).sum()/(A0**2).sum() if scale else 1.0
    return Rm,s,cb-s*Rm@ca
Rm=np.eye(3); s=1.0; t=eyeG-eyeM
scale='scale' in sys.argv
for it in range(40):
    Q=(s*(Rm@P.T)).T+t
    cp,dist,tri=trimesh.proximity.closest_point(G,Q)
    Rm,s,t=kabsch(P,cp,scale)
Q=(s*(Rm@P.T)).T+t; cp,dist,tri=trimesh.proximity.closest_point(G,Q)
# signed: positive if GNM surface is outside the mannequin skull point
n=G.face_normals[tri]; sd=np.einsum('ij,ij->i',cp-Q,n)
print('scale',s,'t',t.round(2)); print('R',Rm.round(4)); 
ang=np.degrees(np.arccos((np.trace(Rm)-1)/2)); print('rot deg',ang)
print('residual mm: mean %.2f rms %.2f p95 %.2f max %.2f'%(sd.mean(),np.sqrt((sd**2).mean()),np.percentile(np.abs(sd),95),np.abs(sd).max()))
# residual by region
for name,m in [('front',(az<45)|(az>315)),('left',(az>45)&(az<135)),('back',(az>135)&(az<225)),('right',(az>225)&(az<315))]:
    for lo,hi in [(-30,10),(10,40),(40,70),(70,90)]:
        mm=m&(el>=lo)&(el<hi)
        if mm.any(): print(f'{name:6s} el {lo:3d}..{hi:3d}: mean {sd[mm].mean():6.2f} min {sd[mm].min():6.2f} max {sd[mm].max():6.2f}')
print('eye map', (s*Rm@eyeM)+t, 'vs', eyeG)
json.dump({'R':Rm.tolist(),'s':s,'t':t.tolist()},open(os.path.join(os.path.dirname(__file__),'align%s.json'%('_s' if scale else '')),'w'))
