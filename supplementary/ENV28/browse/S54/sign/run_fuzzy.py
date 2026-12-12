from pathlib import Path
from fractions import Fraction as F
from collections import defaultdict
import csv,io,zipfile,hashlib,math,json
P=Path(__file__).resolve().parent
original=(P.parent/'inputs'/'McKenzie-etal_2024.zip').read_bytes()
assert hashlib.sha256(original).hexdigest()=='2e80c21d2162b9c87e7226e7d4088166d07d50fbf460ac4495aca20da55b9a00'
prev_bytes=(P.parent/'uncertainty'/'SIGN_BOUNDS.csv').read_bytes()
assert hashlib.sha256(prev_bytes).hexdigest()=='1fd98da1665a5ab88cdcf2f85f83f69d2cfc1c85b3955647de479eaad7ab6649'
previous=list(csv.DictReader(io.StringIO(prev_bytes.decode())))
assert hashlib.sha256(original).hexdigest()=='2e80c21d2162b9c87e7226e7d4088166d07d50fbf460ac4495aca20da55b9a00'
metals=['Mn','Cu','Ni','Zn']; rows=[]
with zipfile.ZipFile(io.BytesIO(original)) as z:
 assert z.testzip() is None
 for n in sorted(z.namelist()):
  if '_XRF_' not in n: continue
  meta,data=z.read(n).decode('utf-8-sig').split('*/',1);assert '2-Sigma' in meta
  for r in csv.DictReader(io.StringIO(data.strip()),delimiter='\t'):
   q={'site':n.split('_XRF_')[1].split('.')[0],'id':r['Name (Old name)'],'reading':r['No (Reading No)'],'MS':F(r['MAGS [SI] (Low frequency)'])}
   for m in ['Fe']+metals:
    q[m]=F(r[m+' [mg/kg]']);q[m+'err']=F(r[m+' std dev [±] (2-Sigma)']);assert q[m]>=0 and q[m+'err']>=0
   rows.append(q)
assert len(rows)==219 and len({(r['site'],r['id']) for r in rows})==219

def dot(x,y):return sum((a*b for a,b in zip(x,y)),F(0))
def center(x,g):
 s=defaultdict(F);n=defaultdict(int)
 for a,b in zip(x,g):s[b]+=a;n[b]+=1
 return [a-s[b]/n[b] for a,b in zip(x,g)]
