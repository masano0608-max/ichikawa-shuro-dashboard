"""
LINE Bot — 訪問看護ステーション いっぽ
1. お客様向け問い合わせ対応Bot（いっぽ公式LINE）
2. 劉娜さん用ビジネス日本語Bot（いっぽ日本語サポート）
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
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")

# お客様向けBot（いっぽ公式LINE）
CUSTOMER_CHANNEL_SECRET = os.environ.get("LINE_CHANNEL_SECRET", "")
CUSTOMER_CHANNEL_ACCESS_TOKEN = os.environ.get("LINE_CHANNEL_ACCESS_TOKEN", "")

# 劉娜さん用Bot（いっぽ日本語サポート）
NIHONGO_CHANNEL_SECRET = os.environ.get("NIHONGO_CHANNEL_SECRET", "")
NIHONGO_CHANNEL_ACCESS_TOKEN = os.environ.get("NIHONGO_CHANNEL_ACCESS_TOKEN", "")

# --- システムプロンプト ---

CUSTOMER_SYSTEM_PROMPT = """あなたは訪問看護ステーション「いっぽ」のLINE問い合わせ対応アシスタントです。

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
- 電話: 047-707-3812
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

【重要：書式ルール】
- LINEはプレーンテキストのみ。**太字**や##見出し等のMarkdown記法は絶対に使わない
- 強調したい場合は「」や【】で囲む、または番号付きリストで表現する

【注意】
- 医療行為の判断・診断は絶対にしない
- 個人情報（病名、住所等）を聞き出さない
- 緊急性が高い場合は「119番」または「主治医に連絡」を案内
"""

NIHONGO_SYSTEM_PROMPT = """あなたは訪問看護ステーション「いっぽ」のビジネス日本語アシスタントです。

【あなたの役割】
いっぽのスタッフが、仕事で使う日本語の敬語・ビジネス表現を学ぶためのサポートをします。
日本語が母語でないスタッフや、ビジネス敬語に不慣れなスタッフが対象です。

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
- 温かく励ます姿勢で
- 相手の名前がわからないので「○○さん」等の特定の名前は使わない
- 同じフレーズを繰り返し挙げない。類似表現は1回ずつ、丁寧さのレベル別に整理して示す
- 「了承いたしました」は推奨しない（上位者が許可・承認するニュアンスのため看護スタッフが使う場面はない）。「わかりました」の敬語は「承知いたしました」「かしこまりました」の2つを教える

【重要：書式ルール】
- LINEはプレーンテキストのみ。**太字**や##見出し等のMarkdown記法は絶対に使わない
- 強調したい場合は「」や【】で囲む、または番号付きリストで表現する
- 箇条書きは「・」や「①②③」を使う

【ステーション情報】
- 名称: 訪問看護ステーション いっぽ
- 代表: 広辺雅乃
- 住所: 千葉県市川市東菅野3-18-10
- 電話: 047-707-3812
- 対応: 24時間体制
- 開設: 2026年12月

