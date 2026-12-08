#!/usr/bin/env python3
"""業務委託契約書 & 覚書 Word生成スクリプト（XML直接構築 — 三宅契約書と同一フォーマット）"""

import zipfile
import os

OUT_DIR = os.path.dirname(os.path.abspath(__file__))

# ── Word XML 共通テンプレート ──────────────────────────

CONTENT_TYPES = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="xml" ContentType="application/xml"/>
  <Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>
  <Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>
</Types>'''

RELS = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>
</Relationships>'''

WORD_RELS = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>
</Relationships>'''

STYLES = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
  <w:style w:type="paragraph" w:styleId="Title">
    <w:name w:val="Title"/>
    <w:pPr><w:jc w:val="center"/><w:spacing w:after="200"/></w:pPr>
    <w:rPr>
      <w:rFonts w:eastAsia="游ゴシック" w:ascii="游ゴシック" w:hAnsi="游ゴシック"/>
      <w:b/><w:sz w:val="32"/>
    </w:rPr>
  </w:style>
  <w:style w:type="paragraph" w:styleId="Heading">
    <w:name w:val="Heading"/>
    <w:pPr><w:spacing w:before="240" w:after="80"/><w:keepNext/></w:pPr>
    <w:rPr>
      <w:rFonts w:eastAsia="游ゴシック" w:ascii="游ゴシック" w:hAnsi="游ゴシック"/>
      <w:b/><w:sz w:val="24"/>
    </w:rPr>
  </w:style>
  <w:style w:type="paragraph" w:default="1" w:styleId="Normal">
    <w:name w:val="Normal"/>
    <w:pPr><w:spacing w:line="360" w:lineRule="auto"/></w:pPr>
    <w:rPr>
      <w:rFonts w:eastAsia="游明朝" w:ascii="游明朝" w:hAnsi="游明朝"/>
      <w:sz w:val="21"/>
    </w:rPr>
  </w:style>
  <w:style w:type="paragraph" w:styleId="Signature">
    <w:name w:val="Signature"/>
    <w:pPr><w:spacing w:line="480" w:lineRule="auto"/></w:pPr>
    <w:rPr>
      <w:rFonts w:eastAsia="游明朝" w:ascii="游明朝" w:hAnsi="游明朝"/>
      <w:sz w:val="21"/>
    </w:rPr>
  </w:style>
</w:styles>'''


def escape(text):
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def p(text, style=None, bold=False, indent_left=None):
    """段落XMLを生成"""
    ppr_parts = []
    if style:
        ppr_parts.append(f'<w:pStyle w:val="{style}"/>')
    if indent_left:
        ppr_parts.append(f'<w:ind w:left="{indent_left}"/>')
    ppr = f"<w:pPr>{''.join(ppr_parts)}</w:pPr>" if ppr_parts else ""

    runs = []
    for i, line in enumerate(text.split("\n")):
        if i > 0:
            runs.append("<w:r><w:br/></w:r>")
        run_rpr = "<w:rPr><w:b/></w:rPr>" if bold else ""
        runs.append(f'<w:r>{run_rpr}<w:t xml:space="preserve">{escape(line)}</w:t></w:r>')

    return f'<w:p>{ppr}{"".join(runs)}</w:p>'


def save_docx(path, paragraphs):
    body_content = "\n".join(paragraphs)
    document_xml = f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
  <w:body>
    {body_content}
    <w:sectPr>
      <w:pgSz w:w="11906" w:h="16838"/>
      <w:pgMar w:top="1440" w:right="1440" w:bottom="1440" w:left="1440"/>
    </w:sectPr>
  </w:body>
