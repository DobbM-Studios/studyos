import flet as ft

from core.image_utils import get_image_src
from core import app_state


def configure_page(page: ft.Page, title: str):
    page.clean()
    page.title = title
    page.padding = 0
    page.bgcolor = (
        ft.Colors.BLUE_50
        if app_state.THEME_MODE == "light"
        else ft.Colors.BLUE_GREY_900
    )
    try:
        page.window.width = 1280
        page.window.height = 800
        page.window.min_width = 720
        page.window.min_height = 600
        page.window.resizable = True
    except (AttributeError, RuntimeError):
        pass
    page.theme_mode = (
        ft.ThemeMode.LIGHT
        if app_state.THEME_MODE == "light"
        else ft.ThemeMode.DARK
    )
    page.theme = ft.Theme(
        color_scheme_seed=ft.Colors.BLUE_300,
        use_material3=True,
    )
    page.dark_theme = ft.Theme(
        color_scheme_seed=ft.Colors.BLUE_300,
        use_material3=True,
    )


def page_background(image_name: str = "bg-0.jpg"):
    return ft.Image(
        src=get_image_src(image_name),
        fit=ft.BoxFit.COVER,
        expand=True,
    )


def surface(content, width: int = 430, padding=24):
    return ft.Container(
        content=content,
        width=width,
        padding=ft.Padding.all(padding),
        border_radius=ft.BorderRadius.all(20),
        bgcolor=(
            ft.Colors.BLUE_50
            if app_state.THEME_MODE == "light"
            else ft.Colors.BLUE_GREY_900
        ),
        shadow=ft.BoxShadow(
            spread_radius=1,
            blur_radius=28,
            color=ft.Colors.with_opacity(0.24, ft.Colors.BLACK),
        ),
    )


def status_text():
    return ft.Text(
        value="",
        size=12,
        width=380,
        text_align=ft.TextAlign.CENTER,
    )


def icon_button(icon, tooltip: str, on_click):
    return ft.IconButton(
        icon=icon,
        tooltip=tooltip,
        on_click=on_click,
    )
