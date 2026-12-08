#!/usr/bin/env python3
"""嶋田さん向け 給与体系・勤怠ツール・計算フロー PDF生成"""

import os
from fpdf import FPDF

FONT_PATH = "/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc"
FONT_BOLD_PATH = "/System/Library/Fonts/ヒラギノ角ゴシック W6.ttc"
OUTPUT_DIR = os.path.expanduser("~/Desktop/合同会社あゆみ/03_雇用・労務")
OUTPUT_FILE = os.path.join(OUTPUT_DIR, "給与体系・勤怠管理ガイド_嶋田さん用.pdf")


class PDF(FPDF):
    def __init__(self):
        super().__init__()
        self.add_font("gothic", "", FONT_PATH)
        self.add_font("gothic_b", "", FONT_BOLD_PATH)
        self.set_auto_page_break(auto=True, margin=20)

    def header(self):
        if self.page_no() > 1:
            self.set_font("gothic", "", 8)
            self.set_text_color(120, 120, 120)
            self.cell(0, 6, "訪問看護ステーション いっぽ — 給与体系・勤怠管理ガイド", align="R")
            self.ln(8)

    def footer(self):
        self.set_y(-15)
        self.set_font("gothic", "", 8)
        self.set_text_color(150, 150, 150)
        self.cell(0, 10, f"- {self.page_no()} -", align="C")

    def section_title(self, title):
        self.set_font("gothic_b", "", 14)
        self.set_text_color(58, 157, 110)
        self.cell(0, 10, title)
        self.ln(8)
        # 下線
        self.set_draw_color(58, 157, 110)
        self.set_line_width(0.5)
        self.line(self.l_margin, self.get_y(), self.w - self.r_margin, self.get_y())
        self.ln(6)

    def sub_title(self, title):
        self.set_font("gothic_b", "", 11)
        self.set_text_color(50, 50, 50)
        self.cell(0, 8, title)
        self.ln(7)

    def body_text(self, text, indent=0):
        self.set_font("gothic", "", 10)
        self.set_text_color(40, 40, 40)
        x = self.l_margin + indent
        self.set_x(x)
        self.multi_cell(self.w - self.l_margin - self.r_margin - indent, 6, text)
        self.ln(2)

    def bullet(self, text, indent=4):
        self.set_font("gothic", "", 10)
        self.set_text_color(40, 40, 40)
        x = self.l_margin + indent
        self.set_x(x)
        self.cell(4, 6, "・")
        self.multi_cell(self.w - self.l_margin - self.r_margin - indent - 4, 6, text)
        self.ln(1)

    def table_header(self, cols, widths):
        self.set_font("gothic_b", "", 9)
        self.set_fill_color(58, 157, 110)
        self.set_text_color(255, 255, 255)
        for i, col in enumerate(cols):
            self.cell(widths[i], 8, col, border=1, fill=True, align="C")
        self.ln()

    def table_row(self, cols, widths, fill=False, aligns=None):
        self.set_font("gothic", "", 9)
        self.set_text_color(40, 40, 40)
        if fill:
            self.set_fill_color(240, 248, 243)
        else:
            self.set_fill_color(255, 255, 255)
        if aligns is None:
            aligns = ["L"] * len(cols)
        for i, col in enumerate(cols):
            self.cell(widths[i], 7, col, border=1, fill=True, align=aligns[i])
        self.ln()

    def note_box(self, text):
        self.set_fill_color(255, 248, 230)
        self.set_draw_color(200, 180, 100)
        x = self.l_margin
        y = self.get_y()
        w = self.w - self.l_margin - self.r_margin
        self.set_font("gothic", "", 9)
        self.set_text_color(100, 80, 20)
        self.set_x(x)
        self.multi_cell(w, 5.5, text, border=1, fill=True)
        self.ln(3)


