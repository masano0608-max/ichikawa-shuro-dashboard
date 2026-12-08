#!/usr/bin/env python3
"""収支計画書（前提条件+報酬内訳+予実管理+CF+BEP）— 利用者数連動・オンコール付き"""

import os
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build

SCOPES = ['https://www.googleapis.com/auth/spreadsheets', 'https://www.googleapis.com/auth/drive']
CRED_PATH = os.path.expanduser('~/子供達の栄養管理/credentials.json')
TOKEN_PATH = os.path.expanduser('~/合同会社あゆみ/sheets_token.json')

# ── カラー定義 ──
CLR = {
    'hdr':      {'red':0.16,'green':0.28,'blue':0.44},
    'white':    {'red':1.0,'green':1.0,'blue':1.0},
    'cat_inc':  {'red':0.85,'green':0.93,'blue':0.83},
    'tot_inc':  {'red':0.70,'green':0.85,'blue':0.66},
    'cat_exp':  {'red':0.98,'green':0.92,'blue':0.84},
    'subtot':   {'red':0.95,'green':0.85,'blue':0.72},
    'tot_exp':  {'red':0.93,'green':0.76,'blue':0.58},
    'pl':       {'red':0.84,'green':0.91,'blue':0.96},
    'cum':      {'red':0.68,'green':0.82,'blue':0.94},
    'patient':  {'red':0.91,'green':0.87,'blue':0.94},
    'info':     {'red':0.93,'green':0.94,'blue':0.95},
}

# ── 前提条件タブの参照セル ──
PCOLS = ['B', 'C', 'D']   # Y1/Y2/Y3 の利用者数列
PAT_START = 31             # 利用者数データの開始行
REV_CELL = '$B$4'          # 1利用者あたり月売上セル
OC_CELL = '$B$11'          # オンコール出動手当/利用者/月セル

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

