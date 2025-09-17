import streamlit as st
import pandas as pd
import requests

# Page config
st.set_page_config(
    page_title="YouTube 인기 동영상",
    page_icon="▶️",
    layout="wide"
)

# Styling
st.markdown("""
    <style>
    .video-title {
        font-size: 16px;
        font-weight: bold;
        margin-bottom: 5px;
    }
    .channel-name {
        color: #606060;
        font-size: 14px;
    }
    .views {
        color: #606060;
        font-size: 14px;
    }
    </style>
""", unsafe_allow_html=True)

def format_view_count(views):
    """조회수를 한국어 형식으로 포맷팅"""
    if views >= 100000000:  # 1억 이상
        return f"{views/100000000:.1f}억회"
    elif views >= 10000:    # 만 이상
        return f"{views/10000:.1f}만회"
    else:
        return f"{views:,}회"

def get_trending_videos():
    """YouTube API를 사용하여 인기 동영상 가져오기"""
    try:
        try:
            api_key = st.secrets['YOUTUBE_API_KEY']
        except KeyError:
            st.error("YouTube API 키가 설정되지 않았습니다. .streamlit/secrets.toml 파일을 확인해주세요.")
            return None

        # 한국의 인기 동영상 요청 (HTTP 요청)
        url = "https://www.googleapis.com/youtube/v3/videos"
        params = {
            "part": "snippet,statistics",
            "chart": "mostPopular",
            "regionCode": "KR",
            "maxResults": 30,
            "key": api_key,
        }
        r = requests.get(url, params=params, timeout=15)
        if r.status_code != 200:
            try:
                err = r.json()
                message = err.get("error", {}).get("message", r.text)
            except Exception:
                message = r.text
            st.error(f"YouTube API 호출 실패 (HTTP {r.status_code}): {message}")
            return None
        response = r.json()

        # 결과 데이터 정리
        videos = []
        for item in response.get('items', []):
            video_data = {
                'title': item['snippet']['title'],
                'thumbnail': item['snippet']['thumbnails']['high']['url'],
                'channel': item['snippet']['channelTitle'],
                'views': int(item['statistics']['viewCount']),
                'video_id': item['id']
            }
            videos.append(video_data)
        
        return pd.DataFrame(videos)
    except Exception as e:
        st.error(f"예상치 못한 오류가 발생했습니다: {str(e)}")
        return None

def main():
    st.title("🎬 YouTube 인기 동영상")
    
    # 새로고침 버튼
    if st.button("🔄 새로고침"):
        st.experimental_rerun()
    
    # 데이터 로딩
    videos_df = get_trending_videos()
    
    if videos_df is not None:
        # 3열 그리드로 동영상 표시
        cols = st.columns(3)
        for index, video in videos_df.iterrows():
            col = cols[index % 3]
            with col:
                st.image(video['thumbnail'], use_column_width=True)
                st.markdown(f"<div class='video-title'>{video['title']}</div>", unsafe_allow_html=True)
                st.markdown(f"<div class='channel-name'>{video['channel']}</div>", unsafe_allow_html=True)
                st.markdown(f"<div class='views'>조회수 {format_view_count(video['views'])}</div>", unsafe_allow_html=True)
                video_url = f"https://www.youtube.com/watch?v={video['video_id']}"
                st.markdown(f"[동영상 보기]({video_url})")
                st.markdown("---")

if __name__ == "__main__":
    main()
