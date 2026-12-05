"""Generate ``src/ara_imgui/theme.py`` from the hello_imgui theme definitions.

Development helper: it is not part of the build, is not shipped, and is the
only place (besides the differential tests) that imports ``imgui_bundle``.
Run it from a virtual environment that has ``imgui_bundle`` installed::

    python tools/gen_theme_data.py

hello_imgui is MIT licensed; only the color and metric values are copied into
the generated, dependency-free module.
"""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TARGET = ROOT / "src" / "ara_imgui" / "theme.py"

# Public theme name -> hello_imgui theme name.
THEMES = [
    ("dark", "imgui_colors_dark"),
    ("light", "imgui_colors_light"),
    ("classic", "imgui_colors_classic"),
    ("material_flat", "material_flat"),
    ("photoshop_style", "photoshop_style"),
    ("gray_variations", "gray_variations"),
    ("gray_variations_darker", "gray_variations_darker"),
    ("microsoft_style", "microsoft_style"),
    ("cherry", "cherry"),
    ("darcula", "darcula"),
    ("darcula_darker", "darcula_darker"),
    ("light_rounded", "light_rounded"),
    ("so_dark_accent_blue", "so_dark_accent_blue"),
    ("so_dark_accent_yellow", "so_dark_accent_yellow"),
    ("so_dark_accent_red", "so_dark_accent_red"),
    ("black_is_black", "black_is_black"),
    ("white_is_white", "white_is_white"),
]

# Number of ``ImGuiCol_`` entries in Dear ImGui 1.92.x.
COLOR_COUNT = 63

# Style fields that at least one theme changes, and their ctypes kind.
VARYING = {
    "cell_padding": "vec2",
    "child_rounding": "float",
    "color_button_position": "int",
    "columns_min_spacing": "float",
    "disabled_alpha": "float",
    "frame_border_size": "float",
    "frame_padding": "vec2",
    "frame_rounding": "float",
    "grab_min_size": "float",
    "grab_rounding": "float",
    "indent_spacing": "float",
    "item_inner_spacing": "vec2",
    "item_spacing": "vec2",
    "popup_border_size": "float",
    "popup_rounding": "float",
    "scrollbar_rounding": "float",
    "scrollbar_size": "float",
    "selectable_text_align": "vec2",
    "tab_border_size": "float",
    "tab_rounding": "float",
    "window_border_size": "float",
    "window_min_size": "vec2",
    "window_padding": "vec2",
    "window_rounding": "float",
    "window_title_align": "vec2",
}


def _snapshot_style(style) -> dict[str, object]:
    """Return every scalar/vec2 style metric as a plain Python value."""
    skipped = {"color_", "set_color_", "scale_all_sizes", "colors"}
    values: dict[str, object] = {}
    for name in dir(style):
        if name.startswith("_") or name in skipped:
            continue
        value = getattr(style, name)
        if callable(value):
            continue
        if hasattr(value, "x") and hasattr(value, "y"):
            values[name] = [round(float(value.x), 6), round(float(value.y), 6)]
        elif isinstance(value, (bool, int, float)):
            values[name] = round(float(value), 6)
        else:
            values[name] = str(value)
    return values


def dump_themes() -> dict[str, dict[str, object]]:
    """Read every hello_imgui theme's colors and metrics.

    ``hello_imgui.theme_to_style`` applies the theme to the *current* context's
    style and returns a copy, so a theme that leaves some entries untouched
    would inherit them from the previously dumped theme.  Each theme is read in
    a fresh context, and the *current* style is snapshotted: the returned copy
    is not reliable for every theme (hello_imgui applies a few colors through a
    temporary), while the context style is exactly what the old App rendered.
    """
    from imgui_bundle import hello_imgui, imgui

    result: dict[str, dict[str, object]] = {}
    for _public, hello_name in THEMES:
        imgui.create_context()
        try:
            hello_imgui.theme_to_style(
                getattr(hello_imgui.ImGuiTheme_, hello_name)
            )
            style = imgui.get_style()
            colors = {}
            for index in range(COLOR_COUNT):
                color = style.color_(index)
                colors[str(index)] = [
                    round(float(color.x), 6),
                    round(float(color.y), 6),
                    round(float(color.z), 6),
                    round(float(color.w), 6),
                ]
            result[hello_name] = {
                "colors": colors,
                "vars": _snapshot_style(style),
            }
        finally:
            imgui.destroy_context()
    return result


def _float(value: float) -> str:
    return repr(round(float(value), 6))


def _format_color(color: list[float]) -> str:
    return "(" + ", ".join(_float(channel) for channel in color) + ")"


def _format_var(kind: str, value: object) -> str:
    if kind == "vec2":
        return "(" + ", ".join(_float(channel) for channel in value) + ")"
    if kind == "int":
        return str(round(float(value)))
    return _float(value)


