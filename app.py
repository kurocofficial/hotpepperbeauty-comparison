import streamlit as st
import google.genai as genai
from google.genai.types import GenerateContentConfig
from urllib.parse import urlparse
import re
from PIL import Image
import plotly.graph_objects as go
import numpy as np


def create_salon_analysis_prompt(url1, url2=None):
    """
    美容サロンWebサイト分析用のプロンプトを生成する関数

    Args:
        url1 (str): 分析対象の1つ目のURL
        url2 (str, optional): 分析対象の2つ目のURL。Noneの場合は単一サイト分析

    Returns:
        str: 条件に応じたプロンプト文
    """

    # スタイリスト関連のURL判定
    is_stylist_url = "/stylist/" in url1 or (url2 and "/stylist/" in url2)

    # 単一URL分析の場合
    if url2 is None:
        if is_stylist_url:
            # スタイリスト専用の単一分析プロンプト
            prompt = f"""あなたは美容サロンマーケティングの専門家です。
                        必ず日本語で回答してください。

                        以下のスタイリストWebサイトを詳細に分析し、予約ユーザーの視点からマーケティング戦略を考察してください。

                        【分析対象URL】
                        URL: {url1}

                        【分析項目】
                        スタイリストサイトとして以下の観点から強み・弱みを分析してください：

                        1. **スタイリストブランディング**
                        - 個人ブランドの確立度
                        - 専門性・個性の訴求力
                        - プロフィール情報の充実度
                        - スタイルの一貫性

                        2. **信頼性・専門性の構築**
                        - 経歴・実績の提示
                        - 資格・受賞歴の明示
                        - 顧客からの評価・口コミ
                        - メディア掲載・SNS影響力

                        3. **ポートフォリオ・作品展示**
                        - 施術事例の質と量
                        - Before/After画像の説得力
                        - スタイル別カテゴリー分け
                        - 画像品質・見せ方の工夫

                        4. **予約体験の最適化**
                        - 予約システムの使いやすさ
                        - 料金体系の透明性
                        - カウンセリング重視のアピール
                        - 予約前の不安解消要素

                        5. **顧客コミュニケーション**
                        - 接客スタイルの伝達
                        - お客様との関係性構築
                        - アフターケア・フォローアップ
                        - SNSでの情報発信

                        6. **差別化・独自性**
                        - 他のスタイリストとの違い
                        - 特化した技術・サービス
                        - ターゲット層の明確化
                        - 価値提案の独自性

                        【予約ユーザー視点での改善提案】
                        予約を検討しているユーザーが「このスタイリストに任せたい」と思えるよう、以下の観点から具体的な改善提案を行ってください：
                        - 初回来店のハードルを下げる工夫
                        - 技術力・センスを伝える効果的な方法
                        - 安心感・信頼感を高める要素の追加
                        - 予約完了までの導線改善

                        【出力形式】
                        上記項目の詳細分析と、予約ユーザー視点での具体的な改善提案をまとめてください。

                        最後に要約したサマリテキストも作成してください。"【サマリテキスト】"以下に改行も含めた3行～5行程度の文章で記載してください。
                        """
        else:
            # 通常の単一分析プロンプト
            prompt = f"""あなたは美容サロンマーケティングの専門家です。
                        必ず日本語で回答してください。

                        以下の美容サロンWebサイトを詳細に分析し、マーケティング戦略の観点から考察してください。

                        【分析対象URL】
                        URL: {url1}

                        【分析項目】
                        以下の観点からサイトの強み・弱みを分析してください：

                        1. **ブランディング・デザイン**
                        - ビジュアルアイデンティティ
                        - ターゲット層への訴求力
                        - ブランドイメージの一貫性

                        2. **ユーザーエクスペリエンス（UX）**
                        - サイト構造・ナビゲーション
                        - 予約システムの使いやすさ
                        - モバイル対応度

                        3. **コンテンツマーケティング**
                        - サービス内容の訴求力
                        - 施術事例・Before/After画像
                        - お客様の声・口コミ活用

                        4. **SEO・集客戦略**
                        - 検索エンジン最適化
                        - SNS連携
                        - 地域密着型マーケティング

                        5. **価格戦略・プロモーション**
                        - 料金体系の分かりやすさ
                        - キャンペーン・特典の魅力
                        - 新規顧客獲得施策

                        6. **信頼性・専門性**
                        - スタッフ紹介
                        - 資格・実績の提示
                        - 衛生管理・安全性のアピール

                        【出力形式】
                        上記6項目の強み・弱みを明確に示し、総合的な評価と改善提案をまとめてください。

                        最後に要約したサマリテキストも作成してください。"【サマリテキスト】"以下に改行も含めた3行～5行程度の文章で記載してください。
                        """

    # 2つのURL比較分析の場合
    else:
        if is_stylist_url:
            # スタイリスト専用の比較分析プロンプト
            prompt = f"""あなたは美容サロンマーケティングの専門家です。
                        必ず日本語で回答してください。

                        以下の2つのスタイリストWebサイトを詳細に分析し、予約ユーザーの視点からマーケティング戦略を比較考察してください。

                        【分析対象URL】
                        URL1: {url1}
                        URL2: {url2}

                        【分析項目】
                        スタイリストサイトとして以下の観点から各サイトの強み・弱みを比較分析してください：

                        1. **スタイリストブランディング**
                        - 個人ブランドの確立度
                        - 専門性・個性の訴求力
                        - プロフィール情報の充実度
                        - スタイルの一貫性

                        2. **信頼性・専門性の構築**
                        - 経歴・実績の提示
                        - 資格・受賞歴の明示
                        - 顧客からの評価・口コミ
                        - メディア掲載・SNS影響力

                        3. **ポートフォリオ・作品展示**
                        - 施術事例の質と量
                        - Before/After画像の説得力
                        - スタイル別カテゴリー分け
                        - 画像品質・見せ方の工夫

                        4. **予約体験の最適化**
                        - 予約システムの使いやすさ
                        - 料金体系の透明性
                        - カウンセリング重視のアピール
                        - 予約前の不安解消要素

                        5. **顧客コミュニケーション**
                        - 接客スタイルの伝達
                        - お客様との関係性構築
                        - アフターケア・フォローアップ
                        - SNSでの情報発信

                        6. **差別化・独自性**
                        - 他のスタイリストとの違い
                        - 特化した技術・サービス
                        - ターゲット層の明確化
                        - 価値提案の独自性

                        【予約ユーザー視点での改善提案】
                        各スタイリストについて、予約を検討しているユーザーが「このスタイリストに任せたい」と思えるよう、以下の観点から具体的な改善提案を行ってください：
                        - 初回来店のハードルを下げる工夫
                        - 技術力・センスを伝える効果的な方法
                        - 安心感・信頼感を高める要素の追加
                        - 予約完了までの導線改善

                        【出力形式】
                        各サイトについて上記項目の詳細比較分析と、予約ユーザー視点での具体的な改善提案、総合的な競争優位性の評価をまとめてください。

                        最後に要約したサマリテキストも作成してください。"【サマリテキスト】"以下に改行も含めた3行～5行程度の文章で記載してください。
                        """
        else:
            # 元の比較分析プロンプト
            prompt = f"""あなたは美容サロンマーケティングの専門家です。
                        必ず日本語で回答してください。

                        以下の2つの美容サロンWebサイトを詳細に分析し、マーケティング戦略の観点から比較考察してください。

                        【分析対象URL】
                        URL1: {url1}
                        URL2: {url2}

                        【分析項目】
                        以下の観点から各サイトの強み・弱みを分析してください：

                        1. **ブランディング・デザイン**
                        - ビジュアルアイデンティティ
                        - ターゲット層への訴求力
                        - ブランドイメージの一貫性

                        2. **ユーザーエクスペリエンス（UX）**
                        - サイト構造・ナビゲーション
                        - 予約システムの使いやすさ
                        - モバイル対応度

                        3. **コンテンツマーケティング**
                        - サービス内容の訴求力
                        - 施術事例・Before/After画像
                        - お客様の声・口コミ活用

                        4. **SEO・集客戦略**
                        - 検索エンジン最適化
                        - SNS連携
                        - 地域密着型マーケティング

                        5. **価格戦略・プロモーション**
                        - 料金体系の分かりやすさ
                        - キャンペーン・特典の魅力
                        - 新規顧客獲得施策

                        6. **信頼性・専門性**
                        - スタッフ紹介
                        - 資格・実績の提示
                        - 衛生管理・安全性のアピール

                        【出力形式】
                        各サイトについて上記6項目の強み・弱みを明確に示し、最後に総合的な競争優位性を評価してください。改善提案も含めて分析結果をまとめてください。

                        最後に要約したサマリテキストも作成してください。"【サマリテキスト】"以下に改行も含めた3行～5行程度の文章で記載してください。
                        """

    return prompt


