from pathlib import Path
from fractions import Fraction as F
import csv,io,zipfile,hashlib,json,itertools,collections,math
P=Path(__file__).resolve().parent; OUT=P/'outputs'; OUT.mkdir(exist_ok=True)
raw=(P.parent/'inputs'/'McKenzie-etal_2024.zip').read_bytes()
assert hashlib.sha256(raw).hexdigest()=='2e80c21d2162b9c87e7226e7d4088166d07d50fbf460ac4495aca20da55b9a00'
old_bytes=(P.parent/'inputs'/'whidbey_points.csv').read_bytes()
assert hashlib.sha256(old_bytes).hexdigest()=='73be53d26487f62a562b4202aed3b6b31d5403f804cfe048750b72d9c17c7fb5'
prior_bytes=(P.parent/'inputs'/'pooled_nominal_reference.csv').read_bytes()
assert hashlib.sha256(prior_bytes).hexdigest()=='e38747fe0e4092d8dadc4d07930a22c1ce67ca242ab350683bc9d8ba76246124'
joint_bytes=(P.parent/'joint'/'JOINT_CORRELATION.csv').read_bytes()
assert hashlib.sha256(joint_bytes).hexdigest()=='f8844148bf99a8872d9fdd77a0b47a64cf8b33a2ad0bfffc5237108ff6915c7a'
old=list(csv.DictReader(io.StringIO(old_bytes.decode())))
prior=list(csv.DictReader(io.StringIO(prior_bytes.decode())))
assert hashlib.sha256(raw).hexdigest()=='2e80c21d2162b9c87e7226e7d4088166d07d50fbf460ac4495aca20da55b9a00'
metals=['Mn','Cu','Ni','Zn']; fields=['MS']+metals+[m+'_2sigma' for m in metals]; qa=collections.Counter(); rows=[]
with zipfile.ZipFile(io.BytesIO(raw)) as z:
 for f in sorted(z.namelist()):
  if '_XRF_' not in f: continue
  g=f.split('_')[-1].split('.')[0]
  for r in csv.DictReader(io.StringIO(z.read(f).decode('utf-8-sig').split('*/',1)[1].strip()),delimiter='\t'):
   assert r['Sigma']=='2' and r['Unit']=='ppm' and r['Material (Mode)']=='Soils'
   d={'id':g+'|'+r['Name (Old name)'],'reading':r['No (Reading No)'],'MS':F(r['MAGS [SI] (Low frequency)'])}
   for m in metals: d[m]=F(r[m+' [mg/kg]']); d[m+'_2sigma']=F(r[m+' std dev [±] (2-Sigma)'])
   assert all(d[x]>=0 for x in fields); rows.append(d)
assert len(rows)==len(old)==len({r['id'] for r in rows})==219
old={r['id']:r for r in old}
for r in rows:
 assert r['reading']==old[r['id']]['reading']
 for f in fields: assert r[f]==F(old[r['id']][f]); qa['raw_point_field_matches']+=1
assert sum(bool(r['reading']) for r in rows)==217
SCALE=40000

def sse(v):
 n=len(v); s=sum(v); return (n*sum(x*x for x in v)-s*s)/F(n)
def stats(v): return sum(v),sse(v)
def root_piece(L,U,mode):
 # Derivative divided by two: a*t-b. Integer doubled breakpoints avoid rounding.
 n=len(L); events=collections.defaultdict(list)
 if mode=='min':
  a=n;b=sum(L)
  for l,u in zip(L,U):events[2*l].append((-1,-l));events[2*u].append((1,u))
 else:
  a=n;b=sum(U)
  for l,u in zip(L,U):events[l+u].append((0,l-u))
 prev=None
 for x2,ev in sorted(events.items()):
  if a and (prev is None or 2*b>=a*prev) and 2*b<=a*x2:return F(b,a)
  if not a and b==0:return F(x2 if prev is None else prev,2)
  dl=a*x2-2*b
  for da,db in ev:a+=da;b+=db
  if dl<=0<=a*x2-2*b:return F(x2,2)
  prev=x2
 return F(b,a) if a else F(prev,2)

