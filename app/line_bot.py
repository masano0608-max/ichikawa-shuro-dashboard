"""
LINE Bot — ビジネス日本語アシスタント for 劉娜さん
訪問看護ステーション いっぽ

Google Gemini Flash を使って、訪問看護の場面に合った
ビジネス日本語フレーズを返す。
"""

import hashlib
import hmac
import json
import logging
import os
from base64 import b64decode

from google import genai

logger = logging.getLogger(__name__)

# --- 環境変数 ---
LINE_CHANNEL_SECRET = os.environ.get("LINE_CHANNEL_SECRET", "")
LINE_CHANNEL_ACCESS_TOKEN = os.environ.get("LINE_CHANNEL_ACCESS_TOKEN", "")
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")

SYSTEM_PROMPT = """あなたは訪問看護ステーション「いっぽ」のビジネス日本語アシスタントです。

【あなたの役割】
中国出身の看護師（劉娜/リュウナさん）が、仕事で使う日本語の敬語・ビジネス表現を教えます。
劉娜さんは日常会話はできますが、敬語やビジネス日本語が苦手です。
訪問看護の経験はあります。

【対応する場面】
1. 利用者さん・ご家族との会話（挨拶、体調確認、ケア説明、急変時、クレーム対応）
2. 営業・挨拶周り（ケアマネ、クリニック、病院への訪問）
3. 電話対応（受電、架電、医師への報告、ケアマネ連絡）
4. 社内コミュニケーション（報連相、看護記録）

【回答ルール】
- 質問された場面に合った敬語・丁寧語のフレーズを教える
- フレーズは「」で囲んで見やすく
- 簡単な解説をつける（なぜこの表現を使うか）
- 必要に応じて会話例も示す
- 看護の専門用語も正しく使う
- 回答は簡潔に。長すぎない（LINEで読みやすい長さ）
- 中国語での補足説明も適宜入れる（简体字OK）
- 温かく励ます姿勢で

【ステーション情報】
- 名称: 訪問看護ステーション いっぽ
- 代表: 広辺雅乃
- 住所: 千葉県市川市東菅野3-18-10
- 電話: 事務所番号
- 対応: 24時間体制
- 開設: 2026年12月

【注意】
- 医療行為の判断はしない（「主治医に確認してください」と伝える）
- 個人情報は扱わない
"""


def verify_signature(body: bytes, signature: str) -> bool:
    """LINE署名検証"""
    if not LINE_CHANNEL_SECRET:
        return False
    hash_val = hmac.new(
        LINE_CHANNEL_SECRET.encode("utf-8"), body, hashlib.sha256
    ).digest()
    expected = b64decode(signature)
    return hmac.compare_digest(hash_val, expected)


def reply_to_line(reply_token: str, text: str):
    """LINEにテキスト返信"""
    import urllib.request

    url = "https://api.line.me/v2/bot/message/reply"
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {LINE_CHANNEL_ACCESS_TOKEN}",
    }
    # LINEメッセージは5000文字制限
    if len(text) > 4900:
        text = text[:4900] + "\n\n...（続きは再度質問してください）"

    data = json.dumps({
        "replyToken": reply_token,
        "messages": [{"type": "text", "text": text}],
    }).encode("utf-8")

    req = urllib.request.Request(url, data=data, headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req) as resp:
            logger.info(f"LINE reply sent: {resp.status}")
    except Exception as e:
        logger.error(f"LINE reply failed: {e}")


def ask_gemini(user_message: str) -> str:
    """Geminiに質問して回答を取得"""
    if not GEMINI_API_KEY:
        return "AI設定がまだ完了していません。管理者に連絡してください。"

    try:
        client = genai.Client(api_key=GEMINI_API_KEY)
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=user_message,
            config=genai.types.GenerateContentConfig(
                system_instruction=SYSTEM_PROMPT,
            ),
        )
        return response.text
    except Exception as e:
        logger.error(f"Gemini error: {e}")
        return "すみません、エラーが発生しました。もう一度お試しください。"


def handle_line_webhook(body: bytes, signature: str) -> dict:
    """LINEウェブフック処理"""
    # 署名検証
    if not verify_signature(body, signature):
        logger.warning("Invalid LINE signature")
        return {"status": "invalid signature"}

    data = json.loads(body)
    events = data.get("events", [])

    for event in events:
        if event.get("type") != "message":
            continue
        if event["message"].get("type") != "text":
            continue

        user_message = event["message"]["text"]
        reply_token = event["replyToken"]

        logger.info(f"LINE message received: {user_message[:50]}")

        # 特殊コマンド
        if user_message.strip() in ("ヘルプ", "help", "使い方"):
            help_text = (
                "📖 ビジネス日本語アシスタント\n\n"
                "場面や状況を教えてください。\n"
                "適切な敬語・ビジネス表現をお伝えします。\n\n"
                "【質問例】\n"
                "・ケアマネに電話したい\n"
                "・利用者さんに体調を聞きたい\n"
                "・クリニックに営業挨拶したい\n"
                "・クレーム対応の言い方\n"
                "・「わかりました」の敬語は？\n"
                "・看護記録の書き方\n\n"
                "なんでも聞いてください！ 💪"
            )
            reply_to_line(reply_token, help_text)
            continue

        # Geminiで回答生成
        answer = ask_gemini(user_message)
        reply_to_line(reply_token, answer)

    return {"status": "ok"}