def extract_scores_from_analysis(analysis_text):
    """
    分析結果テキストから6つの項目の得点を抽出・推定する関数
    
    Args:
        analysis_text (str): Gemini APIからの分析結果テキスト
        
    Returns:
        dict: 各項目の得点（1-10点）
    """
    
    # デフォルト得点
    scores = {
        'ブランディング・デザイン': 5,
        'ユーザーエクスペリエンス': 5,
        'コンテンツマーケティング': 5,
        'SEO・集客戦略': 5,
        '価格戦略・プロモーション': 5,
        '信頼性・専門性': 5
    }
    
    # キーワードベースの得点判定
    positive_keywords = ['優秀', '素晴らしい', '良好', '充実', '効果的', '魅力的', '優れている', '高い', '強み']
    negative_keywords = ['不足', '劣る', '弱い', '不十分', '改善が必要', '問題', '課題', '弱み']
    
    for category in scores.keys():
        category_score = 5  # デフォルト
        
        # カテゴリー関連のテキストを抽出
        category_pattern = rf'{category}.*?(?=\d\.|$)'
        category_matches = re.findall(category_pattern, analysis_text, re.DOTALL | re.IGNORECASE)
        
        if category_matches:
            category_text = ' '.join(category_matches)
            
            # ポジティブ・ネガティブキーワードをカウント
            positive_count = sum(1 for keyword in positive_keywords if keyword in category_text)
            negative_count = sum(1 for keyword in negative_keywords if keyword in category_text)
            
            # 得点調整
            if positive_count > negative_count:
                category_score = min(8 + positive_count - negative_count, 10)
            elif negative_count > positive_count:
                category_score = max(3 - (negative_count - positive_count), 1)
            else:
                category_score = 5
                
        scores[category] = category_score
    
    return scores


