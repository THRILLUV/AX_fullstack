import streamlit as st

from 공통 import DB연결, 로그인확인, 판정하기

st.set_page_config(page_title="판매글 상세", layout="centered")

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
        datetime(판매글.작성시간, '+9 hours'),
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

st.page_link("pages/1_판매글목록.py", label="← 목록으로")

제목칸, 일시칸 = st.columns([4, 2], vertical_alignment="center")
제목칸.subheader(f"[판매완료] {제목}" if 상태 == "판매완료" else 제목)
일시칸.markdown(
    f"<p style='text-align:right; color:gray; font-size:0.85rem; margin:0'>"
    f"{판매자} · {str(작성시간)[:16]} · 찜 {찜수}</p>",
    unsafe_allow_html=True,
)

with st.container(border=True):
    st.write(내용)

with st.container(border=True):
    가격칸, 예측칸 = st.columns(2)
    가격칸.metric("판매 가격", f"{가격:,}원")
    if 예측가격:
        예측칸.metric("AI 적정 가격", f"{예측가격:,}원")
        예측칸.caption(판정하기(가격, 예측가격))

    정보칸 = st.columns(4)
    for 칸, 이름표, 값 in zip(
        정보칸,
        ["상태", "사용 기간", "박스", "색상"],
        [상태, f"{사용개월}개월", "있음" if 박스여부 else "없음", f"{색상번호}번"],
    ):
        칸.caption(이름표)
        칸.write(값)

내글 = 회원[0] == 글주인

if 내글:
    st.divider()
    st.subheader("글 관리")
    가격입력, 가격버튼, 상태입력, 상태버튼 = st.columns([2, 1, 2, 1], vertical_alignment="bottom")
    새가격 = 가격입력.number_input("가격 수정", min_value=1000, value=int(가격), step=1000)
    if 가격버튼.button("가격 저장", width="stretch"):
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
    새상태 = 상태입력.selectbox("상태", 상태목록, index=상태목록.index(상태))
    if 상태버튼.button("상태 저장", width="stretch"):
        커서.execute(
            "UPDATE 판매글 SET 상태 = ? WHERE 글번호 = ? AND 회원번호 = ?",
            (새상태, 글번호, 회원[0]),
        )
        연결.commit()
        st.rerun()

    _, 삭제칸 = st.columns([5, 1])
    if 삭제칸.button("삭제", type="primary", width="stretch"):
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
