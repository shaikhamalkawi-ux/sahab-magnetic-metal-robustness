"""Browser and workbook round-trip tests for Decision Lab 2.3."""
from pathlib import Path
import json, math, re, tempfile, zipfile, hashlib, subprocess
from xml.etree import ElementTree as ET
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[2]
APP=ROOT/'docs/decision-lab.html'
raw=APP.read_bytes()
subprocess.run(['node','app/v23/build_standalone.cjs'],cwd=ROOT,check=True)
assert APP.read_bytes()==raw, 'Standalone build not byte-reproducible'
s=raw.decode('utf-8')
assert not re.search(r'[\u0600-\u06ff]',s), 'Arabic text in new interface'
payload=json.loads(re.search(r'<script id="source-data" type="application/json">(.*?)</script>',s,re.S).group(1))
assert len(payload['pages'])==5
assert all(len(v)>0 for v in payload['data'].values())
assert len(payload['data']['joint'])==360
assert len(payload['data']['sampling'])==120
assert len(payload['data']['loso'])==96
assert len(payload['data']['necessity'])==48
checks=['Byte-reproducible build; 100% English; 5 inherited modules; all 624 S54 display rows']
errors=[]; requests=[]
def check_xlsx(path):
    with zipfile.ZipFile(path) as z:
        assert z.testzip() is None
        for name in ['[Content_Types].xml','xl/workbook.xml','xl/worksheets/sheet1.xml']:
            ET.fromstring(z.read(name))
    return path
