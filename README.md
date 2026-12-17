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