def create_pdf():
    pdf = PDF()

    # ===== 表紙 =====
    pdf.add_page()
    pdf.ln(50)
    pdf.set_font("gothic_b", "", 24)
    pdf.set_text_color(58, 157, 110)
    pdf.cell(0, 15, "給与体系・勤怠管理ガイド", align="C")
    pdf.ln(18)
    pdf.set_font("gothic", "", 14)
    pdf.set_text_color(80, 80, 80)
    pdf.cell(0, 10, "訪問看護ステーション いっぽ（合同会社あゆみ）", align="C")
    pdf.ln(30)
    pdf.set_font("gothic", "", 11)
    pdf.set_text_color(100, 100, 100)
    pdf.cell(0, 8, "作成日: 2026年9月29日", align="C")
    pdf.ln(8)
    pdf.cell(0, 8, "担当: 嶋田さん（給与計算・経理）", align="C")
    pdf.ln(8)
    pdf.cell(0, 8, "開業予定: 2026年12月1日", align="C")

    # ===== 1. 変更の背景と人件費への影響 =====
    pdf.add_page()
    pdf.section_title("1. 変更の背景と人件費への影響")

    pdf.sub_title("従来の想定（訪問単価制・直行直帰）")
    pdf.body_text("パートは直行直帰の単発制で、訪問した件数分だけ支払う想定でした。")
    pdf.body_text("利用者がいなければ訪問がないため、人件費は発生しない計算でした。")
    pdf.body_text("例: 60分訪問3件 → 3,200円 x 3 = 9,600円 / 訪問0件 → 0円")
    pdf.ln(2)

    pdf.sub_title("コンサル指摘により発覚した問題（9/28）")
    pdf.note_box(
        "【問題①】常勤換算2.5人の維持義務\n"
        "訪問看護ステーションの指定基準として、常勤換算2.5人以上を常に満たす必要がある。\n"
        "パートを直行直帰・単発制にすると、利用者が少ない時期に常勤換算が2.5を下回るリスクがある。\n"
        "→ 利用者がいなくても、2.5人分の稼働時間を確保し給与を支払う必要がある。\n\n"
        "【問題②】移動時間は労働時間\n"
        "患者宅間の移動時間は労働時間にあたり、無給にできない（労基法）。\n"
        "訪問単価だけでは移動・書類作成の時間が無給になってしまう。"
    )
    pdf.ln(2)

    pdf.sub_title("変更後（基本時給 + 訪問歩合）")
    pdf.bullet("基本時給: 出勤〜退勤の全時間をカバー（移動・記録・会議も全部）")
    pdf.bullet("訪問歩合: 訪問した時に上乗せ")
    pdf.bullet("利用者が少ない開業初期でも、常勤換算を維持するための基本時給が発生する")
    pdf.ln(2)

    pdf.sub_title("1日のタイムラインと給与発生イメージ（パート・6h勤務・60分訪問3件）")
    timeline = [
        ["09:00", "出勤・朝礼", "基本時給 1,200円/h"],
        ["09:30", "移動", "基本時給 1,200円/h"],
        ["10:00", "訪問①（60分）", "基本時給 + 歩合 2,000円"],
        ["11:00", "移動", "基本時給 1,200円/h"],
        ["11:30", "訪問②（60分）", "基本時給 + 歩合 2,000円"],
        ["12:30", "昼休憩", "無給"],
        ["13:30", "移動", "基本時給 1,200円/h"],
        ["14:00", "訪問③（60分）", "基本時給 + 歩合 2,000円"],
        ["15:00", "帰社・記録作成", "基本時給 1,200円/h"],
    ]
    wt = [25, 55, 90]
    pdf.table_header(["時刻", "業務内容", "給与"], wt)
    for i, r in enumerate(timeline):
        pdf.table_row(r, wt, fill=(i % 2 == 0), aligns=["C", "L", "L"])
    pdf.ln(2)

    pdf.note_box(
        "基本時給: 1,200円 x 6h = 7,200円\n"
        "訪問歩合: 2,000円 x 3件 = 6,000円\n"
        "合計: 13,200円"
    )
    pdf.ln(3)

    pdf.sub_title("人件費の比較（パート1名あたり）")
    wc = [50, 40, 40, 40]
    pdf.table_header(["", "従来の想定", "変更後", "差額"], wc)
    pdf.table_row(["1日（6h・3件）", "9,600円", "13,200円", "+3,600円"], wc, fill=True, aligns=["L", "R", "R", "R"])
    pdf.table_row(["月20日", "192,000円", "264,000円", "+72,000円"], wc, fill=False, aligns=["L", "R", "R", "R"])
    pdf.table_row(["パート2名/月", "384,000円", "528,000円", "+144,000円"], wc, fill=True, aligns=["L", "R", "R", "R"])
    pdf.ln(2)

    pdf.note_box("差額の正体: 訪問以外の時間（移動3h分）x 基本時給1,200円 = 3,600円/日")

    # ===== 2. 給与体系一覧 =====
    pdf.add_page()
    pdf.section_title("2. 給与体系一覧")

    # 管理者
    pdf.sub_title("(1) 管理者（リュウナさん / 正社員）")
    w = [40, 30, 100]
    pdf.table_header(["項目", "金額", "備考"], w)
    rows = [
        ["基本給", "270,000円", ""],
        ["管理者手当", "80,000円", "オンコール待機手当を含む"],
        ["資格手当", "20,000円", "看護師資格"],
        ["住宅手当", "10,000円", ""],
        ["職務手当", "80,000円", "固定残業30時間分"],
        ["合計", "460,000円", "+出動手当（別途）"],
    ]
    for i, r in enumerate(rows):
        a = ["L", "R", "L"]
        pdf.table_row(r, w, fill=(i % 2 == 0), aligns=a)
    pdf.ln(3)

    # 正社員
    pdf.sub_title("(2) 正社員")
    pdf.table_header(["項目", "金額", "備考"], w)
    rows = [
        ["基本給", "250,000円", ""],
        ["資格手当", "10,000円", "看護師資格"],
        ["住宅手当", "10,000円", ""],
        ["職務手当", "20,000円", "固定残業10時間分"],
        ["待機手当", "実績連動", "平日2,000円/回、土日祝5,000円/回"],
        ["合計例", "317,000円", "+待機・出動手当"],
    ]
    for i, r in enumerate(rows):
        pdf.table_row(r, w, fill=(i % 2 == 0), aligns=["L", "R", "L"])
    pdf.ln(3)

    # 契約社員
    pdf.sub_title("(3) 契約社員")
    pdf.table_header(["項目", "金額", "備考"], w)
    rows = [
        ["基本給", "220,000円", ""],
        ["資格手当", "10,000円", "看護師資格"],
        ["住宅手当", "10,000円", ""],
        ["職務手当", "20,000円", "固定残業10時間分"],
        ["待機手当", "実績連動", "正社員と同額"],
        ["合計例", "287,000円", "+待機・出動手当"],
    ]
    for i, r in enumerate(rows):
        pdf.table_row(r, w, fill=(i % 2 == 0), aligns=["L", "R", "L"])
    pdf.ln(3)

    # パート
    pdf.sub_title("(4) パートタイマー（外部看護師）")
    pdf.note_box("【重要】基本時給 + 訪問歩合の二本立て")
    w2 = [50, 35, 85]
    pdf.table_header(["項目", "金額", "備考"], w2)
    rows = [
        ["基本時給", "1,200円/h", "出勤〜退勤の全時間に適用"],
        ["", "", "（移動・書類・事務・会議・研修を含む）"],
        ["訪問歩合（30分）", "1,200円/回", "基本時給に加算"],
        ["訪問歩合（60分）", "2,000円/回", "基本時給に加算"],
        ["通勤手当", "上限20,000円/月", "実費支給"],
        ["訪問交通費", "実費精算", "ガソリン代・駐輪場等"],
    ]
    for i, r in enumerate(rows):
        pdf.table_row(r, w2, fill=(i % 2 == 0), aligns=["L", "R", "L"])
    pdf.ln(2)

    pdf.note_box(
        "【計算例】60分訪問1件の場合\n"
        "  基本時給 1,200円（1時間分）+ 訪問歩合 2,000円 = 3,200円\n"
        "【計算例】6時間勤務・60分訪問3件の場合\n"
        "  基本時給 1,200円 x 6h = 7,200円 + 訪問歩合 2,000円 x 3件 = 6,000円 → 合計 13,200円"
    )
    pdf.ln(2)

    # 滝田
    pdf.sub_title("(5) 滝田さん（パート・マネージャー）")
    pdf.note_box("【重要】基本時給 + 訪問歩合の二本立て（パートより基本時給が高い）")
    pdf.table_header(["項目", "金額", "備考"], w2)
    rows = [
        ["基本時給", "1,500円/h", "出勤〜退勤の全時間に適用"],
        ["", "", "（移動・書類・事務・管理補佐・会議運営を含む）"],
        ["訪問歩合（30分）", "1,200円/回", "パートと同額"],
        ["訪問歩合（60分）", "2,000円/回", "パートと同額"],
        ["通勤手当", "上限20,000円/月", "実費支給"],
        ["訪問交通費", "実費精算", "ガソリン代・駐輪場等"],
    ]
    for i, r in enumerate(rows):
        pdf.table_row(r, w2, fill=(i % 2 == 0), aligns=["L", "R", "L"])
    pdf.ln(2)

    pdf.note_box(
        "【計算例】6時間勤務・60分訪問2件の場合\n"
        "  基本時給 1,500円 x 6h = 9,000円 + 訪問歩合 2,000円 x 2件 = 4,000円 → 合計 13,000円"
    )

    # ===== 3. オンコール手当 =====
    pdf.add_page()
    pdf.section_title("3. オンコール手当（正社員・契約社員・管理者）")

    w3 = [70, 50, 50]
    pdf.table_header(["種別", "時間帯", "単価"], w3)
    rows = [
        ["待機手当（平日）", "18:00〜翌08:59", "2,000円/回"],
        ["待機手当（土日祝）", "09:00〜翌08:59", "5,000円/回"],
        ["出動手当（日中）", "08:00〜18:00", "3,000円/回"],
        ["出動手当（夜間）", "18:00〜22:00/06:00〜08:00", "4,000円/回"],
        ["出動手当（深夜）", "22:00〜06:00", "5,000円/回"],
    ]
    for i, r in enumerate(rows):
        pdf.table_row(r, w3, fill=(i % 2 == 0), aligns=["L", "C", "R"])
    pdf.ln(2)
    pdf.body_text("※管理者はオンコール待機手当が月給に含む（出動手当のみ別途支給）")

    # ===== 4. 共通事項 =====
    pdf.section_title("4. 共通事項")
    pdf.bullet("締切日: 毎月末日")
    pdf.bullet("支払日: 翌月25日")
    pdf.bullet("支払方法: 本人希望の銀行口座に振込")
    pdf.bullet("通勤手当: 実費支給（上限 月20,000円）※全雇用形態共通")
    pdf.bullet("賞与: 2年目から基本給 x 2ヶ月/年")
    pdf.bullet("社会保険: 正社員・契約社員・管理者は適用 / パートは非適用")
    pdf.ln(3)

    # ===== 5. 使用ツール =====
    pdf.section_title("5. 使用ツール")

    w4 = [40, 45, 85]
    pdf.table_header(["ツール", "用途", "備考"], w4)
    rows = [
        ["カイポケ", "訪問記録・レセプト", "月25,000円（税抜）/ 訪問件数・時間の記録"],
        ["MFクラウド勤怠", "打刻（出退勤）", "カイポケ連携で無料（5名以下）"],
        ["freee会計", "会計・給与", "嶋田さんが月末集計→入力"],
    ]
    for i, r in enumerate(rows):
        pdf.table_row(r, w4, fill=(i % 2 == 0), aligns=["L", "L", "L"])
    pdf.ln(3)

    pdf.note_box(
        "【ツール間の流れ】\n"
        "MFクラウド勤怠（打刻）→ 勤務時間を集計\n"
        "カイポケ（訪問記録）→ 訪問件数・種別を集計\n"
        "→ 嶋田さんが基本時給 x 勤務時間 + 訪問歩合 x 件数を計算\n"
        "→ freeeに入力 → 給与振込"
    )
    pdf.ln(3)

    # ===== 6. 直行直帰のルール =====
    pdf.section_title("6. 直行直帰のルール")

    pdf.body_text("開業初期は全員事務所出勤。利用者増加後、段階的に直行直帰を導入予定。")
    pdf.ln(2)

    pdf.sub_title("直行直帰時の打刻ルール（予定）")
    pdf.bullet("出勤: 1件目の訪問開始時")
    pdf.bullet("退勤: 最終訪問の終了時")
    pdf.bullet("自宅 → 1件目の患者宅 = 通勤扱い（無給）")
    pdf.bullet("患者宅 → 次の患者宅 = 労働時間（基本時給発生）")
    pdf.bullet("最終患者宅 → 自宅 = 通勤扱い（無給）")
    pdf.ln(2)

    pdf.note_box("※直行直帰のルールはコンサル（ビジケア）に最終確認中です")

    # ===== 7. 給与計算フロー =====
    pdf.ln(3)
    pdf.section_title("7. 月次給与計算フロー")

    pdf.sub_title("正社員・契約社員・管理者")
    pdf.body_text("1. 固定月給（基本給+各種手当）を確認")
    pdf.body_text("2. MFクラウド勤怠から残業時間を確認（固定残業超過分）")
    pdf.body_text("3. オンコール手当（待機回数 x 単価 + 出動回数 x 単価）を集計")
    pdf.body_text("4. 合計 = 固定月給 + 残業超過分 + オンコール手当")
    pdf.ln(2)

    pdf.sub_title("パート・滝田さん")
    pdf.body_text("1. MFクラウド勤怠から総勤務時間を集計")
    pdf.body_text("2. カイポケから訪問件数（30分/60分 別）を集計")
    pdf.body_text("3. 基本給 = 基本時給 x 総勤務時間")
    pdf.body_text("4. 訪問歩合 = 30分件数 x 1,200円 + 60分件数 x 2,000円")
    pdf.body_text("5. 交通費 = 通勤交通費 + 訪問交通費（実費精算）")
    pdf.body_text("6. 合計 = 基本給 + 訪問歩合 + 交通費")
    pdf.ln(2)

    pdf.note_box(
        "【パート計算例】月80時間勤務・60分訪問40件の場合\n"
        "  基本給: 1,200円 x 80h = 96,000円\n"
        "  訪問歩合: 2,000円 x 40件 = 80,000円\n"
        "  合計: 176,000円 + 交通費"
    )

    # ===== 8. 問い合わせ先 =====
    pdf.ln(5)
    pdf.section_title("8. 問い合わせ先")
    pdf.bullet("給与体系・雇用契約: 広辺雅乃（代表）090-1389-6888")
    pdf.bullet("社会保険・労務: かめい社会保険労務士事務所")
    pdf.bullet("開業サポート: ビジケア（コンサル）")

    # 保存
    pdf.output(OUTPUT_FILE)
    print(f"PDF created: {OUTPUT_FILE}")


if __name__ == "__main__":
    create_pdf()
