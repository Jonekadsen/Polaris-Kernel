#!/usr/bin/env bash
set -euo pipefail
out=$WORK/out
dest=$PWD/dist
name=polaris-4.9.337-Nova-builtin-5a3ec414-$(date -u +%Y%m%d)-experimental
cp "$out"/{.config,System.map,Module.symvers} dist/
python3 scripts/order.py "$out/arch/arm64/boot/Image.gz-dtb" dist/Image.gz-dtb
cp sources.lock dist/
grep -q '^4\.9\.337' "$out/include/config/kernel.release"
touch dist/patches.txt
cmp configs/nova-337.config dist/.config
diff -u configs/reference.config dist/.config >dist/config.diff || test "$?" -eq 1
grep -q ' kernelsu_init$' dist/System.map
python3 scripts/check-nova.py
python3 scripts/image.py dist/Image.gz-dtb >dist/image.json
(cd "$out"; find . -name '*.ko' -print0 | tar -czf "$dest/modules.tar.gz" --null -T -)
tar -tzf dist/modules.tar.gz >dist/modules.txt
grep -q "/lcd.ko$" dist/modules.txt
grep -q "/br_netfilter.ko$" dist/modules.txt
tmp=$(mktemp -d)
git -C "$WORK/ak" archive HEAD | tar -x -C "$tmp"
cp dist/Image.gz-dtb "$tmp/"
(
  cd "$tmp"
  sed -i '/^device.name[0-9]/d; /^do.devicecheck=1/a device.name1=polaris' anykernel.sh
  grep -qx device.name1=polaris anykernel.sh
  zip -qr "$dest/$name.zip" ./*
  unzip -t "$dest/$name.zip"
  unzip -p "$dest/$name.zip" Image.gz-dtb | cmp - Image.gz-dtb
)
python3 scripts/manifest.py
(cd dist; sha256sum -- .config Image.gz-dtb *.zip *.json *.txt *.lock *.map *.symvers *.gz config.diff >SHA256SUMS; sha256sum -c SHA256SUMS)
