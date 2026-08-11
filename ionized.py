import customtkinter as ctk
import tkinter as tk
from tkinter import filedialog, messagebox
import ctypes
import threading
import time
import json
import os
import re
import sys
import random
import string
import psutil
import requests
from datetime import datetime, timezone

# ---------------------------------------------------------------------------
# Firebase configuration
# ---------------------------------------------------------------------------
# To enable login and the global script hub:
#   1. Go to https://console.firebase.google.com
#   2. Create project "IonizedExternal"
#   3. Authentication > Sign-in method > Enable Email/Password
#   4. Firestore Database > Create database > Start in test mode
#   5. Project Settings (gear icon) > Copy "Web API Key"
#   6. Paste the key below

FIREBASE_API_KEY = "AIzaSyDNgyKvOoHkWlJImo-PgFm0NmEj94XNJj4"
FIREBASE_PROJECT_ID = "ionizedexternal"

# ---------------------------------------------------------------------------
# Version and auto-update
# ---------------------------------------------------------------------------

CURRENT_VERSION = "1.0.0"
UPDATE_CHECK_URL = "https://raw.githubusercontent.com/bobblyionized/IonizedExternal/refs/heads/main/version.json"

# ---------------------------------------------------------------------------
# Safe Mode — blocked patterns (Matcha-compliant restrictions)
# ---------------------------------------------------------------------------

SAFE_MODE_BLOCKED = [
    (r'\bgetfenv\b', "getfenv"),
    (r'\bsetfenv\b', "setfenv"),
    (r'\bgetgenv\b', "getgenv"),
    (r'\bgetrenv\b', "getrenv"),
    (r'\bgetsenv\b', "getsenv"),
    (r'\bhookfunction\b', "hookfunction"),
    (r'\bhookmetamethod\b', "hookmetamethod"),
    (r'\bnewcclosure\b', "newcclosure"),
    (r'\bfiresignal\b', "firesignal"),
    (r'\bfireserver\b', "fireserver"),
    (r'\bFireServer\b', "FireServer"),
    (r'\bInvokeServer\b', "InvokeServer"),
    (r'\breadfile\b', "readfile"),
    (r'\bwritefile\b', "writefile"),
    (r'\bappendfile\b', "appendfile"),
    (r'\bdelfile\b', "delfile"),
    (r'\bmakefolder\b', "makefolder"),
    (r'\blistfiles\b', "listfiles"),
    (r'\bsetclipboard\b', "setclipboard"),
    (r'\bHttpGet\b', "HttpGet"),
    (r'\bHttpPost\b', "HttpPost"),
    (r'\bHttpService\b', "HttpService"),
    (r'\bhttp_request\b', "http_request"),
    (r'\bsyn\.request\b', "syn.request"),
    (r'\bdebug\.getupvalue\b', "debug.getupvalue"),
    (r'\bdebug\.setupvalue\b', "debug.setupvalue"),
    (r'\bdebug\.getregistry\b', "debug.getregistry"),
    (r'\bCoreGui\b', "CoreGui"),
    (r'\bCorePackages\b', "CorePackages"),
    (r'\bsetrawmetatable\b', "setrawmetatable"),
    (r'\bgetrawmetatable\b', "getrawmetatable"),
    (r'\bgetnamecallmethod\b', "getnamecallmethod"),
]

# ---------------------------------------------------------------------------
# In-game notification (replaces Xeno's notification inside Roblox)
# ---------------------------------------------------------------------------

IONIZED_NOTIFICATION_SCRIPT = '''
task.wait(0.5)
pcall(function()
    for _, gui in pairs(game:GetService("CoreGui"):GetChildren()) do
        if gui:IsA("ScreenGui") then
            for _, desc in pairs(gui:GetDescendants()) do
                if desc:IsA("TextLabel") and desc.Text:lower():find("xeno") then
                    gui:Destroy()
                    break
                end
            end
        end
    end
end)

local sg = Instance.new("ScreenGui")
sg.Name = "IonizedNotification"
sg.Parent = game:GetService("CoreGui")
sg.ResetOnSpawn = false

local frame = Instance.new("Frame")
frame.Size = UDim2.new(0, 260, 0, 65)
frame.Position = UDim2.new(1, -280, 1, -85)
frame.BackgroundColor3 = Color3.fromRGB(15, 14, 23)
frame.BorderSizePixel = 0
frame.Parent = sg

Instance.new("UICorner", frame).CornerRadius = UDim.new(0, 10)

local stroke = Instance.new("UIStroke", frame)
stroke.Color = Color3.fromRGB(123, 94, 167)
stroke.Thickness = 1

local title = Instance.new("TextLabel")
title.Size = UDim2.new(1, -20, 0, 25)
title.Position = UDim2.new(0, 12, 0, 10)
title.BackgroundTransparency = 1
title.Text = "Ionized External Connected"
title.TextColor3 = Color3.fromRGB(157, 124, 205)
title.Font = Enum.Font.GothamBold
title.TextSize = 14
title.TextXAlignment = Enum.TextXAlignment.Left
title.Parent = frame

local sub = Instance.new("TextLabel")
sub.Size = UDim2.new(1, -20, 0, 18)
sub.Position = UDim2.new(0, 12, 0, 35)
sub.BackgroundTransparency = 1
sub.Text = "Using Xeno v{version}"
sub.TextColor3 = Color3.fromRGB(136, 136, 170)
sub.Font = Enum.Font.Gotham
sub.TextSize = 11
sub.TextXAlignment = Enum.TextXAlignment.Left
sub.Parent = frame

task.delay(4, function()
    if sg and sg.Parent then
        for i = 1, 10 do
            local t = i / 10
            frame.BackgroundTransparency = t
            title.TextTransparency = t
            sub.TextTransparency = t
            stroke.Transparency = t
            task.wait(0.05)
        end
        sg:Destroy()
    end
end)
'''

# ---------------------------------------------------------------------------
# Theme / palette
# ---------------------------------------------------------------------------

COLORS = {
    "bg_dark":       "#0f0e17",
    "bg_medium":     "#1a1a2e",
    "bg_light":      "#16213e",
    "sidebar":       "#0f0e17",
    "accent":        "#7b5ea7",
    "accent_hover":  "#9d7ccd",
    "accent_dim":    "#5c3d8f",
    "text":          "#e0e0ff",
    "text_dim":      "#8888aa",
    "text_bright":   "#ffffff",
    "border":        "#2a2a4a",
    "success":       "#4ade80",
    "error":         "#f87171",
    "warning":       "#fbbf24",
    "editor_bg":     "#12111d",
    "editor_line":   "#1e1d30",
    "editor_cursor": "#c4b5fd",
    "selection":     "#3b366b",
    "line_num_bg":   "#0f0e17",
    "line_num_fg":   "#555577",
    "console_bg":    "#0a0a14",
    "button_bg":     "#7b5ea7",
    "button_hover":  "#9d7ccd",
    "tab_active":    "#7b5ea7",
    "tab_inactive":  "#1a1a2e",
    "scrollbar":     "#3a3a5a",
    "input_bg":      "#1a1a2e",
    "input_border":  "#3a3a5a",
}

LUA_KEYWORDS = [
    "and", "break", "do", "else", "elseif", "end", "false", "for",
    "function", "goto", "if", "in", "local", "nil", "not", "or",
    "repeat", "return", "then", "true", "until", "while",
]

LUA_BUILTINS = [
    "print", "type", "tostring", "tonumber", "pairs", "ipairs", "next",
    "select", "unpack", "rawget", "rawset", "setmetatable", "getmetatable",
    "pcall", "xpcall", "error", "assert", "require", "loadstring",
    "table", "string", "math", "coroutine", "io", "os", "debug",
    "wait", "spawn", "delay", "tick", "game", "workspace", "script",
    "Instance", "Vector3", "CFrame", "Color3", "UDim2", "UDim",
    "Enum", "Ray", "Region3", "TweenInfo", "NumberRange",
]

SYNTAX_COLORS = {
    "keyword":  "#c084fc",
    "builtin":  "#818cf8",
    "string":   "#86efac",
    "number":   "#fbbf24",
    "comment":  "#555577",
    "operator": "#f9a8d4",
}

# ---------------------------------------------------------------------------
# Roblox process watcher
# ---------------------------------------------------------------------------

class RobloxWatcher:
    PROCESS_NAMES = [
        "RobloxPlayerBeta.exe",
        "RobloxPlayerLauncher.exe",
        "Windows10Universal.exe",
    ]

    def __init__(self, on_status_change=None):
        self._running = False
        self._thread = None
        self._attached = False
        self._pid = None
        self._callback = on_status_change

    @property
    def attached(self):
        return self._attached

    @property
    def pid(self):
        return self._pid

    def start(self):
        self._running = True
        self._thread = threading.Thread(target=self._poll, daemon=True)
        self._thread.start()

    def stop(self):
        self._running = False

    def _poll(self):
        while self._running:
            found = False
            found_pid = None
            for proc in psutil.process_iter(["name", "pid"]):
                try:
                    if proc.info["name"] in self.PROCESS_NAMES:
                        found = True
                        found_pid = proc.info["pid"]
                        break
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue

            if found != self._attached or found_pid != self._pid:
                self._attached = found
                self._pid = found_pid if found else None
                if self._callback:
                    self._callback(self._attached, self._pid)

            time.sleep(2)

# ---------------------------------------------------------------------------
# Xeno DLL bridge — loads Xeno.dll in-process, no external Xeno window
# ---------------------------------------------------------------------------

XENO_BASE = "http://localhost:3110"

def _find_xeno_dll_dir():
    exe_dir = os.path.dirname(os.path.abspath(sys.argv[0]))
    src_dir = os.path.dirname(os.path.abspath(__file__))
    candidates = [
        os.path.join(exe_dir, "xeno_bin"),
        os.path.join(src_dir, "xeno_bin"),
        exe_dir,
        src_dir,
    ]
    for d in candidates:
        if os.path.isfile(os.path.join(d, "Xeno.dll")):
            return d
    return None


