"""
精神科訪問看護ステーション 開業準備ダッシュボード
FastAPI アプリケーション
"""

import json as _json
import logging
import os
import threading
import urllib.request
import uuid
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import HTMLResponse, JSONResponse, PlainTextResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from app.database import (
    init_db,
    get_houmon_offices,
    get_houmon_stats,
    get_houmon_update_log,
    update_houmon_memo,
    update_houmon_favorite,
    kv_get,
    kv_set,
    save_contact,
    get_contacts,
    save_recruit,
    get_recruits,
    save_survey,
    get_surveys,
    save_houkoku,
    get_houkoku_all,
    get_houkoku_by_reporter,
)
from app.scheduler import run_houmon_update, start_scheduler, stop_scheduler
from app.fetcher_houmon import fetch_houmon_comparison
from app.line_bot import handle_line_webhook, handle_nihongo_webhook

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # 起動時
    init_db()
    start_scheduler()

    # 訪問看護の初回データ取得
    houmon_stats = get_houmon_stats()
    if houmon_stats["total"] == 0:
        logger.info("訪問看護 初回データ取得を開始します...")
        result = await run_houmon_update()
        logger.info(f"訪問看護 初回取得結果: {result}")

    yield

    # 終了時
    stop_scheduler()


app = FastAPI(
    title="精神科訪問看護ステーション 開業準備ダッシュボード",
    lifespan=lifespan,
)

app.mount("/static", StaticFiles(directory="app/static"), name="static")


# ── API エンドポイント ──────────────────────────────────────


class MemoRequest(BaseModel):
    memo: str

class FavoriteRequest(BaseModel):
    is_favorite: bool

class ContactRequest(BaseModel):
    name: str
    contact: str
    type: str = ""
    message: str = ""


# ── 訪問看護 API エンドポイント ─────────────────────────────


@app.get("/api/houmon/stats")
def api_houmon_stats():
    return get_houmon_stats()


@app.get("/api/houmon/offices")
def api_houmon_offices(category: Optional[str] = None, favorite_only: bool = False):
    return get_houmon_offices(category, favorite_only)


@app.patch("/api/houmon/offices/{office_id}/memo")
def api_houmon_update_memo(office_id: int, body: MemoRequest):
    update_houmon_memo(office_id, body.memo)
    return {"ok": True}


@app.patch("/api/houmon/offices/{office_id}/favorite")
def api_houmon_update_favorite(office_id: int, body: FavoriteRequest):
    update_houmon_favorite(office_id, body.is_favorite)
    return {"ok": True}


@app.post("/api/houmon/update")
async def api_houmon_update(force: bool = False):
    result = await run_houmon_update(force=force)
    return result


@app.get("/api/houmon/cities")
def api_houmon_cities():
    data = fetch_houmon_comparison()
    return data


@app.get("/api/houmon/update-log")
def api_houmon_update_log():
    return get_houmon_update_log(20)


# ── お問い合わせ API ─────────────────────────────────────