def create_radar_chart(scores_url1, scores_url2=None, url1="URL1", url2="URL2"):
    """
    レーダーチャートを作成する関数
    
    Args:
        scores_url1 (dict): URL1の得点
        scores_url2 (dict, optional): URL2の得点
        url1 (str): URL1の表示名
        url2 (str): URL2の表示名
        
    Returns:
        plotly.graph_objects.Figure: レーダーチャート
    """
    
    categories = list(scores_url1.keys())
    
    fig = go.Figure()
    
    # URL1のデータ（線を閉じるために最初の値を最後に追加）
    values1 = list(scores_url1.values()) + [list(scores_url1.values())[0]]
    categories_closed = categories + [categories[0]]
    
    fig.add_trace(go.Scatterpolar(
        r=values1,
        theta=categories_closed,
        fill='toself',
        name=url1,
        line_color='rgb(0, 123, 255)',
        fillcolor='rgba(0, 123, 255, 0.2)',
        mode='lines+markers'
    ))
    
    # URL2のデータ（比較分析の場合）
    if scores_url2:
        values2 = list(scores_url2.values()) + [list(scores_url2.values())[0]]
        fig.add_trace(go.Scatterpolar(
            r=values2,
            theta=categories_closed,
            fill='toself',
            name=url2,
            line_color='rgb(255, 99, 71)',
            fillcolor='rgba(255, 99, 71, 0.2)',
            mode='lines+markers'
        ))
    
    fig.update_layout(
        polar=dict(
            radialaxis=dict(
                visible=True,
                range=[0, 10],
                tickvals=[2, 4, 6, 8, 10],
                ticktext=['2', '4', '6', '8', '10']
            )
        ),
        showlegend=True,
        title="美容サロン分析 - レーダーチャート比較",
        font=dict(size=12),
        height=600
    )
    
    return fig