class XenoAPI:
    def __init__(self):
        self._connected = False
        self._pid = None
        self._dll = None
        self._initialized = False
        self._version = "unknown"

    @property
    def connected(self):
        return self._connected

    def _load_dll(self):
        if self._dll is not None:
            return True
        dll_dir = _find_xeno_dll_dir()
        if not dll_dir:
            return False
        try:
            os.add_dll_directory(dll_dir)
        except (OSError, AttributeError):
            os.environ["PATH"] = dll_dir + os.pathsep + os.environ.get("PATH", "")
        try:
            self._dll = ctypes.CDLL(os.path.join(dll_dir, "Xeno.dll"))
            self._dll.Initialize.restype = ctypes.c_bool
            self._dll.Initialize.argtypes = [ctypes.c_bool]
            self._dll.Attach.restype = None
            self._dll.Attach.argtypes = []
            self._dll.GetClients.restype = ctypes.c_char_p
            self._dll.GetClients.argtypes = []
            self._dll.Version.restype = ctypes.c_char_p
            self._dll.Version.argtypes = []
            self._dll.SetSetting.restype = None
            self._dll.SetSetting.argtypes = [ctypes.c_int, ctypes.c_int]
            return True
        except OSError:
            self._dll = None
            return False

    def _ensure_initialized(self):
        if self._initialized:
            return True
        if not self._load_dll():
            return False
        try:
            ok = self._dll.Initialize(False)
            if ok:
                self._initialized = True
                try:
                    self._dll.SetSetting(0, 0)
                except Exception:
                    pass
                try:
                    ver = self._dll.Version()
                    if ver:
                        self._version = ver.decode("utf-8", errors="replace")
                except Exception:
                    pass
            return ok
        except Exception:
            return False

    def is_alive(self):
        try:
            requests.get(XENO_BASE, timeout=2)
            return True
        except Exception:
            return False

    def disconnect(self):
        self._connected = False
        self._pid = None

    def shutdown(self):
        self.disconnect()

    def execute(self, script):
        if not self._connected or not self._pid:
            return False, "Not attached"
        try:
            resp = requests.post(
                f"{XENO_BASE}/o",
                headers={
                    "Content-Type": "text/plain",
                    "Clients": json.dumps([str(self._pid)]),
                },
                data=script.encode("utf-8"),
                timeout=10,
            )
            if resp.ok:
                return True, None
            return False, f"Xeno returned {resp.status_code}: {resp.text[:200]}"
        except requests.ConnectionError:
            self._connected = False
            return False, "Lost connection to Xeno"
        except Exception as e:
            return False, str(e)

    def attach(self, pid, on_step=None):
        steps = []
        def step(status, name, detail):
            steps.append((status, name, detail))
            if on_step:
                on_step(status, name, detail)

        if not self._load_dll():
            step("FAIL", "Xeno DLL", "Xeno.dll not found — place the xeno_bin folder next to the executable")
            return -1, steps

        ver = self._dll.Version()
        ver_str = ver.decode("utf-8", errors="replace") if ver else "unknown"
        self._version = ver_str
        step("PASS", "Xeno DLL", f"Loaded Xeno.dll ({ver_str})")

        if not self._ensure_initialized():
            step("FAIL", "Xeno Init", "Failed to initialize Xeno engine")
            return -1, steps
        step("PASS", "Xeno Init", "Engine initialized, server started on port 3110")

        try:
            proc = psutil.Process(pid)
            if not proc.is_running():
                step("FAIL", "Roblox Process", f"PID {pid} is not running")
                return -2, steps
            step("PASS", "Roblox Process", f"PID {pid} ({proc.name()}) is alive")
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            step("FAIL", "Roblox Process", f"Cannot access PID {pid}")
            return -2, steps

        step("INFO", "Xeno Inject", "Injecting into Roblox...")
        self._dll.Attach()

        injected = False
        for attempt in range(25):
            raw = self._dll.GetClients()
            if raw:
                try:
                    clients = json.loads(raw.decode("utf-8", errors="replace"))
                    pids = [c[0] for c in clients if isinstance(c, list) and len(c) > 0]
                    if pid in pids:
                        injected = True
                        username = clients[pids.index(pid)][1] if len(clients[pids.index(pid)]) > 1 else "?"
                        step("PASS", "Xeno Inject", f"Injected into {username} (PID {pid})")
                        break
                except (json.JSONDecodeError, IndexError):
                    pass
            time.sleep(1)

        if not injected:
            step("FAIL", "Xeno Inject", "Timed out waiting for injection — make sure you are in a game")
            return -3, steps

        try:
            resp = requests.post(
                f"{XENO_BASE}/o",
                headers={
                    "Content-Type": "text/plain",
                    "Clients": json.dumps([str(pid)]),
                },
                data=b'print("Ionized attached")',
                timeout=5,
            )
            if resp.ok:
                step("PASS", "Script Execution", "Test script executed successfully")
            else:
                step("FAIL", "Script Execution", f"HTTP {resp.status_code}: {resp.text[:200]}")
                return -3, steps
        except Exception as e:
            step("FAIL", "Script Execution", str(e))
            return -3, steps

        self._connected = True
        self._pid = pid
        return 0, steps


# ---------------------------------------------------------------------------
# Script hub default data
# ---------------------------------------------------------------------------

DEFAULT_SCRIPTS = [
    {
        "name": "Example — Hello World",
        "author": "Ionized",
        "description": "A simple hello world script to test execution.",
        "code": 'print("Hello from Ionized External!")\nprint("Script executed successfully.")',
    },
    {
        "name": "Dex++",
        "author": "Ionized",
        "description": "Advanced Roblox explorer — browse the game hierarchy.",
        "code": 'loadstring(game:HttpGet("https://obj.wearedevs.net/2/scripts/Dex%20Explorer.lua"))()',
    },
    {
        "name": "Example — Player Info",
        "author": "Ionized",
        "description": "Prints local player information.",
        "code": (
            'local player = game:GetService("Players").LocalPlayer\n'
            'print("Name:", player.Name)\n'
            'print("DisplayName:", player.DisplayName)\n'
            'print("UserId:", player.UserId)\n'
        ),
    },
]

# ---------------------------------------------------------------------------
# Config persistence
# ---------------------------------------------------------------------------

CONFIG_DIR = os.path.join(os.getenv("APPDATA", "."), "IonizedExternal")
CONFIG_FILE = os.path.join(CONFIG_DIR, "config.json")
SCRIPTS_DIR = os.path.join(CONFIG_DIR, "scripts")

def ensure_dirs():
    os.makedirs(CONFIG_DIR, exist_ok=True)
    os.makedirs(SCRIPTS_DIR, exist_ok=True)

def load_config():
    ensure_dirs()
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, "r") as f:
                return json.load(f)
        except Exception:
            pass
    return {
        "auto_attach": True,
        "topmost": False,
        "opacity": 1.0,
        "editor_font_size": 14,
        "recent_scripts": [],
        "script_hub_urls": [],
        "safe_mode": False,
        "auto_update": True,
        "auth_token": None,
        "refresh_token": None,
        "username": None,
        "uid": None,
    }

def save_config(cfg):
    ensure_dirs()
    with open(CONFIG_FILE, "w") as f:
        json.dump(cfg, f, indent=2)

# ---------------------------------------------------------------------------
# Lua syntax highlighter
# ---------------------------------------------------------------------------

class LuaHighlighter:
    def __init__(self, text_widget, font_size=14):
        self.text = text_widget
        for tag, color in SYNTAX_COLORS.items():
            self.text.tag_configure(tag, foreground=color)
        self.text.tag_configure("keyword", font=("Consolas", font_size, "bold"))

    def highlight(self, _event=None):
        content = self.text.get("1.0", "end-1c")
        for tag in SYNTAX_COLORS:
            self.text.tag_remove(tag, "1.0", "end")

        for m in re.finditer(r"--\[\[.*?\]\]|--[^\n]*", content, re.DOTALL):
            self._apply(m, "comment")

        for m in re.finditer(r'\[\[.*?\]\]|"(?:[^"\\]|\\.)*"|\'(?:[^\'\\]|\\.)*\'', content, re.DOTALL):
            self._apply(m, "string")

        for m in re.finditer(r"\b0[xX][0-9a-fA-F]+\b|\b\d+\.?\d*(?:[eE][+-]?\d+)?\b", content):
            self._apply(m, "number")

        kw_pat = r"\b(?:" + "|".join(LUA_KEYWORDS) + r")\b"
        for m in re.finditer(kw_pat, content):
            self._apply(m, "keyword")

        bi_pat = r"\b(?:" + "|".join(LUA_BUILTINS) + r")\b"
        for m in re.finditer(bi_pat, content):
            self._apply(m, "builtin")

    def _apply(self, match, tag):
        start = f"1.0+{match.start()}c"
        end = f"1.0+{match.end()}c"
        self.text.tag_add(tag, start, end)

# ---------------------------------------------------------------------------
# Firebase Authentication (REST API)
# ---------------------------------------------------------------------------

