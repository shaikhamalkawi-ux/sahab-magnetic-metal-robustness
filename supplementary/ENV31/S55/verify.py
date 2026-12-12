'''Standalone exact verifier. Does not import run.py, parent_math, scipy or numpy.
Verifies source joins, roster/geometry, parent bounds, rational tangent majorants,
feasible witnesses, aggregate weight objectives and threshold decisions.'''
from fractions import Fraction as F
from pathlib import Path
import csv, json, hashlib, zipfile, io, itertools, collections, math
P=Path(__file__).resolve().parent; I=P/'inputs'; O=P/'outputs'; SCALE=200000; METALS=['Mn','Cu','Ni','Zn']
def SSE(y):return sum(x*x for x in y)-sum(y)**2/F(len(y))
def avg(y):return sum(y)/F(len(y))
def B(y,h):return SSE(y)-SSE(y[:h])-SSE(y[h:])
def gcoef(N,b,n,a):return F(n*n,N*N)*(F(1,a)-F(1,n))/F(n-1)/((F(1,b)-F(1,N))/F(N-1))
def ratio(y,h,g):return (g[0]*SSE(y[:h])+g[1]*SSE(y[h:]))/SSE(y)
# Independent breakpoint enumeration, rather than inherited sweep.
def centers(L,U,mode):
 breaks=sorted(set(L+U) if mode=='near' else {F(l+u,2) for l,u in zip(L,U)})
 def grad(c,right):
  if mode=='near':return sum(c-min(u,max(l,c)) for l,u in zip(L,U))
  return sum(c-(u if (2*c<l+u if right else 2*c<=l+u) else l) for l,u in zip(L,U))
 # Monotone derivative and binary search of breakpoints (not the parent event sweep).
 i,j=0,len(breaks)-1
 while i<j:
  m=(i+j)//2
  if grad(breaks[m],True)>=0:j=m
  else:i=m+1
 c=breaks[i]
 if grad(c,False)>0:
  assert i>0; a=breaks[i-1];x=(a+c)/2
  vals=[(l if x<l else u if x>u else None) if mode=='near' else (u if 2*x<l+u else l) for l,u in zip(L,U)]
  fixed=[z for z in vals if z is not None];assert fixed;c=avg(fixed);assert a<=c<=breaks[i]
 assert grad(c,False)<=0<=grad(c,True)
 if mode=='near':loss=sum((c-min(u,max(l,c)))**2 for l,u in zip(L,U))
 else:loss=sum(max((c-l)**2,(c-u)**2) for l,u in zip(L,U))
 return c,loss
def parent_upper(L,U,h,g):
 n=len(L); bounds=[]
 for l,u in [(L[:h],U[:h]),(L[h:],U[h:])]:
  near,lo=centers(l,u,'near'); far,hi=centers(l,u,'far');bounds.append((lo,hi))
 a=avg(L[:h])-avg(U[h:]);b=avg(U[:h])-avg(L[h:]);D=F(h*(n-h),n)*(0 if a<=0<=b else min(a*a,b*b))
 if bounds[0][0]==bounds[1][0]==D==0:return max(g)
 return min(max(g),max((g[0]*x+g[1]*y)/(x+y+D) for x,y in itertools.product(*bounds) if x+y+D>0))

def tangent_independent(L,U,z,h,g,t):
 # Evaluate Q at its tangent-maximizing corner, then add the exact quadratic
 # curvature remainder. This avoids the integer numerator construction in run.py.
 p=[x-t for x in g]; ma=avg(z);gr=[]
 for j,(lo,up,zz) in enumerate([(L[:h],U[:h],z[:h]),(L[h:],U[h:],z[h:])]):
  mg=avg(zz)
  gr.extend(p[j]*(l+u-2*mg if p[j]>=0 else 2*(x-mg))-2*t*(mg-ma) for l,u,x in zip(lo,up,zz))
 corner=[F(u if d>0 else l) for l,u,d in zip(L,U,gr)];delta=[c-x for c,x in zip(corner,z)]
 # At a box corner every secant is exact.
 q=sum((g[j]-t)*SSE(corner[s]) for j,s in enumerate([slice(None,h),slice(h,None)]))-t*B(corner,h)
 rem=t*B(delta,h)
 for j,s in enumerate([slice(None,h),slice(h,None)]):
  d=delta[s];rem+=p[j]*len(d)*avg(d)**2 if p[j]>=0 else -p[j]*SSE(d)
 assert rem>=0
 return q+rem

def weight(v,mode):
 if mode=='equal':return sum(v)/4
 if mode=='worst_endpoint':return max(v)
 # Independently enumerate six vertices of W; two entries 3/8, two 1/8.
 return max(sum(x*(F(3,8) if j in p else F(1,8)) for j,x in enumerate(v)) for p in itertools.combinations(range(4),2))

