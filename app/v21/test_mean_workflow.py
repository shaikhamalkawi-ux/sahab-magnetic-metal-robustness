from pathlib import Path
from fractions import Fraction as F
import json,math,hashlib,io,csv
from playwright.sync_api import sync_playwright
HERE=Path(__file__).resolve().parent;P=HERE.parents[1]; checks=[]; errors=[]
# Independent exact reference from Eq.(10); Fraction and exhaustive search (includes no eligible cases).
def oracle(N,b,c):
 if b==N:return None
 vals=[]
 for n in range(2,N-1):
  for a in range(2,n+1):
   if not 2<=b-a<=N-n:continue
   g=max(F((N-1)*h*(h-k)*b,(h-1)*N*k*(N-b)) for h,k in [(n,a),(N-n,b-a)])
   vals.append((g,abs(2*n-N),n,a))
 if not vals:return None
 g,_,n,a=min(vals)
 return [n,a,str(g)] if g<=F(10000+c,10000) else None
with sync_playwright() as pw:
 br=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox','--disable-dev-shm-usage'])
 def page(name,width=1200):
  p=br.new_page(offline=True,viewport={'width':width,'height':960},accept_downloads=True);p.on('pageerror',lambda e:errors.append(str(e)));p.set_content((P/name).read_text(),wait_until='load');return p
 assert (P/'docs/start.html').exists();p=page('docs/start.html');assert 'مساعد المختبر' in p.locator('h1').inner_text();checks.append('launcher target exists and start page loads in memory')
 for v,href in [('mean','mean-estimator.html'),('find','joint-assay.html'),('audit','index.html#audit'),('read','prepared-extract.html'),('iron','target-robustness.html')]:
  p.locator('#route').select_option(v);assert p.locator('#routeOut a').get_attribute('href')==href
 p.locator('#route').select_option('predict');assert 'HOLD' in p.locator('#routeOut').inner_text() and p.locator('#routeOut a').count()==0;checks.append('five guided routes and prediction HOLD')
 for x in p.locator('.check').all():x.check()
 assert '5/5' in p.locator('#done').inner_text();checks.append('educational checklist')
 p.screenshot(path=str(HERE/'start_desktop.png'),full_page=True);p.close()
 p=page('docs/mean-estimator.html');cases=[(n,b,c) for n in range(2,31) for b in range(2,n+1) for c in (0,500,1000)] + [(48,24,500),(47,23,500),(79,39,500),(43,21,500),(100,40,500)]
 out=p.evaluate('rows=>rows.map(([N,b,c])=>{const k=choose(N,b,c);return k?[k.n,k.a,String(k.g.n),String(k.g.d)]:null})',cases)
 for x,y in zip(cases,out):
  z=oracle(*x)
  if z is None:assert y is None,(x,y,z)
  else:assert y and y[:2]==z[:2] and F(int(y[2]),int(y[3]))==F(z[2]),(x,y,z)
 checks.append('exact independent stratum selection and cap comparisons')
 p.locator('#demo').click();p.locator('#preview').click();assert p.locator('#freeze').is_disabled();checks.append('pre-assay acknowledgement required')
 p.locator('#attest').check();p.locator('#preview').click();assert not p.locator('#freeze').is_disabled();p.locator('#budget').fill('23');assert p.locator('#freeze').is_disabled();p.locator('#budget').fill('24');p.locator('#preview').click();p.locator('#freeze').click();assert p.locator('#locked').is_visible() and p.locator('#roster').is_disabled();assert p.locator('#freeze').is_disabled();checks.append('frozen SRS and invalidated preview')
 with p.expect_download() as d:p.locator('#savePlan').click()
 srs=Path(d.value.path()).read_bytes(); srsj=json.loads(srs);assert len(srsj['draws'][0])==24 and len(set(srsj['draws'][0]))==24;checks.append('frozen unique specimen list export')
 p.locator('#compute').click();assert 'HOLD' in p.locator('#reportOut').inner_text() and p.locator('#saveReport').is_disabled();checks.append('incomplete chemistry blocked')
 p.locator('#demoFill').click();p.locator('#compute').click();assert p.locator('#metrics').is_visible();withheld=p.locator('#chem').input_value();rows=list(csv.DictReader(io.StringIO(withheld)));vals=[float(r['value']) for r in rows];m=sum(vals)/len(vals);v=(1/24-1/48)*sum((x-m)**2 for x in vals)/23
 with p.expect_download() as d:p.locator('#saveReport').click()
 r=json.loads(Path(d.value.path()).read_text());assert math.isclose(r['mean'],m,abs_tol=1e-12) and math.isclose(r['design_variance_estimate'],v,abs_tol=1e-12);checks.append('SRS calculation and complete synthetic export')
 p.locator('#chem').fill(withheld.replace(rows[0]['id'],'OTHER',1));p.locator('#compute').click();assert 'HOLD' in p.locator('#reportOut').inner_text() and p.locator('#saveReport').is_disabled();checks.append('substituted ID rejected and stale report cleared');p.close()
 p=page('docs/mean-estimator.html');p.locator('#restore').set_input_files({'name':'plan.json','mimeType':'application/json','buffer':srs});p.wait_for_function("document.querySelector('#restoreOut').textContent.includes('restored')");assert p.locator('#chem').input_value().splitlines()[1].split(',')[0]==srsj['draws'][0][0];checks.append('restore retains draw');p.close()
 p=page('docs/mean-estimator.html');p.locator('#demo').click();p.locator('#method').select_option('rank');p.locator('#attest').check();p.locator('#preview').click();assert '1.02173913' in p.locator('#planOut').inner_text();p.locator('#freeze').click();p.locator('#demoFill').click();p.locator('#compute').click();assert p.locator('#metrics').is_visible()
 with p.expect_download() as d:p.locator('#saveReport').click()
 r=json.loads(Path(d.value.path()).read_text());rp=r['plan'];got={x['id']:x['value'] for x in r['measurements']};refm=refv=0
 for g,dr in zip(rp['layout']['groups'],rp['draws']):
  vs=[got[x] for x in dr];w=len(g['ids'])/48;m=sum(vs)/len(vs);refm+=w*m;refv+=w*w*(1/len(vs)-1/len(g['ids']))*sum((x-m)**2 for x in vs)/(len(vs)-1)
 assert math.isclose(r['mean'],refm,abs_tol=1e-12) and math.isclose(r['design_variance_estimate'],refv,abs_tol=1e-12);checks.append('rank design and independent weighted mean/variance check')
 p.screenshot(path=str(HERE/'mean_desktop.png'),full_page=True);p.close()
 p=page('docs/mean-estimator.html');p.locator('#demoAll').click();assert p.locator('#metrics').is_visible() and p.evaluate('report.training===true && report.config.b===24');(HERE/'one_click_training_report.json').write_text(json.dumps(p.evaluate('report'),ensure_ascii=False,indent=2)+'\n');checks.append('one-click synthetic demo full report');assert p.evaluate("['1e-999','ND','-Infinity'].every(v=>{try{plainNumber(v);return false}catch(e){return true}})");checks.append('underflow and nonnumeric values rejected');p.close()
 p=page('docs/mean-estimator.html');p.locator('#demo').click();p.locator('#budget').fill('48');p.locator('#attest').check();p.locator('#preview').click();p.locator('#freeze').click();p.locator('#demoFill').click();p.locator('#compute').click();assert p.evaluate('report.design_variance_estimate===0');checks.append('census zero sampling variance');p.close()
 p=page('docs/mean-estimator.html');p.locator('#demo').click();p.locator('#roster').fill('id\nS01\nS01');p.locator('#attest').check();p.locator('#preview').click();assert p.locator('#freeze').is_disabled();checks.append('duplicate IDs blocked');p.close()
 p=page('docs/index.html');assert '6 of 24' in p.locator('#result').inner_text() and '23 of 36' in p.locator('#planResult').inner_text();p.locator('#a').fill('23');p.locator('#go').click();assert '2 of 13' in p.locator('#result').inner_text();checks.append('complete 48-specimen hypothetical audit example');p.close()
 p=page('docs/prepared-extract.html');p.locator('#demoAll').click();ledger=p.locator('#ledger').inner_text();assert 'A01,THRESHOLD_MET,1' in ledger and 'A02,BELOW_DECLARED_THRESHOLDS,2' in ledger and 'A03,THRESHOLD_MET,0' in ledger and 'A04,HOLD_INTERVAL,2' in ledger;assert p.evaluate('API.replay(plan).used===5 && API.replay(plan).full===8');checks.append('prepared-extract scenario 5/8 and HOLD');(HERE/'prepared_example.csv').write_text(ledger);p.close()
 for name in ['start.html','mean-estimator.html','index.html','joint-assay.html','prepared-extract.html','target-robustness.html']:
  p=page('docs/'+name,390);assert p.evaluate('document.documentElement.scrollWidth<=window.innerWidth+1'),name;checks.append('mobile no horizontal overflow '+name)
  if name in ['start.html','mean-estimator.html']:p.screenshot(path=str(HERE/('mobile_'+name.replace('.html','.png'))),full_page=True)
  p.close()
 assert not errors,errors;checks.append('no browser script errors');br.close()
