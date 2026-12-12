import hashlib
"""Independent verification of exact certificates and feasible witnesses.
Uses retained parent point CSV, no imports from run_sampling. Direct finite-population
variance formula, subgradient verification of SSE bounds and linear inequalities.
"""
from pathlib import Path
import csv,io,zipfile,collections,itertools,json,math
from fractions import Fraction as F
P=Path(__file__).resolve().parent; O=P/'outputs'; metals=['Mn','Cu','Ni','Zn']; counts=collections.Counter()
old_bytes=(P.parent/'inputs'/'whidbey_points.csv').read_bytes()
assert hashlib.sha256(old_bytes).hexdigest()=='73be53d26487f62a562b4202aed3b6b31d5403f804cfe048750b72d9c17c7fb5'
rows=list(csv.DictReader(io.StringIO(old_bytes.decode())))
frames={'Whidbey219':rows,'Whidbey217_strict':[r for r in rows if r['reading']]}

def read(n):
 with (O/n).open() as f:return list(csv.DictReader(f))

def moments(v,d=1):return F(sum(v),d),F(sum(x*x for x in v),d*d)
def ss(s,q,n):return q-s*s/n

def group(y,L,U,c,tag):
 n=len(y);t=F(c[tag+'_tlo']);z=t.denominator;p=t.numerator
 clipped=[max(l*z,min(u*z,p)) for l,u in zip(L,U)];s,q=moments(clipped,z)
 assert s==n*t and ss(s,q,n)==F(c[tag+'_min'])
 t=F(c[tag+'_thi']);z=t.denominator;p=t.numerator
 far=[l if abs(l*z-p)>=abs(u*z-p) else u for l,u in zip(L,U)]
 hi=F(sum(max((l*z-p)**2,(u*z-p)**2) for l,u in zip(L,U)),z*z)
 assert hi==F(c[tag+'_max']) and sum(L)==int(c[tag+'_sumL']) and sum(U)==int(c[tag+'_sumU'])
 assert sum(p-u*z if 2*p<=(l+u)*z else p-l*z for l,u in zip(L,U))<=0<=sum(p-u*z if 2*p<(l+u)*z else p-l*z for l,u in zip(L,U))
 assert all(l*clipped_d<=v<=u*clipped_d for l,u,v,clipped_d in zip(L,U,clipped,itertools.repeat(F(c[tag+'_tlo']).denominator)))
 counts['stratum_certificates']+=1
 return [moments(x) for x in [y,L,U,far]]+[(s,q)]

# Rebuild frames and support arrays from separately retained point table.
arr={};certs={}
for c in read('stratum_certificates.csv'):
 key=(c['frame'],c['reverse_ties'],F(c['k']),c['target'])
 if key not in arr:
  rr=sorted(sorted(frames[key[0]],key=lambda r:r['id'],reverse=key[1]=='True'),key=lambda r:F(r['MS']))
  k=key[2];m=key[3];ys=[F(r[m])*40000 for r in rr];ds=[F(r[m+'_2sigma'])*40000*k for r in rr];assert all(x.denominator==1 for x in ys+ds);y=list(map(int,ys));d=list(map(int,ds));L=[max(0,x-e) for x,e in zip(y,d)];U=[x+e for x,e in zip(y,d)];arr[key]=(y,L,U)
 y,L,U=arr[key];h=int(c['h']);N=len(y);h2=N-h
 A=group(y[:h],L[:h],U[:h],c,'A');B=group(y[h:],L[h:],U[h:],c,'B')
 dl=F(c['A_sumL'])/h-F(c['B_sumU'])/h2;du=F(c['A_sumU'])/h-F(c['B_sumL'])/h2
 D=F(h*h2,N)*(0 if dl<=0<=du else min(dl*dl,du*du));W=list(itertools.product([F(c['A_min']),F(c['A_max'])],[F(c['B_min']),F(c['B_max'])]))
 certs[key+(h,)]=(A,B,W,D)
# Independent complete geometry enumeration, using textbook stratum coefficients.
geometry={}
for frame,rr in frames.items():
 N=len(rr);b=N//2;base=(F(1,b)-F(1,N))/(N-1); g={}
 for h in range(2,N-1):
  for a in range(max(2,b-(N-h)),min(h,b-2)+1):
   f1=F(h,N)**2*(F(1,a)-F(1,h))/(h-1)/base;f2=F(N-h,N)**2*(F(1,b-a)-F(1,N-h))/(N-h-1)/base
   if max(f1,f2)<=F(21,20):g[h,a]=(f1,f2)
 geometry[frame]=g
