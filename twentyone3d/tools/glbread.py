import json,struct,numpy as np
def load(f):
  b=open(f,'rb').read();l=struct.unpack('<I',b[12:16])[0];j=json.loads(b[20:20+l]);bin0=20+l+8
  def acc(i):
    a=j['accessors'][i];bv=j['bufferViews'][a['bufferView']];n={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']];dt={5126:np.float32,5125:np.uint32,5123:np.uint16}[a['componentType']]
    off=bin0+bv.get('byteOffset',0)+a.get('byteOffset',0);return np.frombuffer(b,dt,a['count']*n,off).reshape(-1,n) if n>1 else np.frombuffer(b,dt,a['count'],off)
  return j,acc
def nodemats(j):
  # world matrices for mesh nodes
  import numpy as np
  M={}
  def local(n):
    if 'matrix' in n: return np.array(n['matrix']).reshape(4,4).T
    T=np.eye(4);R=np.eye(4);S=np.eye(4)
    if 'translation' in n:T[:3,3]=n['translation']
    if 'rotation' in n:
      x,y,z,w=n['rotation'];R[:3,:3]=[[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]]
    if 'scale' in n:S=np.diag(list(n['scale'])+[1])
    return T@R@S
  def walk(i,P):
    W=P@local(j['nodes'][i]);M[i]=W
    for c in j['nodes'][i].get('children',[]):walk(c,W)
  for r in j['scenes'][0]['nodes']:walk(r,np.eye(4))
  return M
