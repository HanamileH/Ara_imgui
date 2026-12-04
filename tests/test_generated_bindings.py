"""Tests for the generated ctypes definitions and their ABI agreement.

The generator consumes the pinned cimgui sources. Its output must be committed
and reproducible (``--check``), and the ctypes layouts must match the real C++
layout reported by ``native/abi_probe.cpp``.
"""

from __future__ import annotations

import ctypes
import enum
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from ara_imgui._generated import enums, structs

ROOT = Path(__file__).resolve().parents[1]
GENERATOR = ROOT / "tools" / "generate_bindings.py"
VENDOR_JSON = (
    ROOT / "vendor" / "cimgui" / "generator" / "output" / "structs_and_enums.json"
)


def test_generated_files_are_up_to_date():
    if not VENDOR_JSON.is_file():
        pytest.skip("vendor/ is not fetched; run 'python tools/fetch_vendor.py'")

    result = subprocess.run(
        [sys.executable, str(GENERATOR), "--check"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stdout + result.stderr


def test_flag_enums_combine():
    flags = enums.ImGuiWindowFlags_
    combined = flags.ImGuiWindowFlags_NoTitleBar | flags.ImGuiWindowFlags_NoResize

    assert int(combined) == 3
    assert combined & flags.ImGuiWindowFlags_NoTitleBar
    assert combined & flags.ImGuiWindowFlags_NoResize
    assert int(flags.ImGuiWindowFlags_None) == 0


def test_plain_enums_are_int_enums():
    assert issubclass(enums.ImGuiWindowFlags_, enum.IntFlag)
    assert issubclass(enums.ImGuiCol_, enum.IntEnum)
    assert int(enums.ImGuiCol_.ImGuiCol_Text) == 0


def test_vec2_layout():
    assert issubclass(structs.ImVec2, ctypes.Structure)
    assert structs.ImVec2.x.offset == 0
    assert structs.ImVec2.y.offset == 4
    assert ctypes.sizeof(structs.ImVec2) == 8


def _find_probe() -> Path | None:
    override = os.environ.get("ARA_ABI_PROBE")
    if override:
        path = Path(override)
        return path if path.is_file() else None

    candidates = [
        path
        for path in (ROOT / "build" / "native").rglob("ara_abi_probe*")
        if path.is_file() and path.suffix in {"", ".exe"}
    ]
    if not candidates:
        return None

    release = [path for path in candidates if "Release" in path.parts]
    return (release or candidates)[0]


@pytest.fixture(scope="module")
def abi_probe() -> dict:
    probe = _find_probe()
    if probe is None:
        message = (
            "ABI probe is not built. Run 'python tools/build_native.py' or set "
            "ARA_ABI_PROBE."
        )
        if os.environ.get("ARA_IMGUI_REQUIRE_NATIVE") == "1":
            raise RuntimeError(message)
        pytest.skip(message)

    result = subprocess.run(
        [str(probe)],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    return json.loads(result.stdout)


def test_struct_layouts_match_cpp(abi_probe: dict):
    assert abi_probe, "the ABI probe returned no structs"

    for name, expected in abi_probe.items():
        cls = getattr(structs, name)
        assert ctypes.sizeof(cls) == expected["size"], (
            f"{name}: ctypes size {ctypes.sizeof(cls)} != C++ size {expected['size']}"
        )
        assert ctypes.alignment(cls) == expected["align"], (
            f"{name}: ctypes alignment {ctypes.alignment(cls)} != "
            f"C++ alignment {expected['align']}"
        )
        for field_name, expected_offset in expected["offsets"].items():
            offset = getattr(cls, field_name).offset
            assert offset == expected_offset, (
                f"{name}.{field_name}: ctypes offset {offset} != "
                f"C++ offset {expected_offset}"
            )
