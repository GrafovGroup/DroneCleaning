"""Package only indexable site files plus server rules, with explicit static file modes."""
from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
from hashlib import sha256
from shared import ROOT
def pack():
    artifact=ROOT/'DroneCleaning-WHC.zip'
    tag=sha256(artifact.read_bytes()).hexdigest()[:8]
    folder=ROOT/'work'
    folder.mkdir(exist_ok=True)
    dest=folder/('DroneCleaning-live-'+tag+'.zip')
    with ZipFile(artifact) as master:
        with ZipFile(dest,'w') as w:
            for src in master.namelist():
                if not src.startswith('dronecleaning.ca/') or src.endswith('/'):continue
                name=src.split('/',1)[1]
                assert name and '..' not in name and not name.startswith('/')
                info=ZipInfo(name,date_time=(2026,12,24,12,16,0))
                info.create_system=3
                info.external_attr=0o100644<<16
                w.writestr(info,master.read(src),compress_type=ZIP_DEFLATED)
        with ZipFile(dest) as z:
            assert not z.testzip()
            assert len(z.namelist())==len(master.read('SHA256SUMS').splitlines())
            assert '.htaccess' in z.namelist() and 'index.html' in z.namelist()
            assert all(z.read(f.filename)==master.read('dronecleaning.ca/'+f.filename) and f.external_attr>>16==0o100644 for f in z.infolist())
            print(dest.name,dest.stat().st_size,'bytes',len(z.namelist()),sha256(dest.read_bytes()).hexdigest())
if __name__=='__main__':pack()
