from pathlib import Path
from zipfile import ZipFile
from fractions import Fraction as F
import xml.etree.ElementTree as E
from itertools import permutations
from collections import defaultdict
import hashlib, math, csv, json, sys
P=Path(__file__).resolve().parent;O=P/'results';O.mkdir(exist_ok=True)
f=Path(sys.argv[1]) if len(sys.argv)>1 else P/'mafraq_public.xlsx'
assert hashlib.sha256(f.read_bytes()).hexdigest()=='1f403f49d399643455cffaad47d4445dee8acfba40ca14b6452283bd9e7e6b8b'
assert hashlib.sha1(b'blob '+str(f.stat().st_size).encode()+b'\0'+f.read_bytes()).hexdigest()=='fbd85aa0a54b6dd63a70c979975ec0ab03d376bf'
ns={'s':'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
with ZipFile(f) as z:
 ss=[''.join(t.text or '' for t in x.findall('.//s:t',ns)) for x in E.fromstring(z.read('xl/sharedStrings.xml')).findall('s:si',ns)];D={}
 for c in E.fromstring(z.read('xl/worksheets/sheet1.xml')).findall('.//s:c',ns):
  if (v:=c.find('s:v',ns)) is not None:D[c.get('r')]=ss[int(v.text)] if c.get('t')=='s' else v.text
 def col(n):
  s=''
  while n:n,r=divmod(n-1,26);s=chr(65+r)+s
  return s
 Y={};G={};distance={}
 for i in range(4,36):
  id=int(D['A'+str(i)]);Y[id]={m:tuple(F(D[col(j+10*k)+str(i)]) for k in range(4)) for m,j in [('Cu',5),('Mn',7),('Ni',8),('Zn',10)]};G[id]=D['AZ'+str(i)].strip();distance[id]=F(D['BA'+str(i)])
 assert list(Y)==list(range(1,33)) and len(set(G.values()))==7
 assert all(a>0 for x in Y.values() for z in x.values() for a in z)
scopes=[('N3_all32',['Cu','Mn','Ni'],list(Y)),('N3_distance27',['Cu','Mn','Ni'],[i for i in Y if distance[i]>0]),('N4_all32',['Cu','Mn','Ni','Zn'],list(Y)),('N4_no_Znflag_row11',['Cu','Mn','Ni','Zn'],[i for i in Y if i!=11]),('N4_distance27',['Cu','Mn','Ni','Zn'],[i for i in Y if distance[i]>0])]
rows=[];ledger=[];checks=0;perms=0
for scope,ms,ids in scopes:
 J=len(ms)
 for K in [2,3,4]:
  for qname,q in [('quarter',F(1,4)),('half',F(1,2)),('tenth',F(1,10))]:
   C=defaultdict(F);pos=0;cert=0;n=0
   for group in sorted({G[i] for i in ids}):
    tr=[i for i in ids if G[i]!=group];te=[i for i in ids if G[i]==group];T={m:sorted(sum(Y[i][m][:K]) for i in tr)[-math.ceil(len(tr)*q)] for m in ms}
    assert all(t>0 for t in T.values())
    for i in te:
     n+=1;p={m:sum(Y[i][m][:K-1]) for m in ms};y={m:sum(Y[i][m][:K]) for m in ms};truth={m for m in ms if y[m]>=T[m]};early=any(p[m]>=T[m] for m in ms);assert not early or truth
     pos+=bool(truth);cert+=early;order=sorted(ms,key=lambda m:(-p[m]/T[m],m))
     def cost(o):
      if early:return 0
      # Explicit state-machine replay, no classification by proxy.
      for k,m in enumerate(o,1):
       if y[m]>=T[m]:assert truth;return k
      assert not truth;return J
     a=cost(ms);r=cost(order);u=F(0) if early else F(J+1,len(truth)+1) if truth else F(J);oracle=0 if early else 1 if truth else J
     exp=F(sum(cost(o) for o in permutations(ms)),math.factorial(J));perms+=math.factorial(J);assert exp==u
     assert r==(0 if early else min((k for k,m in enumerate(order,1) if m in truth),default=J));assert oracle<=a<=J and oracle<=r<=J;checks+=1
     for name,v in [('complete',J),('unresolved_full',0 if early else J),('alphabetical',a),('uniform',u),('prefix_ratio',r),('oracle',oracle)]:C[name]+=v
     ledger.append(dict(scope=scope,K=K,threshold=qname,id=i,group=group,truth=int(bool(truth)),prefix_certified=int(early),alphabetical=a,ratio=r,uniform_exact=str(u),oracle=oracle))
   assert n==len(ids)
   rows.append(dict(scope=scope,N=n,J=J,K=K,threshold=qname,positive=pos,prefix_certified=cert,**{k:float(v) for k,v in C.items()},ratio_minus_alpha=float(C['prefix_ratio']-C['alphabetical']),ratio_gain_vs_alpha_pct=float(100*(1-C['prefix_ratio']/C['alphabetical'])) if C['alphabetical'] else None))
assert next(a for a in rows if a['scope']=='N4_all32' and a['K']==4 and a['threshold']=='quarter')['prefix_ratio']==70
for name,rs in [('stage_transfer_summary.csv',rows),('stage_transfer_private.csv',ledger)]:
 with (O/name).open('w',newline='') as w: wr=csv.DictWriter(w,fieldnames=list(rs[0]));wr.writeheader();wr.writerows(rs)
qa=dict(settings=len(rows),specimen_replays=checks,permutation_cost_checks=perms,wrong_labels=0,ratio_wins=sum(x['ratio_minus_alpha']<0 for x in rows),ratio_ties=sum(x['ratio_minus_alpha']==0 for x in rows),ratio_losses=sum(x['ratio_minus_alpha']>0 for x in rows),primary_N3_quarter=[a for a in rows if a['scope']=='N3_all32' and a['threshold']=='quarter'])
(O/'transfer_QA.json').write_text(json.dumps(qa,indent=2)+'\n');print(json.dumps(qa,indent=2));print('ALL QUARTER');[print(x) for x in rows if x['threshold']=='quarter']
