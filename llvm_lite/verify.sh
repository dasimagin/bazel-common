#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
version=$(python3 llvm_lite/pack.py --version)
set -- "$(pwd)/out/llvm-lite-$version-"*.tar.zst
test "$#" = 1
archive="$1"
(cd out && shasum -a 256 -c "$(basename "$archive").sha256")
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
mkdir "$work/tools"
zstd -dc "$archive" | tar xf - -C "$work/tools"
cp .bazelversion llvm_lite/smoke/* "$work/"
cd "$work"
cat > MODULE.bazel <<MODULE
module(name = "llvm_lite_smoke")
bazel_dep(name = "rules_cc", version = "0.2.29")
bazel_dep(name = "toolchains_llvm", version = "1.14.0")
llvm = use_extension("@toolchains_llvm//toolchain/extensions:llvm.bzl", "llvm")
llvm.toolchain(
    name = "llvm_toolchain",
    llvm_version = "$version",
    urls = {"": ["file://$archive"]},
    sha256 = {"": "$(cut -d' ' -f1 "$archive.sha256")"},
)
use_repo(llvm, "llvm_toolchain")
register_toolchains("@llvm_toolchain//:all")
MODULE
major_flag="-DEXPECTED_CLANG_MAJOR=${version%%.*}"
bazel --batch --output_base="$work/base" build -c dbg --conlyopt="$major_flag" //:demo
test "$(bazel-bin/demo)" = 42
tools/bin/clang-format --dry-run --Werror answer.c main.cc
tools/bin/clang-tidy --checks=readability-braces-around-statements answer.c -- -std=c23 "$major_flag"
tools/bin/llvm-ar --version
if [[ $(uname) == Darwin ]]; then
  tools/bin/ld64.lld --version
else
  tools/bin/ld.lld --version
fi
tools/bin/lldb --no-lldbinit -b -o "image lookup -n answer" bazel-bin/demo
