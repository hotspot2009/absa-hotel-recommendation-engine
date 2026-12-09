"""Refuse model files whose SHA-256 doesn't match models/SHA256SUMS (punctuator2-security.md, step 5)."""
import hashlib
import os
from pathlib import Path

MODELS_DIR = Path(os.environ.get("ABSA_MODELS_DIR", "models"))


class ModelHashError(Exception):
    pass


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def verify(prefix: str, models_dir: Path = MODELS_DIR) -> None:
    """Check every file listed in SHA256SUMS under `prefix` (for example "punctuator/")."""
    sums = models_dir / "SHA256SUMS"
    if not sums.is_file():
        raise ModelHashError(f"{sums} is missing, so the model files can't be checked.")
    expected = {}
    for line in sums.read_text(encoding="utf-8").splitlines():
        if line.strip():
            digest, name = line.split(maxsplit=1)
            expected[name.lstrip("*")] = digest
    wanted = {name: digest for name, digest in expected.items() if name.startswith(prefix)}
    if not wanted:
        raise ModelHashError(f"SHA256SUMS lists no files under {prefix}")
    for name, digest in sorted(wanted.items()):
        path = models_dir / name
        if not path.is_file():
            raise ModelHashError(f"Model file {path} is missing. See models/README.md for how to get it.")
        actual = _sha256(path)
        if actual != digest:
            raise ModelHashError(
                f"Model file {path} doesn't match models/SHA256SUMS "
                f"(expected {digest[:12]}..., got {actual[:12]}...). Refusing to load it. "
                "Re-download or re-convert it as models/README.md describes.")