class FirebaseAuth:
    AUTH_URL = "https://identitytoolkit.googleapis.com/v1"
    REFRESH_URL = "https://securetoken.googleapis.com/v1/token"

    def __init__(self):
        self._api_key = FIREBASE_API_KEY
        self.id_token = None
        self.refresh_token = None
        self.uid = None
        self.username = None

    @property
    def configured(self):
        return bool(self._api_key)

    @property
    def logged_in(self):
        return bool(self.id_token and self.username)

    def signup(self, username, password):
        if not self.configured:
            return False, "Firebase not configured"
        email = f"{username}@ionizedexternal.app"
        try:
            resp = requests.post(
                f"{self.AUTH_URL}/accounts:signUp?key={self._api_key}",
                json={"email": email, "password": password, "returnSecureToken": True},
                timeout=10,
            )
            data = resp.json()
            if "error" in data:
                msg = data["error"]["message"]
                if "EMAIL_EXISTS" in msg:
                    return False, "Username already taken"
                if "WEAK_PASSWORD" in msg:
                    return False, "Password must be at least 6 characters"
                return False, msg
            self.id_token = data["idToken"]
            self.refresh_token = data["refreshToken"]
            self.uid = data["localId"]
            self.username = username
            return True, None
        except requests.RequestException as e:
            return False, f"Network error: {e}"

    def login(self, username, password):
        if not self.configured:
            return False, "Firebase not configured"
        email = f"{username}@ionizedexternal.app"
        try:
            resp = requests.post(
                f"{self.AUTH_URL}/accounts:signInWithPassword?key={self._api_key}",
                json={"email": email, "password": password, "returnSecureToken": True},
                timeout=10,
            )
            data = resp.json()
            if "error" in data:
                msg = data["error"]["message"]
                if "EMAIL_NOT_FOUND" in msg:
                    return False, "Username not found"
                if "INVALID_PASSWORD" in msg:
                    return False, "Wrong password"
                if "INVALID_LOGIN_CREDENTIALS" in msg:
                    return False, "Invalid username or password"
                return False, msg
            self.id_token = data["idToken"]
            self.refresh_token = data["refreshToken"]
            self.uid = data["localId"]
            self.username = username
            return True, None
        except requests.RequestException as e:
            return False, f"Network error: {e}"

    def refresh_session(self):
        if not self.refresh_token or not self.configured:
            return False
        try:
            resp = requests.post(
                f"{self.REFRESH_URL}?key={self._api_key}",
                json={"grant_type": "refresh_token", "refresh_token": self.refresh_token},
                timeout=10,
            )
            data = resp.json()
            if "error" in data:
                return False
            self.id_token = data["id_token"]
            self.refresh_token = data["refresh_token"]
            self.uid = data["user_id"]
            return True
        except Exception:
            return False

    def restore(self, token, refresh, username, uid):
        self.id_token = token
        self.refresh_token = refresh
        self.username = username
        self.uid = uid

    def logout(self):
        self.id_token = None
        self.refresh_token = None
        self.uid = None
        self.username = None

# ---------------------------------------------------------------------------
# Firebase Firestore (REST API)
# ---------------------------------------------------------------------------

class FirebaseDB:
    BASE_URL = "https://firestore.googleapis.com/v1"

    def __init__(self):
        self._project_id = FIREBASE_PROJECT_ID
        self._base = f"{self.BASE_URL}/projects/{self._project_id}/databases/(default)/documents"

    def _headers(self, token):
        return {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}

    def _parse_doc(self, doc):
        fields = doc.get("fields", {})
        return {
            "id": doc["name"].split("/")[-1],
            "name": fields.get("name", {}).get("stringValue", "Untitled"),
            "author": fields.get("author", {}).get("stringValue", "Unknown"),
            "author_uid": fields.get("author_uid", {}).get("stringValue", ""),
            "description": fields.get("description", {}).get("stringValue", ""),
            "code": fields.get("code", {}).get("stringValue", ""),
            "share_code": fields.get("share_code", {}).get("stringValue", ""),
            "listed": fields.get("listed", {}).get("booleanValue", True),
        }

    def publish_script(self, token, uid, username, name, description, code, listed=True):
        share_code = ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))
        doc = {
            "fields": {
                "name": {"stringValue": name},
                "author": {"stringValue": username},
                "author_uid": {"stringValue": uid},
                "description": {"stringValue": description},
                "code": {"stringValue": code},
                "share_code": {"stringValue": share_code},
                "listed": {"booleanValue": listed},
                "created_at": {"stringValue": datetime.now(timezone.utc).isoformat()},
            }
        }
        try:
            resp = requests.post(
                f"{self._base}/scripts",
                headers=self._headers(token), json=doc, timeout=10,
            )
            if resp.ok:
                return True, share_code
            return False, resp.text[:200]
        except Exception as e:
            return False, str(e)

    def get_all_scripts(self, token):
        try:
            resp = requests.get(
                f"{self._base}/scripts",
                headers=self._headers(token), timeout=10,
            )
            if not resp.ok:
                return []
            data = resp.json()
            return [self._parse_doc(doc) for doc in data.get("documents", [])]
        except Exception:
            return []

    def get_my_scripts(self, token, uid):
        query = {
            "structuredQuery": {
                "from": [{"collectionId": "scripts"}],
                "where": {
                    "fieldFilter": {
                        "field": {"fieldPath": "author_uid"},
                        "op": "EQUAL",
                        "value": {"stringValue": uid},
                    }
                },
            }
        }
        try:
            parent = f"{self.BASE_URL}/projects/{self._project_id}/databases/(default)/documents"
            resp = requests.post(
                f"{parent}:runQuery",
                headers=self._headers(token), json=query, timeout=10,
            )
            if not resp.ok:
                return []
            results = resp.json()
            scripts = []
            for item in results:
                doc = item.get("document")
                if doc:
                    scripts.append(self._parse_doc(doc))
            return scripts
        except Exception:
            return []

    def delete_script(self, token, doc_id):
        try:
            resp = requests.delete(
                f"{self._base}/scripts/{doc_id}",
                headers=self._headers(token), timeout=10,
            )
            return resp.ok
        except Exception:
            return False

    def get_script_by_code(self, token, share_code):
        query = {
            "structuredQuery": {
                "from": [{"collectionId": "scripts"}],
                "where": {
                    "fieldFilter": {
                        "field": {"fieldPath": "share_code"},
                        "op": "EQUAL",
                        "value": {"stringValue": share_code},
                    }
                },
                "limit": 1,
            }
        }
        try:
            parent = f"{self.BASE_URL}/projects/{self._project_id}/databases/(default)/documents"
            resp = requests.post(
                f"{parent}:runQuery",
                headers=self._headers(token), json=query, timeout=10,
            )
            if not resp.ok:
                return None
            results = resp.json()
            for item in results:
                doc = item.get("document")
                if doc:
                    return self._parse_doc(doc)
            return None
        except Exception:
            return None

    def update_script_listing(self, token, doc_id, listed):
        doc = {
            "fields": {
                "listed": {"booleanValue": listed},
            }
        }
        try:
            resp = requests.patch(
                f"{self._base}/scripts/{doc_id}?updateMask.fieldPaths=listed",
                headers=self._headers(token), json=doc, timeout=10,
            )
            return resp.ok
        except Exception:
            return False

# ---------------------------------------------------------------------------
# Custom widgets
# ---------------------------------------------------------------------------

class ToastNotification(ctk.CTkFrame):
    def __init__(self, master, title, subtitle="", duration=4000):
        super().__init__(
            master, fg_color=COLORS["bg_medium"], corner_radius=12,
            border_width=1, border_color=COLORS["accent"],
        )

        inner = ctk.CTkFrame(self, fg_color="transparent")
        inner.pack(padx=16, pady=12)

        ctk.CTkLabel(
            inner, text=title,
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color=COLORS["accent_hover"],
        ).pack(anchor="w")

        if subtitle:
            ctk.CTkLabel(
                inner, text=subtitle,
                font=ctk.CTkFont(size=11),
                text_color=COLORS["text_dim"],
            ).pack(anchor="w", pady=(2, 0))

        self.place(relx=1.0, rely=1.0, anchor="se", x=-20, y=-20)
        self._after_id = self.after(duration, self._dismiss)

    def _dismiss(self):
        try:
            self.place_forget()
            self.destroy()
        except Exception:
            pass


class IonizedToggle(ctk.CTkFrame):
    def __init__(self, master, label, callback=None, **kw):
        super().__init__(master, fg_color="transparent", **kw)
        self.var = ctk.BooleanVar(value=False)
        self.cb = callback
        self.label = ctk.CTkLabel(self, text=label, text_color=COLORS["text"], anchor="w")
        self.label.pack(side="left", fill="x", expand=True)
        self.switch = ctk.CTkSwitch(
            self, variable=self.var, text="",
            progress_color=COLORS["accent"],
            button_color=COLORS["text_bright"],
            button_hover_color=COLORS["accent_hover"],
            fg_color=COLORS["border"],
            command=self._on_toggle,
            width=44, height=22,
        )
        self.switch.pack(side="right")

    def _on_toggle(self):
        if self.cb:
            self.cb(self.var.get())


class IonizedSlider(ctk.CTkFrame):
    def __init__(self, master, label, from_=0, to=100, callback=None, **kw):
        super().__init__(master, fg_color="transparent", **kw)
        self.cb = callback
        self.val_var = ctk.DoubleVar(value=from_)
        top = ctk.CTkFrame(self, fg_color="transparent")
        top.pack(fill="x")
        ctk.CTkLabel(top, text=label, text_color=COLORS["text"], anchor="w").pack(side="left")
        self.val_label = ctk.CTkLabel(top, text=str(int(from_)), text_color=COLORS["accent"], anchor="e")
        self.val_label.pack(side="right")
        self.slider = ctk.CTkSlider(
            self, from_=from_, to=to, variable=self.val_var,
            progress_color=COLORS["accent"],
            button_color=COLORS["text_bright"],
            button_hover_color=COLORS["accent_hover"],
            fg_color=COLORS["border"],
            command=self._on_slide,
        )
        self.slider.pack(fill="x", pady=(4, 0))

    def _on_slide(self, val):
        self.val_label.configure(text=str(int(float(val))))
        if self.cb:
            self.cb(float(val))


# ---------------------------------------------------------------------------
# Main application
# ---------------------------------------------------------------------------

