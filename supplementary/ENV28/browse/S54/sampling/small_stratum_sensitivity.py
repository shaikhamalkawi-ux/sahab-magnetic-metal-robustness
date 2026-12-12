"""Post-result operational sensitivity: disallow strata smaller than ceil(N/10).
No modification to original full candidate results or claimed primary optimum.
"""
from pathlib import Path
from fractions import Fraction as F
import csv,collections,math
P=Path(__file__).resolve().parent;O=P/'outputs'
g=collections.defaultdict(list)
with (O/'candidate_bounds.csv').open() as f:
 for r in csv.DictReader(f):
  N=int(r['N']);h=int(r['h']);k=(r['frame'],r['reverse_ties'],r['K'],r['alpha'])
  if r['design']=='SRS' or min(h,N-h)>=math.ceil(N/10):g[k].append(r)
out=[]
for key,rr in g.items():
 for m in ['equal','fuzzy','worst_endpoint']:
  lo=min(F(r[m+'_lower']) for r in rr);hi=min(F(r[m+'_upper']) for r in rr);best=min(rr,key=lambda r:(F(r[m+'_upper']),r['design']!='SRS',F(r['cap']),int(r['h']),int(r['a'])))
  assert lo<=hi<=1
  out.append(dict(frame=key[0],reverse_ties=key[1],K=key[2],alpha=key[3],objective=m,min_stratum=math.ceil(int(best['N'])/10),candidate_count=len(rr),best=best['design'],h=best['h'],a=best['a'],minimax_lower=str(lo),minimax_upper=str(hi),lower_float=f'{float(lo):.12f}',upper_float=f'{float(hi):.12f}',exact_minimax=lo==hi,MS_certified_better=sum(r['design']=='MS' and F(r[m+'_upper'])<1 for r in rr)))
assert len(out)==120
with (O/'small_stratum_sensitivity.csv').open('w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(out[0]));w.writeheader();w.writerows(out)
for r in out:
 if r['reverse_ties']=='False' and r['alpha']=='0' and r['objective']=='fuzzy':print(r['frame'],r['K'],r['min_stratum'],r['candidate_count'],r['best'],r['h'],r['a'],r['lower_float'],r['upper_float'],r['MS_certified_better'])
