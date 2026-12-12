from pathlib import Path
import tempfile,zipfile,hashlib,subprocess,sys,json
base=Path(__file__).resolve().parent
zp=base.parent/'open_source_replays/Sahab_ENV17_S54_PublicSource_Replay_STAGED.zip'
assert hashlib.sha256(zp.read_bytes()).hexdigest()=='efb99e5cf35df20d02092c5b736ffe4551f4177f1bfbf379f6c4ec6aff3ad58c'
with tempfile.TemporaryDirectory() as tmp,zipfile.ZipFile(zp) as z:
 assert z.testzip() is None
 for ln in z.read('SHA256SUMS.txt').decode().splitlines():
  if ln.strip():
   h,n=ln.split(maxsplit=1);assert hashlib.sha256(z.read(n.lstrip('* ').removeprefix('./'))).hexdigest()==h
 z.extractall(tmp)
 out=base/'REPLAYED_QA.json'
 subprocess.run([sys.executable,str(base/'verify_joint.py'),tmp,str(out)],check=True)
 assert json.loads(out.read_text())==json.loads((base/'EXPECTED_QA.json').read_text())
 print('Independent joint certificate replay PASS')
