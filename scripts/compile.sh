#!/usr/bin/env bash
set -euo pipefail
root=$PWD
cd "${WORK:?}"
mkdir -p out
if [[ ! -L kernel/drivers/kernelsu ]]; then
  ln -s ../../nova/kernel kernel/drivers/kernelsu
fi
test "$(realpath kernel/drivers/kernelsu)" = "$PWD/nova/kernel"
export KBUILD_BUILD_TIMESTAMP="Sun Nov 15 17:24:05 UTC 2026" KBUILD_BUILD_USER=polaris KBUILD_BUILD_HOST=nova-ci KBUILD_BUILD_VERSION=1
export PATH="$PWD/tc/linaro-gcc-4.9/aarch64-linux-gnu/bin:$PWD/tc/linaro-gcc-4.9/arm-linux-gnueabi/bin:$PATH"
args=(-C kernel O="$PWD/out" ARCH=arm64 LD="$PWD/tc/linaro-gcc-4.9/aarch64-linux-gnu/bin/aarch64-linux-gnu-ld" -j"${JOBS:-$(nproc)}")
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
bash kernel/scripts/config --file out/.config -e KSU -e KSU_TAMPER_SYSCALL_TABLE -d KSU_FEATURE_ADBROOT -d KSU_SUSFS -d KPM
make "${args[@]}" "${opts[@]}" olddefconfig
cmp "$root/configs/nova-337.config" out/.config
for key in KSU_TAMPER_SYSCALL_TABLE SECURITY_SELINUX ARCH_SDM845 ARM64 KSU BUILD_ARM64_APPENDED_DTB_IMAGE; do grep -qx "CONFIG_$key=y" out/.config; done
# Nova includes SELinux generated headers even in parallel builds.
make "${args[@]}" "${opts[@]}" security/selinux/
make "${args[@]}" "${opts[@]}" kernel/configs.o
gzip -dc out/kernel/config_data.gz | cmp - out/.config
echo "开始完整编译"
make "${args[@]}" "${opts[@]}" V="${VERBOSE:-0}"
