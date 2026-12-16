"""Run from project root. Reference ZIP is a local file, never executed."""
import hashlib, json, struct, subprocess, sys, tempfile, zipfile
from pathlib import Path

archive = Path(sys.argv[1])
if hashlib.sha256(archive.read_bytes()).hexdigest() != 'c0fcba0cf0060938c69c66bb63cd8331a2baa7623ec306b71e4fb04d5c2a5d1b':
    raise ValueError('reference ZIP hash mismatch')
kernel = zipfile.ZipFile(archive).read('Image.gz-dtb')
with tempfile.TemporaryDirectory() as folder:
    d = Path(folder)
    page = 4096
    header = b'ANDROID!' + struct.pack('<9I',len(kernel),0,4,0,0,0,0,page,0)
    boot = d/'boot.img'
    boot.write_bytes(header.ljust(page,b'\0') + kernel + bytes(-len(kernel)%page) + b'test' + bytes(page-4))
    for name,capacity in [('valid',boot.stat().st_size),('small',boot.stat().st_size-1)]:
        target = d/name
        cmd = [sys.executable,'scripts/compare.py',archive,'--boot',boot,'--output',target,
               '--candidate',target/'Image.gz-dtb','--capacity',str(capacity),
               '--config','configs/reference.config']
        run = subprocess.run(cmd,stderr=subprocess.PIPE,text=True)
        if name=='valid':
            if run.returncode:
                raise RuntimeError(run.stderr)
            report = json.loads((target/'report.json').read_text())
            assert report['boot_matches_zip'] and report['matches_release'] and report['config_matches_release']
            assert (target/'ramdisk.bin').read_bytes()==b'test'
        else:
            assert run.returncode and '最小估算已超限' in run.stderr, run.stderr
        print(name,'OK')
