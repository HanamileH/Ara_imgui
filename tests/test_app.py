"""Tests for the public :class:`ara_imgui.App` wiring.

``App.run`` delegates the window and the frame loop to the native runner.  The
tests replace the runner with a recorder, so they exercise the parts that are
App's responsibility -- theme application, the full-size main window and the
callback order -- without opening a real window.
"""

from __future__ import annotations

import os

import pytest

from ara_imgui import _binding, _raw, _runner
from ara_imgui import app as app_module
from ara_imgui.app import App
from ara_imgui.theme import Theme

native_required = pytest.mark.skipif(
    not _binding.is_available(), reason="native library not built"
)


@pytest.fixture()
def captured_run(monkeypatch):
    captured = {}

    def fake_run(**kwargs):
        captured.update(kwargs)

    monkeypatch.setattr(app_module._runner, "run", fake_run)
    return captured


def test_app_run_forwards_window_settings(captured_run):
    app = App("Title", 640, 480, theme=Theme.cherry, font_size=20)
    app.run()

    assert captured_run["title"] == "Title"
    assert captured_run["width"] == 640
    assert captured_run["height"] == 480
    assert captured_run["font_path"] is None
    assert captured_run["font_size"] == 20
    assert captured_run["terminate"] is None


def test_app_run_forwards_terminate(captured_run):
    calls = []
    app = App("Title")
    app.run(terminate=lambda: calls.append("terminate"))

    captured_run["terminate"]()
    assert calls == ["terminate"]


def test_app_run_passes_a_loaded_font(captured_run, tmp_path):
    font = tmp_path / "test.ttf"
    font.write_bytes(b"not a real font")

    app = App("Title")
    app.load_font(font, font_size=22)
    app.run()

    assert captured_run["font_path"] == str(font)
    assert captured_run["font_size"] == 22


def test_load_font_requires_an_existing_file(tmp_path):
    app = App("Title")
    with pytest.raises(Exception, match="does not exist"):
        app.load_font(tmp_path / "missing.ttf")


def test_load_font_without_arguments_uses_the_platform_default(
    monkeypatch, tmp_path
):
    font = tmp_path / "default.ttf"
    font.write_bytes(b"font")
    monkeypatch.setitem(app_module._DEFAULT_FONTS, "fake-platform", str(font))
    monkeypatch.setattr(app_module.sys, "platform", "fake-platform")

    app = App("Title")
    app.load_font()
    assert app.font_path == str(font)
    assert app.font_size == 18


def test_load_font_keeps_the_configured_font(monkeypatch, tmp_path):
    font = tmp_path / "configured.ttf"
    font.write_bytes(b"font")

    app = App("Title", font_path=str(font))
    monkeypatch.setattr(app_module.sys, "platform", "fake-platform")

    app.load_font(font_size=30)
    assert app.font_path == str(font)
    assert app.font_size == 30


def test_load_default_font_resets_the_font():
    app = App("Title", font_path="C:/some/font.ttf", font_size=25)
    app.load_default_font()
    assert app.font_path is None
    assert app.font_size == 18


@native_required
def test_app_run_applies_the_theme_and_wraps_the_callbacks(captured_run):
    order = []

    app = App("Title", theme=Theme.cherry)
    app.run(
        render=lambda: order.append("render"),
        update=lambda: order.append("update"),
    )

    context = _raw.create_context()
    try:
        _raw.get_io().display_size = (640, 480)
        _raw.get_io().delta_time = 1 / 60
        _raw.new_frame()

        captured_run["update"]()
        captured_run["render"]()

        _raw.render()
    finally:
        _raw.destroy_context(context)

    assert order == ["update", "render"]
    # The theme is applied exactly once, on the first frame.
    assert app._update_theme is False


@native_required
def test_app_run_applies_the_theme_to_the_native_style(captured_run):
    app = App("Title", theme=Theme.cherry)
    app.run()

    context = _raw.create_context()
    try:
        _raw.get_io().display_size = (640, 480)
        _raw.get_io().delta_time = 1 / 60
        _raw.new_frame()
        captured_run["update"]()
        _raw.render()

        assert _raw.get_style().frame_rounding == pytest.approx(3.0)
    finally:
        _raw.destroy_context(context)


@native_required
def test_app_run_without_callbacks_still_opens_the_main_window(captured_run):
    app = App("Title")
    app.run()

    context = _raw.create_context()
    try:
        _raw.get_io().display_size = (640, 480)
        _raw.get_io().delta_time = 1 / 60
        _raw.new_frame()
        captured_run["update"]()
        captured_run["render"]()
        _raw.render()
    finally:
        _raw.destroy_context(context)


@native_required
def test_app_runs_on_the_real_windowed_backend(monkeypatch):
    """End-to-end check: App -> runner -> GLFW/OpenGL3 -> callbacks."""
    original_run = _runner.run

    def hidden_run(**kwargs):
        kwargs["visible"] = False
        kwargs["max_frames"] = 2
        return original_run(**kwargs)

    monkeypatch.setattr(app_module._runner, "run", hidden_run)

    events = []
    app = App("App windowed test", 320, 200, theme=Theme.cherry)

    def update():
        events.append(("update", _raw.get_frame_count()))

    def render():
        events.append(("render", _raw.get_frame_count()))
        _raw.text("app windowed test")

    try:
        app.run(
            render=render,
            update=update,
            terminate=lambda: events.append(("terminate",)),
        )
    except _runner.RunnerError as error:
        message = str(error)
        if not any(
            marker in message
            for marker in ("glfwInit", "glfwCreateWindow", "OpenGL", "GLX", "WGL")
        ):
            raise
        if os.environ.get("ARA_IMGUI_REQUIRE_WINDOW") == "1":
            raise
        pytest.skip(f"windowed backend unavailable on this host: {message}")

    assert events[-1] == ("terminate",)
    frames = [event[1] for event in events if event[0] == "render"]
    assert frames == [1, 2]
    assert app._update_theme is False
