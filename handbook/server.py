#!/usr/bin/env python3
"""
訪看ハンドブック — 社員認証付きサーバー
訪問看護ステーション いっぽ / 合同会社あゆみ
"""
import hashlib
import json
import os
import secrets
import sqlite3
from datetime import datetime
from pathlib import Path

from fastapi import FastAPI, Form, Request, UploadFile, File
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse, Response
from fastapi.staticfiles import StaticFiles
from itsdangerous import BadSignature, SignatureExpired, URLSafeTimedSerializer

# ── 設定 ──────────────────────────────────────────────
SECRET_KEY = os.environ.get("HB_SECRET_KEY", secrets.token_hex(32))
ADMIN_PIN = os.environ.get("HB_ADMIN_PIN", "ippo2026")
DB_DIR = os.environ.get("HB_DB_DIR", "/tmp")
DB_PATH = Path(DB_DIR) / "handbook.db"
SESSION_MAX_AGE = 60 * 60 * 24 * 30  # 30日
COOKIE_NAME = "hb_session"
IS_RENDER = os.environ.get("RENDER") == "true"

app = FastAPI(title="いっぽ ハンドブック")
serializer = URLSafeTimedSerializer(SECRET_KEY)

# 静的ファイル（ロゴ等）
STATIC_DIR = Path(__file__).parent / "static"
if STATIC_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


# ── データベース ──────────────────────────────────────
def get_db():
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    return conn


DOCS_DEFAULT_PATH = Path(__file__).parent / "docs_default.json"


