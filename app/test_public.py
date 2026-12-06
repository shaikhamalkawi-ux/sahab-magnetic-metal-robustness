from pathlib import Path
import json,threading,http.server,functools
from playwright.sync_api import sync_playwright
P=Path(__file__).parent; pub=P.parent/'docs'; checks=[]
class Quiet(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*a):pass

with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox','--disable-dev-shm-usage']); p=b.new_page(offline=True,viewport={'width':1200,'height':950},accept_downloads=True); errors=[]; p.on('pageerror',lambda e: errors.append(str(e)))
 p.set_content((pub/'index.html').read_text());assert '6 of 24' in p.locator('#result').inner_text();checks.append('offline document default 6 of 24')
 p.locator('#x').fill('1');p.locator('#go').click();assert '9 of 24' in p.locator('#result').inner_text();checks.append('one hit gives 9')
 p.locator('#x').fill('0');p.locator('#a').fill('23');p.locator('#go').click();assert '2 of 13' in p.locator('#result').inner_text();checks.append('23 audit gives 2')
 p.locator('#a').fill('37');p.locator('#go').click();assert p.locator('#result').get_attribute('class')=='sub error';checks.append('invalid input rejected')
 p.locator('#example').click();assert '6 of 24' in p.locator('#result').inner_text();checks.append('restore example')
 # exact equality between quick tool and original engine over every valid observed count for R=36
 vals=p.evaluate('Array.from({length:36},(_,i)=>i+1).flatMap(a=>Array.from({length:a+1},(_,x)=>[a,x,upper(36,a,x,500)]))');assert len(vals)==702
 assert p.locator('a[href="joint-assay.html"]').count()==1; p.close();p=b.new_page(offline=True,viewport={'width':1200,'height':950},accept_downloads=True);p.on('pageerror',lambda e:errors.append(str(e)));p.set_content((pub/'joint-assay.html').read_text());checks.append('hub joint link target and HTML load')
 assert all(p.evaluate('rows=>rows.every(([a,x,v])=>Sahab77.upper(36,a,x,500)===v)', vals) for _ in range(1));checks.append('702/702 exact agreement with EP77 engine')
 p.locator('#demoPanel').click();p.locator('#preview').click();p.locator('#freeze').click();assert p.locator('#frozen').is_visible();p.locator('#fillDemo').click();p.locator('#analyze').click();assert 'Upper unassayed positive count' in p.locator('#report').inner_text();checks.append('joint panel synthetic end-to-end')
 p.close();p=b.new_page(offline=True,viewport={'width':1200,'height':950},accept_downloads=True);p.on('pageerror',lambda e:errors.append(str(e)));p.set_content((pub/'joint-assay.html').read_text());p.locator('#demoStage').click();p.locator('#preview').click();p.locator('#freeze').click();p.locator('#fillDemo').click();p.locator('#analyze').click();assert 'Upper unassayed positive count' in p.locator('#report').inner_text();checks.append('second-stage synthetic end-to-end')
 # actual file launch and original prepared-extract workflow
 p.close();p=b.new_page(offline=True,viewport={'width':1200,'height':950},accept_downloads=True);p.on('pageerror',lambda e:errors.append(str(e)));p.set_content((pub/'prepared-extract.html').read_text());p.locator('#freeze').click();assert p.locator('#err').inner_text();p.locator('#demo').click();p.locator('#freeze').click();assert 'A03,THRESHOLD_MET,0' in p.locator('#ledger').inner_text();p.locator('#apply').click();assert 'Incomplete' in p.locator('#err2').inner_text();p.locator('#demoresults').click();p.locator('#apply').click();p.locator('#demoresults').click();p.locator('#apply').click();assert 'A02,BELOW_DECLARED_THRESHOLDS,2' in p.locator('#ledger').inner_text();assert 'A04,HOLD_INTERVAL,2' in p.locator('#ledger').inner_text();checks.append('prepared-extract in-memory synthetic decisions and missing rejection')
 with p.expect_download(timeout=6000) as d:p.locator('#save').click()
 log=Path(d.value.path()).read_text();assert len(json.loads(log)['rounds'])==2;checks.append('prepared-extract JSON export')
 p2=b.new_page(offline=True,viewport={'width':420,'height':900});p2.set_content((pub/'prepared-extract.html').read_text());p2.locator('#restore').set_input_files({'name':'plan.json','mimeType':'application/json','buffer':log.encode()});p2.wait_for_function("document.querySelector('#ledger').textContent.includes('A04,HOLD_INTERVAL,2')");assert p2.locator('#ledger').inner_text()==p.locator('#ledger').inner_text();checks.append('prepared-extract restore parity');assert p2.evaluate('document.documentElement.scrollWidth<=window.innerWidth');checks.append('mobile planner layout')
 p2.close();p2=b.new_page(offline=True,viewport={'width':420,'height':900});p2.on('pageerror',lambda e:errors.append(str(e)));p2.set_content((pub/'index.html').read_text());assert p2.evaluate('document.documentElement.scrollWidth<=window.innerWidth');checks.append('mobile hub layout');p2.screenshot(path=str(P/'hub_mobile.png'),full_page=True)
 p.close();p=b.new_page(offline=True,viewport={'width':1200,'height':950});p.on('pageerror',lambda e:errors.append(str(e)));p.set_content((pub/'index.html').read_text());p.screenshot(path=str(P/'hub_desktop.png'),full_page=True);assert not errors,errors;checks.append('no browser script errors');b.close()
result={'checks':checks,'pass':len(checks),'quick_engine_parity':702,'scope':'Offline in-memory Chromium; local HTTP navigation blocked by environment policy. Not public Pages deployment, direct-file launch or laboratory validation.'};(P/'local_browser_QA.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
