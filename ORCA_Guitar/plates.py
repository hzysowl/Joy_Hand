"""Inspect the pinned upstream Bambu project. Counts are on-plate copies, not a shopping list."""
import csv
import hashlib
from xml.etree import ElementTree as E
from zipfile import ZipFile
from pathlib import Path
from collections import Counter
p=Path('Prints-1100.3mf')
assert hashlib.sha256(p.read_bytes()).hexdigest()=='83284e9c66e30ed74a68a4d7d232b1c983d8aead7114a7acf08609c2a30753f8', '3MF changed. Recheck guidance before exporting.'
with ZipFile(p) as archive:
    root=E.fromstring(archive.read('Metadata/model_settings.config'))
def meta(node):return {e.get('key'):e.get('value') for e in node.findall('metadata')}
names={o.get('id'):meta(o).get('name') for o in root.findall('object')}
tips={
    1:'飞特路线跳过本盘',
    2:'飞特前臂与腕部 先验舵机壳体与安装耳',
    3:'共用小件 含备件 按四孔版本核对',
    4:'TPU快速试装方案 可换对应浇注皮肤',
    5:'右手选右侧 TPU掌皮需实物试配',
    6:'保留右侧掌件',
    7:'检查R与共用件 跳过左手专件',
    8:'对照实际主板与连接器确认外罩',
    9:'外观件 最后处理',
    10:'厂方不推荐FDM 核对机械接口并询价加工',
}
with open('plates.csv','w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['盘号','原版盘名','零件名','盘内实例数（不等于实装数量）','右手飞特版建议'])
    for plate in root.findall('plate'):
        idx=int(meta(plate)['plater_id'])
        parts=Counter(names[meta(x)['object_id']] for x in plate.findall('model_instance'))
        for name,n in parts.items():w.writerow([idx,meta(plate)['plater_name'],name,n,tips[idx]])
