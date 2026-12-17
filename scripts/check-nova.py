"""Check pinned built-in identification and size against the supplied boot v1."""
from pathlib import Path
import zlib

data = Path('dist/Image.gz-dtb').read_bytes()
raw = zlib.decompress(data,31)
for marker in [b'v3.0.0-5a3ec414@builtin-new',b'com.sukisu.nova']:
    if marker not in raw:
        raise SystemExit('Nova 标识缺失 '+marker.decode())
def aligned(size):
    return (size+4095)//4096*4096
# 64 MiB backup, header v1, no second stage or recovery DTBO.
size = 4096+aligned(len(data))+aligned(810283)
if size > 67108864:
    raise SystemExit('超出备份容量')
print('原 ramdisk 估算 Boot 字节数',size,'余量',67108864-size)