def extract_numerical_data(analysis_text):
    """
    分析結果から主要3つの数値データを抽出する関数
    
    Args:
        analysis_text (str): 分析結果テキスト
        
    Returns:
        dict: 抽出された数値データ（評価スコア、レビュー数、女性比率）
    """
    
    numerical_data = {}
    
    # 1. 評価スコアの抽出（4.0-5.0範囲）
    score_patterns = [
        r'(\d+\.\d+).*?(?:点|星|★)',
        r'(?:評価|スコア|点数|rating|score).*?(\d+\.\d+)',
        r'(\d+\.\d+).*?(?:/5|out\s+of\s+5)',
        r'(\d+\.\d+).*?(?:rating|score)',
    ]
    
    for pattern in score_patterns:
        matches = re.findall(pattern, analysis_text, re.IGNORECASE)
        if matches:
            try:
                score = float(matches[0])
                if 1.0 <= score <= 5.0:  # 妥当な評価スコア範囲
                    numerical_data['評価スコア'] = score
                    break
            except:
                continue
    
    # 2. レビュー数の抽出
    review_patterns = [
        r'(\d+,?\d*).*?(?:件|個|つ).*?(?:口コミ|レビュー|評価|review)',
        r'(?:口コミ|レビュー|評価|review).*?(\d+,?\d*).*?(?:件|個|つ)',
        r'(\d+,?\d*).*?(?:reviews?|ratings?)',
        r'based\s+on\s+(\d+,?\d*)',
    ]
    
    for pattern in review_patterns:
        matches = re.findall(pattern, analysis_text, re.IGNORECASE)
        if matches:
            try:
                review_str = matches[0].replace(',', '')
                review_count = int(review_str)
                if 1 <= review_count <= 50000:  # 妥当なレビュー数範囲
                    numerical_data['レビュー数'] = review_count
                    break
            except:
                continue
    
    # 3. 女性比率の抽出
    female_ratio_patterns = [
        r'女性.*?(\d+)%',
        r'(\d+)%.*?女性',
        r'女性.*?(\d+)\s*パーセント',
        r'女性客.*?(\d+)%',
        r'female.*?(\d+)%',
        r'(\d+)%.*?female',
        r'女性の利用者.*?(\d+)%',
    ]
    
    for pattern in female_ratio_patterns:
        matches = re.findall(pattern, analysis_text, re.IGNORECASE)
        if matches:
            try:
                ratio = int(matches[0])
                if 0 <= ratio <= 100:  # 妥当なパーセンテージ範囲
                    numerical_data['女性比率'] = ratio
                    break
            except:
                continue
    
    return numerical_data


