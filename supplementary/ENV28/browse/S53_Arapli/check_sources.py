from pathlib import Path
import csv,io,zipfile,xml.etree.ElementTree as ET,hashlib,json,collections,statistics
from decimal import Decimal as D
P=Path(__file__).resolve().parent
# inputs are retained untouched. This audit reads XML values rather than altering XLSX.
EXPECTED={'Ara_XRF.tab.tsv':'7070b28a3e10bf6d4ddb9dbcdae5375fcb5b9dc120d36f67a4983eb0348582bb','Ara_sediment_analyses.tab.tsv':'96e2a959951801acd7c06ba4c1608cac02b69af5af19ebef38e96b661dea3075','Starke_et-al_2025_Ara.zip':'adc243172243075273a61a46af743dcb6a0659da91985df544c278b6163f43d4'}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def tsv(name,doi,width):
    b=(P/name).read_bytes(); meta,tab=b.decode('utf-8-sig').split('*/',1)
    assert '10.1594/PANGAEA.'+doi in meta and 'CC-BY-4.0' in meta
    lines=list(csv.reader(io.StringIO(tab.strip('\r\n')),delimiter='\t'))
    assert all(len(r)==width for r in lines)
    return lines[0],lines[1:]
def sheet(z,suffix):
    ns={'m':'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
    with zipfile.ZipFile(io.BytesIO(z.read(next(n for n in z.namelist() if n.endswith(suffix))))) as w:
        assert w.testzip() is None
        ss=[''.join(t.text or '' for t in s.findall('.//m:t',ns)) for s in ET.fromstring(w.read('xl/sharedStrings.xml')).findall('m:si',ns)]
        root=ET.fromstring(w.read('xl/worksheets/sheet1.xml'))
        rows={}
        for row in root.findall('.//m:sheetData/m:row',ns):
            a={}
            for c in row.findall('m:c',ns):
                col=''.join(x for x in c.attrib['r'] if x.isalpha());v=c.find('m:v',ns)
                if v is not None:a[col]=ss[int(v.text)] if c.get('t')=='s' else v.text
            rows[int(row.attrib['r'])]=a
        # Expand only explicit merge ranges; no general forward fill.
        import re
        for merge in root.findall('.//m:mergeCell',ns):
            a,i,b,j=re.fullmatch(r'([A-Z]+)(\d+):([A-Z]+)(\d+)',merge.get('ref')).groups()
            if a==b and rows[int(i)].get(a) is not None:
                for k in range(int(i),int(j)+1): rows.setdefault(k,{})[a]=rows[int(i)][a]
        head=rows[1]
        return [{head[k]:v for k,v in r.items() if k in head} for i,r in rows.items() if i>1]
def unique(rows,key):
    m={key(r):r for r in rows};assert len(m)==len(rows);return m
for n,h in EXPECTED.items():assert sha(P/n)==h
xh,xt=tsv('Ara_XRF.tab.tsv','983484',76)
ph,pt=tsv('Ara_sediment_analyses.tab.tsv','983485',33)
X=unique(xt,lambda r:r[1]); L=unique(pt,lambda r:r[0]+'-'+str(int(r[1])).zfill(2))
assert all(k.startswith(r[0]+'-') for k,r in X.items())
with zipfile.ZipFile(P/'Starke_et-al_2025_Ara.zip') as z:
    assert z.testzip() is None
    chem=unique([r for r in sheet(z,'4_data_Ara_pXRF.xlsx') if r.get('SAMPLE','').startswith('Ara-')],lambda r:r['SAMPLE'])
    lab=unique([r for r in sheet(z,'3_data_Ara_lab.xlsx') if r.get('sediment sequence','').startswith('Ara-') and r.get('ID')],lambda r:r['sediment sequence']+'-'+str(int(r['ID'])).zfill(2))
assert len(X)==292 and len(L)==293 and set(chem)==set(X) and set(lab)==set(L)
assert set(X)<set(L)
# Column mapping checks from actual workbook labels and source TSV headers.
for k in range(4,76):
    name=xh[k].split(' [')[0]
    if name=='Elements oth': name='Bal'
    if name=='Elements oth e': name='Bal Error'
    if name.endswith(' e'):name=name[:-2]+' Error'
    assert name in next(iter(chem.values())),name
    for sid,r in X.items():assert D(r[k])==D(chem[sid][name]),(sid,name,r[k],chem[sid][name])
for sid,r in X.items():assert r[2:4]==[chem[sid]['Type'],chem[sid]['Units']]==['Mining','ppm']
# Compare source lab depth and auxiliary values explicitly; use rounding tolerances for TSV export precision.
cols={2:'upper boundary [cm]',3:'lower boundary [cm]',4:'depth',11:'EC mean',15:'pH mean',29:'XLF *10^-8 (m3/kg)'}
phys=[]; msratios=[]; counts=collections.Counter(); other=[]
for sid,r in L.items():
    o=lab[sid];rec={'sample_id':sid,'chemistry_present':sid in X}
    for k,n in cols.items():
        a,b=r[k],o.get(n,'')
        rec[n+'_xlsx']=b;rec[n+'_tsv']=a
        if not a or not b:
            counts[n+'_missing_pair']+=1
            if a!=b:other.append((sid,n,a,b))
        else:
            expected=D(b)*(100 if k==29 else 1)
            # TSV appears rounded in reported columns, susceptibility exported to six decimals before trailing zeroes.
            tol=D('0.0001') if k==29 else D('0.00000001')
            if abs(D(a)-expected)<=tol:counts[n+'_match']+=1
            else:other.append((sid,n,a,b))
            if k==29 and D(b)!=0:msratios.append(float(D(a)/D(b)))
    phys.append(rec)
# Original concentrations and error values, no inferred correction.
totals=[sum(D(r[k]) for k in range(4,76,2)) for r in X.values()]
counts_met={}
for e in ['Fe','Mn','Cu','Ni','Zn']:
    k=xh.index(e+' [mg/kg]'); pairs=[(D(r[k]),D(r[k+1])) for r in X.values()];assert all(err>0 for v,err in pairs)
    counts_met[e]={'stored_min':float(min(v for v,_ in pairs)),'stored_max':float(max(v for v,_ in pairs)),'stored_exact_100':sum(v==100 for v,_ in pairs),'stored_negative':sum(v<0 for v,_ in pairs),'stored_below_4err':sum(v<4*err for v,err in pairs),'hypothesis_div100_below_4err':sum(v/100<4*err for v,err in pairs),'hypothesis_div100_and_err_div100_below_4err':sum(v/100<4*err/100 for v,err in pairs)}
assert min(totals)==99986227 and max(totals)==99986971
result={'inputs_sha256':EXPECTED,'chemistry_rows':len(X),'physical_rows':len(L),'joint_keys':len(X.keys()&L.keys()),'missing_chemistry_keys':sorted(L.keys()-X.keys()),'cores':dict(collections.Counter(r[0] for r in pt)),'numeric_chemistry_cells_exact_match':len(X)*72,'chemistry_units_and_measurement_type_match':len(X),'concentration_sum_including_balance_min_max':[int(min(totals)),int(max(totals))],'metal_counts':counts_met,'physical_comparisons':dict(counts),'physical_unmatched_values':other,'magnetic_tsv_over_xlsx_numeric_ratio_range':[min(msratios),max(msratios)],'scope':'No source-authorized conversion or new performance calculation. Numeric MS ratio about 100; unit labels XLSX 10^-8 versus TSV 10^-6 imply a factor 10,000 in physical quantity if both interpreted literally. Original depth header cm, TSV header m; same numbers, so factor 100 in literal depth interpretation. Neither assumed corrected. The source paper describes fourfold error detection and excludes elements with over 10 percent below detection. Under concentration-only /100, Zn count 46/292 is inconsistent with the retained Zn panel. Source-holder clarification required.'}
(P/'QA.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
with (P/'PHYSICAL_CROSSWALK.csv').open('w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=phys[0]);w.writeheader();w.writerows(phys)
print(json.dumps(result,ensure_ascii=False,indent=2))
