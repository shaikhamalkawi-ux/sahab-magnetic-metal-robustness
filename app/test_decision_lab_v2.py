"""Independent numerical comparisons plus browser regression for the static Decision Lab.
Requires Python numpy, scipy, playwright; install Chromium or point CHROMIUM to its executable.
No private data, network or manuscript input used. Use python app/test_decision_lab_v2.py.
"""
import csv, io, json, math, os, re, hashlib
from pathlib import Path
import numpy as np
from scipy.optimize import nnls
from playwright.sync_api import sync_playwright
P=Path(__file__).parent; docs=P.parent/'docs'; checks=[]
# Direct finite population enumeration, no binary search.
def exact(R,a,x,b):
    den=math.comb(R,a)
    def c(n,k): return math.comb(n,k) if 0<=k<=n else 0
    return max(d for d in range(x,R-a+x+1) if sum(c(d,j)*c(R-d,a-j) for j in range(x+1))*10000>den*b)-x

def reference(csvtext):
    a=np.loadtxt(io.StringIO(csvtext),delimiter=',',skiprows=1)
    x,C=a[:,0],a[:,2:]; out={}
    for key in ('raw','adjusted'):
        Z=np.ones((len(a),1)) if key=='raw' else np.c_[np.ones(len(a)),a[:,1]]
        y=x-Z@np.linalg.lstsq(Z,x,rcond=None)[0]; A=C-Z@np.linalg.lstsq(Z,C,rcond=None)[0]
        y/=np.linalg.norm(y); B=A/np.linalg.norm(A,axis=0)
        def pm(u):
            z=B@nnls(B,u,maxiter=200*B.shape[1])[0]; n=np.linalg.norm(z)
            return n if n>1e-10 else max(u@B)
        out[key]={'min':-pm(-y),'max':pm(y),'single':y@B,'equal':y@A.sum(axis=1)/np.linalg.norm(A.sum(axis=1)),'y':y,'A':A}
    return out

def compare(v, text):
    q=reference(text); err=0.
    for k in q:
        a,b=v[k],q[k]
        for j in ('min','max','equal','single'):err=max(err,float(np.max(np.abs(np.asarray(a[j])-b[j]))))
        for j in ('min','max'):
            w=np.array(a[j+'_weights']);assert np.all(w>=0) and abs(w.sum()-1)<1e-10
            z=b['A']@w;err=max(err,abs(float(b['y']@z/np.linalg.norm(z))-a[j]))
    assert err<2e-9, (err,v);return err

def table(a):
    return ','.join(['magnetic','Fe']+['M'+str(i+1) for i in range(a.shape[1]-2)])+'\n'+'\n'.join(','.join(format(v,'.17g') for v in r) for r in a)

