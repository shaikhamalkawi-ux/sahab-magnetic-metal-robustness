"""Run staged public-source S54 replay without private archives or network access."""
import hashlib,json,shutil,subprocess,sys,tempfile,datetime,time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
P=Path(__file__).resolve().parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert __debug__, 'Do not use python -O'
manifest=dict((n.strip(),h) for h,n in [l.split(maxsplit=1) for l in (P/'SHA256SUMS.txt').read_text().splitlines()])
assert all((P/n).is_file() and sha(P/n)==h for n,h in manifest.items()), 'Package hash mismatch'
expected=json.loads((P/'EXPECTED_OUTPUT_SHA256.json').read_text())
assert all(sha(P/'reference_outputs'/n)==h for n,h in expected.items())
steps={'uncertainty':['run.py','verify.py'],'sign':['run_fuzzy.py','verify_fuzzy.py'],'joint':['run_joint.py'],'sampling':['run_sampling.py','verify_sampling.py','small_stratum_sensitivity.py'],'loso':['run_transfer.py','verify_transfer.py']}
output=P/('replay_'+datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%S%fZ'));output.mkdir()
start=time.monotonic()
with tempfile.TemporaryDirectory(prefix='s54_clean_') as t:
 q=Path(t);shutil.copytree(P/'inputs',q/'inputs')
 for stage,names in steps.items():
  (q/stage).mkdir()
  for n in names+(['parent_math.py'] if stage=='loso' else []):shutil.copy2(P/stage/n,q/stage/n)
 def run(stage):
  print('START',stage,flush=True)
  for n in steps[stage]:
   with (output/(stage+'_'+n+'.log')).open('w') as log:
    subprocess.run([sys.executable,str(q/stage/n)],cwd=q/stage,stdout=log,stderr=subprocess.STDOUT,check=True)
  print('PASS',stage,flush=True)
 with ThreadPoolExecutor(max_workers=3) as pool:
  loso=pool.submit(run,'loso');run('uncertainty');sign=pool.submit(run,'sign');run('joint');sampling=pool.submit(run,'sampling');sign.result();loso.result();sampling.result()
 actual={}
 for stage in steps:
  for path in (q/stage).rglob('*'):
   if path.is_file() and path.suffix in ('.csv','.json'):
    rel=path.relative_to(q).as_posix();actual[rel]=sha(path)
    dest=output/rel;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(path,dest)
 assert set(actual)==set(expected),(set(actual)-set(expected),set(expected)-set(actual))
 diff=[n for n,h in expected.items() if actual[n]!=h];assert diff==['loso/outputs/QA.json'],diff
 a=json.loads((P/'reference_outputs'/diff[0]).read_text());b=json.loads((output/diff[0]).read_text())
 assert a['counts'].pop('parent_manifest')==26 and b['counts'].pop('curated_input_files')==2
 assert a==b,'Scientific count mismatch'
 result={'status':'PASS','python':sys.version,'manifest_payloads_checked':len(manifest),'output_files':len(actual),'byte_identical_outputs':len(actual)-1,'packaging_only_QA_difference':diff[0],'old_parent_manifest_count':26,'new_curated_input_files':2,'all_other_QA_fields_exact_match':True,'expected_sha256':expected,'actual_sha256':actual,'elapsed_seconds':round(time.monotonic()-start,3)}
 (output/'REPLAY_QA.json').write_text(json.dumps(result,indent=2)+'\n')
 print('PASS: 22/23 output byte matches; remaining QA differs only in packaging counter. Output:',output,flush=True)
