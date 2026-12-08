#!/usr/bin/env python3
"""劉娜さん 立替金返済に関する同意書 PDF生成"""

import os
from fpdf import FPDF

FONT_PATH = "/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc"
OUTPUT_DIR = os.path.expanduser("~/Desktop/合同会社あゆみ/03_雇用・労務")


class PDF(FPDF):
    def __init__(self):
        super().__init__()
        self.add_font("gothic", "", FONT_PATH)
        self.set_auto_page_break(auto=False)


def create_pdf():
    pdf = PDF()
    lm, rm = 20, 20
    pdf.add_page()
    pdf.set_margins(lm, 20, rm)
    pw = pdf.w - lm - rm

    y = 25
    pdf.set_y(y)

    # 宛先
    pdf.set_font("gothic", "", 11)
    pdf.set_text_color(40, 40, 40)
    pdf.cell(pw, 8, "合同会社あゆみ")
    y += 8
    pdf.set_y(y)
    pdf.cell(pw, 8, "代表社員　広辺 雅乃　殿")
    y += 16
    pdf.set_y(y)

    # タイトル
    pdf.set_font("gothic", "", 18)
    pdf.cell(pw, 12, "立替金返済に関する同意書", align="C")
    y += 14
    pdf.set_y(y)
    cx = pdf.w / 2
    pdf.set_draw_color(58, 157, 110)
    pdf.set_line_width(0.5)
    pdf.line(cx - 50, y, cx + 50, y)
    y += 14
    pdf.set_y(y)

    # 本文
    pdf.set_font("gothic", "", 10.5)
    pdf.multi_cell(pw, 7,
        "私は、入社に伴う費用について貴社より立替払いを受けたことを確認し、"
        "下記のとおり給与からの控除により返済することに同意いたします。"
    )
    y = pdf.get_y() + 10
    pdf.set_y(y)

    # 記
    pdf.set_font("gothic", "", 12)
    pdf.cell(pw, 7, "記", align="C")
    y += 12
    pdf.set_y(y)

    # テーブル
    lw = 45
    vw = pw - lw
    rh = 10

    def row(label, value, fill=False):
        pdf.set_font("gothic", "", 9.5)
        pdf.set_text_color(40, 40, 40)
        pdf.set_fill_color(245, 250, 247) if fill else pdf.set_fill_color(255, 255, 255)
        pdf.cell(lw, rh, " " + label, border=1, fill=True)
        pdf.set_font("gothic", "", 10)
        pdf.cell(vw, rh, " " + value, border=1, fill=True)
        pdf.ln()

    row("立替金総額", "373,000円", True)
    row("立替内容", "入社に伴う諸費用", False)

    y = pdf.get_y() + 6
    pdf.set_y(y)

    # 返済スケジュール
    pdf.set_font("gothic", "", 10.5)
    pdf.cell(pw, 8, "【返済スケジュール】")
    y = pdf.get_y() + 9
    pdf.set_y(y)

    cols = [("回", 15), ("対象月", 35), ("控除日", 40), ("控除額", 40), ("残額", 40)]
    pdf.set_font("gothic", "", 9)
    pdf.set_fill_color(245, 250, 247)
    for label, w in cols:
        pdf.cell(w, 9, label, border=1, fill=True, align="C")
    pdf.ln()

    data = [
        ("1", "12月分", "2027年1月25日", "200,000円", "173,000円"),
        ("2", "1月分", "2027年2月25日", "173,000円", "0円"),
    ]
    for i, (num, month, date, amount, remaining) in enumerate(data):
        f = (i % 2 == 0)
        pdf.set_fill_color(250, 252, 251) if f else pdf.set_fill_color(255, 255, 255)
        pdf.set_font("gothic", "", 9)
        vals = [num, month, date, amount, remaining]
        for j, (_, w) in enumerate(cols):
            pdf.cell(w, 9, vals[j], border=1, fill=True, align="C")
        pdf.ln()

    y = pdf.get_y() + 8
    pdf.set_y(y)

    # 備考
    pdf.set_font("gothic", "", 10.5)
    pdf.cell(pw, 8, "【備考】")
    y = pdf.get_y() + 9
    pdf.set_y(y)

    pdf.set_font("gothic", "", 9.5)
    notes = [
        "本立替金は、会社が一時的に費用を負担し、給与支払い時に控除する形で返済するものです。",
        "控除は労働基準法第24条に基づく労使協定および本同意書により行います。",
        "万一、返済完了前に退職する場合は、残額を一括で返済するものとします。",
    ]
    for i, note in enumerate(notes, 1):
        pdf.cell(pw, 6, f"  {i}. {note}")
        pdf.ln()

    y = pdf.get_y() + 6
    pdf.set_y(y)
    pdf.cell(pw, 6, "以上の内容に同意し、給与からの控除を承諾いたします。")

    y = pdf.get_y() + 18
    pdf.set_y(y)

    # 日付
    pdf.set_font("gothic", "", 11)
    pdf.cell(pw, 8, "同意日:　　令和　　年　　月　　日")

    y += 18
    pdf.set_y(y)

    # 署名欄
    pdf.set_draw_color(180, 180, 180)
    pdf.set_line_width(0.3)
    sig_start = lm + 30
    sig_end = pdf.w - rm

    pdf.cell(pw, 8, "住所:")
    y = pdf.get_y() + 9
    pdf.set_y(y)
    pdf.line(sig_start, y, sig_end, y)
    y += 14
    pdf.set_y(y)

    pdf.cell(pw, 8, "氏名:")
    y = pdf.get_y() + 9
    pdf.set_y(y)
    pdf.line(sig_start, y, sig_end, y)

    path = os.path.join(OUTPUT_DIR, "立替金返済同意書_劉娜様.pdf")
    pdf.output(path)
    print(f"PDF created: {path}")
    return path


if __name__ == "__main__":
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    create_pdf()
