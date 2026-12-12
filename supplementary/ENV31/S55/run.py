from fractions import Fraction as F
from pathlib import Path
import csv, hashlib, json, math, zipfile, io, itertools, collections, time
import numpy as np
from scipy.optimize import minimize
from parent_math import root_piece, sse, group, coeff, pairs, mx, obj
P=Path(__file__).resolve().parent; I=P/'inputs'; O=P/'outputs'; O.mkdir(exist_ok=True)
M=10**7; SCALE=200000; GRID=10**6; METALS=['Mn','Cu','Ni','Zn']

def load():
 raw=(I/'McKenzie-etal_2024.zip').read_bytes(); pts=(I/'whidbey_points.csv').read_bytes()
 assert hashlib.sha256(raw).hexdigest()=='2e80c21d2162b9c87e7226e7d4088166d07d50fbf460ac4495aca20da55b9a00'
 assert hashlib.sha256(pts).hexdigest()=='73be53d26487f62a562b4202aed3b6b31d5403f804cfe048750b72d9c17c7fb5'
 rows=list(csv.DictReader(io.StringIO(pts.decode()))); by={r['id']:r for r in rows}; seen=set(); checks=0
 with zipfile.ZipFile(io.BytesIO(raw)) as z:
  for path in sorted(z.namelist()):
   if '_XRF_' not in path:continue
   site=path.split('_')[-1].split('.')[0]
   for r in csv.DictReader(io.StringIO(z.read(path).decode('utf-8-sig').split('*/',1)[1].strip()),delimiter='\t'):
    assert r['Sigma']=='2' and r['Unit']=='ppm' and r['Material (Mode)']=='Soils'
    key=site+'|'+r['Name (Old name)']; assert key not in seen;seen.add(key);q=by[key];assert q['reading']==r['No (Reading No)']
    for a,b in [('MS','MAGS [SI] (Low frequency)')]+[(m,m+' [mg/kg]') for m in ['Fe']+METALS]+[(m+'_2sigma',m+' std dev [±] (2-Sigma)') for m in ['Fe']+METALS]:
     assert F(q[a])==F(r[b]);checks+=1
 assert len(seen)==len(rows)==219 and sum(bool(r['reading']) for r in rows)==217
 return rows,checks

def box(rr,m,rho):
 v=[F(r[m])*SCALE for r in rr];e=[F(r[m+'_2sigma'])*SCALE*rho for r in rr];assert all(x.denominator==1 for x in v+e)
 v=list(map(int,v));e=list(map(int,e));L=[max(0,c-d) for c,d in zip(v,e)];U=[c+d for c,d in zip(v,e)]
 assert max(L)>min(U), 'HOLD: possible constant full-frame vector'
 return v,L,U

def ratio(y,h,g):
 d=sse(y);assert d>0
 return (g[0]*sse(y[:h])+g[1]*sse(y[h:]))/d

def patterns(v,L,U):
 tl=root_piece(L,U,'min');th=root_piece(L,U,'max')
 return [v,L,U,[l if abs(l-th)>=abs(u-th) else u for l,u in zip(L,U)],[min(u,max(l,tl)) for l,u in zip(L,U)]]

