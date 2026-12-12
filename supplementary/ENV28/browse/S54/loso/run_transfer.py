from pathlib import Path
from fractions import Fraction as F
import csv,io,zipfile,hashlib,json,itertools,collections,math
from parent_math import sse,group,coeff,pairs,mx,obj,root_piece
P=Path(__file__).resolve().parent;O=P/'outputs';O.mkdir(exist_ok=True)
METALS=['Mn','Cu','Ni','Zn'];Q=[F(i,20) for i in range(2,19)];POL=['SRS']+[str(q) for q in Q]; SETTINGS=[(1,F(0)),(2,F(0)),(1,F(1,2)),(1,F(1))];QA=collections.Counter()
raw=(P.parent/'inputs'/'McKenzie-etal_2024.zip').read_bytes()
assert hashlib.sha256(raw).hexdigest()=='2e80c21d2162b9c87e7226e7d4088166d07d50fbf460ac4495aca20da55b9a00'
old_bytes=(P.parent/'inputs'/'whidbey_points.csv').read_bytes()
assert hashlib.sha256(old_bytes).hexdigest()=='73be53d26487f62a562b4202aed3b6b31d5403f804cfe048750b72d9c17c7fb5'
QA['curated_input_files']=2
orig=list(csv.DictReader(io.StringIO(old_bytes.decode())))
assert hashlib.sha256(raw).hexdigest()=='2e80c21d2162b9c87e7226e7d4088166d07d50fbf460ac4495aca20da55b9a00'
old={r['id']:r for r in orig};rows=[]
with zipfile.ZipFile(io.BytesIO(raw)) as z:
 for f in sorted(z.namelist()):
  if '_XRF_' not in f:continue
  site=f.split('_')[-1].split('.')[0]
  for r in csv.DictReader(io.StringIO(z.read(f).decode('utf-8-sig').split('*/',1)[1].strip()),delimiter='\t'):
   assert r['Sigma']=='2' and r['Unit']=='ppm' and r['Material (Mode)']=='Soils'
   d={'id':site+'|'+r['Name (Old name)'],'site':site,'reading':r['No (Reading No)'],'MS':F(r['MAGS [SI] (Low frequency)'])}
   for m in METALS:d[m]=F(r[m+' [mg/kg]']);d[m+'_2sigma']=F(r[m+' std dev [±] (2-Sigma)'])
   assert d['reading']==old[d['id']]['reading'] and site==old[d['id']]['group']
   for field in ['MS']+METALS+[m+'_2sigma' for m in METALS]:assert d[field]==F(old[d['id']][field]) and d[field]>=0;QA['source_field_matches']+=1
   rows.append(d)
assert len(rows)==len({r['id'] for r in rows})==219

def geom(N):
 b=N//2;g=[];minimum=max(2,math.ceil(N/10))
 for h in range(minimum,N-minimum+1):
  for a in range(2,b-1):
   if a>h or b-a>N-h:continue
   c1=coeff(N,b,h,a);c2=coeff(N,b,N-h,b-a);cap=max(c1,c2)
   if cap<=F(21,20):g.append((h,a,cap,c1,c2))
 return g

def choose(N,pol,g):
 if pol=='SRS' or not g:return (0,0,F(1),F(1),F(1))
 if pol=='geometry':return min(g,key=lambda x:(x[2],abs(2*x[0]-N),x[0],x[1]))
 q=F(pol);return min(g,key=lambda x:(abs(F(x[0],N)-q),x[2],x[0],x[1]))

def calc(rr,rev,K,alpha):
 N=len(rr);b=N//2;g=geom(N);order=sorted(sorted(rr,key=lambda r:r['id'],reverse=rev),key=lambda r:r['MS']);k=K*(1-alpha);out={}; designs={p:choose(N,p,g) for p in POL+['geometry']};unique=set(designs.values());cache={}
 for m in METALS:
  v=[r[m]*40000 for r in order];e=[r[m+'_2sigma']*40000*k for r in order];assert all(x.denominator==1 for x in v+e);v=list(map(int,v));e=list(map(int,e));L=[max(0,x-d) for x,d in zip(v,e)];U=[x+d for x,d in zip(v,e)];t=root_piece(L,U,'min');assert sse([min(u,max(l,t)) for l,u in zip(L,U)])>0;QA['positive_denominators']+=1
  for h in {x[0] for x in unique if x[0]}:
   A=group(v[:h],L[:h],U[:h]);B=group(v[h:],L[h:],U[h:]);cache[m,h]=pairs(A,B,h,N)
 for p,(h,a,cap,c1,c2) in designs.items():
  r=dict(N=N,budget=b,policy=p,h=h,a=a,cap=str(cap),eligible_geometry=len(g));lo=[];hi=[]
  for m in METALS:
   if h:
    corners,witnesses=cache[m,h];l,i=mx(c1,c2,witnesses);u=min(cap,mx(c1,c2,corners)[0]);w=witnesses[i][3]
   else:l=u=F(1);w=-1
   assert 0<=l<=u<=cap
   if alpha==1:assert l==u
   lo.append(l);hi.append(u);r.update({m+'_lo':str(l),m+'_hi':str(u),m+'_witness':w});QA['target_bounds']+=1
  for mode in ['equal','fuzzy','worst_endpoint']:r[mode+'_lo']=str(obj(lo,alpha,mode));r[mode+'_hi']=str(obj(hi,alpha,mode))
  out[p]=r
 return out