def verify():
 pts=(I/'whidbey_points.csv').read_bytes();raw=(I/'McKenzie-etal_2024.zip').read_bytes()
 assert hashlib.sha256(pts).hexdigest()=='73be53d26487f62a562b4202aed3b6b31d5403f804cfe048750b72d9c17c7fb5'
 assert hashlib.sha256(raw).hexdigest()=='2e80c21d2162b9c87e7226e7d4088166d07d50fbf460ac4495aca20da55b9a00'
 by={r['id']:r for r in csv.DictReader(io.StringIO(pts.decode()))}; count=collections.Counter(); groups=collections.defaultdict(list); keys=set(); old_cache={}
 # Verify raw identities and numerical fields, including unused Fe anchors.
 with zipfile.ZipFile(io.BytesIO(raw)) as z:
  for f in z.namelist():
   if '_XRF_' not in f:continue
   site=f.split('_')[-1].split('.')[0]
   for r in csv.DictReader(io.StringIO(z.read(f).decode('utf-8-sig').split('*/',1)[1].strip()),delimiter='\t'):
    key=site+'|'+r['Name (Old name)']; q=by[key];assert key not in keys;keys.add(key);assert q['reading']==r['No (Reading No)'] and q['group']==site and r['Sigma']=='2' and r['Unit']=='ppm' and r['Material (Mode)']=='Soils'
    for a,b in [('MS','MAGS [SI] (Low frequency)')]+[(m,m+' [mg/kg]') for m in ['Fe']+METALS]+[(m+'_2sigma',m+' std dev [±] (2-Sigma)') for m in ['Fe']+METALS]:assert F(q[a])==F(r[b]);count['raw_matches']+=1
 assert len(keys)==219
 # Match frozen S54 selected designs and site policies.
 parent={(r['held'],r['rule']):r for r in csv.DictReader((I/'parent_heldout.csv').open()) if (r['frame'],r['reverse'],r['K'],r['alpha'])==('219','False','1','0')}
 for line in (O/'certificates.jsonl').open():
  r=json.loads(line);rho=F(r['rho']);m=r['metal'];N=r['N'];h=r['h'];a=r['a'];b=r['b'];ids=r['ids'];assert 0<=rho<=2 and m in METALS and len(ids)==len(set(ids))==N and b==N//2
  rr=list(by.values()) if r['scope']=='pooled219' else [q for q in by.values() if q['reading']] if r['scope']=='pooled217' else [q for q in by.values() if q['group']==r['scope']]
  order=sorted(sorted(rr,key=lambda q:q['id'],reverse=r['reverse']),key=lambda q:F(q['MS']));assert ids==[q['id'] for q in order]
  if not r['scope'].startswith('pooled'):
   p=parent[r['scope'],r['design']];assert (h,a)==(int(p['h']),int(p['a']))
  elif r['design'].startswith('S54-selected'):assert (h,a)==(139,69)
  elif r['design']=='geometry':assert (h,a)==(56,28)
  elif r['design']=='median':assert (h,a)==(109,54)
  elif r['design']=='SRS':assert (h,a)==(0,0)
  L=[max(F(0),(F(by[i][m])-rho*F(by[i][m+'_2sigma']))*SCALE) for i in ids];U=[(F(by[i][m])+rho*F(by[i][m+'_2sigma']))*SCALE for i in ids]
  assert max(L)>min(U);count['positive_denominators']+=1
  y=list(map(F,r['witness']));assert len(y)==N and all(l<=v<=u for l,v,u in zip(L,y,U));assert SSE(y)>0
  lo,hi,oldlo,oldhi=map(F,[r['lower'],r['upper'],r['old_lower'],r['old_upper']]);assert oldlo<=lo<=hi<=oldhi
  if h:
   assert 2<=a<=h and 2<=b-a<=N-h
   g=[gcoef(N,b,h,a),gcoef(N,b,N-h,b-a)];assert max(g)<=F(21,20)
   assert ratio(y,h,g)==lo
   # Exact independent parent upper verification for every unique case.
   key=(tuple(ids),rho,m,h,a)
   if key not in old_cache:old_cache[key]=parent_upper(L,U,h,g)
   assert oldhi==old_cache[key],(key,oldhi,old_cache[key]);count['parent_upper_checks']+=1
   if r['method']=='TANGENT':
    t=F(r['tangent_t']);z=[F(x,r['anchor_scale']) for x in r['anchor']];assert len(z)==N and t==hi and t>=0
    # Anchor need not be feasible for validity, but emitted anchors are inside the box.
    assert all(l<=x<=u for l,x,u in zip(L,z,U));exact=tangent_independent(L,U,z,h,g,t)
    assert exact==F(r['tangent_max']) and exact<=0;count['exact_tangent_certificates']+=1
   else:assert hi==oldhi and r['method']=='PARENT';count['inherited_upper_used']+=1
  else:assert (lo,hi,oldlo,oldhi)==(1,1,1,1) and r['method']=='SRS';count['srs']+=1
  # Nominal at radius zero must be exact, including all weight aggregations.
  v=[F(by[i][m])*SCALE for i in ids];assert F(r['nominal'])==(ratio(v,h,g) if h else 1)
  if rho==0:assert lo==hi==F(r['nominal']);count['point_cases_exact']+=1
  if hi<oldhi:count['upper_improved']+=1
  if lo>oldlo:count['lower_improved']+=1
  k=(r['scope'],r['design'],r['rho']);groups[k].append(r);count['endpoint_records']+=1
 for r in csv.DictReader((O/'objective_bounds.csv').open()):
  rr=groups[r['scope'],r['design'],r['rho']];assert len(rr)==4 and {q['metal'] for q in rr}==set(METALS)
  for field in ['old_lower','old_upper','lower','upper']:assert F(r[field])==weight([F(q[field]) for q in rr],r['objective'])
  count['objective_records']+=1
 assert count['endpoint_records']==708 and count['objective_records']==531 and len(groups)==177
 # Compare all frozen parent outputs at identical radius/weight setting where available.
 for r in parent.values():
  if r['rule'] not in ['robust','geometry','median','SRS']:continue
  rr=groups[r['held'],r['rule'],'1']
  for q in rr:
   assert F(q['old_lower'])==F(r[q['metal']+'_lo']) and F(q['old_upper'])==F(r[q['metal']+'_hi']);count['archived_site_endpoint_parity']+=1
 # Exhaustive finite-grid checks with direct SSE and all signs of coefficients.
 for L,U,h,b,a in [([0,1,3,4],[2,3,5,6],2,2,1),([0,0,1,3,5,6],[1,3,2,4,6,7],3,4,2),([1,2,3,4,7,8],[1,3,4,5,8,9],2,4,2)]:
  N=len(L);g=[gcoef(N,b,h,a),gcoef(N,b,N-h,b-a)];z=[F(l+u,2) for l,u in zip(L,U)];vals=[list({F(l),F(l+u,2),F(u)}) for l,u in zip(L,U)]
  for t in [F(0),min(g),sum(g)/2,max(g),max(g)+1]:
   bound=tangent_independent(L,U,z,h,g,t)
   for y in itertools.product(*vals):
    f=(g[0]-t)*SSE(y[:h])+(g[1]-t)*SSE(y[h:])-t*B(y,h);assert f<=bound;count['synthetic_grid_inequalities']+=1
 # Exact radius decision ledger. Nested sets with fixed W justify certified lower / witnessed upper radius.
 primary=sorted([r for r in csv.DictReader((O/'objective_bounds.csv').open()) if (r['scope'],r['design'],r['objective'])==('pooled219','S54-selected','fuzzy')],key=lambda r:F(r['rho']))
 assert [F(r['rho']) for r in primary]==[F(i,20) for i in range(41)]
 rad=[]
 for eta in [F(0),F(1,100),F(2,100),F(3,100)]:
  for name,lf,uf in [('S54-independent','old_lower','old_upper'),('coupled','lower','upper')]:
   T=1-eta;passed=[F(r['rho']) for r in primary if F(r[uf])<=T];failed=[F(r['rho']) for r in primary if F(r[lf])>T]
   assert not passed or not failed or max(passed)<min(failed)
   statuses=['CERTIFIED' if F(r[uf])<=T else 'WITNESS_FAIL' if F(r[lf])>T else 'UNRESOLVED' for r in primary]
   rad.append(dict(eta=str(eta),method=name,certified_radius=str(max(passed)) if passed else '',witness_failure_radius=str(min(failed)) if failed else '',status='EMPTY' if F(0) in failed else 'RIGHT_CENSORED' if passed and max(passed)==2 else 'BRACKET' if passed and failed else 'UNRESOLVED',certified=statuses.count('CERTIFIED'),witness_failed=statuses.count('WITNESS_FAIL'),unresolved=statuses.count('UNRESOLVED')))
 with (O/'radius_decisions.csv').open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=list(rad[0]));w.writeheader();w.writerows(rad)
 out=dict(status='PASS',**count,scope='Standalone exact verification of emitted bounds and witnesses, not independent human/lab validation. Old upper recomputed; inherited lower witness improvement checked and baseline site parity checked.')
 (O/'INDEPENDENT_QA.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
if __name__=='__main__':verify()