def create_comparison_bar_chart(data_url1, data_url2, url1_name="URL1", url2_name="URL2"):
    """
    主要3指標の比較棒グラフを作成する関数
    
    Args:
        data_url1 (dict): URL1の数値データ
        data_url2 (dict): URL2の数値データ
        url1_name (str): URL1の表示名
        url2_name (str): URL2の表示名
        
    Returns:
        plotly.graph_objects.Figure: 比較棒グラフ
    """
    
    # 優先順位付きの指標リスト
    priority_keys = ['評価スコア', 'レビュー数', '女性比率']
    
    # 共通する指標のみを使用（優先順位順）
    common_keys = []
    for key in priority_keys:
        if key in data_url1 and key in data_url2:
            common_keys.append(key)
    
    if not common_keys:
        return None
    
    values1 = [data_url1[key] for key in common_keys]
    values2 = [data_url2[key] for key in common_keys]
    
    # 評価スコアは10倍して見やすくする
    normalized_values1 = []
    normalized_values2 = []
    y_axis_labels = []
    
    for i, key in enumerate(common_keys):
        if key == '評価スコア':
            normalized_values1.append(values1[i] * 2)  # 2倍して視認性向上
            normalized_values2.append(values2[i] * 2)
            y_axis_labels.append(f"{key} (×2)")
        else:
            normalized_values1.append(values1[i])
            normalized_values2.append(values2[i])
            y_axis_labels.append(key)
    
    fig = go.Figure(data=[
        go.Bar(
            name=url1_name, 
            x=y_axis_labels, 
            y=normalized_values1, 
            marker_color='rgb(0, 123, 255)',
            text=[f"{val:.1f}" if isinstance(val, float) else f"{val:,}" for val in values1],
            textposition='auto'
        ),
        go.Bar(
            name=url2_name, 
            x=y_axis_labels, 
            y=normalized_values2, 
            marker_color='rgb(255, 99, 71)',
            text=[f"{val:.1f}" if isinstance(val, float) else f"{val:,}" for val in values2],
            textposition='auto'
        )
    ])
    
    fig.update_layout(
        barmode='group',
        title="主要指標比較",
        font=dict(size=11),
        height=350,
        showlegend=True,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1
        ),
        margin=dict(t=60, b=40, l=40, r=40)
    )
    
    # Y軸の調整
    fig.update_yaxis(title="値")
    
    return fig


def extract_site_name(url, analysis_text=""):
    """
    URLや分析結果から店舗名・スタイリスト名を抽出する関数
    
    Args:
        url (str): 対象URL
        analysis_text (str): 分析結果テキスト
        
    Returns:
        str: 抽出された名前
    """
    
    if not url:
        return "未設定"
    
    # 分析結果から店舗名・スタイリスト名を抽出（より幅広いパターン）
    name_patterns = [
        # 直接的な店舗名・スタイリスト名の記載
        r'(?:店舗名|サロン名|店名|美容院名)\s*[：:]\s*([^\n\r。,]+)',
        r'(?:スタイリスト名?|美容師名?)\s*[：:]\s*([^\n\r。,]+)',
        
        # カッコ内の名前
        r'「([^」]{3,20})」',
        r'『([^』]{3,20})』',
        r'\[([^\]]{3,20})\]',
        
        # 一般的なサロン名パターン
        r'([A-Za-z\s]{3,20}(?:サロン|Salon|SALON|ヘア|Hair|HAIR|美容|Beauty|BEAUTY))',
        r'((?:サロン|ヘア|美容)\s*[A-Za-z\s]{3,20})',
        
        # ホットペッパー特有のパターン
        r'beauty\.hotpepper\.jp/.*?/([^/]{3,20})/',
        
        # 地名 + サロンパターン
        r'([^\s]{2,10}(?:駅前|店|サロン|美容室))',
    ]
    
    for pattern in name_patterns:
        matches = re.findall(pattern, analysis_text, re.IGNORECASE)
        if matches:
            name = matches[0].strip()
            # 短すぎる名前や一般的すぎる単語は除外
            if len(name) >= 3 and name not in ['サロン', 'ヘア', '美容', 'Salon', 'Hair', 'Beauty']:
                return name
    
    # URL パスから抽出を試行
    try:
        if 'beauty.hotpepper.jp' in url:
            path_parts = url.split('/')
            for i, part in enumerate(path_parts):
                if part in ['slnH', 'stylist'] and i + 1 < len(path_parts):
                    code = path_parts[i + 1][:8]  # 8文字に制限
                    if '/stylist/' in url:
                        return f"スタイリスト({code})"
                    else:
                        return f"サロン({code})"
    except:
        pass
    
    # 最終的なフォールバック
    if '/stylist/' in url:
        return "スタイリスト"
    else:
        return "サロン"