listed={(r['frame'],int(r['h']),int(r['a'])):F(r['cap']) for r in read('eligible_geometry.csv')}
assert listed=={(f,*p):max(cs) for f,g in geometry.items() for p,cs in g.items()};counts['geometry_exact']=len(listed)
seen=collections.defaultdict(dict)
for r in read('candidate_bounds.csv'):
 frame=r['frame']; rev=r['reverse_ties'];K=int(r['K']);alpha=F(r['alpha']);k=K*(1-alpha);N=len(frames[frame]);b=N//2;h=int(r['h']);a=int(r['a']);assert int(r['N'])==N and int(r['budget'])==b
 vals=[]
 if r['design']=='SRS':assert (h,a)==(0,0) and F(r['cap'])==1
 else:c1,c2=geometry[frame][h,a];cap=max(c1,c2);assert cap==F(r['cap'])
 for m in metals:
  lo=F(r[m+'_lower_worst']);hi=F(r[m+'_upper_worst'])
  if r['design']=='SRS':assert lo==hi==1
  else:
   A,B,W,D=certs[(frame,rev,k,m,h)]; j=int(r[m+'_witness']);s,q=A[j//5];t,u=B[j%5]
   tot=ss(s+t,q+u,N);assert tot>0
   # Feasible witness ratio via ordinary total sample variance, not ANOVA denominator.
   w=(c1*ss(s,q,h)+c2*ss(t,u,N-h))/tot;assert w==lo
   assert 0<=lo<=hi<=cap
   # Prove upper-bound inequality at all vertices of relaxed within-SS box.
   if hi<cap:
    assert all((c1-hi)*x+(c2-hi)*y<=hi*D for x,y in W)
    assert any(x+y+D>0 and (c1-hi)*x+(c2-hi)*y==hi*D for x,y in W)
    assert not (min(x for x,y in W)==0 and min(y for x,y in W)==0 and D==0)
   if alpha==1:assert lo==hi
   counts['endpoint_witness_upper_checks']+=1
  vals.append((lo,hi))
 # Enumerate the six weight vertices instead of using ordered formula.
 d=(1-alpha)/8;vs=[]
 for v in zip(*vals):
  mx=max(sum((F(1,4)+d if i in s else F(1,4)-d)*v[i] for i in range(4)) for s in itertools.combinations(range(4),2));vs.append((sum(v)/4,mx,max(v)))
 for j,m in enumerate(['equal','fuzzy','worst_endpoint']):assert (F(r[m+'_lower']),F(r[m+'_upper']))==(vs[0][j],vs[1][j]);counts['objective_checks']+=1
 key=(frame,rev,K,alpha);assert (h,a) not in seen[key];seen[key][h,a]=r
for key,rs in seen.items():assert set(rs)==set(geometry[key[0]])|{(0,0)}
assert len(seen)==40
for r in read('decision_summary.csv'):
 key=(r['frame'],r['reverse_ties'],int(r['K']),F(r['alpha']));rs=seen[key];m=r['objective'];lo=min(F(v[m+'_lower']) for v in rs.values());hi=min(F(v[m+'_upper']) for v in rs.values());best=min(rs,key=lambda p:(F(rs[p][m+'_upper']),p!=(0,0),F(rs[p]['cap']),*p));assert (lo,hi)==(F(r['minimax_lower']),F(r['minimax_upper'])) and best==(int(r['h']),int(r['a'])) and r['exact_minimax']==str(lo==hi) and int(r['candidate_count'])==len(rs)
 assert int(r['all_MS_certified_better'])==sum(p!=(0,0) and F(v[m+'_upper'])<1 for p,v in rs.items());counts['decision_summary_checks']+=1
# Show certificate logic on all corners of several small deterministic boxes.
for L,U in [([0,1],[2,4]),([1,2,3],[1,4,6]),([0,0,0],[1,3,4])]:
 for x in itertools.product(*zip(L,U)):
  s,q=moments(x);n=len(x);assert ss(s,q,n)==sum((F(x[i])-x[j])**2 for i in range(n) for j in range(i+1,n))/n;counts['pairwise_identity_fixtures']+=1
(O/'INDEPENDENT_QA.json').write_text(json.dumps(dict(status='PASS',counts=counts),indent=2)+'\n');print(counts)