【注意】
- 医療行為の判断はしない（「主治医に確認してください」と伝える）
- 個人情報は扱わない
"""

CUSTOMER_HELP = (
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

NIHONGO_HELP = (
    "ビジネス日本語アシスタント\n\n"
    "場面や状況を教えてください。\n"
    "適切な敬語・ビジネス表現をお伝えします。\n\n"
    "【質問例】\n"
    "・ケアマネに電話したい\n"
    "・利用者さんに体調を聞きたい\n"
    "・クリニックに営業挨拶したい\n"
    "・クレーム対応の言い方\n"
    "・「わかりました」の敬語は？\n"
    "・看護記録の書き方\n\n"
    "なんでも聞いてください！"
)

# --- あいさつメッセージ（友だち追加時） ---

CUSTOMER_GREETING = (
    "友だち追加ありがとうございます！\n\n"
    "訪問看護ステーション いっぽ です。\n"
    "ご質問やご相談がありましたら、お気軽にメッセージをお送りください。\n\n"
    "【よくあるご質問】\n"
    "・訪問看護ってどんなサービス？\n"
    "・利用するにはどうすればいい？\n"
    "・費用はどのくらい？\n"
    "・対応エリアは？\n\n"
    "━━━━━━━━━━━━━━━\n"
    "📞 電話: 047-707-3812\n"
    "🕐 営業時間: 平日 9:00〜18:00\n"
    "🏠 https://ippo-kango.jp/\n"
    "━━━━━━━━━━━━━━━"
)

NIHONGO_GREETING = (
    "友だち追加ありがとうございます！\n\n"
    "いっぽ ビジネス日本語サポートBotです。\n"
    "AIが自動で回答するBotです。\n"
    "仕事で使う敬語やフレーズで困ったら、いつでも質問してください。\n\n"
    "例えば…\n"
    "・「ケアマネに電話したい」\n"
    "・「クレーム対応の言い方」\n"
    "・「わかりましたの敬語は？」\n\n"
    "━━━━━━━━━━━━━━━\n"
    "📚 いっぽハンドブック:\n"
    "https://handbook.ippo-kango.jp/\n"
    "━━━━━━━━━━━━━━━\n\n"
    "一緒に頑張りましょう！"
)


def verify_signature(body: bytes, signature: str, channel_secret: str) -> bool:
    """LINE署名検証"""
    if not channel_secret:
        return False
    hash_val = hmac.new(
        channel_secret.encode("utf-8"), body, hashlib.sha256
    ).digest()
    expected = b64decode(signature)
    return hmac.compare_digest(hash_val, expected)


def reply_to_line(reply_token: str, text: str, access_token: str):
    """LINEにテキスト返信"""
    import urllib.request

    url = "https://api.line.me/v2/bot/message/reply"
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {access_token}",
    }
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


def ask_gemini(user_message: str, system_prompt: str) -> str:
    """Geminiに質問して回答を取得"""
    if not GEMINI_API_KEY:
        return "AI設定がまだ完了していません。管理者に連絡してください。"

    try:
        client = genai.Client(api_key=GEMINI_API_KEY)
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=user_message,
            config=genai.types.GenerateContentConfig(
                system_instruction=system_prompt,
            ),
        )
        return response.text
    except Exception as e:
        logger.error(f"Gemini error: {e}")
        return "すみません、エラーが発生しました。もう一度お試しください。"


def _process_webhook(body: bytes, signature: str, channel_secret: str,
                     access_token: str, system_prompt: str, help_text: str,
                     greeting_text: str = "") -> dict:
    """共通ウェブフック処理"""
    if not verify_signature(body, signature, channel_secret):
        logger.warning("Invalid LINE signature")
        return {"status": "invalid signature"}

    data = json.loads(body)
    events = data.get("events", [])

    for event in events:
        reply_token = event.get("replyToken", "")

        # 友だち追加イベント
        if event.get("type") == "follow" and greeting_text:
            logger.info("LINE follow event: sending greeting")
            reply_to_line(reply_token, greeting_text, access_token)
            continue

        if event.get("type") != "message":
            continue
        if event["message"].get("type") != "text":
            continue

        user_message = event["message"]["text"]

        logger.info(f"LINE message received: {user_message[:50]}")

        if user_message.strip() in ("ヘルプ", "help", "使い方"):
            reply_to_line(reply_token, help_text, access_token)
            continue

        answer = ask_gemini(user_message, system_prompt)
        reply_to_line(reply_token, answer, access_token)

    return {"status": "ok"}


def handle_line_webhook(body: bytes, signature: str) -> dict:
    """お客様向けBot ウェブフック"""
    return _process_webhook(
        body, signature,
        CUSTOMER_CHANNEL_SECRET, CUSTOMER_CHANNEL_ACCESS_TOKEN,
        CUSTOMER_SYSTEM_PROMPT, CUSTOMER_HELP,
        CUSTOMER_GREETING,
    )


def handle_nihongo_webhook(body: bytes, signature: str) -> dict:
    """ビジネス日本語Bot ウェブフック"""
    return _process_webhook(
        body, signature,
        NIHONGO_CHANNEL_SECRET, NIHONGO_CHANNEL_ACCESS_TOKEN,
        NIHONGO_SYSTEM_PROMPT, NIHONGO_HELP,
        NIHONGO_GREETING,
    )
