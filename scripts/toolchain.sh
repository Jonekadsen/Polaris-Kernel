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
# The cache stores only .git, so HEAD may already match while files are absent.
git -C "$path" restore --source="$sha" --worktree -- .
git -C "$path" diff --quiet HEAD
test "$(git -C "$path" rev-parse HEAD)" = "$sha"
