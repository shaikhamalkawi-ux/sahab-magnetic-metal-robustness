"""Synthetic exact-arithmetic illustrations of existing Results 2 and 3; no empirical data."""
from fractions import Fraction as F
from itertools import permutations, combinations


def var(y):
    n=len(y);mu=sum(y,F(0))/n
    return sum((v-mu)**2 for v in y)/(n-1)


def ceiling(sizes, draws):
    n=sum(sizes);b=sum(draws)
    assert len(sizes)==len(draws)==2 and b<n
    assert all(2<=k<=h for h,k in zip(sizes,draws))
    return max(F((n-1)*h*(h-k)*b,(h-1)*n*k*(n-b)) for h,k in zip(sizes,draws))


def ratio(groups,draws):
    sizes=list(map(len,groups));n=sum(sizes);b=sum(draws)
    v=sum(F(h*h,n*n)*(F(1,k)-F(1,h))*var(y) for h,k,y in zip(sizes,draws,groups))
    return v/((F(1,b)-F(1,n))*var(groups[0]+groups[1]))


assert ceiling([24,24],[12,12])==F(47,46)
assert ceiling([10,12],[5,6])==F(35,33)
for sizes,draws in [([24,24],[12,12]),([10,12],[5,6]),([3,5],[2,2])]:
    g=ceiling(sizes,draws); witnesses=[]
    for k in range(2):
        y=[[F(10)]*h for h in sizes];y[k][0]+=1;y[k][1]-=1
        witnesses.append(ratio(y,draws))
    assert max(witnesses)==g
    assert all(v<=g for v in witnesses)

pairs=sets=0
for J in range(1,5):
    orders=list(permutations(range(J)))
    for a in orders:
        for b in orders:
            r0={x:i+1 for i,x in enumerate(a)};r1={x:i+1 for i,x in enumerate(b)}
            delta=[r0[j]-r1[j] for j in range(J)];m,M=min(delta),max(delta)
            values=[]
            for k in range(J+1):
                for E in combinations(range(J),k):
                    d=min(r0[j] for j in E)-min(r1[j] for j in E) if E else 0
                    assert m<=d<=M;values.append(d);sets+=1
            assert min(values)==m and max(values)==M
            if a!=b:assert m<0<M
            pairs+=1
print(f'PASS: 3 exact variance witness cases; {pairs} permutation pairs; {sets} crossing sets (synthetic).')
