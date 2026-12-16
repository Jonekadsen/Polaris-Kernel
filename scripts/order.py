"""Keep the gzip member intact and restore the historical find order."""
import json, sys, zlib
from collections import Counter
from pathlib import Path
from image import sha

source, target = map(Path,sys.argv[1:])
data = source.read_bytes()
stream = zlib.decompressobj(31)
stream.decompress(data)
if not stream.eof:
    raise ValueError('gzip 截断')
tail = stream.unused_data
member = data[:len(data)-len(tail)]
blobs = {}
actual = []
while tail:
    size = int.from_bytes(tail[4:8],'big')
    if not 40 <= size <= len(tail) or tail[:4]!=bytes.fromhex('d00dfeed'):
        raise ValueError('DTB 边界错误')
    blob,tail = tail[:size],tail[size:]
    actual.append(sha(blob))
    blobs[actual[-1]] = blob
order = [e['hash'] for e in json.loads(Path('configs/reference.json').read_text())['dtbs']]
if Counter(actual)!=Counter(order):
    raise ValueError('DTB 集合偏离参考包，需人工检查')
print('原始拼接镜像 SHA256',sha(data),'顺序相同',actual==order)
target.write_bytes(member+b''.join(blobs[key] for key in order))
