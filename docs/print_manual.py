"""Render local manual without a web server. Requires Playwright and Chromium."""
from pathlib import Path
import base64, mimetypes, re, shutil
from playwright.sync_api import sync_playwright
here=Path(__file__).resolve().parent
def embed(m):
    p=here/m[1]
    return 'src="data:'+mimetypes.guess_type(p)[0]+';base64,'+base64.b64encode(p.read_bytes()).decode()+'"'
html=re.sub('src="(figures/[^"]+)"',embed,(here/'manual.html').read_text(encoding='utf-8'))
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=shutil.which('chromium'))
    page=browser.new_page()
    page.emulate_media(media='print')
    page.set_content(html)
    page.evaluate('document.fonts.ready')
    assert page.evaluate('Array.from(document.images).every(i=>i.naturalWidth>0)')
    gaps=page.evaluate('''Array.from(document.querySelectorAll('footer'), f =>
         Math.round(f.getBoundingClientRect().top - f.previousElementSibling.getBoundingClientRect().bottom))''')
    print('Vertical clearance above footers (px)',gaps)
    assert len(gaps)==8 and min(gaps)>=5
    page.pdf(path=here/'Joy_Hand_F2.pdf',print_background=True,prefer_css_page_size=True)
    browser.close()
