"""Freeze an export or checksum all reviewed public paths, after review. Does not stage."""
import sys,hashlib
from pathlib import Path
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(prefix,files,output):
    with Path(output).open('w',encoding='utf-8',newline='\n') as f:
        for p in sorted(files):
            if p.is_symlink() or not p.is_file() or p.stat().st_size>=100000000:raise ValueError(p)
            f.write(f'{digest(p)}  {p.relative_to(prefix).as_posix()}\n')
if __name__=='__main__':
    if sys.argv[1:]==['export']:
        write(Path('site'),[p for p in Path('site').rglob('*') if p.is_file()],'verification/export.sha256')
    elif sys.argv[1:]==['public']:
        import subprocess
        allowed=['.gitattributes','.gitignore','README.md','archive','content','seo','docs','site','project','reference','tools','verification']
        names=subprocess.check_output(['git','ls-files','-z','-c','-o','--exclude-standard','--']+allowed).decode().split('\0')
        write(Path('.'),[Path(n) for n in set(names) if n],'SHA256SUMS')
    else:raise SystemExit('Specify export or public. For the latter use a reviewed Git checkout.')