class IonizedExternal(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.config = load_config()
        self.watcher = RobloxWatcher(on_status_change=self._on_roblox_status)
        self.api = XenoAPI()
        self._console_lines = []
        self._auth = FirebaseAuth()
        self._db = FirebaseDB()

        self._editor_tabs = [
            {"name": "Script 1", "content": '-- Ionized External | Script Editor\n-- Write your Lua script here\n\nprint("Hello from Ionized External!")\n'}
        ]
        self._active_tab_idx = 0

        self.title("Ionized External")
        self.geometry("1050x680")
        self.minsize(850, 550)
        self.configure(fg_color=COLORS["bg_dark"])

        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("dark-blue")

        if self.config.get("topmost"):
            self.attributes("-topmost", True)

        if self._try_auto_login():
            self._build_app()
        elif not self._auth.configured:
            self._build_app()
        else:
            self._build_login_screen()

    def _try_auto_login(self):
        saved = self.config
        if saved.get("refresh_token") and saved.get("username") and saved.get("uid"):
            self._auth.restore(
                saved.get("auth_token", ""),
                saved["refresh_token"],
                saved["username"],
                saved["uid"],
            )
            if self._auth.refresh_session():
                self.config["auth_token"] = self._auth.id_token
                self.config["refresh_token"] = self._auth.refresh_token
                save_config(self.config)
                return True
            self._auth.logout()
        return False

    # ------- Login screen ---------------------------------------------------

    def _build_login_screen(self):
        self._login_frame = ctk.CTkFrame(self, fg_color=COLORS["bg_dark"])
        self._login_frame.pack(fill="both", expand=True)

        center = ctk.CTkFrame(self._login_frame, fg_color="transparent")
        center.place(relx=0.5, rely=0.45, anchor="center")

        ctk.CTkLabel(
            center, text="⚡ Ionized External",
            font=ctk.CTkFont(size=28, weight="bold"),
            text_color=COLORS["accent_hover"],
        ).pack(pady=(0, 4))
        ctk.CTkLabel(
            center, text="Sign in to continue",
            font=ctk.CTkFont(size=13),
            text_color=COLORS["text_dim"],
        ).pack(pady=(0, 30))

        ctk.CTkLabel(
            center, text="Username", text_color=COLORS["text"],
            font=ctk.CTkFont(size=12), anchor="w",
        ).pack(anchor="w", padx=4)
        self._login_user = ctk.CTkEntry(
            center, width=320, height=38,
            fg_color=COLORS["input_bg"], border_color=COLORS["input_border"],
            text_color=COLORS["text"], placeholder_text="Enter username",
        )
        self._login_user.pack(pady=(4, 12))

        ctk.CTkLabel(
            center, text="Password", text_color=COLORS["text"],
            font=ctk.CTkFont(size=12), anchor="w",
        ).pack(anchor="w", padx=4)
        self._login_pass = ctk.CTkEntry(
            center, width=320, height=38, show="•",
            fg_color=COLORS["input_bg"], border_color=COLORS["input_border"],
            text_color=COLORS["text"], placeholder_text="Enter password",
        )
        self._login_pass.pack(pady=(4, 20))

        btn_frame = ctk.CTkFrame(center, fg_color="transparent")
        btn_frame.pack(fill="x")

        ctk.CTkButton(
            btn_frame, text="Log In", width=155, height=38,
            fg_color=COLORS["accent"], hover_color=COLORS["accent_hover"],
            text_color=COLORS["text_bright"], font=ctk.CTkFont(weight="bold"),
            corner_radius=8, command=self._do_login,
        ).pack(side="left", padx=(0, 5))

        ctk.CTkButton(
            btn_frame, text="Sign Up", width=155, height=38,
            fg_color=COLORS["bg_light"], hover_color=COLORS["accent_dim"],
            text_color=COLORS["text_bright"], font=ctk.CTkFont(weight="bold"),
            corner_radius=8, command=self._do_signup,
        ).pack(side="right", padx=(5, 0))

        self._login_error = ctk.CTkLabel(
            center, text="",
            text_color=COLORS["error"], font=ctk.CTkFont(size=12),
        )
        self._login_error.pack(pady=(16, 0))

        self._login_pass.bind("<Return>", lambda e: self._do_login())
        self._login_user.bind("<Return>", lambda e: self._login_pass.focus())

    def _do_login(self):
        username = self._login_user.get().strip()
        password = self._login_pass.get()
        if not username or not password:
            self._login_error.configure(text="Enter username and password")
            return
        self._login_error.configure(text="Logging in...", text_color=COLORS["text_dim"])
        self.update_idletasks()

        def attempt():
            ok, err = self._auth.login(username, password)
            self.after(0, lambda: self._on_auth_result(ok, err))

        threading.Thread(target=attempt, daemon=True).start()

    def _do_signup(self):
        username = self._login_user.get().strip()
        password = self._login_pass.get()
        if not username or not password:
            self._login_error.configure(text="Enter username and password")
            return
        if len(password) < 6:
            self._login_error.configure(text="Password must be at least 6 characters")
            return
        if not re.match(r'^[a-zA-Z0-9_]+$', username):
            self._login_error.configure(text="Username: letters, numbers, underscores only")
            return
        self._login_error.configure(text="Creating account...", text_color=COLORS["text_dim"])
        self.update_idletasks()

        def attempt():
            ok, err = self._auth.signup(username, password)
            self.after(0, lambda: self._on_auth_result(ok, err))

        threading.Thread(target=attempt, daemon=True).start()

    def _on_auth_result(self, ok, err):
        if ok:
            self.config["auth_token"] = self._auth.id_token
            self.config["refresh_token"] = self._auth.refresh_token
            self.config["username"] = self._auth.username
            self.config["uid"] = self._auth.uid
            save_config(self.config)
            self._login_frame.destroy()
            self._build_app()
        else:
            self._login_error.configure(text=err or "Authentication failed", text_color=COLORS["error"])

    # ------- Build main app -------------------------------------------------

    def _build_app(self):
        self._pending_update = None
        self._cleanup_old_updates()
        self._build_sidebar()
        self._build_main_area()
        self.watcher.start()
        self.protocol("WM_DELETE_WINDOW", self._on_close)
        if self.config.get("auto_update", True):
            self.after(2000, self._check_for_updates)

    # ------- Sidebar --------------------------------------------------------

    def _build_sidebar(self):
        self.sidebar = ctk.CTkFrame(self, width=200, fg_color=COLORS["sidebar"], corner_radius=0)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        logo_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        logo_frame.pack(fill="x", padx=16, pady=(20, 8))

        ctk.CTkLabel(
            logo_frame, text="⚡ Ionized",
            font=ctk.CTkFont(size=22, weight="bold"),
            text_color=COLORS["accent_hover"],
        ).pack(anchor="w")
        ctk.CTkLabel(
            logo_frame, text="External Executor",
            font=ctk.CTkFont(size=11),
            text_color=COLORS["text_dim"],
        ).pack(anchor="w")

        self.status_frame = ctk.CTkFrame(self.sidebar, fg_color=COLORS["bg_medium"], corner_radius=8)
        self.status_frame.pack(fill="x", padx=12, pady=(12, 16))

        self.status_dot = ctk.CTkLabel(
            self.status_frame, text="●", text_color=COLORS["error"],
            font=ctk.CTkFont(size=14),
        )
        self.status_dot.pack(side="left", padx=(12, 6), pady=10)
        self.status_label = ctk.CTkLabel(
            self.status_frame, text="Not Detected",
            text_color=COLORS["text_dim"], font=ctk.CTkFont(size=12),
        )
        self.status_label.pack(side="left", pady=10)

        self.attach_btn = ctk.CTkButton(
            self.sidebar, text="Attach", height=34,
            fg_color=COLORS["accent"], hover_color=COLORS["accent_hover"],
            text_color=COLORS["text_bright"],
            font=ctk.CTkFont(size=13, weight="bold"),
            corner_radius=8, command=self._attach,
        )
        self.attach_btn.pack(fill="x", padx=12, pady=(6, 12))

        ctk.CTkFrame(self.sidebar, height=1, fg_color=COLORS["border"]).pack(fill="x", padx=16, pady=4)

        self.nav_buttons = {}
        self.current_page = None
        pages = [
            ("editor",     "\U0001f4dd  Editor"),
            ("console",    "\U0001f5a5  Console"),
            ("script_hub", "\U0001f4e6  Script Hub"),
            ("settings",   "⚙  Settings"),
        ]
        for page_id, label in pages:
            btn = ctk.CTkButton(
                self.sidebar, text=label, anchor="w",
                fg_color="transparent", hover_color=COLORS["accent_dim"],
                text_color=COLORS["text"], font=ctk.CTkFont(size=13),
                height=36, corner_radius=8,
                command=lambda p=page_id: self._show_page(p),
            )
            btn.pack(fill="x", padx=12, pady=2)
            self.nav_buttons[page_id] = btn

        ctk.CTkFrame(self.sidebar, fg_color="transparent").pack(fill="both", expand=True)

        if self._auth.logged_in:
            ctk.CTkLabel(
                self.sidebar, text=f"\U0001f464 {self._auth.username}",
                text_color=COLORS["text_dim"], font=ctk.CTkFont(size=11),
            ).pack(pady=(0, 4))

        ctk.CTkLabel(
            self.sidebar, text=f"v{CURRENT_VERSION}",
            text_color=COLORS["text_dim"], font=ctk.CTkFont(size=10),
        ).pack(pady=(0, 12))

    # ------- Main area (pages) ----------------------------------------------

    def _build_main_area(self):
        self.main_area = ctk.CTkFrame(self, fg_color=COLORS["bg_dark"], corner_radius=0)
        self.main_area.pack(side="right", fill="both", expand=True)

        self.pages = {}
        self._build_editor_page()
        self._build_console_page()
        self._build_script_hub_page()
        self._build_settings_page()

        self._show_page("editor")

    def _show_page(self, page_id):
        if self.current_page == page_id:
            return
        for pid, frame in self.pages.items():
            frame.pack_forget()
        self.pages[page_id].pack(fill="both", expand=True)

        for pid, btn in self.nav_buttons.items():
            if pid == page_id:
                btn.configure(fg_color=COLORS["accent_dim"], text_color=COLORS["text_bright"])
            else:
                btn.configure(fg_color="transparent", text_color=COLORS["text"])
        self.current_page = page_id

    # ------- Tabbed Editor page ---------------------------------------------

    def _build_editor_page(self):
        page = ctk.CTkFrame(self.main_area, fg_color=COLORS["bg_dark"], corner_radius=0)
        self.pages["editor"] = page

        # Tab bar
        self._tab_bar = ctk.CTkFrame(page, fg_color=COLORS["bg_medium"], height=36, corner_radius=0)
        self._tab_bar.pack(fill="x")
        self._tab_bar.pack_propagate(False)

        self._tab_buttons_frame = ctk.CTkFrame(self._tab_bar, fg_color="transparent")
        self._tab_buttons_frame.pack(side="left", fill="y")

        self._add_tab_btn = ctk.CTkButton(
            self._tab_bar, text="+", width=30, height=28,
            fg_color="transparent", hover_color=COLORS["accent_dim"],
            text_color=COLORS["text_dim"], font=ctk.CTkFont(size=16),
            corner_radius=6, command=self._add_editor_tab,
        )
        self._add_tab_btn.pack(side="left", padx=2, pady=4)

        # Toolbar
        toolbar = ctk.CTkFrame(page, fg_color=COLORS["bg_medium"], height=44, corner_radius=0)
        toolbar.pack(fill="x")
        toolbar.pack_propagate(False)

        ctk.CTkLabel(
            toolbar, text="Script Editor",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color=COLORS["text"],
        ).pack(side="left", padx=16)

        for text, cmd in [
            ("Execute ▶", self._execute_script),
            ("Clear", self._clear_editor),
            ("Open", self._open_file),
            ("Save", self._save_file),
        ]:
            ctk.CTkButton(
                toolbar, text=text, width=80, height=30,
                fg_color=COLORS["button_bg"] if "Execute" in text else COLORS["bg_light"],
                hover_color=COLORS["button_hover"] if "Execute" in text else COLORS["accent_dim"],
                text_color=COLORS["text_bright"],
                corner_radius=6, command=cmd,
            ).pack(side="right", padx=4, pady=7)

        # Editor frame with line numbers
        editor_frame = ctk.CTkFrame(page, fg_color=COLORS["editor_bg"], corner_radius=0)
        editor_frame.pack(fill="both", expand=True)

        self.line_nums = tk.Text(
            editor_frame, width=5, bg=COLORS["line_num_bg"], fg=COLORS["line_num_fg"],
            font=("Consolas", self.config.get("editor_font_size", 14)),
            bd=0, padx=8, pady=8, state="disabled",
            relief="flat", highlightthickness=0,
            selectbackground=COLORS["line_num_bg"],
            selectforeground=COLORS["line_num_fg"],
            cursor="arrow",
        )
        self.line_nums.pack(side="left", fill="y")

        scrollbar = ctk.CTkScrollbar(editor_frame, fg_color=COLORS["editor_bg"], button_color=COLORS["scrollbar"])
        scrollbar.pack(side="right", fill="y")

        self.editor = tk.Text(
            editor_frame,
            bg=COLORS["editor_bg"], fg=COLORS["text"],
            insertbackground=COLORS["editor_cursor"],
            selectbackground=COLORS["selection"],
            selectforeground=COLORS["text_bright"],
            font=("Consolas", self.config.get("editor_font_size", 14)),
            bd=0, padx=8, pady=8,
            undo=True, wrap="none",
            relief="flat", highlightthickness=0,
            yscrollcommand=scrollbar.set,
            tabs=("4c",),
        )
        self.editor.pack(side="left", fill="both", expand=True)
        scrollbar.configure(command=self.editor.yview)

        self.highlighter = LuaHighlighter(self.editor, self.config.get("editor_font_size", 14))
        self.editor.bind("<KeyRelease>", self._on_editor_change)
        self.editor.bind("<Button-1>", self._update_line_numbers)
        self.editor.bind("<MouseWheel>", self._sync_scroll)

        self.editor.insert("1.0", self._editor_tabs[0]["content"])
        self._on_editor_change()
        self._rebuild_tab_bar()

    def _rebuild_tab_bar(self):
        for w in self._tab_buttons_frame.winfo_children():
            w.destroy()

        for i, tab in enumerate(self._editor_tabs):
            is_active = (i == self._active_tab_idx)

            tab_frame = ctk.CTkFrame(self._tab_buttons_frame, fg_color="transparent")
            tab_frame.pack(side="left", padx=1, pady=4)

            btn = ctk.CTkButton(
                tab_frame, text=tab["name"],
                width=max(80, len(tab["name"]) * 8 + 20), height=28,
                fg_color=COLORS["tab_active"] if is_active else COLORS["tab_inactive"],
                hover_color=COLORS["accent_hover"] if is_active else COLORS["accent_dim"],
                text_color=COLORS["text_bright"] if is_active else COLORS["text_dim"],
                font=ctk.CTkFont(size=11, weight="bold" if is_active else "normal"),
                corner_radius=6,
                command=lambda idx=i: self._switch_tab(idx),
            )
            btn.pack(side="left")
            btn.bind("<Double-Button-1>", lambda e, idx=i: self._rename_tab(idx))

            if len(self._editor_tabs) > 1:
                close_btn = ctk.CTkButton(
                    tab_frame, text="×", width=20, height=20,
                    fg_color="transparent", hover_color=COLORS["error"],
                    text_color=COLORS["text_dim"], font=ctk.CTkFont(size=12),
                    corner_radius=4,
                    command=lambda idx=i: self._close_tab(idx),
                )
                close_btn.pack(side="left", padx=(0, 2))

    def _switch_tab(self, idx):
        if idx == self._active_tab_idx:
            return
        self._editor_tabs[self._active_tab_idx]["content"] = self.editor.get("1.0", "end-1c")
        self._active_tab_idx = idx
        self.editor.delete("1.0", "end")
        self.editor.insert("1.0", self._editor_tabs[idx]["content"])
        self._on_editor_change()
        self._rebuild_tab_bar()

    def _add_editor_tab(self):
        self._editor_tabs[self._active_tab_idx]["content"] = self.editor.get("1.0", "end-1c")
        num = len(self._editor_tabs) + 1
        self._editor_tabs.append({"name": f"Script {num}", "content": "-- New script\n"})
        self._active_tab_idx = len(self._editor_tabs) - 1
        self.editor.delete("1.0", "end")
        self.editor.insert("1.0", self._editor_tabs[self._active_tab_idx]["content"])
        self._on_editor_change()
        self._rebuild_tab_bar()

    def _rename_tab(self, idx):
        dialog = ctk.CTkInputDialog(
            text="Enter new tab name:", title="Rename Tab",
        )
        new_name = dialog.get_input()
        if new_name and new_name.strip():
            self._editor_tabs[idx]["name"] = new_name.strip()
            self._rebuild_tab_bar()

    def _close_tab(self, idx):
        if len(self._editor_tabs) <= 1:
            return
        self._editor_tabs.pop(idx)
        if self._active_tab_idx >= len(self._editor_tabs):
            self._active_tab_idx = len(self._editor_tabs) - 1
        elif self._active_tab_idx > idx:
            self._active_tab_idx -= 1
        elif self._active_tab_idx == idx:
            self._active_tab_idx = min(idx, len(self._editor_tabs) - 1)

        self.editor.delete("1.0", "end")
        self.editor.insert("1.0", self._editor_tabs[self._active_tab_idx]["content"])
        self._on_editor_change()
        self._rebuild_tab_bar()

    def _on_editor_change(self, _event=None):
        self.highlighter.highlight()
        self._update_line_numbers()

    def _update_line_numbers(self, _event=None):
        self.line_nums.configure(state="normal")
        self.line_nums.delete("1.0", "end")
        line_count = int(self.editor.index("end-1c").split(".")[0])
        line_text = "\n".join(str(i) for i in range(1, line_count + 1))
        self.line_nums.insert("1.0", line_text)
        self.line_nums.configure(state="disabled")
        self.line_nums.yview_moveto(self.editor.yview()[0])

    def _sync_scroll(self, event):
        self.line_nums.yview_moveto(self.editor.yview()[0])

    def _execute_script(self):
        code = self.editor.get("1.0", "end-1c").strip()
        if not code:
            self._log("No script to execute.", "warning")
            return
        if not self.watcher.attached:
            self._log("Roblox is not detected. Please open Roblox first.", "warning")
            return
        if not self.api.connected:
            self._log("Not attached. Press Attach first.", "warning")
            return
        safe, blocked = self._check_safe_mode(code)
        if not safe:
            self._log(f"Safe Mode blocked: {', '.join(blocked)}", "warning")
            self._log("Disable Safe Mode in Settings to run this script.", "info")
            return
        self._log(f"Executing script ({len(code)} chars) via Xeno on PID {self.watcher.pid}...", "info")

        def run():
            ok, err = self.api.execute(code)
            if ok:
                self.after(0, lambda: self._log("Script executed successfully.", "success"))
            else:
                self.after(0, lambda: self._log(f"Execution failed: {err}", "error"))

        threading.Thread(target=run, daemon=True).start()

    def _clear_editor(self):
        self.editor.delete("1.0", "end")
        self._on_editor_change()

    def _open_file(self):
        path = filedialog.askopenfilename(
            filetypes=[("Lua files", "*.lua"), ("Text files", "*.txt"), ("All", "*.*")],
            title="Open Script",
        )
        if path:
            with open(path, "r", encoding="utf-8", errors="replace") as f:
                content = f.read()
            self.editor.delete("1.0", "end")
            self.editor.insert("1.0", content)
            self._on_editor_change()
            self._log(f"Loaded: {os.path.basename(path)}", "info")

    def _save_file(self):
        path = filedialog.asksaveasfilename(
            defaultextension=".lua",
            filetypes=[("Lua files", "*.lua"), ("Text files", "*.txt")],
            title="Save Script",
        )
        if path:
            with open(path, "w", encoding="utf-8") as f:
                f.write(self.editor.get("1.0", "end-1c"))
            self._log(f"Saved: {os.path.basename(path)}", "info")

    # ------- Console page ---------------------------------------------------

    def _build_console_page(self):
        page = ctk.CTkFrame(self.main_area, fg_color=COLORS["bg_dark"], corner_radius=0)
        self.pages["console"] = page

        toolbar = ctk.CTkFrame(page, fg_color=COLORS["bg_medium"], height=44, corner_radius=0)
        toolbar.pack(fill="x")
        toolbar.pack_propagate(False)

        ctk.CTkLabel(
            toolbar, text="Console Output",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color=COLORS["text"],
        ).pack(side="left", padx=16)

        ctk.CTkButton(
            toolbar, text="Clear", width=70, height=30,
            fg_color=COLORS["bg_light"], hover_color=COLORS["accent_dim"],
            text_color=COLORS["text_bright"], corner_radius=6,
            command=self._clear_console,
        ).pack(side="right", padx=8, pady=7)

        self.console = tk.Text(
            page,
            bg=COLORS["console_bg"], fg=COLORS["text"],
            font=("Consolas", 12),
            bd=0, padx=12, pady=12,
            state="disabled", wrap="word",
            relief="flat", highlightthickness=0,
            insertbackground=COLORS["console_bg"],
        )
        self.console.pack(fill="both", expand=True)

        self.console.tag_configure("info", foreground=COLORS["text"])
        self.console.tag_configure("success", foreground=COLORS["success"])
        self.console.tag_configure("warning", foreground=COLORS["warning"])
        self.console.tag_configure("error", foreground=COLORS["error"])
        self.console.tag_configure("timestamp", foreground=COLORS["text_dim"])

        self._log("Ionized External v1.0.0 initialized", "success")
        self._log("  Waiting for Roblox...", "info")

    def _log(self, message, level="info"):
        ts = time.strftime("[%H:%M:%S] ")
        self.console.configure(state="normal")
        self.console.insert("end", ts, "timestamp")
        self.console.insert("end", message + "\n", level)
        self.console.see("end")
        self.console.configure(state="disabled")
        self._console_lines.append((ts, message, level))

    def _clear_console(self):
        self.console.configure(state="normal")
        self.console.delete("1.0", "end")
        self.console.configure(state="disabled")
        self._console_lines.clear()

    # ------- Script Hub page ------------------------------------------------

    def _build_script_hub_page(self):
        page = ctk.CTkFrame(self.main_area, fg_color=COLORS["bg_dark"], corner_radius=0)
        self.pages["script_hub"] = page

        toolbar = ctk.CTkFrame(page, fg_color=COLORS["bg_medium"], height=44, corner_radius=0)
        toolbar.pack(fill="x")
        toolbar.pack_propagate(False)

        ctk.CTkLabel(
            toolbar, text="Script Hub",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color=COLORS["text"],
        ).pack(side="left", padx=16)

        if self._auth.configured:
            ctk.CTkButton(
                toolbar, text="Publish Script", width=120, height=30,
                fg_color=COLORS["accent"], hover_color=COLORS["accent_hover"],
                text_color=COLORS["text_bright"], corner_radius=6,
                command=self._publish_script,
            ).pack(side="right", padx=8, pady=7)

        ctk.CTkButton(
            toolbar, text="Refresh", width=80, height=30,
            fg_color=COLORS["bg_light"], hover_color=COLORS["accent_dim"],
            text_color=COLORS["text_bright"], corner_radius=6,
            command=self._refresh_hub,
        ).pack(side="right", padx=4, pady=7)

        # Hub tabs
        hub_tab_bar = ctk.CTkFrame(page, fg_color=COLORS["bg_medium"], height=40, corner_radius=0)
        hub_tab_bar.pack(fill="x")
        hub_tab_bar.pack_propagate(False)

        self._hub_tab = "community"
        self._hub_community_btn = ctk.CTkButton(
            hub_tab_bar, text="Community", width=120, height=30,
            fg_color=COLORS["accent"], hover_color=COLORS["accent_hover"],
            text_color=COLORS["text_bright"], corner_radius=6,
            command=lambda: self._switch_hub_tab("community"),
        )
        self._hub_community_btn.pack(side="left", padx=(8, 4), pady=5)

        self._hub_myscripts_btn = ctk.CTkButton(
            hub_tab_bar, text="My Scripts", width=120, height=30,
            fg_color=COLORS["tab_inactive"], hover_color=COLORS["accent_dim"],
            text_color=COLORS["text_dim"], corner_radius=6,
            command=lambda: self._switch_hub_tab("my_scripts"),
        )
        self._hub_myscripts_btn.pack(side="left", padx=4, pady=5)

        # Load by code
        code_frame = ctk.CTkFrame(page, fg_color=COLORS["bg_medium"], height=48, corner_radius=0)
        code_frame.pack(fill="x")
        code_frame.pack_propagate(False)

        ctk.CTkLabel(code_frame, text="Load by Code:", text_color=COLORS["text_dim"]).pack(side="left", padx=(16, 8), pady=8)
        self._hub_code_entry = ctk.CTkEntry(
            code_frame, width=160,
            placeholder_text="Enter script code",
            fg_color=COLORS["input_bg"], border_color=COLORS["input_border"],
            text_color=COLORS["text"], placeholder_text_color=COLORS["text_dim"],
        )
        self._hub_code_entry.pack(side="left", padx=4, pady=8)
        ctk.CTkButton(
            code_frame, text="Load", width=70, height=30,
            fg_color=COLORS["button_bg"], hover_color=COLORS["button_hover"],
            text_color=COLORS["text_bright"], corner_radius=6,
            command=self._load_script_by_code,
        ).pack(side="left", padx=(4, 16), pady=8)

        # URL load bar
        url_frame = ctk.CTkFrame(page, fg_color=COLORS["bg_medium"], height=48, corner_radius=0)
        url_frame.pack(fill="x")
        url_frame.pack_propagate(False)

        ctk.CTkLabel(url_frame, text="Load from URL:", text_color=COLORS["text_dim"]).pack(side="left", padx=(16, 8), pady=8)
        self.hub_url_entry = ctk.CTkEntry(
            url_frame, placeholder_text="https://raw.githubusercontent.com/...",
            fg_color=COLORS["input_bg"], border_color=COLORS["input_border"],
            text_color=COLORS["text"], placeholder_text_color=COLORS["text_dim"],
        )
        self.hub_url_entry.pack(side="left", fill="x", expand=True, padx=4, pady=8)
        ctk.CTkButton(
            url_frame, text="Load", width=70, height=30,
            fg_color=COLORS["button_bg"], hover_color=COLORS["button_hover"],
            text_color=COLORS["text_bright"], corner_radius=6,
            command=self._load_script_from_url,
        ).pack(side="right", padx=(4, 16), pady=8)

        # Scrollable script list
        self.hub_scroll = ctk.CTkScrollableFrame(
            page, fg_color=COLORS["bg_dark"],
            scrollbar_button_color=COLORS["scrollbar"],
        )
        self.hub_scroll.pack(fill="both", expand=True, padx=8, pady=8)

        self._populate_hub_default()

    def _populate_hub_default(self):
        for w in self.hub_scroll.winfo_children():
            w.destroy()
        for script in DEFAULT_SCRIPTS:
            self._add_hub_card(script)

    def _switch_hub_tab(self, tab):
        self._hub_tab = tab
        if tab == "community":
            self._hub_community_btn.configure(fg_color=COLORS["accent"], text_color=COLORS["text_bright"])
            self._hub_myscripts_btn.configure(fg_color=COLORS["tab_inactive"], text_color=COLORS["text_dim"])
        else:
            self._hub_community_btn.configure(fg_color=COLORS["tab_inactive"], text_color=COLORS["text_dim"])
            self._hub_myscripts_btn.configure(fg_color=COLORS["accent"], text_color=COLORS["text_bright"])
        self._refresh_hub()

    def _refresh_hub(self):
        if not self._auth.configured or not self._auth.logged_in:
            self._populate_hub_default()
            return

        for w in self.hub_scroll.winfo_children():
            w.destroy()
        ctk.CTkLabel(
            self.hub_scroll, text="Loading...",
            text_color=COLORS["text_dim"],
        ).pack(pady=20)

        def fetch():
            try:
                if self._hub_tab == "community":
                    scripts = self._db.get_all_scripts(self._auth.id_token)
                else:
                    scripts = self._db.get_my_scripts(self._auth.id_token, self._auth.uid)
                self.after(0, lambda: self._populate_hub_results(scripts))
            except Exception as e:
                self.after(0, lambda: self._log(f"Hub refresh failed: {e}", "error"))
                self.after(0, self._populate_hub_default)

        threading.Thread(target=fetch, daemon=True).start()

    def _populate_hub_results(self, scripts):
        for w in self.hub_scroll.winfo_children():
            w.destroy()

        if self._hub_tab == "community":
            for script in DEFAULT_SCRIPTS:
                self._add_hub_card(script)
            scripts = [s for s in scripts if s.get("listed", True)]

        if not scripts:
            if self._hub_tab == "my_scripts":
                ctk.CTkLabel(
                    self.hub_scroll,
                    text="You haven't published any scripts yet.\nUse the Publish button to share your scripts!",
                    text_color=COLORS["text_dim"],
                    font=ctk.CTkFont(size=12),
                ).pack(pady=20)
            return

        for script in scripts:
            is_own = (script.get("author_uid") == self._auth.uid)
            self._add_hub_card(script, show_manage=is_own)

    def _add_hub_card(self, script_data, show_manage=False):
        card = ctk.CTkFrame(self.hub_scroll, fg_color=COLORS["bg_medium"], corner_radius=10)
        card.pack(fill="x", pady=4, padx=4)

        left = ctk.CTkFrame(card, fg_color="transparent")
        left.pack(side="left", fill="both", expand=True, padx=16, pady=12)

        name_text = script_data.get("name", "Untitled")
        if not script_data.get("listed", True) and script_data.get("share_code"):
            name_text += "  (Unlisted)"
        ctk.CTkLabel(
            left, text=name_text,
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color=COLORS["text_bright"], anchor="w",
        ).pack(anchor="w")
        ctk.CTkLabel(
            left, text=f"by {script_data.get('author', 'Unknown')}",
            font=ctk.CTkFont(size=11),
            text_color=COLORS["accent"], anchor="w",
        ).pack(anchor="w")
        desc = script_data.get("description", "")
        if desc:
            ctk.CTkLabel(
                left, text=desc,
                font=ctk.CTkFont(size=11),
                text_color=COLORS["text_dim"], anchor="w",
            ).pack(anchor="w")

        share_code = script_data.get("share_code", "")
        if share_code:
            ctk.CTkLabel(
                left, text=f"Code: {share_code}",
                font=ctk.CTkFont(size=10),
                text_color=COLORS["text_dim"], anchor="w",
            ).pack(anchor="w", pady=(2, 0))

        right = ctk.CTkFrame(card, fg_color="transparent")
        right.pack(side="right", padx=16, pady=12)

        ctk.CTkButton(
            right, text="Load", width=70, height=28,
            fg_color=COLORS["button_bg"], hover_color=COLORS["button_hover"],
            text_color=COLORS["text_bright"], corner_radius=6,
            command=lambda s=script_data: self._load_hub_script(s),
        ).pack(pady=1)
        ctk.CTkButton(
            right, text="Execute", width=70, height=28,
            fg_color=COLORS["accent_dim"], hover_color=COLORS["accent"],
            text_color=COLORS["text_bright"], corner_radius=6,
            command=lambda s=script_data: self._execute_hub_script(s),
        ).pack(pady=1)

        if show_manage and "id" in script_data:
            is_listed = script_data.get("listed", True)
            ctk.CTkButton(
                right, text="Unlist" if is_listed else "Relist", width=70, height=24,
                fg_color=COLORS["warning"] if is_listed else COLORS["success"],
                hover_color="#d97706" if is_listed else "#16a34a",
                text_color=COLORS["bg_dark"], corner_radius=6,
                font=ctk.CTkFont(size=10),
                command=lambda s=script_data: self._toggle_listing(s),
            ).pack(pady=1)
            ctk.CTkButton(
                right, text="Delete", width=70, height=24,
                fg_color=COLORS["error"], hover_color="#dc2626",
                text_color=COLORS["text_bright"], corner_radius=6,
                font=ctk.CTkFont(size=10),
                command=lambda s=script_data: self._delete_hub_script(s),
            ).pack(pady=1)

    def _load_hub_script(self, script_data):
        self.editor.delete("1.0", "end")
        self.editor.insert("1.0", script_data.get("code", ""))
        self._on_editor_change()
        self._show_page("editor")
        self._log(f"Loaded from hub: {script_data.get('name', 'Untitled')}", "info")

    def _execute_hub_script(self, script_data):
        if not self.watcher.attached:
            self._log("Roblox is not detected.", "warning")
            return
        if not self.api.connected:
            self._log("Not attached. Press Attach first.", "warning")
            return
        code = script_data.get("code", "")
        safe, blocked = self._check_safe_mode(code)
        if not safe:
            self._log(f"Safe Mode blocked: {', '.join(blocked)}", "warning")
            self._log("Disable Safe Mode in Settings to run this script.", "info")
            return
        self._log(f"Executing hub script: {script_data.get('name', 'Untitled')}", "info")

        def run():
            ok, err = self.api.execute(code)
            if ok:
                self.after(0, lambda: self._log(f"Hub script '{script_data.get('name')}' executed.", "success"))
            else:
                self.after(0, lambda: self._log(f"Execution failed: {err}", "error"))

        threading.Thread(target=run, daemon=True).start()

    def _publish_script(self):
        if not self._auth.logged_in:
            self._log("You must be logged in to publish scripts.", "warning")
            return

        code = self.editor.get("1.0", "end-1c").strip()
        if not code:
            self._log("No script to publish.", "warning")
            return

        dialog = ctk.CTkInputDialog(text="Script name:", title="Publish Script")
        name = dialog.get_input()
        if not name or not name.strip():
            return

        desc_dialog = ctk.CTkInputDialog(text="Description (optional):", title="Publish Script")
        description = desc_dialog.get_input() or ""

        self._log(f"Publishing '{name.strip()}'...", "info")

        def publish():
            ok, result = self._db.publish_script(
                self._auth.id_token, self._auth.uid, self._auth.username,
                name.strip(), description.strip(), code,
            )
            def on_done():
                if ok:
                    self._log(f"Published '{name.strip()}' to the hub! Share code: {result}", "success")
                else:
                    self._log(f"Publish failed: {result}", "error")
            self.after(0, on_done)

        threading.Thread(target=publish, daemon=True).start()

    def _delete_hub_script(self, script_data):
        doc_id = script_data.get("id")
        if not doc_id:
            return

        def delete():
            ok = self._db.delete_script(self._auth.id_token, doc_id)
            def on_done():
                if ok:
                    self._log(f"Deleted '{script_data.get('name')}'", "info")
                    self._refresh_hub()
                else:
                    self._log("Delete failed", "error")
            self.after(0, on_done)

        threading.Thread(target=delete, daemon=True).start()

    def _load_script_by_code(self):
        code = self._hub_code_entry.get().strip().upper()
        if not code:
            return
        if not self._auth.logged_in:
            self._log("Log in to load scripts by code.", "warning")
            return
        self._log(f"Looking up script code: {code}...", "info")

        def fetch():
            script = self._db.get_script_by_code(self._auth.id_token, code)
            def on_done():
                if script:
                    self._add_hub_card(script)
                    self._log(f"Found: {script.get('name')} by {script.get('author')}", "success")
                else:
                    self._log(f"No script found with code: {code}", "warning")
            self.after(0, on_done)

        threading.Thread(target=fetch, daemon=True).start()

    def _toggle_listing(self, script_data):
        doc_id = script_data.get("id")
        if not doc_id:
            return
        currently_listed = script_data.get("listed", True)
        new_listed = not currently_listed
        action = "Relisting" if new_listed else "Unlisting"
        self._log(f"{action} '{script_data.get('name')}'...", "info")

        def update():
            ok = self._db.update_script_listing(self._auth.id_token, doc_id, new_listed)
            def on_done():
                if ok:
                    status = "listed" if new_listed else "unlisted"
                    self._log(f"Script '{script_data.get('name')}' is now {status}.", "success")
                    if script_data.get("share_code"):
                        self._log(f"  Share code: {script_data['share_code']}", "info")
                    self._refresh_hub()
                else:
                    self._log("Failed to update listing.", "error")
            self.after(0, on_done)

        threading.Thread(target=update, daemon=True).start()

    def _load_script_from_url(self):
        url = self.hub_url_entry.get().strip()
        if not url:
            return
        self._log("Fetching script from URL...", "info")

        def fetch():
            try:
                resp = requests.get(url, timeout=10)
                resp.raise_for_status()
                code = resp.text
                self.after(0, lambda: self._on_url_script_loaded(url, code))
            except Exception as e:
                self.after(0, lambda: self._log(f"Failed to fetch: {e}", "error"))

        threading.Thread(target=fetch, daemon=True).start()

    def _on_url_script_loaded(self, url, code):
        name = url.split("/")[-1] if "/" in url else "Remote Script"
        self._add_hub_card({
            "name": name,
            "author": "Remote",
            "description": url[:80],
            "code": code,
        })
        self._log(f"Script loaded: {name} ({len(code)} chars)", "success")

    # ------- Settings page --------------------------------------------------

    def _build_settings_page(self):
        page = ctk.CTkFrame(self.main_area, fg_color=COLORS["bg_dark"], corner_radius=0)
        self.pages["settings"] = page

        toolbar = ctk.CTkFrame(page, fg_color=COLORS["bg_medium"], height=44, corner_radius=0)
        toolbar.pack(fill="x")
        toolbar.pack_propagate(False)

        ctk.CTkLabel(
            toolbar, text="Settings",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color=COLORS["text"],
        ).pack(side="left", padx=16)

        scroll = ctk.CTkScrollableFrame(
            page, fg_color=COLORS["bg_dark"],
            scrollbar_button_color=COLORS["scrollbar"],
        )
        scroll.pack(fill="both", expand=True, padx=8, pady=8)

        # General
        self._settings_section(scroll, "General")

        IonizedToggle(scroll, "Auto-attach to Roblox", callback=self._toggle_auto_attach).pack(fill="x", padx=16, pady=4)
        IonizedToggle(scroll, "Always on Top", callback=self._toggle_topmost).pack(fill="x", padx=16, pady=4)
        IonizedSlider(scroll, "Editor Font Size", from_=10, to=24, callback=self._set_font_size).pack(fill="x", padx=16, pady=4)

        # Safe Mode
        self._settings_section(scroll, "Safe Mode")

        safe_desc = ctk.CTkLabel(
            scroll,
            text="Blocks dangerous functions (environment hooks, remote firing,\n"
                 "file system access, HTTP requests, debug library abuse).\n"
                 "Scripts using blocked APIs will be refused.",
            font=ctk.CTkFont(size=11), text_color=COLORS["text_dim"],
            justify="left", anchor="w",
        )
        safe_desc.pack(fill="x", padx=16, pady=(0, 4))

        self._safe_mode_toggle = IonizedToggle(scroll, "Enable Safe Mode", callback=self._toggle_safe_mode)
        self._safe_mode_toggle.pack(fill="x", padx=16, pady=4)
        if self.config.get("safe_mode", False):
            self._safe_mode_toggle.var.set(True)

        # Appearance
        self._settings_section(scroll, "Appearance")

        IonizedSlider(scroll, "Window Opacity", from_=50, to=100, callback=self._set_opacity).pack(fill="x", padx=16, pady=4)

        # Auto-Update
        self._settings_section(scroll, "Updates")

        self._auto_update_toggle = IonizedToggle(scroll, "Check for updates on startup", callback=self._toggle_auto_update)
        self._auto_update_toggle.pack(fill="x", padx=16, pady=4)
        if self.config.get("auto_update", True):
            self._auto_update_toggle.var.set(True)

        update_btn_frame = ctk.CTkFrame(scroll, fg_color="transparent")
        update_btn_frame.pack(fill="x", padx=16, pady=4)

        ctk.CTkButton(
            update_btn_frame, text="Check for Updates", width=160, height=32,
            fg_color=COLORS["accent"], hover_color=COLORS["accent_hover"],
            text_color=COLORS["text_bright"], corner_radius=6,
            command=lambda: self._check_for_updates(silent=False),
        ).pack(side="left", padx=(0, 8))

        ctk.CTkButton(
            update_btn_frame, text="Apply Update", width=130, height=32,
            fg_color=COLORS["success"], hover_color="#16a34a",
            text_color=COLORS["bg_dark"], corner_radius=6,
            command=self._apply_update,
        ).pack(side="left")

        # Account
        if self._auth.configured:
            self._settings_section(scroll, "Account")

            acc_frame = ctk.CTkFrame(scroll, fg_color=COLORS["bg_medium"], corner_radius=10)
            acc_frame.pack(fill="x", padx=16, pady=8)

            if self._auth.logged_in:
                row = ctk.CTkFrame(acc_frame, fg_color="transparent")
                row.pack(fill="x", padx=16, pady=(12, 4))
                ctk.CTkLabel(row, text="Logged in as", text_color=COLORS["text_dim"], anchor="w", width=120).pack(side="left")
                ctk.CTkLabel(
                    row, text=self._auth.username,
                    text_color=COLORS["accent_hover"], anchor="w",
                    font=ctk.CTkFont(weight="bold"),
                ).pack(side="left")

                ctk.CTkButton(
                    acc_frame, text="Log Out", width=100, height=30,
                    fg_color=COLORS["error"], hover_color="#dc2626",
                    text_color=COLORS["text_bright"], corner_radius=6,
                    command=self._logout,
                ).pack(padx=16, pady=(4, 12))
            else:
                ctk.CTkLabel(
                    acc_frame, text="Not logged in",
                    text_color=COLORS["text_dim"],
                ).pack(padx=16, pady=12)

        # About
        self._settings_section(scroll, "About")

        info_frame = ctk.CTkFrame(scroll, fg_color=COLORS["bg_medium"], corner_radius=10)
        info_frame.pack(fill="x", padx=16, pady=8)

        for line in [
            ("Name", "Ionized External"),
            ("Version", "1.0.0"),
            ("Author", "Ionized"),
            ("Config Dir", CONFIG_DIR),
        ]:
            row = ctk.CTkFrame(info_frame, fg_color="transparent")
            row.pack(fill="x", padx=16, pady=4)
            ctk.CTkLabel(row, text=line[0], text_color=COLORS["text_dim"], anchor="w", width=120).pack(side="left")
            ctk.CTkLabel(row, text=line[1], text_color=COLORS["text"], anchor="w").pack(side="left")

        ctk.CTkButton(
            scroll, text="Open Config Folder", width=160, height=32,
            fg_color=COLORS["bg_light"], hover_color=COLORS["accent_dim"],
            text_color=COLORS["text_bright"], corner_radius=6,
            command=lambda: os.startfile(CONFIG_DIR) if os.path.exists(CONFIG_DIR) else None,
        ).pack(padx=16, pady=12, anchor="w")

    def _settings_section(self, parent, title):
        header = ctk.CTkFrame(parent, fg_color="transparent")
        header.pack(fill="x", padx=16, pady=(16, 4))
        ctk.CTkLabel(
            header, text=title,
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color=COLORS["accent"],
        ).pack(side="left")
        ctk.CTkFrame(header, height=1, fg_color=COLORS["border"]).pack(side="left", fill="x", expand=True, padx=(12, 0))

    def _toggle_auto_attach(self, val):
        self.config["auto_attach"] = val
        save_config(self.config)

    def _toggle_topmost(self, val):
        self.config["topmost"] = val
        save_config(self.config)
        self.attributes("-topmost", val)

    def _set_font_size(self, val):
        size = int(float(val))
        self.config["editor_font_size"] = size
        save_config(self.config)
        self.editor.configure(font=("Consolas", size))
        self.line_nums.configure(font=("Consolas", size))

    def _set_opacity(self, val):
        opacity = float(val) / 100.0
        self.config["opacity"] = opacity
        save_config(self.config)
        self.attributes("-alpha", opacity)

    def _toggle_safe_mode(self, val):
        self.config["safe_mode"] = bool(val)
        save_config(self.config)
        state = "enabled" if val else "disabled"
        self._log(f"Safe Mode {state}.", "info")
        self._show_toast("Safe Mode", f"Safe Mode {state}")

    def _toggle_auto_update(self, val):
        self.config["auto_update"] = bool(val)
        save_config(self.config)

    def _logout(self):
        self._auth.logout()
        self.config.pop("auth_token", None)
        self.config.pop("refresh_token", None)
        self.config.pop("username", None)
        self.config.pop("uid", None)
        save_config(self.config)
        self._log("Logged out.", "info")
        messagebox.showinfo("Logged Out", "You have been logged out. Restart the app to log in again.")

    # ------- Toast notification ---------------------------------------------

    def _show_toast(self, title, subtitle="", duration=4000):
        ToastNotification(self, title, subtitle, duration)

    # ------- Safe mode check ------------------------------------------------

    def _check_safe_mode(self, code):
        if not self.config.get("safe_mode", False):
            return True, []
        blocked = []
        for pattern, name in SAFE_MODE_BLOCKED:
            if re.search(pattern, code):
                blocked.append(name)
        return len(blocked) == 0, blocked

    # ------- In-game notification injection ---------------------------------

    def _inject_notification(self, version):
        script = IONIZED_NOTIFICATION_SCRIPT.replace("{version}", version)
        def inject():
            try:
                self.api.execute(script)
            except Exception:
                pass
        threading.Thread(target=inject, daemon=True).start()

    # ------- Auto-update ----------------------------------------------------

    def _check_for_updates(self, silent=True):
        if not UPDATE_CHECK_URL:
            if not silent:
                self._log("Auto-update URL not configured.", "warning")
            return

        def check():
            try:
                resp = requests.get(UPDATE_CHECK_URL, timeout=10)
                resp.raise_for_status()
                data = resp.json()
                remote_ver = data.get("version", "")
                download_url = data.get("download_url", "")
                changelog = data.get("changelog", "")
                if remote_ver and remote_ver != CURRENT_VERSION:
                    def notify():
                        self._show_toast(
                            f"Update available: v{remote_ver}",
                            changelog[:60] if changelog else "Check Settings to update.",
                            duration=6000,
                        )
                        self._pending_update = {
                            "version": remote_ver,
                            "url": download_url,
                            "changelog": changelog,
                        }
                        self._log(f"Update available: v{remote_ver} (current: v{CURRENT_VERSION})", "info")
                        if changelog:
                            self._log(f"  Changelog: {changelog}", "info")
                    self.after(0, notify)
                elif not silent:
                    self.after(0, lambda: self._log(f"You are on the latest version (v{CURRENT_VERSION}).", "success"))
            except Exception as e:
                if not silent:
                    self.after(0, lambda: self._log(f"Update check failed: {e}", "error"))

        threading.Thread(target=check, daemon=True).start()

    def _apply_update(self):
        update = getattr(self, "_pending_update", None)
        if not update or not update.get("url"):
            self._log("No update available.", "info")
            return

        if not getattr(sys, "frozen", False):
            self._log("Auto-update only works with the built .exe — run build.bat first.", "warning")
            return

        download_url = update["url"]
        self._log(f"Downloading v{update['version']}...", "info")

        def download():
            try:
                resp = requests.get(download_url, timeout=120, stream=True)
                resp.raise_for_status()

                current_exe = sys.executable
                temp_exe = current_exe + ".new"
                total = 0
                with open(temp_exe, "wb") as f:
                    for chunk in resp.iter_content(chunk_size=8192):
                        f.write(chunk)
                        total += len(chunk)

                self.after(0, lambda: self._log(f"Downloaded {total // 1024} KB. Restarting...", "success"))

                batch = os.path.join(os.path.dirname(current_exe), "_ionized_update.bat")
                with open(batch, "w") as f:
                    f.write("@echo off\n")
                    f.write("timeout /t 2 /nobreak >nul\n")
                    f.write(f'move /y "{temp_exe}" "{current_exe}"\n')
                    f.write(f'start "" "{current_exe}"\n')
                    f.write('del "%~f0"\n')

                import subprocess
                self.after(500, lambda: (
                    subprocess.Popen(
                        batch, shell=True,
                        creationflags=0x08000000,
                    ),
                    self._on_close(),
                ))
            except Exception as e:
                self.after(0, lambda: self._log(f"Update failed: {e}", "error"))
                try:
                    os.remove(current_exe + ".new")
                except Exception:
                    pass

        threading.Thread(target=download, daemon=True).start()

    def _cleanup_old_updates(self):
        if not getattr(sys, "frozen", False):
            return
        exe_dir = os.path.dirname(sys.executable)
        for f in ["_ionized_update.bat"]:
            path = os.path.join(exe_dir, f)
            try:
                if os.path.exists(path):
                    os.remove(path)
            except Exception:
                pass
        for f in os.listdir(exe_dir):
            if f.endswith(".new"):
                try:
                    os.remove(os.path.join(exe_dir, f))
                except Exception:
                    pass

    # ------- Roblox status / attach -----------------------------------------

    def _attach(self):
        if not self.watcher.attached:
            self._log("Cannot attach — Roblox is not running.", "warning")
            return
        if self.api.connected:
            self._log("Already attached.", "info")
            return

        pid = self.watcher.pid
        self.attach_btn.configure(text="Attaching...", state="disabled")
        self._log(f"--- Attaching via Xeno (PID {pid}) ---", "info")

        def log_step(status, step, detail):
            if status == "PASS":
                self.after(0, lambda s=step, d=detail: self._log(f"  PASS  {s}: {d}", "success"))
            elif status == "FAIL":
                self.after(0, lambda s=step, d=detail: self._log(f"  FAIL  {s}: {d}", "error"))
            else:
                self.after(0, lambda s=step, d=detail: self._log(f"  ....  {s}: {d}", "info"))

        def do_attach():
            result, _ = self.api.attach(pid, on_step=log_step)

            def finish():
                if result == 0:
                    self._log("--- Attached successfully ---", "success")
                    self.attach_btn.configure(
                        text="Attached", state="normal",
                        fg_color=COLORS["success"], hover_color=COLORS["success"])
                    ver = self.api._version
                    self._show_toast("Ionized External Connected", f"Using Xeno v{ver}")
                    self._inject_notification(ver)
                else:
                    self._log("--- Attach failed (see errors above) ---", "error")
                    self.attach_btn.configure(text="Attach", state="normal",
                        fg_color=COLORS["accent"], hover_color=COLORS["accent_hover"])

            self.after(0, finish)

        threading.Thread(target=do_attach, daemon=True).start()

    def _on_roblox_status(self, attached, pid):
        def update():
            if attached:
                self.status_dot.configure(text_color=COLORS["success"])
                self.status_label.configure(text=f"Roblox (PID {pid})", text_color=COLORS["success"])
                self._log(f"Roblox detected — PID {pid}", "success")
            else:
                self.status_dot.configure(text_color=COLORS["error"])
                self.status_label.configure(text="Not Detected", text_color=COLORS["text_dim"])
                self._log("Roblox disconnected", "warning")
                if self.api.connected:
                    self.api.disconnect()
                    self._log("Disconnected from Roblox.", "info")
                self.attach_btn.configure(
                    text="Attach", state="normal",
                    fg_color=COLORS["accent"], hover_color=COLORS["accent_hover"])
        self.after(0, update)

    # ------- Cleanup --------------------------------------------------------

    def _on_close(self):
        self._editor_tabs[self._active_tab_idx]["content"] = self.editor.get("1.0", "end-1c")
        self.api.shutdown()
        self.watcher.stop()
        save_config(self.config)
        self.destroy()


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    app = IonizedExternal()
    app.mainloop()
