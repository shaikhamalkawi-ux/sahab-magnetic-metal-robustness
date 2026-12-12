"""Exact numerical helpers extracted without changes from verified parent run_sampling.py."""
from fractions import Fraction as F
import collections,itertools,math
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
