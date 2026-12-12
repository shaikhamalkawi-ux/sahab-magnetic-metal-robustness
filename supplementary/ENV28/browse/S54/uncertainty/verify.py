# Independent exact covariance/determinant computation; no import of run.py.
from pathlib import Path
from zipfile import ZipFile
from fractions import Fraction as F
from collections import defaultdict
import csv,io,json,hashlib
p=Path(__file__).parent
z=ZipFile(p.parent/'inputs'/'McKenzie-etal_2024.zip');data=[]
for name in sorted(z.namelist()):
 if '_XRF_' not in name:continue
 lines=z.read(name).decode('utf-8-sig').split('*/',1)[1].strip().splitlines();h=lines[0].split('\t');idx={n:i for i,n in enumerate(h)}
 for line in lines[1:]:
  v=line.split('\t');d={k:F(v[idx[k]]) for k in ['MAGS [SI] (Low frequency)']+[a+b for a in ['Fe','Mn','Cu','Ni','Zn'] for b in [' [mg/kg]',' std dev [±] (2-Sigma)']]};d['site']=name.split('_XRF_')[1].split('.')[0];d['reading']=v[idx['No (Reading No)']];data.append(d)
def inn(x,y,g):
 # Covariance without residual projection vectors: group sums identity.
 a=defaultdict(F);b=defaultdict(F);n=defaultdict(int)
 for u,v,k in zip(x,y,g):a[k]+=u;b[k]+=v;n[k]+=1
 return sum(u*v for u,v in zip(x,y))-sum(a[k]*b[k]/n[k] for k in n)
def inner(x,y,f,g,adjust):
 xy=inn(x,y,g)
 return xy if not adjust else xy-inn(x,f,g)*inn(f,y,g)/inn(f,f,g)
checks=0;wc=0;signchecks=0
for q in csv.DictReader((p/'SIGN_BOUNDS.csv').open()):
 r=data if q['frame']=='all219' else [d for d in data if d['reading'].strip()];g=[d['site'] if q['case']=='Fe_site' else '' for d in r];adj=q['case']!='raw';m=q['metal'];k=F(q['multiplier']);x=[d['MAGS [SI] (Low frequency)'] for d in r];f=[d['Fe [mg/kg]'] for d in r];y=[d[m+' [mg/kg]'] for d in r];e=[k*d[m+' std dev [±] (2-Sigma)'] for d in r];n=len(r)
 # derive exact coefficient via within-group sums and Gram determinant.
 gp=defaultdict(list)
 for i,s in enumerate(g):gp[s].append(i)
 coeff=[F(0)]*n
 xf=inn(x,f,g);ff=inn(f,f,g)
 for inds in gp.values():
  xm=sum(x[i] for i in inds)/len(inds);fm=sum(f[i] for i in inds)/len(inds)
  for i in inds:coeff[i]=x[i]-xm-(xf/ff*(f[i]-fm) if adj else 0)
 lo=[max(F(0),v-d) for v,d in zip(y,e)];hi=[v+d for v,d in zip(y,e)];vmin=[lo[i] if coeff[i]>=0 else hi[i] for i in range(n)];vmax=[hi[i] if coeff[i]>=0 else lo[i] for i in range(n)]
 a=inner(x,vmin,f,g,adj);b=inner(x,vmax,f,g,adj)
 assert abs(float(a)-float(q['fixed_Fe_lower']))<=max(1e-9,abs(float(a))*1e-10)
 assert abs(float(b)-float(q['fixed_Fe_upper']))<=max(1e-9,abs(float(b))*1e-10)
 A=F(q['exact_lower']);B=F(q['exact_upper']);assert A<=a<=b<=B
 # independently verify nonnegative correction suffices by squaring, avoiding rounded square roots:
 # D >= ||x||*||Fe errors||/||f||*(||centered y||+||target errors||).
 # Verify D^2 >= U*(a+b+2sqrt(ab)) using exact rational inequalities.
 if adj and k:
  fe=[k*d['Fe std dev [±] (2-Sigma)'] for d in r];Q=inn(x,x,g)*sum(t*t for t in fe)/ff;Y=inn(y,y,g);E=sum(t*t for t in e);D=a-A;assert D==B-b and D>=0;Z=D*D-Q*(Y+E);assert Z>=0 and Z*Z>=4*Q*Q*Y*E;assert ff>sum(t*t for t in fe)
 else:assert A==a and B==b
 checks+=1
 ss='POS' if A>0 else 'NEG' if B<0 else 'UNRESOLVED';assert ss==q['uniform_sign'];signchecks+=1
for w in csv.DictReader((p/'FIXED_FE_WITNESSES.csv').open()):
 r=data if w['frame']=='all219' else [d for d in data if d['reading'].strip()];g=[d['site'] if w['case']=='Fe_site' else '' for d in r];m=w['metal'];k=F(w['multiplier']);v=list(map(F,w['values'].split(';')));assert len(v)==len(r)
 for a,d in zip(v,r):
  c=d[m+' [mg/kg]'];e=k*d[m+' std dev [±] (2-Sigma)'];assert max(0,c-e)<=a<=c+e
 x=[d['MAGS [SI] (Low frequency)'] for d in r];f=[d['Fe [mg/kg]'] for d in r];q=inner(x,v,f,g,w['case']!='raw');assert q==F(w['numerator']);assert ('POS' if q>0 else 'NEG' if q<0 else 'UNRESOLVED')==w['sign'];wc+=1
out={'independent_exact_enclosure_checks':checks,'sign_classifications':signchecks,'feasible_exact_witnesses':wc,'source_sha256':hashlib.sha256((p.parent/'inputs'/'McKenzie-etal_2024.zip').read_bytes()).hexdigest(),'scope':'Independent algebraic implementation; not independent human or metrological validation.'};(p/'INDEPENDENT_QA.json').write_text(json.dumps(out,indent=2)+'\n');print(out)
