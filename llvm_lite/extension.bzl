"""Configure toolchains_llvm with the verified LLVM Lite archives."""

load("@toolchains_llvm//toolchain:rules.bzl", "llvm_toolchain")

LLVM_VERSION = "23.1.5"
LLVM_LITE = "llvm-lite-" + LLVM_VERSION
LLVM_URL = "https://github.com/dasimagin/bazel-common/releases/download/" + LLVM_LITE + "-5f48e7fd/" + LLVM_LITE

def _llvm_impl(module_ctx):
    llvm_toolchain(
        name = "llvm_toolchain",
        llvm_version = LLVM_VERSION,
        urls = {
            "darwin-aarch64": [LLVM_URL + "-macOS-ARM64.tar.zst"],
            "linux-aarch64": [LLVM_URL + "-Linux-ARM64.tar.zst"],
            "linux-x86_64": [LLVM_URL + "-Linux-X64.tar.zst"],
        },
        sha256 = {
            "darwin-aarch64": "f2e62bdbd6b35f1dbe697665074cd8464d1cde50fc5b408514d418f1a7b7ed5b",
            "linux-aarch64": "f77cb29e92033907a3da21edf564c7cb506f8f899eb7002e1c9324e41dd4b51c",
            "linux-x86_64": "3cd1d5b2b0f54109f9b1ee39105f7e7371e77b152838f26e6cadd9c36d8bcee6",
        },
    )

    return module_ctx.extension_metadata(reproducible = True)

llvm = module_extension(implementation = _llvm_impl)
