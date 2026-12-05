"""The public :class:`ara_imgui.App` window and frame loop."""

from __future__ import annotations

import sys
from collections.abc import Callable
from pathlib import Path

from . import _runner, imgui
from .theme import Theme, _resolve, apply_theme

#: Fonts used by :meth:`App.load_font` when the caller does not name one.
_DEFAULT_FONTS = {
    "win32": "C:/Windows/Fonts/segoeui.ttf",
    "darwin": "/System/Library/Fonts/SFNSDisplay.ttf",
    "linux": "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
}


def _default_font_path() -> Path:
    """Return the platform's default UI font, or raise on unknown platforms."""
    try:
        path = _DEFAULT_FONTS[sys.platform]
    except KeyError:
        raise Exception(  # noqa: TRY002 - the public error type is unchanged
            f"Unsupported platform {sys.platform}"
        ) from None
    return Path(path)


class App:
    def __init__(
            self,
            title="New app",
            width=800,
            height=600,
            theme=Theme.dark,
            font_path=None, # None for default font
            font_size=18
        ):
        """Initialize the application.

        Args:
            title (str): Window title.
            width (int): Window width.
            height (int): Window height.
            theme (Theme | str): A theme from :class:`ara_imgui.Theme`
                (also available as ``ara_imgui.themes``) or its name as a
                string, for example ``themes.cherry`` or ``"cherry"``.
            font_path (str, optional): The path to the font file. Defaults to None, which loads the default font.
            font_size (int, optional): The size of a custom font in pixels.
                Defaults to 18. The built-in Dear ImGui pixel font keeps its
                native 13 px size so that it stays pixel-aligned.
        """
        self.title = title
        self.width = width
        self.height = height

        self.font_path = font_path
        self.font_size = font_size

        self.theme = theme
        self._update_theme = True


    def load_font(self, font_path=None, font_size=18):
        """
        Loads a font for the application.

        Args:
            font_path (str, optional): The path to the font file. ``None``
                keeps the font already configured on the app, or falls back
                to the platform's default UI font.
            font_size (int, optional): The size of a custom font in pixels.
                Defaults to 18. Ignored for the built-in Dear ImGui font,
                which always uses its native 13 px size.
        """
        if font_path is None:
            font_path = self.font_path
        if font_path is None:
            font_path = _default_font_path()

        path = Path(font_path)
        if not path.exists():
            # The old backend raised a plain Exception here as well; keep the
            # error type stable for callers that already handle it.
            raise Exception(  # noqa: TRY002
                f"Font file '{path}' does not exist"
            )

        # Save font path and size; the native runner loads the font when the
        # window (and with it the ImGui font atlas) is created.
        self.font_path = str(path)
        self.font_size = font_size


    def load_default_font(self):
        """Loads the built-in Dear ImGui pixel font.

        The font is rendered at its native 13 px size so that it stays
        pixel-aligned; ``font_size`` does not apply to it.
        """
        self.font_path = None
        self.font_size = 18

    def apply_theme(self, theme: Theme | str):
        """
        Applies a theme to the application.

        Args:
            theme (Theme | str): A theme from :class:`ara_imgui.Theme`
                (also available as ``ara_imgui.themes``) or its name as a
                string, for example ``themes.cherry`` or ``"cherry"``.

        Raises:
            ValueError: If the theme name is not known.
            TypeError: If ``theme`` is neither a ``Theme`` nor a string.
        """
        self.theme = _resolve(theme)
        self._update_theme = True


    def run(
        self,
        render: Callable[[], None] | None = None,
        update: Callable[[], None] | None = None,
        terminate: Callable[[], None] | None = None,
    ) -> None:
        """Run the window loop with the given callbacks.

        Args:
            render (function, optional): Draws the GUI. Called every frame
                inside a full-size window.
            update (function, optional): Runs before ``render`` every frame.
            terminate (function, optional): Called once after the loop ends.
        """
        def _update():
            if self._update_theme:
                apply_theme(self.theme)
                self._update_theme = False

            if update is not None:
                update()

        def _render():
            # The main window covers the whole viewport and cannot be moved or
            # closed, matching the behaviour of the previous backend.
            viewport_size = imgui.get_main_viewport().size
            imgui.set_next_window_pos(imgui.ImVec2(0, 0))
            imgui.set_next_window_size(
                imgui.ImVec2(viewport_size.x, viewport_size.y)
            )
            imgui.begin(
                "##Main window",
                flags=imgui.WindowFlags_.no_decoration
                | imgui.WindowFlags_.no_move,
            )
            try:
                if render is not None:
                    render()
            finally:
                imgui.end()

        _runner.run(
            title=self.title,
            width=self.width,
            height=self.height,
            render=_render,
            update=_update,
            terminate=terminate,
            font_path=self.font_path,
            font_size=self.font_size,
        )