# 使用例
# 単一URL分析の場合
# prompt = create_salon_analysis_prompt("https://example.com/salon")

# スタイリスト単一分析の場合
# prompt = create_salon_analysis_prompt("https://example.com/stylist/john")

# 2つのURL比較分析の場合
# prompt = create_salon_analysis_prompt("https://example.com/salon1", "https://example.com/salon2")

# スタイリスト比較分析の場合
# prompt = create_salon_analysis_prompt("https://example.com/stylist/john", "https://example.com/stylist/mary")



# ファビコン用画像を読み込み
favicon = Image.open('kuroco-icon.png')

# ページ設定
st.set_page_config(
    page_title="URL比較アプリ",
    page_icon=favicon,
    layout="wide"
)

# タイトル
st.title("🔍 URL比較アプリ")
st.markdown("---")

# API キーを設定ファイルから読み込み
api_key = st.secrets["gemini"]["GOOGLE_API_KEY"]

# メイン画面
col1, col2 = st.columns(2)

with col1:
    st.subheader("📝 URL入力")
    url1 = st.text_input(
        "URL 1",
        placeholder="https://example1.com",
        help="比較したい最初のURLを入力してください"
    )

    url2 = st.text_input(
        "URL 2",
        placeholder="https://example2.com",
        help="比較したい2つ目のURLを入力してください"
    )


prompt = create_salon_analysis_prompt(url1, url2)


with col2:
    st.subheader("ℹ️ 使用方法")
    st.markdown("""
    **美容サロン・スタイリスト専門分析ツール**
    
    📋 **対応URL**
    - ホットペッパービューティー サロンページ
    - ホットペッパービューティー スタイリストページ
    - その他美容関連サイト
    
    🔍 **分析パターン**
    - **単一分析**: URL1のみ入力（1つのサイトの詳細分析）
    - **比較分析**: URL1・URL2両方入力（2サイトの比較分析）
    
    📊 **操作手順**
    1. 左側に分析したいURL（1つまたは2つ）を入力
    2. 「比較開始」ボタンをクリックして分析実行
    3. 詳細な分析結果を確認後、必要に応じてダウンロード
    
    💡 **分析項目**: ブランディング、UX、コンテンツ、SEO、価格戦略、信頼性など
    """)

st.markdown("---")


# URL検証関数
def is_valid_url(url):
    try:
        result = urlparse(url)
        return all([result.scheme, result.netloc])
    except:
        return False