def group(v,L,U):
 tl=root_piece(L,U,'min');th=root_piece(L,U,'max'); n=len(v)
 near=[min(u,max(l,tl)) for l,u in zip(L,U)]
 assert sum(near)==n*tl
 low=sse(near); high=sum(max((l-th)**2,(u-th)**2) for l,u in zip(L,U))
 far=[l if abs(l-th)>=abs(u-th) else u for l,u in zip(L,U)]
 # Check optimum of upper-center convex objective by one-sided subgradients.
 left=sum((th-u if 2*th<=l+u else th-l) for l,u in zip(L,U))
 right=sum((th-u if 2*th<l+u else th-l) for l,u in zip(L,U))
 assert left<=0<=right
 cand=[stats(x) for x in [v,L,U,far,near]]
 assert 0<=low<=cand[0][1]<=high
 return low,high,sum(L),sum(U),cand,tl,th

def coeff(N,b,h,a):return F((N-1)*h*(h-a)*b,(h-1)*N*a*(N-b))
def pq(x,y,d):
 s=x+y+d
 if not s:return None
 p=x/s;q=y/s; den=math.lcm(p.denominator,q.denominator)
 return int(p*den),int(q*den),den

def pairs(A,B,h,N):
 h2=N-h; dlo=F(A[2],h)-F(B[3],h2);dhi=F(A[3],h)-F(B[2],h2)
 D=F(h*h2,N)*(0 if dlo<=0<=dhi else min(dlo*dlo,dhi*dhi))
 corners=[pq(x,y,D) for x,y in itertools.product(A[:2],B[:2])];corners=[p for p in corners if p is not None]
 if not corners or (A[0]==0 and B[0]==0 and D==0):corners.extend([(1,0,1),(0,1,1)])
 witness=[]
 for i,((s,x),(t,y)) in enumerate(itertools.product(A[4],B[4])):
  d=F(h*h2,N)*(F(s,h)-F(t,h2))**2; p=pq(x,y,d)
  if p is not None:witness.append((*p,i))
 assert witness
 return corners,witness

def mx(c1,c2,points):
 den=math.lcm(c1.denominator,c2.denominator);a=int(c1*den);b=int(c2*den);bn=-1;bd=1;idx=-1
 for i,row in enumerate(points):
  x,y,d=row[:3]; n=a*x+b*y
  if n*bd>bn*d:bn=n;bd=d;idx=i
 return F(bn,bd*den),idx

def obj(v,alpha,mode):
 s=sorted(v);q=(1-alpha)/8
 if mode=='equal':return sum(s)/4
 if mode=='fuzzy':return (F(1,4)-q)*sum(s[:2])+(F(1,4)+q)*sum(s[2:])
 return s[-1]
