#!/usr/bin/env python3
"""既存の収支計画書に「計算方式（1人単価）」と「使用方法」タブを追加"""

import os
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build

SCOPES = ['https://www.googleapis.com/auth/spreadsheets']
CRED_PATH = os.path.expanduser('~/子供達の栄養管理/credentials.json')
TOKEN_PATH = os.path.expanduser('~/合同会社あゆみ/sheets_token.json')
SPREADSHEET_ID = '1xb-xqT0cNpOO590x5vp5uzQAf9KsluuPeqLYLVebN-U'

CLR = {
    'hdr':    {'red':0.16,'green':0.28,'blue':0.44},
    'white':  {'red':1.0,'green':1.0,'blue':1.0},
    'light':  {'red':0.93,'green':0.94,'blue':0.95},
    'accent': {'red':0.85,'green':0.93,'blue':0.83},
    'warn':   {'red':0.98,'green':0.92,'blue':0.84},
    'blue':   {'red':0.84,'green':0.91,'blue':0.96},
    'green':  {'red':0.70,'green':0.85,'blue':0.66},
}

def get_service():
    creds = None
    if os.path.exists(TOKEN_PATH):
        creds = Credentials.from_authorized_user_file(TOKEN_PATH, SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(CRED_PATH, SCOPES)
            creds = flow.run_local_server(port=0)
        with open(TOKEN_PATH, 'w') as f:
            f.write(creds.to_json())
    return build('sheets', 'v4', credentials=creds)


def build_method_tab():
    """計算方式（1人単価の算出根拠）"""
    d = []
    d.append(['計算方式 — 1利用者あたり月額売上の算出根拠', '', '', '', ''])
    d.append([])

    # ── セクション1: 制度・報酬体系の説明 ──
    d.append(['【1. 訪問看護の報酬体系】', '', '', '', ''])
    d.append(['訪問看護は「医療保険」または「介護保険」の公定価格で報酬が決まります。', '', '', '', ''])
    d.append(['本事業は医療保険による訪問看護を主体とし、以下の療養費体系に基づき算出しています。', '', '', '', ''])
    d.append([])

    # ── セクション2: 基本療養費 ──
    d.append(['【2. 訪問看護基本療養費I】', '', '', '', ''])
    d.append(['根拠法令', '健康保険法に基づく訪問看護療養費（厚生労働省告示）', '', '', ''])
    d.append(['単価', 5550, '円/回', '看護師が30分以上の訪問を行った場合', ''])
    d.append(['週3日まで', 5550, '円/回', '', ''])
    d.append(['週4日以降', 6550, '円/回', '※本計画は週3日以内（週2〜3回）で算出', ''])
    d.append(['月間訪問回数', 9, '回/月', '週2〜3回 × 4週 ≒ 月9回（保守的に設定）', ''])
    d.append(['月額', '=B9*B12', '円/月', '=B9 × B12', ''])
    d.append([])

    # ── セクション3: 管理療養費 ──
    d.append(['【3. 訪問看護管理療養費】', '', '', '', ''])
    d.append(['月の初日', 7440, '円', '月1回', ''])
    d.append(['2日目以降', 3000, '円/回', '月8回（9回訪問 − 初日1回）', ''])
    d.append(['月額', '=B16*1+B17*8', '円/月', '= 7,440×1 + 3,000×8', ''])
    d.append([])

    # ── セクション4: 24h対応体制加算 ──
    d.append(['【4. 24時間対応体制加算】', '', '', '', ''])
    d.append(['単価', 6400, '円/月/利用者', '定額（訪問回数に関わらず）', ''])
    d.append(['算定要件', '24時間連絡・対応できる体制の届出', '', '', ''])
    d.append(['備考', '体制届出により全利用者に算定可能。開業初日から届出予定。', '', '', ''])
    d.append([])

    # ── セクション5: 情報提供療養費 ──
    d.append(['【5. 情報提供療養費I】', '', '', '', ''])
    d.append(['単価', 1500, '円/月', '月1回', ''])
    d.append(['内容', '主治医への訪問看護報告書の提出に対する報酬', '', '', ''])
    d.append([])

    # ── セクション6: 合計算出 ──
    d.append(['【6. 1利用者あたり月額売上 合計】', '', '', '', ''])
    d.append(['', '項目', '計算式', '金額（円）', ''])
    d.append(['①', '基本療養費I（30分以上×月9回）', '5,550 × 9', '=5550*9', ''])
    d.append(['②', '管理療養費（初日）', '7,440 × 1', '=7440*1', ''])
    d.append(['③', '管理療養費（2日目以降）', '3,000 × 8', '=3000*8', ''])
    d.append(['④', '24時間対応体制加算', '6,400 × 1', '=6400*1', ''])
    d.append(['⑤', '情報提供療養費I', '1,500 × 1', '=1500*1', ''])
    d.append(['', '合計', '① + ② + ③ + ④ + ⑤', '=D31+D32+D33+D34+D35', ''])
    d.append([])

    # ── セクション7: 前提条件の妥当性 ──
    d.append(['【7. 前提条件の妥当性】', '', '', '', ''])
    d.append(['', '前提', '設定値', '根拠', ''])
    d.append(['a)', '1回あたり訪問時間', '60分', '精神科・医療保険の標準的な訪問時間', ''])
    d.append(['b)', '週あたり訪問回数', '2〜3回', '医療保険の訪問看護は週3日まで（基本）', ''])
    d.append(['c)', '月間訪問回数', '9回', '週2.25回 × 4週 = 9回（保守的）', ''])
    d.append(['d)', 'スタッフ1人の1日訪問件数', '5件', '業界標準（4〜6件/日）', ''])
    d.append(['e)', '24h加算算定率', '100%', '体制届出により全利用者に算定', ''])
    d.append([])

    # ── セクション8: 感度分析 ──
    d.append(['【8. 感度分析（単価変動シミュレーション）】', '', '', '', ''])
    d.append(['', '月間訪問回数', '1人あたり月売上', '年間売上（30人時）', ''])
    d.append(['ケース1（少）', 7, '=5550*7+7440+3000*6+6400+1500', '=C48*30*12', ''])
    d.append(['ケース2（標準）', 9, '=5550*9+7440+3000*8+6400+1500', '=C49*30*12', '← 本計画の前提'])
    d.append(['ケース3（多）', 12, '=5550*12+7440+3000*11+6400+1500', '=C50*30*12', ''])
    d.append([])

    # ── セクション9: 注記 ──
    d.append(['【9. 注記】', '', '', '', ''])
    d.append(['・上記は2026年度の診療報酬点数に基づく（2年ごとに改定あり）', '', '', '', ''])
    d.append(['・介護保険利用者の場合は報酬体系が異なるが、本計画は医療保険を主体として算出', '', '', '', ''])
    d.append(['・特別管理加算・退院時共同指導加算等の上乗せ加算は含めていない（保守的見積もり）', '', '', '', ''])
    d.append(['・オンコール出動手当（3,000円/回×月0.1回/利用者）は人件費側で計上', '', '', '', ''])

    return d


def build_usage_tab():
    """使用方法タブ"""
    d = []
    d.append(['使用方法 — 収支計画書の使い方', '', '', ''])
    d.append([])

    # ── 概要 ──
    d.append(['【本スプレッドシートの概要】', '', '', ''])
    d.append(['作成者', '合同会社あゆみ', '', ''])
    d.append(['用途', '日本政策金融公庫 融資申請用 事業計画書（補足資料）', '', ''])
    d.append(['事業', '訪問看護ステーション いっぽ（2026年12月開業）', '', ''])
    d.append(['更新日', '2026年9月18日', '', ''])
    d.append([])

    # ── タブ一覧 ──
    d.append(['【タブ一覧と役割】', '', '', ''])
    d.append(['No.', 'タブ名', '内容', '変更の可否'])
    d.append([1, '使用方法（本タブ）', 'スプレッドシートの使い方・各タブの説明', '参照のみ'])
    d.append([2, '計算方式（1人単価）', '1利用者あたり月額売上89,290円の算出根拠と感度分析', '参照のみ'])
    d.append([3, '前提条件', '売上単価・人員配置・利用者数計画・固定費一覧（★ここを変更すると全体に反映）', '★ 変更可'])
    d.append([4, '報酬単価内訳', '訪問看護療養費の内訳（基本療養費・管理療養費・加算等）', '★ 変更可'])
    d.append([5, '準備期間（8〜11月）', '開業前4ヶ月の初期投資・運営経費・予実管理', '実績入力可'])
    d.append([6, '1年目（12〜11月）', '開業1年目の月次収支（予算は自動計算・実績は手入力）', '実績入力可'])
    d.append([7, '2年目', '2年目の月次収支', '実績入力可'])
    d.append([8, '3年目', '3年目の月次収支', '実績入力可'])
    d.append([9, '月別キャッシュフロー', '全期間（準備期〜3年目）の月別キャッシュフロー推移', '自動計算'])
    d.append([10, '月別損益分岐', '損益分岐点の利用者数と月別達成状況', '自動計算'])
    d.append([])

    # ── 数値の変更方法 ──
    d.append(['【数値を変更する場合（シミュレーション）】', '', '', ''])
    d.append([])
    d.append(['手順1: 売上単価を変更したい場合', '', '', ''])
    d.append(['', '「報酬単価内訳」タブのB5〜C9セルを変更', '', ''])
    d.append(['', '→ 全シートの売上予算が自動更新されます', '', ''])
    d.append([])
    d.append(['手順2: 利用者数計画を変更したい場合', '', '', ''])
    d.append(['', '「前提条件」タブのB31〜D42セル（月別利用者数）を変更', '', ''])
    d.append(['', '→ 年次シートの売上・オンコール手当が自動更新されます', '', ''])
    d.append([])
    d.append(['手順3: 固定費を変更したい場合', '', '', ''])
    d.append(['', '「前提条件」タブのB46〜B58セル（月額固定費）を変更', '', ''])
    d.append(['', '※ 年次シートの固定費は直接入力のため、連動しません', '', ''])
    d.append(['', '　 年次シートも合わせて変更してください', '', ''])
    d.append([])
    d.append(['手順4: 人件費を変更したい場合', '', '', ''])
    d.append(['', '各年次シートの人件費欄を直接変更', '', ''])
    d.append(['', '→ 支出合計・月次損益・累計損益が自動更新されます', '', ''])
    d.append([])

    # ── 実績入力 ──
    d.append(['【実績を入力する場合】', '', '', ''])
    d.append([])
    d.append(['準備期間・年次シートには「予算」「実績」「差異」の3列があります。', '', '', ''])
    d.append(['', '・「予算」列: 自動計算（変更不要）', '', ''])
    d.append(['', '・「実績」列: ← ここに実績値を入力', '', ''])
    d.append(['', '・「差異」列: 予算−実績（自動計算）', '', ''])
    d.append([])
    d.append(['月別キャッシュフロータブも同様に予算/実績の2系統があります。', '', '', ''])
    d.append([])

    # ── 注意事項 ──
    d.append(['【注意事項】', '', '', ''])
    d.append([])
    d.append(['⚠ 数式が入っているセル（白背景以外）は変更しないでください', '', '', ''])
    d.append(['⚠ 行・列の挿入/削除をすると数式が壊れる可能性があります', '', '', ''])
    d.append(['⚠ セルの色分けの意味:', '', '', ''])
    d.append(['', '  緑系 = 収入関連', '', ''])
    d.append(['', '  オレンジ系 = 支出関連', '', ''])
    d.append(['', '  青系 = 損益・キャッシュフロー', '', ''])
    d.append(['', '  紫系 = 利用者数', '', ''])
    d.append(['', '  赤字 = マイナス値（自動で赤くなります）', '', ''])
    d.append([])

    # ── 資金計画サマリー ──
    d.append(['【資金計画サマリー（融資申請用）】', '', '', ''])
    d.append([])
    d.append(['', '項目', '金額', '備考'])
    d.append(['調達', '自己資金（資本金）', 1000000, '合同会社あゆみ'])
    d.append(['調達', '親族借入（輝兆）', 5000000, '無利息・返済期限なし'])
    d.append(['調達', '日本政策金融公庫（申請）', 10000000, '新創業融資制度'])
    d.append(['', '調達合計', '=C60+C61+C62', ''])
    d.append([])
    d.append(['使途', '設備資金（初期投資）', 3120000, '※準備期間タブ 設備投資小計を参照'])
    d.append(['使途', '運転資金（6ヶ月分）', '=C63-C65', '黒字化までの運転資金'])
    d.append(['', '使途合計', '=C65+C66', ''])
    d.append([])
    d.append(['', '月次黒字転換', '2027年5月（開業6ヶ月目）', ''])
    d.append(['', '累計黒字転換', '2028年4月（開業17ヶ月目）', ''])
    d.append(['', '返済開始（公庫）', '2年目〜 月額約130,000円（7年返済@2%）', ''])
    d.append([])

    # ── 連絡先 ──
    d.append(['【作成・問い合わせ】', '', '', ''])
    d.append(['法人名', '合同会社あゆみ', '', ''])
    d.append(['代表', '広辺雅乃', '', ''])
    d.append(['メール', 'ayumi.godo@gmail.com', '', ''])
    d.append(['電話', '090-1389-6888', '', ''])

    return d


def add_tabs():
    svc = get_service()
    sid = SPREADSHEET_ID

    # ── 新しいシートを追加（先頭に挿入） ──
    reqs = [
        {'addSheet': {'properties': {'title': '使用方法', 'sheetId': 100, 'index': 0}}},
        {'addSheet': {'properties': {'title': '計算方式（1人単価）', 'sheetId': 101, 'index': 1}}},
    ]
    svc.spreadsheets().batchUpdate(spreadsheetId=sid, body={'requests': reqs}).execute()
    print("タブ追加完了")

    # ── データ書き込み ──
    usage_d = build_usage_tab()
    method_d = build_method_tab()

    def write(sheet, data):
        svc.spreadsheets().values().update(
            spreadsheetId=sid, range=f'{sheet}!A1',
            valueInputOption='USER_ENTERED', body={'values': data}
        ).execute()
        print(f"  {sheet}")

    write('使用方法', usage_d)
    write('計算方式（1人単価）', method_d)

    # ── 書式設定 ──
    fmt_reqs = []

    for s_id, data, max_col in [(100, usage_d, 4), (101, method_d, 5)]:
        nr = len(data)

        # タイトル行
        fmt_reqs.append({'repeatCell': {'range': {'sheetId': s_id, 'startRowIndex': 0, 'endRowIndex': 1,
            'startColumnIndex': 0, 'endColumnIndex': max_col},
            'cell': {'userEnteredFormat': {'backgroundColor': CLR['hdr'],
                'textFormat': {'foregroundColor': CLR['white'], 'bold': True, 'fontSize': 13},
                'horizontalAlignment': 'LEFT'}},
            'fields': 'userEnteredFormat(backgroundColor,textFormat,horizontalAlignment)'}})

        # セクションヘッダー
        for i, row in enumerate(data):
            if not row:
                continue
            c0 = str(row[0]) if row[0] else ''
            if c0.startswith('【') and c0.endswith('】'):
                fmt_reqs.append({'repeatCell': {'range': {'sheetId': s_id, 'startRowIndex': i, 'endRowIndex': i + 1,
                    'startColumnIndex': 0, 'endColumnIndex': max_col},
                    'cell': {'userEnteredFormat': {'backgroundColor': CLR['light'],
                        'textFormat': {'bold': True, 'fontSize': 11}}},
                    'fields': 'userEnteredFormat(backgroundColor,textFormat)'}})

        # 列幅
        fmt_reqs.append({'updateDimensionProperties': {'range': {'sheetId': s_id, 'dimension': 'COLUMNS',
            'startIndex': 0, 'endIndex': 1}, 'properties': {'pixelSize': 200}, 'fields': 'pixelSize'}})
        fmt_reqs.append({'updateDimensionProperties': {'range': {'sheetId': s_id, 'dimension': 'COLUMNS',
            'startIndex': 1, 'endIndex': 2}, 'properties': {'pixelSize': 300}, 'fields': 'pixelSize'}})
        fmt_reqs.append({'updateDimensionProperties': {'range': {'sheetId': s_id, 'dimension': 'COLUMNS',
            'startIndex': 2, 'endIndex': max_col}, 'properties': {'pixelSize': 200}, 'fields': 'pixelSize'}})

        # 数値フォーマット
        fmt_reqs.append({'repeatCell': {'range': {'sheetId': s_id, 'startRowIndex': 1, 'endRowIndex': nr,
            'startColumnIndex': 1, 'endColumnIndex': max_col},
            'cell': {'userEnteredFormat': {'numberFormat': {'type': 'NUMBER', 'pattern': '#,##0'}}},
            'fields': 'userEnteredFormat.numberFormat'}})

    # ── 計算方式: 合計行を緑に ──
    for i, row in enumerate(method_d):
        if row and len(row) > 1 and '合計' in str(row[1]):
            fmt_reqs.append({'repeatCell': {'range': {'sheetId': 101, 'startRowIndex': i, 'endRowIndex': i + 1,
                'startColumnIndex': 0, 'endColumnIndex': 5},
                'cell': {'userEnteredFormat': {'backgroundColor': CLR['green'], 'textFormat': {'bold': True}}},
                'fields': 'userEnteredFormat(backgroundColor,textFormat.bold)'}})

    # ── 計算方式: テーブルヘッダー ──
    for i, row in enumerate(method_d):
        if row and len(row) > 1:
            c0 = str(row[0]) if row[0] else ''
            c1 = str(row[1]) if row[1] else ''
            if c0 == '' and c1 in ['項目', '前提', '月間訪問回数']:
                fmt_reqs.append({'repeatCell': {'range': {'sheetId': 101, 'startRowIndex': i, 'endRowIndex': i + 1,
                    'startColumnIndex': 0, 'endColumnIndex': 5},
                    'cell': {'userEnteredFormat': {'backgroundColor': CLR['hdr'],
                        'textFormat': {'foregroundColor': CLR['white'], 'bold': True},
                        'horizontalAlignment': 'CENTER'}},
                    'fields': 'userEnteredFormat(backgroundColor,textFormat,horizontalAlignment)'}})

    # ── 使用方法: タブ一覧のヘッダー ──
    for i, row in enumerate(usage_d):
        if row and len(row) > 1 and row[0] == 'No.' and row[1] == 'タブ名':
            fmt_reqs.append({'repeatCell': {'range': {'sheetId': 100, 'startRowIndex': i, 'endRowIndex': i + 1,
                'startColumnIndex': 0, 'endColumnIndex': 4},
                'cell': {'userEnteredFormat': {'backgroundColor': CLR['hdr'],
                    'textFormat': {'foregroundColor': CLR['white'], 'bold': True},
                    'horizontalAlignment': 'CENTER'}},
                'fields': 'userEnteredFormat(backgroundColor,textFormat,horizontalAlignment)'}})
        # ★マーク行をアクセント色に
        if row and len(row) > 3 and '★' in str(row[3]):
            fmt_reqs.append({'repeatCell': {'range': {'sheetId': 100, 'startRowIndex': i, 'endRowIndex': i + 1,
                'startColumnIndex': 0, 'endColumnIndex': 4},
                'cell': {'userEnteredFormat': {'backgroundColor': CLR['accent']}},
                'fields': 'userEnteredFormat.backgroundColor'}})

    # ── 使用方法: 資金計画テーブルヘッダー ──
    for i, row in enumerate(usage_d):
        if row and len(row) > 3 and row[1] == '項目' and row[2] == '金額':
            fmt_reqs.append({'repeatCell': {'range': {'sheetId': 100, 'startRowIndex': i, 'endRowIndex': i + 1,
                'startColumnIndex': 0, 'endColumnIndex': 4},
                'cell': {'userEnteredFormat': {'backgroundColor': CLR['hdr'],
                    'textFormat': {'foregroundColor': CLR['white'], 'bold': True},
                    'horizontalAlignment': 'CENTER'}},
                'fields': 'userEnteredFormat(backgroundColor,textFormat,horizontalAlignment)'}})
        # 調達合計・使途合計を緑に
        if row and len(row) > 1 and '合計' in str(row[1]):
            fmt_reqs.append({'repeatCell': {'range': {'sheetId': 100, 'startRowIndex': i, 'endRowIndex': i + 1,
                'startColumnIndex': 0, 'endColumnIndex': 4},
                'cell': {'userEnteredFormat': {'backgroundColor': CLR['green'], 'textFormat': {'bold': True}}},
                'fields': 'userEnteredFormat(backgroundColor,textFormat.bold)'}})

    # ── 使用方法: ⚠行をオレンジに ──
    for i, row in enumerate(usage_d):
        if row and str(row[0]).startswith('⚠'):
            fmt_reqs.append({'repeatCell': {'range': {'sheetId': 100, 'startRowIndex': i, 'endRowIndex': i + 1,
                'startColumnIndex': 0, 'endColumnIndex': 4},
                'cell': {'userEnteredFormat': {'backgroundColor': CLR['warn'], 'textFormat': {'bold': True}}},
                'fields': 'userEnteredFormat(backgroundColor,textFormat.bold)'}})

    svc.spreadsheets().batchUpdate(spreadsheetId=sid, body={'requests': fmt_reqs}).execute()
    print("書式設定完了")

    url = f'https://docs.google.com/spreadsheets/d/{sid}'
    print(f"\n完成: {url}")
    return url


if __name__ == '__main__':
    add_tabs()
