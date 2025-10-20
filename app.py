import streamlit as st
import pandas as pd
import os

# ページ設定
st.set_page_config(page_title="Video-MME Viewer", layout="wide")

# タイトル
st.title("Video-MME データビューアー")

# CSVファイルの読み込み
@st.cache_data
def load_data():
    csv_path = "data/videomme.csv"
    if os.path.exists(csv_path):
        df = pd.read_csv(csv_path)
        return df
    return None

df = load_data()

if df is None:
    st.error("CSVファイルが見つかりません: data/videomme.csv")
else:
    # サイドバーでビデオを選択
    st.sidebar.header("ビデオ選択")

    # ユニークなビデオIDのリストを取得
    unique_videos = df.drop_duplicates(subset=['video_id'])[['video_id', 'duration', 'domain', 'sub_category', 'url', 'videoID']].reset_index(drop=True)

    # フィルター
    domains = ['すべて'] + sorted(df['domain'].unique().tolist())
    selected_domain = st.sidebar.selectbox("ドメイン", domains)

    durations = ['すべて'] + sorted(df['duration'].unique().tolist())
    selected_duration = st.sidebar.selectbox("動画の長さ", durations)

    # フィルタリング
    filtered_videos = unique_videos.copy()
    if selected_domain != 'すべて':
        filtered_videos = filtered_videos[filtered_videos['domain'] == selected_domain]
    if selected_duration != 'すべて':
        filtered_videos = filtered_videos[filtered_videos['duration'] == selected_duration]

    # ビデオ選択
    video_options = [f"{row['video_id']} - {row['sub_category']}" for _, row in filtered_videos.iterrows()]

    if len(video_options) > 0:
        selected_video_idx = st.sidebar.selectbox("ビデオ", range(len(video_options)), format_func=lambda x: video_options[x])
        selected_video = filtered_videos.iloc[selected_video_idx]

        # メインコンテンツ
        col1, col2 = st.columns([2, 1])

        with col1:
            st.subheader("動画プレイヤー")
            # YouTube動画の埋め込み
            youtube_url = selected_video['url']
            if 'youtube.com' in youtube_url or 'youtu.be' in youtube_url:
                video_id = selected_video['videoID']
                st.video(f"https://www.youtube.com/watch?v={video_id}")
            else:
                st.info("YouTube以外の動画URLです")
                st.write(youtube_url)

        with col2:
            st.subheader("基本情報")
            st.markdown(f"**ビデオID:** {selected_video['video_id']}")
            st.markdown(f"**YouTube ID:** {selected_video['videoID']}")
            st.markdown(f"**長さ:** {selected_video['duration']}")
            st.markdown(f"**ドメイン:** {selected_video['domain']}")
            st.markdown(f"**サブカテゴリー:** {selected_video['sub_category']}")
            st.markdown(f"**URL:** [{selected_video['url']}]({selected_video['url']})")

        # 質問情報
        st.subheader("質問情報")
        video_questions = df[df['video_id'] == selected_video['video_id']]

        for idx, row in video_questions.iterrows():
            with st.expander(f"質問 {row['question_id']} - {row['task_type']}"):
                st.markdown(f"**質問:** {row['question']}")
                st.markdown(f"**選択肢:** {row['options']}")
                st.markdown(f"**正解:** {row['answer']}")
    else:
        st.sidebar.warning("選択された条件に一致するビデオがありません")

    # 統計情報
    st.sidebar.markdown("---")
    st.sidebar.subheader("統計情報")
    st.sidebar.metric("総ビデオ数", len(unique_videos))
    st.sidebar.metric("総質問数", len(df))
    st.sidebar.metric("フィルター後のビデオ数", len(filtered_videos))