def C(c):
    if c < 26: return chr(65+c)
    return chr(65+c//26-1)+chr(65+c%26)

def bc(m): return C(2+m*3)
def ac(m): return C(3+m*3)
YB = C(38); YA = C(39)

# ════════════════════════════════════════════
# 報酬単価内訳
# ════════════════════════════════════════════
def build_revenue_detail():
    d = []
    d.append(['報酬単価内訳（1利用者あたり月額）','','',''])
    d.append([])
    d.append(['【医療保険 — 訪問看護療養費】','','',''])
    d.append(['項目','単価（円）','月回数','月額（円）'])
    d.append(['訪問看護基本療養費I（30分以上）',5550,9,'=B5*C5'])
    d.append(['訪問看護管理療養費（月初日）',7440,1,'=B6*C6'])
    d.append(['訪問看護管理療養費（2日目以降）',3000,8,'=B7*C7'])
    d.append(['24時間対応体制加算',6400,1,'=B8*C8'])
    d.append(['情報提供療養費I',1500,1,'=B9*C9'])
    d.append(['1利用者あたり月売上 合計','','','=SUM(D5:D9)'])  # D10
    d.append([])
    d.append(['【単価の補足】','','',''])
    d.append(['基本療養費I','看護師30分以上/回','週3日まで5,550 / 週4日以降6,550',''])
    d.append(['管理療養費','月初日7,440 / 2日目以降3,000','',''])
    d.append(['24h加算','全利用者に算定','24時間対応体制の届出が要件',''])
    d.append(['情報提供','主治医への報告書','月1回',''])
    d.append([])
    d.append(['【想定訪問パターン】','','',''])
    d.append(['1回あたり訪問時間','60分','',''])
    d.append(['週あたり訪問回数','2〜3回','月平均9回で計算',''])
    d.append(['スタッフ1人の1日訪問件数','5件','',''])
    d.append([])
    d.append(['※ 上記の単価・回数を変更すると','','',''])
    d.append(['　 全シートの売上予算が自動更新されます','','',''])
    return d

# ════════════════════════════════════════════
# 前提条件・要点定義
# ════════════════════════════════════════════
def build_assumptions():
    d = []
    d.append(['前提条件・要点定義','','',''])          # row 1
    d.append([])                                       # row 2
    d.append(['【売上前提】','','',''])                 # row 3
    d.append(['1利用者あたり月売上','=\'報酬単価内訳\'!D10','円/月','← 単価内訳タブの合計を自動参照'])  # B4
    d.append(['うち 24h対応体制加算',6400,'円/月','初日から届出'])  # row 5
    d.append([])                                       # row 6
    d.append(['【オンコール手当】','','',''])           # row 7
    d.append(['待機手当','給与に含む','','管理者45万・正社員月給に含む'])  # row 8
    d.append(['出動手当（1回あたり）',3000,'円/回','深夜・休日の緊急訪問'])  # B9
    d.append(['月間出動率',0.1,'回/利用者/月','利用者10人で月1回目安'])  # B10
    d.append(['出動手当/利用者/月','=B9*B10','円/月','年シートの人件費に自動反映'])  # B11
    d.append([])                                       # row 12
    d.append(['【人員配置基準】','','',''])             # row 13
    d.append(['利用者数','常勤換算','体制','月額人件費（概算）'])  # row 14
    d.append(['0〜15人',2.5,'管理者+正社員1+契約社員1',1346000])
    d.append(['16〜30人',3.5,'＋パート1〜2名',1454000])
    d.append(['31〜40人',4.0,'契約→正社員転換＋パート2',1580500])
    d.append(['41〜50人',5.0,'＋正社員追加＋パート3',2093000])
    d.append([])                                       # row 19
    d.append(['【スタッフ月額コスト（社保込み）】','','',''])  # row 20
    staff = [
        ('管理者（リュウナ）',517500,'基本270k+管理者80k+資格20k+固定残業80k+社保'),
        ('正社員',402500,'月給317,000+社保85,500'),
        ('契約社員',330000,'月給287,000+社保43,000'),
        ('滝田さん（非常勤）',96000,'作業30h×2,000+訪問20件×1,800'),
        ('パート1名（目安）',54000,'1件3,200円×約17件/月'),
        ('三宅さん（営業委託）',50000,'時給1,500円'),
        ('嶋田さん（業務委託）',0,'時給1,800円（税別）実績払い'),
    ]
    for n,v,note in staff:
        d.append([n,v,'円/月',note])
    d.append([])                                       # row 28
    d.append(['【利用者数計画（月別）】','','',''])     # row 29
    d.append(['月','1年目','2年目','3年目'])            # row 30
    py1=[5,8,10,13,16,20,23,25,27,28,30,30]
    py2=[32,33,35,36,37,38,39,40,41,42,43,44]
    py3=[45,45,46,46,47,47,48,48,49,49,50,50]
    months=['12月','1月','2月','3月','4月','5月','6月','7月','8月','9月','10月','11月']
    for i,m in enumerate(months):
        d.append([m,py1[i],py2[i],py3[i]])             # rows 31-42
    d.append([])                                       # row 43
    d.append(['【月額固定費一覧（12月〜）】','','','']) # row 44
    d.append(['項目','月額','備考',''])                 # row 45
    fs = 46
    fixed = [
        ('家賃',190000,'本八幡'),('車両リース',17050,'ミライース84ヶ月'),
        ('ガソリン・駐車場',15000,''),('携帯レンタル5台',16500,'3,300×5'),
        ('タブレットレンタル5台',19250,'3,850×5'),('Wi-Fi',5000,''),
        ('カイポケ',27500,'税込'),('医療消耗品',8000,''),
        ('損害賠償保険',5000,'年額÷12'),('光熱費',10000,''),
        ('事務用品・雑費',10000,''),('社労士',18000,'かめい事務所'),
        ('Render（HP）',1100,'Starterプラン'),
    ]
    for n,v,note in fixed:
        d.append([n,v,note,''])
    fe = fs + len(fixed) - 1
    d.append(['固定費 合計',f'=SUM(B{fs}:B{fe})','',''])
    return d

# ════════════════════════════════════════════
# 準備期間
# ════════════════════════════════════════════
def build_prep():
    d=[]; r=0
    def sr(): return r+1
    d.append(['','','8月','','','9月','','','10月','','','11月','','','合計','','']); r+=1
    d.append(['区分','項目','予算','実績','差異','予算','実績','差異','予算','実績','差異','予算','実績','差異','予算','実績','差異']); r+=1

    def item(name,a,s,o,n):
        nonlocal r; row=sr()
        d.append(['',name,a,'',f'=C{row}-D{row}',s,'',f'=F{row}-G{row}',o,'',f'=I{row}-J{row}',n,'',f'=L{row}-M{row}',
                  f'=C{row}+F{row}+I{row}+L{row}',f'=D{row}+G{row}+J{row}+M{row}',f'=O{row}-P{row}']); r+=1; return row

    def subtot(label,s,e):
        nonlocal r; row=sr()
        d.append(['',label,f'=SUM(C{s}:C{e})',f'=SUM(D{s}:D{e})',f'=C{row}-D{row}',
                  f'=SUM(F{s}:F{e})',f'=SUM(G{s}:G{e})',f'=F{row}-G{row}',
                  f'=SUM(I{s}:I{e})',f'=SUM(J{s}:J{e})',f'=I{row}-J{row}',
                  f'=SUM(L{s}:L{e})',f'=SUM(M{s}:M{e})',f'=L{row}-M{row}',
                  f'=C{row}+F{row}+I{row}+L{row}',f'=D{row}+G{row}+J{row}+M{row}',f'=O{row}-P{row}']); r+=1; return row

    d.append(['【収入】']+['']*16); r+=1
    item('訪問看護 売上',0,0,0,0)
    rv=sr()
    d.append(['','収入 合計',f'=C{rv-1}',f'=D{rv-1}',f'=C{rv}-D{rv}',f'=F{rv-1}',f'=G{rv-1}',f'=F{rv}-G{rv}',
              f'=I{rv-1}',f'=J{rv-1}',f'=I{rv}-J{rv}',f'=L{rv-1}',f'=M{rv-1}',f'=L{rv}-M{rv}',
              f'=O{rv-1}',f'=P{rv-1}',f'=O{rv}-P{rv}']); r+=1

    d.append(['【初期設備投資】']+['']*16); r+=1
    es=sr()
    item('法人設立関連費',100000,0,0,0)
    item('敷金（2ヶ月分）',0,380000,0,0)
    item('礼金（1ヶ月分）',0,190000,0,0)
    item('仲介手数料',0,230000,0,0)
    item('内装・設備工事',0,300000,0,0)
    item('駐車場・駐輪場（初期）',0,60000,0,0)
    item('電動自転車（4台）',0,600000,0,0)
    item('プリンター・複合機',0,50000,0,0)
    item('ユニフォーム・ポロシャツ',0,50000,0,0)
    item('看護バッグ（3セット）',0,30000,0,0)
    item('事務家具',0,80000,0,0)
    item('医療機器',0,100000,0,0)
    item('医療消耗品（初期在庫）',0,50000,0,0)
    item('求人広告費',0,100000,0,0)
    item('電子カルテ導入',0,0,150000,0)
    item('レセプトPC・専用回線',0,0,550000,0)
    item('名刺・パンフレット',0,0,50000,0)
    item('看板・サイン',0,0,50000,0)
    item('損害賠償保険（年額）',0,0,100000,0)
    item('各種届出・登録費',0,0,20000,0)
    item('予備費',0,0,200000,0)
    ee=sr()-1
    et=subtot('設備投資 小計',es,ee)

    d.append(['【運営経費】']+['']*16); r+=1
    os_=sr()
    item('家賃',0,190000,190000,190000)
    item('運営費（光熱・消耗品等）',0,60000,60000,60000)
    item('Wi-Fi',0,0,5000,5000)
    item('車両リース（ミライース1台）',0,0,17050,17050)
    item('ガソリン・駐車場',0,0,15000,15000)
    item('携帯レンタル（5台×3,300円）',0,0,0,16500)
    item('タブレットレンタル（5台×3,850円）',0,0,0,19250)
    item('社労士（かめい事務所）',0,18000,18000,18000)
    item('ビジケア開業サポート',132000,99000,99000,0)
    oe=sr()-1
    ot=subtot('運営経費 小計',os_,oe)

    d.append(['【人件費】']+['']*16); r+=1
    hs=sr()
    item('金井さん（立ち上げサポート）',60000,0,0,0)
    item('嶋田さん（業務委託）',0,0,0,0)
    item('滝田さん（作業）',21600,21600,21600,60000)
    item('三宅さん（営業委託）',0,0,0,50000)
    he=sr()-1
    ht=subtot('人件費 小計',hs,he)

    s=sr()
    d.append(['【支出 合計】','',f'=C{et}+C{ot}+C{ht}',f'=D{et}+D{ot}+D{ht}',f'=C{s}-D{s}',
              f'=F{et}+F{ot}+F{ht}',f'=G{et}+G{ot}+G{ht}',f'=F{s}-G{s}',
              f'=I{et}+I{ot}+I{ht}',f'=J{et}+J{ot}+J{ht}',f'=I{s}-J{s}',
              f'=L{et}+L{ot}+L{ht}',f'=M{et}+M{ot}+M{ht}',f'=L{s}-M{s}',
              f'=C{s}+F{s}+I{s}+L{s}',f'=D{s}+G{s}+J{s}+M{s}',f'=O{s}-P{s}'])
    ext=s; r+=1

    s=sr()
    d.append(['【月次 収支】','',f'=C{rv}-C{ext}',f'=D{rv}-D{ext}',f'=C{s}-D{s}',
              f'=F{rv}-F{ext}',f'=G{rv}-G{ext}',f'=F{s}-G{s}',
              f'=I{rv}-I{ext}',f'=J{rv}-J{ext}',f'=I{s}-J{s}',
              f'=L{rv}-L{ext}',f'=M{rv}-M{ext}',f'=L{s}-M{s}',
              f'=C{s}+F{s}+I{s}+L{s}',f'=D{s}+G{s}+J{s}+M{s}',f'=O{s}-P{s}'])
    mpl=s; r+=1

    s=sr()
    d.append(['【累計 収支】','',f'=C{mpl}',f'=D{mpl}','',
              f'=C{s}+F{mpl}',f'=D{s}+G{mpl}','',
              f'=F{s}+I{mpl}',f'=G{s}+J{mpl}','',
              f'=I{s}+L{mpl}',f'=J{s}+M{mpl}','',
              f'=L{s}',f'=M{s}','']); r+=1

    return d, mpl, rv, ext

# ════════════════════════════════════════════
# 年次シート（利用者数・売上は前提条件タブ参照）
# ════════════════════════════════════════════
def build_year(year_idx, personnel, fixed, prev_sheet, prev_cum_row):
    d=[]; r=0
    def sr(): return r+1
    pcol = PCOLS[year_idx]
    pref = "'前提条件'"
    ml=['12月','1月','2月','3月','4月','5月','6月','7月','8月','9月','10月','11月']

    h1=['','']
    for m in ml: h1+=[m,'','']
    h1+=['年計','','']; d.append(h1); r+=1
    h2=['区分','項目']
    for _ in range(13): h2+=['予算','実績','差異']
    d.append(h2); r+=1

    # 利用者数（前提条件タブを参照 → 前提条件で変更すれば自動反映）
    r3=['','利用者数（人）']
    for i in range(12): r3+=[f"={pref}!{pcol}{PAT_START+i}",'','']
    r3+=['','','']; d.append(r3); r+=1

    # 収入（= 利用者数 × 報酬単価内訳の合計）
    d.append(['【収入】']+['']*40); r+=1
    rs=sr()
    rd=['','訪問看護 売上']
    for i in range(12):
        rd+=[f"={bc(i)}3*{pref}!{REV_CELL}",'',f'={bc(i)}{rs}-{ac(i)}{rs}']
    bsum='+'.join([f'{bc(i)}{rs}' for i in range(12)])
    asum='+'.join([f'{ac(i)}{rs}' for i in range(12)])
    rd+=[f'={bsum}',f'={asum}',f'={YB}{rs}-{YA}{rs}']
    d.append(rd); r+=1

    rvt=sr()
    rt=['','収入 合計']
    for i in range(12): rt+=[f'={bc(i)}{rs}',f'={ac(i)}{rs}',f'={bc(i)}{rvt}-{ac(i)}{rvt}']
    rt+=[f'={YB}{rs}',f'={YA}{rs}',f'={YB}{rvt}-{YA}{rvt}']; d.append(rt); r+=1

    # 人件費
    d.append(['【人件費】']+['']*40); r+=1
    hstart=sr()
    for name,vals in personnel:
        s=sr(); rd=['',name]
        for i,v in enumerate(vals): rd+=[v,'',f'={bc(i)}{s}-{ac(i)}{s}']
        bsum='+'.join([f'{bc(i)}{s}' for i in range(12)])
        asum='+'.join([f'{ac(i)}{s}' for i in range(12)])
        rd+=[f'={bsum}',f'={asum}',f'={YB}{s}-{YA}{s}']; d.append(rd); r+=1
    hend=sr()-1
    hts=sr()
    hsub=['','人件費 小計']
    for i in range(12):
        hsub+=[f'=SUM({bc(i)}{hstart}:{bc(i)}{hend})',f'=SUM({ac(i)}{hstart}:{ac(i)}{hend})',f'={bc(i)}{hts}-{ac(i)}{hts}']
    hsub+=[f'=SUM({YB}{hstart}:{YB}{hend})',f'=SUM({YA}{hstart}:{YA}{hend})',f'={YB}{hts}-{YA}{hts}']
    d.append(hsub); r+=1

    # 固定費
    d.append(['【固定費】']+['']*40); r+=1
    fstart=sr()
    for name,vals in fixed:
        s=sr(); rd=['',name]
        for i,v in enumerate(vals): rd+=[v,'',f'={bc(i)}{s}-{ac(i)}{s}']
        bsum='+'.join([f'{bc(i)}{s}' for i in range(12)])
        asum='+'.join([f'{ac(i)}{s}' for i in range(12)])
        rd+=[f'={bsum}',f'={asum}',f'={YB}{s}-{YA}{s}']; d.append(rd); r+=1
    fend=sr()-1
    fts=sr()
    fsub=['','固定費 小計']
    for i in range(12):
        fsub+=[f'=SUM({bc(i)}{fstart}:{bc(i)}{fend})',f'=SUM({ac(i)}{fstart}:{ac(i)}{fend})',f'={bc(i)}{fts}-{ac(i)}{fts}']
    fsub+=[f'=SUM({YB}{fstart}:{YB}{fend})',f'=SUM({YA}{fstart}:{YA}{fend})',f'={YB}{fts}-{YA}{fts}']
    d.append(fsub); r+=1

    # 支出合計
    exs=sr()
    ed=['【支出 合計】','']
    for i in range(12):
        ed+=[f'={bc(i)}{hts}+{bc(i)}{fts}',f'={ac(i)}{hts}+{ac(i)}{fts}',f'={bc(i)}{exs}-{ac(i)}{exs}']
    ed+=[f'={YB}{hts}+{YB}{fts}',f'={YA}{hts}+{YA}{fts}',f'={YB}{exs}-{YA}{exs}']
    d.append(ed); r+=1

    # 月次損益
    pls=sr()
    pd=['【月次 損益】','']
    for i in range(12):
        pd+=[f'={bc(i)}{rvt}-{bc(i)}{exs}',f'={ac(i)}{rvt}-{ac(i)}{exs}',f'={bc(i)}{pls}-{ac(i)}{pls}']
    pd+=[f'={YB}{rvt}-{YB}{exs}',f'={YA}{rvt}-{YA}{exs}',f'={YB}{pls}-{YA}{pls}']
    d.append(pd); r+=1

    # 累計損益
    cums=sr()
    pref2=f"'{prev_sheet}'"
    if '準備期間' in prev_sheet:
        pcb=f'{pref2}!O{prev_cum_row}'; pca=f'{pref2}!P{prev_cum_row}'
    else:
        pcb=f'{pref2}!{bc(11)}{prev_cum_row}'; pca=f'{pref2}!{ac(11)}{prev_cum_row}'
    cd=['【累計 損益】','（通期）']
    for i in range(12):
        if i==0:
            cd+=[f'={pcb}+{bc(0)}{pls}',f'=IF({pca}="","",{pca}+{ac(0)}{pls})','']
        else:
            cd+=[f'={bc(i-1)}{cums}+{bc(i)}{pls}',f'=IF({ac(i-1)}{cums}="","",{ac(i-1)}{cums}+{ac(i)}{pls})','']
    cd+=['','','']; d.append(cd); r+=1

    return d, pls, cums, rvt, exs

# ════════════════════════════════════════════
# 月別キャッシュフロー
# ════════════════════════════════════════════
def build_monthly_cf(prep_rv, prep_ext, prep_mpl, y1_pls, y1_rvt, y1_exs, y2_pls, y2_rvt, y2_exs, y3_pls, y3_rvt, y3_exs):
    d=[]
    d.append(['月別キャッシュフロー','','','','','','',''])
    d.append(['月','収入(予算)','支出(予算)','月次CF(予算)','期首残高(予算)','期末残高(予算)','収入(実績)','支出(実績)','月次CF(実績)','期首残高(実績)','期末残高(実績)'])

    pref="'準備期間（8〜11月）'"; y1ref="'1年目（12〜11月）'"; y2ref="'2年目'"; y3ref="'3年目'"
    prep_cols=['C','F','I','L']
    r=2
    all_months = []
    for i,m in enumerate(['2026/8','2026/9','2026/10','2026/11']):
        col_b=prep_cols[i]; col_a=chr(ord(col_b)+1)
        all_months.append((m,f'{pref}!{col_b}{prep_rv}',f'{pref}!{col_b}{prep_ext}',f'{pref}!{col_a}{prep_rv}',f'{pref}!{col_a}{prep_ext}'))
    for i,m in enumerate(['2026/12','2027/1','2027/2','2027/3','2027/4','2027/5','2027/6','2027/7','2027/8','2027/9','2027/10','2027/11']):
        all_months.append((m,f'{y1ref}!{bc(i)}{y1_rvt}',f'{y1ref}!{bc(i)}{y1_exs}',f'{y1ref}!{ac(i)}{y1_rvt}',f'{y1ref}!{ac(i)}{y1_exs}'))
    for i,m in enumerate(['2027/12','2028/1','2028/2','2028/3','2028/4','2028/5','2028/6','2028/7','2028/8','2028/9','2028/10','2028/11']):
        all_months.append((m,f'{y2ref}!{bc(i)}{y2_rvt}',f'{y2ref}!{bc(i)}{y2_exs}',f'{y2ref}!{ac(i)}{y2_rvt}',f'{y2ref}!{ac(i)}{y2_exs}'))
    for i,m in enumerate(['2028/12','2029/1','2029/2','2029/3','2029/4','2029/5','2029/6','2029/7','2029/8','2029/9','2029/10','2029/11']):
        all_months.append((m,f'{y3ref}!{bc(i)}{y3_rvt}',f'{y3ref}!{bc(i)}{y3_exs}',f'{y3ref}!{ac(i)}{y3_rvt}',f'{y3ref}!{ac(i)}{y3_exs}'))

    for idx,(m,rev_b,exp_b,rev_a,exp_a) in enumerate(all_months):
        s=r+1+idx
        if idx==0:
            d.append([m,f'={rev_b}',f'={exp_b}',f'=B{s}-C{s}',6000000,f'=E{s}+D{s}',
                       f'={rev_a}',f'={exp_a}',f'=G{s}-H{s}',6000000,f'=J{s}+I{s}'])
        else:
            d.append([m,f'={rev_b}',f'={exp_b}',f'=B{s}-C{s}',f'=F{s-1}',f'=E{s}+D{s}',
                       f'={rev_a}',f'={exp_a}',f'=G{s}-H{s}',f'=K{s-1}',f'=J{s}+I{s}'])

    total_row = r+1+len(all_months)
    d.append([])
    d.append(['【資金情報】'])
    d.append(['現在の手元資金',6000000,'','','※まだ誰にも支払いなし'])
    d.append(['公庫融資（申請中）',10000000])
    d.append(['輝兆借入',5000000,'','','無利息・返済期限なし'])
    d.append(['融資実行後 手元資金',f'=B{total_row+3}+B{total_row+4}+B{total_row+5}'])
    return d

# ════════════════════════════════════════════
# 月別損益分岐（利用者数は前提条件タブ参照）
# ════════════════════════════════════════════
def build_monthly_bep(prep_rv, prep_ext, y1_rvt, y1_exs, y2_rvt, y2_exs, y3_rvt, y3_exs):
    d=[]; ref="'前提条件'"
    d.append(['月別 損益分岐分析'])
    d.append([])
    d.append(['【月次固定費内訳（12月〜）】','金額/月'])
    fix = [
        ('管理者（リュウナ）社保込み',517500),('正社員1名 社保込み',402500),
        ('契約社員1名 社保込み',330000),('滝田さん（作業+訪問）',96000),
        ('家賃',190000),('車両リース',17050),('ガソリン・駐車場',15000),
        ('携帯レンタル5台',16500),('タブレットレンタル5台',19250),
        ('Wi-Fi',5000),('カイポケ',27500),('医療消耗品',8000),
        ('損害賠償保険',5000),('光熱費',10000),('事務用品・雑費',10000),
        ('社労士',18000),('Render',1100),
    ]
    fs=4; r=3
    for name,val in fix:
        d.append([name,val]); r+=1
    fe=r
    d.append(['月次固定費 合計',f'=SUM(B{fs}:B{fe})']); r+=1
    ft_row=r+1

    d.append([]); r+=1
    d.append([f'1利用者あたり月売上',f"={ref}!{REV_CELL}"]); r+=1
    rev_row=r+1
    d.append(['変動費/利用者/月（パート概算）',3000]); r+=1
    var_row=r+1
    d.append([]); r+=1
    d.append(['損益分岐 利用者数',f'=ROUNDUP(B{ft_row}/(B{rev_row}-B{var_row}),0)','人/月']); r+=1
    bep_row=r+1
    d.append(['損益分岐 月売上',f'=B{bep_row}*B{rev_row}','円/月']); r+=1

    d.append([]); r+=1
    d.append(['【月別 実績 vs 損益分岐】']); r+=1
    d.append(['月','利用者数(予算)','売上(予算)','固定費','変動費','月次損益','BEP利用者数','BEP達成']); r+=1

    y1ref="'1年目（12〜11月）'"; y2ref="'2年目'"; y3ref="'3年目'"
    months_y1=['2026/12','2027/1','2027/2','2027/3','2027/4','2027/5','2027/6','2027/7','2027/8','2027/9','2027/10','2027/11']
    months_y2=['2027/12','2028/1','2028/2','2028/3','2028/4','2028/5','2028/6','2028/7','2028/8','2028/9','2028/10','2028/11']
    months_y3=['2028/12','2029/1','2029/2','2029/3','2029/4','2029/5','2029/6','2029/7','2029/8','2029/9','2029/10','2029/11']

    for yr_months, yr_pcol, yr_ref, yr_rvt, yr_exs in [
        (months_y1, 'B', y1ref, y1_rvt, y1_exs),
        (months_y2, 'C', y2ref, y2_rvt, y2_exs),
        (months_y3, 'D', y3ref, y3_rvt, y3_exs),
    ]:
        for i,m in enumerate(yr_months):
            s=r+1
            pat_ref = f"={ref}!{yr_pcol}{PAT_START+i}"
            d.append([m, pat_ref, f'=B{s}*B{rev_row}', f'=B{ft_row}', f'=B{s}*B{var_row}',
                       f'=C{s}-D{s}-E{s}', f'=B{bep_row}',
                       f'=IF(B{s}>=G{s},"○","×")']); r+=1

    return d


# ════════════════════════════════════════════
# 書式ヘルパー
# ════════════════════════════════════════════
def build_fmt_reqs(sheet_id, data, max_col):
    reqs=[]; pl_cum_rows=[]; border_rows=[]
    for i,row in enumerate(data):
        if not row: continue
        c0=str(row[0]) if row[0] else ''
        c1=str(row[1]) if len(row)>1 and row[1] else ''
        bg=None; bold=False
        if c0.startswith('【収入'):
            bg=CLR['cat_inc']; bold=True
        elif any(c0.startswith(p) for p in ['【初期','【人件','【固定','【運営','【月次固定','【スタッフ']):
            bg=CLR['cat_exp']; bold=True
        elif c0.startswith('【支出'):
            bg=CLR['tot_exp']; bold=True; border_rows.append(i)
        elif c0.startswith('【月次') and any(k in c0 for k in ['損益','収支','CF']):
            bg=CLR['pl']; bold=True; pl_cum_rows.append(i); border_rows.append(i)
        elif c0.startswith('【累計'):
            bg=CLR['cum']; bold=True; pl_cum_rows.append(i); border_rows.append(i)
        elif c0.startswith('【資金'):
            bg=CLR['info']; bold=True
        elif c0.startswith('【月別') or c0.startswith('【利用者数') or c0.startswith('【売上') or c0.startswith('【オンコール') or c0.startswith('【人員'):
            bg=CLR['info']; bold=True
        elif c0.startswith('【月額固定'):
            bg=CLR['cat_exp']; bold=True
        elif '合計' in c1 and '収入' in c1:
            bg=CLR['tot_inc']; bold=True
        elif '小計' in c1 or ('合計' in c1 and c1!=''):
            bg=CLR['subtot']; bold=True
        elif '利用者数' in c1:
            bg=CLR['patient']
        elif '損益分岐' in c0 and '利用者' in c0:
            bg=CLR['tot_inc']; bold=True
        if bg:
            reqs.append({'repeatCell':{'range':{'sheetId':sheet_id,'startRowIndex':i,'endRowIndex':i+1,
                'startColumnIndex':0,'endColumnIndex':max_col},
                'cell':{'userEnteredFormat':{'backgroundColor':bg,'textFormat':{'bold':bold}}},
                'fields':'userEnteredFormat(backgroundColor,textFormat.bold)'}})
    for ri in pl_cum_rows:
        reqs.append({'addConditionalFormatRule':{'rule':{
            'ranges':[{'sheetId':sheet_id,'startRowIndex':ri,'endRowIndex':ri+1,'startColumnIndex':2,'endColumnIndex':max_col}],
            'booleanRule':{'condition':{'type':'NUMBER_LESS','values':[{'userEnteredValue':'0'}]},
                'format':{'textFormat':{'foregroundColor':{'red':0.8,'green':0.13,'blue':0.13},'bold':True}}}
        },'index':0}})
    bdr={'style':'SOLID_MEDIUM','colorStyle':{'rgbColor':{'red':0.3,'green':0.3,'blue':0.3}}}
    for ri in border_rows:
        reqs.append({'updateBorders':{'range':{'sheetId':sheet_id,'startRowIndex':ri,'endRowIndex':ri+1,
            'startColumnIndex':0,'endColumnIndex':max_col},'top':bdr}})
    return reqs


# ════════════════════════════════════════════
# メイン
# ════════════════════════════════════════════
def create_spreadsheet():
    svc = get_service()

    body = {
        'properties':{'title':'収支計画書 — 合同会社あゆみ（訪問看護ステーション いっぽ）'},
        'sheets':[
            {'properties':{'title':'前提条件','sheetId':6}},
            {'properties':{'title':'報酬単価内訳','sheetId':7}},
            {'properties':{'title':'準備期間（8〜11月）','sheetId':0}},
            {'properties':{'title':'1年目（12〜11月）','sheetId':1}},
            {'properties':{'title':'2年目','sheetId':2}},
            {'properties':{'title':'3年目','sheetId':3}},
            {'properties':{'title':'月別キャッシュフロー','sheetId':4}},
            {'properties':{'title':'月別損益分岐','sheetId':5}},
        ]
    }
    res = svc.spreadsheets().create(body=body).execute()
    sid = res['spreadsheetId']
    print(f"作成: https://docs.google.com/spreadsheets/d/{sid}")

    def write(sheet, data):
        svc.spreadsheets().values().update(
            spreadsheetId=sid, range=f'{sheet}!A1',
            valueInputOption='USER_ENTERED', body={'values':data}
        ).execute()
        print(f"  {sheet}")

    # ── 前提条件・報酬単価内訳（先に書く＝他タブから参照されるため） ──
    assumptions_d = build_assumptions()
    write('前提条件', assumptions_d)
    revenue_d = build_revenue_detail()
    write('報酬単価内訳', revenue_d)

    # ── 準備期間 ──
    prep_d, prep_mpl, prep_rv, prep_ext = build_prep()
    write('準備期間（8〜11月）', prep_d)

    # ── オンコール出動手当（利用者数連動の数式） ──
    pref = "'前提条件'"
    oncall = ('オンコール出動手当', [f"=ROUND({bc(i)}3*{pref}!{OC_CELL},0)" for i in range(12)])

    # ── 1年目 ──
    pers_y1 = [
        ('管理者（リュウナ）',     [517500]*12),
        ('正社員1名',             [402500]*12),
        ('契約社員1名',           [330000]*12),
        ('滝田さん（作業+訪問）',  [96000]*12),
        ('パート（2名・変動）',    [0,0,0,36000,54000,72000,90000,90000,90000,90000,108000,108000]),
        ('三宅さん（営業委託）',   [50000,50000,50000,50000,50000,0,0,0,0,0,0,0]),
        ('嶋田さん（業務委託）',   [0]*12),
        oncall,
    ]
    fix_y1 = [
        ('家賃',                   [190000]*12),
        ('車両リース（ミライース）', [17050]*12),
        ('ガソリン・駐車場',        [15000]*12),
        ('携帯レンタル（5台）',     [16500]*12),
        ('タブレットレンタル（5台）',[19250]*12),
        ('Wi-Fi',                  [5000]*12),
        ('カイポケ',               [27500]*12),
        ('医療消耗品',             [8000]*12),
        ('損害賠償保険',           [5000]*12),
        ('光熱費',                 [10000]*12),
        ('事務用品・雑費',         [10000]*12),
        ('社労士',                 [18000]*12),
        ('Render（HP）',           [1100]*12),
    ]
    y1_d,y1_pls,y1_cum,y1_rvt,y1_exs = build_year(0,pers_y1,fix_y1,'準備期間（8〜11月）',prep_mpl)
    write('1年目（12〜11月）', y1_d)

    # ── 2年目 ──
    pers_y2 = [
        ('管理者（リュウナ）',  [517500]*12),
        ('正社員1名',          [402500]*12),
        ('正社員2名目（転換）', [402500]*12),
        ('滝田さん',           [96000]*12),
        ('パート（2名・増）',   [126000,126000,144000,144000,162000,162000,162000,180000,180000,180000,198000,198000]),
        ('嶋田さん（業務委託）',[0]*12),
        oncall,
    ]
    fix_y2 = [
        ('家賃',                [190000]*12),
        ('車両リース',          [17050]*12),
        ('ガソリン・駐車場',    [15000]*12),
        ('携帯レンタル（5台）', [16500]*12),
        ('タブレットレンタル',  [19250]*12),
        ('Wi-Fi',              [5000]*12),
        ('カイポケ',           [27500]*12),
        ('医療消耗品',         [8000]*12),
        ('損害賠償保険',       [5000]*12),
        ('光熱費',             [10000]*12),
        ('事務用品・雑費',     [10000]*12),
        ('社労士',             [18000]*12),
        ('Render',             [1100]*12),
        ('融資返済（公庫7年@2%）',[130000]*12),
    ]
    y2_d,y2_pls,y2_cum,y2_rvt,y2_exs = build_year(1,pers_y2,fix_y2,'1年目（12〜11月）',y1_cum)
    write('2年目', y2_d)

    # ── 3年目 ──
    pers_y3 = [
        ('管理者',              [517500]*12),
        ('正社員（2名）',       [805000]*12),
        ('正社員3名目（追加）', [402500]*12),
        ('滝田さん',            [96000]*12),
        ('パート（3名・増）',    [216000,216000,234000,234000,252000,252000,270000,270000,288000,288000,306000,306000]),
        ('嶋田さん（業務委託）', [0]*12),
        oncall,
    ]
    fix_y3 = [
        ('家賃',            [190000]*12),
        ('車両リース',      [17050]*12),
        ('ガソリン・駐車場',[15000]*12),
        ('携帯レンタル',    [16500]*12),
        ('タブレットレンタル',[19250]*12),
        ('Wi-Fi',          [5000]*12),
        ('カイポケ',       [27500]*12),
        ('医療消耗品',     [8000]*12),
        ('損害賠償保険',   [5000]*12),
        ('光熱費',         [10000]*12),
        ('事務用品・雑費', [10000]*12),
        ('社労士',         [18000]*12),
        ('Render',         [1100]*12),
        ('融資返済',       [130000]*12),
    ]
    y3_d,y3_pls,y3_cum,y3_rvt,y3_exs = build_year(2,pers_y3,fix_y3,'2年目',y2_cum)
    write('3年目', y3_d)

    # ── 月別キャッシュフロー ──
    cf_d = build_monthly_cf(prep_rv,prep_ext,prep_mpl, y1_pls,y1_rvt,y1_exs, y2_pls,y2_rvt,y2_exs, y3_pls,y3_rvt,y3_exs)
    write('月別キャッシュフロー', cf_d)

    # ── 月別損益分岐 ──
    bep_d = build_monthly_bep(prep_rv,prep_ext, y1_rvt,y1_exs, y2_rvt,y2_exs, y3_rvt,y3_exs)
    write('月別損益分岐', bep_d)

    # ════════════════════════════════════════
    # 書式設定
    # ════════════════════════════════════════
    reqs = []
    sheets_data = [
        (6, assumptions_d, 4),   # 前提条件
        (7, revenue_d, 4),       # 報酬単価内訳
        (0, prep_d, 17),         # 準備期間
        (1, y1_d, 41),           # 1年目
        (2, y2_d, 41),           # 2年目
        (3, y3_d, 41),           # 3年目
        (4, cf_d, 11),           # CF
        (5, bep_d, 8),           # BEP
    ]
    for s_id, s_data, mc in sheets_data:
        nr = len(s_data)
        # ヘッダー行
        hr = 1 if s_id in [6,7] else 2
        reqs.append({'repeatCell':{'range':{'sheetId':s_id,'startRowIndex':0,'endRowIndex':hr},
            'cell':{'userEnteredFormat':{'backgroundColor':CLR['hdr'],
                'textFormat':{'foregroundColor':CLR['white'],'bold':True,'fontSize':11},
                'horizontalAlignment':'CENTER'}},
            'fields':'userEnteredFormat(backgroundColor,textFormat,horizontalAlignment)'}})
        # 数値フォーマット
        reqs.append({'repeatCell':{'range':{'sheetId':s_id,'startRowIndex':1,'endRowIndex':nr,
            'startColumnIndex':1,'endColumnIndex':mc},
            'cell':{'userEnteredFormat':{'numberFormat':{'type':'NUMBER','pattern':'#,##0'}}},
            'fields':'userEnteredFormat.numberFormat'}})
        # 列幅
        if s_id in [0,1,2,3]:
            reqs.append({'updateDimensionProperties':{'range':{'sheetId':s_id,'dimension':'COLUMNS','startIndex':0,'endIndex':1},
                'properties':{'pixelSize':110},'fields':'pixelSize'}})
            reqs.append({'updateDimensionProperties':{'range':{'sheetId':s_id,'dimension':'COLUMNS','startIndex':1,'endIndex':2},
                'properties':{'pixelSize':210},'fields':'pixelSize'}})
        elif s_id == 4:
            reqs.append({'updateDimensionProperties':{'range':{'sheetId':s_id,'dimension':'COLUMNS','startIndex':0,'endIndex':1},
                'properties':{'pixelSize':100},'fields':'pixelSize'}})
            for ci in range(1,11):
                reqs.append({'updateDimensionProperties':{'range':{'sheetId':s_id,'dimension':'COLUMNS','startIndex':ci,'endIndex':ci+1},
                    'properties':{'pixelSize':120},'fields':'pixelSize'}})
        elif s_id == 5:
            reqs.append({'updateDimensionProperties':{'range':{'sheetId':s_id,'dimension':'COLUMNS','startIndex':0,'endIndex':1},
                'properties':{'pixelSize':200},'fields':'pixelSize'}})
            reqs.append({'updateDimensionProperties':{'range':{'sheetId':s_id,'dimension':'COLUMNS','startIndex':1,'endIndex':8},
                'properties':{'pixelSize':120},'fields':'pixelSize'}})
        elif s_id in [6,7]:
            reqs.append({'updateDimensionProperties':{'range':{'sheetId':s_id,'dimension':'COLUMNS','startIndex':0,'endIndex':1},
                'properties':{'pixelSize':250},'fields':'pixelSize'}})
            reqs.append({'updateDimensionProperties':{'range':{'sheetId':s_id,'dimension':'COLUMNS','startIndex':1,'endIndex':2},
                'properties':{'pixelSize':150},'fields':'pixelSize'}})
            reqs.append({'updateDimensionProperties':{'range':{'sheetId':s_id,'dimension':'COLUMNS','startIndex':2,'endIndex':4},
                'properties':{'pixelSize':200},'fields':'pixelSize'}})
        # フリーズ
        if s_id in [0,1,2,3]:
            reqs.append({'updateSheetProperties':{'properties':{'sheetId':s_id,
                'gridProperties':{'frozenRowCount':2,'frozenColumnCount':2}},
                'fields':'gridProperties.frozenRowCount,gridProperties.frozenColumnCount'}})
        elif s_id in [4,5]:
            reqs.append({'updateSheetProperties':{'properties':{'sheetId':s_id,
                'gridProperties':{'frozenRowCount':2,'frozenColumnCount':1}},
                'fields':'gridProperties.frozenRowCount,gridProperties.frozenColumnCount'}})
        # カテゴリ色付け
        reqs.extend(build_fmt_reqs(s_id, s_data, mc))

    # ── CF: 期末残高の負値を赤 ──
    cf_data_rows = len(cf_d) - 6
    for col_idx in [5, 10]:
        reqs.append({'addConditionalFormatRule':{'rule':{
            'ranges':[{'sheetId':4,'startRowIndex':2,'endRowIndex':cf_data_rows,'startColumnIndex':col_idx,'endColumnIndex':col_idx+1}],
            'booleanRule':{'condition':{'type':'NUMBER_LESS','values':[{'userEnteredValue':'0'}]},
                'format':{'backgroundColor':{'red':0.96,'green':0.80,'blue':0.80},
                          'textFormat':{'foregroundColor':{'red':0.7,'green':0.1,'blue':0.1},'bold':True}}}
        },'index':0}})

    # ── BEP: ○=緑 ×=赤 ──
    bep_ms = None
    for i,row in enumerate(bep_d):
        if row and len(row)>1 and row[0]=='月' and '利用者' in str(row[1]):
            bep_ms = i + 1
            reqs.append({'repeatCell':{'range':{'sheetId':5,'startRowIndex':i,'endRowIndex':i+1,
                'startColumnIndex':0,'endColumnIndex':8},
                'cell':{'userEnteredFormat':{'backgroundColor':CLR['hdr'],
                    'textFormat':{'foregroundColor':CLR['white'],'bold':True,'fontSize':10},
                    'horizontalAlignment':'CENTER'}},
                'fields':'userEnteredFormat(backgroundColor,textFormat,horizontalAlignment)'}})
            break
    if bep_ms:
        be = len(bep_d)
        reqs.append({'addConditionalFormatRule':{'rule':{
            'ranges':[{'sheetId':5,'startRowIndex':bep_ms,'endRowIndex':be,'startColumnIndex':7,'endColumnIndex':8}],
            'booleanRule':{'condition':{'type':'TEXT_EQ','values':[{'userEnteredValue':'○'}]},
                'format':{'backgroundColor':{'red':0.78,'green':0.90,'blue':0.79},'textFormat':{'bold':True}}}
        },'index':0}})
        reqs.append({'addConditionalFormatRule':{'rule':{
            'ranges':[{'sheetId':5,'startRowIndex':bep_ms,'endRowIndex':be,'startColumnIndex':7,'endColumnIndex':8}],
            'booleanRule':{'condition':{'type':'TEXT_EQ','values':[{'userEnteredValue':'×'}]},
                'format':{'backgroundColor':{'red':0.96,'green':0.80,'blue':0.80},'textFormat':{'bold':True}}}
        },'index':0}})
        reqs.append({'addConditionalFormatRule':{'rule':{
            'ranges':[{'sheetId':5,'startRowIndex':bep_ms,'endRowIndex':be,'startColumnIndex':5,'endColumnIndex':6}],
            'booleanRule':{'condition':{'type':'NUMBER_LESS','values':[{'userEnteredValue':'0'}]},
                'format':{'textFormat':{'foregroundColor':{'red':0.8,'green':0.13,'blue':0.13},'bold':True}}}
        },'index':0}})

    # ── 報酬単価内訳: ヘッダー行追加 ──
    for i,row in enumerate(revenue_d):
        if row and row[0]=='項目' and len(row)>1 and '単価' in str(row[1]):
            reqs.append({'repeatCell':{'range':{'sheetId':7,'startRowIndex':i,'endRowIndex':i+1,
                'startColumnIndex':0,'endColumnIndex':4},
                'cell':{'userEnteredFormat':{'backgroundColor':CLR['hdr'],
                    'textFormat':{'foregroundColor':CLR['white'],'bold':True},
                    'horizontalAlignment':'CENTER'}},
                'fields':'userEnteredFormat(backgroundColor,textFormat,horizontalAlignment)'}})
            break
    # 合計行を緑に
    for i,row in enumerate(revenue_d):
        if row and '合計' in str(row[0]):
            reqs.append({'repeatCell':{'range':{'sheetId':7,'startRowIndex':i,'endRowIndex':i+1,
                'startColumnIndex':0,'endColumnIndex':4},
                'cell':{'userEnteredFormat':{'backgroundColor':CLR['tot_inc'],'textFormat':{'bold':True}}},
                'fields':'userEnteredFormat(backgroundColor,textFormat.bold)'}})

    # ── 前提条件: セクションヘッダー行にヘッダー色 ──
    for i,row in enumerate(assumptions_d):
        if row and len(row)>1 and row[0] in ['利用者数','常勤換算','月','項目']:
            if str(row[1]) in ['1年目','常勤換算','月額','月額コスト']:
                reqs.append({'repeatCell':{'range':{'sheetId':6,'startRowIndex':i,'endRowIndex':i+1,
                    'startColumnIndex':0,'endColumnIndex':4},
                    'cell':{'userEnteredFormat':{'backgroundColor':CLR['hdr'],
                        'textFormat':{'foregroundColor':CLR['white'],'bold':True},
                        'horizontalAlignment':'CENTER'}},
                    'fields':'userEnteredFormat(backgroundColor,textFormat,horizontalAlignment)'}})

    svc.spreadsheets().batchUpdate(spreadsheetId=sid,body={'requests':reqs}).execute()
    print("書式設定完了")

    url = f'https://docs.google.com/spreadsheets/d/{sid}'
    print(f"\n完成: {url}")
    return url

if __name__=='__main__':
    create_spreadsheet()
