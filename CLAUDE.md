# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 起動コマンド

```bash
# 依存パッケージのインストール
pip install -r requirements.txt

# アプリの起動
streamlit run app.py
```

## APIキーの設定

`.env` ファイルを作成して `GEMINI_API_KEY=AIza...` を記述するか、アプリ起動後にサイドバーのテキスト入力欄から設定する。サイドバー入力値は `st.session_state["api_key"]` に保持される。

## アーキテクチャ

シングルファイル構成（`app.py` のみ）。データベース・認証なし。個人用ローカルツール。

### 制御フロー

1. `load_dotenv()` で `.env` を読み込み
2. サイドバーで `TOOLS` 辞書からツール名 → キー（例: `"blog"`）へマッピングし、`tool` 変数に代入
3. `if/elif` チェーンで `tool` の値に応じてツールUIを表示
4. 生成ボタン押下 → `generate(prompt)` を呼び出し → 結果を `result-box` スタイルの HTML で表示 → ダウンロードボタンを表示

### Gemini 呼び出し

- `get_model()` — APIキーを `session_state` または環境変数から取得し `genai.GenerativeModel("gemini-2.0-flash")` を返す
- `generate(prompt)` — `model.generate_content(prompt)` を呼び出し、例外時はエラーメッセージ文字列を返す（Streamlit の実行を止めない）

## ツール一覧と `tool` キー

| キー | 機能 |
|---|---|
| `blog` | ブログ記事執筆 |
| `email` | メール返信文生成 |
| `summary` | 文章要約 |
| `translate` | 翻訳 |
| `proofread` | 文章校正・改善 |
| `sns` | SNS 投稿文作成 |
| `title` | タイトル・見出し生成 |
| `copy` | キャッチコピー作成 |

## 新しいツールを追加する方法

1. `TOOLS` 辞書に `"ラベル": "key"` を追加する
2. `app.py` 末尾に `elif tool == "key":` ブロックを追加し、既存ブロックと同じパターン（入力UI → プロンプト構築 → `generate()` → 結果表示 → ダウンロードボタン）で実装する

## プロンプト設計の方針

- 日本語で出力させる場合は末尾に「日本語で〜してください」と明示する
- 出力形式（箇条書き・番号付き・見出しつきなど）をプロンプト内で明示指定する
- ユーザー入力が空の場合は `{変数 or "なし"}` でフォールバックし、プロンプトに `None` や空文字が混入しないようにする
- 複数バリエーションを生成するツール（SNS・タイトル・キャッチコピー）は「番号付きで出力」と指示する

## 結果表示のルール

- 生成結果は `st.write()` や `st.text_area()` ではなく、`result-box` クラスの HTML div で表示する
- 改行は `.replace("\n", "<br>")` で変換してから `unsafe_allow_html=True` で渡す
- 全ツールに `st.download_button()` を設置し、ファイル名はツールごとに固定（例: `blog_article.txt`）

## Gemini モデルについて

- 現在 `gemini-2.5-flash` を使用。応答速度重視の選択
- モデルを変更する場合は `get_model()` 内の1箇所だけ修正すればよい
- `generate_content()` はストリーミング非対応の同期呼び出し。長文生成時にUIが固まる場合は `st.spinner` で対処済み

## Streamlit の挙動上の注意

- ボタンを押すたびにページ全体が再レンダリングされる。生成結果はボタンの `if` ブロック内でのみ表示されるため、再レンダリング後は消える（意図した動作）
- `st.session_state["api_key"]` はページリロードまで保持される。ブラウザタブを閉じるとリセットされる
- ウィジェットのキーが重複するとエラーになる。各ツールブロック内の変数名が他ブロックと重複しても Streamlit は同一スコープとして扱うため、変数名はツールごとにサフィックスを付けて区別する（例: `tone_email`, `tone_sns`）
