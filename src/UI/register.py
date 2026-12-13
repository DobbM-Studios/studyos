import flet as ft

from core import session
from UI.app_shell import configure_page, page_background, surface, status_text


def main(page: ft.Page, on_success=None, on_cancel=None):
    configure_page(page, "StudyOS | Create account")

    txt_user = ft.TextField(
        label="Username",
        hint_text="At least 3 characters",
        prefix_icon=ft.icons.Icons.PERSON,
        autofocus=True,
        width=380,
    )
    txt_password = ft.TextField(
        label="Password",
        hint_text="At least 9 characters",
        prefix_icon=ft.icons.Icons.LOCK,
        password=True,
        can_reveal_password=True,
        width=380,
    )
    strength = ft.ProgressBar(value=0, width=380, height=5, bgcolor=ft.Colors.with_opacity(0.12, ft.Colors.ON_SURFACE))
    status = status_text()
    submitting = {"value": False}

    def password_strength(_e):
        password = txt_password.value or ""
        score = 0
        if len(password) >= 9:
            score += 1
        if any(char.islower() for char in password) and any(char.isupper() for char in password):
            score += 1
        if any(char.isdigit() for char in password):
            score += 1
        if any(not char.isalnum() for char in password):
            score += 1
        strength.value = score / 4
        strength.color = (
            ft.Colors.RED_400 if score <= 1
            else ft.Colors.ORANGE_400 if score == 2
            else ft.Colors.GREEN_400
        )
        page.update()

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

        if len(username) < 3:
            txt_user.error_text = "Username must be at least 3 characters."
        if len(password) < 9:
            txt_password.error_text = "Password must be at least 9 characters."
        if txt_user.error_text or txt_password.error_text:
            page.update()
            return

        submitting["value"] = True
        btn_next.disabled = True
        set_status("Creating account...", ft.Colors.BLUE_400)

        result = session.register(username, password)
        if isinstance(result, tuple) and len(result) >= 2 and result[0] and result[1]:
            set_status("Account created successfully.", ft.Colors.GREEN_400)
            if on_success:
                on_success(result)
            return

        submitting["value"] = False
        btn_next.disabled = False
        set_status("Could not create this account. The username may already be taken.")

    txt_password.on_change = password_strength
    txt_user.on_submit = submit
    txt_password.on_submit = submit

    btn_next = ft.Button(
        content=ft.Row(
            [
                ft.Text("Create account", weight=ft.FontWeight.BOLD),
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
            ft.Text("Create your account", size=34, weight=ft.FontWeight.BOLD, color=ft.Colors.BLUE_400),
            ft.Text("A new place to build better study habits", size=14, color=ft.Colors.with_opacity(0.72, ft.Colors.ON_SURFACE)),
            ft.Container(height=10),
            txt_user,
            txt_password,
            strength,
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
                page_background("bg-1.jpg"),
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