def wr(name,rows):
 with (OUT/name).open('w',encoding='utf-8',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
allrows=[];summary=[];cert=[];geometry=[];modes=['equal','fuzzy','worst_endpoint'];alphas=list(map(F,['0','1/4','1/2','3/4','1']))
for frame,rr in [('Whidbey219',rows),('Whidbey217_strict',[r for r in rows if r['reading']])]:
 N=len(rr);b=N//2;designs=[]
 for h in range(2,N-1):
  for a in range(2,b-1):
   if a>h or b-a>N-h:continue
   c1=coeff(N,b,h,a);c2=coeff(N,b,N-h,b-a);g=max(c1,c2);qa['feasible_geometry']+=1
   if g<=F(105,100):designs.append((h,a,g,c1,c2))
 inc=min(designs,key=lambda x:(x[2],abs(2*x[0]-N),x[0],x[1]));assert inc[:2]==(56,28)
 for h,a,g,c1,c2 in designs:geometry.append(dict(frame=frame,N=N,budget=b,h=h,a=a,cap=str(g)))
 for rev in [False,True]:
  order=sorted(sorted(rr,key=lambda r:r['id'],reverse=rev),key=lambda r:r['MS']);cache={}
  for K in [1,2]:
   for alpha in alphas:
    k=K*(1-alpha)
    if k not in cache:
     pre={}
     for m in metals:
      v=[r[m]*SCALE for r in order];e=[r[m+'_2sigma']*SCALE*k for r in order];assert all(x.denominator==1 for x in v+e)
      v=list(map(int,v));e=list(map(int,e));L=[max(0,x-d) for x,d in zip(v,e)];U=[x+d for x,d in zip(v,e)]
      tl=root_piece(L,U,'min');near=[min(u,max(l,tl)) for l,u in zip(L,U)];assert sum(near)==N*tl and sse(near)>0;qa['positive_global_denominator']+=1
      for h in sorted({x[0] for x in designs}):
       A=group(v[:h],L[:h],U[:h]);B=group(v[h:],L[h:],U[h:]);pre[h,m]=pairs(A,B,h,N)
       cert.append(dict(frame=frame,reverse_ties=rev,k=str(k),h=h,target=m,A_min=str(A[0]),A_max=str(A[1]),B_min=str(B[0]),B_max=str(B[1]),A_tlo=str(A[5]),A_thi=str(A[6]),B_tlo=str(B[5]),B_thi=str(B[6]),A_sumL=A[2],A_sumU=A[3],B_sumL=B[2],B_sumU=B[3]))
     cache[k]=pre
    pre=cache[k];settings=[]
    for h,a,g,c1,c2 in designs:
     lo=[];hi=[];row=dict(frame=frame,N=N,budget=b,reverse_ties=rev,K=K,alpha=str(alpha),h=h,a=a,cap=str(g),design='MS')
     for m in metals:
      p,w=pre[h,m];l,ix=mx(c1,c2,w);u=min(g,mx(c1,c2,p)[0]);assert 0<=l<=u<=g
      if alpha==1:
       assert l==u
       if (h,a)==inc[:2]:
        r=next(r for r in prior if r['frame']==frame and r['aux']=='MS' and r['reverse_ties']==str(rev) and r['target']==m)
        assert l==F(r['ratio_exact']);qa['parent_nominal_parity']+=1
      lo.append(l);hi.append(u);qa['target_bound_checks']+=1;row[m+'_lower_worst']=str(l);row[m+'_upper_worst']=str(u);row[m+'_witness']=str(w[ix][3])
     for mode in modes:row[mode+'_lower']=str(obj(lo,alpha,mode));row[mode+'_upper']=str(obj(hi,alpha,mode))
     settings.append(row)
    sr={k:'1' for k in settings[0]};sr.update(frame=frame,N=N,budget=b,reverse_ties=rev,K=K,alpha=str(alpha),h=0,a=0,cap='1',design='SRS');sr.update({m+'_witness':'' for m in metals});settings.append(sr)
    for mode in modes:
     l=min(F(r[mode+'_lower']) for r in settings);u=min(F(r[mode+'_upper']) for r in settings);best=min(settings,key=lambda r:(F(r[mode+'_upper']),r['design']!='SRS',F(r['cap']),r['h'],r['a']));ir=next(r for r in settings if (r['h'],r['a'])==inc[:2]);assert l<=u<=1
     summary.append(dict(frame=frame,reverse_ties=rev,K=K,alpha=str(alpha),objective=mode,candidate_count=len(settings),best=best['design'],h=best['h'],a=best['a'],minimax_lower=str(l),minimax_upper=str(u),lower_float=f'{float(l):.12f}',upper_float=f'{float(u):.12f}',incumbent_lower=f'{float(F(ir[mode+"_lower"])):.12f}',incumbent_upper=f'{float(F(ir[mode+"_upper"])):.12f}',exact_minimax=l==u,all_MS_certified_better=sum(F(r[mode+'_upper'])<1 for r in settings if r['design']=='MS')))
    allrows.extend(settings);print(frame,rev,K,alpha,[(r['objective'],r['best'],r['h'],r['a'],r['lower_float'],r['upper_float']) for r in summary[-3:]],flush=True)
wr('candidate_bounds.csv',allrows);wr('decision_summary.csv',summary);wr('stratum_certificates.csv',cert);wr('eligible_geometry.csv',geometry)
(OUT/'QA.json').write_text(json.dumps(dict(qa=qa,design_rows=len(allrows),summary_rows=len(summary),stratum_certificates=len(cert),eligible_geometries=len(geometry)),indent=2)+'\n')
