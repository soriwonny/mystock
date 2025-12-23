import streamlit as st
import gspread
import pandas as pd
import time

st.set_page_config(page_title="내 주식 모니터", layout="wide")
st.title("📈 실시간 주식 모니터링 (Web)")

# 구글 시트 연결 함수 (캐시 사용으로 속도 최적화)
def load_data():
    try:
        # Streamlit Secrets에서 키 가져오기
        gc = gspread.service_account_from_dict(st.secrets["gcp_service_account"])
        sh = gc.open("MyStockData").sheet1
        
        # 데이터 읽기
        data = sh.get_all_records()
        df = pd.DataFrame(data)
        return df
    except Exception as e:
        st.error(f"데이터 로드 실패: {e}")
        return pd.DataFrame()

# 자동 새로고침 공간
placeholder = st.empty()

while True:
    df = load_data()
    
    with placeholder.container():
        if not df.empty:
            # 1. 상단 요약 (예: 가장 많이 오른 종목)
            top_stock = df.sort_values(by="등락률", ascending=False).iloc[0] if "등락률" in df.columns else None
            
            col1, col2, col3 = st.columns(3)
            col1.metric("업데이트 시간", time.strftime("%H:%M:%S"))
            if top_stock is not None:
                col2.metric("최고 상승", top_stock['종목명'], top_stock['등락률'])
            
            # 2. 메인 테이블 (스타일링)
            st.dataframe(
                df, 
                use_container_width=True,
                height=600,
                hide_index=True
            )
        else:
            st.info("데이터를 불러오는 중이거나 집 PC가 꺼져있습니다.")
            
    time.sleep(5) # 5초 대기