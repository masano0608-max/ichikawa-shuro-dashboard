#!/usr/bin/env python3
"""ビジネス日本語マニュアル PDF生成
訪問看護ステーションいっぽ — 場面別フレーズ集"""

import os
from fpdf import FPDF

FONT_PATH = "/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc"
FONT_BOLD_PATH = "/System/Library/Fonts/ヒラギノ角ゴシック W6.ttc"
OUTPUT_DIR = os.path.expanduser("~/Desktop/合同会社あゆみ/03_雇用・労務")
OUTPUT_FILE = os.path.join(OUTPUT_DIR, "ビジネス日本語マニュアル.pdf")


class PDF(FPDF):
    def __init__(self):
        super().__init__()
        self.add_font("gothic", "", FONT_PATH)
        self.add_font("gothic_b", "", FONT_BOLD_PATH)
        self.set_auto_page_break(auto=True, margin=20)

    def header(self):
        if self.page_no() > 1:
            self.set_font("gothic", "", 7)
            self.set_text_color(120, 120, 120)
            self.cell(0, 6, "訪問看護ステーション いっぽ — ビジネス日本語マニュアル", align="R")
            self.ln(8)

    def footer(self):
        self.set_y(-15)
        self.set_font("gothic", "", 8)
        self.set_text_color(150, 150, 150)
        self.cell(0, 10, f"- {self.page_no()} -", align="C")

    def chapter_title(self, num, title):
        self.set_font("gothic_b", "", 16)
        self.set_text_color(58, 157, 110)
        self.cell(0, 12, f"第{num}章  {title}")
        self.ln(10)
        self.set_draw_color(58, 157, 110)
        self.set_line_width(0.8)
        self.line(self.l_margin, self.get_y(), self.w - self.r_margin, self.get_y())
        self.ln(8)

    def section_title(self, title):
        self.set_font("gothic_b", "", 13)
        self.set_text_color(58, 157, 110)
        self.cell(0, 10, title)
        self.ln(8)
        self.set_draw_color(58, 157, 110)
        self.set_line_width(0.4)
        self.line(self.l_margin, self.get_y(), self.w - self.r_margin, self.get_y())
        self.ln(5)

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

    def phrase_box(self, japanese, note="", chinese=""):
        """フレーズをボックスで表示"""
        self.set_fill_color(240, 248, 243)
        self.set_draw_color(58, 157, 110)
        x = self.l_margin + 4
        w = self.w - self.l_margin - self.r_margin - 8

        # 高さを事前計算
        self.set_font("gothic_b", "", 11)
        h_jp = self.get_string_width(japanese)
        lines_jp = max(1, int(h_jp / w) + 1)
        total_h = 8 + lines_jp * 7
        if note:
            total_h += 7
        if chinese:
            total_h += 6

        # ページ残りチェック
        if self.get_y() + total_h + 5 > self.h - 20:
            self.add_page()

        y_start = self.get_y()
        self.set_x(x)

        # 日本語フレーズ
        self.set_font("gothic_b", "", 11)
        self.set_text_color(30, 80, 55)
        self.set_x(x + 3)
        self.multi_cell(w - 6, 7, japanese)

        # 解説
        if note:
            self.set_font("gothic", "", 9)
            self.set_text_color(100, 100, 100)
            self.set_x(x + 3)
            self.multi_cell(w - 6, 5, f"→ {note}")

        # 中国語
        if chinese:
            self.set_font("gothic", "", 8)
            self.set_text_color(140, 140, 140)
            self.set_x(x + 3)
            self.multi_cell(w - 6, 5, f"[中] {chinese}")

        y_end = self.get_y() + 2
        # 背景ボックス
        self.rect(x, y_start - 2, w, y_end - y_start + 2, style="D")
        self.set_y(y_end + 3)

    def dialogue(self, title, lines):
        """会話例"""
        if self.get_y() + len(lines) * 8 + 15 > self.h - 20:
            self.add_page()

        self.set_font("gothic_b", "", 10)
        self.set_text_color(70, 70, 70)
        self.cell(0, 7, f"[ 会話例: {title} ]")
        self.ln(6)

        self.set_fill_color(250, 250, 250)
        self.set_draw_color(200, 200, 200)
        x = self.l_margin + 6
        w = self.w - self.l_margin - self.r_margin - 12
        y_start = self.get_y()

        for speaker, text in lines:
            self.set_x(x + 2)
            self.set_font("gothic_b", "", 9)
            if speaker == "自分":
                self.set_text_color(58, 157, 110)
            else:
                self.set_text_color(100, 100, 100)
            self.cell(18, 6, f"{speaker}:", align="L")
            self.set_font("gothic", "", 9)
            self.set_text_color(40, 40, 40)
            self.multi_cell(w - 22, 6, text)
            self.ln(1)

        y_end = self.get_y()
        self.rect(x, y_start - 1, w, y_end - y_start + 2, style="D")
        self.set_y(y_end + 5)

    def point_box(self, text):
        """ポイント・注意点"""
        self.set_fill_color(255, 248, 230)
        self.set_draw_color(220, 180, 50)
        x = self.l_margin + 4
        w = self.w - self.l_margin - self.r_margin - 8
        y_start = self.get_y()
        self.set_x(x + 3)
        self.set_font("gothic_b", "", 9)
        self.set_text_color(180, 130, 0)
        self.cell(20, 6, "POINT")
        self.set_font("gothic", "", 9)
        self.set_text_color(80, 60, 0)
        self.multi_cell(w - 26, 6, text)
        y_end = self.get_y() + 1
        self.rect(x, y_start - 1, w, y_end - y_start + 2, style="D")
        self.set_y(y_end + 4)

    def bullet(self, text, indent=4):
        self.set_font("gothic", "", 10)
        self.set_text_color(40, 40, 40)
        x = self.l_margin + indent
        self.set_x(x)
        self.cell(4, 6, "・")
        self.multi_cell(self.w - self.l_margin - self.r_margin - indent - 4, 6, text)
        self.ln(1)

    def keigo_table(self, rows):
        """敬語変換テーブル"""
        col_w = [35, 50, 55, 50]
        headers = ["普通の言い方", "丁寧語（です/ます）", "尊敬語（相手の動作）", "謙譲語（自分の動作）"]

        self.set_font("gothic_b", "", 8)
        self.set_fill_color(58, 157, 110)
        self.set_text_color(255, 255, 255)
        for i, h in enumerate(headers):
            self.cell(col_w[i], 7, h, border=1, fill=True, align="C")
        self.ln()

        self.set_font("gothic", "", 8)
        for j, row in enumerate(rows):
            self.set_text_color(40, 40, 40)
            fill = j % 2 == 0
            if fill:
                self.set_fill_color(245, 250, 247)
            for i, cell in enumerate(row):
                self.cell(col_w[i], 7, cell, border=1, fill=fill, align="C")
            self.ln()
        self.ln(4)


