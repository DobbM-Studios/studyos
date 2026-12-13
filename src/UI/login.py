import flet as ft

from core import session
from UI.app_shell import configure_page, page_background, surface, status_text


def main(page: ft.Page, on_success=None, on_cancel=None):
    configure_page(page, "StudyOS | Login")

    txt_user = ft.TextField(
        label="Username",
        prefix_icon=ft.icons.Icons.PERSON,
        autofocus=True,
        width=380,
    )
    txt_password = ft.TextField(
        label="Password",
        prefix_icon=ft.icons.Icons.LOCK,
        password=True,
        can_reveal_password=True,
        width=380,
    )
    status = status_text()
    submitting = {"value": False}

    def set_status(message, color=ft.Colors.RED_600):
        status.value = message
        status.color = color
        page.update()

    def submit(_e=None):
        if submitting["value"]:
            return

        username = (txt_user.value or "").strip()
        password = txt_password.value or ""
        txt_user.error_text = None
        txt_password.error_text = None

        if not username:
            txt_user.error_text = "Enter your username."
        if not password:
            txt_password.error_text = "Enter your password."
        if txt_user.error_text or txt_password.error_text:
            page.update()
            return

        submitting["value"] = True
        btn_next.disabled = True
        set_status("Signing in...", ft.Colors.BLUE_400)

        result = session.login(username, password)
        if isinstance(result, tuple) and len(result) >= 2 and result[0] and result[1]:
            set_status("Signed in successfully.", ft.Colors.GREEN_400)
            if on_success:
                on_success(result)
            return

        submitting["value"] = False
        btn_next.disabled = False
        set_status("Invalid username or password.")

    txt_user.on_submit = submit
    txt_password.on_submit = submit

    btn_next = ft.Button(
        content=ft.Row(
            [
                ft.Text("Continue", weight=ft.FontWeight.BOLD),
                ft.Icon(ft.icons.Icons.ARROW_FORWARD, size=18),
            ],
            alignment=ft.MainAxisAlignment.CENTER,
            spacing=8,
        ),
        width=380,
        height=46,
        on_click=submit,
    )
    btn_cancel = ft.TextButton(
        content="Go back",
        icon=ft.icons.Icons.ARROW_BACK,
        on_click=lambda _e: on_cancel() if on_cancel else None,
    )

    form = ft.Column(
        [
            ft.Text("Welcome back", size=36, weight=ft.FontWeight.BOLD, color=ft.Colors.BLUE_400),
            ft.Text("Sign in to continue to StudyOS", size=14, color=ft.Colors.with_opacity(0.72, ft.Colors.ON_SURFACE)),
            ft.Container(height=10),
            txt_user,
            txt_password,
            status,
            btn_next,
            btn_cancel,
        ],
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        spacing=14,
    )

    page.add(
        ft.Stack(
            [
                page_background("bg-0.jpg"),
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
