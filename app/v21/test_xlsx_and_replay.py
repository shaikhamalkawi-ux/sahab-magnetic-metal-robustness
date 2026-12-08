from pathlib import Path
from playwright.sync_api import sync_playwright
import csv,io,zipfile,json,math,html
HERE=Path(__file__).resolve().parent;P=HERE.parents[1];checks=[];errors=[]
NS='http://schemas.openxmlformats.org/spreadsheetml/2006/main'; RN='http://schemas.openxmlformats.org/officeDocument/2006/relationships'; PN='http://schemas.openxmlformats.org/package/2006/relationships'
# Independently authored synthetic OOXML fixtures (not measured data).
def fixture(rows,*,shared=False,compressed=True,multi=False,hidden=False,row_hidden=False,formula=False,style=False,numeric_id=False,merge=False,extra=False,external=False):
 strings=[]; data=[]
 for j,r in enumerate(rows,1):
  cells=[]
  for k,v in enumerate(r):
   pos='ABC'[k]+str(j)
   if v is None:continue
   if j==2 and k==0 and numeric_id:v=1
   if j==2 and k==1 and formula:cells.append(f'<c r="{pos}"><f>2+3</f><v>5</v></c>');continue
   if isinstance(v,str):
    if shared:
     idx=len(strings);strings.append(v);cells.append(f'<c r="{pos}" t="s"><v>{idx}</v></c>')
    else:cells.append(f'<c r="{pos}" t="inlineStr"><is><t>{html.escape(v)}</t></is></c>')
   else:cells.append(f'<c r="{pos}"'+(' s="1"' if style else '')+f'><v>{v}</v></c>')
  data.append(f'<row r="{j}"'+(' hidden="1"' if j==2 and row_hidden else '')+'>'+''.join(cells)+'</row>')
 book=f'<workbook xmlns="{NS}" xmlns:r="{RN}"><sheets><sheet name="Data" sheetId="1" r:id="rId1"'+(' state="hidden"' if hidden else '')+'/>'+('<sheet name="Other" sheetId="2" r:id="rId2"/>' if multi else '')+'</sheets></workbook>'
 rel=f'<Relationships xmlns="{PN}"><Relationship Id="rId1" Type="{RN}/worksheet" Target="worksheets/sheet1.xml"'+(' TargetMode="External"' if external else '')+'/></Relationships>'
 sheet=f'<worksheet xmlns="{NS}"><sheetData>'+''.join(data)+'</sheetData>'+('<mergeCells><mergeCell ref="A1:B1"/></mergeCells>' if merge else '')+'</worksheet>'
 parts={'xl/workbook.xml':book,'xl/_rels/workbook.xml.rels':rel,'xl/worksheets/sheet1.xml':sheet,'[Content_Types].xml':'<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/><Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'+('<Override PartName="/xl/sharedStrings.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sharedStrings+xml"/>' if shared else '')+'</Types>','_rels/.rels':f'<Relationships xmlns="{PN}"><Relationship Id="rId1" Type="{RN}/officeDocument" Target="xl/workbook.xml"/></Relationships>'}
 if shared:parts['xl/sharedStrings.xml']=f'<sst xmlns="{NS}">'+''.join('<si><t>'+html.escape(s)+'</t></si>' for s in strings)+'</sst>'
 if extra:parts['xl/externalLinks/externalLink1.xml']='<x/>'
 b=io.BytesIO()
 with zipfile.ZipFile(b,'w',compression=zipfile.ZIP_DEFLATED if compressed else zipfile.ZIP_STORED) as z:
  for k,v in parts.items():z.writestr(k,v)
 return b.getvalue()
def load(n):
 r=list(csv.reader(io.StringIO((HERE/'examples'/n).read_text())));return [r[0]]+[[a,float(b)] for a,b in r[1:]]