with tempfile.TemporaryDirectory() as tmp,sync_playwright() as p:
    browser=p.chromium.launch(headless=True,args=['--no-sandbox','--disable-dev-shm-usage'])
    ctx=browser.new_context(offline=True,accept_downloads=True,viewport={'width':1180,'height':900})
    page=ctx.new_page()
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.on('request',lambda r:requests.append(r.url) if r.url.startswith(('http://','https://')) else None)
    page.goto(APP.as_uri(),wait_until='load')
    assert page.get_by_role('heading',name='Soil-metal assay decision lab').is_visible()
    assert page.locator('#homeview').is_visible()
    def view(name):
        page.locator('nav [data-view="'+name+'"]').click()
    def save_download(locator,name):
        with page.expect_download() as d:locator.click()
        path=Path(tmp)/name
        d.value.save_as(path)
        return path
    def get_frame(name):
        f=page.frame_locator('iframe[data-tool="'+name+'"]')
        f.locator('h1').wait_for()
        return f
    def wait_text(loc,text):loc.get_by_text(text,exact=False).wait_for(timeout=15000)
    view('safeguards')
    assert '47/46' in page.locator('#capOut').inner_text()
    assert '[-2, 3]' in page.locator('#orderOut').inner_text()
    assert '[-0.200, 0.100]' in page.locator('#witnessOut').inner_text()
    for btn,input_id,name,out,expected in [
        ('capExcel','capFile','geometry.xlsx','capOut','47/46'),
        ('orderExcel','orderFile','order.xlsx','orderOut','[-2, 3]'),
        ('witnessExcel','witnessFile','witness.xlsx','witnessOut','[-0.200, 0.100]')]:
        x=check_xlsx(save_download(page.locator('#'+btn),name))
        page.locator('#'+input_id).set_input_files(x)
        page.wait_for_function("(a)=>document.getElementById(a[0]).textContent.includes(a[1])",arg=[out,expected])
    page.locator('#n1').fill('1');page.locator('#capRun').click();assert 'HOLD' in page.locator('#capOut').inner_text()
    page.locator('#capDemo').click();assert '47/46' in page.locator('#capOut').inner_text()
    checks.append('Exact geometry, first-hit and common-separator examples; actual XLSX downloads/imports; invalid geometry rejected')
    view('evidence')
    assert 'Outer correlation enclosure' in page.locator('#eResult').inner_text()
    page.locator('#eTable').select_option('sampling');assert '0.983094' in page.locator('#eResult').inner_text() and '0.989226' in page.locator('#eResult').inner_text()
    check_xlsx(save_download(page.locator('#eDownload'),'scenario.xlsx'))
    page.locator('#eTable').select_option('loso');assert 'Certified gain: 0' in page.locator('#eResult').inner_text()
    page.locator('#eTable').select_option('necessity');assert 'necessity bracket' in page.locator('#eResult').inner_text()
    checks.append('All four S54 scenario views; primary pooled and held-site evidence; downloadable scenario XLSX')
    view('mean');f=get_frame('mean')
    assert f.locator('#excel-downloads a').count()==4
    names=['Sahab_Training_Roster_48_SYNTHETIC.xlsx','Sahab_Blank_Roster.xlsx','Sahab_Training_Lab_Results_24_SYNTHETIC.xlsx','Sahab_Training_Fixed_Plan_SYNTHETIC.json']
    files=[save_download(f.locator('#excel-downloads a[data-file="'+n+'"]'),n) for n in names]
    for x in files[:3]:check_xlsx(x)
    for n,x in zip(names,files):assert x.read_bytes()==(ROOT/'docs/templates'/n).read_bytes()
    f.locator('#upload').set_input_files(files[0])
    f.locator('#planOut').get_by_text('Imported',exact=False).wait_for(timeout=15000)
    f.locator('#restore').set_input_files(files[3])
    f.locator('#restoreOut').get_by_text('Plan restored',exact=False).wait_for(timeout=15000)
    f.locator('#chemUpload').set_input_files(files[2])
    f.locator('#reportOut').get_by_text('Imported',exact=False).wait_for(timeout=15000)
    f.locator('#compute').click()
    fr=next(z for z in page.frames if z.locator('#reportOut').count())
    assert math.isclose(fr.evaluate('report.mean'),11.596666666666666,abs_tol=1e-12)
    assert math.isclose(fr.evaluate('report.sampling_se'),0.27031472085178554,abs_tol=1e-12)
    check_xlsx(save_download(f.locator('#chem + .excel-actions button').first,'current_results.xlsx'))
    checks.append('Four exact inherited practice downloads; restored fixed 48/24 plan; imported chemistry reproduces frozen mean and SE')
    view('target');f=get_frame('target')
    f.locator('#output').wait_for()
    example=check_xlsx(save_download(f.locator('#data + .excel-actions button').first,'target.xlsx'))
    f.locator('#data + .excel-actions input[type=file]').set_input_files(example)
    f.locator('#data + .excel-actions + small').get_by_text('Imported',exact=False).wait_for(timeout=15000)
    f.locator('#run').click();assert f.locator('#output').is_visible()
    checks.append('Target-family Excel example downloads, imports and analyzes')
    view('joint');f=get_frame('joint')
    f.locator('#demoPanel').click()
    x=check_xlsx(save_download(f.locator('#roster + .excel-actions button').first,'joint.xlsx'))
    f.locator('#roster + .excel-actions input[type=file]').set_input_files(x)
    f.locator('#roster + .excel-actions + small').get_by_text('Imported',exact=False).wait_for(timeout=15000)
    f.locator('#preview').click();assert f.locator('#freeze').is_enabled()
    f.locator('#freeze').click();f.locator('#assays').wait_for()
    check_xlsx(save_download(f.locator('#assays + .excel-actions button').first,'assay_results_template.xlsx'))
    f.locator('#fillDemo').click();f.locator('#analyze').click();assert f.locator('#saveReport').is_enabled()
    checks.append('Joint-assay training roster XLSX import; fixed draw; returned-ID Excel template; synthetic report')
    view('extract');f=get_frame('extract')
    f.locator('#demoAll').click();assert f.locator('#report').is_enabled()
    check_xlsx(save_download(f.locator('#frame + .excel-actions button').first,'prepared_extract.xlsx'))
    checks.append('Prepared-extract complete example and actual Excel download')
    view('audit');f=get_frame('audit');f.locator('#go').click();assert f.locator('#exportCSV').is_enabled()
    checks.append('Fixed-audit inherited calculator')
    view('mean');f=get_frame('mean');assert f.locator('#saveReport').is_enabled()
    checks.append('Navigation preserves existing frozen plan and results')
    page.locator('#home').click()
    copy=save_download(page.locator('#offline'),'Sahab_Decision_Lab_2_3.html')
    page.goto(copy.as_uri(),wait_until='load');assert page.locator('#homeview').is_visible()
    view('safeguards');assert '47/46' in page.locator('#capOut').inner_text()
    page.set_viewport_size({'width':390,'height':844});page.locator('#home').click()
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+1')
    checks.append('Downloaded HTML reopens directly offline; mobile home fits viewport')
    assert not errors,errors
    assert not requests,requests
    browser.close()
print(json.dumps(dict(status='PASS',checks=checks,pass_count=len(checks),browser_errors=errors,network_requests=requests,sha256=hashlib.sha256(raw).hexdigest(),scope='Offline Chromium automation, not human or field validation'),indent=2))
