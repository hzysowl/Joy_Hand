"""Exact 1:1 top-view hole centres. The drive shapes and cable path are guides."""
import csv, math
from pathlib import Path
root=Path(__file__).resolve().parents[1]
s=['''<svg xmlns="http://www.w3.org/2000/svg" width="340mm" height="160mm" viewBox="0 0 340 160">
<rect width="340" height="160" fill="white" stroke="#27495a" stroke-width=".5"/>
<g font-family="Noto Sans CJK SC, Microsoft YaHei, sans-serif" font-size="3.5" fill="#173e4b">''']
def label(x,y,t,fs=3.5):
    s.append(f'<text x="{x}" y="{y}" font-size="{fs}">{t}</text>')
def box(x,y,w,h,c='#e7f2f0'):
    s.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="1.3" fill="{c}" stroke="#83aaa8" stroke-width=".25"/>')
def ring(x,y,r,c='#d0e1e8'):
    s.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}" stroke="#40657b" stroke-width=".25"/>')
label(6,9,'JOY HAND   /   0.2',5);label(6,16,'顶视    340 × 160 mm')
label(6,22,'仅钻十字孔   20 × Ø4.6')
label(141,10,'16   称重梁座         17   浮动叉         19   角度计桥        20   限位柱')
label(141,17,'红 A 在 +V 侧  /  由上向下看  /  两线中心 W = 40 mm')
box(19,32,47,96);box(225,46,30,68);box(256,34,28,92)
ring(270,80,8.1,'white')
box(281,58.5,7.5,43,'#f9e3be')
box(288.5,75,22,10,'#f9e3be')
label(263,81.5,'PIP / 0');label(297,70,'+U  →')
label(289,37,'19   AS5600');label(294,54,'20')
label(27,81.3,'10   双舵机座');label(93,81.3,'15    固定轮   /   17    测力轮   /   固定轮')
label(205,81.3,'01   近节座')
for sign,c in [(1,'#d84624'),(-1,'#1564b2')]:
    def y(v):return 80-sign*v
    box(62,y(76 if sign==1 else 53),28,23)
    box(72.5,y(52 if sign==1 else 46),47,6,'#cbd8df')
    box(110,y(46 if sign==1 else 17),12,29,'#f9e3be')
    label(77,y(62),'16');label(93,y(39),'TAL221');label(113,y(38),'17')
    box(35,y(32.5 if sign==1 else 19.5),24.2,13,'#bacfd1')
    ring(48,y(26),10.2,'white')
    label(45,y(26)+1.4,'A' if sign==1 else 'B',4)
    ring(286.5,y(27.72),5,'#f9e3be')
    for x in [92,116,140]:
        ring(x,y(23.8),6.5)
    t=math.asin(11.6/24)
    dx,dy=5.8*math.sin(t),5.8*math.cos(t)
    a,b=(0,1) if sign==1 else (1,0)
    path=f'M48,{y(34)} a8,8 0 0,{a} 0,{sign*16} H92 A5.8,5.8 0 0,{a} {92+dx},{y(23.8-dy)} L{116-dx},{y(23.8+dy)} A5.8,5.8 0 0,{b} {116+dx},{y(23.8+dy)} L{140-dx},{y(23.8-dy)} A5.8,5.8 0 0,{a} 140,{y(18)} H154 l5,-3 H206 l5,3 H289 M154,{y(18)} l5,3 H206 l5,-3'
    s.append(f'<path d="{path}" fill="none" stroke="{c}" stroke-width=".82"/>')
    label(160,y(28),'主簧  +  4 mm 延迟副簧')
    label(6,y(26)+1,'顺时针' if sign==1 else '逆时针')
for row in csv.DictReader((root/'CAD/drill.csv').open()):
    x=float(row['from_left_mm']);yy=160-float(row['from_bottom_mm'])
    ring(x,yy,2.3,'white')
    s.append(f'<path d="M{x-3.4},{yy}h6.8 M{x},{yy-3.4}v6.8" stroke="#07131a" stroke-width=".18"/>')
s.append('<path d="M7,150v4m0,-2h50m0,-2v4" stroke-width=".3" stroke="#173e4b"/>')
label(6,145,'校验 50 mm   /   100%')
label(121,143,'孔位起算点在左下角   /   轴心距左 270、距下 80   /   收线方向按实测复核')
label(121,151,'ORCA Hand by ORCA Dexterity, Inc. — CC BY 4.0    ·    Joy Hand 改制示意',3)
s.append('</g></svg>')
(root/'docs/layout.svg').write_text('\n'.join(s)+'\n')
