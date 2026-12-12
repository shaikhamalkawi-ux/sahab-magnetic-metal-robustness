from pathlib import Path
import hashlib,json,zipfile,tempfile,subprocess,sys
p=Path(__file__).resolve().parents[2]/'supplementary/ENV31/S55/Sahab_S55_Public_Reproducibility.zip'
assert hashlib.sha256(p.read_bytes()).hexdigest()=='27e38597039cd405a237efaa0a77752e40b55219450f7f09d702ce62a572f7b2'
with tempfile.TemporaryDirectory() as d:
 with zipfile.ZipFile(p) as z:
  assert z.testzip() is None
  m=json.loads(z.read('MANIFEST_SHA256.json'))
  assert len(m)==25
  for n,v in m.items():assert hashlib.sha256(z.read(n)).hexdigest()==v,n
  z.extractall(d)
 subprocess.run([sys.executable,str(Path(d)/'verify.py')],check=True)
 for n,v in m.items():assert hashlib.sha256((Path(d)/n).read_bytes()).hexdigest()==v,n
print('PASS: 25 curated payloads and independent exact S55 verifier')
