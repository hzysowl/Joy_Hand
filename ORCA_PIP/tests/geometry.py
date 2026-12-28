"""A small set of nominal assembly checks, no claim about strength or fitted friction."""
from pathlib import Path
import sys,itertools,json,hashlib
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'CAD'))
from build import *
def volume(a,b):return sum(s.Volume() for s in a.intersect(b).Solids())
def check_stl(f):
    mesh=np.fromfile(f,offset=84,dtype='3f4,(3,3)f4,u2')['f1'].astype(float)
    v,ids=np.unique(mesh.reshape(-1,3),axis=0,return_inverse=True)
    a=ids.reshape(-1,3)
    edges=np.column_stack([a.flatten(),np.roll(a,-1,axis=1).flatten()])
    codes=edges[:,0]*len(v)+edges[:,1]
    back=edges[:,1]*len(v)+edges[:,0]
    paired=bool(np.all(np.sort(codes)==np.sort(back)) and len(np.unique(codes))==len(codes) and np.all(codes!=back))
    vol=np.sum(np.cross(mesh[:,0],mesh[:,1])*mesh[:,2])/6
    report=dict(paired_edges=paired,triangles=len(mesh),bbox_mm=np.round(np.ptp(v,axis=0),3).tolist(),volume_mm3=round(float(vol),2))
    print(f.stem,report,flush=True)
    assert vol>0 and abs(v[:,2].min())<.01
    return report
def run():
    meshes={f.stem:check_stl(f) for f in sorted((ROOT/'STL').glob('*.stl'))}
    assembly=cq.importers.importStep(str(ROOT/'CAD/bench.step'))
    assert len(assembly.solids().vals())==5
    p,ip,s=platform(),distal(),bar()
    br=[bearing(y) for y in [-5.52,5.52]]
    fixed=[p,s,*br]
    ov=max(volume(a,b) for a,b in itertools.combinations(fixed,2))
    print('fixed overlaps mm3',ov,flush=True)
    angles={}
    for deg in [0,-5,5,-4,4,-3,3,-2,2,-1,1]:
        d=ip.rotate((0,0,0),(0,1,0),deg)
        angles[deg]=round(max(volume(d,a) for a in fixed),7)
        print(deg,angles[deg],flush=True)
    assert len(meshes)==4 and all(x['paired_edges'] for x in meshes.values())
    assert max([ov,*angles.values()])<.0001
    info=dict(STL=meshes,step_solids=5,fixed_max_overlap_mm3=ov,ip_max_overlap_mm3_by_deg=angles,
              scope='Nominal solid checks only. No wires, springs, fasteners, snap assembly or hardware tests.')
    (ROOT/'tests/geometry.json').write_text(json.dumps(info,indent=2)+'\n')
if __name__=='__main__':run()
