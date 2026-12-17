#!/usr/bin/env bash
set -Eeuo pipefail
export WORK=${WORK:-"$PWD/.work"}
mkdir -p "$WORK" dist
stage=环境
trap 'echo "失败阶段 $stage 行 $LINENO" >&2; if test -f "$WORK/out/.config"; then cp "$WORK/out/.config" dist/; fi' ERR
echo "运行器 ${RUNNER_NAME:-local} 方案 polaris 4.9.337 SukiSU Nova builtin-new 5a3ec414 获取→配置→编译→检查→打包"
cat /etc/os-release
lscpu
free -h
df -h .
cat sources.lock
stage=获取
while read -r name repo _branch sha; do
  if [[ $name == vendor ]]; then
    git -C "$WORK/kernel" fetch --depth=1 "https://github.com/$repo.git" "$sha"
    test "$(git -C "$WORK/kernel" rev-parse FETCH_HEAD)" = "$sha"
    git -C "$WORK/kernel" restore --source="$sha" --staged --worktree --pathspec-from-file="$PWD/stable/overlay.list"
    sha256sum stable/overlay.list >>dist/patches.txt
    continue
  fi
  path=$WORK/$name
  if [[ ! -d $path/.git ]]; then
    git init -q "$path"
    depth=(--depth=1)
    git -C "$path" fetch "${depth[@]}" "https://github.com/$repo.git" "$sha"
    git -C "$path" checkout --detach "$sha"
  fi
  test "$(git -C "$path" rev-parse HEAD)" = "$sha"
  git -C "$path" diff --quiet HEAD
done <sources.lock
stage=补丁
for spec in kernel:stable/compat.patch nova:nova/offline.patch; do
  patch=${spec#*:}
  git -C "$WORK/${spec%:*}" apply --check "$PWD/$patch"
  git -C "$WORK/${spec%:*}" apply "$PWD/$patch"
  sha256sum "$patch" >>dist/patches.txt
done
test ! -e "$WORK/ks"
test ! -e "$WORK/kernel/KernelSU"
for patch in patches/*.patch; do
  [[ -f $patch ]] || continue
  git -C "$WORK/kernel" apply --check "$PWD/$patch"
  git -C "$WORK/kernel" apply "$PWD/$patch"
  sha256sum "$patch" >>dist/patches.txt
done
grep -qx 'SUBLEVEL = 337' "$WORK/kernel/Makefile"
if grep -nE 'ksu_handle_|ksu_sid' "$WORK/kernel"/{fs/{exec,open,read_write,stat}.c,drivers/input/input.c,security/selinux/hooks.c}; then
  echo "发现旧版接入冲突"
  exit 1
fi
stage=编译
bash scripts/compile.sh
stage=检查打包
bash scripts/package.sh
