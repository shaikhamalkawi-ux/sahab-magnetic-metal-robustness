import hashlib
"""Separate exact verifier: no imports from the primary transfer or parent mathematics.
Uses the archived derived table, direct variance identity, and bisection over convex
subgradients at breakpoints. Validates all candidate bounds and policy decisions.
"""
from pathlib import Path
from fractions import Fraction as F
from itertools import combinations,product
from collections import Counter,defaultdict
import csv,io,zipfile,hashlib,json,math
P=Path(__file__).resolve().parent; O=P/'outputs'; C=Counter(); metals=['Mn','Cu','Ni','Zn'];pols=['SRS']+[str(F(i,20)) for i in range(2,19)]
old_bytes=(P.parent/'inputs'/'whidbey_points.csv').read_bytes()
assert hashlib.sha256(old_bytes).hexdigest()=='73be53d26487f62a562b4202aed3b6b31d5403f804cfe048750b72d9c17c7fb5'
rows=list(csv.DictReader(io.StringIO(old_bytes.decode())))
assert len(rows)==219 and len({r['id'] for r in rows})==219

def read(n):
 with (O/n).open() as f:return list(csv.DictReader(f))
def ss(v):
 s=sum(v);return sum(x*x for x in v)-s*s/len(v)
def center(L,U,mode):
 # Direct derivative evaluation at sorted breakpoints, no derivative sweep.
 pts=sorted(set(L+U if mode=='near' else [(l+u)/2 for l,u in zip(L,U)]))
 if mode=='near':
  def deriv(t,side):return sum(t-max(l,min(u,t)) for l,u in zip(L,U))
 else:
  def deriv(t,side):return sum(t-(u if 2*t<l+u or (2*t==l+u and side=='left') else l) for l,u in zip(L,U))
 a,b=0,len(pts)-1
 while a<b:
  j=(a+b)//2
  if deriv(pts[j],'right')>=0:b=j
  else:a=j+1
 t=pts[a]
 if deriv(t,'left')<=0<=deriv(t,'right'):return t
 assert a>0
 x=pts[a-1];dx=deriv(x,'right');dy=deriv(t,'left');assert dx<0<dy
 v=x-dx*(t-x)/(dy-dx);assert deriv(v,'left')==deriv(v,'right')==0
 return v

def stratum(v,L,U):
 t=center(L,U,'near');z=center(L,U,'far');near=[max(l,min(u,t)) for l,u in zip(L,U)];far=[l if abs(l-z)>=abs(u-z) else u for l,u in zip(L,U)]
 assert sum(near)==len(v)*t
 lo=ss(near);hi=sum(max((l-z)**2,(u-z)**2) for l,u in zip(L,U));assert lo<=ss(v)<=hi
 C['stratum_recomputed']+=1
 return lo,hi,[v,L,U,far,near]

def ratio(v1,v2,g1,g2):
 s=ss(v1+v2)
 if s==0:return None
 return (g1*ss(v1)+g2*ss(v2))/s

def geo(N):
 b=N//2;res={};base=(F(1,b)-F(1,N))/(N-1);minimum=max(2,(N+9)//10)
 for h in range(minimum,N-minimum+1):
  for a in range(max(2,b-(N-h)),min(h,b-2)+1):
   g1=F(h,N)**2*(F(1,a)-F(1,h))/(h-1)/base;g2=F(N-h,N)**2*(F(1,b-a)-F(1,N-h))/(N-h-1)/base
   if max(g1,g2)<=F(21,20):res[h,a]=(g1,g2)
 return res

def key(r):return (r['frame'],r['reverse'],r['K'],r['alpha'],r.get('site',r.get('held')))
sitecache={};bounds={};allrows=read('candidate_site_bounds.csv')
for r in allrows:
 k=key(r);frame,rev,K,alpha,site=k;alpha=F(alpha);rad=int(K)*(1-alpha);p=r['policy'];h=int(r['h']);a=int(r['a']);N=int(r['N']);budget=int(r['budget'])
 if k not in sitecache:
  rr=[x for x in rows if x['group']==site and (frame=='219' or x['reading'])]
  rr=sorted(sorted(rr,key=lambda x:x['id'],reverse=rev=='True'),key=lambda x:F(x['MS']));assert len(rr)==N
  g=geo(N);arrays={};cache={}
  for m in metals:
   y=[F(x[m]) for x in rr];u=[rad*F(x[m+'_2sigma']) for x in rr];L=[max(F(0),v-e) for v,e in zip(y,u)];U=[v+e for v,e in zip(y,u)];t=center(L,U,'near');assert ss([max(l,min(v,t)) for l,v in zip(L,U)])>0;C['positive_denominators']+=1;arrays[m]=(y,L,U)
  sitecache[k]=(g,arrays,cache)
 g,arrays,cache=sitecache[k];assert len(g)==int(r['eligible_geometry']) and budget==N//2
 if p=='SRS' or not g:want=(0,0)
 elif p=='geometry':want=min(g,key=lambda ha:(max(g[ha]),abs(2*ha[0]-N),*ha))
 else:want=min(g,key=lambda ha:(abs(F(ha[0],N)-F(p)),max(g[ha]),*ha))
 assert (h,a)==want;C['geometry_policy_checks']+=1
 cap=max(g[h,a]) if h else F(1);assert cap==F(r['cap']);vs=[]
 for m in metals:
  if not h:lo=hi=F(1);assert int(r[m+'_witness'])==-1
  else:
   g1,g2=g[h,a]
   if (m,h) not in cache:
    y,L,U=arrays[m];A=stratum(y[:h],L[:h],U[:h]);B=stratum(y[h:],L[h:],U[h:]);d1=sum(L[:h])/h-sum(U[h:])/(N-h);d2=sum(U[:h])/h-sum(L[h:])/(N-h);D=F(h*(N-h),N)*(0 if d1<=0<=d2 else min(d1*d1,d2*d2));cache[m,h]=(A,B,D)
   A,B,D=cache[m,h];wr=[ratio(x,y,g1,g2) for x,y in product(A[2],B[2])];lo=max(v for v in wr if v is not None);assert wr[int(r[m+'_witness'])]==lo
   if A[0]==B[0]==D==0:hi=cap
   else:hi=min(cap,max((g1*x+g2*y)/(x+y+D) for x,y in product(A[:2],B[:2]) if x+y+D>0))
  assert lo==F(r[m+'_lo']) and hi==F(r[m+'_hi']) and lo<=hi<=cap;C['exact_endpoint_bounds']+=1;vs.append((lo,hi))
 d=(1-alpha)/8
 for i,tag in enumerate(['lo','hi']):
  v=[x[i] for x in vs];worst=max(sum((F(1,4)+d if j in inds else F(1,4)-d)*v[j] for j in range(4)) for inds in combinations(range(4),2));assert (sum(v)/4,worst,max(v))==tuple(F(r[t+'_'+tag]) for t in ['equal','fuzzy','worst_endpoint']);C['objective_bounds']+=3
 assert (k,p) not in bounds;bounds[k,p]=r
