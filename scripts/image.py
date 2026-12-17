import hashlib, json, pathlib, re, subprocess, sys, zlib

def sha(data):
    return hashlib.sha256(data).hexdigest()

def inspect(data):
    stream = zlib.decompressobj(31)
    image = stream.decompress(data)
    if not stream.eof or image[56:60] != b'ARM\x64':
        raise ValueError('ARM64/gzip 格式错误')
    version = re.search(rb'Linux version 4\.9\.(?:186|337)[^\0\n]+', image).group().decode()
    start = image.index(b'IKCFG_ST\x1f\x8b') + 8
    config = zlib.decompress(image[start:],31)
    if b'CONFIG_KSU=y\n' not in config:
        raise ValueError('缺少 KernelSU')
    dtbs = []
    tail = stream.unused_data
    while tail:
        n = int.from_bytes(tail[4:8],'big')
        if tail[:4] != bytes.fromhex('d00dfeed') or not 40 <= n <= len(tail):
            raise ValueError('DTB 边界错误')
        blob, tail = tail[:n], tail[n:]
        subprocess.run(['dtc','-q','-q','-I','dtb','-O','dts','-o','/dev/null'],input=blob,check=True)
        dtbs.append(dict(hash=sha(blob),size=n,polaris=b'Polaris' in blob))
    if not any(t['polaris'] for t in dtbs):
        raise ValueError('缺少 Polaris DTB')
    return dict(version=version, size=len(data), sha256=sha(data), config=sha(config),
                raw=sha(image), dtbs=dtbs)

if __name__ == '__main__':
    print(json.dumps(inspect(pathlib.Path(sys.argv[1]).read_bytes()),indent=2))
