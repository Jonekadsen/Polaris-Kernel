"""Compare exported symbol CRCs for this relocatable arm64 4.9 build only."""
from pathlib import Path
import json, re, struct, sys, zlib

BASE = 0xffffff8008080000

def exports(file):
    raw = zlib.decompress(Path(file).read_bytes(),31)
    # R_AARCH64_RELATIVE relocations contain the absolute addends for
    # kernel_symbol.name and the CRC slots in this vendor linker layout.
    pointers = {}
    for m in re.finditer(b'\x03\x04'+bytes(6),raw):
        if not 8 <= m.start() <= len(raw)-16:
            continue
        slot,_,value = struct.unpack_from('<QQQ',raw,m.start()-8)
        if BASE <= slot < BASE+len(raw):
            pointers[slot]=value
    def crc(slot):
        return pointers.get(slot,2**32)<2**32
    blocks=[]
    for start in pointers:
        if not crc(start) or crc(start-8):
            continue
        n=1
        while crc(start+n*8):
            n+=1
        if n>1000:
            blocks.append((start,n))
    [(start,n)]=blocks
    symbols={}
    for k in range(n):
        offset=pointers[start-16*n+16*k+8]-BASE
        name=raw[offset:offset+256].split(b'\x00')[0].decode('ascii')
        if not 0<=offset<len(raw) or not re.fullmatch(r'[A-Za-z0-9_]+',name) or name in symbols:
            raise ValueError('无法验证导出表布局')
        symbols[name]=pointers[start+8*k]
    return symbols

old=exports(sys.argv[1])
new=exports(sys.argv[2])
known={name:int(value,16) for value,name,obj,*_ in
       (line.split() for line in Path(sys.argv[3]).read_text().splitlines()) if obj=='vmlinux'}
if known!=new:
    raise ValueError('重建表与 Module.symvers 不一致')
print(json.dumps(dict(reference=len(old),built=len(new),verified_against_symvers=True,
    removed=sorted(old.keys()-new.keys()),added=sorted(new.keys()-old.keys()),
    changed={k:[hex(old[k]),hex(new[k])] for k in sorted(old.keys()&new.keys()) if old[k]!=new[k]}),indent=2))
