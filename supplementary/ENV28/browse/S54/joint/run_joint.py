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
from itertools import product
# Equal nominal weights, independently specified exploratory +/- 1/8 support.
# Common alpha and K govern concentrations; weights shrink with alpha, not K.
def vertices(t):
 l=F(1,4)-t;h=F(1,4)+t
 out=set()
 for j in range(4):
  for v in product([l,h],repeat=3):
   w=list(v);w.insert(j,1-sum(v))
   if l<=w[j]<=h:out.add(tuple(w))
 return sorted(out)
def mix(cols,w):return [sum(a*b for a,b in zip(row,w)) for row in zip(*cols)]
def res(v,f):return [a-dot(v,f)/dot(f,f)*b for a,b in zip(v,f)]
# avoid repeated dot in list comprehension
def res(v,f):
 c=dot(v,f)/dot(f,f);return [a-c*b for a,b in zip(v,f)]
def interval(a,y,e,k):
 lo=[max(F(0),v-k*d) for v,d in zip(y,e)];hi=[v+k*d for v,d in zip(y,e)]
 return (dot(a,[l if c>=0 else h for c,l,h in zip(a,lo,hi)]),dot(a,[h if c>=0 else l for c,l,h in zip(a,lo,hi)]))
results=[];checks=0
for frame in ['all219','strict217']:
 r=rows if frame=='all219' else [q for q in rows if q['reading'].strip()]
 for case in ['raw','Fe','Fe_site']:
  g=[q['site'] if case=='Fe_site' else 'all' for q in r]
  x=center([q['MS'] for q in r],g);f=center([q['Fe'] for q in r],g);a=x if case=='raw' else res(x,f)
  AL,AH=normbounds(a);_,X=normbounds(x);FL,_=normbounds(f);_,EF=normbounds([q['Feerr'] for q in r]);
  ys=[[q[m] for q in r] for m in metals];es=[[q[m+'err'] for q in r] for m in metals];cs=[center(y,g) for y in ys];bs=cs if case=='raw' else [res(y,f) for y in cs];Y=[normbounds(c)[1] for c in cs];E=[normbounds(e)[1] for e in es]
  for K in [1,2]:
   for alpha in [F(i,4) for i in range(5)]:
    k=K*(1-alpha);q=F(0) if case=='raw' else k*EF/FL;assert q<1
    # ||Q' x-Q x|| <= q ||x||; analogous for y, plus direct perturbation.
    dx=q*X;xl=AL-dx;xh=AH+dx
    nlo=[];nhi=[];dy=[]
    for y,e,yh,eh in zip(ys,es,Y,E):
     l,h=interval(a,y,e,k);d=q*X*(yh+k*eh);nlo.append(l-d);nhi.append(h+d);dy.append(q*yh+k*eh)
    for label,vs in [('equal',[tuple([F(1,4)]*4)]),('fuzzy',vertices((1-alpha)/8)),*[(m,[tuple(F(i==j) for i in range(4))]) for j,m in enumerate(metals)]]:
     # lower norm via supporting direction, upper via convexity of norm.
     ref=mix(bs,tuple([F(1,4)]*4) if label in ['equal','fuzzy'] else vs[0]);_,RH=normbounds(ref)
     proj=[dot(ref,b)/RH for b in bs];low=[];high=[];nl=[];nh=[];nom=[]
     for w in vs:
      assert sum(w)==1 and min(w)>=0
      b=mix(bs,w);bl,bh=normbounds(b);d=dot(w,dy)
      low.append(dot(w,proj)-d);high.append(bh+d);nl.append(dot(w,nlo));nh.append(dot(w,nhi));nom.append(float(dot(a,b))/math.sqrt(float(dot(a,a)*dot(b,b))))
      assert dot(w,proj)<=bh;checks+=1
     yl=min(low);yh=max(high);L=min(nl);H=max(nh)
     if xl<=0 or yl<=0:lo,hi=F(-1),F(1);status='HOLD_NORM'
     else:
      dl=xl*yl;dh=xh*yh;lo=max(F(-1),min(L/dl,L/dh));hi=min(F(1),max(H/dl,H/dh));status='ENCLOSURE'
     assert lo<=hi and all(float(lo)-1e-10<=v<=float(hi)+1e-10 for v in nom)
     results.append(dict(frame=frame,case=case,K=K,alpha=str(alpha),target=label,vertices=len(vs),lower=fmt(lo),upper=fmt(hi),nominal_vertex_min=fmt(min(nom)),nominal_vertex_max=fmt(max(nom)),norm_lower=fmt(yl),status=status,exact_lower=str(lo),exact_upper=str(hi)))
write('JOINT_CORRELATION.csv',results)
(P/'JOINT_QA.json').write_text(json.dumps(dict(rows=len(results),vertex_checks=checks,hold=sum(r['status']=='HOLD_NORM' for r in results)),indent=2)+'\n')
for r in results:
 if r['frame']=='all219' and r['case']=='Fe' and r['K']==1 and r['alpha'] in ['0','1/2','1']:print(r['alpha'],r['target'],r['lower'],r['upper'],r['status'])