# 比較実行ボタン
if st.button("🚀 比較開始", type="primary", use_container_width=True):
    # 入力検証
    if not url1 or not url2:
        st.error("❌ 両方のURLを入力してください")
    elif not is_valid_url(url1) or not is_valid_url(url2):
        st.error("❌ 有効なURLを入力してください")
    else:
        try:
            # Gemini API設定
            client = genai.Client(api_key=api_key)
            model_id = "gemini-2.5-flash"
            tools = [
                      {"url_context": {}},
            ]
            with st.spinner("🔄 URL比較を実行中..."):

                # # URL比較プロンプト
                # prompt = f"""あなたは美容サロンマーケティングの専門家です。
                # 必ず日本語で回答してください。

                # 以下の2つの美容サロンWebサイトを詳細に分析し、マーケティング戦略の観点から比較考察してください。

                # 【分析対象URL】
                # URL1: {url1}
                # URL2: {url2}

                # 【分析項目】
                # 以下の観点から各サイトの強み・弱みを分析してください：

                # 1. **ブランディング・デザイン**
                # - ビジュアルアイデンティティ
                # - ターゲット層への訴求力
                # - ブランドイメージの一貫性

                # 2. **ユーザーエクスペリエンス（UX）**
                # - サイト構造・ナビゲーション
                # - 予約システムの使いやすさ
                # - モバイル対応度

                # 3. **コンテンツマーケティング**
                # - サービス内容の訴求力
                # - 施術事例・Before/After画像
                # - お客様の声・口コミ活用

                # 4. **SEO・集客戦略**
                # - 検索エンジン最適化
                # - SNS連携
                # - 地域密着型マーケティング

                # 5. **価格戦略・プロモーション**
                # - 料金体系の分かりやすさ
                # - キャンペーン・特典の魅力
                # - 新規顧客獲得施策

                # 6. **信頼性・専門性**
                # - スタッフ紹介
                # - 資格・実績の提示
                # - 衛生管理・安全性のアピール

                # 【出力形式】
                # 各サイトについて上記6項目の強み・弱みを明確に示し、最後に総合的な競争優位性を評価してください。改善提案も含めて分析結果をまとめてください。

                # 最後に要約したサマリテキストも作成してください。"【サマリテキスト】"以下に改行も含めた3行～5行程度の文章で記載してください。
                # """

                # 比較分析実行
                response = client.models.generate_content(
                    model=model_id,
                    # contents=f"Compare the ingredients and cooking times from the recipes at {url1} and {url2}",
                    contents=prompt,
                    config=GenerateContentConfig(
                        tools=tools,
                    )
                )
                # content = []

                # for each in response.candidates[0].content.parts:
                #     content.append(each.text)

                # response = client.models.generate_content(
                #     model="gemini-2.5-flash",
                #     contents=f"Translate the following English text to Japanese:\n\n{''.join(content)}"
                # )
                # print(response.text)

                all_text = response.candidates[0].content.parts[0].text
                match = re.search(r'【サマリテキスト】\n(.*)', all_text, re.DOTALL)
                if match:
                    summary_text = match.group(1).strip()
                else:
                    pass
                    # summary_text = "サマリテキストが見つかりませんでした。"

                # print(summary_text)


                st.success("✅ 比較分析が完了しました")

                # セッションステートに結果を保存（spinner内で保存のみ）
                st.session_state['analysis_result'] = all_text
                st.session_state['current_url1'] = url1
                st.session_state['current_url2'] = url2 if url2 else None

        except Exception as e:
            st.error(f"❌ エラーが発生しました: {str(e)}")

