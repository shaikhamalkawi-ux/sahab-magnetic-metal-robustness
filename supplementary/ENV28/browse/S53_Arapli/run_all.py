from pathlib import Path
import hashlib,json,shutil,tempfile,subprocess,sys
P=Path(__file__).resolve().parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert __debug__
for line in (P/'SHA256SUMS.txt').read_text().splitlines():
 h,n=line.split(maxsplit=1);assert sha(P/n)==h
exp=json.loads((P/'EXPECTED_OUTPUT_SHA256.json').read_text())
with tempfile.TemporaryDirectory(prefix='arapli_audit_') as t:
 q=Path(t)
 for n in ['Ara_XRF.tab.tsv','Ara_sediment_analyses.tab.tsv','Starke_et-al_2025_Ara.zip','check_sources.py']:shutil.copy2(P/n,q/n)
 subprocess.run([sys.executable,str(q/'check_sources.py')],cwd=q,check=True)
 actual={n:sha(q/n) for n in exp};assert actual==exp
 print('PASS: 2/2 output files byte-identical')
