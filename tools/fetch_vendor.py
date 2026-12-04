#!/usr/bin/env python3
"""Fetch the pinned native sources into ``vendor/``.

``vendor/`` is not committed: this script downloads the exact archive URLs from
``vendor/VERSIONS.json``, verifies their SHA-256, and extracts them to the
layout expected by ``native/CMakeLists.txt``::

    vendor/imgui/
    vendor/cimgui/

Only the standard library is used, so the script works in a bare Python
environment without network-installed packages.

Examples::

    python tools/fetch_vendor.py
    python tools/fetch_vendor.py --check
    python tools/fetch_vendor.py --force
"""

from __future__ import annotations

import argparse
import hashlib
import re
import shutil
import sys
import tempfile
import urllib.error
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VENDOR_DIR = ROOT / "vendor"
VERSIONS_FILE = VENDOR_DIR / "VERSIONS.json"

_CHUNK_SIZE = 1024 * 1024

#: Files that prove an extracted tree has the expected version. Entries
#: without a probe are only checked for existence.
_VERSION_PROBES = {
    "imgui": (
        Path("imgui.h"),
        re.compile(r'#define IMGUI_VERSION\s+"([^"]+)"'),
    ),
    "cimgui": (
        Path("cimgui.h"),
        re.compile(r'based on imgui\.h file version "([^"]+)"'),
    ),
    "glfw": (
        Path("CMakeLists.txt"),
        re.compile(r"project\(GLFW VERSION ([0-9]+\.[0-9]+)"),
    ),
}


def _load_versions() -> dict:
    import json

    if not VERSIONS_FILE.is_file():
        raise SystemExit(
            f"Missing {VERSIONS_FILE}. Restore it from git, or create it "
            "with the pinned versions."
        )

    try:
        return json.loads(VERSIONS_FILE.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise SystemExit(f"Cannot read {VERSIONS_FILE}: {exc}") from exc


def _downloadable(entry: dict) -> bool:
    return bool(entry.get("archive") and entry.get("sha256"))


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(_CHUNK_SIZE), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _download(url: str, target: Path) -> None:
    print(f"  downloading {url}")
    request = urllib.request.Request(
        url, headers={"User-Agent": "ara-imgui-fetch-vendor/1"}
    )
    try:
        response = urllib.request.urlopen(request, timeout=120)
        with response, target.open("wb") as handle:
            shutil.copyfileobj(response, handle, _CHUNK_SIZE)
    except (urllib.error.URLError, OSError) as exc:
        raise SystemExit(f"Download failed: {url}\n{exc}") from exc


def _extract(archive: Path, destination: Path) -> None:
    """Extract a GitHub codeload archive, stripping its top-level directory."""
    with tempfile.TemporaryDirectory(prefix="ara_vendor_extract_") as temp_dir:
        temp_path = Path(temp_dir)
        try:
            with zipfile.ZipFile(archive) as bundle:
                bundle.extractall(temp_path)
        except (zipfile.BadZipFile, OSError) as exc:
            raise SystemExit(f"Cannot extract {archive}: {exc}") from exc

        entries = [entry for entry in temp_path.iterdir()]
        if len(entries) != 1 or not entries[0].is_dir():
            raise SystemExit(
                f"Unexpected archive layout in {archive}: expected one "
                "top-level directory"
            )

        if destination.exists():
            shutil.rmtree(destination)
        shutil.copytree(entries[0], destination)


def _probe(name: str, entry: dict, destination: Path) -> str | None:
    """Return an error message when the extracted tree looks wrong."""
    probe = _VERSION_PROBES.get(name)
    if probe is None:
        return None

    relative_path, pattern = probe
    probe_file = destination / relative_path
    if not probe_file.is_file():
        return f"{probe_file} is missing"

    match = pattern.search(probe_file.read_text(encoding="utf-8", errors="replace"))
    if match is None:
        return f"cannot determine the version from {probe_file}"

    expected = entry.get("version")
    if expected and match.group(1) != expected:
        return f"{probe_file} reports version {match.group(1)!r}, expected {expected!r}"
    return None


def fetch(force: bool) -> int:
    versions = _load_versions()
    VENDOR_DIR.mkdir(parents=True, exist_ok=True)

    failures = 0
    with tempfile.TemporaryDirectory(prefix="ara_vendor_") as temp_dir:
        temp_path = Path(temp_dir)

        for name, entry in versions.items():
            if name.startswith("$") or not isinstance(entry, dict):
                continue
            if not _downloadable(entry):
                print(f"{name}: skipped (no pinned archive yet)")
                continue

            destination = VENDOR_DIR / name
            if destination.exists() and not force:
                print(f"{name}: already present in {destination}")
                continue

            print(f"{name} {entry.get('version', '')}:")
            archive = temp_path / f"{name}.zip"
            _download(entry["archive"], archive)

            actual = _sha256(archive)
            expected = entry["sha256"].lower()
            if actual != expected:
                print(
                    f"  error: SHA-256 mismatch for {entry['archive']}\n"
                    f"         expected {expected}\n"
                    f"         actual   {actual}",
                    file=sys.stderr,
                )
                failures += 1
                continue

            print(f"  extracting to {destination}")
            _extract(archive, destination)

            problem = _probe(name, entry, destination)
            if problem:
                print(f"  error: {problem}", file=sys.stderr)
                failures += 1
            else:
                print("  ok")

    if failures:
        return 1

    print("\nvendor/ is ready. Build the library with:")
    print("  python tools/build_native.py")
    return 0


def check() -> int:
    versions = _load_versions()
    failures = 0

    for name, entry in versions.items():
        if name.startswith("$") or not isinstance(entry, dict):
            continue
        if not _downloadable(entry):
            print(f"{name}: skipped (no pinned archive yet)")
            continue

        destination = VENDOR_DIR / name
        if not destination.is_dir():
            print(f"{name}: missing {destination}", file=sys.stderr)
            failures += 1
            continue

        problem = _probe(name, entry, destination)
        if problem:
            print(f"{name}: {problem}", file=sys.stderr)
            failures += 1
        else:
            print(f"{name}: ok ({destination})")

    return 1 if failures else 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check",
        action="store_true",
        help="Only verify the local vendor/ trees; do not download",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Re-download and replace existing vendor/ trees",
    )
    args = parser.parse_args(argv)

    if args.check:
        return check()
    return fetch(force=args.force)


if __name__ == "__main__":
    raise SystemExit(main())
