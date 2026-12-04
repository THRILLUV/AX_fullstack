import streamlit as st

from 공통 import DB연결, 로그인확인, 판정하기

st.title("판매글 목록")

회원 = 로그인확인()
if 회원 is None:
    st.stop()

연결, 커서 = DB연결()
커서.execute("""
    SELECT
        판매글.글번호,
        판매글.제목,
        판매글.가격,
        판매글.예측가격,
        회원.이름,
        판매글.상태,
        판매글.작성시간,
        COUNT(찜.찜번호) AS 찜수
    FROM 판매글
    JOIN 회원 ON 판매글.회원번호 = 회원.회원번호
    LEFT JOIN 찜 ON 찜.글번호 = 판매글.글번호
    GROUP BY 판매글.글번호
    ORDER BY 판매글.작성시간 DESC
""")
글목록 = 커서.fetchall()

if not 글목록:
    st.info("아직 판매글이 없습니다.")

for 글번호, 제목, 가격, 예측가격, 이름, 상태, 작성시간, 찜수 in 글목록:
    보여줄제목 = f"[판매완료] {제목}" if 상태 == "판매완료" else 제목
    with st.container(border=True):
        st.write(f"**{보여줄제목}**")
        st.write(f"{가격:,}원 · {이름} · {상태} · 찜 {찜수}")
        if 예측가격:
            st.caption(판정하기(가격, 예측가격))
        st.caption(작성시간)
        if st.button("보기", key=f"보기{글번호}"):
            st.session_state["글번호"] = 글번호
            st.switch_page("pages/3_판매글상세.py")
