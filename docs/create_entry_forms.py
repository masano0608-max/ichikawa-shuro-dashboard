#!/usr/bin/env python3
"""入社時提出書類（給与振込先届出書・マイナンバー届出書）PDF生成"""

import os
from fpdf import FPDF

FONT_PATH = "/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc"
OUTPUT_DIR = os.path.expanduser("~/Desktop/合同会社あゆみ/03_雇用・労務")


class PDF(FPDF):
    def __init__(self):
        super().__init__()
        self.add_font("gothic", "", FONT_PATH)
        self.set_auto_page_break(auto=False)


def create_furikomi():
    """給与振込先届出書"""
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
    pdf.cell(pw, 12, "給与振込先届出書", align="C")
    y += 14
    pdf.set_y(y)
    cx = pdf.w / 2
    pdf.set_draw_color(58, 157, 110)
    pdf.set_line_width(0.5)
    pdf.line(cx - 45, y, cx + 45, y)
    y += 12
    pdf.set_y(y)

    # 本文
    pdf.set_font("gothic", "", 10)
    pdf.multi_cell(pw, 7,
        "給与の振込先として、下記の口座を届け出ます。"
    )
    y = pdf.get_y() + 10
    pdf.set_y(y)

    # テーブル
    lw = 40
    vw = pw - lw
    rh = 12

    def row(label, value="", fill=False):
        pdf.set_font("gothic", "", 9.5)
        pdf.set_text_color(40, 40, 40)
        pdf.set_fill_color(245, 250, 247) if fill else pdf.set_fill_color(255, 255, 255)
        pdf.cell(lw, rh, " " + label, border=1, fill=True)
        pdf.set_font("gothic", "", 10)
        pdf.cell(vw, rh, " " + value, border=1, fill=True)
        pdf.ln()

    row("金融機関名", "　　　　　　　　　　　　銀行 / 信用金庫 / 信用組合", True)
    row("支店名", "　　　　　　　　　　　　支店", False)
    row("預金種別", "□ 普通　　□ 当座", True)
    row("口座番号", "", False)
    row("口座名義（カナ）", "", True)
    row("口座名義（漢字）", "", False)

    y = pdf.get_y() + 8
    pdf.set_y(y)
    pdf.set_font("gothic", "", 9)
    pdf.cell(pw, 6, "※口座名義はご本人名義に限ります。")
    pdf.ln()
    pdf.cell(pw, 6, "※通帳またはキャッシュカードのコピーを添付してください。")

    y = pdf.get_y() + 25
    pdf.set_y(y)

    # 日付
    pdf.set_font("gothic", "", 11)
    pdf.cell(pw, 8, "届出日:　　令和　　年　　月　　日")

    y += 18
    pdf.set_y(y)

    # 署名欄
    pdf.set_draw_color(180, 180, 180)
    pdf.set_line_width(0.3)
    sig_start = lm + 30
    sig_end = pdf.w - rm

    pdf.cell(pw, 8, "氏名:")
    y = pdf.get_y() + 9
    pdf.set_y(y)
    pdf.line(sig_start, y, sig_end, y)
    y += 14
    pdf.set_y(y)

    pdf.cell(pw, 8, "住所:")
    y = pdf.get_y() + 9
    pdf.set_y(y)
    pdf.line(sig_start, y, sig_end, y)
    y += 14
    pdf.set_y(y)

    pdf.cell(pw, 8, "電話番号:")
    y = pdf.get_y() + 9
    pdf.set_y(y)
    pdf.line(sig_start, y, sig_end, y)

    path = os.path.join(OUTPUT_DIR, "給与振込先届出書.pdf")
    pdf.output(path)
    print(f"PDF created: {path}")
    return path