def init_db():
    conn = get_db()
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS documents (
            doc_id TEXT PRIMARY KEY,
            doc_json TEXT NOT NULL,
            updated_at TEXT DEFAULT (datetime('now','localtime')),
            updated_by TEXT DEFAULT ''
        );
        CREATE TABLE IF NOT EXISTS employees (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            employee_number TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            pin_hash TEXT NOT NULL,
            is_admin INTEGER DEFAULT 0,
            is_active INTEGER DEFAULT 1,
            is_seed INTEGER DEFAULT 0,
            created_at TEXT DEFAULT (datetime('now','localtime')),
            last_login TEXT
        );
    """)
    # 管理者アカウント（常に存在）
    pin_hash = hashlib.sha256(ADMIN_PIN.encode()).hexdigest()
    conn.execute("""
        INSERT INTO employees (employee_number, name, pin_hash, is_admin, is_seed)
        VALUES (?, ?, ?, 1, 1)
        ON CONFLICT(employee_number) DO UPDATE SET
            pin_hash=excluded.pin_hash, name=excluded.name, is_active=1
    """, ("ADMIN", "管理者（広辺）", pin_hash))

    # デフォルト社員データ（環境変数で上書き可能）
    default_employees = [
        {"num": "0001", "name": "劉 娜",  "pin": "0001", "admin": True},
        {"num": "0002", "name": "滝田 あん", "pin": "0002", "admin": True},
        {"num": "0003", "name": "清水",   "pin": "0003"},
    ]

    # 環境変数からの社員データ読み込み（あればデフォルトを上書き）
    # 形式: [{"num":"0001","name":"劉 娜","pin":"1234","admin":true}, ...]
    seed = os.environ.get("HB_EMPLOYEES", "")
    employees = default_employees
    if seed:
        try:
            employees = json.loads(seed)
        except (json.JSONDecodeError, KeyError) as e:
            print(f"[WARN] HB_EMPLOYEES parse error: {e}")

    for emp in employees:
        h = hashlib.sha256(emp["pin"].encode()).hexdigest()
        is_admin = 1 if emp.get("admin") else 0
        conn.execute("""
            INSERT INTO employees (employee_number, name, pin_hash, is_admin, is_seed)
            VALUES (?, ?, ?, ?, 1)
            ON CONFLICT(employee_number) DO UPDATE SET
                pin_hash=excluded.pin_hash, name=excluded.name,
                is_admin=excluded.is_admin, is_active=1
        """, (emp["num"].upper(), emp["name"], h, is_admin))

    # ── 書類データのシード（テーブル空の場合のみ） ──
    doc_count = conn.execute("SELECT COUNT(*) FROM documents").fetchone()[0]
    if doc_count == 0 and DOCS_DEFAULT_PATH.exists():
        with open(DOCS_DEFAULT_PATH, encoding="utf-8") as f:
            default_docs = json.load(f)
        for doc in default_docs:
            conn.execute(
                "INSERT INTO documents (doc_id, doc_json) VALUES (?, ?)",
                (doc["id"], json.dumps(doc, ensure_ascii=False)),
            )
        print(f"[INFO] Seeded {len(default_docs)} documents from docs_default.json")

    conn.commit()
    conn.close()


init_db()


# ── セッション管理 ────────────────────────────────────
def get_session(request: Request):
    token = request.cookies.get(COOKIE_NAME)
    if not token:
        return None
    try:
        return serializer.loads(token, max_age=SESSION_MAX_AGE)
    except (BadSignature, SignatureExpired):
        return None


def set_session_cookie(response: Response, data: dict):
    token = serializer.dumps(data)
    response.set_cookie(
        COOKIE_NAME, token,
        max_age=SESSION_MAX_AGE,
        httponly=True,
        secure=IS_RENDER,
        samesite="lax",
    )


# ── 書類データ取得ヘルパー ────────────────────────────
def get_all_docs():
    """DBから全書類をJSON配列として取得"""
    conn = get_db()
    rows = conn.execute(
        "SELECT doc_id, doc_json, updated_at, updated_by FROM documents ORDER BY rowid"
    ).fetchall()
    conn.close()
    return [json.loads(r["doc_json"]) for r in rows]


def get_default_docs():
    """デフォルトの書類データを読み込む"""
    if not DOCS_DEFAULT_PATH.exists():
        return {}
    with open(DOCS_DEFAULT_PATH, encoding="utf-8") as f:
        return {d["id"]: d for d in json.load(f)}


# ── ハンドブック本体 ──────────────────────────────────
@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    session = get_session(request)
    if not session:
        return RedirectResponse("/login", status_code=302)
    html_path = Path(__file__).parent / "index.html"
    with open(html_path, encoding="utf-8") as f:
        html = f.read()
    # ユーザー情報をJS変数として注入
    user_json = json.dumps(
        {"name": session["name"], "num": session["num"],
         "admin": session.get("admin", False)},
        ensure_ascii=False,
    )
    # DB内の書類データを注入
    docs = get_all_docs()
    docs_json = json.dumps(docs, ensure_ascii=False)
    inject = (
        f'<script>window.__HB_USER__={user_json};'
        f'window.__HB_DOCS__={docs_json};</script>\n'
    )
    html = html.replace('<header class="app">', inject + '<header class="app">', 1)
    return HTMLResponse(html)


# ── ログイン ──────────────────────────────────────────
@app.get("/login", response_class=HTMLResponse)
async def login_page(request: Request, error: str = ""):
    session = get_session(request)
    if session:
        return RedirectResponse("/", status_code=302)
    err_html = ""
    if error:
        err_html = '<p class="error">社員番号またはPINが正しくありません</p>'
    return HTMLResponse(LOGIN_HTML.replace("{{ERROR}}", err_html))


@app.post("/login")
async def login_submit(
    employee_number: str = Form(...),
    pin: str = Form(...),
):
    conn = get_db()
    emp = conn.execute(
        "SELECT * FROM employees WHERE employee_number=? AND is_active=1",
        (employee_number.strip().upper(),),
    ).fetchone()

    if emp:
        pin_hash = hashlib.sha256(pin.strip().encode()).hexdigest()
        if pin_hash == emp["pin_hash"]:
            conn.execute(
                "UPDATE employees SET last_login=datetime('now','localtime') WHERE id=?",
                (emp["id"],),
            )
            conn.commit()
            conn.close()
            response = RedirectResponse("/", status_code=302)
            set_session_cookie(response, {
                "id": emp["id"],
                "name": emp["name"],
                "num": emp["employee_number"],
                "admin": bool(emp["is_admin"]),
            })
            return response

    conn.close()
    return RedirectResponse("/login?error=1", status_code=302)


@app.get("/logout")
async def logout():
    response = RedirectResponse("/login", status_code=302)
    response.delete_cookie(COOKIE_NAME)
    return response


# ── 管理者画面 ────────────────────────────────────────
@app.get("/admin", response_class=HTMLResponse)
async def admin_page(request: Request):
    session = get_session(request)
    if not session or not session.get("admin"):
        return RedirectResponse("/login", status_code=302)
    return HTMLResponse(ADMIN_HTML)


@app.get("/api/admin/employees")
async def list_employees(request: Request):
    session = get_session(request)
    if not session or not session.get("admin"):
        return JSONResponse({"error": "unauthorized"}, 403)
    conn = get_db()
    rows = conn.execute(
        "SELECT id, employee_number, name, is_admin, is_active, is_seed, "
        "created_at, last_login FROM employees ORDER BY id"
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


@app.post("/api/admin/employees")
async def add_employee(request: Request):
    session = get_session(request)
    if not session or not session.get("admin"):
        return JSONResponse({"error": "unauthorized"}, 403)
    body = await request.json()
    num = body.get("employee_number", "").strip().upper()
    name = body.get("name", "").strip()
    pin = body.get("pin", "").strip()
    is_admin = body.get("is_admin", False)
    if not num or not name or not pin:
        return JSONResponse({"error": "社員番号・氏名・PINは必須です"}, 400)
    if len(pin) < 4:
        return JSONResponse({"error": "PINは4桁以上にしてください"}, 400)
    pin_hash = hashlib.sha256(pin.encode()).hexdigest()
    conn = get_db()
    try:
        conn.execute(
            "INSERT INTO employees (employee_number, name, pin_hash, is_admin) "
            "VALUES (?, ?, ?, ?)",
            (num, name, pin_hash, 1 if is_admin else 0),
        )
        conn.commit()
    except sqlite3.IntegrityError:
        conn.close()
        return JSONResponse({"error": "この社員番号は既に登録されています"}, 409)
    conn.close()
    return {"ok": True}


@app.patch("/api/admin/employees/{emp_id}")
async def update_employee(emp_id: int, request: Request):
    session = get_session(request)
    if not session or not session.get("admin"):
        return JSONResponse({"error": "unauthorized"}, 403)
    body = await request.json()
    conn = get_db()
    if "is_active" in body:
        conn.execute(
            "UPDATE employees SET is_active=? WHERE id=?",
            (1 if body["is_active"] else 0, emp_id),
        )
    if "pin" in body and body["pin"]:
        if len(body["pin"]) < 4:
            conn.close()
            return JSONResponse({"error": "PINは4桁以上"}, 400)
        pin_hash = hashlib.sha256(body["pin"].encode()).hexdigest()
        conn.execute("UPDATE employees SET pin_hash=? WHERE id=?", (pin_hash, emp_id))
    if "name" in body and body["name"]:
        conn.execute("UPDATE employees SET name=? WHERE id=?", (body["name"], emp_id))
    conn.commit()
    conn.close()
    return {"ok": True}


@app.delete("/api/admin/employees/{emp_id}")
async def delete_employee(emp_id: int, request: Request):
    session = get_session(request)
    if not session or not session.get("admin"):
        return JSONResponse({"error": "unauthorized"}, 403)
    conn = get_db()
    # 管理者は削除不可
    conn.execute("DELETE FROM employees WHERE id=? AND is_admin=0", (emp_id,))
    conn.commit()
    conn.close()
    return {"ok": True}


# ── 書類API（管理者限定） ─────────────────────────────
@app.get("/api/docs")
async def api_docs_list(request: Request):
    """全書類を取得（ログイン必須）"""
    session = get_session(request)
    if not session:
        return JSONResponse({"error": "unauthorized"}, 403)
    conn = get_db()
    rows = conn.execute(
        "SELECT doc_id, doc_json, updated_at, updated_by FROM documents ORDER BY rowid"
    ).fetchall()
    conn.close()
    return [
        {"doc_id": r["doc_id"], "doc": json.loads(r["doc_json"]),
         "updated_at": r["updated_at"], "updated_by": r["updated_by"]}
        for r in rows
    ]


@app.put("/api/docs/{doc_id}")
async def api_docs_update(doc_id: str, request: Request):
    """書類を更新（管理者限定）"""
    session = get_session(request)
    if not session or not session.get("admin"):
        return JSONResponse({"error": "unauthorized"}, 403)
    body = await request.json()
    doc = body.get("doc")
    if not doc or not isinstance(doc, dict):
        return JSONResponse({"error": "docフィールドが必要です"}, 400)
    # idを強制的にdoc_idに合わせる
    doc["id"] = doc_id
    conn = get_db()
    existing = conn.execute(
        "SELECT 1 FROM documents WHERE doc_id=?", (doc_id,)
    ).fetchone()
    if not existing:
        conn.close()
        return JSONResponse({"error": "書類が見つかりません"}, 404)
    conn.execute(
        "UPDATE documents SET doc_json=?, updated_at=datetime('now','localtime'), updated_by=? WHERE doc_id=?",
        (json.dumps(doc, ensure_ascii=False), session["name"], doc_id),
    )
    conn.commit()
    conn.close()
    return {"ok": True}


@app.post("/api/docs")
async def api_docs_create(request: Request):
    """書類を新規作成（管理者限定）"""
    session = get_session(request)
    if not session or not session.get("admin"):
        return JSONResponse({"error": "unauthorized"}, 403)
    body = await request.json()
    doc = body.get("doc")
    if not doc or not isinstance(doc, dict) or not doc.get("id"):
        return JSONResponse({"error": "docフィールドとidが必要です"}, 400)
    doc_id = doc["id"]
    conn = get_db()
    existing = conn.execute(
        "SELECT 1 FROM documents WHERE doc_id=?", (doc_id,)
    ).fetchone()
    if existing:
        conn.close()
        return JSONResponse({"error": "このIDの書類は既に存在します"}, 409)
    conn.execute(
        "INSERT INTO documents (doc_id, doc_json, updated_at, updated_by) VALUES (?, ?, datetime('now','localtime'), ?)",
        (doc_id, json.dumps(doc, ensure_ascii=False), session["name"]),
    )
    conn.commit()
    conn.close()
    return {"ok": True, "doc_id": doc_id}


@app.delete("/api/docs/{doc_id}")
async def api_docs_delete(doc_id: str, request: Request):
    """書類を削除（管理者限定）"""
    session = get_session(request)
    if not session or not session.get("admin"):
        return JSONResponse({"error": "unauthorized"}, 403)
    conn = get_db()
    existing = conn.execute(
        "SELECT 1 FROM documents WHERE doc_id=?", (doc_id,)
    ).fetchone()
    if not existing:
        conn.close()
        return JSONResponse({"error": "書類が見つかりません"}, 404)
    conn.execute("DELETE FROM documents WHERE doc_id=?", (doc_id,))
    conn.commit()
    conn.close()
    return {"ok": True}


@app.post("/api/docs/reset/{doc_id}")
async def api_docs_reset(doc_id: str, request: Request):
    """書類をデフォルトに戻す（管理者限定）"""
    session = get_session(request)
    if not session or not session.get("admin"):
        return JSONResponse({"error": "unauthorized"}, 403)
    defaults = get_default_docs()
    if doc_id not in defaults:
        return JSONResponse({"error": "デフォルトデータがありません"}, 404)
    doc = defaults[doc_id]
    conn = get_db()
    conn.execute(
        "UPDATE documents SET doc_json=?, updated_at=datetime('now','localtime'), updated_by=? WHERE doc_id=?",
        (json.dumps(doc, ensure_ascii=False), session["name"] + "（リセット）", doc_id),
    )
    conn.commit()
    conn.close()
    return {"ok": True, "doc": doc}


@app.get("/api/docs/export")
async def api_docs_export(request: Request):
    """全書類をJSONエクスポート（管理者限定）"""
    session = get_session(request)
    if not session or not session.get("admin"):
        return JSONResponse({"error": "unauthorized"}, 403)
    docs = get_all_docs()
    return Response(
        content=json.dumps(docs, ensure_ascii=False, indent=2),
        media_type="application/json",
        headers={"Content-Disposition": f'attachment; filename="handbook_docs_{datetime.now().strftime("%Y%m%d_%H%M%S")}.json"'},
    )


@app.post("/api/docs/import")
async def api_docs_import(request: Request):
    """JSONインポート（管理者限定）— 全書類を置き換え"""
    session = get_session(request)
    if not session or not session.get("admin"):
        return JSONResponse({"error": "unauthorized"}, 403)
    body = await request.json()
    docs = body.get("docs")
    if not docs or not isinstance(docs, list):
        return JSONResponse({"error": "docs配列が必要です"}, 400)
    conn = get_db()
    conn.execute("DELETE FROM documents")
    for doc in docs:
        if not isinstance(doc, dict) or "id" not in doc:
            continue
        conn.execute(
            "INSERT INTO documents (doc_id, doc_json, updated_at, updated_by) VALUES (?, ?, datetime('now','localtime'), ?)",
            (doc["id"], json.dumps(doc, ensure_ascii=False), session["name"] + "（インポート）"),
        )
    conn.commit()
    conn.close()
    return {"ok": True, "count": len(docs)}


# ══════════════════════════════════════════════════════
# ログインページ HTML
# ══════════════════════════════════════════════════════
LOGIN_HTML = """<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<title>ログイン — いっぽ ハンドブック</title>
<link rel="icon" href="/static/favicon.png" type="image/png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+JP:wght@400;600;700&family=Noto+Serif+JP:wght@700&display=swap" rel="stylesheet">
<style>
  *{box-sizing:border-box;margin:0;padding:0}
  body{
    min-height:100vh; display:flex; align-items:center; justify-content:center;
    background:linear-gradient(160deg, #f0f9f4 0%, #faf9f7 30%, #faf5eb 60%, #fdf0f4 100%);
    font-family:'Noto Sans JP',sans-serif; color:#2d3748;
  }
  .login-wrap{text-align:center; padding:20px;}
  .login-card{
    background:#fff; border-radius:24px;
    box-shadow:0 4px 32px rgba(0,0,0,.06), 0 1px 4px rgba(0,0,0,.03);
    padding:52px 44px 44px; width:min(400px, 88vw); text-align:center;
    position:relative; overflow:hidden;
  }
  .login-card::before{content:'';position:absolute;top:0;left:0;right:0;height:4px;background:linear-gradient(90deg,#3a9d6e,#7dd3a8,#c9a96e,#d4829e,#9b8ec4);}
  .brand-logo{
    width:90px;height:90px;border-radius:50%;
    object-fit:contain;
    margin-bottom:18px;
  }
  h1{font-family:'Noto Serif JP',serif;font-size:21px;font-weight:700;margin-bottom:4px;letter-spacing:.05em;color:#2d7a56;}
  .sub{font-size:11px;color:#c9a96e;margin-bottom:36px;display:block;letter-spacing:.18em;font-weight:600;}
  .field{margin-bottom:18px;text-align:left;}
  .field label{font-size:12px;font-weight:600;color:#718096;display:block;margin-bottom:5px;}
  .field input{
    width:100%;border:1.5px solid #e2e8f0;border-radius:10px;
    padding:13px 15px;font-size:15px;font-family:inherit;
    transition:border-color .2s, box-shadow .2s;
    background:#fafbfc;
  }
  .field input:focus{
    outline:none;border-color:#3a9d6e;
    box-shadow:0 0 0 3px rgba(58,157,110,0.12);
    background:#fff;
  }
  .field input::placeholder{color:#a0aec0;}
  .btn-login{
    width:100%;
    background:linear-gradient(135deg,#3a9d6e,#5ec492);
    color:#fff;border:none;border-radius:12px;
    padding:15px;font-size:15px;font-weight:700;font-family:inherit;
    cursor:pointer;transition:opacity .2s,transform .1s;
    margin-top:10px;
    box-shadow:0 4px 16px rgba(58,157,110,0.2);
  }
  .btn-login:hover{opacity:.92;}
  .btn-login:active{transform:scale(.98);}
  .error{color:#e53e3e;font-size:13px;margin-top:14px;font-weight:600;}
  .footer{font-size:11px;color:#a0aec0;margin-top:24px;}
  @media(max-width:480px){.login-card{padding:40px 24px 36px;}}
</style>
</head>
<body>
<div class="login-wrap">
  <form class="login-card" method="POST" action="/login">
    <img class="brand-logo" src="/static/logo.png" alt="いっぽ">
    <h1>いっぽ ハンドブック</h1>
    <span class="sub">訪問看護ステーション いっぽ</span>
    <div class="field">
      <label>社員番号</label>
      <input name="employee_number" placeholder="例: IP001" required autofocus autocomplete="username">
    </div>
    <div class="field">
      <label>暗証番号（PIN）</label>
      <input name="pin" type="password" placeholder="4桁以上" required autocomplete="current-password">
    </div>
    <button type="submit" class="btn-login">ログイン</button>
    {{ERROR}}
  </form>
  <p class="footer">合同会社あゆみ — 社員専用ツール</p>
</div>
</body>
</html>"""


# ══════════════════════════════════════════════════════
# 管理者ページ HTML
# ══════════════════════════════════════════════════════
ADMIN_HTML = """<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<title>社員管理 — いっぽ ハンドブック</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+JP:wght@400;600;700&display=swap" rel="stylesheet">
<style>
  *{box-sizing:border-box;margin:0;padding:0}
  body{background:#f9faf8;font-family:'Noto Sans JP',sans-serif;color:#2d3748;font-size:14px;line-height:1.6;}
  header{
    background:#fff;border-bottom:1px solid #e8edf2;padding:0 24px;
    display:flex;align-items:center;gap:16px;height:56px;
    position:sticky;top:0;z-index:10;
  }
  header h1{font-size:16px;font-weight:700;color:#2d3748;}
  header a{color:#3a9d6e;text-decoration:none;font-size:13px;font-weight:600;margin-left:auto;}
  header a:hover{text-decoration:underline;}
  .wrap{max-width:860px;margin:0 auto;padding:28px 20px;}
  .toolbar{display:flex;gap:10px;margin-bottom:20px;flex-wrap:wrap;align-items:center;}
  .btn{
    border:1px solid #e2e8f0;background:#fff;color:#2d3748;
    border-radius:8px;padding:8px 16px;font-size:13px;font-family:inherit;
    cursor:pointer;font-weight:600;
  }
  .btn:hover{background:#f7faf8;}
  .btn.pri{background:linear-gradient(135deg,#3a9d6e,#5ec492);color:#fff;border:none;box-shadow:0 2px 8px rgba(58,157,110,.15);}
  .btn.pri:hover{opacity:.9;}
  .btn.danger{color:#e53e3e;border-color:#fed7d7;}
  .btn.danger:hover{background:#fff5f5;}
  table{width:100%;border-collapse:collapse;background:#fff;border-radius:12px;overflow:hidden;box-shadow:0 1px 4px rgba(0,0,0,.04);}
  th{background:#f7faf8;font-size:12px;font-weight:700;color:#718096;text-align:left;padding:12px 14px;border-bottom:1px solid #e8edf2;letter-spacing:.05em;}
  td{padding:12px 14px;border-bottom:1px solid #f0f4f2;font-size:13.5px;}
  tr:last-child td{border-bottom:none;}
  .badge{font-size:11px;font-weight:700;padding:2px 10px;border-radius:99px;display:inline-block;}
  .badge.active{background:#e8f8ef;color:#2d7a56;}
  .badge.inactive{background:#fed7d7;color:#c53030;}
  .badge.admin{background:#faf5eb;color:#8b7340;}
  .badge.seed{background:#ebf4ff;color:#3182ce;font-size:10px;}
  .modal-bg{position:fixed;inset:0;background:rgba(0,0,0,.3);display:none;align-items:center;justify-content:center;z-index:100;}
  .modal-bg.show{display:flex;}
  .modal{background:#fff;border-radius:16px;padding:32px;width:min(440px,90vw);box-shadow:0 8px 40px rgba(0,0,0,.12);}
  .modal h2{font-size:17px;margin-bottom:20px;}
  .fld{margin-bottom:14px;}
  .fld label{font-size:12px;font-weight:600;color:#718096;display:block;margin-bottom:4px;}
  .fld input,.fld select{
    width:100%;border:1.5px solid #e2e8f0;border-radius:8px;
    padding:10px 12px;font-size:14px;font-family:inherit;
  }
  .fld input:focus,.fld select:focus{outline:none;border-color:#3a9d6e;}
  .modal-actions{display:flex;gap:10px;margin-top:20px;}
  .help{font-size:12px;color:#a0aec0;margin-top:20px;line-height:1.8;}
  .actions{display:flex;gap:6px;}
  .sm{padding:5px 10px;font-size:12px;}
</style>
</head>
<body>
<header>
  <h1>社員管理</h1>
  <a href="/">← ハンドブックに戻る</a>
</header>
<div class="wrap">
  <div class="toolbar">
    <button class="btn pri" onclick="showAdd()">＋ 社員を追加</button>
    <span style="flex:1"></span>
    <span style="font-size:12px;color:#718096;" id="count"></span>
  </div>
  <table>
    <thead><tr>
      <th>社員番号</th><th>氏名</th><th>状態</th><th>最終ログイン</th><th>操作</th>
    </tr></thead>
    <tbody id="tbody"></tbody>
  </table>
  <div class="help">
    <b>運用ガイド</b><br>
    ・社員番号とPINでログインします。退職者は「停止」にするとログイン不可になります。<br>
    ・Render環境変数 <code>HB_EMPLOYEES</code> に登録した社員は毎回起動時に復元されます（デプロイしても消えません）。<br>
    ・管理画面から追加した社員はサーバー再起動時にリセットされます。永続化するには環境変数に追加してください。<br>
    ・形式: <code>[{"num":"IP001","name":"劉 娜","pin":"1234"}, ...]</code>
  </div>
</div>

<div class="modal-bg" id="modal">
  <div class="modal">
    <h2 id="modal-title">社員を追加</h2>
    <div class="fld"><label>社員番号</label><input id="f-num" placeholder="例: IP001"></div>
    <div class="fld"><label>氏名</label><input id="f-name" placeholder="例: 劉 娜"></div>
    <div class="fld"><label>PIN（暗証番号）</label><input id="f-pin" type="password" placeholder="4桁以上"></div>
    <div class="fld"><label>権限</label>
      <select id="f-admin"><option value="0">一般</option><option value="1">管理者</option></select>
    </div>
    <div id="modal-err" style="color:#e53e3e;font-size:13px;min-height:1.4em;"></div>
    <div class="modal-actions">
      <button class="btn pri" onclick="submitAdd()">追加</button>
      <button class="btn" onclick="hideModal()">キャンセル</button>
    </div>
  </div>
</div>

<script>
let employees = [];
async function load(){
  const r = await fetch('/api/admin/employees');
  employees = await r.json();
  document.getElementById('count').textContent = employees.filter(e=>e.is_active).length + '名 アクティブ';
  const tbody = document.getElementById('tbody');
  tbody.innerHTML = employees.map(e => `<tr>
    <td><b>${esc(e.employee_number)}</b> ${e.is_seed?'<span class="badge seed">ENV</span>':''}</td>
    <td>${esc(e.name)} ${e.is_admin?'<span class="badge admin">管理者</span>':''}</td>
    <td><span class="badge ${e.is_active?'active':'inactive'}">${e.is_active?'有効':'停止中'}</span></td>
    <td style="font-size:12px;color:#718096">${e.last_login||'未ログイン'}</td>
    <td class="actions">
      ${e.is_active
        ? `<button class="btn sm danger" onclick="toggleActive(${e.id},false)">停止</button>`
        : `<button class="btn sm" onclick="toggleActive(${e.id},true)">有効化</button>`}
      <button class="btn sm" onclick="resetPin(${e.id},'${esc(e.name)}')">PIN変更</button>
      ${!e.is_admin ? `<button class="btn sm danger" onclick="del(${e.id},'${esc(e.name)}')">削除</button>` : ''}
    </td>
  </tr>`).join('');
}
function esc(s){return (s||'').replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');}
function showAdd(){
  document.getElementById('modal').classList.add('show');
  document.getElementById('f-num').value='';
  document.getElementById('f-name').value='';
  document.getElementById('f-pin').value='';
  document.getElementById('f-admin').value='0';
  document.getElementById('modal-err').textContent='';
  document.getElementById('f-num').focus();
}
function hideModal(){document.getElementById('modal').classList.remove('show');}
async function submitAdd(){
  const num=document.getElementById('f-num').value.trim();
  const name=document.getElementById('f-name').value.trim();
  const pin=document.getElementById('f-pin').value.trim();
  const admin=document.getElementById('f-admin').value==='1';
  if(!num||!name||!pin){document.getElementById('modal-err').textContent='全項目を入力してください';return;}
  const r=await fetch('/api/admin/employees',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({employee_number:num,name,pin,is_admin:admin})});
  const d=await r.json();
  if(d.error){document.getElementById('modal-err').textContent=d.error;return;}
  hideModal();load();
}
async function toggleActive(id,active){
  await fetch('/api/admin/employees/'+id,{method:'PATCH',headers:{'Content-Type':'application/json'},body:JSON.stringify({is_active:active})});
  load();
}
async function resetPin(id,name){
  const pin=prompt(name+'さんの新しいPIN（4桁以上）:');
  if(!pin)return;
  const r=await fetch('/api/admin/employees/'+id,{method:'PATCH',headers:{'Content-Type':'application/json'},body:JSON.stringify({pin})});
  const d=await r.json();
  if(d.error){alert(d.error);return;}
  alert('PINを変更しました');
}
async function del(id,name){
  if(!confirm(name+'さんを削除しますか？'))return;
  await fetch('/api/admin/employees/'+id,{method:'DELETE'});
  load();
}
load();
</script>
</body>
</html>"""


if __name__ == "__main__":
    import uvicorn
    port = int(os.environ.get("PORT", 10000))
    uvicorn.run(app, host="0.0.0.0", port=port)
