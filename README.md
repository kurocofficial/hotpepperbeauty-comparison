# URL比較アプリ

Streamlitを使用したWebアプリケーションで、2つのURLを比較分析し、Gemini APIを使って結果を日本語で提供します。

## 機能

- 2つのURLを入力して比較分析
- Gemini APIを使用した詳細な比較レポート
- 英文結果の自動日本語翻訳
- 直感的なWebインターフェース

## セットアップ手順

### 1. 必要な環境

- Python 3.8以上
- Gemini API キー（Google AI Studioから取得）

### 2. インストール

```bash
# 依存関係をインストール
pip install -r requirements.txt
```

### 3. API キーの準備

1. [Google AI Studio](https://makersuite.google.com/app/apikey)にアクセス
2. 新しいAPI キーを作成
3. アプリ起動後、サイドバーでAPI キーを入力

## アプリの実行

```bash
streamlit run app.py
```

ブラウザで `http://localhost:8501` が自動的に開きます。

## 使用方法

1. **API キー設定**: サイドバーでGemini API キーを入力
2. **URL入力**: 比較したい2つのURLを入力
3. **比較実行**: 「比較開始」ボタンをクリック
4. **結果確認**: 英文の比較結果と日本語翻訳を確認

## ファイル構成

```
├── app.py              # メインアプリケーション
├── requirements.txt    # 依存関係
├── 要件定義書.md       # プロジェクト要件定義
└── README.md          # このファイル
```

## 比較分析の内容

アプリは以下の観点でURLを比較します：

1. **コンテンツ分析** - 内容の詳細比較
2. **目的とターゲット** - サイトの目的と対象者
3. **デザインとUX** - デザインとユーザビリティ
4. **技術的側面** - 技術仕様の違い
5. **総合評価** - 全体的な評価とまとめ

## トラブルシューティング

### API エラー
- API キーが正しく設定されているか確認
- Gemini APIの利用制限に達していないか確認

### URL エラー
- 入力したURLが有効な形式か確認
- HTTPまたはHTTPSプロトコルが含まれているか確認

### 依存関係エラー
```bash
pip install --upgrade streamlit google-generativeai requests
```

## ライセンス

このプロジェクトはMITライセンスの下で公開されています。