def old(v,L,U,h,g):
 A=group(v[:h],L[:h],U[:h]); B=group(v[h:],L[h:],U[h:]);p,w=pairs(A,B,h,len(v))
 lo,i=mx(*g,w);hi=min(max(g),mx(*g,p)[0]);ix=w[i][3];y=patterns(v[:h],L[:h],U[:h])[ix//5]+patterns(v[h:],L[h:],U[h:])[ix%5];assert ratio(y,h,g)==lo
 return lo,hi,y

# Integer rational tangent majorant; anchor z=Z/M in scaled data units.
def tangent(L,U,h,g,t,Z,M=M):
 N=len(Z); sizes=(h,N-h);S=(sum(Z[:h]),sum(Z[h:]));Sall=sum(S);D=math.lcm(N,*sizes);C=math.lcm(t.denominator,*(x.denominator for x in g));T=int(t*C);P=[int((x-t)*C) for x in g];val=0;gnums=[]
 for j,(start,stop,n,ss) in enumerate([(0,h,h,S[0]),(h,N,N-h,S[1])]):
  p=P[j]; Q=sum((L[i]+U[i])*Z[i]*M-L[i]*U[i]*M*M for i in range(start,stop)) if p>=0 else sum(Z[i]*Z[i] for i in range(start,stop))
  val+=p*(D*Q-D//n*ss*ss)
  for i in range(start,stop):
   zterm=(L[i]+U[i])*M if p>=0 else 2*Z[i]
   gr=p*(D*zterm-2*(D//n)*ss)-2*T*((D//n)*ss-(D//N)*Sall)
   gnums.append(gr)
 val-=T*(D//h*S[0]**2+D//(N-h)*S[1]**2-D//N*Sall**2)
 bound=val+sum(q*((U[i] if q>0 else L[i])*M-Z[i]) for i,q in enumerate(gnums))
 return F(bound,D*C*M*M),F(val,D*C*M*M)

# Numerical anchor search ONLY; admission depends on exact tangent check.
def anchor(L,U,h,g,t,x0=None):
 l=np.array(L,dtype=float);u=np.array(U,dtype=float);scale=max(1,float(max(U)-min(L)));l=l/scale;u=u/scale
 p=np.array([float(c-t) for c in g]);t=float(t)
 def fun(z):
  allmean=z.mean();q=0.;grad=np.empty_like(z)
  for k,sl in enumerate([slice(None,h),slice(h,None)]):
   a=z[sl];m=a.mean();c=p[k]
   if c>=0:
    q+=c*(np.dot(l[sl]+u[sl],a)-np.dot(l[sl],u[sl])-len(a)*m*m);grad[sl]=c*(l[sl]+u[sl]-2*m)
   else:q+=c*np.dot(a-m,a-m);grad[sl]=2*c*(a-m)
   q-=t*len(a)*(m-allmean)**2;grad[sl]-=2*t*(m-allmean)
  return -q,-grad
 start=(l+u)/2 if x0 is None else np.clip(np.array(x0,dtype=float)/(M*scale),l,u)
 opt=minimize(fun,start,jac=True,method='L-BFGS-B',bounds=list(zip(l,u)),options={'ftol':1e-15,'gtol':1e-11,'maxiter':400,'maxls':40,'maxcor':12})
 return [min(U[i]*M,max(L[i]*M,int(round(float(a)*scale*M)))) for i,a in enumerate(opt.x)]

def improve_witness(Z,L,U,h,g,t):
 # Coordinate search on actual quadratic, then rationalize and verify feasible witness.
 n=len(L);y=np.array(Z,dtype=float)/M;l=np.array(L,dtype=float);u=np.array(U,dtype=float);p=[float(c-t) for c in g];t=float(t);hs=[h,n-h]
 groupS=[float(sum(y[:h])),float(sum(y[h:]))];S=sum(groupS)
 for sweep in range(10):
  maxchg=0.
  for i in range(n):
   k=int(i>=h);size=hs[k];oldy=y[i];m=groupS[k]/size;ma=S/n
   grad=2*p[k]*(oldy-m)-2*t*(m-ma);q=p[k]*(1-1/size)-t*(1/size-1/n)
   dl=l[i]-oldy;du=u[i]-oldy;opts=[0.,dl,du]
   if q<0:opts.append(min(du,max(dl,-grad/(2*q))))
   d=max(opts,key=lambda a:grad*a+q*a*a)
   if d: y[i]+=d;groupS[k]+=d;S+=d;maxchg=max(maxchg,abs(d))
  if maxchg<1e-5:break
 return [F(min(U[i]*M,max(L[i]*M,int(round(float(a)*M)))),M) for i,a in enumerate(y)]

def certify(v,L,U,h,g):
 lo0,hi0,y=old(v,L,U,h,g);lo=lo0;hi=hi0;z=None;selected=None;selected_t=None;selected_q=None;count=0
 if lo==hi:return lo0,hi0,lo,hi,y,None,None,None,0
 # Search for a valid relaxed threshold. Failed tangent tests do NOT falsify gain.
 left=max(0,math.floor(lo*GRID));right=math.ceil(hi*GRID)
 for _ in range(20):
  if right-left<=1:break
  mid=(left+right)//2;t=F(mid,GRID)
  z=anchor(L,U,h,g,t,z);q,_=tangent(L,U,h,g,t,z);count+=1
  if q<=0:
   right=mid
   if t<hi:hi=t;selected=z;selected_t=t;selected_q=q
  else:left=mid
 if z is not None:
  for _ in range(3):
   yn=improve_witness(z,L,U,h,g,lo);r=ratio(yn,h,g)
   if r<=lo:break
   lo=r;y=yn;z=[int(x*M) for x in y]
 assert lo0<=lo<=hi<=hi0
 return lo0,hi0,lo,hi,y,selected,selected_t,selected_q,count

def designs(rows):
 def allgeom(N,b):
  return [(h,a,max(coeff(N,b,h,a),coeff(N,b,N-h,b-a))) for h in range(2,N-1) for a in range(2,b-1) if a<=h and b-a<=N-h and max(coeff(N,b,h,a),coeff(N,b,N-h,b-a))<=F(21,20)]
 def order(rr,rev=False):return sorted(sorted(rr,key=lambda x:x['id'],reverse=rev),key=lambda x:F(x['MS']))
 coarse=[F(0),F(1,2),F(1),F(2)];full=[F(i,20) for i in range(41)];result=[]
 def add(scope,name,rr,h,a,rev,grid):result.append((scope,name,order(rr,rev),h,a,rev,grid))
 add('pooled219','S54-selected',rows,139,69,False,full)
 add('pooled219','geometry',rows,56,28,False,coarse)
 med=min(allgeom(219,109),key=lambda z:(abs(F(z[0],219)-F(1,2)),z[2],z[0],z[1]));add('pooled219','median',rows,*med[:2],False,coarse)
 add('pooled219','SRS',rows,0,0,False,coarse)
 add('pooled219','S54-selected-reverse',rows,139,69,True,coarse)
 strict=[r for r in rows if r['reading']]
 add('pooled217','S54-selected',strict,139,69,False,coarse);add('pooled217','S54-selected-reverse',strict,139,69,True,coarse)
 for x in csv.DictReader((I/'parent_heldout.csv').open()):
  if (x['frame'],x['reverse'],x['K'],x['alpha'])!=('219','False','1','0') or x['rule'] not in ['robust','geometry','median','SRS']:continue
  rr=[r for r in rows if r['group']==x['held']];assert len(rr)==int(x['N']) and len(rr)//2==int(x['budget'])
  add(x['held'],x['rule'],rr,int(x['h']),int(x['a']),False,coarse)
 return result

def writecsv(path,rows):
 with path.open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

def run():
 rows,raw_checks=load();rec=[];summ=[];qa=collections.Counter();cache={};st=time.time()
 with (O/'certificates.jsonl').open('w') as jout:
  for scope,name,rr,h,a,rev,grid in designs(rows):
   N=len(rr);b=N//2;g=(coeff(N,b,h,a),coeff(N,b,N-h,b-a)) if h else (F(1),F(1))
   for rho in grid:
    met=[]
    for m in METALS:
     v,L,U=box(rr,m,rho);key=(tuple(r['id'] for r in rr),h,a,rho,m)
     if key not in cache:cache[key]=certify(v,L,U,h,g) if h else (F(1),F(1),F(1),F(1),v,None,None,None,0)
     l0,u0,l,u,y,z,t,q,tests=cache[key];qa['records']+=1
     if u<u0:qa['strict_upper_improvement']+=1
     if l>l0:qa['strict_lower_improvement']+=1
     r=dict(scope=scope,design=name,N=N,b=b,h=h,a=a,reverse=rev,rho=str(rho),metal=m,old_lower=str(l0),old_upper=str(u0),lower=str(l),upper=str(u),nominal=str(ratio(v,h,g) if h else F(1)),method='TANGENT' if z is not None else 'SRS' if not h else 'PARENT',lower_float=float(l),upper_float=float(u),old_lower_float=float(l0),old_upper_float=float(u0))
     rec.append(r);met.append((l0,u0,l,u));
     jout.write(json.dumps(dict(r,ids=[x['id'] for x in rr],witness=list(map(str,y)),anchor=z,anchor_scale=M,tangent_t=str(t) if t is not None else None,tangent_max=str(q) if q is not None else None),separators=(',',':'))+'\n')
    for mode in ['fuzzy','equal','worst_endpoint']:
     vals=[obj([m[i] for m in met],F(0),mode) for i in range(4)]
     summ.append(dict(scope=scope,design=name,N=N,b=b,h=h,a=a,reverse=rev,rho=str(rho),objective=mode,old_lower=str(vals[0]),old_upper=str(vals[1]),lower=str(vals[2]),upper=str(vals[3]),old_lower_float=float(vals[0]),old_upper_float=float(vals[1]),lower_float=float(vals[2]),upper_float=float(vals[3])))
   print(scope,name,'done',len(rec),'elapsed',round(time.time()-st,1),flush=True)
 qa['unique_endpoint_cases']=len(cache);qa['tangent_tests_unique']=sum(x[-1] for x in cache.values());qa['raw_point_field_matches']=raw_checks;writecsv(O/'endpoint_bounds.csv',rec);writecsv(O/'objective_bounds.csv',summ);(O/'QA.json').write_text(json.dumps(dict(qa,scope='retrospective; fixed designs; no new measurements'),indent=2)+'\n')
if __name__=='__main__':run()
