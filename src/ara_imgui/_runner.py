"""Windowed native runner for :class:`ara_imgui.App`.

The native library owns the GLFW window, the OpenGL 3 context and the Dear
ImGui context (``ara_run`` in ``native/shim.cpp``). This module supplies the
Python side: it forwards the ``render``/``update`` callbacks once per frame,
propagates Python exceptions safely across the C boundary, and calls
``terminate`` when the loop is over.

The runner is deliberately small and dependency-free. It is not a public module
yet; :class:`ara_imgui.App` wraps it in a later slice.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Callable

from . import _binding

__all__ = ["RunnerError", "run"]


class RunnerError(_binding.NativeError):
    """The native windowed runner could not start or failed while running."""


def run(
    title: str = "Ara_imgui",
    width: int = 800,
    height: int = 600,
    render: Callable[[], None] | None = None,
    update: Callable[[], None] | None = None,
    terminate: Callable[[], None] | None = None,
    *,
    font_path: str | Path | None = None,
    font_size: float = 18.0,
    visible: bool = True,
    ini_path: str | Path | None = None,
    max_frames: int | None = None,
) -> None:
    """Open a native window and run the Dear ImGui frame loop.

    ``update`` runs before ``render`` on every frame. The window closes when the
    user asks it to, when a callback fails, or after ``max_frames`` frames
    (used by tests). ``terminate`` is called once after the loop, even when a
    callback raises.

    ``font_size`` applies to a custom ``font_path`` only; without one the
    built-in Dear ImGui pixel font keeps its native 13 px size.

    The loop must run on the process main thread on macOS. A Python exception
    raised by a callback stops the loop, tears the native window down and is
    re-raised unchanged.
    """
    native = _binding.function("ara_run")

    state: dict[str, Any] = {"error": None, "frames": 0}

    def frame_callback(_user_data: int) -> int:
        try:
            if update is not None:
                update()
            if render is not None:
                render()
        except BaseException as error:  # noqa: BLE001 - re-raised below
            state["error"] = error
            return 1

        state["frames"] += 1
        if max_frames is not None and state["frames"] >= max_frames:
            return 1
        return 0

    trampoline = _binding.FrameCallback(frame_callback)
    title_bytes = str(title).encode("utf-8")
    font_bytes = None if font_path is None else str(font_path).encode("utf-8")
    ini_bytes = None if ini_path is None else str(ini_path).encode("utf-8")

    try:
        result = native(
            title_bytes,
            int(width),
            int(height),
            1 if visible else 0,
            font_bytes,
            float(font_size),
            ini_bytes,
            trampoline,
            None,
        )
    finally:
        if terminate is not None:
            terminate()

    if state["error"] is not None:
        raise state["error"]

    if result != 0:
        message = _binding.last_error() or "native windowed runner failed"
        raise RunnerError(message)