with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=os.getenv('CHROMIUM','/usr/bin/chromium'),headless=True,args=['--no-sandbox','--disable-dev-shm-usage']); errors=[]
    def page(name,mobile=False):
        p=browser.new_page(offline=True,viewport={'width':420 if mobile else 1200,'height':950},accept_downloads=True); p.on('pageerror',lambda e:errors.append(str(e)));p.set_content((docs/name).read_text(),wait_until='load');return p
    p=page('index.html');assert '6 of 24' in p.locator('#result').inner_text() and '23 of 36' in p.locator('#planResult').inner_text();checks.append('default fixed-audit and planned design')
    p.locator('#x').fill('1');assert p.locator('#exportJSON').is_disabled();p.locator('#go').click();assert '9 of 24' in p.locator('#result').inner_text();checks.append('stale report invalidated; one-hit audit')
    p.locator('#x').fill('0');p.locator('#a').fill('23');p.locator('#go').click();assert '2 of 13' in p.locator('#result').inner_text();checks.append('23-assay case')
    p.locator('#a').fill('37');p.locator('#go').click();assert p.locator('#auditOutput').is_hidden() and p.locator('#exportCSV').is_disabled();checks.append('invalid audit rejected')
    p.locator('#example').click();assert '6 of 24' in p.locator('#result').inner_text();checks.append('example reset')
    with p.expect_download() as d:p.locator('#exportJSON').click()
    report=json.loads(Path(d.value.path()).read_text());assert report['upper_unassayed_positive']==6 and report['design_weighted_total_estimate']==0;checks.append('audit JSON export')
    with p.expect_download() as d:p.locator('#exportCSV').click()
    assert next(csv.DictReader(io.StringIO(Path(d.value.path()).read_text())))['upper_unassayed_positive']=='6';checks.append('audit CSV export')
    with p.expect_download() as d:p.locator('#planExport').click()
    assert json.loads(Path(d.value.path()).read_text())['minimum_assays']==23;checks.append('planning JSON export')
    p.locator('#goal').fill('0');p.locator('#planGo').click();assert '35 of 36' in p.locator('#planResult').inner_text();checks.append('zero-count design')
    # Independent enumeration for all counts, multiple levels, and planning minima.
    inputs=[(R,a,x,b) for R in range(1,19) for a in range(1,R+1) for x in range(a+1) for b in (100,500,1000)]; vals=p.evaluate('rows=>rows.map(([R,a,x,b])=>upper(R,a,x,b))',inputs);assert vals==[exact(*r) for r in inputs];checks.append('independent exact finite-population enumeration')
    plans=[(R,g,b) for R in range(1,37) for g in range(R+1) for b in (100,500,1000)]; v=p.evaluate('rows=>rows.map(([R,g,b])=>minAudit(R,g,b))',plans);assert v==[next(a for a in range(1,R+1) if exact(R,a,0,b)<=g) for R,g,b in plans];checks.append('independent minimum-size enumeration')
    oldvals=p.evaluate('Array.from({length:36},(_,i)=>i+1).flatMap(a=>Array.from({length:a+1},(_,x)=>[a,x,upper(36,a,x,500)]))');assert len(oldvals)==702;p.close()
    p=page('joint-assay.html');assert p.evaluate('rows=>rows.every(([a,x,v])=>Sahab77.upper(36,a,x,500)===v)',oldvals);checks.append('702/702 unchanged original engine parity')
    for mode in ('demoPanel','demoStage'):
        if mode=='demoStage':p.close();p=page('joint-assay.html')
        p.locator('#'+mode).click();p.locator('#preview').click();p.locator('#freeze').click();assert p.locator('#frozen').is_visible();p.locator('#fillDemo').click();p.locator('#analyze').click();assert 'Upper unassayed positive count' in p.locator('#report').inner_text();checks.append(mode+' end-to-end')
    p.close();p=page('prepared-extract.html');p.locator('#freeze').click();assert p.locator('#err').inner_text();p.locator('#demoAll').click();ledger=p.locator('#ledger').inner_text();assert 'A03,THRESHOLD_MET,0' in ledger and 'A02,BELOW_DECLARED_THRESHOLDS,2' in ledger and 'A04,HOLD_INTERVAL,2' in ledger;checks.append('prepared-extract one-click complete synthetic case, HOLD retained')
    with p.expect_download() as d:p.locator('#save').click()
    log=Path(d.value.path()).read_bytes();assert len(json.loads(log)['rounds'])==2;checks.append('prepared-extract JSON save');p.close();p=page('prepared-extract.html',True);p.locator('#restore').set_input_files({'name':'plan.json','mimeType':'application/json','buffer':log});p.wait_for_function("document.querySelector('#ledger').textContent.includes('A04,HOLD_INTERVAL,2')");assert p.locator('#ledger').inner_text()==ledger;checks.append('prepared-extract restore parity');p.close()
    p=page('target-robustness.html');assert p.locator('#output').is_visible();pub=p.evaluate('PUBLIC');v=p.evaluate('SahabTarget.solve(PUBLIC)');assert v['n']==48 and abs(v['adjusted']['max']-.0384271762)<1e-9 and abs(v['adjusted']['min']+.0764510479687)<1e-9;err=compare(v,pub);public_result=v;checks.append('public 48-row N4 endpoint and witness verification')
    p.locator('#syntheticExample').click();assert p.locator('#output').is_visible();synth=p.evaluate('SYNTH');err=max(err,compare(p.evaluate('SahabTarget.solve(SYNTH)'),synth));checks.append('synthetic case reference parity')
    rng=np.random.default_rng(20261206);tests=[]
    for i in range(96):
        k=1+i%8;n=12+i%31;fe=rng.uniform(1,50,n);C=rng.lognormal(0,.65,(n,k));mag=rng.normal(0,1,n)+.1*fe+((i%3)-1)*C[:,0];tests.append(table(np.c_[mag,fe,C]))
    vals=p.evaluate('rows=>rows.map(x=>SahabTarget.solve(x))',tests)
    for v,t in zip(vals,tests):err=max(err,compare(v,t))
    checks.append('96 independent synthetic full-rank reference comparisons (both adjustments, endpoints, singles, equal and witness values)')
    # A duplicate target, a constant Fe, missing number, negative metal, underflow and invalid headers.
    invalid=[synth.replace('magnetic,Fe,Mn,Cu,Ni,Zn','magnetic,Fe,Mn,Mn,Ni,Zn'),synth.replace('2.1,10,1.0','2.1,10,ND'),synth.replace('2.1,10,1.0','2.1,10,-1.0'),synth.replace('2.1,10,1.0','2.1,10,1e-999')]
    a=np.loadtxt(io.StringIO(synth),delimiter=',',skiprows=1);b=a.copy();b[:,1]=1;invalid.append(table(b));b=a.copy();b[:,3]=b[:,2];invalid.append(table(b));b=a.copy();b[:,3]=b[:,2]+1e-9*b[:,3];invalid.append(table(b));assert p.evaluate('rows=>rows.every(t=>{try{SahabTarget.solve(t);return false}catch(e){return true}})',invalid);checks.append('7 malformed or ill-conditioned target cases rejected')
    p.locator('#publicExample').click();withheld=p.locator('#output').is_visible();assert withheld
    with p.expect_download() as d:p.locator('#json').click()
    j=json.loads(Path(d.value.path()).read_text());assert j['n']==48 and j['adjusted']['min']==public_result['adjusted']['min'];checks.append('target JSON export')
    with p.expect_download() as d:p.locator('#csv').click()
    rows=list(csv.DictReader(io.StringIO(Path(d.value.path()).read_text())));assert len(rows)==7 and rows[-1]['target']=='Family_max';checks.append('target CSV export')
    p.locator('#data').fill('invalid');assert p.locator('#output').is_hidden();p.locator('#run').click();assert p.locator('#err').is_visible();p.locator('#upload').set_input_files({'name':'synthetic.csv','mimeType':'text/csv','buffer':synth.encode()});p.wait_for_function("!document.querySelector('#output').hidden");assert 'Synthetic' in p.locator('#source').inner_text();checks.append('local CSV upload and stale-result handling');p.close()
    for name in ('index.html','target-robustness.html','joint-assay.html','prepared-extract.html'):
        p=page(name,True);assert p.evaluate('document.documentElement.scrollWidth<=window.innerWidth+1'),name;checks.append(name+' mobile no horizontal page overflow');p.close()
    assert not errors,errors;checks.append('no browser script errors');browser.close()
qa={'version':'Decision Lab 2.0','checks':checks,'pass':len(checks),'exact_count_reference_cases':len(inputs),'minimum_audit_reference_cases':len(plans),'original_EP77_engine_cases':len(oldvals),'target_reference_tables':98,'target_reference_max_abs_error':err,'public_N4':public_result,'scope':'Offline in-memory Chromium plus independent Python integer enumeration and SciPy NNLS projection checks. Not a live Pages HTTP or laboratory validation.'};(P/'QA_v2.json').write_text(json.dumps(qa,indent=2)+'\n');print(json.dumps(qa,indent=2))
