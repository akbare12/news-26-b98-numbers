"""Entry point for the make.fun news-image-20261126 grader (trial-b98).

Stdlib only: this file must run in a bare environment with no Pillow,
no numpy and no third-party packages. It copies the pre-rendered
``entry.png`` (produced at build time by ``gen.py``) into the grader's
output directory and verifies the copy byte for byte.

The grader runs this file from an arbitrary working directory with the
repository copied read-only, so every path here is resolved relative to
this file, never relative to the current working directory.
"""

import hashlib
import os
import shutil
import sys

ENTRY_NAME = "entry.png"
CHUNK = 1024 * 1024  # stream the hash so large images stay cheap on memory


def repo_root():
    """Absolute directory that holds this file and entry.png."""
    return os.path.dirname(os.path.abspath(__file__))


def sha256_file(path):
    """SHA-256 hex digest of a file, streamed in 1 MiB chunks."""
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        while True:
            chunk = handle.read(CHUNK)
            if not chunk:
                break
            digest.update(chunk)
    return digest.hexdigest()


def source_path():
    """Absolute path of the pre-rendered entry image."""
    path = os.path.join(repo_root(), ENTRY_NAME)
    if not os.path.isfile(path):
        raise SystemExit("missing source image: " + path)
    return path


def output_path():
    """Destination inside MAKEFUN_OUTPUT_DIR (default: ./out)."""
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(out_dir, exist_ok=True)
    return os.path.join(out_dir, ENTRY_NAME)


def verify_copy(src, dst):
    """Byte-for-byte check: size and SHA-256 must match the source."""
    src_size = os.path.getsize(src)
    dst_size = os.path.getsize(dst)
    if src_size != dst_size:
        raise SystemExit(
            "size mismatch: src=%d dst=%d" % (src_size, dst_size))
    src_sha = sha256_file(src)
    dst_sha = sha256_file(dst)
    if src_sha != dst_sha:
        raise SystemExit(
            "sha256 mismatch: src=%s dst=%s" % (src_sha, dst_sha))
    return src_size, src_sha


def copy_entry():
    """Copy entry.png to the output dir and verify the copy."""
    src = source_path()
    dst = output_path()
    shutil.copyfile(src, dst)
    size, sha = verify_copy(src, dst)
    return dst, size, sha


def main():
    dst, size, sha = copy_entry()
    print("wrote %s (%d bytes)" % (dst, size))
    print("sha256 %s" % sha)
    return 0


if __name__ == "__main__":
    sys.exit(main())
