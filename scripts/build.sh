#!/usr/bin/env bash
set -Eeuo pipefail
export WORK=${WORK:-"$PWD/.work"}
mkdir -p "$WORK" dist
stage=环境
trap 'echo "失败阶段 $stage 行 $LINENO" >&2; if test -f "$WORK/out/.config"; then cp "$WORK/out/.config" dist/; fi' ERR
echo "运行器 ${RUNNER_NAME:-local} 方案 polaris 4.9.186 KernelSU v0.9.5 Nova 未启用 获取→配置→编译→检查→打包"
cat /etc/os-release
lscpu
free -h
df -h .
cat sources.lock
stage=获取
while read -r name repo _branch sha; do
  path=$WORK/$name
  if [[ ! -d $path/.git ]]; then
    git init -q "$path"
    depth=(--depth=1)
    if [[ $name == ks ]]; then depth=(); fi
    git -C "$path" fetch "${depth[@]}" "https://github.com/$repo.git" "$sha"
    git -C "$path" checkout --detach "$sha"
  fi
  test "$(git -C "$path" rev-parse HEAD)" = "$sha"
  git -C "$path" diff --quiet HEAD
done <sources.lock
stage=补丁
for patch in patches/*.patch; do
  [[ -f $patch ]] || continue
  git -C "$WORK/kernel" apply --check "$PWD/$patch"
  git -C "$WORK/kernel" apply "$PWD/$patch"
  sha256sum "$patch" >>dist/patches.txt
done
stage=编译
bash scripts/compile.sh
stage=检查打包
bash scripts/package.sh
