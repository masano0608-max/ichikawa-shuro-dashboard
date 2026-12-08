#!/usr/bin/env python3
"""雇用契約書Excelに給与計算ガイドタブを追加"""

import os
import sys
sys.path.insert(0, '/Users/masanotanaka/Library/Python/3.9/lib/python/site-packages')

import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.utils import get_column_letter

EXCEL_PATH = os.path.expanduser(
    "~/Desktop/合同会社あゆみ/03_雇用・労務/【ひな形】雇用契約書（兼労働条件通知書）_追記済み.xlsx"
)

# Colors
GREEN = "3A9D6E"
WHITE = "FFFFFF"
LIGHT_GREEN = "E8F5E9"
LIGHT_YELLOW = "FFF8E1"
DARK_TEXT = "333333"
HEADER_FONT = Font(name="游ゴシック", size=11, bold=True, color=WHITE)
TITLE_FONT = Font(name="游ゴシック", size=14, bold=True, color=GREEN)
SUB_FONT = Font(name="游ゴシック", size=11, bold=True, color=DARK_TEXT)
BODY_FONT = Font(name="游ゴシック", size=10, color=DARK_TEXT)
NOTE_FONT = Font(name="游ゴシック", size=9, color="666666")
HEADER_FILL = PatternFill(start_color=GREEN, end_color=GREEN, fill_type="solid")
ALT_FILL = PatternFill(start_color=LIGHT_GREEN, end_color=LIGHT_GREEN, fill_type="solid")
NOTE_FILL = PatternFill(start_color=LIGHT_YELLOW, end_color=LIGHT_YELLOW, fill_type="solid")
THIN_BORDER = Border(
    left=Side(style="thin"),
    right=Side(style="thin"),
    top=Side(style="thin"),
    bottom=Side(style="thin"),
)
CENTER = Alignment(horizontal="center", vertical="center", wrap_text=True)
LEFT = Alignment(horizontal="left", vertical="center", wrap_text=True)
RIGHT = Alignment(horizontal="right", vertical="center", wrap_text=True)


def set_cell(ws, row, col, value, font=None, fill=None, alignment=None, border=None):
    cell = ws.cell(row=row, column=col, value=value)
    if font:
        cell.font = font
    if fill:
        cell.fill = fill
    if alignment:
        cell.alignment = alignment
    if border:
        cell.border = border
    return cell


def add_table_header(ws, row, cols, widths_start_col=1):
    for i, col_text in enumerate(cols):
        c = widths_start_col + i
        set_cell(ws, row, c, col_text, HEADER_FONT, HEADER_FILL, CENTER, THIN_BORDER)


def add_table_row(ws, row, cols, widths_start_col=1, alt=False, aligns=None):
    fill = ALT_FILL if alt else None
    if aligns is None:
        aligns = [LEFT] * len(cols)
    for i, col_text in enumerate(cols):
        c = widths_start_col + i
        set_cell(ws, row, c, col_text, BODY_FONT, fill, aligns[i], THIN_BORDER)


