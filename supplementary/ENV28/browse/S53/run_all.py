from pathlib import Path
from fractions import Fraction as F
import csv, io, zipfile, hashlib, json, math, statistics, re, itertools, collections, sys
import xml.etree.ElementTree as ET
import numpy as np
from scipy.optimize import nnls
P=Path(__file__).resolve().parent
RAW=P/'originals'; OUT=P/'outputs';OUT.mkdir(exist_ok=True)
EXPECTED={'McKenzie-etal_2024.zip':'2e80c21d2162b9c87e7226e7d4088166d07d50fbf460ac4495aca20da55b9a00','Starke_et-al_2025_Ara.zip':'adc243172243075273a61a46af743dcb6a0659da91985df544c278b6163f43d4','Yang-etal_2023.zip':'0821c3336379c98160fa2744e6e3203d7d51e64b0daacc152d45fdaa38403817'}
assert hashlib.sha256((P/'PROTOCOL.txt').read_bytes()).hexdigest()=='da2a2692ced9d8590064039a15f9322956179d8cb30ea975858715d773aa90df'
for name,h in EXPECTED.items():
 assert hashlib.sha256((RAW/name).read_bytes()).hexdigest()==h
 with zipfile.ZipFile(RAW/name) as z: assert z.testzip() is None
qa=collections.Counter(); audit=[]; N4=['Mn','Cu','Ni','Zn']; N2=['Mn','Zn']; metals=['Fe']+N4

