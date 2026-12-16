#!/usr/bin/env bash
set -euo pipefail
read -r repo sha < <(awk '$1=="tc"{print $2,$4}' sources.lock)
path=.work/tc
if [[ ! -d $path/.git ]]; then
  git init -q "$path"
  git -C "$path" fetch --depth=1 "https://github.com/$repo.git" "$sha"
fi
git -C "$path" sparse-checkout set clang linaro-gcc-4.9
git -C "$path" checkout --detach "$sha"
test "$(git -C "$path" rev-parse HEAD)" = "$sha"
