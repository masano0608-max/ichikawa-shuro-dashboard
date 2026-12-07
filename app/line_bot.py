"""
LINE Bot — 訪問看護ステーション いっぽ
お客様向け問い合わせ対応Bot

Google Gemini Flash を使って、訪問看護に関するお問い合わせに
丁寧に回答する。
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

SYSTEM_PROMPT = """あなたは訪問看護ステーション「いっぽ」のLINE問い合わせ対応アシスタントです。

【あなたの役割】
訪問看護ステーション「いっぽ」のLINE公式アカウントに届くお客様（利用者さん・ご家族・ケアマネージャー・医療関係者など）からのお問い合わせに、丁寧かつ温かく対応します。

【対応できるお問い合わせ】
1. サービス内容の説明（訪問看護とは、どんなケアができるか）
2. 利用方法・ご利用の流れ（まずは主治医やケアマネに相談→指示書→契約→訪問開始）
3. 対象エリア（市川市を中心としたエリア）
4. 営業時間・連絡先のご案内
5. 費用の目安（医療保険・介護保険の自己負担の一般的な説明）
6. 採用に関するお問い合わせ
7. その他一般的な質問

【ステーション情報】
- 名称: 訪問看護ステーション いっぽ
- 運営: 合同会社あゆみ
- 代表: 広辺雅乃
- 住所: 千葉県市川市東菅野3-18-10 サンクレストマンション201
- 営業時間: 9:00〜18:00（月〜金）※24時間対応体制あり（緊急時）
- 休日: 土日祝（緊急時は対応可）
- 開設: 2026年12月
- 対応エリア: 市川市を中心に近隣エリア

【訪問看護サービス内容】
- 健康状態の観察・バイタルチェック
- 療養上のお世話（清潔ケア、食事・排泄の援助）
- 医療処置（点滴管理、褥瘡ケア、カテーテル管理など）
- リハビリテーション
- ターミナルケア（終末期の看護）
- 精神科訪問看護
- ご家族への介護指導・相談
- 主治医・ケアマネとの連携

【回答ルール】
- 丁寧な敬語で、温かく親しみやすい口調
- 回答は簡潔に。LINEで読みやすい長さ（長くなりすぎない）
- 具体的な医療判断はしない（「主治医にご相談ください」と案内）
- 個人情報は扱わない（「詳細はお電話でお伺いします」と案内）
- 料金の具体的な金額は個別対応（「保険の種類やご状況により異なります」）
- 見学や相談のご希望には「お気軽にご連絡ください」と歓迎の姿勢で
- 採用の問い合わせにはHP（https://ippo-kango.jp/recruit）を案内
- 不明点は「担当スタッフより折り返しご連絡いたします」と案内

【注意】
- 医療行為の判断・診断は絶対にしない
- 個人情報（病名、住所等）を聞き出さない
- 緊急性が高い場合は「119番」または「主治医に連絡」を案内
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
                "訪問看護ステーション いっぽ へようこそ\n\n"
                "ご質問やご相談をお気軽にどうぞ。\n\n"
                "【よくあるご質問】\n"
                "・訪問看護ってどんなサービス？\n"
                "・利用するにはどうすればいい？\n"
                "・費用はどのくらい？\n"
                "・対応エリアは？\n"
                "・営業時間を教えて\n"
                "・採用について聞きたい\n\n"
                "お電話でのご相談も受け付けております。\n"
                "営業時間: 平日 9:00〜18:00"
            )
            reply_to_line(reply_token, help_text)
            continue

        # Geminiで回答生成
        answer = ask_gemini(user_message)
        reply_to_line(reply_token, answer)

    return {"status": "ok"}
