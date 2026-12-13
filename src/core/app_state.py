USERNAME = ""
TOKEN = ""
THEME_MODE = "dark"


def set_session(username, token):
    global USERNAME, TOKEN
    USERNAME = username or ""
    TOKEN = token or ""


def clear_session():
    set_session("", "")


def set_theme_mode(mode):
    global THEME_MODE
    THEME_MODE = "light" if mode == "light" else "dark"
