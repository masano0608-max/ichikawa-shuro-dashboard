#!/usr/bin/env python3
"""営業業務委託契約書 Word生成スクリプト（XML直接構築）"""

import zipfile
import os
from datetime import date

OUTPUT_PATH = os.path.join(os.path.dirname(__file__), "営業業務委託契約書_三宅和歩.docx")

# ── Word XML テンプレート ──────────────────────────────────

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
    <w:pPr><w:spacing w:before="240" w:after="80"/></w:pPr>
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


def p(text, style=None, bold=False, indent_left=None):
    """段落XMLを生成"""
    ppr_parts = []
    if style:
        ppr_parts.append(f'<w:pStyle w:val="{style}"/>')
    if indent_left:
        ppr_parts.append(f'<w:ind w:left="{indent_left}"/>')
    ppr = f"<w:pPr>{''.join(ppr_parts)}</w:pPr>" if ppr_parts else ""

    rpr = ""
    if bold and not style:
        rpr = "<w:rPr><w:b/></w:rPr>"

    # 改行対応
    runs = []
    for i, line in enumerate(text.split("\n")):
        if i > 0:
            runs.append("<w:r><w:br/></w:r>")
        run_rpr = f"<w:rPr><w:b/></w:rPr>" if bold else ""
        runs.append(f'<w:r>{run_rpr}<w:t xml:space="preserve">{escape(line)}</w:t></w:r>')

    return f'<w:p>{ppr}{"".join(runs)}</w:p>'