def normbounds(x):
 q=dot(x,x);D=10**10;i=math.isqrt(q.numerator*D*D//q.denominator);lo=F(i,D);hi=F(i+1,D);assert lo*lo<=q<hi*hi;return lo,hi

def fixed_min(a,y,e,k):
 w=[max(F(0),v-k*d) if c>=0 else v+k*d for c,v,d in zip(a,y,e)]
 return dot(a,w),w

def fmt(x):return f'{float(x):.12g}'
def write(name,ds):
 with (P/name).open('w',newline='',encoding='utf8') as f:
  wr=csv.DictWriter(f,fieldnames=list(ds[0]));wr.writeheader();wr.writerows(ds)
curves=[];scores=[];qa={'parent_grid_comparisons':0,'nested_checks':0,'feasible_boundary_checks':0,'exact_projection_checks':0,'bisection_checks':0}
for frame in ['all219','strict217']:
 r=rows if frame=='all219' else [q for q in rows if q['reading'].strip()];assert len(r)==int(frame[-3:])
 for case in ['raw','Fe','Fe_site']:
  g=[q['site'] if case=='Fe_site' else 'all' for q in r];x=center([q['MS'] for q in r],g);f=center([q['Fe'] for q in r],g)
  a=x if case=='raw' else [v-dot(x,f)/dot(f,f)*w for v,w in zip(x,f)]
  assert sum(a)==0 and (case=='raw' or dot(a,f)==0);qa['exact_projection_checks']+=1
  _,X=normbounds(x);FL,_=normbounds(f);_,EF=normbounds([q['Feerr'] for q in r]);assert case=='raw' or 2*EF<FL
  for m in metals:
   y=[q[m] for q in r];e=[q[m+'err'] for q in r];_,Y=normbounds(center(y,g));_,E=normbounds(e);p=dot(a,y);assert p!=0
   s=1 if p>0 else -1;aa=[s*v for v in a];C=F(0) if case=='raw' else X*EF/FL
   def calc(k):
    v,w=fixed_min(aa,y,e,k);return v-C*k*(Y+k*E),v,w
   # Independent verification of the old fixed-Fe corner, and sign certificate conservatism via exact squared inequality.
   for k in [F(0),F(1,2),F(1),F(2)]:
    L,W,w=calc(k);q=next(q for q in previous if q['frame']==frame and q['case']==case and q['metal']==m and F(q['multiplier'])==k)
    old=F(q['exact_lower']) if s==1 else -F(q['exact_upper']);fixed=float(q['fixed_Fe_lower']) if s==1 else -float(q['fixed_Fe_upper']);assert abs(float(W)-fixed)<=max(1e-8,abs(fixed)*1e-10)
    # Old and new norm roundoff can differ; compare certificate classifications, not exact printed endpoints.
    assert (L>0)==(old>0)
    qa['parent_grid_comparisons']+=1
   for K in [F(1),F(2)]:
    # Locate the radius of a certified positive signed numerator (conservative lower)
    # and the radius of an actual nonpositive fixed-Fe witness (upper).
    def threshold(which):
     j=0 if which=='certificate' else 1
     if calc(K)[j]>0:return K,K,False
     l=F(0);h=K
     for _ in range(14):
      mid=(l+h)/2
      if calc(mid)[j]>0:l=mid
      else:h=mid
     assert calc(l)[j]>0 and calc(h)[j]<=0;qa['bisection_checks']+=1
     return l,h,True
    a0,a1,cert_cross=threshold('certificate');b0,b1,has_witness=threshold('witness');assert a0<=b1
    lower=a0/K;upper=b1/K
    if has_witness:
     L,W,w=calc(b1);assert W<=0 and all(max(F(0),v-b1*d)<=u<=v+b1*d for v,d,u in zip(y,e,w))
     # verify original residual numerator with direct centered Gram determinant, independent of sign-oriented coefficient.
     yy=center(w,g);wcheck=dot(x,yy) if case=='raw' else dot(x,yy)-dot(x,f)*dot(f,yy)/dot(f,f);assert s*wcheck==W;qa['feasible_boundary_checks']+=1
    scores.append(dict(frame=frame,case=case,metal=m,nominal_sign='POS' if s==1 else 'NEG',support_multiplier=str(K),necessity_lower=fmt(lower),necessity_upper=fmt(upper),exact_lower=str(lower),exact_upper=str(upper),certificate_radius=str(a0),witness_radius_upper=str(b1),witness_exists=has_witness,model='triangular_min_joint',quadratic_membership_N_lower=fmt(1-(1-lower)**2),quadratic_membership_N_upper=fmt(1-(1-upper)**2)))
    # sensitivity: pi=max(0,1-d/K)^2 gives N=1-(1-r/K)^2. Not a probabilistic calibration.
    prev=None
    for alpha in [F(0),F(1,4),F(1,2),F(3,4),F(9,10),F(1)]:
     k=K*(1-alpha);L,W,w=calc(k)
     if prev is not None:assert L>=prev;qa['nested_checks']+=1
     prev=L
     curves.append(dict(frame=frame,case=case,metal=m,nominal_sign='POS' if s==1 else 'NEG',support_multiplier=str(K),alpha=str(alpha),radius=str(k),signed_numerator_lower=str(L),fixed_Fe_min=str(W),lower_relative_to_nominal=fmt(L/abs(p)),fixed_Fe_min_relative_to_nominal=fmt(W/abs(p)),status='CERTIFIED' if L>0 else 'COUNTERWITNESS' if W<=0 else 'UNRESOLVED'))
write('NECESSITY_BOUNDS.csv',scores);write('ALPHA_CUTS.csv',curves)
qa.update({'scores':len(scores),'alpha_cut_rows':len(curves),'source_rows':219,'strict_rows':217,'model':'Illustrative bounded non-interactive possibilistic model, NOT metrologically calibrated; no MS error model.'});(P/'QA.json').write_text(json.dumps(qa,indent=2)+'\n')
for q in scores:
 if q['frame']=='all219':print(q['case'],q['metal'],q['nominal_sign'],q['support_multiplier'],q['necessity_lower'],q['necessity_upper'])
print(qa)
