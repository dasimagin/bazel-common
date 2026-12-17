# Bazel Common

Shared Bazel infrastructure for independent projects.

## LLVM Lite

Build one archive per host from the official LLVM 23.1.5 release. Each
archive provides Clang, clang-format, clang-tidy, LLDB, LLD and LLVM archive
tools, along with the C++ and compiler runtimes and the helper programs
required by Bazel's toolchains_llvm. The host still provides the system SDK.

| Host | GitHub runner |
| --- | --- |
| macOS ARM64 | `macos-15` |
| Linux x86_64 | `ubuntu-24.04` |
| Linux ARM64 | `ubuntu-24.04-arm` |

Verify each upstream SHA-256 before extraction. Test the packaged compiler
on the target host with a C23 library and a C++ program built by Bazel.
Check formatting, static analysis and debug symbols using the same archive.

Run `python3 llvm_lite/pack.py` from the repository root with Python 3.12+,
curl and zstd. Pass `--archive PATH` to reuse an upstream download.
Run `llvm_lite/verify.sh` with Bazelisk to test the archive in `out/`.
The script creates a temporary Bazel consumer with the local archive URL
and checksum.

On Linux the upstream LLDB binary requires `libpython3.14.so.1.0` on the
dynamic loader's search path. CI uses Python 3.14 from actions/setup-python.
