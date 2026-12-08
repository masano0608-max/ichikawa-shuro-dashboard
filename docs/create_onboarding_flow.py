#!/usr/bin/env python3
"""入社手続きフロー図 PDF生成（正社員・パート比較）"""

import os
from fpdf import FPDF

FONT_PATH = "/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc"
OUTPUT_DIR = os.path.expanduser("~/Desktop/合同会社あゆみ/03_雇用・労務")


class PDF(FPDF):
    def __init__(self):
        super().__init__()
        self.add_font("gothic", "", FONT_PATH)
        self.set_auto_page_break(auto=False)


# ── 色定義 ──
C_GREEN = (58, 157, 110)
C_GREEN_LIGHT = (230, 245, 237)
C_BLUE = (52, 120, 180)
C_BLUE_LIGHT = (228, 240, 252)
C_ORANGE = (210, 130, 50)
C_ORANGE_LIGHT = (255, 243, 228)
C_GRAY = (100, 100, 100)
C_GRAY_LIGHT = (245, 245, 245)
C_WHITE = (255, 255, 255)
C_DARK = (40, 40, 40)


def draw_arrow(pdf, x, y1, y2):
    """下向き矢印"""
    pdf.set_draw_color(*C_GREEN)
    pdf.set_line_width(0.6)
    pdf.line(x, y1, x, y2 - 2)
    # 矢尻
    pdf.line(x, y2 - 2, x - 2, y2 - 5)
    pdf.line(x, y2 - 2, x + 2, y2 - 5)


def draw_phase_box(pdf, x, y, w, h, label, bg_color, text_color=C_WHITE):
    """フェーズラベル（角丸風ボックス）"""
    pdf.set_fill_color(*bg_color)
    pdf.set_draw_color(*bg_color)
    r = 2
    pdf.rect(x, y, w, h, "F")
    pdf.set_font("gothic", "", 10)
    pdf.set_text_color(*text_color)
    pdf.set_xy(x, y + 1)
    pdf.cell(w, h - 2, label, align="C")


def draw_doc_box(pdf, x, y, w, h, lines, bg_color, border_color):
    """書類ボックス"""
    pdf.set_fill_color(*bg_color)
    pdf.set_draw_color(*border_color)
    pdf.set_line_width(0.3)
    pdf.rect(x, y, w, h, "DF")
    pdf.set_text_color(*C_DARK)
    cy = y + 2
    for line in lines:
        if line.startswith("★"):
            pdf.set_font("gothic", "", 7.5)
            pdf.set_text_color(*C_ORANGE)
        elif line.startswith("●"):
            pdf.set_font("gothic", "", 7.5)
            pdf.set_text_color(*C_GREEN)
        else:
            pdf.set_font("gothic", "", 8)
            pdf.set_text_color(*C_DARK)
        pdf.set_xy(x + 2, cy)
        pdf.cell(w - 4, 4, line)
        cy += 4
    pdf.set_text_color(*C_DARK)


def draw_badge(pdf, x, y, text, color):
    """小さなバッジ"""
    pdf.set_fill_color(*color)
    tw = pdf.get_string_width(text) + 4
    pdf.rect(x, y, tw, 5, "F")
    pdf.set_font("gothic", "", 6.5)
    pdf.set_text_color(*C_WHITE)
    pdf.set_xy(x, y + 0.5)
    pdf.cell(tw, 4, text, align="C")
    pdf.set_text_color(*C_DARK)
    return tw