def create_mynumber():
    """マイナンバー届出書"""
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
    pdf.cell(pw, 12, "個人番号届出書", align="C")
    y += 14
    pdf.set_y(y)
    cx = pdf.w / 2
    pdf.set_draw_color(58, 157, 110)
    pdf.set_line_width(0.5)
    pdf.line(cx - 45, y, cx + 45, y)
    y += 12
    pdf.set_y(y)

    # 本文
    pdf.set_font("gothic", "", 10)
    pdf.multi_cell(pw, 7,
        "税務手続き及び社会保険手続きに必要なため、下記のとおり個人番号（マイナンバー）を届け出ます。"
        "届出にあたり、本届出書に記載した個人番号が上記目的にのみ使用されることを理解しています。"
    )
    y = pdf.get_y() + 10
    pdf.set_y(y)

    # セクション1: 本人情報
    pdf.set_font("gothic", "", 11)
    pdf.cell(pw, 8, "【本人】")
    y = pdf.get_y() + 9
    pdf.set_y(y)

    lw = 40
    vw = pw - lw
    rh = 12

    def row(label, value="", fill=False):
        pdf.set_font("gothic", "", 9.5)
        pdf.set_text_color(40, 40, 40)
        pdf.set_fill_color(245, 250, 247) if fill else pdf.set_fill_color(255, 255, 255)
        pdf.cell(lw, rh, " " + label, border=1, fill=True)
        pdf.set_font("gothic", "", 10)
        pdf.cell(vw, rh, " " + value, border=1, fill=True)
        pdf.ln()

    row("氏名", "", True)
    row("生年月日", "　　　　年　　月　　日", False)
    row("住所", "", True)
    row("個人番号", "　　　　-　　　　-　　　　", False)

    y = pdf.get_y() + 8
    pdf.set_y(y)

    # セクション2: 扶養家族
    pdf.set_font("gothic", "", 11)
    pdf.cell(pw, 8, "【扶養家族】（該当者がいる場合のみ記入）")
    y = pdf.get_y() + 9
    pdf.set_y(y)

    # 扶養家族テーブルヘッダー
    cols = [("続柄", 22), ("氏名", 45), ("生年月日", 35), ("個人番号", 68)]
    pdf.set_font("gothic", "", 9)
    pdf.set_fill_color(245, 250, 247)
    for label, w in cols:
        pdf.cell(w, 9, " " + label, border=1, fill=True)
    pdf.ln()

    # 扶養家族5行分
    pdf.set_fill_color(255, 255, 255)
    for i in range(5):
        f = (i % 2 == 0)
        pdf.set_fill_color(250, 252, 251) if f else pdf.set_fill_color(255, 255, 255)
        for _, w in cols:
            pdf.cell(w, 10, "", border=1, fill=True)
        pdf.ln()

    y = pdf.get_y() + 6
    pdf.set_y(y)
    pdf.set_font("gothic", "", 9)
    pdf.cell(pw, 6, "※本人確認書類（マイナンバーカード、または通知カード+身分証明書）のコピーを添付してください。")
    pdf.ln()
    pdf.cell(pw, 6, "※届出いただいた個人番号は、法令に基づく税務・社会保険手続きにのみ使用し、厳重に管理いたします。")

    y = pdf.get_y() + 18
    pdf.set_y(y)

    # 日付
    pdf.set_font("gothic", "", 11)
    pdf.cell(pw, 8, "届出日:　　令和　　年　　月　　日")

    y += 18
    pdf.set_y(y)

    # 署名欄
    pdf.set_draw_color(180, 180, 180)
    pdf.set_line_width(0.3)
    sig_start = lm + 30
    sig_end = pdf.w - rm

    pdf.cell(pw, 8, "氏名:")
    y = pdf.get_y() + 9
    pdf.set_y(y)
    pdf.line(sig_start, y, sig_end, y)

    path = os.path.join(OUTPUT_DIR, "個人番号届出書.pdf")
    pdf.output(path)
    print(f"PDF created: {path}")
    return path


if __name__ == "__main__":
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    create_furikomi()
    create_mynumber()
