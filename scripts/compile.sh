#!/usr/bin/env bash
set -euo pipefail
root=$PWD
cd "${WORK:?}"
mkdir -p out
if [[ ! -L kernel/drivers/kernelsu ]]; then
  ln -s ../../ks/kernel kernel/drivers/kernelsu
fi
test "$(realpath kernel/drivers/kernelsu)" = "$PWD/ks/kernel"
export KBUILD_BUILD_TIMESTAMP="Fri May 31 15:49:00 UTC 2024" KBUILD_BUILD_USER=runner KBUILD_BUILD_HOST=fv-az1014-487 KBUILD_BUILD_VERSION=1
export PATH="$PWD/tc/linaro-gcc-4.9/aarch64-linux-gnu/bin:$PWD/tc/linaro-gcc-4.9/arm-linux-gnueabi/bin:$PATH"
args=(-C kernel O="$PWD/out" ARCH=arm64 -j"${JOBS:-$(nproc)}")
python3 - "$root/configs/historical.json" >args <<'PY'
import json,sys,os
p=json.load(open(sys.argv[1]))[0]["params"]
for k,v in dict(CC=p["CC"],**p["externalCommand"]).items():
    print(k+"="+os.path.abspath(v.replace("clang13/","tc/",1)))
PY
mapfile -t opts <args
"${opts[0]#CC=}" --version
echo "生成 polaris 配置"
make "${args[@]}" "${opts[@]}" polaris_user_defconfig
for key in ARCH_SDM845 ARM64 KSU BUILD_ARM64_APPENDED_DTB_IMAGE; do grep -qx "CONFIG_$key=y" out/.config; done
echo "开始完整编译"
make "${args[@]}" "${opts[@]}" V="${VERBOSE:-0}"
