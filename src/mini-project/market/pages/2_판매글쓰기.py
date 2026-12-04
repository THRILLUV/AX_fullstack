import streamlit as st

from 공통 import DB연결, 로그인확인, 모델학습, 적정가격예측

st.set_page_config(page_title="판매글 쓰기", layout="centered")

st.title("판매글 쓰기")

회원 = 로그인확인()
if 회원 is None:
    st.stop()

제목 = st.text_input("제목").strip()
내용 = st.text_area("내용").strip()
개월칸, 박스칸, 색상칸 = st.columns(3)
사용개월 = 개월칸.number_input("사용개월", min_value=0, max_value=36, step=1)
박스여부 = 박스칸.radio("박스여부", ["없음", "있음"], horizontal=True)
색상번호 = 색상칸.selectbox("색상번호", [1, 2, 3, 4, 5])

가격칸, 예측칸 = st.columns(2, vertical_alignment="bottom")
가격 = 가격칸.number_input("가격", min_value=1000, step=1000)

연결, 커서 = DB연결()
모델, 베이스라인MAE, 모델MAE = 모델학습(연결)
박스숫자 = 1 if 박스여부 == "있음" else 0
예측가격 = 적정가격예측(모델, int(사용개월), 박스숫자, 색상번호)
예측칸.info(f"AI 적정 가격: {예측가격:,}원")

_, 등록칸 = st.columns([5, 1])
if 등록칸.button("등록", type="primary", width="stretch"):
    if 제목 == "" or 내용 == "":
        st.warning("제목과 내용을 입력하세요.")
    elif 가격 % 1000 != 0:
        st.warning("가격은 1,000원 단위로 입력하세요.")
    else:
        커서.execute(
            """
            INSERT INTO 판매글
            (회원번호, 제목, 내용, 사용개월, 박스여부, 색상번호, 가격, 예측가격)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (회원[0], 제목, 내용, int(사용개월), 박스숫자, 색상번호, int(가격), 예측가격),
        )
        # SQL 인젝션을 방지하기 위해 VALUES 값을 (?,?,...)로 표현하는 매개변수 바인딩 방식을 사용했습니다.
        연결.commit()
        st.success("판매글을 등록했습니다.")
        st.switch_page("pages/1_판매글목록.py")