def build_pdf():
    pdf = PDF()

    # ===== 表紙 =====
    pdf.add_page()
    pdf.ln(40)
    pdf.set_font("gothic_b", "", 28)
    pdf.set_text_color(58, 157, 110)
    pdf.cell(0, 15, "ビジネス日本語マニュアル", align="C")
    pdf.ln(18)
    pdf.set_font("gothic", "", 14)
    pdf.set_text_color(80, 80, 80)
    pdf.cell(0, 10, "訪問看護ステーション いっぽ", align="C")
    pdf.ln(12)
    pdf.set_font("gothic", "", 12)
    pdf.set_text_color(100, 100, 100)
    pdf.cell(0, 8, "場面別フレーズ集 & 会話テンプレート", align="C")
    pdf.ln(30)
    pdf.set_font("gothic", "", 11)
    pdf.set_text_color(120, 120, 120)
    pdf.cell(0, 8, "訪問看護ステーション いっぽ スタッフ用", align="C")
    pdf.ln(8)
    pdf.cell(0, 8, "合同会社あゆみ", align="C")
    pdf.ln(8)
    pdf.cell(0, 8, "2026年12月", align="C")

    # ===== 目次 =====
    pdf.add_page()
    pdf.section_title("目次")
    pdf.ln(4)
    toc = [
        ("第1章", "利用者さん・ご家族との対応"),
        ("", "1-1  初回訪問の挨拶"),
        ("", "1-2  毎回の訪問（入室〜退室）"),
        ("", "1-3  体調確認・アセスメント"),
        ("", "1-4  ケアの説明と同意"),
        ("", "1-5  急変時・緊急時"),
        ("", "1-6  クレーム・困った場面"),
        ("第2章", "営業・挨拶周り"),
        ("", "2-1  ケアマネージャーへの挨拶"),
        ("", "2-2  クリニック・医師への挨拶"),
        ("", "2-3  病院の退院支援室"),
        ("", "2-4  名刺交換"),
        ("", "2-5  営業後のお礼"),
        ("第3章", "電話対応"),
        ("", "3-1  電話を受ける（受電）"),
        ("", "3-2  電話をかける（架電）"),
        ("", "3-3  医師への電話報告"),
        ("", "3-4  ケアマネへの連絡"),
        ("", "3-5  新規依頼の受け方"),
        ("第4章", "社内コミュニケーション"),
        ("", "4-1  報告・連絡・相談"),
        ("", "4-2  看護記録の書き方"),
        ("第5章", "営業電話スクリプト"),
        ("", "5-1  アポイント電話スクリプト"),
        ("", "5-2  断られたときの切り返し"),
        ("第6章", "LINE日本語サポートBot"),
        ("", "6-1  使い方"),
        ("", "6-2  質問例"),
        ("付録", "よく使う敬語一覧 / NG表現集"),
    ]
    for ch, title in toc:
        if ch:
            pdf.set_font("gothic_b", "", 11)
            pdf.set_text_color(58, 157, 110)
            pdf.cell(25, 8, ch)
            pdf.set_font("gothic_b", "", 11)
            pdf.set_text_color(40, 40, 40)
            pdf.cell(0, 8, title)
            pdf.ln(7)
        else:
            pdf.set_font("gothic", "", 10)
            pdf.set_text_color(80, 80, 80)
            pdf.cell(25, 7, "")
            pdf.cell(0, 7, title)
            pdf.ln(6)

    # =========================================================
    # 第1章: 利用者さん・ご家族との対応
    # =========================================================
    pdf.add_page()
    pdf.chapter_title("1", "利用者さん・ご家族との対応")

    pdf.body_text("訪問看護で最も大切なのは、利用者さんとご家族との信頼関係です。")
    pdf.body_text("丁寧な言葉遣いと温かい態度で、安心感を与えましょう。")
    pdf.ln(3)

    # --- 1-1 初回訪問 ---
    pdf.section_title("1-1  初回訪問の挨拶")
    pdf.body_text("初回訪問は第一印象が決まる大切な場面です。")
    pdf.ln(2)

    pdf.sub_title("玄関先での挨拶")
    pdf.phrase_box(
        "はじめまして。訪問看護ステーション「いっぽ」の○○と申します。",
        "「申します」は自己紹介の基本。名前の読みを伝えると安心",
    )
    pdf.phrase_box(
        "本日より担当させていただきます。どうぞよろしくお願いいたします。",
        "「させていただきます」=自分がさせてもらう（謙譲）",

    )
    pdf.phrase_box(
        "お邪魔いたします。靴はこちらでよろしいでしょうか。",
        "靴の置き場所を確認。相手の家のルールを尊重",
    )

    pdf.dialogue("初回訪問・玄関先", [
        ("自分", "はじめまして。いっぽの○○と申します。本日より訪問させていただきます。"),
        ("利用者", "あぁ、お待ちしてました。どうぞ上がってください。"),
        ("自分", "ありがとうございます。お邪魔いたします。"),
        ("自分", "主治医の○○先生からお話を伺っております。今日はまず、お体の様子を教えていただけますか。"),
    ])

    pdf.point_box("初回は「聞く姿勢」が大切。自分のことより、利用者さんの不安や希望を先に聞きましょう。")

    # --- 1-2 毎回の訪問 ---
    pdf.add_page()
    pdf.section_title("1-2  毎回の訪問（入室〜退室）")

    pdf.sub_title("入室時")
    pdf.phrase_box("こんにちは。いっぽの○○です。今日もよろしくお願いします。")
    pdf.phrase_box(
        "お変わりありませんか？",
        "毎回最初に聞く定番フレーズ",

    )
    pdf.phrase_box("失礼ですが、手を洗わせていただいてもよろしいですか。")

    pdf.sub_title("退室時")
    pdf.phrase_box(
        "本日はありがとうございました。何かあればいつでもご連絡ください。",
        "「いつでも」で安心感を伝える",
    )
    pdf.phrase_box("次回は○月○日の○時にお伺いいたします。")
    pdf.phrase_box("お大事になさってください。失礼いたします。")

    pdf.point_box("退室時は必ず次回の日程を伝える。「お大事に」は定番の締め言葉。")

    # --- 1-3 体調確認 ---
    pdf.section_title("1-3  体調確認・アセスメント")

    pdf.phrase_box(
        "お熱を測らせていただきますね。",
        "「〜させていただきますね」は柔らかい許可表現",
    )
    pdf.phrase_box(
        "血圧を測りますので、腕をお出しいただけますか。",
        "「いただけますか」=「くれますか」の丁寧版",
    )
    pdf.phrase_box(
        "どこか痛いところはございますか。",
        "「ございますか」=「ありますか」の丁寧版",

    )
    pdf.phrase_box("お食事は取れていますか。食欲はいかがですか。")
    pdf.phrase_box("お薬はきちんと飲めていますか。")
    pdf.phrase_box(
        "夜はよく眠れていらっしゃいますか。",
        "「いらっしゃいますか」=尊敬語の「いますか」",

    )
    pdf.phrase_box("お通じはいかがですか。", "「お通じ」=排便の丁寧な言い方")
    pdf.phrase_box("むくみが少し気になりますので、もう少し詳しく診させてください。")

    # --- 1-4 ケアの説明と同意 ---
    pdf.add_page()
    pdf.section_title("1-4  ケアの説明と同意")

    pdf.phrase_box(
        "今日は○○の処置をさせていただきたいのですが、よろしいでしょうか。",
        "処置前に必ず同意を取る",
    )
    pdf.phrase_box(
        "少しチクッとしますが、すぐに終わりますのでご安心ください。",
        "痛みがある処置の前に使う",

    )
    pdf.phrase_box("これから○○を行いますので、楽な姿勢になっていただけますか。")
    pdf.phrase_box("何かご不明な点やご心配なことがあれば、いつでもおっしゃってください。")

    pdf.dialogue("褥瘡ケアの説明", [
        ("自分", "今日は傷の手当てをさせていただきますね。前回より少し良くなっていますよ。"),
        ("利用者", "そうですか。よかった。"),
        ("自分", "消毒して、新しいガーゼに替えますね。少ししみるかもしれませんが、すぐ終わりますので。"),
        ("利用者", "はい、お願いします。"),
        ("自分", "はい、終わりました。次回も確認させていただきますので、ご安心ください。"),
    ])

    # --- 1-5 急変時 ---
    pdf.section_title("1-5  急変時・緊急時の対応")

    pdf.phrase_box(
        "大丈夫ですか。意識はありますか。お名前を言えますか。",
        "まず意識レベルの確認",
    )
    pdf.phrase_box(
        "今すぐ主治医に連絡いたします。少しお待ちください。",
        "利用者・家族を安心させる",

    )
    pdf.phrase_box("救急車を呼びますので、落ち着いてお待ちください。")
    pdf.phrase_box(
        "ご家族の方にもご連絡を入れさせていただきます。",
        "家族への連絡も忘れずに",
    )

    pdf.point_box("急変時こそ落ち着いた声で。慌てると利用者・家族も不安になります。手順: バイタル確認→主治医報告→必要時119→家族連絡→記録")

    # --- 1-6 クレーム ---
    pdf.add_page()
    pdf.section_title("1-6  クレーム・困った場面")

    pdf.phrase_box(
        "ご不快な思いをさせてしまい、大変申し訳ございません。",
        "まず謝罪。理由の説明はその後",

    )
    pdf.phrase_box("貴重なご意見をありがとうございます。すぐに確認いたします。")
    pdf.phrase_box("上の者に確認して、改めてご連絡させていただきます。")
    pdf.phrase_box(
        "今後このようなことがないよう、十分注意いたします。",
        "再発防止を伝える",
    )

    pdf.point_box("クレームの基本: ①まず謝る ②話を最後まで聞く ③言い訳しない ④対応策を伝える ⑤上司（広辺）に報告")

    # =========================================================
    # 第2章: 営業・挨拶周り
    # =========================================================
    pdf.add_page()
    pdf.chapter_title("2", "営業・挨拶周り")
    pdf.body_text("開業直後は、地域のケアマネージャーやクリニックへの挨拶が重要です。")
    pdf.body_text("第一印象で「この人なら安心して任せられる」と思ってもらえることが目標です。")
    pdf.ln(3)

    # --- 2-1 ケアマネ ---
    pdf.section_title("2-1  ケアマネージャーへの挨拶")

    pdf.phrase_box(
        "お忙しいところ恐れ入ります。訪問看護ステーション「いっぽ」の劉と申します。",
        "「恐れ入ります」=「すみません」の丁寧版。営業で必須",

    )
    pdf.phrase_box(
        "12月に開設いたしまして、ご挨拶にお伺いしました。",
        "「お伺いしました」=「来ました」の謙譲語",
    )
    pdf.phrase_box(
        "利用者様のご紹介をいただけましたら幸いです。",
        "「いただけましたら幸いです」=とても丁寧なお願い表現",
    )
    pdf.phrase_box("パンフレットをお持ちしましたので、お目通しいただければ幸いです。")

    pdf.dialogue("ケアマネ事業所への飛び込み訪問", [
        ("自分", "お忙しいところ恐れ入ります。訪問看護ステーション「いっぽ」の劉と申します。"),
        ("受付", "はい、どのようなご用件でしょうか。"),
        ("自分", "12月に市川市東菅野で開設いたしまして、ご挨拶にお伺いしました。ケアマネージャーの方にお会いできますでしょうか。"),
        ("受付", "少々お待ちください。"),
        ("ケアマネ", "はじめまして。○○です。"),
        ("自分", "はじめまして。いっぽの○○と申します。医療保険の訪問看護を中心に対応しております。精神科や小児科の経験もございます。ぜひご紹介いただけましたら幸いです。"),
        ("自分", "こちらパンフレットです。何かございましたらお気軽にご連絡ください。"),
    ])

    pdf.point_box("ケアマネは忙しい。要点を簡潔に。長くても5分以内。「何ができるか」を具体的に伝える。")

    # --- 2-2 クリニック ---
    pdf.add_page()
    pdf.section_title("2-2  クリニック・医師への挨拶")

    pdf.phrase_box(
        "先生、お忙しいところ大変恐縮でございます。",
        "医師には「恐縮でございます」とさらに丁寧に",
    )
    pdf.phrase_box(
        "訪問看護の指示書を書いていただける先生を探しておりまして、ご挨拶に参りました。",
        "「参りました」=「来ました」の謙譲語（「お伺いしました」と同等）",
    )
    pdf.phrase_box("先生の患者様で訪問看護が必要な方がいらっしゃいましたら、ぜひご相談ください。")
    pdf.phrase_box(
        "訪問の報告書は毎月お送りさせていただきます。",
        "医師との連携姿勢を示す",
    )

    pdf.point_box("医師へは「先生」と呼ぶ。受付で「院長先生にご挨拶したい」と伝え、アポなしでも名刺とパンフレットを置いてくる。")

    # --- 2-3 退院支援室 ---
    pdf.section_title("2-3  病院の退院支援室")

    pdf.phrase_box("退院支援のご担当者様にご挨拶させていただきたいのですが。")
    pdf.phrase_box(
        "退院後の在宅療養を、訪問看護でサポートさせていただけます。",
        "病院→在宅の流れで連携をアピール",
    )
    pdf.phrase_box("24時間対応の体制を整えておりますので、安心してお任せください。")

    # --- 2-4 名刺交換 ---
    pdf.section_title("2-4  名刺交換")

    pdf.phrase_box(
        "（両手で渡して）○○と申します。よろしくお願いいたします。",
        "名刺は両手で、相手より少し下の位置で渡す",

    )
    pdf.phrase_box("頂戴いたします。（受け取るとき）", "「頂戴します」=「もらいます」の謙譲語")
    pdf.phrase_box("○○様でいらっしゃいますね。", "名前を確認して復唱")

    # --- 2-5 お礼 ---
    pdf.section_title("2-5  営業後のお礼")

    pdf.phrase_box(
        "本日はお忙しい中、お時間をいただきありがとうございました。",
        "訪問後、当日中にお礼の電話かFAXを送ると印象UP",
    )
    pdf.phrase_box("今後ともどうぞよろしくお願い申し上げます。")

    # =========================================================
    # 第3章: 電話対応
    # =========================================================
    pdf.add_page()
    pdf.chapter_title("3", "電話対応")
    pdf.body_text("電話は顔が見えないため、声のトーンと丁寧な言葉遣いがより重要です。")
    pdf.body_text("メモを手元に用意し、相手の名前・用件を必ず復唱しましょう。")
    pdf.ln(3)

    # --- 3-1 受電 ---
    pdf.section_title("3-1  電話を受ける（受電）")

    pdf.phrase_box(
        "お電話ありがとうございます。訪問看護ステーション「いっぽ」でございます。",
        "受電の第一声。3コール以内に出る",

    )
    pdf.phrase_box("失礼ですが、お名前をお伺いしてもよろしいでしょうか。")
    pdf.phrase_box("少々お待ちいただけますか。確認いたします。", "保留にするとき")
    pdf.phrase_box("お待たせいたしました。", "保留から戻ったとき")
    pdf.phrase_box(
        "申し訳ございません。ただいま担当の者が外出しております。折り返しお電話させていただいてもよろしいでしょうか。",
        "不在時の対応",
    )
    pdf.phrase_box("念のため、お電話番号をお伺いしてもよろしいでしょうか。")
    pdf.phrase_box("復唱いたします。○○様、お電話番号○○○-○○○○でよろしいでしょうか。")

    pdf.dialogue("ケアマネからの受電", [
        ("自分", "お電話ありがとうございます。いっぽでございます。"),
        ("ケアマネ", "○○居宅の田中です。新規のご相談なんですが。"),
        ("自分", "田中様、お世話になっております。新規のご相談ですね。ありがとうございます。"),
        ("ケアマネ", "80代の女性で、退院後の服薬管理と…"),
        ("自分", "はい、80代女性、退院後の服薬管理ですね。（メモを取りながら復唱）"),
        ("自分", "詳しくお伺いしたいのですが、担当者から改めてお電話させていただいてもよろしいでしょうか。"),
    ])

    pdf.point_box("受電メモ: ①日時 ②相手の名前・所属 ③用件 ④折り返し先 ⑤緊急度。必ず復唱する。")

    # --- 3-2 架電 ---
    pdf.add_page()
    pdf.section_title("3-2  電話をかける（架電）")

    pdf.phrase_box(
        "お忙しいところ恐れ入ります。訪問看護ステーション「いっぽ」の劉と申します。",
        "架電の第一声はこれが定番",
    )
    pdf.phrase_box("○○様はいらっしゃいますでしょうか。", "取り次ぎをお願いするとき")
    pdf.phrase_box(
        "○○の件でお電話いたしました。お時間よろしいでしょうか。",
        "まず用件と時間の確認",
    )
    pdf.phrase_box("お忙しいところありがとうございました。失礼いたします。", "終話")

    # --- 3-3 医師への報告 ---
    pdf.section_title("3-3  医師への電話報告")

    pdf.phrase_box(
        "○○先生、お忙しいところ恐れ入ります。いっぽの○○でございます。○○様の件でご報告がございます。",
        "SBAR形式: Situation→Background→Assessment→Recommendation",
    )

    pdf.dialogue("医師への状態報告（SBAR）", [
        ("自分", "○○先生、お忙しいところ恐れ入ります。いっぽの○○でございます。"),
        ("自分", "○○様の件でご報告です。本日訪問しましたところ、血圧が180/100と高めでした。"),
        ("自分", "昨日から頭痛があるとのことで、いつもは130台で安定されています。"),
        ("自分", "降圧剤の調整が必要かと存じますが、いかがいたしましょうか。"),
        ("医師", "○○を追加してください。明日もう一度バイタルを確認して報告を。"),
        ("自分", "承知いたしました。○○を追加、明日再度バイタル確認してご報告いたします。"),
    ])

    pdf.point_box("医師への報告はSBAR形式で簡潔に。「〜と存じますが」は「〜と思いますが」の謙譲語。指示は必ず復唱。")

    # --- 3-4 ケアマネ連絡 ---
    pdf.section_title("3-4  ケアマネへの連絡")

    pdf.phrase_box("いつもお世話になっております。いっぽの○○でございます。", "定番の出だし")
    pdf.phrase_box("○○様の訪問看護の経過について、ご報告させていただきたくお電話いたしました。")
    pdf.phrase_box("サービス担当者会議の日程について、ご相談させていただけますでしょうか。")

    # --- 3-5 新規依頼 ---
    pdf.add_page()
    pdf.section_title("3-5  新規依頼の受け方")

    pdf.phrase_box("ありがとうございます。新規のご依頼ですね。", "まず感謝を伝える")
    pdf.body_text("確認事項を順番に聞いていきます：")
    pdf.bullet("利用者様のお名前・年齢・性別")
    pdf.bullet("ご住所（訪問先）")
    pdf.bullet("主治医・医療機関名")
    pdf.bullet("傷病名・状態")
    pdf.bullet("保険の種類（医療保険/介護保険）")
    pdf.bullet("ご希望の訪問頻度・曜日")
    pdf.bullet("緊急連絡先")
    pdf.ln(2)
    pdf.phrase_box("では、訪問看護指示書の手配をお願いしてもよろしいでしょうか。届き次第、訪問を開始させていただきます。")

    # =========================================================
    # 第4章: 社内コミュニケーション
    # =========================================================
    pdf.add_page()
    pdf.chapter_title("4", "社内コミュニケーション")

    # --- 4-1 報連相 ---
    pdf.section_title("4-1  報告・連絡・相談（ホウレンソウ）")

    pdf.body_text("日本の職場では「報連相」がとても重要です。特に看護の現場では、小さなことでも共有しましょう。")
    pdf.ln(2)

    pdf.sub_title("報告")
    pdf.phrase_box("○○の件について、ご報告いたします。", "上司・同僚への報告の出だし")
    pdf.phrase_box("○○様の訪問が完了しました。バイタルは安定しています。")

    pdf.sub_title("連絡")
    pdf.phrase_box("共有させていただきたいことがございます。")
    pdf.phrase_box("○○様のケアプランに変更がありましたので、お知らせします。")

    pdf.sub_title("相談")
    pdf.phrase_box(
        "ご相談したいことがあるのですが、少しお時間よろしいでしょうか。",
        "相談前に相手の都合を聞く",

    )
    pdf.phrase_box("○○の件で迷っているのですが、アドバイスをいただけますか。")

    pdf.point_box("困ったら一人で抱えない。早めに報告・相談する方が良い結果になります。広辺・滝田にいつでも相談OK。")

    # --- 4-2 看護記録 ---
    pdf.add_page()
    pdf.section_title("4-2  看護記録の書き方")

    pdf.body_text("看護記録は客観的に、簡潔に書きます。以下のSOAP形式を使います。")
    pdf.ln(2)

    pdf.sub_title("SOAP形式")
    pdf.bullet("S（主観的情報）: 利用者が言ったこと。「」で記載")
    pdf.bullet("O（客観的情報）: バイタル、観察した事実")
    pdf.bullet("A（アセスメント）: 判断・評価")
    pdf.bullet("P（計画）: 次にやること")
    pdf.ln(3)

    pdf.sub_title("記録でよく使う表現")
    pdf.phrase_box("バイタルサイン安定。特変なし。", "「特変なし」=特に変わったことなし")
    pdf.phrase_box("本人より「昨夜はよく眠れた」との発言あり。", "S情報の書き方")
    pdf.phrase_box("創部の発赤・腫脹は認められず。", "O情報の書き方")
    pdf.phrase_box("服薬管理は自立しており、飲み忘れなし。")
    pdf.phrase_box("次回訪問時に再評価予定。", "P情報の書き方")
    pdf.phrase_box("主治医に電話報告済み。指示内容：○○。")

    pdf.point_box("記録のポイント: ①事実と意見を分ける ②主語を明確に ③時系列で書く ④略語は統一 ⑤ですます調でなくOK（だ・である調）")

    # =========================================================
    # 第5章: 営業電話スクリプト
    # =========================================================
    pdf.add_page()
    pdf.chapter_title("5", "営業電話スクリプト（医療機関向け）")
    pdf.body_text("医療機関（クリニック・病院）に営業電話をかけるときのスクリプトです。")
    pdf.body_text("初回のアポイント電話と、断られたときの切り返しフレーズ。")
    pdf.ln(3)

    # --- 5-1 アポ電話 ---
    pdf.section_title("5-1  アポイント電話スクリプト")
    pdf.body_text("以下のスクリプトをベースに、自分の言葉で自然に話せるよう練習してください。")
    pdf.ln(2)
    pdf.phrase_box(
        "お忙しいところ失礼いたします。私、訪問看護ステーション いっぽ の○○と申します。\n"
        "このたび、本八幡駅周辺で小児看護と精神看護をつよみとした訪問看護ステーションを"
        "新規開設いたしました。\n"
        "つきましては、地域の医療機関の皆様との連携を深めていきたいと考えており、"
        "ぜひ一度、ご担当者様にご挨拶をさせていただきたく、お電話いたしました。\n"
        "もし可能でしたら、直接ご挨拶するお時間をいただける日はございますでしょうか？\n"
        "お忙しいところ恐縮ですが、ご検討いただけますと幸いです。",
        "明るくハキハキと。電話前に訪問先の診療科目を事前確認",
    )
    pdf.point_box("電話前にメモを用意。アポが取れたら日時・相手の名前・反応を記録する。")

    # --- 5-2 切り返し ---
    pdf.section_title("5-2  断られたときの切り返し")
    pdf.body_text("「あんまり時間ないんで…」と言われたときのフレーズ:")
    pdf.ln(2)
    pdf.phrase_box(
        "承知いたしました。\n"
        "精神看護に対応しており、認知症や周辺症状の対応を得意とする看護師もおります。\n"
        "また身体疾患にも対応可能ですので、認知症のある方で医療処置を必要とされる方の"
        "対応には自信がございます。\n"
        "是非お話、もしくはパンフレットだけでもお渡しに伺ってもよろしいでしょうか？",
        "断られても「パンフレットだけでも」と一歩粘る。押しすぎは逆効果",
    )
    pdf.point_box("営業電話は慣れが大切。最初は緊張しますが、スクリプトを見ながらでOK。回数を重ねるうちに自然に話せるようになります。")

    # =========================================================
    # 第6章: LINE日本語サポートBot
    # =========================================================
    pdf.add_page()
    pdf.chapter_title("6", "LINE日本語サポートBot")
    pdf.body_text("ビジネス日本語で困ったとき、LINEで質問するとAIが場面に合った敬語・フレーズを")
    pdf.body_text("教えてくれるツールです。24時間いつでも使えます。")
    pdf.ln(3)

    pdf.section_title("6-1  使い方")
    pdf.body_text("① LINEで「いっぽ日本語サポート」を友だち追加する")
    pdf.body_text("   LINE ID: @429gktcs")
    pdf.body_text("② 困っている場面や状況をメッセージで送る")
    pdf.body_text("③ AIが場面に合った敬語・フレーズ・会話例を返してくれる")
    pdf.body_text("④ 実際に使ってみて、うまくいかなかったら再度質問OK")
    pdf.ln(2)
    pdf.point_box("このBotはAI（Gemini）が回答します。医療判断や個人情報の相談はできません。あくまでビジネス日本語の練習ツールとして活用してください。")

    pdf.section_title("6-2  質問例")
    pdf.bullet("「利用者さんに体調を聞きたい」")
    pdf.bullet("「ケアマネに電話したい」")
    pdf.bullet("「クリニックに営業挨拶したい」")
    pdf.bullet("「クレーム対応の言い方」")
    pdf.bullet("「わかりましたの敬語は？」")
    pdf.bullet("「看護記録の書き方」")
    pdf.bullet("「電話でケアマネに報告したい」")
    pdf.ln(2)
    pdf.body_text("「ヘルプ」と送ると使い方の案内が表示されます。")
    pdf.ln(3)
    pdf.body_text("オンライン版マニュアル（ハンドブック）はこちら:")
    pdf.body_text("https://handbook.ippo-kango.jp/")
    pdf.body_text("→「ビジネス日本語」カテゴリ")

    # =========================================================
    # 付録: 敬語一覧
    # =========================================================
    pdf.add_page()
    pdf.chapter_title("付", "よく使う敬語一覧 / NG表現集")

    pdf.section_title("基本の敬語変換")
    pdf.keigo_table([
        ["言う", "言います", "おっしゃる", "申す/申し上げる"],
        ["聞く", "聞きます", "お聞きになる", "伺う/お聞きする"],
        ["見る", "見ます", "ご覧になる", "拝見する"],
        ["行く", "行きます", "いらっしゃる", "伺う/参る"],
        ["来る", "来ます", "いらっしゃる", "参る"],
        ["いる", "います", "いらっしゃる", "おる"],
        ["する", "します", "なさる", "いたす"],
        ["食べる", "食べます", "召し上がる", "いただく"],
        ["知る", "知っています", "ご存じ", "存じる"],
        ["もらう", "もらいます", "—", "いただく/頂戴する"],
        ["あげる", "あげます", "—", "差し上げる"],
        ["わかる", "わかります", "おわかりになる", "承知する/かしこまる"],
    ])

    pdf.section_title("よく使うビジネス敬語")
    pdf.ln(2)

    pairs = [
        ("すみません", "→ 申し訳ございません / 恐れ入ります"),
        ("わかりました", "→ 承知いたしました / かしこまりました"),
        ("いいですか", "→ よろしいでしょうか"),
        ("ちょっと待って", "→ 少々お待ちいただけますか"),
        ("知りません", "→ 存じ上げません / わかりかねます"),
        ("できません", "→ いたしかねます"),
        ("どうですか", "→ いかがでしょうか"),
        ("誰ですか", "→ どちら様でしょうか"),
        ("もう一度言って", "→ もう一度おっしゃっていただけますか"),
        ("〜してください", "→ 〜していただけますでしょうか"),
    ]

    for casual, polite in pairs:
        pdf.set_font("gothic", "", 10)
        pdf.set_text_color(180, 50, 50)
        pdf.cell(45, 7, casual)
        pdf.set_text_color(30, 100, 60)
        pdf.set_font("gothic_b", "", 10)
        pdf.cell(0, 7, polite)
        pdf.ln(7)

    # NG表現
    pdf.add_page()
    pdf.section_title("NG表現集 — これは避けましょう")
    pdf.ln(2)

    ngs = [
        ("× 「お名前は？」", "○ 「お名前をお伺いしてもよろしいでしょうか」", "短すぎると失礼に聞こえる"),
        ("× 「ちょっと待ってください」", "○ 「少々お待ちいただけますか」", "「ちょっと」はカジュアルすぎる"),
        ("× 「○○さん、いますか？」", "○ 「○○様はいらっしゃいますか」", "電話の取り次ぎ時"),
        ("× 「わかりません」", "○ 「確認いたします」「わかりかねます」", "「わからない」で終わらせない"),
        ("× 「大丈夫です」", "○ 「問題ございません」「差し支えありません」", "「大丈夫」は曖昧に聞こえる"),
        ("× 「了解です」", "○ 「承知いたしました」「かしこまりました」", "「了解」は上司→部下の表現"),
        ("× 「なるほど」", "○ 「おっしゃる通りです」「ごもっともです」", "目上に「なるほど」は失礼"),
        ("× 「ご苦労様です」", "○ 「お疲れ様です」", "「ご苦労様」は目上→目下の表現"),
    ]

    for ng, ok, reason in ngs:
        if pdf.get_y() > pdf.h - 30:
            pdf.add_page()
        pdf.set_font("gothic", "", 10)
        pdf.set_text_color(200, 50, 50)
        pdf.cell(0, 7, ng)
        pdf.ln(6)
        pdf.set_text_color(30, 100, 60)
        pdf.set_font("gothic_b", "", 10)
        pdf.cell(0, 7, ok)
        pdf.ln(6)
        pdf.set_font("gothic", "", 8)
        pdf.set_text_color(120, 120, 120)
        pdf.cell(0, 5, f"理由: {reason}")
        pdf.ln(8)

    # === 最終ページ ===
    pdf.add_page()
    pdf.ln(30)
    pdf.set_font("gothic_b", "", 16)
    pdf.set_text_color(58, 157, 110)
    pdf.cell(0, 12, "困ったときは", align="C")
    pdf.ln(15)
    pdf.set_font("gothic", "", 12)
    pdf.set_text_color(60, 60, 60)
    pdf.cell(0, 10, "一人で悩まず、いつでも相談してください。", align="C")
    pdf.ln(15)

    contacts = [
        ("広辺（代表）", "090-1389-6888"),
        ("滝田（マネージャー）", "090-5531-7280"),
        ("事務所", "いっぽ事務所電話"),
    ]
    for name, phone in contacts:
        pdf.set_font("gothic_b", "", 11)
        pdf.set_text_color(58, 157, 110)
        pdf.cell(60, 8, name, align="R")
        pdf.set_font("gothic", "", 11)
        pdf.set_text_color(60, 60, 60)
        pdf.cell(0, 8, f"  {phone}")
        pdf.ln(8)

    pdf.ln(15)
    pdf.set_font("gothic", "", 10)
    pdf.set_text_color(140, 140, 140)
    pdf.cell(0, 8, "日本語は完璧でなくても大丈夫。", align="C")
    pdf.ln(7)
    pdf.cell(0, 8, "笑顔と誠実さが一番大切です。", align="C")
    pdf.ln(7)
    pdf.cell(0, 8, "一歩ずつ、一緒に頑張りましょう！", align="C")

    # === 保存 ===
    pdf.output(OUTPUT_FILE)
    print(f"PDF saved: {OUTPUT_FILE}")
    print(f"Pages: {pdf.page_no()}")


if __name__ == "__main__":
    build_pdf()
