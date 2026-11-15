import sys, os, json, numpy as np, trimesh
sys.path.insert(0, os.path.dirname(__file__)); import glb
R=os.path.abspath(os.path.join(os.path.dirname(__file__),'..','..'))   # repo root
def gnm():
    js,b=glb.load(R+'/designs/v7/onhead/assets/head.glb')
    m=js['meshes'][0]
    out=[]
    for p in m['primitives']:
        mat=js['materials'][p['material']]['name']
        V=glb.acc(js,b,p['attributes']['POSITION'])*1000; F=glb.acc(js,b,p['indices']).reshape(-1,3)
        out.append((mat,V,F))
    return out
def mann():
    js,b=glb.load(R+'/designs/shared/head/head.glb')
    out=[]
    for i,m in enumerate(js['meshes']):
        for p in m['primitives']:
            V=glb.acc(js,b,p['attributes']['POSITION']); F=glb.acc(js,b,p['indices']).reshape(-1,3)
            out.append((m.get('name',str(i)),V,F))
    return out, js

import base64
def mann_field():
    h=json.load(open(R+'/designs/shared/head/head.json'))
    f=h['field']; r=np.frombuffer(base64.b64decode(f['u16_base64']),dtype='<u2').astype(float)*f['scale']
    return r.reshape(f['nel'],f['naz']), h   # [el+90, az]
def dirs(az,el):
    az=np.radians(az); el=np.radians(el)
    return np.stack([np.cos(el)*np.sin(az), np.sin(el), np.cos(el)*np.cos(az)],-1)
def field_lookup(F, az, el):
    # bilinear on 1-degree grid, az wraps 0..360, el -90..90
    az=np.mod(az,360.0); e=np.clip(el+90,0,180)
    i0=np.floor(az).astype(int); j0=np.clip(np.floor(e).astype(int),0,179)
    fa=az-i0; fe=e-j0; i1=(i0+1)%360; i0=i0%360
    return (F[j0,i0]*(1-fa)*(1-fe)+F[j0,i1]*fa*(1-fe)+F[j0+1,i0]*(1-fa)*fe+F[j0+1,i1]*fa*fe)
def to_azel(p):
    r=np.linalg.norm(p,axis=-1); el=np.degrees(np.arcsin(np.clip(p[...,1]/np.maximum(r,1e-9),-1,1)))
    az=np.mod(np.degrees(np.arctan2(p[...,0],p[...,2])),360); return az,el,r