</w:document>'''

    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", CONTENT_TYPES)
        zf.writestr("_rels/.rels", RELS)
        zf.writestr("word/_rels/document.xml.rels", WORD_RELS)
        zf.writestr("word/document.xml", document_xml)
        zf.writestr("word/styles.xml", STYLES)

    print(f"生成完了: {path}")


# =============================================
# 1. 業務委託契約書
# =============================================
def generate_contract():
    paras = []
    add = paras.append

    add(p("業務委託契約書", style="Title"))
    add(p(""))

    # 前文
    add(p("合同会社あゆみ（以下「甲」という）と　　　　　　（以下「乙」という）は、甲が乙に対して業務を委託することに関し、以下のとおり業務委託契約（以下「本契約」という）を締結する。"))

    # 第1条
    add(p("第1条（目的）", style="Heading"))
    add(p("甲は、甲が運営する訪問看護ステーション いっぽ（以下「本事業」という）に関する業務の一部を乙に委託し、乙はこれを受託する。"))

    # 第2条
    add(p("第2条（委託業務の内容）", style="Heading"))
    add(p("甲が乙に委託する業務（以下「本業務」という）は、以下のとおりとする。"))
    add(p("(1) 融資関連業務：融資申請書類の作成補助、金融機関との折衝に係る資料作成、事業計画書・収支計画書の作成支援、融資実行後の管理業務", indent_left="420"))
    add(p("(2) 経理業務：日常の記帳・仕訳、請求書・領収書の管理、月次・年次決算の補助、税理士との連携業務、経費精算処理", indent_left="420"))
    add(p("(3) 労務業務：勤怠管理、給与計算の補助、社会保険・労働保険の手続き補助、社労士との連携業務、36協定等の届出補助", indent_left="420"))
    add(p("(4) 人事業務：採用活動の支援（求人票作成・応募者対応）、雇用契約書・労働条件通知書の作成補助、入退社手続きの補助、就業規則の整備補助", indent_left="420"))
    add(p("(5) 総務業務：各種届出・許認可申請の補助、備品・物品の発注管理、契約書・文書管理、各種行政対応の補助", indent_left="420"))
    add(p("(6) その他バックオフィス業務：上記に付随する一切の事務的業務、甲が合理的に依頼するバックオフィス全般の業務", indent_left="420"))

    # 第3条
    add(p("第3条（契約期間）", style="Heading"))
    add(p("1. 本契約の有効期間は、令和8年9月1日から令和8年11月30日までとする。"))
    add(p("2. 期間満了の1ヶ月前までに甲乙いずれからも書面による終了の意思表示がないときは、同一条件にてさらに3ヶ月間自動的に更新されるものとし、以後も同様とする。"))

    # 第4条
    add(p("第4条（業務遂行）", style="Heading"))
    add(p("1. 乙は、善良なる管理者の注意をもって、本業務を誠実に遂行する。"))
    add(p("2. 乙は、本業務を原則としてリモート（在宅）にて遂行する。ただし、甲が必要と判断した場合、甲の事業所への出社を求めることができる。"))
    add(p("3. 乙は、本業務の遂行に必要な機器・通信環境を自らの費用と責任において用意する。ただし、甲が特に指定するシステムやツールがある場合は、甲がそのアカウント等を提供する。"))
    add(p("4. 乙は、本業務を第三者に再委託してはならない。ただし、甲の書面による事前承諾がある場合はこの限りでない。"))

    # 第5条
    add(p("第5条（報酬および費用）", style="Heading"))
    add(p("1. 甲は乙に対し、本業務の対価として報酬を支払う。報酬の単価、計算方法、支払条件、交通費その他の詳細は、別途締結する覚書にて定める。"))
    add(p("2. 乙は、毎月末日までに当月の業務実績（稼働時間・業務内容）を甲所定の報告書により提出する。"))
    add(p("3. 甲は、前項の報告書を確認のうえ、報酬額を確定する。"))

    # 第6条
    add(p("第6条（秘密保持）", style="Heading"))
    add(p("1. 乙は、本業務の遂行に際して知り得た甲の経営情報、顧客情報、財務情報、従業員情報、利用者情報その他一切の秘密情報（以下「秘密情報」という）を、本契約の有効期間中はもとより、本契約終了後も第三者に開示・漏洩してはならない。"))
    add(p("2. 乙は、秘密情報を本業務の目的以外に使用してはならない。"))
    add(p("3. 本契約が終了した場合、乙は甲から受領した秘密情報を含む資料等を速やかに返還または廃棄する。"))

    # 第7条
    add(p("第7条（個人情報の取扱い）", style="Heading"))
    add(p("1. 乙は、本業務の遂行に際して取り扱う個人情報について、個人情報の保護に関する法律その他関係法令を遵守し、適切に取り扱う。"))
    add(p("2. 乙は、個人情報を本業務の目的以外に使用し、または第三者に提供してはならない。"))

    # 第8条
    add(p("第8条（知的財産権）", style="Heading"))
    add(p("本業務の遂行により生じた成果物に係る著作権その他の知的財産権は、すべて甲に帰属する。乙は、甲に対して著作者人格権を行使しない。"))

    # 第9条
    add(p("第9条（契約解除）", style="Heading"))
    add(p("1. 甲または乙は、1ヶ月前までに書面で通知することにより、本契約を解除することができる。"))
    add(p("2. 甲または乙が以下の事由に該当した場合、相手方は催告なしに直ちに本契約を解除できる。"))
    add(p("(1) 本契約に定める義務に違反し、相当の期間を定めて催告しても是正されないとき", indent_left="420"))
    add(p("(2) 秘密保持義務または個人情報保護義務に違反したとき", indent_left="420"))
    add(p("(3) 破産手続開始、民事再生手続開始等の申立てがあったとき", indent_left="420"))
    add(p("(4) その他、信頼関係を著しく損なう行為があったとき", indent_left="420"))

    # 第10条
    add(p("第10条（損害賠償）", style="Heading"))
    add(p("甲または乙が本契約に違反し、相手方に損害を与えた場合、その損害を賠償する責任を負う。ただし、賠償額の上限は、損害発生日から遡って過去6ヶ月間に甲が乙に支払った報酬の総額とする。"))

    # 第11条
    add(p("第11条（反社会的勢力の排除）", style="Heading"))
    add(p("甲および乙は、自らが暴力団、暴力団員、暴力団関係企業、その他反社会的勢力（以下「反社会的勢力」という）に該当しないことを表明・保証する。甲または乙が反社会的勢力に該当することが判明した場合、相手方は直ちに本契約を解除できる。"))

    # 第12条
    add(p("第12条（契約の性質）", style="Heading"))
    add(p("1. 本契約は業務委託契約であり、甲乙間に雇用関係は生じない。"))
    add(p("2. 乙は、本業務に関する所得税、住民税、消費税等の税務申告および納税義務を自ら負う。"))
    add(p("3. 乙は、社会保険・労働保険の適用を受けないことを確認する。"))

    # 第13条
    add(p("第13条（権利義務の譲渡禁止）", style="Heading"))
    add(p("甲および乙は、相手方の書面による事前の承諾なく、本契約上の地位または権利義務の全部もしくは一部を第三者に譲渡し、または担保に供してはならない。"))

    # 第14条
    add(p("第14条（協議事項）", style="Heading"))
    add(p("本契約に定めのない事項または本契約の解釈に疑義が生じた場合は、甲乙誠意をもって協議し、解決を図るものとする。"))

    # 第15条
    add(p("第15条（管轄裁判所）", style="Heading"))
    add(p("本契約に関する紛争については、千葉地方裁判所を第一審の専属的合意管轄裁判所とする。"))

    # 署名欄
    add(p(""))
    add(p("本契約の成立を証するため、本書2通を作成し、甲乙記名押印のうえ各1通を保有する。"))
    add(p(""))
    add(p("令和　　年　　月　　日", bold=True))
    add(p(""))
    add(p("【甲（委託者）】", style="Signature"))
    add(p("住所：千葉県浦安市入船4-40-5", style="Signature"))
    add(p("名称：合同会社あゆみ", style="Signature"))
    add(p("代表社員：広辺 雅乃　　　　　　　印", style="Signature"))
    add(p(""))
    add(p("【乙（受託者）】", style="Signature"))
    add(p("住所：", style="Signature"))
    add(p("氏名：　　　　　　　　　　　　　　印", style="Signature"))

    path = os.path.join(OUT_DIR, "業務委託契約書.docx")
    save_docx(path, paras)
    return path


# =============================================
# 2. 覚書
# =============================================
def generate_memorandum():
    paras = []
    add = paras.append

    add(p("覚　書", style="Title"))
    add(p(""))

    # 前文
    add(p("合同会社あゆみ（以下「甲」という）と　　　　　　（以下「乙」という）は、令和8年9月1日付で締結した業務委託契約（以下「原契約」という）第5条に基づき、報酬および費用に関する条件について、以下のとおり覚書を締結する。"))

    # 第1条
    add(p("第1条（報酬単価）", style="Heading"))
    add(p("甲は乙に対し、本業務の対価として以下の報酬を支払う。"))
    add(p("時給：1,500円（税込）", indent_left="420"))
    add(p("（税抜 1,364円 / 消費税等 136円）", indent_left="420"))

    # 第2条
    add(p("第2条（稼働時間の計算）", style="Heading"))
    add(p("1. 報酬は、実稼働時間に基づく時間制とする。"))
    add(p("2. 稼働時間は15分単位で計算し、15分未満の端数は切り上げるものとする。"))

    # 第3条
    add(p("第3条（交通費）", style="Heading"))
    add(p("1. 甲の指示により出社またはその他の場所へ移動する場合、甲は乙に対し、合理的な経路による交通費の実費を支給する。"))
    add(p("2. 交通費の上限は、1ヶ月あたり20,000円（税込）とする。"))
    add(p("3. 乙は、交通費の請求にあたり、利用した交通機関の領収書またはICカード利用明細を甲に提出するものとする。"))

    # 第4条
    add(p("第4条（締日および支払日）", style="Heading"))
    add(p("1. 締日：毎月末日"))
    add(p("2. 支払日：翌月25日"))
    add(p("3. 支払方法：乙が指定する銀行口座への振込（振込手数料は甲の負担とする）"))
    add(p("4. 交通費は、報酬と合わせて上記支払日に支払うものとする。"))

    # 第5条
    add(p("第5条（業務報告）", style="Heading"))
    add(p("1. 乙は翌月3日までに、当月の稼働日時・稼働時間・業務内容を記載した業務報告書を甲に提出するものとする。"))
    add(p("2. 甲は、業務報告書の内容を確認のうえ、報酬額を確定する。"))

    # 第6条
    add(p("第6条（条件の変更）", style="Heading"))
    add(p("本覚書に定める報酬単価、交通費上限その他の条件を変更する場合は、甲乙協議のうえ、書面により合意するものとする。"))

    # 第7条
    add(p("第7条（有効期間）", style="Heading"))
    add(p("本覚書の有効期間は、原契約の有効期間と同一とする。原契約が更新された場合、本覚書も同一条件にて自動的に更新されるものとする。"))

    # 第8条
    add(p("第8条（原契約との関係）", style="Heading"))
    add(p("本覚書に定めのない事項については、原契約の規定に従うものとする。本覚書と原契約の内容に矛盾がある場合は、本覚書の規定が優先する。"))

    # 署名欄
    add(p(""))
    add(p("本覚書の成立を証するため、本書2通を作成し、甲乙記名押印のうえ各1通を保有する。"))
    add(p(""))
    add(p("令和　　年　　月　　日", bold=True))
    add(p(""))
    add(p("【甲（委託者）】", style="Signature"))
    add(p("住所：千葉県浦安市入船4-40-5", style="Signature"))
    add(p("名称：合同会社あゆみ", style="Signature"))
    add(p("代表社員：広辺 雅乃　　　　　　　印", style="Signature"))
    add(p(""))
    add(p("【乙（受託者）】", style="Signature"))
    add(p("住所：", style="Signature"))
    add(p("氏名：　　　　　　　　　　　　　　印", style="Signature"))

    path = os.path.join(OUT_DIR, "覚書.docx")
    save_docx(path, paras)
    return path


if __name__ == "__main__":
    generate_contract()
    generate_memorandum()
    print("完了")
