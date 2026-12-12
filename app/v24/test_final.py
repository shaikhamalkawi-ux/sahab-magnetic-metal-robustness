from pathlib import Path
import json, hashlib, re, tempfile, zipfile, subprocess
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[2]
p=root/'docs/decision-lab-final.html'
raw=p.read_bytes()
subprocess.run(['node','app/v24/build_final.cjs'],cwd=root,check=True)
assert raw==p.read_bytes()
assert not re.search(r'[\u0600-\u06ff]',raw.decode())
def payload(path): return json.loads(re.search(r'<script id="source-data" type="application/json">(.*?)</script>',path.read_text(),re.S).group(1))
old=payload(root/'docs/decision-lab.html'); new=payload(p)
assert new['data']==old['data'] and all(new['pages'][k]==v for k,v in old['pages'].items())
assert len(new['pages'])==6
viewer=json.loads(re.search(r'<script id="data" type="application/json">(.*?)</script>',new['pages']['s55.html'],re.S).group(1))
assert len(viewer['rows'])==531 and len(viewer['endpoints'])==708 and len(viewer['radii'])==8
errors=[]; requests=[]
with tempfile.TemporaryDirectory() as td,sync_playwright() as pw:
 b=pw.chromium.launch(headless=True,args=['--no-sandbox','--disable-dev-shm-usage'])
 c=b.new_context(offline=True,accept_downloads=True,viewport={'width':1180,'height':900}); page=c.new_page()
 page.on('pageerror',lambda e:errors.append(str(e))); page.on('request',lambda r:requests.append(r.url) if r.url.startswith(('http:','https:')) else None)
 page.goto(p.as_uri(),wait_until='load')
 page.locator('nav [data-view="s55"]').click(); f=page.frame_locator('iframe[data-tool="s55"]')
 f.locator('#newStatus').wait_for(); assert f.locator('#newStatus').inner_text()=='CERTIFIED'
 f.locator('#rho').select_option('2');f.locator('#eta').select_option('0')
 assert f.locator('#oldStatus').inner_text()=='UNRESOLVED' and f.locator('#newStatus').inner_text()=='CERTIFIED'
 for id in ['xlsx','exampleXlsx']:
  with page.expect_download() as d:f.locator('#'+id).click()
  dest=Path(td)/d.value.suggested_filename;d.value.save_as(dest)
  with zipfile.ZipFile(dest) as z:assert z.testzip() is None and 'xl/worksheets/sheet1.xml' in z.namelist()
 f.locator('#rho').select_option('13/10');f.locator('#eta').select_option('1');assert 'WITNESS' in f.locator('#newStatus').inner_text()
 f.locator('#scope').select_option('Cliffside');f.locator('#design').select_option('robust');f.locator('#rho').select_option('1');f.locator('#eta').select_option('0');assert 'WITNESS' in f.locator('#newStatus').inner_text()
 page.locator('nav [data-view="safeguards"]').click();assert '47/46' in page.locator('#capOut').inner_text()
 page.locator('#home').click()
 with page.expect_download() as d:page.locator('#offline').click()
 local=Path(td)/'final.html';d.value.save_as(local);page.goto(local.as_uri(),wait_until='load')
 page.locator('nav [data-view="s55"]').click();assert page.frame_locator('iframe[data-tool="s55"]').locator('#newStatus').inner_text()=='CERTIFIED'
 page.set_viewport_size({'width':390,'height':844});page.locator('#home').click();assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
 b.close()
assert not errors,errors
assert not requests,requests
print(json.dumps({'status':'PASS','archived_objectives':531,'archived_endpoints':708,'radius_rows':8,'legacy_modules_byte_identical':5,'S54_payload_unchanged':True,'offline_file_and_download_reopen':True,'excel_exports':2,'browser_errors':errors,'network_requests':requests,'sha256':hashlib.sha256(raw).hexdigest()},indent=2))
