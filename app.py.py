import streamlit as st
import sqlite3
import pandas as pd
import plotly.express as px
import os

# 1. 페이지 설정 및 제목
st.set_page_config(page_title="서울시 따릉이 데이터 분석", layout="wide")
st.title("🚲 서울시 따릉이 공공데이터 분석 대시보드")
st.markdown("이 대시보드는 따릉이 이용 현황과 기상 정보를 분석하여 시각화합니다.")

# 2. 데이터베이스 연결 및 에러 핸들링
DB_PATH = 'bicycle.db'

def get_connection():
    return sqlite3.connect(DB_PATH)

if not os.path.exists(DB_PATH):
    st.error(f"⚠️ '{DB_PATH}' 파일을 찾을 수 없습니다. 데이터베이스 파일이 같은 폴더에 있는지 확인해주세요.")
    st.stop()

# 데이터 로드를 위한 공통 함수
def run_query(query):
    with get_connection() as conn:
        return pd.read_sql(query, conn)

# --- 차트 1: 월별 이용 패턴 ---
st.header("1. 월별 이용 패턴")
query1 = """
SELECT 대여일자, SUM(이용건수) as 총이용건수 
FROM 이용정보 
GROUP BY 대여일자 
ORDER BY 대여일자
"""
df1 = run_query(query1)

col1_1, col1_2 = st.columns([2, 1])
with col1_1:
    fig1 = px.line(df1, x='대여일자', y='총이용건수', title='월별 따릉이 총 이용 건수', markers=True)
    st.plotly_chart(fig1, use_container_width=True)
with col1_2:
    st.subheader("🔍 SQL 쿼리")
    st.code(query1, language='sql')
    st.subheader("💡 인사이트")
    st.write("- 계절적 요인에 따라 이용량이 크게 변동합니다.")
    st.write("- 보통 날씨가 따뜻해지는 5~6월과 9~10월에 이용량이 정점을 찍는 경향이 있습니다.")

st.divider()

# --- 차트 2: 기온별 평균 이용량 ---
st.header("2. 기온별 평균 이용량 (5도 구간)")
query2 = """
SELECT b.평균기온, a.이용건수
FROM 이용정보 a
JOIN 기온 b ON a.대여일자 = b.년월
"""
df2 = run_query(query2)

# 기온을 5도 구간으로 나누기 (데이터 전처리)
df2['기온구간'] = (df2['평균기온'] // 5 * 5).astype(int).astype(str) + "도대"
df2_grouped = df2.groupby('기온구간')['이용건수'].mean().reset_index()

col2_1, col2_2 = st.columns([2, 1])
with col2_1:
    fig2 = px.bar(df2_grouped, x='기온구간', y='이용건수', 
                 title='평균 기온별 이용건수', 
                 labels={'이용건수': '평균 이용건수'},
                 color='이용건수', color_continuous_scale='Viridis')
    st.plotly_chart(fig2, use_container_width=True)
with col2_2:
    st.subheader("🔍 SQL 쿼리")
    st.code(query2, language='sql')
    st.subheader("💡 인사이트")
    st.write("- 너무 춥거나 너무 더운 날씨보다 15~25도 사이의 적당한 기온에서 이용량이 가장 많습니다.")
    st.write("- 기온이 5도 이하로 떨어지면 이용량이 급격히 감소하는 것을 볼 수 있습니다.")

st.divider()

# --- 차트 3: 인기 대여소 TOP 10 ---
st.header("3. 인기 대여소 TOP 10")
query3 = """
SELECT b.보관소명, SUM(a.이용건수) as 총이용건수
FROM 이용정보 a
JOIN 대여소 b ON a.대여소번호 = b.대여소번호
GROUP BY b.보관소명
ORDER BY 총이용건수 DESC
LIMIT 10
"""
df3 = run_query(query3)

col3_1, col3_2 = st.columns([2, 1])
with col3_1:
    # 가로 막대 차트
    fig3 = px.bar(df3, x='총이용건수', y='보관소명', orientation='h',
                 title='총 이용건수 상위 10개 대여소',
                 color='총이용건수', color_continuous_scale='Reds')
    fig3.update_layout(yaxis={'categoryorder':'total ascending'}) # 높은 순서대로 정렬
    st.plotly_chart(fig3, use_container_width=True)
with col3_2:
    st.subheader("🔍 SQL 쿼리")
    st.code(query3, language='sql')
    st.subheader("💡 인사이트")
    st.write("- 주로 지하철역 인근이나 한강 공원 주변의 대여소가 상위권을 차지합니다.")
    st.write("- 출퇴근 시간대의 환승 수요와 주말 레저 수요가 집중되는 곳입니다.")