import json, struct, numpy as np
CT={5120:np.int8,5121:np.uint8,5122:np.int16,5123:np.uint16,5125:np.uint32,5126:np.float32}
NC={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
def load(path):
    b=open(path,'rb').read()
    l=struct.unpack('<I',b[12:16])[0]
    js=json.loads(b[20:20+l]); off=20+l
    bl=struct.unpack('<I',b[off:off+4])[0]; bin_=b[off+8:off+8+bl]
    return js,bin_
def acc(js,bin_,i):
    a=js['accessors'][i]; bv=js['bufferViews'][a['bufferView']]
    n=NC[a['type']]; dt=CT[a['componentType']]
    o=bv.get('byteOffset',0)+a.get('byteOffset',0)
    stride=bv.get('byteStride',0); itemsize=np.dtype(dt).itemsize*n
    if stride and stride!=itemsize:
        raw=np.frombuffer(bin_,dtype=np.uint8,count=stride*(a['count']-1)+itemsize,offset=o)
        out=np.lib.stride_tricks.as_strided(raw,(a['count'],itemsize),(stride,1)).copy().view(dt).reshape(a['count'],n)
    else:
        out=np.frombuffer(bin_,dtype=dt,count=a['count']*n,offset=o).reshape(a['count'],n)
    return out.astype(np.float64) if dt==np.float32 else out