def create_flow_page1(pdf):
    """ページ1: 全体フロー"""
    lm = 15
    pdf.add_page()
    pdf.set_margins(lm, 15, 15)
    pw = pdf.w - 30

    y = 12
    pdf.set_y(y)

    # タイトル
    pdf.set_font("gothic", "", 16)
    pdf.set_text_color(*C_DARK)
    pdf.cell(pw, 10, "入社手続きフロー", align="C")
    y += 12
    cx = pdf.w / 2
    pdf.set_draw_color(*C_GREEN)
    pdf.set_line_width(0.5)
    pdf.line(cx - 40, y, cx + 40, y)
    y += 3

    pdf.set_font("gothic", "", 8)
    pdf.set_text_color(*C_GRAY)
    pdf.set_xy(lm, y)
    pdf.cell(pw, 5, "合同会社あゆみ ／ 訪問看護ステーション いっぽ", align="C")
    y += 9

    # ── カラム定義 ──
    col_left = lm + 4          # 正社員カラム
    col_right = pdf.w / 2 + 4  # パートカラム
    col_w = pw / 2 - 8         # カラム幅

    # カラムヘッダー
    draw_phase_box(pdf, col_left, y, col_w, 8, "正社員", C_GREEN)
    draw_phase_box(pdf, col_right, y, col_w, 8, "パート", C_BLUE)
    y += 12

    # ── PHASE 1: 採用決定 ──
    draw_phase_box(pdf, lm, y, pw, 7, "STEP 1  採用決定", C_ORANGE, C_WHITE)
    y += 10

    draw_doc_box(pdf, col_left, y, col_w, 20, [
        "● 内定通知書を発送",
        "● 入社承諾書を回収（期限付き）",
        "● HRメールで連絡",
    ], C_GREEN_LIGHT, C_GREEN)

    draw_doc_box(pdf, col_right, y, col_w, 20, [
        "● 電話/メールで採用連絡",
        "★ 内定通知書・承諾書は不要",
        "● HRメールで連絡",
    ], C_BLUE_LIGHT, C_BLUE)
    y += 23

    draw_arrow(pdf, pdf.w / 2, y, y + 8)
    y += 10

    # ── PHASE 2: 入社前準備 ──
    draw_phase_box(pdf, lm, y, pw, 7, "STEP 2  入社前準備（会社側）", C_ORANGE, C_WHITE)
    y += 10

    draw_doc_box(pdf, col_left, y, col_w, 36, [
        "□ 雇用契約書（正社員用）",
        "□ 秘密保持契約書",
        "□ 身元保証書",
        "□ 給与振込先届出書",
        "□ 個人番号届出書",
        "□ 扶養控除等(異動)申告書",
        "★ 立替金がある場合→返済同意書",
        "● かめい社労士へ入社連絡",
    ], C_GREEN_LIGHT, C_GREEN)

    draw_doc_box(pdf, col_right, y, col_w, 36, [
        "□ 雇用契約書（パート用）",
        "□ 秘密保持契約書",
        "□ 身元保証書",
        "□ 給与振込先届出書",
        "□ 個人番号届出書",
        "□ 扶養控除等(異動)申告書",
        "",
        "● かめい社労士へ入社連絡",
    ], C_BLUE_LIGHT, C_BLUE)
    y += 39

    draw_arrow(pdf, pdf.w / 2, y, y + 8)
    y += 10

    # ── PHASE 3: 本人から回収 ──
    draw_phase_box(pdf, lm, y, pw, 7, "STEP 3  入社日：書類署名・回収", C_ORANGE, C_WHITE)
    y += 10

    draw_doc_box(pdf, col_left, y, col_w, 44, [
        "【署名してもらう書類】",
        "□ 雇用契約書（双方署名）",
        "□ 秘密保持契約書",
        "□ 身元保証書（保証人署名済み）",
        "【回収する書類】",
        "□ 給与振込先届出書 + 通帳コピー",
        "□ 個人番号届出書 + 本人確認書類",
        "□ 扶養控除等(異動)申告書",
        "□ 看護師免許証の写し",
        "□ 年金手帳/基礎年金番号通知書",
    ], C_GREEN_LIGHT, C_GREEN)

    draw_doc_box(pdf, col_right, y, col_w, 44, [
        "【署名してもらう書類】",
        "□ 雇用契約書（双方署名）",
        "□ 秘密保持契約書",
        "□ 身元保証書（保証人署名済み）",
        "【回収する書類】",
        "□ 給与振込先届出書 + 通帳コピー",
        "□ 個人番号届出書 + 本人確認書類",
        "□ 扶養控除等(異動)申告書",
        "□ 看護師免許証の写し",
        "★ 住民票・年金手帳は不要",
    ], C_BLUE_LIGHT, C_BLUE)
    y += 47

    draw_arrow(pdf, pdf.w / 2, y, y + 8)
    y += 10

    # ── PHASE 4: 入社後手続き ──
    draw_phase_box(pdf, lm, y, pw, 7, "STEP 4  入社後：社保・保険手続き（社労士）", C_ORANGE, C_WHITE)
    y += 10

    draw_doc_box(pdf, col_left, y, col_w, 28, [
        "● 健康保険・厚生年金 加入",
        "● 雇用保険 加入",
        "● 労災保険（会社単位で加入済み）",
        "● 住民税 特別徴収切替",
        "● 36協定の届出確認",
        "★ 社労士が手続き代行",
    ], C_GREEN_LIGHT, C_GREEN)

    draw_doc_box(pdf, col_right, y, col_w, 28, [
        "★ 社会保険: 非適用",
        "● 雇用保険: 週20h以上→加入",
        "● 労災保険（会社単位で加入済み）",
        "● 住民税 普通徴収のまま",
        "",
        "★ 社労士が手続き代行",
    ], C_BLUE_LIGHT, C_BLUE)