assert len(bounds)==2128
# Independent selection from six named training sites; full ledger and deterministic tie rule.
groups=defaultdict(list)
for r in read('training_ledger.csv'):
 k=key(r);frame,rev,K,a,held=k;rule=r['rule'];p=r['policy'];sites=sorted({x['group'] for x in rows}-{held});assert '|'.join(sites)==r['train_sites']
 kk=(frame,rev,'1','1') if rule=='nominal' else (frame,rev,K,a)
 metric={'robust':'fuzzy_hi','nominal':'equal_hi','worst_metal':'worst_endpoint_hi'}[rule];v=sum(F(bounds[kk+(s,),p][metric]) for s in sites)/6;assert v==F(r['train_score']);groups[k,rule].append((p,v,r['selected']=='True'));C['training_scores']+=1
sel={}
for k,v in groups.items():
 assert {p for p,_,_ in v}==set(pols) and len(v)==len(pols)
 best=min(v,key=lambda x:(x[1],x[0]!='SRS',F(x[0]) if x[0]!='SRS' else 0))[0];assert [p for p,_,s in v if s]==[best];sel[k]=best;C['training_selections']+=1
sums=defaultdict(list)
for r in read('heldout_results.csv'):
 k=key(r);frame,rev,K,a,held=k;rule=r['rule'];p=sel[k,rule] if (k,rule) in sel else {'SRS':'SRS','geometry':'geometry','median':'1/2'}[rule];assert p==r['policy'];b=bounds[k,p]
 for f in b:
  if f not in ['site']:assert b[f]==r[f]
 lo=F(r['fuzzy_lo']);hi=F(r['fuzzy_hi']);nom=F(bounds[(frame,rev,'1','1',held),p]['equal_hi']);status='SRS' if int(r['h'])==0 else 'CERTIFIED_GAIN' if hi<1 else 'WITNESSED_LOSS' if lo>1 else 'UNRESOLVED';assert r['status']==status
 for tag,val in [('nominal_gain_pct',100*(1-nom)),('guaranteed_gain_pct',100*(1-hi)),('witness_gain_pct',100*(1-lo))]:assert abs(float(r[tag])-float(val))<1e-12
 sums[k[:4]+(rule,)].append(r);C['heldout_rows']+=1
for r in read('summary.csv'):
 k=key(r)[:4]+(r['rule'],);g=sums[k];assert len(g)==7
 for tag,val in [('sites',7),('magnetic',sum(int(x['h'])>0 for x in g)),('certified',sum(x['status']=='CERTIFIED_GAIN' for x in g)),('witnessed_loss',sum(x['status']=='WITNESSED_LOSS' for x in g)),('unresolved',sum(x['status']=='UNRESOLVED' for x in g)),('srs',sum(x['status']=='SRS' for x in g))]:assert int(r[tag])==val
 for tag,val in [('nominal_mean_gain_pct',sum(float(x['nominal_gain_pct']) for x in g)/7),('nominal_worst_gain_pct',min(float(x['nominal_gain_pct']) for x in g)),('certified_mean_gain_pct',sum(float(x['guaranteed_gain_pct']) for x in g)/7),('worst_site_guaranteed_gain_pct',min(float(x['guaranteed_gain_pct']) for x in g)),('worst_metal_upper_max',max(float(F(x['worst_endpoint_hi'])) for x in g))]:assert abs(float(r[tag])-val)<1e-12
 C['summary_rows']+=1
(O/'INDEPENDENT_QA.json').write_text(json.dumps(dict(status='PASS',counts=C),indent=2)+'\n');print(C)