def learn(train,mode):
 assert len(train)==6
 scores={p:sum(F(t[p][mode+'_hi']) for t in train.values())/len(train) for p in POL}
 return min(POL,key=lambda p:(scores[p],p!='SRS',F(p) if p!='SRS' else 0)),scores

def write(name,rs):
 with (O/name).open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=list(rs[0]));w.writeheader();w.writerows(rs)
allcand=[];folds=[];training=[]
for frame,rr in [('219',rows),('217',[r for r in rows if r['reading']])]:
 sites={s:[r for r in rr if r['site']==s] for s in sorted({r['site'] for r in rr})};assert len(sites)==7
 for rev in [False,True]:
  tables={}
  for K,alpha in SETTINGS:
   tables[K,alpha]={s:calc(v,rev,K,alpha) for s,v in sites.items()}
   for s,t in tables[K,alpha].items():
    allcand.extend(dict(frame=frame,reverse=rev,K=K,alpha=str(alpha),site=s,**r) for r in t.values())
  nominal=tables[1,F(1)]
  for K,alpha in SETTINGS:
   table=tables[K,alpha]
   for held in sites:
    train={s:t for s,t in table.items() if s!=held};nt={s:t for s,t in nominal.items() if s!=held};assert held not in train and held not in nt
    rules={}
    for name,tt,mode in [('robust',train,'fuzzy'),('nominal',nt,'equal'),('worst_metal',train,'worst_endpoint')]:
     selected,scores=learn(tt,mode);rules[name]=selected
     for p,score in scores.items():training.append(dict(frame=frame,reverse=rev,K=K,alpha=str(alpha),held=held,rule=name,policy=p,train_sites='|'.join(sorted(tt)),train_score=str(score),selected=p==selected))
    rules.update(geometry='geometry',median='1/2',SRS='SRS')
    for name,p in rules.items():
     r=table[held][p];n=nominal[held][p];lo=F(r['fuzzy_lo']);hi=F(r['fuzzy_hi']);folds.append(dict(frame=frame,reverse=rev,K=K,alpha=str(alpha),held=held,rule=name,**r,nominal_gain_pct=float(100*(1-F(n['equal_hi']))),guaranteed_gain_pct=float(100*(1-hi)),witness_gain_pct=float(100*(1-lo)),status='SRS' if r['h']==0 else 'CERTIFIED_GAIN' if hi<1 else 'WITNESSED_LOSS' if lo>1 else 'UNRESOLVED'))
     QA['fold_evaluations']+=1
write('candidate_site_bounds.csv',allcand);write('training_ledger.csv',training);write('heldout_results.csv',folds)
summary=[]
for key,gg in itertools.groupby(sorted(folds,key=lambda r:(r['frame'],r['reverse'],r['K'],r['alpha'],r['rule'])),key=lambda r:(r['frame'],r['reverse'],r['K'],r['alpha'],r['rule'])):
 g=list(gg);assert len(g)==7
 summary.append(dict(zip(['frame','reverse','K','alpha','rule'],key),sites=7,magnetic=sum(r['h']!=0 for r in g),certified=sum(r['status']=='CERTIFIED_GAIN' for r in g),witnessed_loss=sum(r['status']=='WITNESSED_LOSS' for r in g),unresolved=sum(r['status']=='UNRESOLVED' for r in g),srs=sum(r['status']=='SRS' for r in g),nominal_mean_gain_pct=sum(r['nominal_gain_pct'] for r in g)/7,nominal_worst_gain_pct=min(r['nominal_gain_pct'] for r in g),certified_mean_gain_pct=sum(r['guaranteed_gain_pct'] for r in g)/7,worst_site_guaranteed_gain_pct=min(r['guaranteed_gain_pct'] for r in g),worst_metal_upper_max=float(max(F(r['worst_endpoint_hi']) for r in g))))
write('summary.csv',summary);(O/'QA.json').write_text(json.dumps(dict(status='PASS',counts=QA,candidates=len(allcand),training=len(training),folds=len(folds),summary=len(summary)),indent=2)+'\n')
for r in summary:
 if r['frame']=='219' and not r['reverse'] and r['alpha']=='0':print(r)
