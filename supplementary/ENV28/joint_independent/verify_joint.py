"""Independent exact Gram-form certificate verification. No imports of producer code.
Usage: python verify_joint.py PATH_TO_S54_EXTRACTED OUTPUT_JSON
"""
from pathlib import Path
from fractions import Fraction as F
from itertools import combinations
from collections import Counter, defaultdict
from math import isqrt
import csv, hashlib, io, zipfile, json, sys
p=Path(sys.argv[1]); dest=Path(sys.argv[2]); ms=['Mn','Cu','Ni','Zn']; fields=['MS','Fe']+ms+['Fe_2sigma']+[m+'_2sigma' for m in ms]
raw=p/'inputs/McKenzie-etal_2024.zip'
assert hashlib.sha256(raw.read_bytes()).hexdigest()=='2e80c21d2162b9c87e7226e7d4088166d07d50fbf460ac4495aca20da55b9a00'
# Independent source reader: keyed joins with the curated input, no row-order match.
point=list(csv.DictReader((p/'inputs/whidbey_points.csv').open())); byid={(r['group'],r['old_name']):r for r in point}; assert len(byid)==219
seen=set(); checks=0
with zipfile.ZipFile(raw) as z:
 assert z.testzip() is None
 for name in z.namelist():
  if '_XRF_' not in name:continue
  group=name.rsplit('_XRF_',1)[1].split('.')[0]
  lines=z.read(name).decode('utf-8-sig').splitlines(); idx=next(i for i,l in enumerate(lines) if l.startswith('Name (Old name)') or ('Name (Old name)' in l and '\t' in l and 'MAGS [SI]' in l))
  hdr=lines[idx].split('\t'); cols={v:i for i,v in enumerate(hdr)}
  for line in lines[idx+1:]:
   if not line.strip():continue
   v=line.split('\t'); key=(group,v[cols['Name (Old name)']]); assert key not in seen;seen.add(key); row=byid[key]
   assert row['reading']==v[cols['No (Reading No)']]
   for field in fields:
    source='MAGS [SI] (Low frequency)' if field=='MS' else field.replace('_2sigma','')+' std dev [±] (2-Sigma)' if field.endswith('_2sigma') else field+' [mg/kg]'
    assert F(row[field])==F(v[cols[source]]),(key,field);checks+=1
