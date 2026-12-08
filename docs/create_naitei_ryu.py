#!/usr/bin/env python3
"""劉娜さん（管理者）内定通知書 + 入社承諾書 PDF生成（別ファイル）"""

import os
from fpdf import FPDF

FONT_PATH = "/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc"
OUTPUT_DIR = os.path.expanduser("~/Desktop/合同会社あゆみ/03_雇用・労務")


class PDF(FPDF):
    def __init__(self):
        super().__init__()
        self.add_font("gothic", "", FONT_PATH)
        self.set_auto_page_break(auto=False)


def create_naitei():
    """内定通知書"""
    pdf = PDF()
    lm, rm = 20, 20
    pdf.add_page()
    pdf.set_margins(lm, 15, rm)
    pw = pdf.w - lm - rm

    y = 15
    pdf.set_y(y)

    # 日付
    pdf.set_font("gothic", "", 10)
    pdf.set_text_color(40, 40, 40)
    pdf.cell(pw, 6, "令和8年10月19日", align="R")
    y += 9
    pdf.set_y(y)

    # 宛名
    pdf.set_font("gothic", "", 13)
    pdf.cell(pw, 8, "劉　娜　様")
    y += 11
    pdf.set_y(y)

    # 差出人
    pdf.set_font("gothic", "", 9)
    for line in ["合同会社あゆみ", "千葉県浦安市入船4丁目40番5号", "代表社員　広辺 雅乃"]:
        pdf.cell(pw, 5, line, align="R")
        y += 5
        pdf.set_y(y)
    y += 5
    pdf.set_y(y)

    # タイトル
    pdf.set_font("gothic", "", 16)
    pdf.cell(pw, 10, "内 定 通 知 書", align="C")
    y += 12
    pdf.set_y(y)
    cx = pdf.w / 2
    pdf.set_draw_color(58, 157, 110)
    pdf.set_line_width(0.5)
    pdf.line(cx - 38, y, cx + 38, y)
    y += 7
    pdf.set_y(y)

    # 本文
    pdf.set_font("gothic", "", 9.5)
    pdf.multi_cell(pw, 5,
        "拝啓　時下ますますご清祥のこととお慶び申し上げます。"
        "この度は、弊社の採用選考にご応募いただき、誠にありがとうございました。"
        "慎重に選考を重ねました結果、貴殿を採用内定とすることに決定いたしましたので、"
        "ここに通知いたします。つきましては、下記の労働条件をご確認のうえ、"
        "入社承諾書を令和8年11月15日までにご提出くださいますようお願い申し上げます。"
    )
    y = pdf.get_y() + 1
    pdf.set_y(y)
    pdf.cell(pw, 5, "敬具", align="R")
    y += 7
    pdf.set_y(y)

    # 記
    pdf.set_font("gothic", "", 12)
    pdf.cell(pw, 6, "記", align="C")
    y += 8
    pdf.set_y(y)

    # テーブル
    lw = 36
    vw = pw - lw
    rh = 6.5
    srh = 5.5

    def row(label, value, fill=False):
        pdf.set_font("gothic", "", 8.5)
        pdf.set_text_color(40, 40, 40)
        pdf.set_fill_color(245, 250, 247) if fill else pdf.set_fill_color(255, 255, 255)
        pdf.cell(lw, rh, " " + label, border=1, fill=True)
        pdf.cell(vw, rh, " " + value, border=1, fill=True)
        pdf.ln()

    row("入社予定日", "令和8年12月1日（2026年12月1日）", True)
    row("雇用形態", "正社員（期間の定めなし）", False)
    row("職位", "管理者（訪問看護ステーション いっぽ）", True)
    row("就業場所", "千葉県市川市東菅野3-18-10 サンクレストマンション201", False)
    row("就業時間", "月〜金 9:00〜18:00（休憩 12:00〜13:00 / 実働8時間）", True)
    row("休日", "土曜、日曜、祝日、年末年始", False)

    # 月額給与
    pdf.set_fill_color(245, 250, 247)
    pdf.set_font("gothic", "", 8.5)
    pdf.cell(lw, rh, " 月額給与", border=1, fill=True)
    pdf.cell(vw, rh, " 450,000円（以下内訳）", border=1, fill=True)
    pdf.ln()

    items = [
        ("基本給", "250,000円"),
        ("管理者手当", "80,000円（オンコール待機手当含む）"),
        ("資格手当", "20,000円"),
        ("住宅手当", "10,000円"),
        ("職務手当", "90,000円（固定残業代 30時間分 / 超過分は別途支給）"),
    ]
    for i, (lab, val) in enumerate(items):
        pdf.set_fill_color(250, 252, 251) if (i % 2 == 0) else pdf.set_fill_color(255, 255, 255)
        pdf.set_font("gothic", "", 8)
        bdr = "LR" if i < len(items) - 1 else "LRB"
        pdf.cell(lw, srh, "", border=bdr, fill=True)
        pdf.cell(vw, srh, "   " + lab + " : " + val, border=bdr, fill=True)
        pdf.ln()

    row("出動手当", "オンコール出動時に別途支給", False)
    row("通勤手当", "実費支給（上限 月20,000円）", True)
    row("賞与", "2年目以降 基本給 x 2ヶ月/年（業績による）", False)
    row("社会保険", "健康保険・厚生年金・雇用保険・労災保険 適用", True)
    row("締日・支払日", "毎月末日締め / 翌月25日払い", False)

    y = pdf.get_y() + 4
    pdf.set_y(y)

    # 内定取消事由
    pdf.set_font("gothic", "", 8.5)
    pdf.cell(pw, 5, "【内定取消事由】")
    pdf.ln()
    pdf.set_font("gothic", "", 8)
    for i, c in enumerate([
        "入社日までに就業に必要な健康状態を維持できない場合",
        "履歴書等の提出書類に虚偽の記載があった場合",
        "その他、入社後の業務遂行が困難と認められる事由が生じた場合",
    ], 1):
        pdf.cell(pw, 4.5, f"  {i}. {c}")
        pdf.ln()

    y = pdf.get_y() + 3
    pdf.set_y(y)

    # 提出書類
    pdf.set_font("gothic", "", 8.5)
    pdf.cell(pw, 5, "【入社時提出書類】")
    pdf.ln()
    pdf.set_font("gothic", "", 8)
    for i, d in enumerate([
        "入社承諾書（別紙）",
        "看護師免許証の写し",
        "住民票記載事項証明書",
        "給与振込先届出書",
        "マイナンバー届出書",
        "年金手帳または基礎年金番号通知書の写し",
    ], 1):
        pdf.cell(pw, 4.5, f"  {i}. {d}")
        pdf.ln()

    y = pdf.get_y() + 3
    pdf.set_y(y)

    # 連絡先
    pdf.set_font("gothic", "", 8.5)
    pdf.cell(pw, 5, "【お問い合わせ】合同会社あゆみ 代表社員 広辺雅乃 / TEL: 090-1389-6888 / Email: ayumi.hr1201@gmail.com")
    pdf.ln()

    y = pdf.get_y() + 5
    pdf.set_y(y)

    # 以上
    pdf.set_font("gothic", "", 10)
    pdf.cell(pw, 5, "以上", align="R")

    path = os.path.join(OUTPUT_DIR, "内定通知書_劉娜様.pdf")
    pdf.output(path)
    print(f"PDF created: {path}")
    return path


