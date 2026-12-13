import json
import flet as ft

from core import app_state, session
from UI.app_shell import configure_page, page_background, surface, status_text


def main(page: ft.Page, on_back=None, on_logout=None):
    configure_page(page, "StudyOS | Account")

    old_input = ft.TextField(
        label="Current password",
        password=True,
        can_reveal_password=True,
        prefix_icon=ft.icons.Icons.LOCK,
        width=380,
    )
    new_input = ft.TextField(
        label="New password",
        password=True,
        can_reveal_password=True,
        prefix_icon=ft.icons.Icons.KEY,
        hint_text="At least 9 characters",
        width=380,
    )
    status = status_text()

    def set_status(message, color=ft.Colors.RED_600):
        status.value = message
        status.color = color
        page.update()

    def change_password(_e):
        old_password = old_input.value or ""
        new_password = new_input.value or ""
        old_input.error_text = None
        new_input.error_text = None

        if not old_password:
            old_input.error_text = "Enter your current password."
        if len(new_password) < 9:
            new_input.error_text = "Use at least 9 characters."
        if old_input.error_text or new_input.error_text:
            page.update()
            return

        if app_state.USERNAME == "" or app_state.TOKEN == "":
            set_status("Your session is no longer available. Please log in again.")
            return

        status_code, response = session.change_password(
            app_state.USERNAME,
            old_password,
            new_password,
            app_state.TOKEN,
        )
        if not 200 <= status_code < 300:
            set_status(f"Could not change password (HTTP {status_code}).")
            return

        new_token = None
        try:
            new_token = json.loads(response).get("token")
        except (json.JSONDecodeError, AttributeError):
            pass

        if new_token:
            app_state.TOKEN = str(new_token)
            set_status("Password changed successfully.", ft.Colors.GREEN_400)
            old_input.value = ""
            new_input.value = ""
        else:
            app_state.clear_session()
            set_status(
                "Password changed, but the session could not be refreshed. Please log in again.",
                ft.Colors.ORANGE_400,
            )
        page.update()

    def logout(_e):
        session.logout(app_state.USERNAME, app_state.TOKEN)
        app_state.clear_session()
        if on_logout:
            on_logout()

    old_input.on_submit = change_password
    new_input.on_submit = change_password

    form = ft.Column(
        [
            ft.Text("Account", size=36, weight=ft.FontWeight.BOLD, color=ft.Colors.BLUE_400),
            ft.Text(app_state.USERNAME or "Signed-in user", size=15, color=ft.Colors.with_opacity(0.72, ft.Colors.ON_SURFACE)),
            ft.Container(height=8),
            old_input,
            new_input,
            status,
            ft.Button(
                content="Change password",
                icon=ft.icons.Icons.KEY,
                width=380,
                height=46,
                on_click=change_password,
            ),
            ft.Row(
                [
                    ft.TextButton(
                        content="Go back",
                        icon=ft.icons.Icons.ARROW_BACK,
                        on_click=lambda _e: on_back() if on_back else None,
                    ),
                    ft.TextButton(
                        content="Logout",
                        icon=ft.icons.Icons.LOGOUT,
                        on_click=logout,
                    ),
                ],
                alignment=ft.MainAxisAlignment.CENTER,
            ),
        ],
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        spacing=14,
    )

    page.add(
        ft.Stack(
            [
                page_background(),
                ft.Container(
                    content=surface(form),
                    alignment=ft.alignment.Alignment.CENTER,
                    expand=True,
                    padding=24,
                ),
            ],
            expand=True,
        )
    )
