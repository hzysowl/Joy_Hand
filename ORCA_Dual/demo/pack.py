"""Offline CAD preview. Source: ORCA Hand by ORCA Dexterity, Inc. — CC BY 4.0.
Run CAD/export_view.py first. Simplified graphics for illustration only.
"""
import base64,io,json,sys
from pathlib import Path
import numpy as np, trimesh as tm
from PIL import Image, ImageDraw
from embreex import rtcore_scene
from embreex.mesh_construction import TriangleMesh
path=Path(__file__).resolve().parent
rng=np.random.default_rng(305)
s=rtcore_scene.EmbreeScene()
def b64(data):return base64.b64encode(data).decode()
parts=[]
for name,v,f,c in json.load(open(path.parent/'CAD/view.json')):
    m=tm.Trimesh(v,f,process=True)
    m.remove_unreferenced_vertices()
    if len(m.faces)>100:m=m.simplify_quadric_decimation(face_count=max(80,int(len(m.faces)*(.49 if name[:2] in ['01','02'] else .30))),aggression=4)
    m=tm.graph.smooth_shade(m,angle=.55,facet_minarea=None)
    parts.append((name,m,c))
m=tm.util.concatenate([p[1] for p in parts])
meshref=TriangleMesh(s,m.vertices.astype('f'),m.faces.astype('i'))
def distance(P,D,limit):
    return s.run(np.array(P,dtype='f'),np.array(D,dtype='f'),dists=np.full(len(P),limit,'f'),output=1)['tfar']
out=[]
for name,m,c in parts:
    v=m.vertices;n=m.vertex_normals
    ao=np.zeros(len(n))
    for i in range(40):
        d=rng.normal(size=n.shape);d/=np.linalg.norm(d,axis=1)[:,None];d+=n
        d/=np.linalg.norm(d,axis=1)[:,None]+1e-8
        dist=distance(v+n*.12,d,24.)
        ao+=np.maximum(1-dist/24,0)**2/40
    if name=='REF_board':ao*=0
    out.append([name,c,b64(v.astype('<f4').tobytes()),b64(np.clip(n*127,-127,127).astype('i1').tobytes()),
                b64(m.faces.astype('<u2').tobytes()),b64(np.rint(255*(1-.8*ao)).astype('u1').tobytes())])
    assert len(v)<65536
w,h=1020,480
y,x=np.mgrid[:h,:w]
pos=np.column_stack([x.ravel()/3-270,80-y.ravel()/3,np.full(w*h,.16)])
shadow=np.zeros(w*h)
for i in range(22):
    d=rng.normal(size=pos.shape)*.17+[-.25,-.33,1.]
    shadow+=(distance(pos,d,115)<115)*.46/22
    d=rng.normal(size=pos.shape);d[:,2]=np.abs(d[:,2])
    shadow+=np.maximum(1-distance(pos,d,45)/45,0)*.65/22
rgb=np.full((h,w,3),232,dtype=np.float32)
rgb[::30]+=10;rgb[:,::30]+=10
img=Image.fromarray(np.clip(rgb*np.maximum(.22,(1-shadow)).reshape(h,w,1),0,255).astype('uint8'))
buf=io.BytesIO();img.save(buf,format='JPEG',quality=92)
(path/'cache.json').write_text(json.dumps(dict(parts=out,plate=b64(buf.getvalue())),separators=(',',':')))
print('parts',len(out),'MB',(path/'cache.json').stat().st_size/1e6)
