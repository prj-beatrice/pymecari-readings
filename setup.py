"""公式ソースの Bazel ワークスペースに Python 拡張を追加してビルドする。"""

import hashlib
import lzma
import os
import shutil
import subprocess
import sysconfig
import tarfile
import urllib.request
from pathlib import Path

from setuptools import Extension, setup
from setuptools.command.build_ext import build_ext

COMMIT = "994d38eee2924335db26acabe0be9809ee539ede"
RELEASE = "models-20261212"


def download(path, url, digest):
    if not path.exists():
        with urllib.request.urlopen(url, timeout=120) as response:
            path.write_bytes(response.read())
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        path.unlink()
        raise ValueError(f"SHA-256 が一致しません: {url}")
    return path


def prepare(work):
    work.mkdir(parents=True, exist_ok=True)
    source = download(
        work / f"mecari-{COMMIT}.tar.gz",
        f"https://codeload.github.com/google/mecari/tar.gz/{COMMIT}",
        "5545b81d882ddb8d0857faad019bc7dd0a3d73b1cd22be57e9e5c365f39fca9f",
    )
    model = download(
        work / f"{RELEASE}.bin.xz",
        f"https://github.com/google/mecari/releases/download/{RELEASE}/mecari_readings.bin.xz",
        "2f7ab8d895cc6bf65ac4885303ee4cee5c815306b47f6cbbb361aee460cbe6ca",
    )
    with tarfile.open(source) as archive:
        archive.extractall(work, filter="data")
    root = work / f"mecari-{COMMIT}"
    bindings = root / "bindings"
    shutil.copytree("native", bindings, dirs_exist_ok=True)
    shutil.copytree(
        sysconfig.get_path("include"), bindings / "include", dirs_exist_ok=True
    )
    (bindings / "mecari_readings.bin").write_bytes(lzma.decompress(model.read_bytes()))
    return root


def copy_licenses(root, output):
    external = root / f"bazel-{root.name}/external"
    output.mkdir(parents=True, exist_ok=True)
    filename = {"libunibreak": "LICENCE", "marisa-trie": "COPYING.md", "xz": "COPYING"}
    for name in (
        "abseil-cpp",
        "flatbuffers",
        "gloop",
        "googleapis",
        "icu",
        "libunibreak",
        "marisa-trie",
        "protobuf",
        "re2",
        "rules_cc",
        "subako_nlp",
        "tcmalloc",
        "xxhash",
        "xz",
        "zlib",
    ):
        src = external / f"{name}+" / filename.get(name, "LICENSE")
        shutil.copyfile(src, output / f"{name}.txt")
    shutil.copyfile(
        external / "protobuf+/third_party/utf8_range/LICENSE", output / "utf8_range.txt"
    )


class BazelBuild(build_ext):
    def build_extension(self, ext):
        root = prepare(Path(self.build_temp).resolve())
        env = os.environ.copy()
        env.setdefault("CC", "clang-22")
        env.setdefault("CXX", "clang++-22")
        env.setdefault("BAZEL_LINKOPTS", "-fuse-ld=lld")
        # 衝突を避けるためビルド用ツールも含めて libc++ を静的にリンクする。
        subprocess.run(
            [
                "bazel",
                "--batch",
                "build",
                "//bindings:_mecari.abi3.so",
                "--config=opt",
                "--copt=-O3",
                "--copt=-flto=thin",
                "--linkopt=-flto=thin",
                "--linkopt=-Wl,--lto-O3",
                "--repo_env=CC",
                "--repo_env=CXX",
                "--repo_env=BAZEL_LINKOPTS",
                "--repo_env=LD_LIBRARY_PATH",
                "--action_env=LD_LIBRARY_PATH",
                "--host_action_env=LD_LIBRARY_PATH",
                "--repo_env=BAZEL_CXXOPTS=-std=c++20:-stdlib=libc++",
                "--repo_env=BAZEL_LINKLIBS=-Wl,-Bstatic:-lc++:-lc++abi:-Wl,-Bdynamic:-lm",
            ],
            cwd=root,
            env=env,
            check=True,
        )
        dest = Path(self.get_ext_fullpath(ext.name))
        dest.parent.mkdir(parents=True, exist_ok=True)
        binary = root / "bazel-bin/bindings/_mecari.abi3.so"
        subprocess.run(["strip", "--strip-unneeded", "-o", dest, binary], check=True)
        copy_licenses(root, dest.parent / "licenses")


setup(
    ext_modules=[
        Extension("pymecari_readings._mecari", sources=[], py_limited_api=True)
    ],
    cmdclass={"build_ext": BazelBuild},
    options={"bdist_wheel": {"py_limited_api": "cp312"}},
)