def create_guide(wb):
    # Delete existing sheet if present
    if "給与計算ガイド" in wb.sheetnames:
        del wb["給与計算ガイド"]

    ws = wb.create_sheet("給与計算ガイド")

    # Column widths
    widths = {"A": 4, "B": 22, "C": 18, "D": 20, "E": 45}
    for col_letter, width in widths.items():
        ws.column_dimensions[col_letter].width = width

    r = 1

    # Title
    set_cell(ws, r, 2, "給与計算ガイド", TITLE_FONT)
    r += 1
    set_cell(ws, r, 2, "訪問看護ステーション いっぽ（合同会社あゆみ）", NOTE_FONT)
    r += 1
    set_cell(ws, r, 2, "作成日: 2026年9月29日 / 開業予定: 2026年12月1日", NOTE_FONT)
    r += 2

    # === Section 1: 月給制（管理者・正社員・契約社員） ===
    set_cell(ws, r, 2, "■ 月給制スタッフ", SUB_FONT)
    r += 1
    add_table_header(ws, r, ["雇用形態", "月給合計", "内訳", "備考"], 2)
    r += 1
    rows_data = [
        ["管理者(リュウナ)", "460,000円", "基本270,000+管理者80,000+資格20,000\n+住宅10,000+固定残業30h 80,000", "+出動手当（別途）"],
        ["正社員", "317,000円例", "基本250,000+資格10,000+住宅10,000\n+固定残業10h 20,000+待機手当", "+出動手当"],
        ["契約社員", "287,000円例", "基本220,000+資格10,000+住宅10,000\n+固定残業10h 20,000+待機手当", "+出動手当\n※正社員登用制度あり"],
    ]
    for i, rd in enumerate(rows_data):
        add_table_row(ws, r, rd, 2, alt=(i % 2 == 0), aligns=[LEFT, RIGHT, LEFT, LEFT])
        ws.row_dimensions[r].height = 30
        r += 1
    r += 1

    # === Section 2: 時給制（パート・滝田） ===
    set_cell(ws, r, 2, "■ 時給制スタッフ（基本時給 + 訪問歩合）", SUB_FONT)
    r += 1
    add_table_header(ws, r, ["雇用形態", "基本時給", "訪問歩合", "備考"], 2)
    r += 1
    rows_data = [
        ["パートタイマー", "1,200円/h", "30分: 1,200円/回\n60分: 2,000円/回", "出勤〜退勤の全時間に適用\n（移動・書類・事務・会議・研修含む）"],
        ["滝田さん\n（マネージャー）", "1,500円/h", "30分: 1,200円/回\n60分: 2,000円/回", "出勤〜退勤の全時間に適用\n（移動・書類・事務・管理補佐・会議運営含む）"],
    ]
    for i, rd in enumerate(rows_data):
        add_table_row(ws, r, rd, 2, alt=(i % 2 == 0), aligns=[LEFT, RIGHT, LEFT, LEFT])
        ws.row_dimensions[r].height = 35
        r += 1
    r += 1

    # Note box
    set_cell(ws, r, 2, "【計算例】パート: 6h勤務・60分訪問3件 → 1,200円x6h + 2,000円x3件 = 13,200円", NOTE_FONT, NOTE_FILL, LEFT, THIN_BORDER)
    ws.merge_cells(start_row=r, start_column=2, end_row=r, end_column=5)
    r += 1
    set_cell(ws, r, 2, "【計算例】滝田: 6h勤務・60分訪問2件 → 1,500円x6h + 2,000円x2件 = 13,000円", NOTE_FONT, NOTE_FILL, LEFT, THIN_BORDER)
    ws.merge_cells(start_row=r, start_column=2, end_row=r, end_column=5)
    r += 2

    # === Section 3: オンコール手当 ===
    set_cell(ws, r, 2, "■ オンコール手当（正社員・契約社員・管理者）", SUB_FONT)
    r += 1
    add_table_header(ws, r, ["種別", "時間帯", "単価", ""], 2)
    r += 1
    onc = [
        ["待機手当（平日）", "18:00〜翌08:59", "2,000円/回", ""],
        ["待機手当（土日祝）", "09:00〜翌08:59", "5,000円/回", ""],
        ["出動手当（日中）", "08:00〜18:00", "3,000円/回", ""],
        ["出動手当（夜間）", "18:00〜22:00/06:00〜08:00", "4,000円/回", ""],
        ["出動手当（深夜）", "22:00〜06:00", "5,000円/回", ""],
    ]
    for i, rd in enumerate(onc):
        add_table_row(ws, r, rd, 2, alt=(i % 2 == 0), aligns=[LEFT, CENTER, RIGHT, LEFT])
        r += 1
    set_cell(ws, r, 2, "※管理者は待機手当が月給に含む。出動手当のみ別途支給", NOTE_FONT)
    ws.merge_cells(start_row=r, start_column=2, end_row=r, end_column=5)
    r += 2

    # === Section 4: 共通事項 ===
    set_cell(ws, r, 2, "■ 共通事項", SUB_FONT)
    r += 1
    commons = [
        ["締切日", "毎月末日"],
        ["支払日", "翌月25日"],
        ["支払方法", "本人希望の銀行口座に振込"],
        ["通勤手当", "実費支給（上限 月20,000円）※全雇用形態共通"],
        ["訪問交通費", "実費精算（ガソリン代・駐輪場等）※パート・滝田"],
        ["賞与", "2年目から基本給 x 2ヶ月/年"],
        ["社会保険", "正社員・契約社員・管理者: 適用 / パート: 非適用"],
    ]
    for i, (k, v) in enumerate(commons):
        set_cell(ws, r, 2, k, BODY_FONT, ALT_FILL if i % 2 == 0 else None, LEFT, THIN_BORDER)
        set_cell(ws, r, 3, v, BODY_FONT, ALT_FILL if i % 2 == 0 else None, LEFT, THIN_BORDER)
        ws.merge_cells(start_row=r, start_column=3, end_row=r, end_column=5)
        r += 1
    r += 1

    # === Section 5: 使用ツール ===
    set_cell(ws, r, 2, "■ 使用ツール", SUB_FONT)
    r += 1
    add_table_header(ws, r, ["ツール", "用途", "備考", ""], 2)
    r += 1
    tools = [
        ["カイポケ", "訪問記録・レセプト", "訪問件数・時間の記録", ""],
        ["MFクラウド勤怠", "打刻（出退勤）", "カイポケ連携で無料（5名以下）", ""],
        ["freee会計", "会計・給与", "嶋田さんが月末集計→入力", ""],
    ]
    for i, rd in enumerate(tools):
        add_table_row(ws, r, rd, 2, alt=(i % 2 == 0))
        r += 1
    r += 1

    # === Section 6: 給与計算フロー ===
    set_cell(ws, r, 2, "■ 月次給与計算フロー", SUB_FONT)
    r += 1
    set_cell(ws, r, 2, "【月給制】", BODY_FONT)
    r += 1
    set_cell(ws, r, 2, "  固定月給 + 残業超過分 + オンコール手当（待機回数x単価+出動回数x単価）", BODY_FONT)
    ws.merge_cells(start_row=r, start_column=2, end_row=r, end_column=5)
    r += 1
    set_cell(ws, r, 2, "【時給制（パート・滝田）】", BODY_FONT)
    r += 1
    set_cell(ws, r, 2, "  基本時給 x 総勤務時間 + 訪問歩合（30分x1,200円 + 60分x2,000円）+ 交通費", BODY_FONT)
    ws.merge_cells(start_row=r, start_column=2, end_row=r, end_column=5)
    r += 2

    # === Section 7: 直行直帰ルール ===
    set_cell(ws, r, 2, "■ 直行直帰のルール", SUB_FONT)
    r += 1
    dch = [
        ["出勤", "1件目の訪問開始時に打刻"],
        ["退勤", "最終訪問の終了時に打刻"],
        ["自宅→1件目", "通勤扱い（無給）"],
        ["患者宅→次の患者宅", "労働時間（基本時給発生）"],
        ["最終患者宅→自宅", "通勤扱い（無給）"],
    ]
    for i, (k, v) in enumerate(dch):
        set_cell(ws, r, 2, k, BODY_FONT, ALT_FILL if i % 2 == 0 else None, LEFT, THIN_BORDER)
        set_cell(ws, r, 3, v, BODY_FONT, ALT_FILL if i % 2 == 0 else None, LEFT, THIN_BORDER)
        ws.merge_cells(start_row=r, start_column=3, end_row=r, end_column=5)
        r += 1
    set_cell(ws, r, 2, "※開業初期は全員事務所出勤。利用者増加後に直行直帰導入予定", NOTE_FONT)
    ws.merge_cells(start_row=r, start_column=2, end_row=r, end_column=5)

    return ws


def main():
    wb = openpyxl.load_workbook(EXCEL_PATH)
    print(f"Loaded: {EXCEL_PATH}")
    print(f"Existing sheets: {wb.sheetnames}")

    create_guide(wb)

    wb.save(EXCEL_PATH)
    print(f"Saved with new tab: 給与計算ガイド")
    print(f"Sheets: {wb.sheetnames}")


if __name__ == "__main__":
    main()