def write(name,rows):
 assert rows
 with (OUT/name).open('w',encoding='utf-8',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def load_csv(z,name,tab=False):
 s=z.read(name).decode('utf-8-sig');
 if tab:s=s.split('*/',1)[1].strip();sep='\t'
 else:sep=';' if ';' in s.splitlines()[0] else ','
 return list(csv.DictReader(io.StringIO(s),delimiter=sep))
def num(s):
 try:
  v=F(str(s)); return v if v>=0 else None
 except (ValueError,ZeroDivisionError):return None
def rowval(s):return str(s) if s is not None else ''
def dump_panel(name,rows,cols):
 write(name,[{k:rowval(r.get(k)) for k in cols} for r in rows])
# The archives and original source values are retained. No joins by row order.
W=[]; ww=[]
with zipfile.ZipFile(RAW/'McKenzie-etal_2024.zip') as z:
 for f in sorted(z.namelist()):
  if '_XRF_' not in f:continue
  group=f.split('_')[-1].split('.')[0]; src=load_csv(z,f,True)
  for n,r in enumerate(src,1):
   old=r['Name (Old name)']; reading=r['No (Reading No)']; assert old.strip()
   row={'id':group+'|'+old,'group':group,'source':f,'table_row':n,'reading':reading,'old_name':old,'depth_field':r['Depth sed [m] (Original depth (field descrip...)'],'MS':num(r['MAGS [SI] (Low frequency)'])}
   for m in metals:
    row[m]=num(r[m+' [mg/kg]']);row[m+'_2sigma']=num(r[m+' std dev [±] (2-Sigma)'])
   assert r['Material (Mode)']=='Soils' and r['Sigma']=='2' and r['Unit']=='ppm';assert all(row[k] is not None for k in ['MS']+metals);W.append(row)
   qa['whidbey_rows_same_source_row']+=1
 assert len(W)==219==len({r['id'] for r in W})==len({r['old_name'] for r in W})
 counts=collections.Counter(r['reading'] for r in W);dups={k for k,v in counts.items() if v>1};assert dups=={''} and counts['']==2 and all(v==1 for k,v in counts.items() if k)
 for r in W:r['missing_reading']=r['reading'] in dups
 ws=[r for r in W if not r['missing_reading']];assert len(ws)==217
 for r in W:audit.append({'dataset':'Whidbey','id':r['id'],'status':'MISSING_READING_NUMBER_STRICT_EXCLUDE' if r['missing_reading'] else 'POINT_ROW','detail':r['source']+'; reading '+r['reading']})
 dump_panel('whidbey_points.csv',W,list(W[0]))
# Deliktas key + independently verified depth and ratio checks.
D=[]; allD=[]
with zipfile.ZipFile(RAW/'Yang-etal_2023.zip') as z:
 for i in [2,3,4,5,6]:
  group=f'Del-{i}'; lab=load_csv(z,group+'_simplified.csv'); ll={group+'_'+r['ID']:r for r in lab}; assert len(ll)==len(lab)
  if i not in (2,3,5):
   for key in ll:audit.append({'dataset':'Deliktas','id':key,'status':'NO_XRF_FILE','detail':group+'_simplified.csv'})
   continue
  chem=load_csv(z,group+'_pXRF.csv'); cc={r['core_id']:r for r in chem};assert len(cc)==len(chem);assert not set(ll)-set(cc)
  for key in sorted(set(cc)-set(ll)):audit.append({'dataset':'Deliktas','id':key,'status':'CHEMISTRY_ONLY_UNMATCHED','detail':'No exact lab ID; no forced join'})
  for key,l in ll.items():
   c=cc[key];assert F(l['depth'])==F(c['sample_id']);qa['del_depth_exact']+=1
   for a,b,ratio in [('Ca','Ti','Ca_Ti'),('K','Si','K_Si')]:
    # Source simplified ratios agree with independent XRF concentration ratios at published precision.
    assert abs(float(F(l[ratio])-F(c[a])/F(c[b])))<1e-5;qa['del_cross_ratio']+=1
   r={'id':key,'group':group,'depth':l['depth'],'MS':num(l['XLF']),'pH':num(l['pH']),'EC':num(l['EC'])}
   for m in metals:r[m]=num(c[m]);r[m+'_raw']=c[m];r[m+'_error_raw']=c[m+' Error']
   assert all(r[k] is not None for k in ('MS','pH','EC','Fe','Zn'))
   D.append(r);audit.append({'dataset':'Deliktas','id':key,'status':'MATCHED_POINT_ROW','detail':'Exact core/sample ID, depth and two independent element ratios checked'})
 assert len(D)==107 and len({r['id'] for r in D})==107
 dm=[r for r in D if r['Mn'] is not None];assert len(dm)==96 and all(r['Ni'] is None for r in D)
 dump_panel('deliktas_matched_points.csv',D,list(D[0]))
# Arapli inspect literal OOXML cached values, preserve original cell strings, no repaired decimals.
def xlsx_first(z,part):
 name=next(n for n in z.namelist() if n.endswith(part)); nz=zipfile.ZipFile(io.BytesIO(z.read(name))); ns={'m':'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
 strs=[]
 if 'xl/sharedStrings.xml' in nz.namelist():
  ss=ET.fromstring(nz.read('xl/sharedStrings.xml'));strs=[''.join(t.text or '' for t in v.findall('.//m:t',ns)) for v in ss.findall('m:si',ns)]
 root=ET.fromstring(nz.read('xl/worksheets/sheet1.xml')); data=[]
 for r in root.findall('.//m:sheetData/m:row',ns):
  rr={}
  for c in r.findall('m:c',ns):
   col=re.match(r'([A-Z]+)',c.attrib['r']).group(1);v=c.find('m:v',ns);t=c.get('t'); val=v.text if v is not None else None
   if t=='s' and val is not None:val=strs[int(val)]
   elif t=='inlineStr':val=''.join(t.text or '' for t in c.findall('.//m:t',ns))
   if val is not None:rr[col]=val
  if rr:data.append(rr)
 head=data[0];return [{head[k]:v for k,v in r.items() if k in head} for r in data[1:]]
with zipfile.ZipFile(RAW/'Starke_et-al_2025_Ara.zip') as z:
 l=xlsx_first(z,'3_data_Ara_lab.xlsx');c=xlsx_first(z,'4_data_Ara_pXRF.xlsx');ll={};g=None
 for r in l:
  if r.get('sediment sequence'):g=r['sediment sequence']
  if 'ID' not in r:continue
  k=g+'-'+str(int(F(r['ID']))).zfill(2);assert k not in ll;ll[k]=r
 cc={r['SAMPLE']:r for r in c if r.get('SAMPLE')};assert len(cc)==292 and len(ll)==293 and set(ll)-set(cc)=={'Ara-01-46'}
 ar=[]
 for key in sorted(ll):
  r=ll[key];v=cc.get(key,{});ar.append({'id':key,'group':key.rsplit('-',1)[0],'matched':bool(v),'MS_raw':r.get('XLF *10^-8 (m3/kg)',''),'pH_raw':r.get('pH mean',''),'EC_raw':r.get('EC mean',''),'units_raw':v.get('Units',''),**{m+'_raw':v.get(m,'') for m in metals}})
  audit.append({'dataset':'Arapli','id':key,'status':'UNIT_CODING_HOLD' if v else 'NO_EXACT_XRF_ID','detail':'Original workbook numeric cells preserved; no concentration repair'})
 write('arapli_unmodified_coding_audit.csv',ar)
 ara_counts={m:{'numeric':sum(num(r.get(m,'')) is not None for r in cc.values()),'exact_100':sum(num(r.get(m,''))==100 for r in cc.values()),'above_1e6':sum(num(r.get(m,'')) is not None and num(r.get(m,''))>1000000 for r in cc.values())} for m in metals}
 assert ara_counts['Fe']['above_1e6']==292
write('admission_row_register.csv',audit)
# Rank sampling locked geometry and exact arithmetic. Independent pairwise identity implemented via n*sum(y^2)-sum(y)^2.
def cap(N,b,k,a):return max(F((N-1)*h*(h-d)*b,(h-1)*N*d*(N-b)) for h,d in [(k,a),(N-k,b-a)])
cache={}
def geom(N,b):
 if (N,b) not in cache:
  c=[(cap(N,b,k,a),abs(2*k-N),k,a) for k in range(2,N-1) for a in range(2,b-1) if a<=k and 2<=b-a<=N-k];cache[(N,b)]=min(c);qa['geometry_candidates']+=len(c)
 return cache[(N,b)]
def s2(y):
 n=len(y);mean=sum(y)/n;return sum((v-mean)**2 for v in y)/(n-1)
def s2b(y):
 n=len(y);return (n*sum(v*v for v in y)-sum(y)**2)/F(n*(n-1))
vr=[]; mem=[]
def variance(name,rows,targets,aux):
 N=len(rows);b=N//2
 if b<4 or N<5:
  qa['variance_groups_ineligible_below_four_assays']+=1;return
 g,_,k,a=geom(N,b)
 for x in aux:
  for rev in [False,True]:
   ordered=sorted(sorted(rows,key=lambda r:r['id'],reverse=rev),key=lambda r:r[x]); strata=[ordered[:k],ordered[k:]]; draws=[a,b-a]
   for h,st in enumerate(strata):
    for r in st:mem.append({'frame':name,'aux':x,'reverse_ties':rev,'stratum':h+1,'id':r['id']})
   for y in targets:
    v=[r[y] for r in rows];assert s2(v)==s2b(v);V0=(F(1,b)-F(1,N))*s2(v)
    if V0==0:continue
    V=0
    for st,d in zip(strata,draws):
     vv=[r[y] for r in st];assert s2(vv)==s2b(vv);V+=F(len(st),N)**2*(F(1,d)-F(1,len(st)))*s2(vv)
    R=V/V0;assert R<=g;qa['exact_variance_and_cap']+=1
    vr.append({'frame':name,'N':N,'budget':b,'N1':k,'N2':N-k,'b1':a,'b2':b-a,'aux':x,'reverse_ties':rev,'target':y,'cap_exact':str(g),'ratio_exact':str(R),'gain_pct':float(100*(1-R)),'gate5':g<=F(105,100),'gain_gate5':float(100*(1-R)) if g<=F(105,100) else 0,'gate10':g<=F(110,100)})
variance('Whidbey219',W,N4,['MS']);variance('Whidbey217_strict',ws,N4,['MS']);variance('Deliktas107_Zn',D,['Zn'],['MS','pH','EC']);variance('Deliktas96_MnZn',dm,N2,['MS','pH','EC'])
for name,rows,ts,axs in [('Whidbey',W,N4,['MS']),('Deliktas_Zn',D,['Zn'],['MS','pH','EC']),('Deliktas_MnZn',dm,N2,['MS','pH','EC'])]:
 for group in sorted({r['group'] for r in rows}):variance(name+'_'+group,[r for r in rows if r['group']==group],ts,axs)
write('variance_results.csv',vr);write('strata_members.csv',mem)
# Fixed recorded matrix mixture range (not source-uncertainty enclosure).
cr=[]; endpoints=[]
def extreme(u,A):
 u=u/np.linalg.norm(u);norms=np.linalg.norm(A,axis=0);B=A/norms;d=B.T@u
 if d.max()<=0:
  k=int(d.argmax());w=np.eye(B.shape[1])[k]
 else:
  w=nnls(B,u)[0];assert np.linalg.norm(B@w)>0
 v=B@w;value=float(u@v/np.linalg.norm(v));alt=[]
 for n in range(1,B.shape[1]+1):
  for subset in itertools.combinations(range(B.shape[1]),n):
   Q=B[:,subset];x=np.linalg.lstsq(Q,u,rcond=None)[0]
   if min(x)>=-1e-10 and np.linalg.norm(Q@x)>1e-12:alt.append(float(u@(Q@x)/np.linalg.norm(Q@x)))
 alt+=list(d);assert abs(max(alt)-value)<1e-9;qa['nnls_face_checks']+=1
 orig=w/norms;orig=orig/orig.sum();check=float(u@(A@orig)/np.linalg.norm(A@orig));assert abs(check-value)<1e-10
 return value,orig

def assoc(name,rows,targets,modes):
 Y=np.array([[float(r[k]) for k in ['MS','Fe']+targets] for r in rows]);N=len(rows);groups=sorted({r['group'] for r in rows});G=np.array([[float(r['group']==g) for g in groups] for r in rows]);
 for mode in modes:
  Z=G if 'group' in mode else np.ones((N,1));Z=np.column_stack([Z,Y[:,1]/np.std(Y[:,1])]) if 'Fe' in mode else Z
  residual=Y-Z@np.linalg.lstsq(Z,Y,rcond=None)[0];u=residual[:,0];A=residual[:,2:]
  if np.linalg.matrix_rank(A)<len(targets) or np.linalg.norm(u)<1e-10:
   qa['association_rank_or_norm_hold']+=1;continue
  hi,wh=extreme(u,A);lo,wl=extreme(-u,A);lo=-lo;eq=float(u@A.sum(axis=1)/(np.linalg.norm(u)*np.linalg.norm(A.sum(axis=1))));assert lo-1e-10<=eq<=hi+1e-10
  cr.append({'frame':name,'N':N,'groups':len(groups),'targets':'+'.join(targets),'mode':mode,'min':lo,'max':hi,'equal_mixture':eq,'min_weights':';'.join(f'{x:.12g}' for x in wl),'max_weights':';'.join(f'{x:.12g}' for x in wh)})
  for i,t in enumerate(targets):
   r=float(u@A[:,i]/(np.linalg.norm(u)*np.linalg.norm(A[:,i])));assert lo-1e-9<=r<=hi+1e-9;endpoints.append({'frame':name,'N':N,'mode':mode,'target':t,'r':r})
for name,rows,ts in [('Whidbey219',W,N4),('Whidbey217_strict',ws,N4),('Deliktas96_MnZn',dm,N2)]:
 assoc(name,rows,ts,['raw','Fe','group','group_Fe'])
for name,rows,ts in [('Whidbey',W,N4),('Deliktas_MnZn',dm,N2)]:
 for group in sorted({r['group'] for r in rows}):
  sub=[r for r in rows if r['group']==group];assoc(name+'_'+group,sub,ts,['raw','Fe'])
write('mixture_ranges.csv',cr);write('endpoint_correlations.csv',endpoints)
summary=[]
for (frame,aux),rr in itertools.groupby(sorted([r for r in vr if not r['reverse_ties']],key=lambda r:(r['frame'],r['aux'])),key=lambda r:(r['frame'],r['aux'])):
 rr=list(rr);r=rr[0];summary.append({'frame':frame,'aux':aux,'N':r['N'],'budget':r['budget'],'geometry':[r['N1'],r['N2'],r['b1'],r['b2']],'cap':r['cap_exact'],'gate5':r['gate5'],'gains':{x['target']:round(x['gain_pct'],6) for x in rr},'mean_gain':round(statistics.mean(x['gain_pct'] for x in rr),6)})
qaout={'source':{'Whidbey':{'XRF_rows':len(W),'distinct_source_names':len(W),'missing_reading_number_rows':counts[''],'duplicate_nonblank_reading_numbers':0,'strict_rows':len(ws),'group_counts':dict(collections.Counter(r['group'] for r in W)),'2sigma_lower_below_zero':{m:sum(r[m+'_2sigma'] is not None and r[m]<r[m+'_2sigma'] for r in W) for m in metals}},'Deliktas':{'matched':len(D),'MnZn':len(dm),'nonnegative_numeric':{m:sum(r[m] is not None for r in D) for m in metals},'group_counts':dict(collections.Counter(r['group'] for r in D))},'Arapli':{'lab':len(ll),'xrf':len(cc),'missing_id':sorted(set(ll)-set(cc)),'counts':ara_counts}},'checks':dict(qa),'variance_rows':len(vr),'correlation_rows':len(cr),'summary':summary}
(OUT/'summary.json').write_text(json.dumps(qaout,indent=2)+'\n');print(json.dumps({k:v for k,v in qaout.items() if k!='summary'},indent=2));print('PRIMARY');print(*[r for r in summary if r['frame'] in ['Whidbey219','Whidbey217_strict','Deliktas107_Zn','Deliktas96_MnZn']],sep='\n');print('MIXTURES');print(*[r for r in cr if r['frame'] in ['Whidbey219','Whidbey217_strict','Deliktas96_MnZn']],sep='\n')