def escape(text):
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def build_document():
    today = date.today()
    year_jp = f"令和{today.year - 2018}年" if today.year >= 2019 else f"{today.year}年"
    date_str = f"{year_jp}{today.month}月{today.day}日"

    paragraphs = []
    add = paragraphs.append

    # ── タイトル ──
    add(p("営業業務委託契約書", style="Title"))
    add(p(""))

    # ── 前文 ──
    add(p(f"合同会社あゆみ（以下「甲」という）と三宅和歩（以下「乙」という）は、甲が運営する訪問看護ステーションいっぽ（以下「本事業」という）に関する営業業務の委託について、以下のとおり業務委託契約（以下「本契約」という）を締結する。"))

    # ── 第1条（目的） ──
    add(p("第1条（目的）", style="Heading"))
    add(p("甲は、本事業の利用者獲得を目的とした営業活動に関する業務を乙に委託し、乙はこれを受託する。"))

    # ── 第2条（業務内容） ──
    add(p("第2条（業務内容）", style="Heading"))
    add(p("乙が行う業務は、以下のとおりとする。"))
    add(p("(1) 居宅介護支援事業所（ケアマネジャー）への訪問営業・関係構築", indent_left="420"))
    add(p("(2) 病院・クリニックの退院調整室・地域連携室への訪問営業", indent_left="420"))
    add(p("(3) 地域包括支援センターへの訪問・情報提供", indent_left="420"))
    add(p("(4) 営業先リストの作成・更新", indent_left="420"))
    add(p("(5) 営業活動に関する報告書の作成・提出", indent_left="420"))
    add(p("(6) その他、甲乙協議のうえ合意した営業関連業務", indent_left="420"))

    # ── 第3条（契約期間） ──
    add(p("第3条（契約期間）", style="Heading"))
    add(p("1. 本契約の有効期間は、令和　　年　　月　　日から令和　　年　　月　　日までとする。"))
    add(p("2. 期間満了の1ヶ月前までに甲乙いずれからも書面による終了の意思表示がないときは、同一条件にてさらに3ヶ月間自動的に更新されるものとし、以後も同様とする。"))

    # ── 第4条（業務遂行） ──
    add(p("第4条（業務遂行）", style="Heading"))
    add(p("1. 乙は、善良なる管理者の注意をもって、本業務を誠実に遂行する。"))
    add(p("2. 乙は、本業務の遂行にあたり、自己の裁量と責任において業務の方法・時間配分等を決定する。甲は、業務の進め方について指揮命令を行わない。"))
    add(p("3. 乙は、本業務を第三者に再委託してはならない。ただし、甲の書面による事前承諾がある場合はこの限りでない。"))

    # ── 第5条（報酬） ──
    add(p("第5条（報酬）", style="Heading"))
    add(p("1. 甲は、乙に対し、本業務の報酬として以下の金額を支払う。"))
    add(p("時給：　　　　円（税込）", indent_left="420"))
    add(p("2. 乙は、毎月末日までに当月の業務実績（稼働時間・訪問先・活動内容）を甲所定の報告書により提出する。"))
    add(p("3. 甲は、前項の報告書を確認のうえ、翌月末日までに乙が指定する銀行口座に振り込む方法により支払う。振込手数料は甲の負担とする。"))

    # ── 第6条（交通費） ──
    add(p("第6条（交通費）", style="Heading"))
    add(p("甲は、乙が本業務の遂行に要した交通費を、実費にて支払う。乙は、交通費を報告書に記載し、領収書等の証憑を添付するものとする。"))

    # ── 第7条（業務報告） ──
    add(p("第7条（業務報告）", style="Heading"))
    add(p("1. 乙は、各営業訪問の終了後、速やかに甲に対し訪問先・面談相手・内容の概要を報告する。"))
    add(p("2. 乙は、毎月末日までに月次報告書（訪問先一覧、稼働時間、成果概要）を甲に提出する。"))

    # ── 第8条（秘密保持） ──
    add(p("第8条（秘密保持）", style="Heading"))
    add(p("1. 乙は、本業務の遂行に際して知り得た甲の経営情報、利用者情報、営業戦略、取引先情報その他一切の秘密情報（以下「秘密情報」という）を、本契約の有効期間中はもとより、本契約終了後も第三者に開示・漏洩してはならない。"))
    add(p("2. 乙は、秘密情報を本業務の目的以外に使用してはならない。"))
    add(p("3. 本契約が終了した場合、乙は甲から受領した秘密情報を含む資料等を速やかに返還または廃棄する。"))

    # ── 第9条（個人情報の取扱い） ──
    add(p("第9条（個人情報の取扱い）", style="Heading"))
    add(p("1. 乙は、本業務の遂行に際して知り得た個人情報について、個人情報の保護に関する法律その他関係法令を遵守し、適切に取り扱う。"))
    add(p("2. 乙は、個人情報を本業務の目的以外に使用し、または第三者に提供してはならない。"))

    # ── 第10条（競業避止） ──
    add(p("第10条（競業避止）", style="Heading"))
    add(p("乙は、本契約の有効期間中、甲の書面による事前承諾なく、甲と競合する訪問看護ステーションの営業活動を受託し、または自ら行ってはならない。"))

    # ── 第11条（禁止事項） ──
    add(p("第11条（禁止事項）", style="Heading"))
    add(p("乙は、本業務の遂行にあたり、以下の行為を行ってはならない。"))
    add(p("(1) 甲の名義を冒用し、または甲の信用を毀損する行為", indent_left="420"))
    add(p("(2) 甲の事前承諾なく、甲の名義で契約・合意を締結する行為", indent_left="420"))
    add(p("(3) 営業先に対する虚偽の説明・過大な約束をする行為", indent_left="420"))
    add(p("(4) 法令または公序良俗に反する行為", indent_left="420"))

    # ── 第12条（契約解除） ──
    add(p("第12条（契約解除）", style="Heading"))
    add(p("1. 甲または乙は、1ヶ月前までに書面で通知することにより、本契約を解除することができる。"))
    add(p("2. 甲または乙が以下の事由に該当した場合、相手方は催告なしに直ちに本契約を解除できる。"))
    add(p("(1) 本契約に定める義務に違反し、相当の期間を定めて催告しても是正されないとき", indent_left="420"))
    add(p("(2) 秘密保持義務または個人情報保護義務に違反したとき", indent_left="420"))
    add(p("(3) 破産手続開始、民事再生手続開始等の申立てがあったとき", indent_left="420"))
    add(p("(4) その他、信頼関係を著しく損なう行為があったとき", indent_left="420"))

    # ── 第13条（損害賠償） ──
    add(p("第13条（損害賠償）", style="Heading"))
    add(p("甲または乙が本契約に違反し、相手方に損害を与えた場合、その損害を賠償する責任を負う。"))

    # ── 第14条（反社会的勢力の排除） ──
    add(p("第14条（反社会的勢力の排除）", style="Heading"))
    add(p("甲および乙は、自らが暴力団、暴力団員、暴力団関係企業、その他反社会的勢力（以下「反社会的勢力」という）に該当しないことを表明・保証する。甲または乙が反社会的勢力に該当することが判明した場合、相手方は直ちに本契約を解除できる。"))

    # ── 第15条（契約の性質） ──
    add(p("第15条（契約の性質）", style="Heading"))
    add(p("1. 本契約は業務委託契約であり、甲乙間に雇用関係は生じない。"))
    add(p("2. 乙は、本業務に関する所得税、住民税、消費税等の税務申告および納税義務を自ら負う。"))
    add(p("3. 乙は、社会保険・労働保険の適用を受けないことを確認する。"))

    # ── 第16条（協議事項） ──
    add(p("第16条（協議事項）", style="Heading"))
    add(p("本契約に定めのない事項または本契約の解釈に疑義が生じた場合は、甲乙誠意をもって協議し、解決を図るものとする。"))

    # ── 第17条（管轄裁判所） ──
    add(p("第17条（管轄裁判所）", style="Heading"))
    add(p("本契約に関する紛争については、千葉地方裁判所を第一審の専属的合意管轄裁判所とする。"))

    # ── 署名欄 ──
    add(p(""))
    add(p(f"本契約の成立を証するため、本書2通を作成し、甲乙記名押印のうえ各1通を保有する。"))
    add(p(""))
    add(p(f"{date_str}", bold=True))
    add(p(""))

    # 甲
    add(p("【甲（委託者）】", style="Signature"))
    add(p("住所：千葉県浦安市入船4-40-5", style="Signature"))
    add(p("名称：合同会社あゆみ", style="Signature"))
    add(p("代表社員：広辺 雅乃　　　　　　　印", style="Signature"))
    add(p(""))

    # 乙
    add(p("【乙（受託者）】", style="Signature"))
    add(p("住所：", style="Signature"))
    add(p("氏名：三宅 和歩　　　　　　　　　印", style="Signature"))

    return paragraphs


def main():
    paragraphs = build_document()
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

    with zipfile.ZipFile(OUTPUT_PATH, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", CONTENT_TYPES)
        zf.writestr("_rels/.rels", RELS)
        zf.writestr("word/_rels/document.xml.rels", WORD_RELS)
        zf.writestr("word/document.xml", document_xml)
        zf.writestr("word/styles.xml", STYLES)

    print(f"✅ 生成完了: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