def main() -> None:
    data = dump_themes()
    base = data["imgui_colors_dark"]["vars"]

    lines: list[str] = []
    lines.append('"""Built-in themes for :class:`ara_imgui.App`.')
    lines.append("")
    lines.append("The color tables and layout metrics are ports of the hello_imgui")
    lines.append("themes (MIT licensed), so applications that used ``App(theme=...)``")
    lines.append("keep their look without depending on ``hello_imgui`` at runtime.")
    lines.append("")
    lines.append("Every theme is a :class:`ThemeStyle`: 63 ``ImGuiCol_`` colors (in")
    lines.append("``ImGuiCol_`` order) and the style metrics it overrides. Applying a")
    lines.append("theme is a plain Python write into the current ImGui style, so it")
    lines.append("works both in a windowed ``App.run()`` and in a headless context.")
    lines.append('"""')
    lines.append("")
    lines.append("# Generated by tools/gen_theme_data.py from the hello_imgui tables.")
    lines.append("# Do not edit by hand: rerun the generator instead.")
    lines.append("")
    lines.append("from __future__ import annotations")
    lines.append("")
    lines.append("from enum import Enum")
    lines.append("")
    lines.append("from . import _raw")
    lines.append("")
    lines.append(
        '__all__ = ["IMGUI_THEMES", "Theme", "ThemeStyle", "apply_theme", "themes"]'
    )
    lines.append("")
    lines.append("")
    lines.append("class Theme(str, Enum):")
    lines.append('    """Themes accepted by :meth:`ara_imgui.App.apply_theme`.')
    lines.append("")
    lines.append("    Members are strings, so both the enum member and its name work::")
    lines.append("")
    lines.append("        app.apply_theme(themes.cherry)")
    lines.append('        app.apply_theme("cherry")')
    lines.append("")
    lines.append("    They can also be used for comparisons and lookups, because")
    lines.append('    ``Theme.cherry == "cherry"``.')
    lines.append('    """')
    lines.append("")
    for name, _hello in THEMES:
        lines.append(f'    {name} = "{name}"')
    lines.append("")
    lines.append("    def __str__(self) -> str:")
    lines.append("        return self.value")
    lines.append("")
    lines.append("")
    lines.append("themes = Theme")
    lines.append("")
    lines.append("")
    lines.append("class ThemeStyle:")
    lines.append('    """The colors and style metrics that make up one theme."""')
    lines.append("")
    lines.append('    __slots__ = ("colors", "style")')
    lines.append("")
    lines.append("    def __init__(self, colors, style=None):")
    lines.append("        self.colors = tuple(tuple(color) for color in colors)")
    lines.append("        self.style = dict(style or {})")
    lines.append("")
    lines.append("    def __repr__(self) -> str:")
    lines.append('        return f"<ThemeStyle {len(self.colors)} colors>"')
    lines.append("")
    lines.append("")
    lines.append("# Stock Dear ImGui (dark) values of every metric the themes change.")
    lines.append("# Applying a theme first restores these, so switching between two")
    lines.append("# themes never keeps a rounding or padding from the previous one.")
    lines.append("_BASE_STYLE = {")
    for key, kind in VARYING.items():
        lines.append(f'    "{key}": {_format_var(kind, base[key])},')
    lines.append("}")
    lines.append("")
    lines.append("")

    for name, hello_name in THEMES:
        entry = data[hello_name]
        colors = [entry["colors"][str(index)] for index in range(COLOR_COUNT)]
        lines.append(f"# {name}")
        lines.append(f"_COLORS_{name.upper()} = (")
        for start in range(0, COLOR_COUNT, 2):
            chunk = colors[start : start + 2]
            lines.append(
                "    " + " ".join(_format_color(color) + "," for color in chunk)
            )
        lines.append(")")
        lines.append("")

    lines.append("")
    lines.append("IMGUI_THEMES: dict[Theme, ThemeStyle] = {")
    for name, hello_name in THEMES:
        entry = data[hello_name]
        overrides = {
            key: entry["vars"][key]
            for key, kind in VARYING.items()
            if entry["vars"][key] != base[key]
        }
        if not overrides:
            lines.append(f"    Theme.{name}: ThemeStyle(_COLORS_{name.upper()}),")
            continue
        lines.append(f"    Theme.{name}: ThemeStyle(")
        lines.append(f"        _COLORS_{name.upper()},")
        lines.append("        {")
        for key, kind in VARYING.items():
            if key in overrides:
                lines.append(
                    f'            "{key}": {_format_var(kind, overrides[key])},'
                )
        lines.append("        },")
        lines.append("    ),")
    lines.append("}")
    lines.append("")
    lines.append("")
    lines.append("def _resolve(theme: Theme | str) -> Theme:")
    lines.append('    """Return the enum member for a theme name or member."""')
    lines.append("    if isinstance(theme, Theme):")
    lines.append("        return theme")
    lines.append("    if isinstance(theme, str):")
    lines.append("        try:")
    lines.append("            return Theme(theme)")
    lines.append("        except ValueError:")
    lines.append(
        "            raise ValueError(f\"Theme '{theme}' not found\") from None"
    )
    lines.append("    raise TypeError(")
    lines.append('        f"Theme must be a Theme or str, not {type(theme).__name__}"')
    lines.append("    )")
    lines.append("")
    lines.append("")
    lines.append("def apply_theme(theme: Theme | str, style=None) -> None:")
    lines.append('    """Apply ``theme`` to the current ImGui context.')
    lines.append("")
    lines.append('    ``style`` is an optional ``ImGuiStyle`` view; by default the current')
    lines.append("    context's style is used. Raises ``ValueError`` for an unknown theme")
    lines.append('    name and ``TypeError`` for a non-string, non-``Theme`` value."""')
    lines.append("    selected = _resolve(theme)")
    lines.append("    definition = IMGUI_THEMES[selected]")
    lines.append("")
    lines.append("    if style is None:")
    lines.append("        style = _raw.get_style()")
    lines.append("")
    lines.append("    for index, color in enumerate(definition.colors):")
    lines.append("        style.colors[index] = _raw.ImVec4(*color)")
    lines.append("")
    lines.append("    values = dict(_BASE_STYLE)")
    lines.append("    values.update(definition.style)")
    lines.append("    for name, value in values.items():")
    lines.append("        setattr(style, name, value)")
    lines.append("")

    TARGET.write_text("\n".join(lines), encoding="utf-8")
    print(f"wrote {TARGET} ({len(lines)} lines)")


if __name__ == "__main__":
    main()
