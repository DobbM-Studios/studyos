import asyncio
import flet as ft

from core import app_state, session
from UI.app_shell import configure_page, page_background, icon_button


def main(page: ft.Page, on_logout=None, on_account=None):
    configure_page(page, "StudyOS | Dashboard")

    task_input = ft.TextField(label="Add a task", width=420, expand=True)
    task_list = ft.Column(spacing=6)
    status = ft.Text("", size=12)
    timer_text = ft.Text("25:00", size=32, weight=ft.FontWeight.BOLD)
    timer_running = {"value": False}
    stats_text = ft.Text("Loading summary...", size=14)

    def open_account(_e):
        if on_account:
            on_account()
        else:
            from UI.account import main as account_main
            account_main(page)

    def logout(_e):
        session.logout(app_state.USERNAME, app_state.TOKEN)
        app_state.clear_session()
        if on_logout:
            on_logout()

    def refresh_stats():
        data = session.get_dashboard(app_state.USERNAME, app_state.TOKEN)
        if not data:
            stats_text.value = "Summary unavailable"
        else:
            stats_text.value = (
                f"{data['tasks']['completed']} / {data['tasks']['total']} tasks complete"
                f"  •  {data['focus']['minutes']} focus minutes"
            )
        page.update()

    def refresh_tasks():
        task_list.controls.clear()
        for task in session.get_tasks(app_state.USERNAME, app_state.TOKEN):
            task_id = task["id"]

            def toggle(_e, task_id=task_id):
                if session.toggle_task(app_state.USERNAME, app_state.TOKEN, task_id):
                    refresh_tasks()
                    refresh_stats()

            def delete(_e, task_id=task_id):
                if session.delete_task(app_state.USERNAME, app_state.TOKEN, task_id):
                    refresh_tasks()
                    refresh_stats()

            task_list.controls.append(
                ft.Container(
                    content=ft.Row(
                        [
                            ft.Checkbox(
                                value=bool(task["completed"]),
                                label=task["title"],
                                expand=True,
                                on_change=toggle,
                            ),
                            ft.IconButton(
                                icon=ft.icons.Icons.DELETE_OUTLINE,
                                tooltip="Delete task",
                                on_click=delete,
                            ),
                        ]
                    ),
                    padding=ft.Padding.only(left=8, right=4),
                    border_radius=10,
                    bgcolor=ft.Colors.with_opacity(0.09, ft.Colors.ON_SURFACE),
                )
            )
        page.update()

    def add_task(_e=None):
        title = (task_input.value or "").strip()
        if not title:
            status.value = "Enter a task"
            page.update()
            return
        if session.add_task(app_state.USERNAME, app_state.TOKEN, title):
            task_input.value = ""
            status.value = ""
            refresh_tasks()
            refresh_stats()
        else:
            status.value = "Could not add task"
            page.update()

    task_input.on_submit = add_task

    async def run_timer():
        if timer_running["value"]:
            return
        timer_running["value"] = True
        start_button.disabled = True
        start_button.content = "Focus running"
        page.update()
        seconds = 25 * 60
        while seconds > 0:
            timer_text.value = f"{seconds // 60:02d}:{seconds % 60:02d}"
            page.update()
            await asyncio.sleep(1)
            seconds -= 1
        timer_text.value = "25:00"
        timer_running["value"] = False
        start_button.disabled = False
        start_button.content = "Start focus"
        if session.log_focus(app_state.USERNAME, app_state.TOKEN, 25):
            refresh_stats()
        page.update()

    start_button = ft.Button(
        content="Start focus",
        icon=ft.icons.Icons.PLAY_ARROW,
        on_click=lambda _e: page.run_task(run_timer),
        width=220,
    )

    dashboard = ft.Column(
        [
            ft.Row(
                [
                    ft.Column(
                        [
                            ft.Text("StudyOS", size=22, weight=ft.FontWeight.BOLD, color=ft.Colors.BLUE_400),
                            ft.Text(f"Welcome back, {app_state.USERNAME}", size=14),
                        ],
                        spacing=2,
                    ),
                    ft.Row(
                        [
                            icon_button(ft.icons.Icons.PERSON, "My account", open_account),
                            icon_button(ft.icons.Icons.LOGOUT, "Logout", logout),
                        ]
                    ),
                ],
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            ),
            stats_text,
            ft.ResponsiveRow(
                [
                    ft.Container(
                        content=ft.Column(
                            [
                                ft.Text("Tasks", size=20, weight=ft.FontWeight.BOLD),
                                ft.Row(
                                    [
                                        task_input,
                                        ft.IconButton(
                                            icon=ft.icons.Icons.ADD,
                                            tooltip="Add task",
                                            on_click=add_task,
                                        ),
                                    ],
                                    expand=True,
                                ),
                                status,
                                ft.Container(task_list, height=280),
                            ],
                            spacing=10,
                        ),
                        col={"sm": 12, "md": 7},
                        padding=20,
                        border_radius=16,
                        bgcolor=ft.Colors.with_opacity(0.10, ft.Colors.ON_SURFACE),
                    ),
                    ft.Container(
                        content=ft.Column(
                            [
                                ft.Text("Focus", size=20, weight=ft.FontWeight.BOLD),
                                timer_text,
                                ft.Text("25 minute study session", size=12),
                                start_button,
                            ],
                            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                            spacing=12,
                        ),
                        col={"sm": 12, "md": 5},
                        padding=20,
                        border_radius=16,
                        bgcolor=ft.Colors.with_opacity(0.10, ft.Colors.ON_SURFACE),
                    ),
                ],
                run_spacing=12,
                spacing=12,
            ),
        ],
        expand=True,
        scroll=ft.ScrollMode.ADAPTIVE,
        spacing=18,
    )

    refresh_tasks()
    refresh_stats()

    page.add(
        ft.Stack(
            [
                page_background(),
                ft.Container(
                    content=ft.Container(
                        content=dashboard,
                        padding=24,
                        border_radius=20,
                        bgcolor=ft.Colors.with_opacity(0.94, ft.Colors.SURFACE),
                        expand=True,
                    ),
                    expand=True,
                    alignment=ft.alignment.Alignment.CENTER,
                    padding=24,
                ),
            ],
            expand=True,
        )
    )
