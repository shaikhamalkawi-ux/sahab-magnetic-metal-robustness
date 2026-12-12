# Independent source parser and rational covariance verification of all output cuts.
from pathlib import Path
from fractions import Fraction as F
from collections import defaultdict
import csv,zipfile,io,json,hashlib
P=Path(__file__).resolve().parent
raw=(P.parent/'inputs'/'McKenzie-etal_2024.zip').read_bytes()
assert hashlib.sha256(raw).hexdigest()=='2e80c21d2162b9c87e7226e7d4088166d07d50fbf460ac4495aca20da55b9a00'
assert hashlib.sha256(raw).hexdigest()=='2e80c21d2162b9c87e7226e7d4088166d07d50fbf460ac4495aca20da55b9a00'
rows=[];metals=['Fe','Mn','Cu','Ni','Zn']
with zipfile.ZipFile(io.BytesIO(raw)) as z:
 for name in sorted(z.namelist()):
  if '_XRF_' not in name:continue
  lines=z.read(name).decode('utf-8-sig').split('*/',1)[1].strip().splitlines();h=lines[0].split('\t');idx={n:i for i,n in enumerate(h)}
  for line in lines[1:]:
   v=line.split('\t');d={m:F(v[idx[m+' [mg/kg]']]) for m in metals};d.update({m+'err':F(v[idx[m+' std dev [±] (2-Sigma)']]) for m in metals});d.update(site=name.split('_XRF_')[1].split('.')[0],reading=v[idx['No (Reading No)']],MS=F(v[idx['MAGS [SI] (Low frequency)']]));rows.append(d)
assert len(rows)==219

def inn(x,y,g):
 a=defaultdict(F);b=defaultdict(F);n=defaultdict(int)
 for u,v,k in zip(x,y,g):a[k]+=u;b[k]+=v;n[k]+=1
 return sum(u*v for u,v in zip(x,y))-sum(a[k]*b[k]/n[k] for k in n)

def prepare(q):
 r=rows if q['frame']=='all219' else [d for d in rows if d['reading'].strip()];g=[d['site'] if q['case']=='Fe_site' else '' for d in r];adj=q['case']!='raw';m=q['metal'];s=1 if q['nominal_sign']=='POS' else -1
 x=[d['MS'] for d in r];f=[d['Fe'] for d in r];y=[d[m] for d in r];e=[d[m+'err'] for d in r];ef=[d['Feerr'] for d in r];xf=inn(x,f,g);ff=inn(f,f,g);xx=inn(x,x,g);Y=inn(y,y,g);E=sum(t*t for t in e);EF=sum(t*t for t in ef)
 groups=defaultdict(list)
 for i,k in enumerate(g):groups[k].append(i)
 a=[F(0)]*len(r)
 for inds in groups.values():
  xm=sum(x[i] for i in inds)/len(inds);fm=sum(f[i] for i in inds)/len(inds)
  for i in inds:a[i]=s*(x[i]-xm-(xf/ff*(f[i]-fm) if adj else 0))
 point=s*(inn(x,y,g)-(xf*inn(f,y,g)/ff if adj else 0));assert point>0
 def fixed(k):
  w=[max(F(0),v-k*d) if c>=0 else v+k*d for c,v,d in zip(a,y,e)]
  assert all(max(0,v-k*d)<=u<=v+k*d for v,d,u in zip(y,e,w))
  W=s*(inn(x,w,g)-(xf*inn(f,w,g)/ff if adj else 0));assert W==sum(c*u for c,u in zip(a,w))
  return W
 def check(k,L,W):
  assert fixed(k)==W;D=W-L;assert D>=0
  if adj and k:
   assert ff>k*k*EF
   Q=xx*k*k*EF/ff;Z=D*D-Q*(Y+k*k*E);assert Z>=0 and Z*Z>=4*Q*Q*Y*k*k*E
  else:assert D==0
 return fixed,check,adj,xx,ff,Y,E,EF
checks=0;nest=0;prev={}
for q in csv.DictReader((P/'ALPHA_CUTS.csv').open()):
 k=F(q['radius']);alpha=F(q['alpha']);K=F(q['support_multiplier']);assert k==K*(1-alpha)
 fixed,check,*_=prepare(q);L=F(q['signed_numerator_lower']);W=F(q['fixed_Fe_min']);check(k,L,W)
 assert q['status']==('CERTIFIED' if L>0 else 'COUNTERWITNESS' if W<=0 else 'UNRESOLVED')
 key=tuple(q[a] for a in ('frame','case','metal','support_multiplier'))
 if key in prev:assert L>=prev[key];nest+=1
 prev[key]=L;checks+=1
# Independently certify necessity bracket lower by exact squared margin inequality, upper by feasible fixed-Fe counter-witness (or trivial one).
sc=wc=0
for q in csv.DictReader((P/'NECESSITY_BOUNDS.csv').open()):
 K=F(q['support_multiplier']);a=F(q['certificate_radius']);b=F(q['witness_radius_upper']);lo=F(q['exact_lower']);hi=F(q['exact_upper']);assert 0<=a<=b<=K and lo==a/K and hi==b/K
 fixed,check,adj,xx,ff,Y,E,EF=prepare(q);W=fixed(a);assert W>0
 if adj and a:
  Q=xx*a*a*EF/ff;Z=W*W-Q*(Y+a*a*E);assert ff>a*a*EF and Z>0 and Z*Z>4*Q*Q*Y*a*a*E
 if q['witness_exists']=='True':assert fixed(b)<=0;wc+=1
 else:assert b==K
 assert abs(float(q['quadratic_membership_N_lower'])-float(1-(1-lo)**2))<1e-10
 assert abs(float(q['quadratic_membership_N_upper'])-float(1-(1-hi)**2))<1e-10
 sc+=1
out={'independent_alpha_cut_checks':checks,'nested_checks':nest,'independent_necessity_bracket_checks':sc,'verified_counterwitness_boundaries':wc,'scope':'Independent algebraic/parser implementation, not human/metrological validation.'};(P/'INDEPENDENT_QA.json').write_text(json.dumps(out,indent=2)+'\n');print(out)