def _send_contact_email(name: str, contact: str, type_: str, message: str):
    """お問い合わせ内容を Resend API 経由で通知"""
    api_key = os.environ.get("RESEND_API_KEY", "")
    if not api_key:
        logger.warning("RESEND_API_KEY が未設定のためメール通知をスキップ")
        return "no_key"
    to_email = os.environ.get("GMAIL_USER", "ayumi.godo@gmail.com")
    payload = _json.dumps({
        "from": "いっぽHP <noreply@ippo-kango.jp>",
        "to": [to_email],
        "subject": f"【いっぽHP】{type_} - {name}様",
        "text": (
            f"【いっぽ HP お問い合わせ】\n\n"
            f"お名前: {name}\n"
            f"連絡先: {contact}\n"
            f"種類: {type_}\n"
            f"メッセージ:\n{message or '（なし）'}\n"
        ),
    }).encode("utf-8")
    req = urllib.request.Request(
        "https://api.resend.com/emails",
        data=payload,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "User-Agent": "ippo-kango/1.0",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            result = resp.read().decode()
        logger.info(f"お問い合わせ通知メール送信完了: {name}")
        return "sent"
    except Exception as e:
        logger.error(f"メール送信失敗: {e}")
        return str(e)


@app.post("/api/contact")
def api_contact(body: ContactRequest):
    save_contact(body.name, body.contact, body.type, body.message)
    threading.Thread(
        target=_send_contact_email,
        args=(body.name, body.contact, body.type, body.message),
        daemon=True,
    ).start()
    return {"ok": True}


@app.get("/api/contacts")
def api_contacts(request: Request):
    if not _is_local(request):
        raise HTTPException(status_code=403, detail="ローカル環境からのみアクセスできます")
    return get_contacts()


# ── 採用応募 API ─────────────────────────────────────

UPLOAD_DIR = Path(__file__).parent.parent / "data" / "uploads"
ALLOWED_EXTENSIONS = {".pdf", ".doc", ".docx"}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB


def _send_recruit_email(name: str, contact: str, qualification: str,
                        experience: str, employment_type: str, message: str,
                        file_name: str, file_path: str):
    """採用応募内容を Resend API 経由で通知"""
    api_key = os.environ.get("RESEND_API_KEY", "")
    if not api_key:
        logger.warning("RESEND_API_KEY が未設定のためメール通知をスキップ")
        return "no_key"
    to_email = os.environ.get("GMAIL_USER", "ayumi.godo@gmail.com")
    email_data = {
        "from": "いっぽHP <noreply@ippo-kango.jp>",
        "to": [to_email],
        "subject": f"【いっぽ採用】応募 - {name}様",
        "text": (
            f"【いっぽ 採用応募】\n\n"
            f"お名前: {name}\n"
            f"連絡先: {contact}\n"
            f"保有資格: {qualification or '（未選択）'}\n"
            f"臨床経験: {experience or '（未選択）'}\n"
            f"希望雇用形態: {employment_type or '（未選択）'}\n"
            f"履歴書: {file_name or '（なし）'}\n\n"
            f"メッセージ:\n{message or '（なし）'}\n"
        ),
    }
    if file_path and file_name:
        try:
            import base64
            with open(file_path, "rb") as f:
                file_content = base64.b64encode(f.read()).decode("utf-8")
            email_data["attachments"] = [{"filename": file_name, "content": file_content}]
        except Exception as e:
            logger.error(f"添付ファイル読み込み失敗: {e}")
    payload = _json.dumps(email_data).encode("utf-8")
    req = urllib.request.Request(
        "https://api.resend.com/emails",
        data=payload,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "User-Agent": "ippo-kango/1.0",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            resp.read()
        logger.info(f"採用応募通知メール送信完了: {name}")
        return "sent"
    except Exception as e:
        logger.error(f"採用メール送信失敗: {e}")
        return str(e)


@app.post("/api/recruit")
async def api_recruit(
    name: str = Form(...),
    contact: str = Form(...),
    qualification: str = Form(""),
    experience: str = Form(""),
    employment_type: str = Form(""),
    message: str = Form(""),
    file: Optional[UploadFile] = File(None),
):
    file_path_str = None
    file_original_name = None

    if file and file.filename:
        ext = os.path.splitext(file.filename)[1].lower()
        if ext not in ALLOWED_EXTENSIONS:
            raise HTTPException(status_code=400, detail="PDF・Word形式のファイルのみアップロード可能です")

        contents = await file.read()
        if len(contents) > MAX_FILE_SIZE:
            raise HTTPException(status_code=400, detail="ファイルサイズは10MB以下にしてください")

        UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
        safe_name = f"{uuid.uuid4().hex}{ext}"
        save_path = UPLOAD_DIR / safe_name
        save_path.write_bytes(contents)

        file_path_str = str(save_path)
        file_original_name = file.filename

    save_recruit(name, contact, qualification, experience, employment_type,
                 message, file_path_str, file_original_name)

    threading.Thread(
        target=_send_recruit_email,
        args=(name, contact, qualification, experience, employment_type,
              message, file_original_name or "", file_path_str or ""),
        daemon=True,
    ).start()

    return {"ok": True}


@app.get("/api/recruits")
def api_recruits(request: Request):
    if not _is_local(request):
        raise HTTPException(status_code=403, detail="ローカル環境からのみアクセスできます")
    return get_recruits()


# ── 採用調査票 API ─────────────────────────────────────


def _send_survey_email(name: str, phone: str, email: str, form_data: dict,
                       file_name: str, file_path: str):
    """採用調査票の回答を Resend API 経由で通知"""
    api_key = os.environ.get("RESEND_API_KEY", "")
    if not api_key:
        logger.warning("RESEND_API_KEY が未設定のためメール通知をスキップ")
        return "no_key"
    to_email = os.environ.get("GMAIL_USER", "ayumi.godo@gmail.com")

    # 年収計算
    base = int(form_data.get("current_base") or 0)
    allow = int(form_data.get("current_allowance") or 0)
    bonus = int(form_data.get("current_bonus") or 0)
    annual = (base + allow) * 12 + bonus
    annual_str = f"{annual:,}円" if annual > 0 else "（未入力）"

    email_data = {
        "from": "いっぽHP <noreply@ippo-kango.jp>",
        "to": [to_email],
        "subject": f"【いっぽ採用】調査票回答 - {name}様",
        "text": (
            f"【いっぽ 採用調査票】\n\n"
            f"━━ 基本情報 ━━\n"
            f"お名前: {name}\n"
            f"ふりがな: {form_data.get('name_kana', '')}\n"
            f"電話番号: {phone}\n"
            f"メール: {email}\n\n"
            f"━━ 現在のご状況 ━━\n"
            f"就業状況: {form_data.get('work_status', '（未選択）')}\n"
            f"勤務先: {form_data.get('current_workplace', '（未入力）')}\n"
            f"保有資格: {form_data.get('qualification', '（未選択）')}\n"
            f"臨床経験: {form_data.get('clinical_years', '（未選択）')}\n"
            f"訪問看護経験: {form_data.get('houmon_exp', '（未選択）')}\n"
            f"得意分野: {form_data.get('specialty', '（未選択）')}\n\n"
            f"━━ 現在の年収 ━━\n"
            f"月額基本給: {base:,}円\n"
            f"月額手当: {allow:,}円\n"
            f"賞与(年間): {bonus:,}円\n"
            f"推定年収: {annual_str}\n\n"
            f"━━ ご希望条件 ━━\n"
            f"希望月給: {int(form_data.get('desired_salary') or 0):,}円\n"
            f"希望雇用形態: {form_data.get('desired_type', '（未選択）')}\n"
            f"入社可能時期: {form_data.get('start_date', '（未選択）')}\n"
            f"オンコール: {form_data.get('oncall', '（未選択）')}\n"
            f"通勤手段: {form_data.get('commute', '（未選択）')}\n"
            f"通勤時間: {form_data.get('commute_time', '（未選択）')}\n\n"
            f"━━ その他 ━━\n"
            f"履歴書: {file_name or '（なし）'}\n"
            f"メッセージ:\n{form_data.get('message', '（なし）')}\n"
        ),
    }
    if file_path and file_name:
        try:
            import base64
            with open(file_path, "rb") as f:
                file_content = base64.b64encode(f.read()).decode("utf-8")
            email_data["attachments"] = [{"filename": file_name, "content": file_content}]
        except Exception as e:
            logger.error(f"添付ファイル読み込み失敗: {e}")
    payload = _json.dumps(email_data).encode("utf-8")
    req = urllib.request.Request(
        "https://api.resend.com/emails",
        data=payload,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "User-Agent": "ippo-kango/1.0",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            resp.read()
        logger.info(f"採用調査票通知メール送信完了: {name}")
        return "sent"
    except Exception as e:
        logger.error(f"調査票メール送信失敗: {e}")
        return str(e)


@app.post("/api/survey")
async def api_survey(
    name: str = Form(...),
    phone: str = Form(...),
    email: str = Form(...),
    name_kana: str = Form(""),
    work_status: str = Form(""),
    current_workplace: str = Form(""),
    qualification: str = Form(""),
    clinical_years: str = Form(""),
    houmon_exp: str = Form(""),
    specialty: str = Form(""),
    current_base: str = Form(""),
    current_allowance: str = Form(""),
    current_bonus: str = Form(""),
    desired_salary: str = Form(""),
    desired_type: str = Form(""),
    start_date: str = Form(""),
    oncall: str = Form(""),
    commute: str = Form(""),
    commute_time: str = Form(""),
    message: str = Form(""),
    file: Optional[UploadFile] = File(None),
):
    file_path_str = None
    file_original_name = None

    if file and file.filename:
        ext = os.path.splitext(file.filename)[1].lower()
        if ext not in ALLOWED_EXTENSIONS:
            raise HTTPException(status_code=400, detail="PDF・Word形式のファイルのみアップロード可能です")

        contents = await file.read()
        if len(contents) > MAX_FILE_SIZE:
            raise HTTPException(status_code=400, detail="ファイルサイズは10MB以下にしてください")

        UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
        safe_name = f"{uuid.uuid4().hex}{ext}"
        save_path = UPLOAD_DIR / safe_name
        save_path.write_bytes(contents)

        file_path_str = str(save_path)
        file_original_name = file.filename

    form_data = {
        "name_kana": name_kana, "work_status": work_status,
        "current_workplace": current_workplace, "qualification": qualification,
        "clinical_years": clinical_years, "houmon_exp": houmon_exp,
        "specialty": specialty, "current_base": current_base,
        "current_allowance": current_allowance, "current_bonus": current_bonus,
        "desired_salary": desired_salary, "desired_type": desired_type,
        "start_date": start_date, "oncall": oncall,
        "commute": commute, "commute_time": commute_time, "message": message,
    }

    save_survey(name, phone, email, desired_salary, desired_type,
                _json.dumps(form_data, ensure_ascii=False),
                file_path_str, file_original_name)

    threading.Thread(
        target=_send_survey_email,
        args=(name, phone, email, form_data,
              file_original_name or "", file_path_str or ""),
        daemon=True,
    ).start()

    return {"ok": True}


@app.get("/api/surveys")
def api_surveys(request: Request):
    if not _is_local(request):
        raise HTTPException(status_code=403, detail="ローカル環境からのみアクセスできます")
    return get_surveys()


# ── LINE Bot Webhook ──────────────────────────────────────


@app.post("/line/webhook")
async def line_webhook(request: Request):
    body = await request.body()
    signature = request.headers.get("X-Line-Signature", "")
    result = handle_line_webhook(body, signature)
    return JSONResponse(content=result)


@app.post("/line/nihongo-webhook")
async def line_nihongo_webhook(request: Request):
    body = await request.body()
    signature = request.headers.get("X-Line-Signature", "")
    result = handle_nihongo_webhook(body, signature)
    return JSONResponse(content=result)


# ── ガントチャート同期 API ─────────────────────────────────


@app.get("/api/gantt")
def api_gantt_get():
    data = kv_get("gantt")
    if data:
        return JSONResponse(content={"data": data["value"], "updated_at": data["updated_at"]})
    return JSONResponse(content={"data": None, "updated_at": None})


class GanttSaveRequest(BaseModel):
    data: str


class HoukokuRequest(BaseModel):
    reporter: str
    client_name: str = ""
    visit_type: str = "psychiatric"  # "psychiatric" or "physical"
    visit_date: str
    visit_time: str
    stay_minutes: int
    nursing_note: str
    consultation: Optional[str] = None


SOAP_SYSTEM_PROMPT = (
    "あなたは精神科訪問看護の看護記録を整形するアシスタントです。\n"
    "スタッフが入力したざっくりしたメモを、カイポケの「観察記録」欄に貼れるSOAP形式の看護記録に整えてください。\n\n"
    "【フォーマット】\n"
    "S）利用者の発言・訴え（メモにあれば）\n\n"
    "O）客観的観察（精神・表情面、身体・移動面、セルフケア、排泄、個人衛生、服薬・睡眠、対人・支援環境など、メモに含まれる項目のみ）\n\n"
    "A）アセスメント（状態の分析・評価）\n\n"
    "P）計画（今後の看護方針・次回の注意点）\n\n"
    "【ルール】\n"
    "- 必ずS）O）A）P）の4項目すべてを出力する。省略しないこと\n"
    "- S）に利用者の直接的な発言がメモにない場合は「特記なし」と記載する\n"
    "- メモにない情報は絶対に捏造しない\n"
    "- メモの内容を忠実に反映し、文章として整える\n"
    "- 箇条書きで簡潔に。長文にしすぎない\n"
    "- 「〜である。」「〜と考えられる。」のように記録体で書く\n"
    "- 余計な前置き・説明は不要。SOAP本文のみ出力する"
)

PSYCHIATRIC_SYSTEM_PROMPT = (
    "あなたは精神科訪問看護の看護記録を整形するアシスタントです。\n"
    "スタッフが入力したざっくりしたメモを、カイポケの精神科訪問看護記録の各項目に振り分けて整えてください。\n\n"
    "【出力フォーマット（JSON）】\n"
    "以下のJSON形式で出力してください。各項目はメモの内容から該当するものを記録体で記載します。\n"
    "該当する情報がメモにない項目は空文字にしてください。\n"
    "{\n"
    '  "daily_rhythm": "生活リズムの確立に関する記録",\n'
    '  "life_skills": "家事能力、社会技能等の獲得に関する記録",\n'
    '  "relationships": "対人関係の改善（家族含む）に関する記録",\n'
    '  "social_resources": "社会資源活用の支援に関する記録",\n'
    '  "medication": "薬物療法継続への援助に関する記録",\n'
    '  "physical_complication": "身体合併症の発症・悪化の防止に関する記録",\n'
    '  "other": "その他の記録",\n'
    '  "gaf": GAFスコア（1-100の整数。判定できない場合は0）\n'
    "}\n\n"
    "【ルール】\n"
    "- メモにない情報は絶対に捏造しない\n"
    "- メモの内容を忠実に各項目に振り分け、文章として整える\n"
    "- 「〜である。」「〜と考えられる。」のように記録体で書く\n"
    "- GAFスコアはメモの内容から推定する。睡眠・食事・服薬・対人関係・就労状況などを総合的に判断する\n"
    "- 余計な前置き・説明は不要。JSON本文のみ出力する"
)


def _call_gemini(system_prompt: str, user_text: str, max_tokens: int = 1500) -> Optional[str]:
    """Gemini APIを呼び出す共通関数"""
    api_key = os.environ.get("GEMINI_API_KEY", "")
    if not api_key:
        logger.warning("GEMINI_API_KEY が未設定のためAI整形をスキップ")
        return None

    payload = _json.dumps({
        "contents": [{"parts": [{"text": user_text}]}],
        "systemInstruction": {"parts": [{"text": system_prompt}]},
        "generationConfig": {"maxOutputTokens": max_tokens},
    }).encode("utf-8")

    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent?key={api_key}"
    req = urllib.request.Request(
        url,
        data=payload,
        headers={"Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            result = _json.loads(resp.read().decode())
        return result["candidates"][0]["content"]["parts"][0]["text"]
    except Exception as e:
        logger.error(f"Gemini API呼び出し失敗: {e}")
        return None


def _generate_kaipoke_record(nursing_note: str, consultation: Optional[str] = None) -> str:
    """ざっくりメモからカイポケ観察記録用のSOAP形式テキストを生成"""
    prompt_text = nursing_note
    if consultation and consultation.strip():
        prompt_text += f"\n\n相談したいこと: {consultation}"

    generated = _call_gemini(SOAP_SYSTEM_PROMPT, prompt_text)
    if generated:
        logger.info("カイポケ記録 AI生成完了")
        return generated

    lines = [nursing_note]
    if consultation and consultation.strip():
        lines += ["", f"【相談事項】{consultation}"]
    return "\n".join(lines)


def _generate_psychiatric_record(nursing_note: str, consultation: Optional[str] = None) -> dict:
    """ざっくりメモから精神科訪問看護7項目+GAFを生成"""
    prompt_text = nursing_note
    if consultation and consultation.strip():
        prompt_text += f"\n\n相談したいこと: {consultation}"

    generated = _call_gemini(PSYCHIATRIC_SYSTEM_PROMPT, prompt_text, max_tokens=2000)
    if generated:
        try:
            # ```json ... ``` で囲まれている場合を除去
            text = generated.strip()
            if text.startswith("```"):
                text = text.split("\n", 1)[1]
                text = text.rsplit("```", 1)[0]
            parsed = _json.loads(text)
            logger.info("精神科記録 AI生成完了")
            return parsed
        except Exception as e:
            logger.error(f"精神科記録 JSONパース失敗: {e}")

    return {
        "daily_rhythm": "",
        "life_skills": "",
        "relationships": "",
        "social_resources": "",
        "medication": "",
        "physical_complication": "",
        "other": nursing_note,
        "gaf": 0,
    }


@app.post("/api/houkoku")
def api_houkoku(body: HoukokuRequest):
    """訪問報告 → Discord Webhook送信 + カイポケテキスト生成"""
    # Discord Embed 色: 緑(通常) / 黄(相談あり) / 赤(30分超過)
    has_consult = bool(body.consultation and body.consultation.strip())
    over_30 = body.stay_minutes > 30
    if over_30:
        color = 0xDC2626  # 赤
    elif has_consult:
        color = 0xFBBF24  # 黄
    else:
        color = 0x3A9D6E  # 緑

    # カイポケ用テキスト生成（AI整形）
    kaipoke_text = _generate_kaipoke_record(body.nursing_note, body.consultation)

    # 精神科の場合は追加で7項目+GAFを生成
    psych_record = None
    if body.visit_type == "psychiatric":
        psych_record = _generate_psychiatric_record(body.nursing_note, body.consultation)

    type_label = "精神科" if body.visit_type == "psychiatric" else "身体科"
    fields = [
        {"name": "👤 利用者", "value": body.client_name or "（未入力）", "inline": True},
        {"name": "🏥 種別", "value": type_label, "inline": True},
        {"name": "📅 訪問日時", "value": f"{body.visit_date} {body.visit_time}", "inline": True},
        {"name": "⏱ 滞在時間", "value": f"{body.stay_minutes}分" + (" ⚠超過" if over_30 else ""), "inline": True},
        {"name": "📝 看護記録（SOAP）", "value": kaipoke_text[:1024], "inline": False},
    ]
    if psych_record:
        psych_items = {
            "生活リズムの確立": psych_record.get("daily_rhythm", ""),
            "家事能力・社会技能等の獲得": psych_record.get("life_skills", ""),
            "対人関係の改善": psych_record.get("relationships", ""),
            "社会資源活用の支援": psych_record.get("social_resources", ""),
            "薬物療法継続への援助": psych_record.get("medication", ""),
            "身体合併症の発症・悪化の防止": psych_record.get("physical_complication", ""),
            "その他": psych_record.get("other", ""),
        }
        psych_lines = [f"・{k}: {v}" for k, v in psych_items.items() if v]
        gaf = psych_record.get("gaf", 0)
        if psych_lines:
            fields.append({"name": "🧠 精神科記録", "value": "\n".join(psych_lines)[:1024], "inline": False})
        if gaf:
            fields.append({"name": "📊 GAF", "value": f"{gaf}点", "inline": True})
    if has_consult:
        fields.append({"name": "💬 相談したいこと、悩んでいること", "value": body.consultation[:1024], "inline": False})

    embed_title = f"訪問報告（{body.reporter}）"
    embed = {
        "title": embed_title,
        "color": color,
        "fields": fields,
    }

    discord_sent = False
    webhook_url = os.environ.get("DISCORD_WEBHOOK_HOUKOKU", "")
    if webhook_url:
        payload = _json.dumps({"embeds": [embed]}).encode("utf-8")
        req = urllib.request.Request(
            webhook_url,
            data=payload,
            headers={"Content-Type": "application/json", "User-Agent": "ippo-houkoku/1.0"},
        )
        try:
            with urllib.request.urlopen(req, timeout=10) as resp:
                resp.read()
            discord_sent = True
            logger.info("訪問報告 Discord送信完了")
        except Exception as e:
            logger.error(f"訪問報告 Discord送信失敗: {e}")
    else:
        logger.warning("DISCORD_WEBHOOK_HOUKOKU が未設定のためDiscord送信をスキップ")

    # DB保存
    psych_json = _json.dumps(psych_record, ensure_ascii=False) if psych_record else None
    save_houkoku(body.reporter, body.visit_date, body.visit_time,
                 body.stay_minutes, body.nursing_note, body.consultation, kaipoke_text,
                 client_name=body.client_name, visit_type=body.visit_type,
                 psychiatric_record=psych_json)

    result = {"ok": True, "discord_sent": discord_sent, "kaipoke_text": kaipoke_text}
    if psych_record:
        result["psychiatric_record"] = psych_record
    return result


class HoukokuAuthRequest(BaseModel):
    pin: str


# PIN → ユーザー情報（環境変数から取得、フォールバック付き）
def _get_houkoku_pins() -> dict:
    raw = os.environ.get("HOUKOKU_PINS", "")
    if raw:
        # 形式: "1001:滝田:staff,1002:劉:staff,1192:管理者:admin"
        pins = {}
        for entry in raw.split(","):
            parts = entry.strip().split(":")
            if len(parts) == 3:
                pins[parts[0]] = {"name": parts[1], "mode": parts[2]}
        return pins
    # フォールバック（環境変数未設定時）
    return {
        "1001": {"name": "滝田", "mode": "staff"},
        "1002": {"name": "劉", "mode": "staff"},
        "1192": {"name": "管理者", "mode": "admin"},
    }


@app.post("/api/houkoku/auth")
def api_houkoku_auth(body: HoukokuAuthRequest):
    """PIN認証（サーバーサイド）"""
    pins = _get_houkoku_pins()
    user = pins.get(body.pin)
    if not user:
        raise HTTPException(status_code=401, detail="PINが違います")
    return {"name": user["name"], "mode": user["mode"]}


@app.get("/api/houkoku/list")
def api_houkoku_list(reporter: Optional[str] = None):
    if reporter:
        return get_houkoku_by_reporter(reporter)
    return get_houkoku_all()


@app.delete("/api/houkoku/{report_id}")
def api_houkoku_delete(report_id: int):
    """訪問報告を削除（管理者用）"""
    from app.database import get_conn
    with get_conn() as conn:
        conn.execute("DELETE FROM houkoku_reports WHERE id=?", (report_id,))
    return {"ok": True}


@app.put("/api/gantt")
def api_gantt_save(body: GanttSaveRequest):
    kv_set("gantt", body.data)
    return {"ok": True}


# ── フロントエンド ──────────────────────────────────────────


def _is_local(request: Request) -> bool:
    host = request.client.host if request.client else ""
    return host in ("127.0.0.1", "::1", "localhost")


MAINTENANCE_HTML = """<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>訪問看護ステーション いっぽ</title>
<link rel="icon" href="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'><circle cx='50' cy='50' r='45' fill='%233a9d6e'/><text x='50' y='62' text-anchor='middle' font-size='40' fill='white' font-family='serif'>歩</text></svg>">
<style>
*{margin:0;padding:0;box-sizing:border-box}
body{min-height:100vh;display:flex;align-items:center;justify-content:center;background:linear-gradient(135deg,#e8f5e9,#f1f8e9);font-family:'Helvetica Neue',Arial,'Hiragino Kaku Gothic ProN',sans-serif;color:#2d5a3d}
.wrap{text-align:center;padding:2rem}
.logo{font-size:3rem;font-weight:700;color:#3a9d6e;margin-bottom:.5rem;letter-spacing:.1em}
.sub{font-size:1.1rem;color:#5a8a6a;margin-bottom:2.5rem}
.msg{font-size:1.4rem;font-weight:600;margin-bottom:1rem}
.detail{font-size:.95rem;color:#6a9a7a;line-height:1.8}
</style>
</head>
<body>
<div class="wrap">
<div class="logo">いっぽ</div>
<div class="sub">訪問看護ステーション</div>
<div class="msg">ホームページ準備中です</div>
<div class="detail">現在、サイトをリニューアル中です。<br>もうしばらくお待ちください。</div>
</div>
</body>
</html>"""


@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    host = request.headers.get("host", "")
    if "ippo-kango.jp" in host:
        with open("app/static/hp-ippo.html", encoding="utf-8") as f:
            return f.read()
    with open("app/static/strategy.html", encoding="utf-8") as f:
        return f.read()


@app.get("/robots.txt", response_class=PlainTextResponse)
async def robots_txt():
    return """User-agent: *
Allow: /
Disallow: /strategy
Disallow: /houmon-simulator
Disallow: /contract-kanai
Disallow: /sougyou-plan
Disallow: /tel-kouseikyoku
Disallow: /itaku-tanka
Disallow: /survey
Disallow: /api/

Sitemap: https://ippo-kango.jp/sitemap.xml
"""


@app.get("/sitemap.xml")
async def sitemap_xml():
    xml = """<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <url>
    <loc>https://ippo-kango.jp/</loc>
    <changefreq>weekly</changefreq>
    <priority>1.0</priority>
  </url>
  <url>
    <loc>https://ippo-kango.jp/recruit</loc>
    <changefreq>weekly</changefreq>
    <priority>0.9</priority>
  </url>
</urlset>"""
    return Response(content=xml, media_type="application/xml")


@app.get("/googlefad0947a8a10a546.html", response_class=HTMLResponse)
async def google_verify():
    return "google-site-verification: googlefad0947a8a10a546.html"


@app.get("/recruit", response_class=HTMLResponse)
async def recruit():
    with open("app/static/recruit.html", encoding="utf-8") as f:
        return f.read()


@app.get("/survey", response_class=HTMLResponse)
async def survey():
    with open("app/static/survey.html", encoding="utf-8") as f:
        return f.read()


@app.get("/hp-ippo", response_class=HTMLResponse)
async def hp_ippo():
    with open("app/static/hp-ippo.html", encoding="utf-8") as f:
        return f.read()


@app.get("/houmon-simulator", response_class=HTMLResponse)
async def houmon_simulator(request: Request):
    if not _is_local(request):
        raise HTTPException(status_code=403, detail="ローカル環境からのみアクセスできます")
    with open("app/static/houmon-simulator.html", encoding="utf-8") as f:
        return f.read()


@app.get("/ippo/houkoku", response_class=HTMLResponse)
async def ippo_houkoku():
    with open("app/static/houkoku.html", encoding="utf-8") as f:
        return f.read()


@app.get("/ippo/houkoku-list", response_class=HTMLResponse)
async def ippo_houkoku_list():
    with open("app/static/houkoku-list.html", encoding="utf-8") as f:
        return f.read()


@app.get("/ippo/houkoku-manual", response_class=HTMLResponse)
async def ippo_houkoku_manual():
    with open("app/static/houkoku-manual.html", encoding="utf-8") as f:
        return f.read()


@app.get("/ippo/ryoukin", response_class=HTMLResponse)
async def ippo_ryoukin():
    with open("app/static/ryoukin-keisan.html", encoding="utf-8") as f:
        return f.read()


@app.get("/itaku-tanka", response_class=HTMLResponse)
async def itaku_tanka(request: Request):
    if not _is_local(request):
        raise HTTPException(status_code=403, detail="ローカル環境からのみアクセスできます")
    with open("app/static/itaku-tanka.html", encoding="utf-8") as f:
        return f.read()


@app.get("/strategy", response_class=HTMLResponse)
async def strategy():
    with open("app/static/strategy.html", encoding="utf-8") as f:
        return f.read()


@app.get("/contract-kanai", response_class=HTMLResponse)
async def contract_kanai(request: Request):
    if not _is_local(request):
        raise HTTPException(status_code=403, detail="ローカル環境からのみアクセスできます")
    with open("app/static/contract-kanai.html", encoding="utf-8") as f:
        return f.read()


@app.get("/sougyou-plan", response_class=HTMLResponse)
async def sougyou_plan(request: Request):
    if not _is_local(request):
        raise HTTPException(status_code=403, detail="ローカル環境からのみアクセスできます")
    with open("app/static/sougyou-plan.html", encoding="utf-8") as f:
        return f.read()


@app.get("/tel-kouseikyoku", response_class=HTMLResponse)
async def tel_kouseikyoku(request: Request):
    if not _is_local(request):
        raise HTTPException(status_code=403, detail="ローカル環境からのみアクセスできます")
    with open("app/static/tel-kouseikyoku.html", encoding="utf-8") as f:
        return f.read()
