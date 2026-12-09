from pathlib import Path
import csv, io, json, math, hashlib, tempfile, zipfile, xml.etree.ElementTree as ET
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[2]; DOC=ROOT/'docs'; EX=ROOT/'app/v21/examples'; TMP=DOC/'templates'
roster='Sahab_Training_Roster_48_SYNTHETIC.xlsx'; blank='Sahab_Blank_Roster.xlsx'; chem='Sahab_Training_Lab_Results_24_SYNTHETIC.xlsx'; plan='Sahab_Training_Fixed_Plan_SYNTHETIC.json'
checks=[]; errors=[]
ref=json.loads((EX/'training_report.json').read_text()); reference_plan=json.loads((EX/'training_plan.json').read_text()); assert json.loads((TMP/plan).read_text())==reference_plan
assert len(reference_plan['config']['roster'])==48 and len(reference_plan['draws'][0])==24
assert set(reference_plan['draws'][0])==set(r['id'] for r in csv.DictReader((EX/'training_returned_chemistry.csv').open()))
checks.append('training roster and exact selected IDs agree with frozen plan')
def alter(source, edit):
    out=io.BytesIO()
    ns='http://schemas.openxmlformats.org/spreadsheetml/2006/main'; tag=lambda k:'{'+ns+'}'+k
    with zipfile.ZipFile(source) as z,zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as w:
        for f in z.infolist():
            a=z.read(f.filename)
            if f.filename=='xl/worksheets/sheet1.xml':
                root=ET.fromstring(a);edit(root,tag);a=ET.tostring(root,encoding='utf-8')
            w.writestr(f,a)
    return out.getvalue()
with tempfile.TemporaryDirectory() as t, sync_playwright() as pw:
    br=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox','--disable-dev-shm-usage'])
    ctx=br.new_context(accept_downloads=True,offline=True,viewport={'width':1150,'height':900})
    p=ctx.new_page();p.on('pageerror',lambda e:errors.append(str(e)))
    def load(page):
        global p
        p.close();p=ctx.new_page();p.on('pageerror',lambda e:errors.append(str(e)));p.set_content((DOC/page).read_text(),wait_until='load')
    saved={}
    for page in ['start.html','start-en.html','mean-estimator.html']:
        load(page);assert p.locator('#excel-downloads a').count()==4
        for n in [roster,blank,chem,plan]:
            with p.expect_download() as d:p.locator(f'#excel-downloads a[data-file="{n}"]').click()
            dest=Path(t)/n;d.value.save_as(dest);assert dest.read_bytes()==(TMP/n).read_bytes();saved[n]=dest
        checks.append(page+' four real downloads, byte-identical')
    load('mean-estimator.html');p.locator('#upload').set_input_files(saved[roster]);p.wait_for_function("document.querySelector('#planOut').textContent.includes('Imported')")
    r=list(csv.reader(io.StringIO(p.locator('#roster').input_value()))); a=list(csv.reader((EX/'training_roster.csv').open()));assert r[0]==a[0] and [(x,float(y)) for x,y in r[1:]]==[(x,float(y)) for x,y in a[1:]];checks.append('downloaded roster imports through UI, exact 48 rows')
    p.locator('#upload').set_input_files(saved[blank]);p.wait_for_function("document.querySelector('#planOut').textContent.includes('HOLD')");assert p.locator('#roster').input_value()=='' and p.locator('#freeze').is_disabled();checks.append('header-only blank template is not accepted as completed data')
    p.locator('#restore').set_input_files(saved[plan]);p.wait_for_function("document.querySelector('#restoreOut').textContent.includes('Plan restored')");assert p.evaluate('plan')==reference_plan;checks.append('downloaded frozen plan restores without redraw')
    def upload_chem(file):
        p.locator('#chemUpload').set_input_files(file);p.wait_for_function("document.querySelector('#reportOut').textContent.includes('Imported') || document.querySelector('#reportOut').textContent.includes('HOLD')")
    upload_chem(saved[chem]);p.locator('#compute').click();r=p.evaluate('report');assert r['training'] and r['plan']==ref['plan'] and math.isclose(r['mean'],ref['mean'],rel_tol=0,abs_tol=1e-12) and math.isclose(r['sampling_se'],ref['sampling_se'],rel_tol=0,abs_tol=1e-12);checks.append('downloaded chemistry imports, exact mean and SE')
    for name,fn in [('missing result',lambda root,tag:root.find(tag('sheetData')).remove(root.find(tag('sheetData'))[-1])),('substituted ID',lambda root,tag:setattr(root.find('.//'+tag('c')+'[@r="A2"]/'+tag('is')+'/'+tag('t')),'text','OTHER01')),('numeric styled',lambda root,tag:root.find('.//'+tag('c')+'[@r="B2"]').set('s','1'))]:
        f={'name':'bad.xlsx','mimeType':'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet','buffer':alter(saved[chem],fn)};upload_chem(f)
        if 'Imported' in p.locator('#reportOut').inner_text():p.locator('#compute').click()
        assert p.locator('#saveReport').is_disabled() and p.evaluate('report===null');checks.append('reject '+name+' and clear stale result')
        upload_chem(saved[chem]);p.locator('#compute').click();assert math.isclose(p.evaluate('report.mean'),ref['mean'],abs_tol=1e-12)
    checks.append('valid file restores same report after each invalid input')
    load('mean-estimator.html');p.locator('#replaySaved').click();r2=p.evaluate('report');assert r2['plan']==ref['plan'] and r2['mean']==r['mean'] and r2['sampling_se']==r['sampling_se'];checks.append('saved example replay equals downloaded plan/results')
    for w in [390,1150]:
        p.set_viewport_size({'width':w,'height':900});load('start.html');assert p.locator('#excel-downloads a').count()==4; assert p.evaluate('document.documentElement.scrollWidth<=window.innerWidth+1');checks.append(f'Arabic guide viewport {w}px no horizontal overflow')
    assert not errors,errors;br.close()
q={'checks':checks,'pass':len(checks),'browser_errors':errors,'mean':r['mean'],'sampling_se':r['sampling_se'],'scope':'Offline Chromium, actual distributed files, synthetic data only; no human or field validation','sha256':{n:hashlib.sha256((TMP/n).read_bytes()).hexdigest() for n in [roster,blank,chem,plan]}}
(ROOT/'app/v22/QA.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q,indent=2))