def create_shodaku():
    """入社承諾書"""
    pdf = PDF()
    lm, rm = 20, 20
    pdf.add_page()
    pdf.set_margins(lm, 25, rm)
    pw = pdf.w - lm - rm

    y = 25
    pdf.set_y(y)

    # 日付欄
    pdf.set_font("gothic", "", 11)
    pdf.set_text_color(40, 40, 40)
    pdf.cell(pw, 8, "令和　　年　　月　　日", align="R")
    y += 16
    pdf.set_y(y)

    # 宛先
    pdf.cell(pw, 8, "合同会社あゆみ")
    y += 8
    pdf.set_y(y)
    pdf.cell(pw, 8, "代表社員　広辺 雅乃　殿")
    y += 20
    pdf.set_y(y)

    # タイトル
    pdf.set_font("gothic", "", 18)
    pdf.cell(pw, 12, "入 社 承 諾 書", align="C")
    y += 14
    pdf.set_y(y)
    cx = pdf.w / 2
    pdf.set_draw_color(58, 157, 110)
    pdf.set_line_width(0.5)
    pdf.line(cx - 38, y, cx + 38, y)
    y += 16
    pdf.set_y(y)

    # 本文
    pdf.set_font("gothic", "", 11)
    pdf.multi_cell(pw, 8,
        "私は、貴社より令和8年10月19日付で採用内定の通知を受けましたので、"
        "令和8年12月1日に入社することを承諾いたします。"
    )
    y = pdf.get_y() + 4
    pdf.set_y(y)
    pdf.multi_cell(pw, 8,
        "入社に際しましては、貴社の就業規則その他の諸規則を遵守し、"
        "誠実に職務を遂行することを誓約いたします。"
    )
    y = pdf.get_y() + 30
    pdf.set_y(y)

    # 署名欄
    pdf.set_draw_color(180, 180, 180)
    pdf.set_line_width(0.3)
    sig_start = lm + 30
    sig_end = pdf.w - rm

    for label in ["住所", "氏名", "電話番号"]:
        pdf.set_font("gothic", "", 11)
        pdf.cell(pw, 8, label + ":")
        y = pdf.get_y() + 9
        pdf.set_y(y)
        pdf.line(sig_start, y, sig_end, y)
        y += 12
        pdf.set_y(y)

    pdf.set_font("gothic", "", 11)
    pdf.cell(pw, 8, "生年月日:　　　　年　　月　　日")

    path = os.path.join(OUTPUT_DIR, "入社承諾書_劉娜様.pdf")
    pdf.output(path)
    print(f"PDF created: {path}")
    return path


if __name__ == "__main__":
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    create_naitei()
    create_shodaku()
