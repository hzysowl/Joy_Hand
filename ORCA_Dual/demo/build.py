"""Bake the standalone offline HTML. Requires cache.json created by pack.py."""
from pathlib import Path
from urllib.request import urlopen
from hashlib import sha256
root=Path(__file__).resolve().parent
vendor=root/'vendor/three.min.js'
if not vendor.exists():
    vendor.parent.mkdir(exist_ok=True)
    vendor.write_bytes(urlopen('https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.min.js',timeout=30).read())
assert sha256(vendor.read_bytes()).hexdigest()=='170c6789f43217c96b3170f4b42fafe135de7f7cd48497a4218f9757ee1d49fa'
html=(root/'page.html').read_text()
for tag,file in [('THREE_LICENSE','THREE-LICENSE.txt'),('THREE_JS',vendor),('PARTS','cache.json'),('SCORE','score.js'),('STAGE','model.js'),('STORY','film.js')]:
    html=html.replace('@@'+tag+'@@',(root/file).read_text())
(root/'Joy-Hand.html').write_text(html)
