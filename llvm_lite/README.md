# LLVM Lite Bazel module

Use the Git tag for the Bazel rules. The extension pins the LLVM Lite
binary release and verifies the archive for the current host by SHA-256.

Add the following to the root `MODULE.bazel`:

```starlark
bazel_dep(name = "llvm_lite")
git_override(
    module_name = "llvm_lite",
    remote = "https://github.com/dasimagin/bazel-common.git",
    tag = "llvm-lite-bazel-v0.1.0",
    strip_prefix = "llvm_lite",
)

llvm = use_extension("@llvm_lite//:extension.bzl", "llvm")
use_repo(llvm, "llvm_toolchain")
register_toolchains("@llvm_toolchain//:all")
```
