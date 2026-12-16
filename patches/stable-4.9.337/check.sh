#!/usr/bin/env bash
set -euo pipefail
file=$(mktemp)
gh api repos/gregkh/linux/compare/v4.9.186...v4.9.187 -H 'Accept: application/vnd.github.diff' >"$file"
echo "fc66aa40d87b1bd2cf52478ebe00e265803065d660f6c7747114aaa3ef32d6a3  $file" | sha256sum -c -
git -C "${1:?请指定基线源码目录}" apply --check "$file"