def create_flow_page2(pdf):
    """ページ2: タイムラインと連絡先"""
    lm = 15
    pdf.add_page()
    pdf.set_margins(lm, 15, 15)
    pw = pdf.w - 30

    y = 12

    # タイトル
    pdf.set_font("gothic", "", 14)
    pdf.set_text_color(*C_DARK)
    pdf.set_xy(lm, y)
    pdf.cell(pw, 10, "入社手続きタイムライン", align="C")
    y += 12
    cx = pdf.w / 2
    pdf.set_draw_color(*C_GREEN)
    pdf.set_line_width(0.5)
    pdf.line(cx - 45, y, cx + 45, y)
    y += 8

    # ── タイムライン表 ──
    col_when = 35
    col_who = 25
    col_what = pw - col_when - col_who
    rh = 8

    # ヘッダー
    pdf.set_fill_color(*C_GREEN)
    pdf.set_font("gothic", "", 9)
    pdf.set_text_color(*C_WHITE)
    pdf.set_xy(lm, y)
    pdf.cell(col_when, rh, " 時期", border=1, fill=True)
    pdf.cell(col_who, rh, " 担当", border=1, fill=True)
    pdf.cell(col_what, rh, " 作業内容", border=1, fill=True)
    pdf.ln()
    y += rh

    timeline = [
        ("採用決定日", "会社", "内定通知書発送（正社員のみ）/ 採用連絡（パート）"),
        ("〜入社2週間前", "本人", "入社承諾書を返送（正社員のみ）"),
        ("入社1週間前", "会社", "書類一式を準備・本人に事前送付"),
        ("入社1週間前", "会社", "かめい社労士へ入社予定を連絡"),
        ("入社1週間前", "本人", "身元保証書の保証人署名を取得"),
        ("入社日", "会社+本人", "雇用契約書・秘密保持契約書に署名"),
        ("入社日", "本人", "届出書類（振込先・マイナンバー等）提出"),
        ("入社日", "本人", "看護師免許証・年金手帳の写し提出"),
        ("入社後5日以内", "社労士", "社会保険・雇用保険の加入手続き"),
        ("入社後〜月末", "社労士", "住民税 特別徴収切替（正社員のみ）"),
        ("入社翌月25日", "会社", "初回給与支払い（末締め翌月25日払い）"),
    ]

    for i, (when, who, what) in enumerate(timeline):
        f = (i % 2 == 0)
        pdf.set_fill_color(*(C_GRAY_LIGHT if f else C_WHITE))
        pdf.set_font("gothic", "", 8.5)
        pdf.set_text_color(*C_DARK)
        pdf.set_xy(lm, y)
        pdf.cell(col_when, rh, " " + when, border=1, fill=True)

        # 担当者の色分け
        if "社労士" in who:
            pdf.set_text_color(*C_ORANGE)
        elif "本人" in who:
            pdf.set_text_color(*C_BLUE)
        else:
            pdf.set_text_color(*C_GREEN)
        pdf.cell(col_who, rh, " " + who, border=1, fill=True)

        pdf.set_text_color(*C_DARK)
        pdf.set_font("gothic", "", 8)
        pdf.cell(col_what, rh, " " + what, border=1, fill=True)
        pdf.ln()
        y += rh

    y += 10

    # ── 書類一覧サマリー ──
    pdf.set_font("gothic", "", 12)
    pdf.set_text_color(*C_DARK)
    pdf.set_xy(lm, y)
    pdf.cell(pw, 8, "書類チェックリスト")
    y += 10

    doc_cols = [("書類名", 55), ("正社員", 18), ("パート", 18), ("備考", pw - 91)]
    pdf.set_fill_color(*C_GREEN)
    pdf.set_font("gothic", "", 8.5)
    pdf.set_text_color(*C_WHITE)
    pdf.set_xy(lm, y)
    for label, w in doc_cols:
        pdf.cell(w, 7, " " + label, border=1, fill=True)
    pdf.ln()
    y += 7

    docs = [
        ("内定通知書", "○", "—", "会社が作成・発送"),
        ("入社承諾書", "○", "—", "本人が署名して返送"),
        ("雇用契約書（兼労働条件通知書）", "○", "○", "双方署名・各1部保管"),
        ("秘密保持契約書", "○", "○", "誓約書形式"),
        ("身元保証書", "○", "○", "保証人の署名・捺印が必要"),
        ("給与振込先届出書", "○", "○", "通帳/カードのコピー添付"),
        ("個人番号届出書", "○", "○", "本人確認書類のコピー添付"),
        ("扶養控除等(異動)申告書", "○", "○", "国税庁の標準様式を使用"),
        ("看護師免許証の写し", "○", "○", "コピーを回収"),
        ("住民票記載事項証明書", "○", "—", ""),
        ("年金手帳/基礎年金番号通知書", "○", "—", "コピーを回収"),
        ("立替金返済同意書", "※", "—", "会社が費用立替した場合のみ"),
    ]

    for i, (name, ft, pt, note) in enumerate(docs):
        f = (i % 2 == 0)
        pdf.set_fill_color(*(C_GRAY_LIGHT if f else C_WHITE))
        pdf.set_font("gothic", "", 8)
        pdf.set_text_color(*C_DARK)
        pdf.set_xy(lm, y)
        pdf.cell(doc_cols[0][1], 7, " " + name, border=1, fill=True)

        # ○ は緑、— はグレー
        for val, w_idx in [(ft, 1), (pt, 2)]:
            if val == "○":
                pdf.set_text_color(*C_GREEN)
            elif val == "※":
                pdf.set_text_color(*C_ORANGE)
            else:
                pdf.set_text_color(180, 180, 180)
            pdf.cell(doc_cols[w_idx][1], 7, val, border=1, fill=True, align="C")

        pdf.set_text_color(*C_GRAY)
        pdf.set_font("gothic", "", 7.5)
        pdf.cell(doc_cols[3][1], 7, " " + note, border=1, fill=True)
        pdf.ln()
        y += 7
        pdf.set_text_color(*C_DARK)

    y += 10

    # ── 連絡先・注意事項 ──
    pdf.set_font("gothic", "", 10)
    pdf.set_text_color(*C_DARK)
    pdf.set_xy(lm, y)
    pdf.cell(pw, 7, "連絡先・担当")
    y += 8

    pdf.set_font("gothic", "", 8.5)
    contacts = [
        ("採用連絡（HRメール）", "ayumi.hr1201@gmail.com"),
        ("社労士（社保手続き）", "かめい社労士事務所（浦安市入船4-9-4）"),
        ("代表社員", "広辺 雅乃 / TEL: 090-1389-6888"),
    ]
    for label, val in contacts:
        pdf.set_xy(lm, y)
        pdf.set_text_color(*C_GREEN)
        pdf.set_font("gothic", "", 8)
        pdf.cell(45, 6, "  " + label)
        pdf.set_text_color(*C_DARK)
        pdf.set_font("gothic", "", 8.5)
        pdf.cell(pw - 45, 6, val)
        y += 6.5

    y += 6
    pdf.set_xy(lm, y)
    pdf.set_font("gothic", "", 7.5)
    pdf.set_text_color(*C_GRAY)
    pdf.cell(pw, 5, "※ 劉娜さんはLINEで連絡。その他の新入社員はHRメール（ayumi.hr1201@gmail.com）を使用。")


def create_pdf():
    pdf = PDF()
    create_flow_page1(pdf)
    create_flow_page2(pdf)

    path = os.path.join(OUTPUT_DIR, "入社手続きフロー図.pdf")
    pdf.output(path)
    print(f"PDF created: {path}")
    return path


if __name__ == "__main__":
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    create_pdf()
