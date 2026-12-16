"""Locally inspect an Android boot v0-v2 backup without running its contents."""
import argparse, difflib, gzip, json, struct, zipfile
from pathlib import Path
from image import inspect, sha

p = argparse.ArgumentParser()
p.add_argument('zip', type=Path)
p.add_argument('--boot', type=Path)
p.add_argument('--config', type=Path)
p.add_argument('--output', type=Path, required=True)
p.add_argument('--candidate', type=Path)
p.add_argument('--capacity', type=int)
a = p.parse_args()
out = a.output
out.mkdir(mode=0o700, parents=True, exist_ok=False)
with zipfile.ZipFile(a.zip) as z:
    if z.testzip() or z.namelist().count('Image.gz-dtb') != 1:
        raise ValueError('ZIP 校验失败')
    kernel = z.read('Image.gz-dtb')
    (out/'anykernel.sh').write_bytes(z.read('anykernel.sh'))
    (out/'Image.gz-dtb').write_bytes(kernel)
ref = json.loads(Path('configs/reference.json').read_text())
result = dict(zip_sha256=sha(a.zip.read_bytes()), image=inspect(kernel),
              matches_release=sha(kernel)==ref['sha256'])
if a.boot:
    b = a.boot.read_bytes()
    if b[:8] != b'ANDROID!':
        raise ValueError('Boot magic 错误')
    size,_,rs,_,second,_,_,page,version = struct.unpack_from('<9I',b,8)
    if version > 2 or page not in (2048,4096,8192,16384) or not size:
        raise ValueError('不支持此 Boot 头')
    def align(n):
        return (n+page-1)//page*page
    offset = page+align(size)
    if offset+rs+align(second)>len(b):
        raise ValueError('Boot 截断')
    original,ramdisk = b[page:page+size],b[offset:offset+rs]
    (out/'boot.kernel').write_bytes(original)
    (out/'ramdisk.bin').write_bytes(ramdisk)
    result.update(boot_sha256=sha(b),ramdisk_sha256=sha(ramdisk),
                  boot_matches_zip=original==kernel,boot_image=inspect(original))
    if a.candidate:
        minimum = page+align(a.candidate.stat().st_size)+align(rs)+align(second)
        result['lower_bound_before_extra_sections_and_signing']=minimum
        if a.capacity is None or minimum>a.capacity:
            raise ValueError('未提供容量或最小估算已超限')
if a.config:
    c = a.config.read_bytes()
    if c.startswith(b'\x1f\x8b'):
        c = gzip.decompress(c)
    result['config_matches_release'] = sha(c)==ref['config']
    (out/'config.diff').write_text(''.join(difflib.unified_diff(
        Path('configs/reference.config').read_text().splitlines(True),
        c.decode().splitlines(True),'release','phone')))
(out/'report.json').write_text(json.dumps(result,indent=2))