# The three original pages retain their original Git blob content; index contains one link insertion.
for name,expected in {'joint-assay.html':'5fa2d2777315a2f3ba287c9395346c03a4bead67','prepared-extract.html':'881be7a59365223115532eac2ff01d8847f12bb9','target-robustness.html':'487130d5f8fe5d16add1d942a6d74202e507f812'}.items():
 raw=(P/'docs'/name).read_bytes();assert hashlib.sha1(f'blob {len(raw)}\0'.encode()+raw).hexdigest()==expected
new=(P/'docs/index.html').read_text();link='<p><a class="btn secondary" href="start.html">Start here / ابدأ هنا — guided practical scenarios</a></p>';assert new.count(link)==1;raw=new.replace(link,'').encode();assert hashlib.sha1(f'blob {len(raw)}\0'.encode()+raw).hexdigest()=='31f51c9091923cacc2ab28fffaeaf1a156328c7d';checks.append('all four existing calculation engines byte-preserved')
qa={'checks':checks,'pass':len(checks),'geometry_cases':len(cases),'errors':errors,'scope':'Offline in-memory Chromium (file:// blocked by runtime policy), independent exact Fraction geometry and numerical estimator verification. Not user testing, live deployment or laboratory validation.'};(HERE/'USABILITY_QA.json').write_text(json.dumps(qa,ensure_ascii=False,indent=2)+'\n');print(json.dumps(qa,ensure_ascii=False,indent=2))