assert seen==set(byid)
# Gram identity: centered cross-product = raw cross-product minus sum group product/N.
def inner(x,y):return sum(a*b for a,b in zip(x,y))
def sqrtbox(q):
 assert q>=0
 n=isqrt((q*10**20).numerator//(q*10**20).denominator)
 a,b=F(n,10**10),F(n+1,10**10);assert a*a<=q<b*b
 return a,b
expected=list(csv.DictReader((p/'reference_outputs/joint/JOINT_CORRELATION.csv').open())); ledger={(r['frame'],r['case'],int(r['K']),F(r['alpha']),r['target']):r for r in expected}; assert len(ledger)==360
rows=0; vertices=0; margins=[]; residual_checks=0
for frame in ['all219','strict217']:
 rr=point if frame=='all219' else [r for r in point if r['reading'].strip()]; assert len(rr)==(219 if frame=='all219' else 217)
 vals={f:[F(r[f]) for r in rr] for f in fields}; keys=['MS','Fe']+ms
 for case in ['raw','Fe','Fe_site']:
  groups=defaultdict(list)
  for i,r in enumerate(rr): groups[r['group'] if case=='Fe_site' else 'all'].append(i)
  means={j:{g:sum(vals[j][i] for i in ix)/len(ix) for g,ix in groups.items()} for j in keys}
  G={(j,l):inner(vals[j],vals[l])-sum(len(ix)*means[j][g]*means[l][g] for g,ix in groups.items()) for j in keys for l in keys}
  B={(j,l):G[j,l] if case=='raw' else G[j,l]-G[j,'Fe']*G['Fe',l]/G['Fe','Fe'] for j in keys for l in keys}
  slope=F(0) if case=='raw' else G['MS','Fe']/G['Fe','Fe']; a=[F(0)]*len(rr)
  for g,ix in groups.items():
   for i in ix:a[i]=vals['MS'][i]-means['MS'][g]-slope*(vals['Fe'][i]-means['Fe'][g])
  assert inner(a,a)==B['MS','MS']; residual_checks+=1
  AL,AH=sqrtbox(B['MS','MS']); X=sqrtbox(G['MS','MS'])[1]; FL=sqrtbox(G['Fe','Fe'])[0]; EF=sqrtbox(inner(vals['Fe_2sigma'],vals['Fe_2sigma']))[1]
  Y={m:sqrtbox(G[m,m])[1] for m in ms}; E={m:sqrtbox(inner(vals[m+'_2sigma'],vals[m+'_2sigma']))[1] for m in ms}
  def qform(w,v):return sum(w[i]*v[j]*B[m,n] for i,m in enumerate(ms) for j,n in enumerate(ms))
  eq=[F(1,4)]*4
  for K in [1,2]:
   for alpha in map(F,['0','1/4','1/2','3/4','1']):
    k=K*(1-alpha); q=0 if case=='raw' else k*EF/FL; assert q<1
    xlo,xhi=AL-q*X,AH+q*X
    lo=[];hi=[];d=[]
    for m in ms:
     # Independent interval center-radius calculation, preserving truncation.
     lows=[max(F(0),v-k*e) for v,e in zip(vals[m],vals[m+'_2sigma'])]; highs=[v+k*e for v,e in zip(vals[m],vals[m+'_2sigma'])]
     c=inner(a,[(l+h)/2 for l,h in zip(lows,highs)]); rad=inner(list(map(abs,a)),[(h-l)/2 for l,h in zip(lows,highs)]); inflate=q*X*(Y[m]+k*E[m]);lo.append(c-rad-inflate);hi.append(c+rad+inflate);d.append(q*Y[m]+k*E[m])
    t=(1-alpha)/8; vv=[tuple(eq)] if not t else [tuple(F(1,4)+t*(1 if i in pair else -1) for i in range(4)) for pair in combinations(range(4),2)]
    for target,ws in [('equal',[tuple(eq)]),('fuzzy',vv)]+[(m,[tuple(F(j==i) for j in range(4))]) for i,m in enumerate(ms)]:
     ref=eq if target in ['equal','fuzzy'] else ws[0]; rh=sqrtbox(qform(ref,ref))[1]
     ylo=min(qform(ref,w)/rh-inner(w,d) for w in ws); yhi=max(sqrtbox(qform(w,w))[1]+inner(w,d) for w in ws)
     nlo=min(inner(w,lo) for w in ws); nhi=max(inner(w,hi) for w in ws)
     assert xlo>0 and ylo>0
     # Independent all-four-corners interval division.
     endpoints=[n/z for n in [nlo,nhi] for z in [xlo*ylo,xhi*yhi]]
     lower=max(F(-1),min(endpoints)); upper=min(F(1),max(endpoints))
     r=ledger[frame,case,K,alpha,target];assert (lower,upper)==(F(r['exact_lower']),F(r['exact_upper'])),(frame,case,K,alpha,target)
     assert r['status']=='ENCLOSURE' and int(r['vertices'])==len(ws)
     for w in ws:
      assert sum(w)==1 and min(w)>=0
      # Exact squared nominal containment with sign-aware inequalities.
      num=sum(w[i]*B['MS',m] for i,m in enumerate(ms)); den=B['MS','MS']*qform(w,w);assert den>0
      def le(a,b): # a*sqrt(den) <= b
       if a<=0<=b:return True
       if b<0<=a:return False
       return a*a*den<=b*b if a>=0 else a*a*den>=b*b
      assert le(lower,num) and le(-upper,-num)
      vertices+=1
     margins.append(float(ylo));rows+=1
assert rows==360 and vertices==600
qa={'status':'PASS','raw_numeric_fields_exact':checks,'raw_records':len(seen),'gram_residual_checks':residual_checks,'joint_exact_endpoints_matches':rows,'nominal_vertex_containment_exact':vertices,'minimum_mixture_norm_lower':min(margins),'scope':'Independent implementation of the same conditional enclosure, not exact extrema or physical calibration; no new measured data.'}
dest.write_text(json.dumps(qa,indent=2)+'\n');print(qa)
