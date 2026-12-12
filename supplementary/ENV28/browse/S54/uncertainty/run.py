from fractions import Fraction as F
from pathlib import Path
from zipfile import ZipFile
import csv,io,math,json,hashlib
ROOT=Path(__file__).resolve().parent
SRC=ROOT.parent/'inputs'/'McKenzie-etal_2024.zip'
assert hashlib.sha256(SRC.read_bytes()).hexdigest()=='2e80c21d2162b9c87e7226e7d4088166d07d50fbf460ac4495aca20da55b9a00'
metals=['Mn','Cu','Ni','Zn']; allmet=['Fe']+metals
rows=[]
with ZipFile(SRC) as z:
 assert z.testzip() is None
 for n in sorted(z.namelist()):
  if '_XRF_' not in n:continue
  meta,dat=z.read(n).decode('utf-8-sig').split('*/',1)
  assert '2-Sigma' in meta and 'Low frequency' in meta
  site=n.split('_XRF_')[1].split('.')[0]
  for r in csv.DictReader(io.StringIO(dat.strip()),delimiter='\t'):
   row={'site':site,'id':r['Name (Old name)'],'reading':r['No (Reading No)'],'MS':F(r['MAGS [SI] (Low frequency)'])}
   for m in allmet:
    row[m]=F(r[m+' [mg/kg]']);row[m+'err']=F(r[m+' std dev [±] (2-Sigma)']);assert row[m]>=0 and row[m+'err']>=0
   rows.append(row)
assert len(rows)==219 and len({(r['site'],r['id']) for r in rows})==219

def dot(a,b):return sum((x*y for x,y in zip(a,b)),F(0))
def center(a,g):
 sums={};ns={}
 for x,k in zip(a,g):sums[k]=sums.get(k,F(0))+x;ns[k]=ns.get(k,0)+1
 return [x-sums[k]/ns[k] for x,k in zip(a,g)]
def normbounds(a):
 # exact rational enclosing sqrt(sum squares), absolute resolution 1e-10
 q=dot(a,a);D=10**10;k=math.isqrt((q.numerator*D*D)//q.denominator);l=F(k,D);h=F(k+1,D)
 assert l*l<=q<h*h
 return l,h

def residual(x,f):
 a=dot(x,f)/dot(f,f);return [v-a*w for v,w in zip(x,f)]
def interval(a,y,e):
 lo=[max(F(0),v-t) for v,t in zip(y,e)];hi=[v+t for v,t in zip(y,e)]
 mn=[l if c>=0 else h for c,l,h in zip(a,lo,hi)];mx=[h if c>=0 else l for c,l,h in zip(a,lo,hi)]
 return dot(a,mn),dot(a,mx),mn,mx,sum(v<t for v,t in zip(y,e))
def sig(lo,hi):return 'POS' if lo>0 else 'NEG' if hi<0 else 'UNRESOLVED'
def disp(v):return format(float(v),'.12g')
results=[]; witnesses=[]; qa={'exact_norm_checks':0,'corner_checks':0,'projection_checks':0,'point_sign_checks':0}
for frame in ['all219','strict217']:
 r=rows if frame=='all219' else [q for q in rows if q['reading'].strip()];assert len(r)==int(frame[-3:])
 for case in ['raw','Fe','Fe_site']:
  g=[q['site'] if case=='Fe_site' else 'all' for q in r]
  x=center([q['MS'] for q in r],g);f=center([q['Fe'] for q in r],g)
  a=x if case=='raw' else residual(x,f)
  assert sum(a)==0 and (case=='raw' or dot(a,f)==0);qa['projection_checks']+=1
  _,xhi=normbounds(x);flo,_=normbounds(f);qa['exact_norm_checks']+=2
  for mult in [F(0),F(1,2),F(1),F(2)]:
   ferr=[mult*q['Feerr'] for q in r];_,ferrhi=normbounds(ferr);qa['exact_norm_checks']+=1
   # centering is a contraction; projection direction bound <= ||u||/||f||.
   # Fe cannot become constant after demeaning if ||u||<||f||.
   assert case=='raw' or ferrhi<flo
   ratio=F(0) if case=='raw' or not mult else ferrhi/flo
   for metal in metals:
    y=[q[metal] for q in r];err=[mult*q[metal+'err'] for q in r];yc=center(y,g)
    _,yhi=normbounds(yc);_,ehi=normbounds(err);qa['exact_norm_checks']+=2
    mn,mx,ymin,ymax,clip=interval(a,y,err)
    # Exact extrema for fixed f; correction is conservative, not tight.
    delta=xhi*ratio*(yhi+ehi) if mult else F(0)
    lower,upper=mn-delta,mx+delta;point=dot(a,y)
    assert lower<=mn<=point<=mx<=upper;qa['point_sign_checks']+=1
    assert dot(a,center(ymin,g))==mn and dot(a,center(ymax,g))==mx;qa['corner_checks']+=2
    # Normalize by NOMINAL norms only for readable signed covariance scale, not correlation bounds.
    den=math.sqrt(float(dot(a,a)*dot(residual(yc,f) if case!='raw' else yc,residual(yc,f) if case!='raw' else yc)))
    assert den>0
    results.append(dict(frame=frame,case=case,n=len(r),multiplier=str(mult),metal=metal,point_correlation=f'{float(point)/den:.12g}',fixed_Fe_lower=disp(mn),fixed_Fe_upper=disp(mx),uniform_lower=disp(lower),uniform_upper=disp(upper),uniform_sign=sig(lower,upper),normalized_lower=f'{float(lower)/den:.12g}',normalized_upper=f'{float(upper)/den:.12g}',fixed_Fe_corner_signs=f'{sig(mn,mn)}/{sig(mx,mx)}',Fe_projection_bound=disp(ratio),clipped_lower=clip,exact_lower=str(lower),exact_upper=str(upper)))
    for label,v,z in [('min',mn,ymin),('max',mx,ymax)]:
     if mult and sig(lower,upper)=='UNRESOLVED':
      witnesses.append(dict(frame=frame,case=case,multiplier=str(mult),metal=metal,corner=label,numerator=str(v),sign=sig(v,v),fixed_Fe=True,values=';'.join(str(p) for p in z)))

def write(name,ds):
 with (ROOT/name).open('w',encoding='utf-8',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(ds[0]));w.writeheader();w.writerows(ds)
write('SIGN_BOUNDS.csv',results);write('FIXED_FE_WITNESSES.csv',witnesses)
qa.update({'n_results':len(results),'n_witnesses':len(witnesses),'source_rows':219,'strict_rows':217,'source_hash':hashlib.sha256(SRC.read_bytes()).hexdigest()})
(ROOT/'QA.json').write_text(json.dumps(qa,indent=2)+'\n')
for r in results:
 if r['frame']=='all219' and r['multiplier']=='1':print(r['case'],r['metal'],r['point_correlation'],r['normalized_lower'],r['normalized_upper'],r['uniform_sign'],r['fixed_Fe_corner_signs'])
print(qa)
