"""Verify and optionally prepare the exact public-source replays. Stdlib only."""
import argparse,hashlib,io,json,shutil,zipfile
from pathlib import Path

P=Path(__file__).resolve().parent
A=P/'open_source_replays'
S53='Sahab_ENV17_S53_PublicSource_Replay_STAGED.zip'
ARA='Sahab_ENV17_S53_Arapli_Coding_Audit_STAGED.zip'
S54='Sahab_ENV17_S54_PublicSource_Replay_STAGED.zip'
EXPECTED={S53:('71a51ec26981ed90073622879b58df59a292fa8011d541990da6421509bed4fa',21),ARA:('a1bc61e36f7076ed5ca8a71cc66f848508bb434dce80784b075f8ca575429be4',12),S54:('efb99e5cf35df20d02092c5b736ffe4551f4177f1bfbf379f6c4ec6aff3ad58c',52)}
def sha(b):return hashlib.sha256(b).hexdigest()
def checked_archive(name,b):
    digest,count=EXPECTED[name];assert sha(b)==digest,name
    with zipfile.ZipFile(io.BytesIO(b)) as z:
        assert z.testzip() is None
        lines=[x for x in z.read('SHA256SUMS.txt').decode().splitlines() if x.strip()]
        assert len(lines)==count,(name,len(lines),count)
        for ln in lines:
            h,n=ln.split(maxsplit=1);n=n.lstrip('* ').removeprefix('./')
            assert sha(z.read(n))==h,(name,n)
        for n in z.namelist():
            assert not n.startswith(('/', '\\')) and '..' not in Path(n).parts
    print(f'PASS {name}: {count} manifested files, CRC and SHA-256')
    return b

def main():
    assert __debug__, 'Do not use python -O'
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--prepare',type=Path,help='create a NEW replay workspace (must not exist)')
    args=parser.parse_args()
    m=json.loads((A/'S54_parts'/'manifest.json').read_text());assert m['archive']==S54
    parts=[]
    for item in m['parts']:
        b=(A/'S54_parts'/item['name']).read_bytes();assert len(b)==item['size'] and sha(b)==item['sha256'];parts.append(b)
    b54=b''.join(parts);assert len(b54)==m['size'] and sha(b54)==m['sha256']
    archives={S53:checked_archive(S53,(A/S53).read_bytes()),ARA:checked_archive(ARA,(A/ARA).read_bytes()),S54:checked_archive(S54,b54)}
    if args.prepare:
        q=args.prepare.resolve();q.mkdir(parents=True,exist_ok=False);(q/'open_source_replays').mkdir()
        for name,sub in [(S53,'S53'),(ARA,'S53_Arapli'),(S54,'S54')]:
            (q/'open_source_replays'/name).write_bytes(archives[name])
            with zipfile.ZipFile(io.BytesIO(archives[name])) as z:z.extractall(q/sub)
        shutil.copytree(P/'joint_independent',q/'joint_independent')
        print('Prepared exact replay trees:',q)
    print('Public-source archive integrity PASS (85 manifest payloads). No scientific replay implied.')
if __name__=='__main__':main()
