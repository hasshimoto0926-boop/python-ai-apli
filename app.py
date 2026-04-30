import streamlit as st
import google.generativeai as genai
import html
import logging
import os
from dotenv import load_dotenv

load_dotenv()

# ─── ページ設定 ────────────────────────────────────────────────
st.set_page_config(
    page_title="AI ライティングツール",
    page_icon="✍️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── カスタム CSS ──────────────────────────────────────────────
st.markdown("""
<style>
    .stTextArea textarea { font-size: 15px; }
    .result-box {
        background: #f8f9fa;
        color: #1a1a2e;
        border-left: 4px solid #4f8bf9;
        padding: 16px;
        border-radius: 4px;
        margin-top: 12px;
        white-space: pre-wrap;
        font-size: 15px;
        line-height: 1.7;
    }
    .tool-header { color: #1a1a2e; font-size: 1.5rem; font-weight: 700; }
</style>
""", unsafe_allow_html=True)

# ─── Gemini 初期化 ─────────────────────────────────────────────
def get_model():
    api_key = st.session_state.get("api_key") or os.getenv("GEMINI_API_KEY", "")
    if not api_key:
        return None
    genai.configure(api_key=api_key)
    return genai.GenerativeModel("gemini-2.5-flash")

def generate(prompt: str) -> str:
    model = get_model()
    if model is None:
        return "⚠️ APIキーが設定されていません。サイドバーで入力してください。"
    try:
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        logging.error("Gemini API error: %s", e)
        return "❌ 生成中にエラーが発生しました。APIキーと通信環境を確認してください。"

# ─── サイドバー ────────────────────────────────────────────────
with st.sidebar:
    st.title("✍️ AI ライティングツール")
    st.divider()

    TOOLS = {
        "📝 ブログ記事": "blog",
        "📧 メール返信": "email",
        "📄 文章要約": "summary",
        "🌐 翻訳": "translate",
        "✏️ 文章校正・改善": "proofread",
        "📱 SNS 投稿文": "sns",
        "💡 タイトル生成": "title",
        "🎯 キャッチコピー": "copy",
    }

    selected_label = st.radio("ツールを選択", list(TOOLS.keys()), label_visibility="collapsed")
    tool = TOOLS[selected_label]

    st.divider()
    st.caption("⚙️ 設定")
    api_input = st.text_input(
        "Gemini API キー",
        type="password",
        value=st.session_state.get("api_key", os.getenv("GEMINI_API_KEY", "")),
        placeholder="AIza...",
    )
    if api_input:
        st.session_state["api_key"] = api_input

# ─── 各ツール UI ───────────────────────────────────────────────

# ── 1. ブログ記事 ──────────────────────────────────────────────
if tool == "blog":
    st.markdown('<p class="tool-header">📝 ブログ記事執筆</p>', unsafe_allow_html=True)
    col1, col2 = st.columns(2)
    with col1:
        topic = st.text_input("テーマ・トピック", placeholder="例: 在宅ワークの生産性を上げる方法")
        main_kw = st.text_input("メインキーワード（SEO対策用）", placeholder="例: 在宅ワーク 生産性")
        sub_kw = st.text_input("関連キーワード（カンマ区切り）", placeholder="例: 集中力アップ, タスク管理, ポモドーロ")
        search_intent = st.selectbox("検索意図", ["情報収集型（〜とは・方法・やり方）", "比較検討型（おすすめ・比較・選び方）", "お悩み解決型（〜できない・〜したい）"])
        tone = st.selectbox("文体", ["です・ます調（丁寧）", "だ・である調（断定）", "カジュアル", "専門的"])
        length = st.selectbox("記事の長さ", ["短め（800字）", "普通（1500字）", "長め（3000字）"])
    with col2:
        target = st.text_input("ターゲット読者", placeholder="例: 20〜30代の在宅ワーク初心者")
        memo = st.text_area("補足メモ・伝えたいこと", height=120, max_chars=1000, placeholder="記事に含めたいポイントや独自視点など")
        include_faq = st.checkbox("FAQセクションを含める（検索上位対策）", value=True)
        include_meta = st.checkbox("メタディスクリプションも出力する", value=True)

    if st.button("記事を生成", type="primary", use_container_width=True):
        prompt = f"""あなたはSEOに精通したプロのブログライターです。
以下の条件で、検索上位を狙えるSEO最適化されたブログ記事を執筆してください。

## 基本条件
- テーマ: {topic}
- メインキーワード: {main_kw or topic}
- 関連キーワード: {sub_kw or "なし"}
- 検索意図: {search_intent}
- 文体: {tone}
- 文字数の目安: {length}
- ターゲット読者: {target or "一般読者"}
- 補足: {memo or "なし"}

## SEO要件
- タイトル（H1）はメインキーワードを含め、32文字以内で検索意図に沿った魅力的な表現にする
- H2・H3見出しにメインキーワードまたは関連キーワードを自然に含める
- 導入文（リード文）は読者の悩みや検索意図に共感する内容から始め、この記事を読むメリットを明示する
- 本文中にメインキーワードを自然な密度（全体の2〜3%）で散りばめる
- 箇条書き・番号リスト・表を活用して読みやすくする
- 各H2セクションは150〜300字程度にまとめ、1セクション1テーマを徹底する
- まとめセクションでは記事の要点を整理し、読者への行動を促す一文（CTA）で締める
{"- 記事末尾にFAQセクションを3〜5問追加する（よくある質問と回答形式。強調スニペット対策として回答は40〜60字で簡潔に）" if include_faq else ""}
{"- 記事の最後にメタディスクリプション（120〜160文字、メインキーワードを含む、クリックしたくなる内容）を出力する" if include_meta else ""}

## 出力フォーマット
【タイトル】
【導入文】
【本文（H2・H3見出しつき）】
【まとめ】
{"【FAQ】" if include_faq else ""}
{"【メタディスクリプション】" if include_meta else ""}
"""
        with st.spinner("SEO記事を生成中..."):
            result = generate(prompt)
        st.markdown('<div class="result-box">' + html.escape(result).replace("\n", "<br>") + "</div>", unsafe_allow_html=True)
        st.download_button("テキストをダウンロード", result, file_name="blog_article.txt")

# ── 2. メール返信 ──────────────────────────────────────────────
elif tool == "email":
    st.markdown('<p class="tool-header">📧 メール返信文生成</p>', unsafe_allow_html=True)
    received = st.text_area("受信メール（相手からのメール）", height=200, max_chars=3000, placeholder="ここに受け取ったメールを貼り付けてください")
    col1, col2 = st.columns(2)
    with col1:
        intention = st.text_area("返信の意図・要点", height=100, max_chars=1000, placeholder="例: 承諾する、日程を提案する、丁重に断る")
        tone_email = st.selectbox("文体・トーン", ["ビジネス丁寧", "ビジネスカジュアル", "フレンドリー", "フォーマル（公式）"])
    with col2:
        sender_name = st.text_input("自分の名前", placeholder="例: 山田 太郎")
        extra = st.text_area("追加で含めたい情報", height=100, max_chars=1000, placeholder="例: 打ち合わせ可能日は5/10午後〜")

    if st.button("返信文を生成", type="primary", use_container_width=True):
        prompt = f"""以下の受信メールに対する返信文を書いてください。

【受信メール】
{received}

【返信の意図】
{intention}

【文体】{tone_email}
【差出人名】{sender_name or "（名前未設定）"}
【追加情報】{extra or "なし"}

件名と本文（冒頭の挨拶〜結び）を含む完全な返信メールを作成してください。"""
        with st.spinner("返信文を生成中..."):
            result = generate(prompt)
        st.markdown('<div class="result-box">' + html.escape(result).replace("\n", "<br>") + "</div>", unsafe_allow_html=True)
        st.download_button("テキストをダウンロード", result, file_name="email_reply.txt")

# ── 3. 文章要約 ──────────────────────────────────────────────
elif tool == "summary":
    st.markdown('<p class="tool-header">📄 文章要約</p>', unsafe_allow_html=True)
    text = st.text_area("要約したい文章", height=250, max_chars=5000, placeholder="要約したい文章をここに貼り付けてください")
    col1, col2 = st.columns(2)
    with col1:
        style = st.selectbox("要約スタイル", ["箇条書き（ポイント整理）", "段落形式（文章）", "1行サマリー", "要点＋詳細の2段構成"])
    with col2:
        length_sum = st.selectbox("要約の長さ", ["極短（50字以内）", "短め（150字程度）", "普通（300字程度）", "詳しめ（500字程度）"])

    if st.button("要約する", type="primary", use_container_width=True):
        prompt = f"""以下の文章を要約してください。

【文章】
{text}

【スタイル】{style}
【長さの目安】{length_sum}

日本語で要約してください。"""
        with st.spinner("要約中..."):
            result = generate(prompt)
        st.markdown('<div class="result-box">' + html.escape(result).replace("\n", "<br>") + "</div>", unsafe_allow_html=True)
        st.download_button("テキストをダウンロード", result, file_name="summary.txt")

# ── 4. 翻訳 ──────────────────────────────────────────────────
elif tool == "translate":
    st.markdown('<p class="tool-header">🌐 翻訳</p>', unsafe_allow_html=True)
    text_tr = st.text_area("翻訳したい文章", height=200, max_chars=5000, placeholder="翻訳したいテキストを入力してください")
    col1, col2, col3 = st.columns(3)
    with col1:
        src_lang = st.selectbox("原文の言語", ["自動検出", "日本語", "英語", "中国語", "韓国語", "フランス語", "スペイン語", "ドイツ語"])
    with col2:
        tgt_lang = st.selectbox("翻訳先の言語", ["英語", "日本語", "中国語（簡体）", "韓国語", "フランス語", "スペイン語", "ドイツ語"])
    with col3:
        tr_tone = st.selectbox("翻訳スタイル", ["自然な表現", "直訳（原文に忠実）", "ビジネス向け", "カジュアル"])

    if st.button("翻訳する", type="primary", use_container_width=True):
        prompt = f"""以下の文章を翻訳してください。

原文の言語: {src_lang}
翻訳先の言語: {tgt_lang}
翻訳スタイル: {tr_tone}

【原文】
{text_tr}

翻訳文のみを出力してください。"""
        with st.spinner("翻訳中..."):
            result = generate(prompt)
        st.markdown('<div class="result-box">' + html.escape(result).replace("\n", "<br>") + "</div>", unsafe_allow_html=True)
        st.download_button("テキストをダウンロード", result, file_name="translation.txt")

# ── 5. 文章校正・改善 ────────────────────────────────────────
elif tool == "proofread":
    st.markdown('<p class="tool-header">✏️ 文章校正・改善</p>', unsafe_allow_html=True)
    text_pr = st.text_area("校正・改善したい文章", height=250, max_chars=5000, placeholder="校正・改善したい文章を入力してください")
    col1, col2 = st.columns(2)
    with col1:
        pr_mode = st.multiselect(
            "改善内容（複数選択可）",
            ["誤字・脱字の修正", "表現を自然にする", "読みやすく整える", "文体を統一する", "より説得力のある表現に"],
            default=["誤字・脱字の修正", "表現を自然にする"],
        )
    with col2:
        pr_tone = st.selectbox("目標とする文体", ["現状維持", "です・ます調", "だ・である調", "ビジネス文書", "カジュアル"])
        show_diff = st.checkbox("修正箇所の説明を表示する", value=True)

    if st.button("校正・改善する", type="primary", use_container_width=True):
        instructions = "、".join(pr_mode) if pr_mode else "全般的な改善"
        prompt = f"""以下の文章を校正・改善してください。

【改善内容】{instructions}
【目標文体】{pr_tone}
{"【修正箇所の説明も合わせて提示してください】" if show_diff else ""}

【原文】
{text_pr}

{"改善後の文章と、主な修正ポイントの説明を出力してください。" if show_diff else "改善後の文章のみを出力してください。"}"""
        with st.spinner("校正中..."):
            result = generate(prompt)
        st.markdown('<div class="result-box">' + html.escape(result).replace("\n", "<br>") + "</div>", unsafe_allow_html=True)
        st.download_button("テキストをダウンロード", result, file_name="proofread.txt")

# ── 6. SNS 投稿文 ────────────────────────────────────────────
elif tool == "sns":
    st.markdown('<p class="tool-header">📱 SNS 投稿文作成</p>', unsafe_allow_html=True)
    col1, col2 = st.columns(2)
    with col1:
        platform = st.selectbox("プラットフォーム", ["X（Twitter）", "Instagram", "Facebook", "LinkedIn", "Threads", "note"])
        topic_sns = st.text_input("投稿テーマ", placeholder="例: 新しいカフェのオープン告知")
        goal = st.selectbox("投稿の目的", ["告知・宣伝", "情報共有", "エンゲージメント獲得", "ブランディング", "集客"])
    with col2:
        tone_sns = st.selectbox("文体・トーン", ["フレンドリー・親しみやすい", "プロフェッショナル", "ユーモラス", "感動・共感", "クール・スタイリッシュ"])
        hashtag = st.checkbox("ハッシュタグを含める", value=True)
        count = st.slider("生成するバリエーション数", 1, 5, 3)

    detail = st.text_area("補足情報・伝えたいこと", height=100, max_chars=1000, placeholder="例: 場所、日時、特徴、セールスポイントなど")

    if st.button("投稿文を生成", type="primary", use_container_width=True):
        prompt = f"""{platform}用の投稿文を{count}パターン作成してください。

テーマ: {topic_sns}
目的: {goal}
文体・トーン: {tone_sns}
補足情報: {detail or "なし"}
{"ハッシュタグも含めてください。" if hashtag else "ハッシュタグは不要です。"}

各プラットフォームの文字数制限と特性に合わせた投稿文を、番号付きで出力してください。"""
        with st.spinner("投稿文を生成中..."):
            result = generate(prompt)
        st.markdown('<div class="result-box">' + html.escape(result).replace("\n", "<br>") + "</div>", unsafe_allow_html=True)
        st.download_button("テキストをダウンロード", result, file_name="sns_posts.txt")

# ── 7. タイトル生成 ──────────────────────────────────────────
elif tool == "title":
    st.markdown('<p class="tool-header">💡 タイトル・見出し生成</p>', unsafe_allow_html=True)
    content = st.text_area("内容・本文（要点でも可）", height=200, max_chars=5000, placeholder="タイトルを付けたい記事・文章の内容や要点を入力してください")
    col1, col2 = st.columns(2)
    with col1:
        title_type = st.selectbox("タイトルの種類", ["ブログ記事タイトル", "SEOタイトル", "SNS投稿タイトル", "メール件名", "YouTube動画タイトル", "本・章タイトル"])
        title_tone = st.selectbox("トーン・スタイル", ["興味を引く", "情報提供型", "問題解決型", "数字・リスト型", "感情訴求型", "専門的"])
    with col2:
        title_count = st.slider("生成する候補数", 3, 10, 5)

    if st.button("タイトルを生成", type="primary", use_container_width=True):
        prompt = f"""以下の内容に対して、{title_type}の候補を{title_count}個生成してください。

トーン・スタイル: {title_tone}

【内容】
{content}

番号付きで、インパクトのあるタイトルを出力してください。それぞれに1行のコメント（なぜこのタイトルが効果的か）も添えてください。"""
        with st.spinner("タイトルを生成中..."):
            result = generate(prompt)
        st.markdown('<div class="result-box">' + html.escape(result).replace("\n", "<br>") + "</div>", unsafe_allow_html=True)
        st.download_button("テキストをダウンロード", result, file_name="titles.txt")

# ── 8. キャッチコピー ────────────────────────────────────────
elif tool == "copy":
    st.markdown('<p class="tool-header">🎯 キャッチコピー作成</p>', unsafe_allow_html=True)
    col1, col2 = st.columns(2)
    with col1:
        product = st.text_input("商品・サービス・テーマ", placeholder="例: オンライン英会話スクール")
        target_copy = st.text_input("ターゲット", placeholder="例: 英語を話せるようになりたい社会人")
        strength = st.text_area("強み・特徴・訴求ポイント", height=100, max_chars=1000, placeholder="例: 毎日5分、ネイティブ講師、月額980円")
    with col2:
        copy_type = st.selectbox("コピーの種類", ["キャッチコピー（短め）", "タグライン", "LP見出し", "広告コピー", "商品説明文"])
        copy_tone = st.selectbox("トーン", ["共感・感情訴求", "ロジカル・実績訴求", "ユーモラス", "高級感・プレミアム", "親しみやすい"])
        copy_count = st.slider("生成する候補数", 3, 10, 5)

    if st.button("キャッチコピーを生成", type="primary", use_container_width=True):
        prompt = f"""{copy_type}を{copy_count}パターン作成してください。

商品・サービス: {product}
ターゲット: {target_copy or "一般ユーザー"}
強み・特徴: {strength or "なし"}
トーン: {copy_tone}

番号付きでキャッチコピーを出力し、それぞれになぜ効果的かの一言コメントを付けてください。"""
        with st.spinner("キャッチコピーを生成中..."):
            result = generate(prompt)
        st.markdown('<div class="result-box">' + html.escape(result).replace("\n", "<br>") + "</div>", unsafe_allow_html=True)
        st.download_button("テキストをダウンロード", result, file_name="catchcopy.txt")