# 分析結果の表示（spinner外で常に表示）
if 'analysis_result' in st.session_state:
    st.markdown("---")
    st.subheader("📊 比較結果")
    
    # テキスト結果
    st.markdown(st.session_state['analysis_result'])
    
    # レーダーチャートの表示
    st.markdown("---")
    st.subheader("📈 分析結果可視化")
    
    try:
        # URL情報の取得
        current_url1 = st.session_state.get('current_url1', 'URL1')
        current_url2 = st.session_state.get('current_url2', None)
        
        # 分析結果から得点を抽出
        if current_url2:  # 比較分析の場合
            # URL1とURL2の分析結果を分離（簡易的な分離処理）
            analysis_parts = st.session_state['analysis_result'].split('URL2')
            url1_analysis = analysis_parts[0] if len(analysis_parts) > 1 else st.session_state['analysis_result']
            url2_analysis = analysis_parts[1] if len(analysis_parts) > 1 else st.session_state['analysis_result']
            
            # 店舗名・スタイリスト名を抽出
            url1_name = extract_site_name(current_url1, url1_analysis)
            url2_name = extract_site_name(current_url2, url2_analysis)
            
            scores_url1 = extract_scores_from_analysis(url1_analysis)
            scores_url2 = extract_scores_from_analysis(url2_analysis)
            
            # レーダーチャートと数値データを1行2列で配置
            chart_col1, chart_col2 = st.columns([1, 1])
            
            with chart_col1:
                st.markdown("**📈 レーダーチャート**")
                chart = create_radar_chart(scores_url1, scores_url2, "URL1", "URL2")
                st.plotly_chart(chart, use_container_width=True)
            
            with chart_col2:
                st.markdown("**📊 数値データ比較**")
                # 数値データ比較グラフ（一時的にコメントアウト）
                # numerical_data1 = extract_numerical_data(url1_analysis)
                # numerical_data2 = extract_numerical_data(url2_analysis)
                
                # if numerical_data1 and numerical_data2:
                #     bar_chart = create_comparison_bar_chart(numerical_data1, numerical_data2, f"URL1（{url1_name}）", f"URL2（{url2_name}）")
                #     if bar_chart:
                #         st.plotly_chart(bar_chart, use_container_width=True)
                        
                #         # 数値データ詳細表示
                #         st.markdown("**数値詳細**")
                #         for key in numerical_data1.keys():
                #             if key in numerical_data2:
                #                 st.write(f"• {key}: {numerical_data1[key]:,} vs {numerical_data2[key]:,}")
                # else:
                #     st.info("数値データが十分に抽出できませんでした")
                
                st.info("数値データ比較グラフは一時的に無効化されています")
            
            # 得点表示
            st.markdown("---")
            st.subheader("📋 項目別得点")
            col1, col2 = st.columns(2)
            with col1:
                st.markdown(f"**URL1（{url1_name}）得点**")
                for category, score in scores_url1.items():
                    st.write(f"• {category}: {score}/10")
            
            with col2:
                st.markdown(f"**URL2（{url2_name}）得点**")
                for category, score in scores_url2.items():
                    st.write(f"• {category}: {score}/10")
                    
        else:  # 単一分析の場合
            # 店舗名・スタイリスト名を抽出
            url1_name = extract_site_name(current_url1, st.session_state['analysis_result'])
            
            scores_url1 = extract_scores_from_analysis(st.session_state['analysis_result'])
            
            # レーダーチャートと数値データを1行2列で配置
            chart_col1, chart_col2 = st.columns([1, 1])
            
            with chart_col1:
                st.markdown("**📈 レーダーチャート**")
                chart = create_radar_chart(scores_url1, None, "分析対象")
                st.plotly_chart(chart, use_container_width=True)
            
            with chart_col2:
                st.markdown("**📊 抽出された数値データ**")
                # 数値データ表示（一時的にコメントアウト）
                # numerical_data1 = extract_numerical_data(st.session_state['analysis_result'])
                # if numerical_data1:
                #     for key, value in numerical_data1.items():
                #         st.metric(label=key, value=f"{value:,}")
                # else:
                #     st.info("数値データが十分に抽出できませんでした")
                
                st.info("数値データ表示は一時的に無効化されています")
            
            # 得点表示
            st.markdown("---")
            st.subheader("📋 項目別得点")
            st.markdown(f"**分析対象（{url1_name}）得点**")
            for category, score in scores_url1.items():
                st.write(f"• {category}: {score}/10")
                
    except Exception as e:
        st.warning(f"チャート作成中にエラーが発生しました: {str(e)}")
        st.info("分析結果のテキスト表示は正常に機能しています。")

# 独立したダウンロードボタン（try-except文の外に配置）
if 'analysis_result' in st.session_state:
    st.markdown("---")
    st.subheader("💾 分析結果ダウンロード")
    
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.download_button(
            label="📄 分析結果をテキストファイルでダウンロード",
            data=st.session_state['analysis_result'],
            file_name="salon_comparison_analysis.txt",
            mime="text/plain",
            use_container_width=True,
            type="primary"
        )

# フッター
st.markdown("---")

# フッターにロゴを配置（中央揃え）
footer_col1, footer_col2, footer_col3 = st.columns([1, 2, 1])

with footer_col2:
    try:
        kuroco_logo = Image.open('kuroco-logo.png')
        # ロゴを中央揃えで表示
        st.markdown("<div style='text-align: center;'>", unsafe_allow_html=True)
        st.image(kuroco_logo, width=200)
        st.markdown("</div>", unsafe_allow_html=True)
    except:
        st.markdown("<div style='text-align: center;'><strong>KUROCO</strong></div>", unsafe_allow_html=True)

st.markdown(
    "<div style='text-align: center; margin-top: 10px;'>Made with ❤️ using Streamlit and Gemini API</div>",
    unsafe_allow_html=True
)



