"""Export the bundled standalone viewer at 1280x720, 24 fps. Run from this folder."""
import sys,time,pathlib,base64,shutil
from playwright.sync_api import sync_playwright
dest=pathlib.Path(sys.argv[1]);dest.mkdir(exist_ok=True,parents=True)
first,last=[round(24*float(f)) for f in sys.argv[2:4]] if len(sys.argv)>2 else (0,960)
with sync_playwright() as pl:
    b=pl.chromium.launch(executable_path=shutil.which('chromium'),args=['--use-gl=angle','--use-angle=gl-egl','--ignore-gpu-blocklist','--disable-dev-shm-usage'])
    p=b.new_page()
    p.on('pageerror',lambda err:print(err,flush=True))
    p.evaluate("window.frameArgs='capture&width=1280'")
    p.set_content(pathlib.Path("Joy-Hand.html").read_text())
    start=time.time()
    prev=None
    for i in range(first,last):
        t=i/24
        # Identical frames on the static plateaus of the four quasi-static experiments.
        for a,z in ((5,5.1),(6.5,7),(9,9.7),(11,11.5),(13.5,16.1),(17.65,18),(18,18.25),(21.2,23),(23,23.4),(26.6,29)):
            if a<=t<z:t=a
        if t!=prev:data=p.evaluate('t=>window.pose(t)',t)
        prev=t
        (dest/f'{i:04d}.jpg').write_bytes(base64.b64decode(data))
        if i%24==23:print(i+1,round(time.time()-start,2),flush=True)
    b.close()
