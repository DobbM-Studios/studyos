from UI import login, register, menu
import flet as ft

from core.image_utils import BASE_DIR
from core import app_state
from UI.app_shell import configure_page, page_background, surface, icon_button

IMAGES_DIR = str(BASE_DIR / "images")

def main(page: ft.Page):
    configure_page(page, "StudyOS")

    title = ft.Text(
        value="StudyOS",
        size=44,
        weight=ft.FontWeight.BOLD,
        color=ft.Colors.BLUE_400,
    )
    subtitle = ft.Text(
        value="Study together. Stay consistent.",
        size=16,
        color=(
            ft.Colors.BLUE_GREY_800
            if app_state.THEME_MODE == "light"
            else ft.Colors.BLUE_100
        ),
        text_align=ft.TextAlign.CENTER,
    )

    btn_login = ft.Button(
        content=ft.Row(
            controls=[
                ft.Text("Login", weight=ft.FontWeight.BOLD),
                ft.Icon(ft.icons.Icons.KEY, size=18),
            ],
            alignment=ft.MainAxisAlignment.CENTER,
            spacing=10,
        ),
        width=300,
        height=45,
        style=ft.ButtonStyle(
            shape=ft.RoundedRectangleBorder(radius=12),
            bgcolor=ft.Colors.BLUE_100,
            color=ft.Colors.BLUE_GREY_900,
            overlay_color=ft.Colors.BLUE_200,
        ),
        on_click=lambda e: do_login(),
    )

    btn_register = ft.Button(
        content=ft.Row(
            [
                ft.Text("Create account", weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
                ft.Icon(ft.icons.Icons.ARROW_FORWARD, size=18, color=ft.Colors.WHITE),
            ],
            alignment=ft.MainAxisAlignment.CENTER,
            spacing=10,
        ),
        width=300,
        height=45,
        style=ft.ButtonStyle(
            shape=ft.RoundedRectangleBorder(radius=12),
            bgcolor=ft.Colors.BLUE_300,
            color=ft.Colors.BLUE_GREY_900,
            overlay_color=ft.Colors.BLUE_400,
        ),
        on_click=lambda e: do_register(),
    )

    content = ft.Column(
        controls=[title, subtitle, ft.Container(height=12), btn_login, btn_register],
        spacing=20,
        alignment=ft.MainAxisAlignment.CENTER,
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
    )

    def toggle_theme(_):
        app_state.set_theme_mode(
            "dark" if app_state.THEME_MODE == "light" else "light"
        )
        main(page)

    theme_toggle = icon_button(
        ft.icons.Icons.LIGHT_MODE
        if app_state.THEME_MODE == "dark"
        else ft.icons.Icons.DARK_MODE,
        "Toggle theme",
        toggle_theme,
    )
    theme_toggle_container = ft.Container(
        content=theme_toggle,
        alignment=ft.alignment.Alignment.TOP_RIGHT,
        padding=16,
        top=0,
        right=0,
    )

    background = page_background()
    root = ft.Stack(
        [
            background,
            ft.Container(
                expand=True,
                alignment=ft.alignment.Alignment.CENTER,
                content=surface(content, width=480),
                padding=24,
            ),
            theme_toggle_container,
        ],
        expand=True,
    )
    def save_session(result):
        try:
            if isinstance(result, (tuple, list)) and len(result) >= 2:
                app_state.set_session(str(result[0]), str(result[1]))
                return True
        except (TypeError, ValueError):
            pass
        app_state.clear_session()
        return False

    def do_login():
        def handle_success(result):
            if save_session(result):
                menu.main(
                    page,
                    on_logout=lambda: main(page),
                    on_account=lambda: open_account(),
                )

        login.main(page, on_success=handle_success, on_cancel=lambda: main(page))

    def do_register():
        def handle_success(result):
            if save_session(result):
                menu.main(
                    page,
                    on_logout=lambda: main(page),
                    on_account=lambda: open_account(),
                )

        register.main(page, on_success=handle_success, on_cancel=lambda: main(page))

    def open_account():
        from UI.account import main as account_main
        account_main(
            page,
            on_back=lambda: menu.main(
                page,
                on_logout=lambda: main(page),
                on_account=lambda: open_account(),
            ),
            on_logout=lambda: main(page),
        )

    page.add(root)

if __name__ == "__main__":
    ft.run(main, assets_dir=IMAGES_DIR)
