"""Repackage a verified upstream LLVM archive for the current host."""

import argparse
import hashlib
import os
import platform
import subprocess
import tarfile
import tempfile
from pathlib import Path, PurePosixPath

VERSION = "23.1.5"
HOSTS = {
    ("Darwin", "arm64"): ("macOS-ARM64", "503de30ef90311e0b143623801b19af2250adac6d69faed65ad0051170202e3b"),
    ("Linux", "x86_64"): ("Linux-X64", "c3107384835f788768f614db610e87fba7077f125ca950eb02a78bab0a308065"),
    ("Linux", "aarch64"): ("Linux-ARM64", "830ceb70edf63849ce66e97bf85310a3bf2bdd04c860a9f2fa4ef1560e290cef"),
}
LICENSE_SHA = "8d85c1057d742e597985c7d4e6320b015a9139385cff4cbae06ffc0ebe89afee"
MAJOR = VERSION.split(".")[0]
TOOLS = set(f"""
clang clang-{MAJOR} clang++ clang-cpp clang-format clang-tidy
lldb lldb-argdumper lldb-server lld ld.lld ld64.lld llvm-ar llvm-ranlib
llvm-libtool-darwin
""".split())
# toolchains_llvm also declares these files as inputs of its Bazel actions.
TOOLS.update("""
clangd llvm-as llvm-cov llvm-dwp llvm-nm llvm-objcopy llvm-objdump
llvm-profdata llvm-strip
""".split())


def keep(path):
    if path.parent == PurePosixPath("bin"):
        return path.name in TOOLS
    parts = path.parts
    if parts[0] == "include":
        return "c++" in parts
    if parts[0] != "lib":
        return False
    if parts[:2] == ("lib", "clang"):
        return True
    if path.name.startswith(("libc++", "libunwind")):
        return True
    return path.name.startswith(("liblldb", "libLLVM", "libclang-cpp")) and (
        ".so" in path.name or path.name.endswith(".dylib")
    )


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def download(url, path):
    subprocess.run(["curl", "-fsSL", "--retry", "3", "-o", path, url], check=True)


def extract(archive, dest):
    # Stream past unwanted files so the full distribution never lands on disk.
    with subprocess.Popen(["zstd", "--long=31", "-dc", archive], stdout=subprocess.PIPE) as proc:
        with tarfile.open(fileobj=proc.stdout, mode="r|") as tar:
            for item in tar:
                parts = PurePosixPath(item.name).parts
                if len(parts) > 1 and keep(PurePosixPath(*parts[1:])):
                    tar.extract(item, dest, filter="data")
        # Drain any trailing archive padding.
        while proc.stdout.read(65536):
            pass
        if proc.wait():
            raise RuntimeError("zstd decompression failed")
    root, = dest.iterdir()
    for path in root.rglob("*"):
        if path.is_symlink() and not path.exists():
            raise RuntimeError(f"Missing symlink target for {path.relative_to(root)}")
    return root


def pack(root, output):
    with subprocess.Popen(["zstd", "-q", "--ultra", "-22", "-T2", "-f", "-o", output], stdin=subprocess.PIPE) as proc:
        with tarfile.open(fileobj=proc.stdin, mode="w|") as tar:
            for path in sorted(root.rglob("*")):
                if path.is_dir() and not path.is_symlink():
                    continue
                info = tar.gettarinfo(str(path), path.relative_to(root).as_posix())
                info.uid = info.gid = info.mtime = 0
                info.uname = info.gname = ""
                if info.isfile():
                    with path.open("rb") as f:
                        tar.addfile(info, f)
                else:
                    tar.addfile(info)
        proc.stdin.close()
        if proc.wait():
            raise RuntimeError("zstd compression failed")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--version", action="version", version=VERSION)
    parser.add_argument("--archive", type=Path, help="Use a local copy of the upstream tar.zst")
    args = parser.parse_args()
    host, expected = HOSTS[platform.system(), platform.machine()]
    name = f"LLVM-{VERSION}-{host}.tar.zst"
    output = Path("out") / f"llvm-lite-{VERSION}-{host}.tar.zst"
    output.parent.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as work:
        source = args.archive or Path(work) / name
        if not args.archive:
            download(f"https://github.com/llvm/llvm-project/releases/download/llvmorg-{VERSION}/{name}", source)
        original_size = source.stat().st_size
        if digest(source) != expected:
            raise ValueError(f"SHA-256 mismatch for {name}")
        root = extract(source, Path(work) / "extract")
        license_file = root / "LICENSE.TXT"
        download(f"https://raw.githubusercontent.com/llvm/llvm-project/llvmorg-{VERSION}/llvm/LICENSE.TXT", license_file)
        if digest(license_file) != LICENSE_SHA:
            raise ValueError("LLVM license checksum mismatch")
        pack(root, output)
    checksum = digest(output)
    output.with_suffix(".zst.sha256").write_text(f"{checksum}  {output.name}\n")
    size = output.stat().st_size
    print(f"{output}: {size / 2**20:.1f} MiB, SHA-256 {checksum}")
    if path := os.getenv("GITHUB_OUTPUT"):
        with open(path, "a") as f:
            print(f"sizes={original_size / 2**20:.1f} MiB | {size / 2**20:.1f} MiB | "
                  f"{1 - size / original_size:.1%}", file=f)


if __name__ == "__main__":
    main()
