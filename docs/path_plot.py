"""Trace the same material point as cycle.csv. Only the tip outline check gives clearance."""
import csv
from pathlib import Path
here=Path(__file__).resolve().parent
with (here.parent/'Finger2/check/cycle.csv').open() as stream:
    rows=list(csv.DictReader(stream))
def xy(rx, ry): return (58+(float(rx)-79)*40, 295-(float(ry)+61)*32)
def pts(p):return ','.join('%.2f'%v for v in p)
def loc(row):return xy(row['tipX'],row['tipY'])
def save():
    out=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 356" width="760" height="356"><title>指尖参考点的四段轨迹，单位毫米</title><rect width="760" height="356" fill="#f0f5f6" rx="14"/><g font-family="Noto Sans CJK SC, Microsoft Yahei, sans-serif" font-size="14" fill="#335163">']
    for i in range(80,96,2):
        x=xy(i,0)[0]
        out.append(f'<path d="M{x} 25V298" stroke="#d5e4e5"/><text x="{x-9}" y="319">{i}</text>')
    for i in range(-60,-51,2):
        y=xy(0,i)[1]
        out.append(f'<path d="M63 {y}H730" stroke="#d5e4e5"/><text x="25" y="{y+6}">{i}</text>')
    out.append('<text x="628" y="338">X　横向 / mm</text><text x="24" y="21">Y　高度 / mm</text>')
    for phase, color, label, (lx,ly) in zip(['pluck','lift','return','lower'],['#ce4d31','#a36c09','#227d6f','#4d6394'],['1　拨弦','2　抬离','3　高位回程','4　下落'],[(280,248),(630,155),(390,46),(99,150)]):
        path=[loc(r) for r in rows if r['phase']==phase]
        x,y=path[0]
        out.append(f'<polyline fill="none" stroke="{color}" stroke-width="4" points="'+' '.join(map(pts,path))+'"/>')
        out.append(f'<circle fill="{color}" cx="{x}" cy="{y}" r="6"/><text x="{lx}" y="{ly}" font-size="17" fill="{color}" font-weight="bold">{label}</text>')
        x,y=path[52]
        dx,dy=[v-w for v,w in zip(path[52],path[51])]
        length=(dx*dx+dy*dy)**.5
        dx*=8/length;dy*=8/length
        out.append('<polygon fill="'+color+'" points="'+' '.join([pts((x+2*dx,y+2*dy)),pts((x-dx-dy,y-dy+dx)),pts((x-dx+dy,y-dy-dx))])+'"/>')
    x,y=xy(85.459,-60.216)
    out.append(f'<ellipse cx="{x}" cy="{y}" rx="14.4" ry="11.52" fill="#152f41" fill-opacity=".8"/><text x="337" y="288">一弦截面</text><text x="288" y="173">追踪同一个指尖材料点</text></g></svg>')
    (here/'figures/trajectory.svg').write_text(''.join(out))
if __name__=='__main__':save()