roster=load('training_roster.csv');chem=load('training_returned_chemistry.csv')
with sync_playwright() as pw:
 br=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox','--disable-dev-shm-usage'])
 def page():
  p=br.new_page(offline=True,viewport={'width':1200,'height':960},accept_downloads=True);p.on('pageerror',lambda e:errors.append(str(e)));p.set_content((P/'docs/mean-estimator.html').read_text(),wait_until='load');return p
 p=page()
 def imp(raw,mode):return p.evaluate('async ([a,mode])=>{try{return {text:await xlsxTable(new File([Uint8Array.from(a)],"test.xlsx"),mode)}}catch(e){return {error:e.message}}}',[list(raw),mode])
 for shared in [True,False]:
  for compressed in [True,False]:
   r=imp(fixture(roster,shared=shared,compressed=compressed),'rank');assert 'text' in r,r;parsed=list(csv.reader(io.StringIO(r['text'])));assert parsed[0]==['id','aux'] and [[x[0],float(x[1])] for x in parsed[1:]]==roster[1:];checks.append(f'48-row XLSX parity shared={shared} compressed={compressed}')
 assert imp(fixture([['id','aux'],['001',6.1],['002',0]]),'rank').get('text')=='id,aux\n001,6.1\n002,0\n';checks.append('text ID and zero preserved')
 bad=[('duplicate ID',fixture([['id','aux'],['A',1],['A',2]]),'rank'),('ND',fixture([['id','value'],['A','ND']]),'chem'),('negative',fixture([['id','value'],['A',-1]]),'chem'),('missing cell',fixture([['id','aux'],['A',None]]),'rank'),('formula',fixture([['id','aux'],['A',1]],formula=True),'rank'),('styled numeric',fixture([['id','aux'],['A',1]],style=True),'rank'),('numeric ID',fixture([['id','aux'],['A',1]],numeric_id=True),'rank'),('multiple sheets',fixture(roster,multi=True),'rank'),('hidden sheet',fixture(roster,hidden=True),'rank'),('hidden row',fixture(roster,row_hidden=True),'rank'),('merged cells',fixture(roster,merge=True),'rank'),('external part',fixture(roster,extra=True),'rank'),('external target',fixture(roster,external=True),'rank'),('malformed zip',b'not an xlsx','rank'),('wrong header',fixture([['id','value'],['A',1]]),'rank'),('third column',fixture([['id','aux','chem'],['A',1,2]]),'rank')]
 for name,raw,mode in bad:
  r=imp(raw,mode);assert 'error' in r,(name,r);checks.append('reject '+name)
 p.locator('#replaySaved').click();assert p.evaluate('report.training && report.config.N===48 && report.config.b===24');r=p.evaluate('report');ref=json.loads((P/'examples/training_report.json').read_text());assert r['plan']==ref['plan'] and math.isclose(r['mean'],ref['mean'],abs_tol=1e-12) and math.isclose(r['sampling_se'],ref['sampling_se'],abs_tol=1e-12);checks.append('saved replay exact draw mean and SE')
 def setfile(p,loc,name,raw):p.locator(loc).set_input_files({'name':name,'mimeType':'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet','buffer':raw})
 setfile(p,'#chemUpload','result.xlsx',fixture(chem,shared=True));p.wait_for_function("document.querySelector('#reportOut').textContent.includes('Imported')");p.locator('#compute').click();assert math.isclose(p.evaluate('report.mean'),ref['mean'],abs_tol=1e-12);checks.append('XLSX returned chemistry through UI')
 setfile(p,'#chemUpload','bad.xlsx',fixture([['id','value'],['DEMO01','ND']]));p.wait_for_function("document.querySelector('#reportOut').textContent.includes('HOLD')");assert p.locator('#saveReport').is_disabled() and p.locator('#chem').input_value()=='';checks.append('invalid XLSX clears stale report');p.close()
 p=page();p.locator('#demo').click();p.locator('#attest').check();p.locator('#preview').click();assert not p.locator('#freeze').is_disabled();setfile(p,'#upload','roster.xlsx',fixture(roster));p.wait_for_function("document.querySelector('#planOut').textContent.includes('Imported')");assert p.locator('#freeze').is_disabled();p.locator('#preview').click();p.locator('#freeze').click();assert p.evaluate('plan.config.roster.length===48 && plan.config.training===false');checks.append('XLSX roster clears preview and permits a new frozen plan');p.close()
 p=page();p.locator('#demo').click();p.locator('#attest').check();p.locator('#preview').click();setfile(p,'#upload','bad.xlsx',b'broken');p.wait_for_function("document.querySelector('#planOut').textContent.includes('HOLD')");assert p.locator('#freeze').is_disabled() and not p.locator('#roster').input_value();checks.append('bad roster clears stale preview');p.close();assert not errors,errors;br.close()
q={'pass':len(checks),'checks':checks,'browser_errors':errors,'scope':'In-memory Chromium; synthetic OOXML fixtures and exact prior synthetic draw. Not human or field testing.'};(P/'qa/RELEASE_V21_QA.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q,indent=2))
