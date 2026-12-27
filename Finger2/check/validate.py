"""Run after CAD/build.py. Requires CadQuery and NumPy. Tests sampled nominal geometry only."""
from pathlib import Path
import sys,json,struct,csv,collections,itertools
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'CAD'))
from build import *
out=ROOT/'check'
def grid_points():
    for a in [-5,0,5]:
        for b in [.5,2.5,4.5]: yield a,b
def intersect(c,d):
    return sum(w.Volume() for w in c.intersect(d).solids().vals())
def valid_geometry():
    report={}
    for f in sorted(STL.glob('*.stl')):
        buf=f.read_bytes();n=struct.unpack_from('<I',buf,80)[0]
        faces=np.frombuffer(buf,dtype=np.dtype([('normal','<f4',3),('v','<f4',(3,3)),('extra','<u2')]),offset=84)
        assert len(faces)==n
        edges=collections.Counter()
        for a,b,c in faces['v']:
            for x,y in [(a,b),(b,c),(c,a)]:
                edges[tuple(x),tuple(y)]+=1
        assert all(edges[q,p]==edges[p,q]==1 and p!=q for p,q in edges)
        v=faces['v'];vol=float(np.sum(np.cross(v[:,0],v[:,1])*v[:,2])/6)
        assert vol>0 and abs(np.min(v[:,:,2]))<.001
        report[f.stem]=dict(triangles=n,volume_mm3=round(vol,2),oriented_paired_edges=True)
    report['step_solids']=len(cq.importers.importStep(str(CAD/'assembly.step')).solids().vals())
    assert report['step_solids']==10
    with (out/'cad_check.csv').open('w',newline='') as file:
        w=csv.writer(file,lineterminator="\n");w.writerow(['a_deg','b_deg','pairs','max_interference_mm3','pairs_over_tol_0.0001mm3'])
        for a,b in grid_points():
            parts=transformed(a,b)
            bad=[];peak=0
            for i,j in itertools.combinations(range(10),2):
                r=intersect(parts[i],parts[j])
                peak=max(r,peak)
                if r>.0001:bad.append((i,j,round(r,5)))
            print(a,b,peak,bad,flush=True)
            w.writerow([a,b,45,round(peak,6),str(bad)])
            assert not bad
    return report

def outline():
    # Ordered sampling is unnecessary: measure minimum distance to all 2D edge segments.
    e=[]
    for obj in [bone,pad]:
        face=obj.faces('>Z').val()
        for edge in face.outerWire().Edges():
            n=1 if edge.geomType()=='LINE' else max(4,int(edge.Length()/.045))
            pts=np.array([(p.x,p.y) for p in edge.positions([i/n for i in range(n+1)])])
            e.extend(zip(pts[:-1],pts[1:]))
    starts,ends=map(np.array,zip(*e))
    return starts,ends-starts

def sweep():
    starts,vecs=outline()
    den=(vecs**2).sum(1)
    # Midpoint of play stroke: use actual tip arc center, y offset below it.
    cx,cy=qpoint((-1,-53),0,.5)
    string=(cx,cy-8-.36+.40)
    def gap(s,a,b):
        # The string center stays outside the finger material even when the radius overlaps it
        # in general, so also sign the clearance analytically near the distal tip circle.
        x,y=rot(s,-b)
        t=add(P,rot((x-P[0],y),-a))
        t=np.asarray(t)
        u=np.clip(((t-starts)*vecs).sum(1)/den,0,1)
        d=np.min(np.linalg.norm(t-starts-u[:,None]*vecs,axis=1))
        # For this specific motion, all possible intrusion is at the radius-8 tip.
        return (-d if np.linalg.norm(t-np.array([85,-53]))<8 and t[1]<-59 else d)-.36
    path=[(-5,.5),(5,.5),(5,4.5),(-5,4.5),(-5,.5)]
    lines=[]
    for j,stage in enumerate(['pluck','lift','return','lower']):
        for r in np.linspace(0.,1.,101):
            a,b=[x+(y-x)*r for x,y in zip(path[j],path[j+1])]
            p=qpoint((-1,-61),a,b)
            da,db=nominal_horns(a,b)
            lines.append([stage,r,a,b,*p,da,db,gap(string,a,b),gap((string[0]-11.5,string[1]),a,b)])
    with (out/'cycle.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator="\n"); w.writerow(['phase','fraction','A_deg','B_deg','tipX','tipY','servoA_deg_from_trim','servoB_deg_from_trim','string_gap_mm','adjacent_gap_mm'])
        for key,*v in lines:w.writerow([key]+[round(n,5) for n in v])
    stats={'string_xy_mm':string}
    for k in ['pluck','lift','return','lower']:
        batch=[l for l in lines if l[0]==k]
        stats[k]=[round(float(min(row[i] for row in batch)),3) for i in [-2,-1]]
    print(stats,flush=True)
    assert stats['pluck'][0]<0 and all(stats[k][0]>0 for k in ('lift','return','lower'))
    return stats
if __name__=='__main__':
    a=sweep();b=valid_geometry()
    (out/'validation.json').write_text(json.dumps(dict(motion_min_gap_mm=a,STL_and_STEP=b),indent=2))
