import pandas as pd
import streamlit as st

from 공통 import DB연결, 로그인확인, 모델학습

st.set_page_config(page_title="시세 분석", layout="centered")

st.title("시세 분석")

회원 = 로그인확인()
if 회원 is None:
    st.stop()

연결, 커서 = DB연결()
커서.execute("SELECT COUNT(*) FROM 시세")
건수 = 커서.fetchone()[0]
모델, 베이스라인MAE, 모델MAE = 모델학습(연결)
모델제외, _, 모델MAE제외 = 모델학습(연결, 색상포함=False)

칸1, 칸2, 칸3 = st.columns(3)
칸1.metric("시세 건수", f"{건수:,}건")
칸2.metric("베이스라인 MAE", f"{int(round(베이스라인MAE)):,}원")
칸3.metric("모델 MAE", f"{int(round(모델MAE)):,}원")

st.subheader("기울기")
기울기 = pd.DataFrame(
    {
        "항목": ["절편", "사용개월", "박스여부", "색상번호"],
        "값(원)": [
            int(round(모델.intercept_)),
            int(round(모델.coef_[0])),
            int(round(모델.coef_[1])),
            int(round(모델.coef_[2])),
        ],
    }
)
st.dataframe(기울기, hide_index=True, width="stretch")

st.subheader("색상을 빼고 다시 학습")
비교 = pd.DataFrame(
    {
        "모델": ["색상 포함", "색상 제외"],
        "모델 MAE(원)": [int(round(모델MAE)), int(round(모델MAE제외))],
        "사용개월": [int(round(모델.coef_[0])), int(round(모델제외.coef_[0]))],
        "박스여부": [int(round(모델.coef_[1])), int(round(모델제외.coef_[1]))],
    }
)
st.dataframe(비교, hide_index=True, width="stretch")
st.caption("같은 40건으로 공부하고 같은 10건으로 시험했습니다. 색상은 가격을 만드는 식에 없습니다.")

st.subheader("사용개월과 가격")
시세 = pd.read_sql("SELECT 사용개월, 박스여부, 가격 FROM 시세 ORDER BY 번호", 연결)
시세["박스"] = 시세["박스여부"].map({0: "없음", 1: "있음"})
st.scatter_chart(시세, x="사용개월", y="가격", color="박스")
st.caption("점 하나가 시세 한 건입니다. 색은 박스 여부입니다.")
