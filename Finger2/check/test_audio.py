"""Optional integration test. Temporary synthetic WAV is never kept as a device profile."""
import sys, wave, shutil, tempfile
from pathlib import Path
import numpy as np
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'skill'))
from learn import ORDER, learn
def generate(path):
    rate=16000
    a=np.zeros(rate*62,dtype=float)
    t=np.arange(rate)/rate
    for i,k in enumerate(ORDER):
        start=(1+2*i)*rate
        a[start:start+rate]=dict(zip('轻中重',[.08,.23,.52]))[k]*np.sin(2*np.pi*330*t)*np.exp(-6*t)
    with wave.open(str(path),'wb') as stream:
        stream.setparams((1,2,rate,0,'NONE','not compressed'))
        stream.writeframes((a*32767).astype('<i2').tobytes())
def check(tmp):
    wav=tmp/'test.wav'
    results=tmp/'results.csv'
    generate(wav)
    with sync_playwright() as pw:
        b=pw.chromium.launch(executable_path=shutil.which('chromium'))
        page=b.new_page()
        page.set_content((root.parent/'legacy/single-axis/start.html').read_text(encoding='utf-8'))
        page.locator('#file').set_input_files(wav)
        page.wait_for_function("document.querySelectorAll('select[data-i]').length===30", timeout=10000)
        assert page.locator('select[data-i]').count()==30
        page.locator('select[data-i]').evaluate_all("""els => { for(const s of els){
            s.value='干净'; s.dispatchEvent(new Event('change')) }}""")
        with page.expect_download() as dl:
            page.locator('#export').click()
        dl.value.save_as(results)
        b.close()
    cal=dict(device='temporary-test',setup='synthetic',verified=True,A=[1470,1500,1530],B=[1470,1500,1530])
    levels=learn(results,cal)['levels']
    assert [levels[k]['sweep_ms'] for k in 'pmf']==[240,180,120]
    print('PASS: synthetic WAV → 30 labeled trials → CSV → temporary profile',levels)
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as d: check(Path(d))
