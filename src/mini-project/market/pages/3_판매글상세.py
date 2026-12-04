import streamlit as st

from 공통 import DB연결, 로그인확인, 판정하기

st.title("판매글 상세")

회원 = 로그인확인()
if 회원 is None:
    st.stop()

글번호 = st.session_state.get("글번호")
if 글번호 is None:
    st.warning("목록에서 글을 고르세요.")
    st.stop()

연결, 커서 = DB연결()
커서.execute(
    """
    SELECT
        판매글.글번호,
        판매글.회원번호,
        판매글.제목,
        판매글.내용,
        판매글.사용개월,
        판매글.박스여부,
        판매글.색상번호,
        판매글.가격,
        판매글.예측가격,
        판매글.상태,
        판매글.작성시간,
        회원.이름,
        COUNT(찜.찜번호) AS 찜수
    FROM 판매글
    JOIN 회원 ON 판매글.회원번호 = 회원.회원번호
    LEFT JOIN 찜 ON 찜.글번호 = 판매글.글번호
    WHERE 판매글.글번호 = ?
    GROUP BY 판매글.글번호
    """,
    (글번호,),
)
글 = 커서.fetchone()
if 글 is None:
    st.warning("없는 글입니다.")
    st.stop()

(
    글번호,
    글주인,
    제목,
    내용,
    사용개월,
    박스여부,
    색상번호,
    가격,
    예측가격,
    상태,
    작성시간,
    판매자,
    찜수,
) = 글

st.write(f"**{제목}**" if 상태 != "판매완료" else f"**[판매완료] {제목}**")
st.write(내용)
st.write(f"{가격:,}원 · {판매자} · {상태} · 찜 {찜수}")
st.write(f"사용 {사용개월}개월 · 박스 {'있음' if 박스여부 else '없음'} · 색상 {색상번호}")
st.caption(작성시간)
if 예측가격:
    st.caption(판정하기(가격, 예측가격))

내글 = 회원[0] == 글주인

if 내글:
    새가격 = st.number_input("가격 수정", min_value=1000, value=int(가격), step=1000)
    if st.button("가격 저장"):
        if 새가격 % 1000 != 0:
            st.warning("가격은 1,000원 단위로 입력하세요.")
        else:
            커서.execute(
                "UPDATE 판매글 SET 가격 = ? WHERE 글번호 = ? AND 회원번호 = ?",
                (int(새가격), 글번호, 회원[0]),
            )
            연결.commit()
            st.rerun()

    상태목록 = ["판매중", "예약중", "판매완료"]
    새상태 = st.selectbox("상태", 상태목록, index=상태목록.index(상태))
    if st.button("상태 저장"):
        커서.execute(
            "UPDATE 판매글 SET 상태 = ? WHERE 글번호 = ? AND 회원번호 = ?",
            (새상태, 글번호, 회원[0]),
        )
        연결.commit()
        st.rerun()

    if st.button("삭제"):
        커서.execute(
            "DELETE FROM 판매글 WHERE 글번호 = ? AND 회원번호 = ?",
            (글번호, 회원[0]),
        )
        연결.commit()
        del st.session_state["글번호"]
        st.switch_page("pages/1_판매글목록.py")
else:
    if 상태 == "판매완료":
        st.info("판매완료된 글은 찜할 수 없습니다.")
    else:
        커서.execute(
            "SELECT 찜번호 FROM 찜 WHERE 회원번호 = ? AND 글번호 = ?",
            (회원[0], 글번호),
        )
        이미찜 = 커서.fetchone()
        if 이미찜 is None:
            if st.button("찜하기"):
                커서.execute(
                    "INSERT INTO 찜 (회원번호, 글번호) VALUES (?, ?)",
                    (회원[0], 글번호),
                )
                연결.commit()
                st.rerun()
        else:
            if st.button("찜 취소"):
                커서.execute(
                    "DELETE FROM 찜 WHERE 회원번호 = ? AND 글번호 = ?",
                    (회원[0], 글번호),
                )
                연결.commit()
                st.rerun()
