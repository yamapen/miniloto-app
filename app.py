import pandas as pd
import requests
import random
import streamlit as st

# 画面の基本設定
st.set_page_config(page_title="ミニロトAI予想", page_icon="🎰")

# タイトル
st.title("🤖 ミニロト AI予想アプリ")
st.write("過去1400回以上の全データと、直近50回のトレンドを掛け合わせて予想します。")

# ボタンが押されたら処理を開始
if st.button("🎯 AIで予想する！", type="primary"):
    
    # くるくる回るローディング表示
    with st.spinner('インターネットから最新データを取得・解析中...'):
        url = "http://sougaku.com/miniloto/data/list1/"
        headers = {"User-Agent": "Mozilla/5.0"}
        
        try:
            response = requests.get(url, headers=headers)
            tables = pd.read_html(response.content)

            df_loto = None
            for table in tables:
                if len(table) > 10:
                    df_loto = table
                    break

            if df_loto is not None:
                target_columns = ['本数字', '本数字.1', '本数字.2', '本数字.3', '本数字.4']
                df_numbers = df_loto[target_columns].copy()
                df_numbers = df_numbers.apply(pd.to_numeric, errors='coerce').dropna().astype(int)

                all_numbers = df_numbers.values.flatten()
                counts_all = pd.Series(all_numbers).value_counts()
                recent_numbers = df_numbers.tail(50).values.flatten()
                counts_recent = pd.Series(recent_numbers).value_counts()

                scores = {}
                for num in range(1, 32):
                    scores[num] = counts_all.get(num, 0) * 1 + counts_recent.get(num, 0) * 5

                # --- ここからWebアプリ用の表示 ---
                st.success(f"✅ {len(df_numbers)}回分のデータ解析が完了しました！")

                # 予想ロジック
                numbers = list(scores.keys())
                weights = list(scores.values())
                prediction = []
                while len(prediction) < 5:
                    chosen = random.choices(numbers, weights=weights, k=1)[0]
                    if chosen not in prediction:
                        prediction.append(chosen)
                prediction.sort()

                # 大きく予想数字を表示
                st.subheader("🎯 本日のハイブリッド予想数字")
                st.markdown(f"## {prediction}")
                
                # おまけ：AIの評価スコアをグラフで表示
                st.subheader("📈 AIの数字評価スコア（上位10個）")
                sorted_scores = sorted(scores.items(), key=lambda x: x[1], reverse=True)[:10]
                df_scores = pd.DataFrame(sorted_scores, columns=['数字', 'スコア']).set_index('数字')
                st.bar_chart(df_scores)

            else:
                st.error("❌ データの取得に失敗しました。")

        except Exception as e:
            st.error(f"エラーが発生しました: {e}")