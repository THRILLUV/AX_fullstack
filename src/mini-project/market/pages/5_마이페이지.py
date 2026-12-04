import streamlit as st

from 공통 import DB연결, 로그인확인

st.set_page_config(page_title="마이페이지", layout="centered")

st.title("마이페이지")

회원 = 로그인확인()
if 회원 is None:
    st.stop()

연결, 커서 = DB연결()
커서.execute(
    "SELECT 글번호, 제목, 가격, 상태 FROM 판매글 WHERE 회원번호 = ? ORDER BY 작성시간 DESC",
    (회원[0],),
)
글목록 = 커서.fetchall()

커서.execute(
    """
    SELECT 판매글.글번호, 판매글.제목, 판매글.가격, 회원.이름
    FROM 찜
    JOIN 판매글 ON 찜.글번호 = 판매글.글번호
    JOIN 회원 ON 판매글.회원번호 = 회원.회원번호
    WHERE 찜.회원번호 = ?
    ORDER BY 찜.찜한시간 DESC
    """,
    (회원[0],),
)
찜목록 = 커서.fetchall()

with st.container(border=True):
    정보칸, 판매칸, 찜칸 = st.columns([2, 1, 1], vertical_alignment="center")
    정보칸.subheader(회원[3])
    정보칸.caption(f"아이디: {회원[1]}")
    판매칸.metric("내 판매글", f"{len(글목록)}건")
    찜칸.metric("찜한 글", f"{len(찜목록)}건")


def 보기버튼(칸, 글번호, 구분):
    if 칸.button("보기", key=f"{구분}{글번호}", width="stretch"):
        st.session_state["글번호"] = 글번호
        st.switch_page("pages/3_판매글상세.py")


판매탭, 찜탭, 수정탭 = st.tabs(["내 판매글", "찜한 글", "정보 수정"])

with 판매탭:
    if not 글목록:
        st.info("올린 판매글이 없습니다.")
    for 글번호, 제목, 가격, 상태 in 글목록:
        with st.container(border=True):
            제목칸, 가격칸, 상태칸, 버튼칸 = st.columns([4, 1.5, 1.2, 1], vertical_alignment="center")
            제목칸.write(제목)
            가격칸.write(f"{가격:,}원")
            상태칸.caption(상태)
            보기버튼(버튼칸, 글번호, "내글")

with 찜탭:
    if not 찜목록:
        st.info("찜한 글이 없습니다.")
    for 글번호, 제목, 가격, 판매자 in 찜목록:
        with st.container(border=True):
            제목칸, 가격칸, 판매자칸, 버튼칸 = st.columns([4, 1.5, 1.2, 1], vertical_alignment="center")
            제목칸.write(제목)
            가격칸.write(f"{가격:,}원")
            판매자칸.caption(판매자)
            보기버튼(버튼칸, 글번호, "찜")

with 수정탭:
    with st.container(border=True):
        st.markdown("**닉네임 변경**")
        입력칸, 버튼칸 = st.columns([4, 1], vertical_alignment="bottom")
        새이름 = 입력칸.text_input("새 닉네임", value=회원[3]).strip()
        if 버튼칸.button("변경", key="이름변경", width="stretch"):
            if 새이름 == "":
                st.warning("닉네임을 입력하세요.")
            else:
                커서.execute(
                    "UPDATE 회원 SET 이름 = ? WHERE 회원번호 = ?",
                    (새이름, 회원[0]),
                )
                연결.commit()
                st.session_state["로그인한유저"] = (회원[0], 회원[1], 회원[2], 새이름)
                st.rerun()

    with st.container(border=True):
        st.markdown("**비밀번호 변경**")
        지금비번 = st.text_input("현재 비밀번호", type="password").strip()
        새비번 = st.text_input("새 비밀번호", type="password").strip()
        확인비번 = st.text_input("새 비밀번호 확인", type="password").strip()
        if st.button("비밀번호 변경", type="primary"):
            커서.execute("SELECT 비밀번호 FROM 회원 WHERE 회원번호 = ?", (회원[0],))
            if 커서.fetchone()[0] != 지금비번:
                st.warning("현재 비밀번호가 틀렸습니다.")
            elif 새비번 == "":
                st.warning("새 비밀번호를 입력하세요.")
            elif 새비번 != 확인비번:
                st.warning("새 비밀번호가 서로 다릅니다.")
            else:
                커서.execute(
                    "UPDATE 회원 SET 비밀번호 = ? WHERE 회원번호 = ?",
                    (새비번, 회원[0]),
                )
                연결.commit()
                st.success("비밀번호를 변경했습니다.")
