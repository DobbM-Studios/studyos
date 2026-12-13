import os
import json
import urllib.request
import urllib.error

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError: # nosec
    pass # nosec

WORKER = os.environ.get("WORKER", "")

import sys

IS_WEB = sys.platform == "emscripten"

if IS_WEB:
    from pyodide.http import pyfetch # type: ignore as this is only for the web which automatically has that: for desktop it isnt needed
    import asyncio

def _post(endpoint, payload):
    if not payload.get("name") and not payload.get("user"):
        return 400, "{}"

    full_url = f"{WORKER}{endpoint}"

    endpoint = endpoint.lstrip("/")
    
    if not endpoint.startswith("api/"):
        endpoint = f"api/{endpoint}"

    full_url = f"{WORKER}/{endpoint}/"

    if not full_url.startswith(("http://", "https://")):
        return 500, "{}"

    if IS_WEB:
        async def _async_post():
            try:
                response = await pyfetch(
                    full_url,
                    method="POST",
                    headers={
                        "Content-Type": "application/json",
                        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
                    },
                    body=json.dumps(payload)
                )
                text = await response.string()
                return response.status, text
            except Exception:
                return 500, "{}"

        return asyncio.run(_async_post())

    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        full_url,
        data=data,
        headers={
            "Content-Type": "application/json",
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=10) as res:
            return res.getcode(), res.read().decode("utf-8")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8") if e.fp else "{}"
    except Exception:
        return 500, "{}"
    
def login(username, password):
    username = (username or "").strip()
    password = password or ""
    if not username or not password:
        return "", ""

    payload = {"name": username, "pass": password}
    code, text = _post("/login", payload)

    if code != 200:
        return "", ""

    try:
        user = json.loads(text)
    except (json.JSONDecodeError, TypeError):
        return "", ""

    name = user.get("name")
    token = user.get("token")
    if not name or not token:
        return "", ""
    return str(name), str(token)

def register(username, password):
    username = (username or "").strip()
    password = password or ""
    if not username or not password:
        return "", ""

    payload = {"name": username, "pass": password}
    code, text = _post("/register", payload)

    if code != 201:
        print(f"Status code {code}. Error registering")
        return "", ""
        
    return login(username, password)

def logout(username, token):
    payload = {"user": username, "token": token}
    _post("/logout", payload)

def change_password(username, old, new, token):
    payload = {
        "name": username,
        "user": username,
        "old": old,
        "new": new,
        "token": token,
    }
    return _post("/change_pw", payload)

def get_tasks(username, token):
    code, text = _post("/tasks", {"user": username, "name": username, "token": token})
    if code != 200:
        return []
    try:
        return json.loads(text).get("tasks", [])
    except (json.JSONDecodeError, AttributeError, TypeError):
        return []

def add_task(username, token, title):
    title = (title or "").strip()
    if not title:
        return None
    code, text = _post("/tasks", {"user": username, "name": username, "token": token, "title": title})
    if code != 201:
        return None
    try:
        return json.loads(text)
    except (json.JSONDecodeError, AttributeError, TypeError):
        return None

def toggle_task(username, token, task_id):
    payload = {"user": username, "name": username, "token": token, "action": "toggle", "task_id": task_id}
    return _post("/tasks", payload)[0] == 200

def delete_task(username, token, task_id):
    payload = {
        "user": username,
        "name": username,
        "token": token,
        "action": "delete",
        "task_id": int(task_id),
    }
    code, _ = _post("/tasks", payload)
    return code == 200

def log_focus(username, token, minutes):
    payload = {"user": username, "name": username, "token": token, "minutes": minutes}
    return _post("/focus", payload)[0] == 201

def get_dashboard(username, token):
    code, text = _post("/dashboard", {"user": username, "name": username, "token": token})
    if code != 200:
        return None
    try:
        return json.loads(text)
    except (json.JSONDecodeError, AttributeError, TypeError):
        return None
