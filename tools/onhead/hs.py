import glb, numpy as np, os
R=os.path.abspath(os.path.join(os.path.dirname(__file__),'..','..'))
def nodemat(n):
    if 'matrix' in n: return np.array(n['matrix']).reshape(4,4).T
    M=np.eye(4)
    if 'scale' in n: M=np.diag(list(n['scale'])+[1])@M
    if 'rotation' in n:
        x,y,z,w=n['rotation']
        Rm=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
        S=M[:3,:3].copy(); M[:3,:3]=Rm@S
    if 'translation' in n: M[:3,3]=n['translation']
    return M
def load():
    js,b=glb.load(R+'/designs/v7/neuryo-v7.glb')
    N=js['nodes']; parent={}
    for i,n in enumerate(N):
        for c in n.get('children',[]): parent[c]=i
    W={}
    def world(i):
        if i in W: return W[i]
        M=nodemat(N[i]); 
        if i in parent: M=world(parent[i])@M
        W[i]=M; return M
    for i in range(len(N)): world(i)
    def part(i):
        while True:
            p=N[i].get('extras',{}).get('part')
            if p: return p
            if i not in parent: return None
            i=parent[i]
    meshverts={}
    for i,n in enumerate(N):
        if 'mesh' in n:
            Vs=[glb.acc(js,b,p['attributes']['POSITION']) for p in js['meshes'][n['mesh']]['primitives']]
            V=np.vstack(Vs); meshverts[i]=(np.c_[V,np.ones(len(V))]@W[i].T)[:,:3]
    return js,b,N,parent,W,part,meshverts
