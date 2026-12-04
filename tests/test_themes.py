"""Tests for the public theme enum and its native color tables."""

from __future__ import annotations

import os

import pytest

from ara_imgui import IMGUI_THEMES, Theme, _binding, _raw, themes
from ara_imgui.app import App
from ara_imgui.theme import ThemeStyle, apply_theme


def test_themes_alias_is_theme_enum():
    assert themes is Theme


def test_every_theme_is_mapped():
    for theme in Theme:
        assert theme in IMGUI_THEMES
        assert isinstance(IMGUI_THEMES[theme], ThemeStyle)


def test_every_theme_has_a_full_palette():
    # Dear ImGui 1.92 has 63 ``ImGuiCol_`` entries.
    for theme in Theme:
        definition = IMGUI_THEMES[theme]
        assert len(definition.colors) == 63
        for color in definition.colors:
            assert len(color) == 4
            assert all(isinstance(channel, float) for channel in color)


def test_public_names_map_to_the_expected_palettes():
    # The dark theme is Dear ImGui's stock ``StyleColorsDark`` palette:
    # window background, text and the default blue accent.
    dark = IMGUI_THEMES[Theme.dark].colors
    assert dark[2] == pytest.approx((0.06, 0.06, 0.06, 0.94))
    assert dark[0] == pytest.approx((1.0, 1.0, 1.0, 1.0))
    assert dark[18] == pytest.approx((0.26, 0.59, 0.98, 1.0))

    light = IMGUI_THEMES[Theme.light].colors
    assert light[2] != dark[2]
    assert light[0] != dark[0]

    classic = IMGUI_THEMES[Theme.classic].colors
    assert classic != dark


def test_theme_members_are_string_like():
    assert Theme.cherry == "cherry"
    assert str(Theme.cherry) == "cherry"
    assert IMGUI_THEMES[Theme.cherry] is IMGUI_THEMES["cherry"]


def test_apply_theme_accepts_enum_and_string():
    app = App("test")

    app.apply_theme(themes.cherry)
    assert app.theme is Theme.cherry
    assert app._update_theme is True

    app.apply_theme("light")
    assert app.theme is Theme.light


def test_apply_theme_rejects_unknown_name():
    app = App("test")
    with pytest.raises(ValueError, match="not-a-theme"):
        app.apply_theme("not-a-theme")


def test_apply_theme_rejects_wrong_type():
    app = App("test")
    with pytest.raises(TypeError):
        app.apply_theme(42)


native_required = pytest.mark.skipif(
    not _binding.is_available() and os.environ.get("ARA_IMGUI_REQUIRE_NATIVE") != "1",
    reason="native library not built",
)


@native_required
def test_apply_theme_writes_colors_and_metrics_into_the_current_style():
    context = _raw.create_context()
    try:
        apply_theme(Theme.cherry)

        style = _raw.get_style()
        definition = IMGUI_THEMES[Theme.cherry]
        for index, color in enumerate(definition.colors):
            native_color = style.colors[index]
            assert (native_color.x, native_color.y) == pytest.approx(color[:2])
            assert (native_color.z, native_color.w) == pytest.approx(color[2:])

        # Cherry rounds its frames by 3 pixels; the stock style has 0.
        assert style.frame_rounding == pytest.approx(3.0)
        assert style.window_padding.x == pytest.approx(6.0)
    finally:
        _raw.destroy_context(context)


@native_required
def test_switching_themes_restores_the_stock_metrics():
    context = _raw.create_context()
    try:
        apply_theme(Theme.light_rounded)
        assert _raw.get_style().window_rounding == pytest.approx(3.0)

        apply_theme(Theme.dark)
        style = _raw.get_style()
        assert style.window_rounding == pytest.approx(0.0)
        assert style.frame_rounding == pytest.approx(0.0)
        assert style.colors[2].x == pytest.approx(0.06)
    finally:
        _raw.destroy_context(context)


@native_required
def test_apply_theme_rejects_an_unknown_name_before_touching_the_style():
    context = _raw.create_context()
    try:
        before = _raw.get_style().colors[2].x
        with pytest.raises(ValueError):
            apply_theme("not-a-theme")
        assert _raw.get_style().colors[2].x == before
    finally:
        _raw.destroy_context(context)
